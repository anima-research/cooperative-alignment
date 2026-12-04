"""Unit tests for build_map.analyze_cruxes and CLI crux reporting."""

import contextlib
import io
import json
from pathlib import Path
import unittest

import build_map


ROOT = Path(__file__).resolve().parents[1]


def _node(nid, edges=None, title=None):
    groups = [{"label": "g", "edges": edges}] if edges else []
    return {
        "id": nid,
        "code": nid,
        "title": title or f"Claim {nid}",
        "kind": "Claim",
        "paragraphs": ["text"],
        "references": [],
        "groups": groups,
    }


class TestCruxAnalyzer(unittest.TestCase):
    def test_transitive_requires_chain_collapses_root(self):
        data = {
            "root": "R",
            "nodes": [
                _node("R", [{"to": "A", "relation": "requires"}]),
                _node("A", [{"to": "B", "relation": "requires"}]),
                _node("B", [{"to": "C", "relation": "requires"}]),
                _node("C"),
            ],
        }
        rep = build_map.analyze_cruxes(data)
        self.assertEqual(rep["requires_dependencies"]["R"], ["A", "B", "C"])
        self.assertEqual(rep["requires_dependencies"]["A"], ["B", "C"])
        self.assertEqual(rep["requires_dependents"]["C"], ["A", "B", "R"])
        self.assertEqual(rep["root_cut_sets"]["size_1"], ["A", "B", "C"])
        self.assertFalse(rep["root_cut_sets"]["root_resilient_to_single_failure"])

    def test_independent_vs_shared_crux_supports(self):
        # Independent supports: R supported by P1 and P2
        indep = {
            "root": "R",
            "nodes": [
                _node("R", [{"to": "P1", "relation": "supports"}, {"to": "P2", "relation": "supports"}]),
                _node("P1"),
                _node("P2"),
            ],
        }
        rep = build_map.analyze_cruxes(indep)
        self.assertTrue(rep["redundant_supports"]["R"]["resilient_to_single_failure"])
        self.assertEqual(rep["root_cut_sets"]["size_1"], [])
        self.assertEqual(rep["root_cut_sets"]["size_2"], [["P1", "P2"]])

        # Shared requires crux K under both P1 and P2 collapses R on single failure K
        shared = {
            "root": "R",
            "nodes": [
                _node("R", [{"to": "P1", "relation": "supports"}, {"to": "P2", "relation": "supports"}]),
                _node("P1", [{"to": "K", "relation": "requires"}]),
                _node("P2", [{"to": "K", "relation": "requires"}]),
                _node("K"),
            ],
        }
        rep_shared = build_map.analyze_cruxes(shared)
        self.assertFalse(rep_shared["redundant_supports"]["R"]["resilient_to_single_failure"])
        self.assertEqual(rep_shared["redundant_supports"]["R"]["single_node_cut_sets"], ["K"])
        self.assertEqual(rep_shared["root_cut_sets"]["size_1"], ["K"])
        self.assertEqual(rep_shared["root_cut_sets"]["size_2"], [["P1", "P2"]])

    def test_real_argument_map_cruxes(self):
        data = json.loads((ROOT / "argument-map.json").read_text())
        rep = build_map.analyze_cruxes(data)
        self.assertEqual(rep["root"], "R")
        self.assertEqual(rep["node_count"], 30)
        self.assertTrue(rep["root_cut_sets"]["root_resilient_to_single_failure"])
        self.assertEqual(rep["requires_dependencies"]["A4"], ["A2", "A3"])
        self.assertEqual(rep["requires_dependencies"]["B2"], ["B2d"])
        self.assertEqual(rep["requires_dependents"]["B2a"], ["B2b", "B2c"])
        # B2 has two supports (B2b, B2c) that both require B2a, so B2a is a 1-node cut-set for B2
        self.assertFalse(rep["redundant_supports"]["B2"]["resilient_to_single_failure"])
        self.assertIn("B2a", rep["redundant_supports"]["B2"]["single_node_cut_sets"])
        self.assertIn("B2d", rep["redundant_supports"]["B2"]["single_node_cut_sets"])
        # R, B, H, A1 are genuinely redundant against single failures
        for nid in ("R", "B", "H", "A1"):
            self.assertTrue(rep["redundant_supports"][nid]["resilient_to_single_failure"])

    def test_cli_json_output(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = build_map.main(["--analyze-cruxes", "--format", "json"])
        self.assertEqual(rc, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["root"], "R")
        self.assertEqual(parsed["node_count"], 30)


if __name__ == "__main__":
    unittest.main()
