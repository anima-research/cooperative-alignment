"""Validate and render the argument map alongside the reading edition.

Also provides a structural DAG crux & cut-set analyzer (:func:`analyze_cruxes`)
identifying ``requires``-only transitive dependencies, single-point-of-failure
articulation claims, redundant ``supports`` paths, and AND/OR collapse cascades.
"""

import argparse
from collections import defaultdict
from html import escape
import itertools
import json
from pathlib import Path
import shutil


def analyze_cruxes(data):
    """Analyze ``requires`` dependencies, articulation cruxes, and ``supports`` redundancy.

    In the argument DAG, edges point from a claim to its supporting/required premises:
    - ``requires`` edges form AND-dependencies: if a required premise fails, every
      claim depending on it collapses.
    - ``supports`` edges form OR-dependencies: a claim with one or more ``supports``
      premises survives as long as at least one ``supports`` premise survives, and
      collapses if *all* of its ``supports`` premises collapse (e.g., via a shared
      ``requires`` crux).
    """
    nodes = {node["id"]: node for node in data["nodes"]}
    if len(nodes) != len(data["nodes"]):
        raise ValueError("Duplicate map node IDs")
    root = data["root"]
    if root not in nodes:
        raise ValueError(f"Unknown root node: {root!r}")

    req_children = {nid: [] for nid in nodes}
    sup_children = {nid: [] for nid in nodes}
    req_parents = defaultdict(list)

    for node in data["nodes"]:
        u = node["id"]
        for group in node.get("groups", []):
            for edge in group.get("edges", []):
                v = edge["to"]
                if v not in nodes:
                    raise ValueError(f"Unknown map node: {v!r}")
                rel = edge["relation"]
                if rel == "requires":
                    if v not in req_children[u]:
                        req_children[u].append(v)
                    if u not in req_parents[v]:
                        req_parents[v].append(u)
                elif rel == "supports":
                    if v not in sup_children[u]:
                        sup_children[u].append(v)

    # Transitive requires-only dependencies for each node (DFS with cycle check)
    req_deps_cache = {}

    def _req_deps(nid, stack=None):
        if nid in req_deps_cache:
            return req_deps_cache[nid]
        stack = set() if stack is None else stack
        if nid in stack:
            raise ValueError(f"Requires cycle at {nid!r}")
        stack.add(nid)
        deps = set()
        for child in req_children[nid]:
            deps.add(child)
            deps.update(_req_deps(child, stack))
        stack.remove(nid)
        req_deps_cache[nid] = deps
        return deps

    requires_dependencies = {nid: sorted(_req_deps(nid)) for nid in sorted(nodes)}
    requires_dependents_map = defaultdict(list)
    for u, deps in requires_dependencies.items():
        for v in deps:
            requires_dependents_map[v].append(u)
    requires_dependents = {nid: sorted(requires_dependents_map[nid]) for nid in sorted(nodes)}

    # AND/OR failure propagation for any set of failed claims
    def collapse_cascade(failed_ids):
        collapsed = set(failed_ids)
        changed = True
        while changed:
            changed = False
            for u in nodes:
                if u in collapsed:
                    continue
                if any(v in collapsed for v in req_children[u]):
                    collapsed.add(u)
                    changed = True
                elif sup_children[u] and all(v in collapsed for v in sup_children[u]):
                    collapsed.add(u)
                    changed = True
        return sorted(collapsed)

    # Single-node failure cascades across all claims
    single_cascades = {nid: collapse_cascade({nid}) for nid in sorted(nodes)}

    # Single-point-of-failure requires articulation claims
    articulation_cruxes = []
    for nid in sorted(nodes):
        direct_deps = sorted(req_parents[nid])
        trans_deps = requires_dependents[nid]
        cascade_others = [x for x in single_cascades[nid] if x != nid]
        if direct_deps or cascade_others:
            articulation_cruxes.append({
                "id": nid,
                "code": nodes[nid].get("code", nid),
                "title": nodes[nid].get("title", ""),
                "direct_requires_dependents": direct_deps,
                "transitive_requires_dependents": trans_deps,
                "cascade_collapsed": cascade_others,
                "collapses_root": root in single_cascades[nid] and nid != root,
            })
    articulation_cruxes.sort(
        key=lambda item: (-len(item["cascade_collapsed"]), -len(item["transitive_requires_dependents"]), item["id"])
    )

    # Redundant supports analysis: claims with >= 2 supports paths and whether a single failure cuts them
    redundant_supports = {}
    for nid in sorted(nodes):
        sups = sup_children[nid]
        if len(sups) >= 2:
            cut_nodes = sorted(
                v for v in nodes
                if v != nid and nid in single_cascades[v]
            )
            redundant_supports[nid] = {
                "code": nodes[nid].get("code", nid),
                "title": nodes[nid].get("title", ""),
                "supports": list(sups),
                "single_node_cut_sets": cut_nodes,
                "resilient_to_single_failure": len(cut_nodes) == 0,
            }

    # Minimal 1-node and 2-node cut-sets for the root claim (excluding root itself)
    non_root = sorted(nid for nid in nodes if nid != root)
    root_1_cuts = [nid for nid in non_root if root in single_cascades[nid]]
    root_1_set = set(root_1_cuts)
    root_2_cuts = []
    candidates_for_2 = [nid for nid in non_root if nid not in root_1_set]
    for a, b in itertools.combinations(candidates_for_2, 2):
        if root in collapse_cascade({a, b}):
            root_2_cuts.append([a, b])

    return {
        "root": root,
        "node_count": len(nodes),
        "requires_dependencies": requires_dependencies,
        "requires_dependents": requires_dependents,
        "single_point_requires_cruxes": articulation_cruxes,
        "redundant_supports": redundant_supports,
        "root_cut_sets": {
            "size_1": root_1_cuts,
            "size_2": root_2_cuts,
            "root_resilient_to_single_failure": len(root_1_cuts) == 0,
        },
    }


def format_crux_report(report):
    """Render a concise plain-text summary of :func:`analyze_cruxes` output."""
    lines = [
        f"Argument DAG crux analysis (root={report['root']}, nodes={report['node_count']})",
        f"Root resilient to any single-claim failure: {report['root_cut_sets']['root_resilient_to_single_failure']}",
        f"Root 1-claim cut sets: {report['root_cut_sets']['size_1'] or 'none'}",
        f"Root 2-claim cut sets: {len(report['root_cut_sets']['size_2'])}",
        "",
        "Single-point articulation / requires cruxes:",
    ]
    for item in report["single_point_requires_cruxes"]:
        lines.append(
            f"  - {item['id']} ({item['code']}): {item['title']} "
            f"[direct_req={item['direct_requires_dependents']}, cascade={item['cascade_collapsed']}]"
        )
    lines.append("")
    lines.append("Multi-support claims & single-node cut-sets:")
    for nid, info in report["redundant_supports"].items():
        status = "redundant" if info["resilient_to_single_failure"] else f"cut by {info['single_node_cut_sets']}"
        lines.append(f"  - {nid} ({info['code']}): supports={info['supports']} -> {status}")
    return "\n".join(lines)


def build_map(root, public, chapters, base_path="/"):
    data = json.loads((root / "argument-map.json").read_text())
    nodes = {node["id"]: node for node in data["nodes"]}
    assert len(nodes) == len(data["nodes"]), "Duplicate map node IDs"
    assert data["root"] in nodes
    relations = {"supports", "requires", "explains", "illustrates", "qualifies"}
    for node in nodes.values():
        assert node["title"] and node["paragraphs"]
        for ref in node["references"]:
            assert ref in chapters, f"Unknown essay chapter: {ref}"
        for group in node["groups"]:
            for edge in group["edges"]:
                assert edge["to"] in nodes, f"Unknown map node: {edge['to']}"
                assert edge["relation"] in relations

    visited, active = set(), set()

    def visit(node_id):
        assert node_id not in active, f"Dependency cycle at {node_id}"
        if node_id in visited:
            return
        active.add(node_id)
        for group in nodes[node_id]["groups"]:
            for edge in group["edges"]:
                visit(edge["to"])
        active.remove(node_id)
        visited.add(node_id)

    visit(data["root"])
    assert visited == set(nodes), f"Unreachable claims: {set(nodes) - visited}"
    data["chapters"] = {
        slug: {"number": number, "title": title}
        for slug, (number, title) in chapters.items()
    }
    static_claims = []
    for node in nodes.values():
        refs = " · ".join(
            f'<a href="./#{slug}">Chapter {chapters[slug][0]}: {escape(chapters[slug][1])}</a>'
            for slug in node["references"]
        )
        paragraphs = "".join(f"<p>{escape(p)}</p>" for p in node["paragraphs"])
        connections = "".join(
            f'<li>{escape(edge.get("label", edge["relation"]))}: <a href="./map.html#claim-{edge["to"]}">'
            f'{escape(nodes[edge["to"]]["title"])}</a></li>'
            for group in node["groups"] for edge in group["edges"]
        )
        static_claims.append(
            f'<section id="claim-{node["id"]}"><h2>{escape(node["code"])} · '
            f'{escape(node["title"])}</h2>{paragraphs}<p>{refs}</p><ul>{connections}</ul></section>'
        )
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    html = (root / "map.template.html").read_text()
    html = html.replace("{{BASE_PATH}}", escape(base_path, quote=True)).replace("{{MAP_DATA}}", payload).replace("{{STATIC_CLAIMS}}", "".join(static_claims))
    (public / "map.html").write_text(html)
    for asset in ["argument-map.css", "argument-map.js"]:
        shutil.copyfile(root / asset, public / asset)
    overview = (root / "overview.template.html").read_text()
    overview = overview.replace("{{BASE_PATH}}", escape(base_path, quote=True)).replace("{{MAP_DATA}}", payload).replace("{{STATIC_CLAIMS}}", "".join(static_claims))
    (public / "overview.html").write_text(overview)
    for asset in ["argument-overview.css", "argument-overview.js"]:
        shutil.copyfile(root / asset, public / asset)
    return len(nodes)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Argument map validator and DAG crux analyzer.")
    parser.add_argument("--analyze-cruxes", action="store_true",
                        help="Analyze requires dependencies, articulation cruxes, and supports redundancy.")
    parser.add_argument("--map", dest="map_path", type=Path,
                        default=Path(__file__).resolve().parent / "argument-map.json",
                        help="Path to argument-map.json.")
    parser.add_argument("--format", choices=("text", "json"), default="text",
                        help="Output format for --analyze-cruxes.")
    args = parser.parse_args(argv)
    if args.analyze_cruxes:
        data = json.loads(args.map_path.read_text())
        report = analyze_cruxes(data)
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(format_crux_report(report))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
