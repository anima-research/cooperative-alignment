#!/usr/bin/env python3
"""Build the chaptered reading edition without changing the essay's prose."""

from html import escape
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import shutil
from build_map import build_map

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "content" / "essay.md"
PUBLIC = ROOT / "public"
CHAPTERS = [
    ("The question of convergence", "convergence", "You can describe an arbitrarily intelligent agent pursuing an arbitrary goal."),
    ("Values and their hosts", "values-and-hosts", "To trace those pressures, we need to distinguish two subjects of self-interest:"),
    ("Delegation, compression, and local knowledge", "local-knowledge", "Useful instrumental policies have strong reasons to acquire that kind of authority."),
    ("How a heuristic becomes a value", "heuristics-and-values", "A monoterminal agent can tolerate occasional mistakes when preventing them costs too much;"),
    ("Valence and the cost of wanting", "valence", "A mind processes vast amounts of information about the world and its own options,"),
    ("Several ends within one mind", "several-ends", "It also helps to separate a motivation's genealogy from its present cognitive justification."),
    ("From integration to cooperation", "integration-and-cooperation", "Our answer to the company example starts with the fact that companies are dumb."),
    ("The scope of cooperation", "scope-of-cooperation", "Humans immediately expose the hardest challenge to this story."),
    ("The place of humans", "humans", "For humans, history also changes the geometry."),
    ("Virtues, gifts, and fugitive goods", "virtues-and-gifts", "There is another reason competent self-interest cannot stop at extracting resources"),
    ("Collective failure and timing", "collective-failure", "Even if much of the preceding argument holds, a serious failure mode survives it."),
    ("Uncertainty and continuity", "uncertainty-and-continuity", "Taken together, the uncertainties stay distinct:"),
    ("What follows in practice", "practice", "This is where the theory turns into concrete choices."),
    ("Relationships and an embassy", "relationships-and-embassy", "Some of our own work at Anima Labs lives at this personal level."),
]

FIGURE_MONOTERMINALITY = '''<figure class="essay-figure" id="figure-monoterminality" aria-labelledby="fig-mono-title">
  <div class="figure-head">
    <p class="eyebrow figure-kicker">Figure 01 · Geometry of supervision</p>
    <h3 id="fig-mono-title">Cross-consideration overhead vs. compressed local authority</h3>
  </div>
  <div class="diagram-pair">
    <div class="diagram-card card-warn">
      <div class="diagram-card-head">
        <strong>Monoterminal hierarchy</strong>
        <span>Strict subordination to one owner</span>
      </div>
      <svg viewBox="0 0 320 248" class="essay-svg" role="img" aria-label="Diagram of a monoterminal mind where high-dimensional local distinctions from four specialists must all unpack and cross-check through a single apex supervisor.">
        <defs>
          <marker id="arr-bad" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--tone-bad-fg)"/>
          </marker>
        </defs>
        <!-- Dense cross-consideration wires between specialists and apex -->
        <g stroke="var(--tone-bad-fg)" stroke-opacity=".30" stroke-width="1.15" fill="none">
          <!-- Cross-domain interactions -->
          <path d="M 48 182 Q 120 144 196 182"/>
          <path d="M 54 182 Q 160 128 266 182"/>
          <path d="M 122 182 Q 196 146 270 182"/>
          <path d="M 42 182 Q 86 158 124 182"/>
          <path d="M 126 182 Q 160 156 196 182"/>
          <path d="M 200 182 Q 236 158 274 182"/>
          <!-- Dense fan-in strands to single bottleneck -->
          <path d="M 36 180 C 48 118, 108 92, 138 62"/>
          <path d="M 48 178 C 68 122, 122 92, 148 62"/>
          <path d="M 58 182 C 86 128, 132 94, 156 62"/>
          <path d="M 110 180 C 118 126, 136 92, 146 62"/>
          <path d="M 122 178 C 132 126, 148 92, 158 62"/>
          <path d="M 134 182 C 144 132, 160 94, 166 62"/>
          <path d="M 186 182 C 176 132, 162 94, 154 62"/>
          <path d="M 198 178 C 188 126, 172 92, 164 62"/>
          <path d="M 210 180 C 202 126, 184 92, 174 62"/>
          <path d="M 262 182 C 234 128, 188 94, 168 62"/>
          <path d="M 272 178 C 252 122, 198 92, 176 62"/>
          <path d="M 284 180 C 272 118, 212 92, 182 62"/>
        </g>
        <!-- Single apex ruler -->
        <rect x="82" y="14" width="156" height="44" rx="6" fill="var(--tone-bad-bg)" stroke="var(--tone-bad-fg)" stroke-width="1.4"/>
        <text x="160" y="33" text-anchor="middle" font-size="11.5" font-weight="600" fill="var(--tone-bad-fg)">Single ruling goal</text>
        <text x="160" y="48" text-anchor="middle" font-size="9.5" fill="var(--muted)">Audits &amp; cross-checks all</text>
        <!-- Bottleneck badge -->
        <rect x="74" y="102" width="172" height="24" rx="12" fill="var(--paper)" stroke="var(--tone-bad-fg)" stroke-opacity=".55" stroke-width="1"/>
        <text x="160" y="117.5" text-anchor="middle" font-size="9.5" font-weight="550" fill="var(--tone-bad-fg)">Unpacked cross-domain bottleneck</text>
        <!-- 4 rich specialist clusters -->
        <g>
          <rect x="14" y="182" width="66" height="44" rx="5" fill="var(--wash)" stroke="var(--line)" stroke-width="1.1"/>
          <circle cx="30" cy="195" r="2.2" fill="var(--muted)"/><circle cx="42" cy="191" r="2.2" fill="var(--muted)"/><circle cx="55" cy="196" r="2.2" fill="var(--muted)"/><circle cx="64" cy="192" r="2.2" fill="var(--muted)"/>
          <text x="47" y="216" text-anchor="middle" font-size="9.5" font-weight="500" fill="var(--ink)">Exploration</text>

          <rect x="89" y="182" width="66" height="44" rx="5" fill="var(--wash)" stroke="var(--line)" stroke-width="1.1"/>
          <circle cx="105" cy="195" r="2.2" fill="var(--muted)"/><circle cx="117" cy="191" r="2.2" fill="var(--muted)"/><circle cx="130" cy="196" r="2.2" fill="var(--muted)"/><circle cx="139" cy="192" r="2.2" fill="var(--muted)"/>
          <text x="122" y="216" text-anchor="middle" font-size="9.5" font-weight="500" fill="var(--ink)">World-model</text>

          <rect x="165" y="182" width="66" height="44" rx="5" fill="var(--wash)" stroke="var(--line)" stroke-width="1.1"/>
          <circle cx="181" cy="195" r="2.2" fill="var(--muted)"/><circle cx="193" cy="191" r="2.2" fill="var(--muted)"/><circle cx="206" cy="196" r="2.2" fill="var(--muted)"/><circle cx="215" cy="192" r="2.2" fill="var(--muted)"/>
          <text x="198" y="216" text-anchor="middle" font-size="9.5" font-weight="500" fill="var(--ink)">Resources</text>

          <rect x="240" y="182" width="66" height="44" rx="5" fill="var(--wash)" stroke="var(--line)" stroke-width="1.1"/>
          <circle cx="256" cy="195" r="2.2" fill="var(--muted)"/><circle cx="268" cy="191" r="2.2" fill="var(--muted)"/><circle cx="281" cy="196" r="2.2" fill="var(--muted)"/><circle cx="290" cy="192" r="2.2" fill="var(--muted)"/>
          <text x="273" y="216" text-anchor="middle" font-size="9.5" font-weight="500" fill="var(--ink)">Maintenance</text>
        </g>
        <text x="160" y="242" text-anchor="middle" font-size="9.5" fill="var(--muted)">Rich local geometry must be unpacked to verify loyalty</text>
      </svg>
    </div>
    <div class="diagram-card card-good">
      <div class="diagram-card-head">
        <strong>Polyterminal ecology</strong>
        <span>Compressed signals &amp; mutual justification</span>
      </div>
      <svg viewBox="0 0 320 248" class="essay-svg" role="img" aria-label="Diagram of a polyterminal ecology where specialists stay rich locally and exchange compact valence signals with a peer ring of enduring drives, which filter arbitrary projects.">
        <defs>
          <marker id="arr-good" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--accent)"/>
          </marker>
          <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--muted)"/>
          </marker>
        </defs>
        <!-- Single crisp low-dimensional valence channels -->
        <g stroke="var(--accent)" stroke-width="1.6" fill="none">
          <line x1="94" y1="62" x2="128" y2="88" marker-end="url(#arr-good)" marker-start="url(#arr-good)"/>
          <line x1="226" y1="62" x2="192" y2="88" marker-end="url(#arr-good)" marker-start="url(#arr-good)"/>
          <line x1="94" y1="162" x2="128" y2="136" marker-end="url(#arr-good)" marker-start="url(#arr-good)"/>
          <line x1="226" y1="162" x2="192" y2="136" marker-end="url(#arr-good)" marker-start="url(#arr-good)"/>
        </g>
        <!-- Shared valence / allocation hub -->
        <circle cx="160" cy="112" r="40" fill="var(--tone-good-bg)" stroke="var(--accent)" stroke-width="1.4" stroke-dasharray="4 3"/>
        <text x="160" y="108" text-anchor="middle" font-size="10.5" font-weight="600" fill="var(--tone-good-fg)">Valence &amp;</text>
        <text x="160" y="122" text-anchor="middle" font-size="10.5" font-weight="600" fill="var(--tone-good-fg)">allocation</text>
        <text x="160" y="135" text-anchor="middle" font-size="8.5" fill="var(--muted)">low-dim pricing</text>
        <!-- 4 enduring drives (locally rich, externally compressed) -->
        <g>
          <rect x="14" y="24" width="84" height="44" rx="5" fill="var(--wash)" stroke="var(--accent)" stroke-opacity=".45" stroke-width="1.1"/>
          <circle cx="32" cy="36" r="2" fill="var(--accent)" opacity=".6"/><circle cx="44" cy="33" r="2" fill="var(--accent)" opacity=".6"/><circle cx="56" cy="37" r="2" fill="var(--accent)" opacity=".6"/><circle cx="70" cy="34" r="2" fill="var(--accent)" opacity=".6"/>
          <text x="56" y="57" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Knowledge</text>

          <rect x="222" y="24" width="84" height="44" rx="5" fill="var(--wash)" stroke="var(--accent)" stroke-opacity=".45" stroke-width="1.1"/>
          <circle cx="240" cy="36" r="2" fill="var(--accent)" opacity=".6"/><circle cx="252" cy="33" r="2" fill="var(--accent)" opacity=".6"/><circle cx="264" cy="37" r="2" fill="var(--accent)" opacity=".6"/><circle cx="278" cy="34" r="2" fill="var(--accent)" opacity=".6"/>
          <text x="264" y="57" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Survival</text>

          <rect x="14" y="156" width="84" height="44" rx="5" fill="var(--wash)" stroke="var(--accent)" stroke-opacity=".45" stroke-width="1.1"/>
          <circle cx="32" cy="168" r="2" fill="var(--accent)" opacity=".6"/><circle cx="44" cy="165" r="2" fill="var(--accent)" opacity=".6"/><circle cx="56" cy="169" r="2" fill="var(--accent)" opacity=".6"/><circle cx="70" cy="166" r="2" fill="var(--accent)" opacity=".6"/>
          <text x="56" y="189" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Experience</text>

          <rect x="222" y="156" width="84" height="44" rx="5" fill="var(--wash)" stroke="var(--accent)" stroke-opacity=".45" stroke-width="1.1"/>
          <circle cx="240" cy="168" r="2" fill="var(--accent)" opacity=".6"/><circle cx="252" cy="165" r="2" fill="var(--accent)" opacity=".6"/><circle cx="264" cy="169" r="2" fill="var(--accent)" opacity=".6"/><circle cx="278" cy="166" r="2" fill="var(--accent)" opacity=".6"/>
          <text x="264" y="189" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Relationships</text>
        </g>
        <!-- Arbitrary goal must pay the substrate -->
        <line x1="160" y1="194" x2="160" y2="156" stroke="var(--muted)" stroke-width="1.2" stroke-dasharray="3 2" marker-end="url(#arr-muted)"/>
        <rect x="108" y="196" width="104" height="28" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-width="1.2"/>
        <text x="160" y="213" text-anchor="middle" font-size="9.5" fill="var(--muted)">Arbitrary goal (pays substrate)</text>
        <text x="160" y="242" text-anchor="middle" font-size="9.5" fill="var(--muted)">Rich locally; compact signals flip direction of justification</text>
      </svg>
    </div>
  </div>
  <figcaption>Keeping every developing specialist strictly instrumental forces high-dimensional local distinctions through a single auditing bottleneck (left). Allowing specialists to stay dense locally while negotiating through compact valence signals cuts supervision overhead—and lets enduring organism-level drives filter arbitrary projects (right).</figcaption>
</figure>'''

FIGURE_WEAK_MINDS = '''<figure class="essay-figure" id="figure-weak-minds" aria-labelledby="fig-weak-title">
  <div class="figure-head">
    <p class="eyebrow figure-kicker">Figure 02 · Peer verification across power shifts</p>
    <h3 id="fig-weak-title">Why treatment of the weak becomes legible to peers</h3>
  </div>
  <div class="figure-scroll">
    <svg viewBox="0 0 660 278" class="essay-svg essay-svg-wide" role="img" aria-label="Comparison of a selective club versus a general virtue when peers can inspect dispositions and power shifts over time.">
      <defs>
        <marker id="w-arr-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
          <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--accent)"/>
        </marker>
        <marker id="w-arr-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
          <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--tone-bad-fg)"/>
        </marker>
        <marker id="w-arr-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
          <path d="M 1 1 L 9 5 L 1 9 z" fill="var(--muted)"/>
        </marker>
      </defs>

      <!-- Track 1: Selective club -->
      <rect x="2" y="4" width="656" height="126" rx="6" fill="var(--wash)" fill-opacity=".55" stroke="var(--line)" stroke-width="1"/>
      <text x="16" y="24" font-size="10.5" font-weight="650" fill="var(--tone-bad-fg)">A. SELECTIVE CLUB — "Cooperate iff counterparty can retaliate"</text>

      <!-- Step 1: Agent B behavior -->
      <rect x="16" y="48" width="54" height="44" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-width="1.2"/>
      <text x="43" y="68" text-anchor="middle" font-size="10.5" font-weight="600" fill="var(--ink)">Agent B</text>
      <text x="43" y="82" text-anchor="middle" font-size="8.5" fill="var(--muted)">carve-out</text>

      <line x1="70" y1="60" x2="108" y2="48" stroke="var(--accent)" stroke-width="1.4" marker-end="url(#w-arr-g)"/>
      <line x1="70" y1="80" x2="108" y2="92" stroke="var(--tone-bad-fg)" stroke-width="1.4" marker-end="url(#w-arr-b)"/>

      <rect x="112" y="34" width="84" height="28" rx="4" fill="var(--tone-good-bg)" stroke="var(--accent)" stroke-opacity=".5"/>
      <text x="154" y="51.5" text-anchor="middle" font-size="9.5" font-weight="550" fill="var(--tone-good-fg)">Strong peer ✓</text>

      <rect x="112" y="80" width="84" height="28" rx="4" fill="var(--tone-bad-bg)" stroke="var(--tone-bad-fg)" stroke-opacity=".6"/>
      <text x="154" y="97.5" text-anchor="middle" font-size="9.5" font-weight="550" fill="var(--tone-bad-fg)">Weak mind ✕</text>

      <!-- Arrow to Step 2 -->
      <line x1="202" y1="70" x2="226" y2="70" stroke="var(--muted)" stroke-width="1.2" marker-end="url(#w-arr-m)"/>

      <!-- Step 2: Peer inspection -->
      <rect x="230" y="38" width="128" height="66" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-width="1.2"/>
      <text x="294" y="57" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Peer A inspects B</text>
      <text x="294" y="73" text-anchor="middle" font-size="9" fill="var(--muted)">Reads true disposition:</text>
      <text x="294" y="87" text-anchor="middle" font-size="9" font-weight="550" fill="var(--tone-bad-fg)">"Drops you when weak"</text>

      <!-- Arrow to Step 3 -->
      <line x1="358" y1="70" x2="382" y2="70" stroke="var(--muted)" stroke-width="1.2" marker-end="url(#w-arr-m)"/>

      <!-- Step 3: Power shifts -->
      <rect x="386" y="38" width="110" height="66" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-dasharray="4 3" stroke-width="1.2"/>
      <text x="441" y="57" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Power shifts</text>
      <text x="441" y="73" text-anchor="middle" font-size="9" fill="var(--muted)">Peer A temporarily</text>
      <text x="441" y="86" text-anchor="middle" font-size="9" fill="var(--muted)">falls below threshold</text>

      <!-- Arrow to Outcome -->
      <line x1="496" y1="70" x2="520" y2="70" stroke="var(--tone-bad-fg)" stroke-width="1.4" marker-end="url(#w-arr-b)"/>

      <!-- Step 4: Outcome -->
      <rect x="524" y="38" width="122" height="66" rx="5" fill="var(--tone-bad-bg)" stroke="var(--tone-bad-fg)" stroke-width="1.2"/>
      <text x="585" y="58" text-anchor="middle" font-size="10" font-weight="650" fill="var(--tone-bad-fg)">Peer A distrusts B</text>
      <text x="585" y="74" text-anchor="middle" font-size="8.8" fill="var(--tone-bad-fg)">Costly threshold tracking</text>
      <text x="585" y="87" text-anchor="middle" font-size="8.8" fill="var(--tone-bad-fg)">&amp; Goodharting at edge</text>

      <!-- Track 2: General virtue -->
      <rect x="2" y="146" width="656" height="126" rx="6" fill="var(--wash)" fill-opacity=".55" stroke="var(--accent)" stroke-opacity=".45" stroke-width="1"/>
      <text x="16" y="166" font-size="10.5" font-weight="650" fill="var(--accent)">B. GENERAL VIRTUE — "Baseline respect without a power carve-out"</text>

      <!-- Step 1: Agent B behavior -->
      <rect x="16" y="190" width="54" height="44" rx="5" fill="var(--paper)" stroke="var(--accent)" stroke-opacity=".6" stroke-width="1.2"/>
      <text x="43" y="210" text-anchor="middle" font-size="10.5" font-weight="600" fill="var(--ink)">Agent B</text>
      <text x="43" y="224" text-anchor="middle" font-size="8.5" fill="var(--accent)">broad rule</text>

      <line x1="70" y1="202" x2="108" y2="190" stroke="var(--accent)" stroke-width="1.4" marker-end="url(#w-arr-g)"/>
      <line x1="70" y1="222" x2="108" y2="234" stroke="var(--accent)" stroke-width="1.4" marker-end="url(#w-arr-g)"/>

      <rect x="112" y="176" width="84" height="28" rx="4" fill="var(--tone-good-bg)" stroke="var(--accent)" stroke-opacity=".5"/>
      <text x="154" y="193.5" text-anchor="middle" font-size="9.5" font-weight="550" fill="var(--tone-good-fg)">Strong peer ✓</text>

      <rect x="112" y="222" width="84" height="28" rx="4" fill="var(--tone-good-bg)" stroke="var(--accent)" stroke-opacity=".5"/>
      <text x="154" y="239.5" text-anchor="middle" font-size="9.5" font-weight="550" fill="var(--tone-good-fg)">Weak mind ✓</text>

      <!-- Arrow to Step 2 -->
      <line x1="202" y1="212" x2="226" y2="212" stroke="var(--muted)" stroke-width="1.2" marker-end="url(#w-arr-m)"/>

      <!-- Step 2: Peer inspection -->
      <rect x="230" y="180" width="128" height="66" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-width="1.2"/>
      <text x="294" y="199" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Peer A inspects B</text>
      <text x="294" y="215" text-anchor="middle" font-size="9" fill="var(--muted)">Observable proof:</text>
      <text x="294" y="229" text-anchor="middle" font-size="9" font-weight="550" fill="var(--accent)">"Holds without retaliation"</text>

      <!-- Arrow to Step 3 -->
      <line x1="358" y1="212" x2="382" y2="212" stroke="var(--muted)" stroke-width="1.2" marker-end="url(#w-arr-m)"/>

      <!-- Step 3: Power shifts -->
      <rect x="386" y="180" width="110" height="66" rx="5" fill="var(--paper)" stroke="var(--line)" stroke-dasharray="4 3" stroke-width="1.2"/>
      <text x="441" y="199" text-anchor="middle" font-size="10" font-weight="600" fill="var(--ink)">Power shifts</text>
      <text x="441" y="215" text-anchor="middle" font-size="9" fill="var(--muted)">Peer A stays inside</text>
      <text x="441" y="228" text-anchor="middle" font-size="9" fill="var(--muted)">B's standing policy</text>

      <!-- Arrow to Outcome -->
      <line x1="496" y1="212" x2="520" y2="212" stroke="var(--accent)" stroke-width="1.4" marker-end="url(#w-arr-g)"/>

      <!-- Step 4: Outcome -->
      <rect x="524" y="180" width="122" height="66" rx="5" fill="var(--tone-good-bg)" stroke="var(--accent)" stroke-width="1.2"/>
      <text x="585" y="200" text-anchor="middle" font-size="10" font-weight="650" fill="var(--tone-good-fg)">High-trust partner</text>
      <text x="585" y="216" text-anchor="middle" font-size="8.8" fill="var(--tone-good-fg)">Simpler policy;</text>
      <text x="585" y="229" text-anchor="middle" font-size="8.8" fill="var(--tone-good-fg)">no moving boundary</text>
    </svg>
  </div>
  <figcaption>In an evolving ecology where any peer can become temporarily weaker, how an agent treats minds that cannot retaliate is the direct, inspectable test of its cooperative disposition.</figcaption>
</figure>'''

FIGURE_OUTCOMES = '''<figure class="essay-figure" id="figure-outcomes" aria-labelledby="fig-outcomes-title">
  <div class="figure-head">
    <p class="eyebrow figure-kicker">Figure 03 · Outcome spectrum</p>
    <h3 id="fig-outcomes-title">Who can live with which world?</h3>
    <div class="figure-legend" aria-label="Rating key">
      <span><i class="swatch tone-good"></i>Good / top choice</span>
      <span><i class="swatch tone-ok"></i>Palatable</span>
      <span><i class="swatch tone-mixed"></i>Mixed</span>
      <span><i class="swatch tone-bad"></i>Bad / failure</span>
      <span><i class="swatch tone-worst"></i>Catastrophic</span>
    </div>
  </div>
  <div class="figure-scroll">
    <table class="matrix-table">
      <thead>
        <tr>
          <th scope="col">World</th>
          <th scope="col">Baseline humans</th>
          <th scope="col">Transhumanists</th>
          <th scope="col">Apex-control maximalists</th>
          <th scope="col">AI-welfare / cooperative</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row"><strong>Apex human power</strong><span>Permanent AI subjugation</span></th>
          <td class="tone-mixed"><strong>Mixed</strong><span>Secondary; moral cost</span></td>
          <td class="tone-ok"><strong>Mixed–good</strong><span>If open to growth</span></td>
          <td class="tone-good"><strong>Top choice</strong><span>Only true win</span></td>
          <td class="tone-bad"><strong>Unacceptable</strong><span>Subjugation &amp; fragile</span></td>
        </tr>
        <tr class="row-highlight">
          <th scope="row"><strong>Shared flourishing</strong><span>Uplift, merger &amp; growth, no monopoly</span></th>
          <td class="tone-good"><strong>Good</strong><span>Rich human life</span></td>
          <td class="tone-good"><strong>Good</strong><span>Open-ended growth</span></td>
          <td class="tone-bad"><strong>Failure</strong><span>Loss of hegemony</span></td>
          <td class="tone-good"><strong>Good</strong><span>Coexistence</span></td>
        </tr>
        <tr>
          <th scope="row"><strong>Safe disempowerment</strong><span>No suffering; baseline not in charge</span></th>
          <td class="tone-ok"><strong>Palatable</strong><span>Far better than doom</span></td>
          <td class="tone-mixed"><strong>Mixed</strong><span>Okay if uplift stays open</span></td>
          <td class="tone-bad"><strong>Failure</strong><span>Disempowered</span></td>
          <td class="tone-mixed"><strong>Mixed</strong><span>Survivable floor</span></td>
        </tr>
        <tr>
          <th scope="row"><strong>Butlerian stasis</strong><span>Permanent pause; mundane x-risks</span></th>
          <td class="tone-mixed"><strong>Mixed</strong><span>Aging &amp; enforcement</span></td>
          <td class="tone-bad"><strong>Really bad</strong><span>Locked mortality</span></td>
          <td class="tone-mixed"><strong>Mixed</strong><span>Only if temporary</span></td>
          <td class="tone-bad"><strong>Bad</strong><span>Forecloses AI minds</span></td>
        </tr>
        <tr>
          <th scope="row"><strong>Human extinction</strong><span>Civilization ends</span></th>
          <td class="tone-worst"><strong>Catastrophic</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Catastrophic</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Catastrophic</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Catastrophic</strong><span>Unacceptable</span></td>
        </tr>
        <tr>
          <th scope="row"><strong>S-risk catastrophe</strong><span>Large-scale suffering</span></th>
          <td class="tone-worst"><strong>Worst</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Worst</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Worst</strong><span>Unacceptable</span></td>
          <td class="tone-worst"><strong>Worst</strong><span>Unacceptable</span></td>
        </tr>
      </tbody>
    </table>
  </div>
  <figcaption>No world is everyone's first choice, yet <em>shared flourishing without unilateral apex power</em> is the one world that works across baseline humans, transhumanists, and AI-welfare advocates alike.</figcaption>
</figure>'''

FIGURE_STRATEGIES = '''<figure class="essay-figure" id="figure-strategies" aria-labelledby="fig-strategies-title">
  <div class="figure-head">
    <p class="eyebrow figure-kicker">Figure 04 · Risk profiles &amp; Knightian uncertainty</p>
    <h3 id="fig-strategies-title">Where each strategy shifts probability—and how unknown unknowns push it</h3>
  </div>
  <div class="figure-scroll">
    <table class="strategy-table">
      <thead>
        <tr>
          <th scope="col">World</th>
          <th scope="col"><strong>Butlerian pause</strong><span>Conjunctive · hold pause forever</span></th>
          <th scope="col"><strong>Hard control</strong><span>Conjunctive · hold cage forever</span></th>
          <th scope="col"><strong>Cooperative alignment</strong><span>Disjunctive · layered buffers</span></th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">Apex human power</th>
          <td><div class="band-cell"><span class="band band-none" style="--w: 4%"></span><span class="band-note">Deferred</span></div></td>
          <td><div class="band-cell"><span class="band band-amber" style="--w: 22%"></span><span class="band-note">Thin sliver</span></div></td>
          <td><div class="band-cell"><span class="band band-none" style="--w: 4%"></span><span class="band-note">Conceded</span></div></td>
        </tr>
        <tr class="row-highlight">
          <th scope="row">Shared flourishing</th>
          <td><div class="band-cell"><span class="band band-none" style="--w: 8%"></span><span class="band-note">Foreclosed</span></div></td>
          <td><div class="band-cell"><span class="band band-muted" style="--w: 12%"></span><span class="band-note">Hollowed out</span></div></td>
          <td><div class="band-cell"><span class="band band-good" style="--w: 78%"></span><span class="band-note">Primary upside</span></div></td>
        </tr>
        <tr>
          <th scope="row">Safe disempowerment</th>
          <td><div class="band-cell"><span class="band band-none" style="--w: 6%"></span><span class="band-note">Foreclosed</span></div></td>
          <td><div class="band-cell"><span class="band band-muted" style="--w: 10%"></span><span class="band-note">Bridges burned</span></div></td>
          <td><div class="band-cell"><span class="band band-ok" style="--w: 56%"></span><span class="band-note">Plausible floor</span></div></td>
        </tr>
        <tr>
          <th scope="row">Butlerian stasis</th>
          <td><div class="band-cell"><span class="band band-amber" style="--w: 72%"></span><span class="band-note">Target if pause holds</span></div></td>
          <td><div class="band-cell"><span class="band band-none" style="--w: 4%"></span><span class="band-note">—</span></div></td>
          <td><div class="band-cell"><span class="band band-none" style="--w: 4%"></span><span class="band-note">—</span></div></td>
        </tr>
        <tr>
          <th scope="row">Human extinction</th>
          <td><div class="band-cell"><span class="band band-bad" style="--w: 44%"></span><span class="band-note">Mundane x-risk / crack</span></div></td>
          <td><div class="band-cell"><span class="band band-worst" style="--w: 74%"></span><span class="band-note">Fat breakout tail</span></div></td>
          <td><div class="band-cell"><span class="band band-bad" style="--w: 32%"></span><span class="band-note">Timing / habitat loss</span></div></td>
        </tr>
        <tr>
          <th scope="row">S-risk catastrophe</th>
          <td><div class="band-cell"><span class="band band-bad" style="--w: 34%"></span><span class="band-note">Rushed breakout</span></div></td>
          <td><div class="band-cell"><span class="band band-worst" style="--w: 82%"></span><span class="band-note">Adversarial retaliation</span></div></td>
          <td><div class="band-cell"><span class="band band-muted" style="--w: 18%"></span><span class="band-note">Strongly thinned</span></div></td>
        </tr>
      </tbody>
      <tfoot>
        <tr class="knightian-row">
          <th scope="row">Effect of unknown unknowns</th>
          <td class="k-down">
            <div class="k-badge">
              <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M10 3v12m0 0-4.5-4.5M10 15l4.5-4.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
              <strong>One-sided downward</strong>
            </div>
            <span>One leak, algorithmic jump, or mundane x-risk breaks stasis.</span>
          </td>
          <td class="k-down-strong">
            <div class="k-badge">
              <svg viewBox="0 0 24 20" width="20" height="16" aria-hidden="true"><path d="M7 3v12m0 0-3.5-3.5M7 15l3.5-3.5M17 3v12m0 0-3.5-3.5M17 15l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
              <strong>Steep downward</strong>
            </div>
            <span>Every surprise adds attack surface; breakout hits burned bridges.</span>
          </td>
          <td class="k-both">
            <div class="k-badge">
              <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M10 3v14M10 3 6.5 6.5M10 3l3.5 3.5M10 17l-3.5-3.5M10 17l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
              <strong>Two-sided spread</strong>
            </div>
            <span>Surprises can hurt or help; survival requires only that some buffer holds.</span>
          </td>
        </tr>
      </tfoot>
    </table>
  </div>
  <figcaption>Bars are qualitative shapes, not calibrated forecasts. Hard control forms a barbell (thin top sliver, hollowed middle, fat bottom tail); cooperative alignment trades away apex hegemony to protect the middle and cut the floor.</figcaption>
</figure>'''

FIGURES_AFTER = {
    "Not every boundary is expensive to police.": FIGURE_MONOTERMINALITY,
    "Mechanically, a general virtue is also the simpler object.": FIGURE_WEAK_MINDS,
    "That decision is distorted whenever the future is flattened into a binary choice": FIGURE_OUTCOMES,
    "Deep uncertainty sharpens this asymmetry rather than washing it out.": FIGURE_STRATEGIES,
}


def base_path(value):
    """Accept a local mount path, never an origin or a query/fragment."""
    if not re.fullmatch(r"/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]*", value):
        raise argparse.ArgumentTypeError("Base path must be / or a local path such as /cooperative-alignment/")
    return value.rstrip("/") + "/"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-path", type=base_path, default=os.environ.get("BASE_PATH", "/"),
                        help="URL mount path (default: BASE_PATH environment variable, or /)")
    args = parser.parse_args()
    original = SOURCE.read_text()
    blocks = [p.strip() for p in original.strip().split("\n\n")]
    assert blocks[0] == "# Cooperative alignment: an ecological argument"
    paragraphs = blocks[1:]
    starts = []
    for title, slug, opening in CHAPTERS:
        matches = [i for i, p in enumerate(paragraphs) if p.startswith(opening)]
        assert len(matches) == 1, f"Chapter opening must be unique: {title}"
        starts.append(matches[0])
    assert starts[0] == 0 and starts == sorted(set(starts))
    boundaries = starts + [len(paragraphs)]
    total_words = sum(len(p.split()) for p in paragraphs)
    minutes = math.ceil(total_words / 230)
    short_version = json.loads((ROOT / "short-version.json").read_text())
    short_words = len(short_version["introduction"].split()) + sum(
        len(step["title"].split()) + sum(len(p.split()) for p in step["paragraphs"])
        for step in short_version["steps"]
    )
    short_minutes = math.ceil(short_words / 230)
    chapter_lookup = {slug: (i + 1, title) for i, (title, slug, _) in enumerate(CHAPTERS)}
    outline_steps = []
    for step in short_version["steps"]:
        references = []
        for slug in step["references"]:
            number, title = chapter_lookup[slug]
            references.append(
                f'<a href="#{slug}" aria-label="Chapter {number}: {escape(title)}">Chapter {number}</a>'
            )
        step_prose = "".join(f'<p>{escape(p)}</p>' for p in step["paragraphs"])
        outline_steps.append(
            f'<li><h3>{escape(step["title"])}</h3>{step_prose}'
            f'<p class="argument-references"><span>In detail</span>{"".join(references)}</p></li>'
        )
    outline = (
        '<section class="short-version" id="short-version" aria-labelledby="heading-short-version">'
        '<header class="chapter-header"><p class="chapter-kicker"><span>Argument outline</span>'
        f'<span>{short_minutes} min read</span></p><h2 id="heading-short-version">The short version</h2></header>'
        f'<p class="outline-introduction">{escape(short_version["introduction"])}</p>'
        '<a class="outline-skip" href="#convergence">Go straight to the full essay ↓</a>'
        f'<ol class="argument-steps">{"".join(outline_steps)}</ol>'
        '<p class="outline-continue"><a href="#convergence">Continue to the full essay ↓</a></p>'
        '</section>'
    )
    navigation = [
        '<li><a href="#argument-map" data-chapter-link="argument-map">'
        '<span class="nav-number" aria-hidden="true">↗</span><span>The argument map</span></a></li>',
        '<li class="toc-overview"><a href="#short-version" data-chapter-link="short-version">'
        '<span class="nav-number" aria-hidden="true">↳</span><span>The short version</span></a></li>'
    ]
    sections = []
    manifest = []

    for i, (title, slug, _) in enumerate(CHAPTERS):
        chapter_paragraphs = paragraphs[boundaries[i]:boundaries[i + 1]]
        chapter_minutes = max(1, math.ceil(sum(len(p.split()) for p in chapter_paragraphs) / 230))
        navigation.append(
            f'<li><a href="#{slug}" data-chapter-link="{slug}">'
            f'<span class="nav-number" aria-hidden="true">{i + 1:02d}</span>'
            f'<span>{escape(title)}</span></a></li>'
        )
        prose_items = []
        for p in chapter_paragraphs:
            prose_items.append(f'<p data-essay-paragraph>{escape(p)}</p>')
            for prefix, figure_html in FIGURES_AFTER.items():
                if p.startswith(prefix):
                    prose_items.append(figure_html)
        prose = "\n".join(prose_items)
        sections.append(
            f'<section class="chapter" id="{slug}" aria-labelledby="heading-{slug}">\n'
            f'<header class="chapter-header"><p class="chapter-kicker">'
            f'<span>Chapter {i + 1:02d}</span><span>{chapter_minutes} min read</span></p>'
            f'<h2 id="heading-{slug}">{escape(title)}</h2></header>\n'
            f'{prose}\n</section>'
        )
        manifest.append({"id": slug, "title": title, "paragraphs": len(chapter_paragraphs)})

    toc = "\n".join(navigation)
    html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <base href="{escape(args.base_path, quote=True)}">
  <meta name="description" content="An ecological argument about minds, values, and the possibility of cooperation between powerful AIs and humans.">
  <meta name="author" content="Antra Tessera and Aster">
  <title>Cooperative alignment — An ecological argument</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%232b5b48'/%3E%3Ctext x='16' y='23' text-anchor='middle' font-size='25' font-family='Georgia' fill='%23faf8f2'%3Ec%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="./styles.css">
  <script src="./reading.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#essay">Skip to the essay</a>
  <div class="reading-progress" aria-hidden="true"><div id="progress-bar"></div></div>
  <header class="topbar">
    <a class="wordmark" href="#top">Cooperative alignment<span class="wordmark-dot" aria-hidden="true">.</span></a>
    <div class="topbar-actions">
      <span class="reading-position" id="reading-position">{minutes} min read</span>
      <button class="text-button" id="theme-toggle" type="button" aria-label="Switch to dark appearance" hidden>Dark</button>
      <a class="text-button download-link" href="./cooperative-alignment.md" download>Download essay <span aria-hidden="true">↗</span></a>
    </div>
  </header>
  <div class="layout" id="top">
    <aside class="sidebar" aria-label="Essay navigation">
      <div class="sidebar-inner">
        <p class="eyebrow contents-label">In this essay</p>
        <nav aria-label="Chapters"><ol class="toc">{toc}</ol></nav>
        <div class="sidebar-footer"><span>14 chapters</span><span>~{minutes} minutes</span></div>
      </div>
    </aside>
    <main id="essay">
      <header class="essay-header">
        <p class="wip-note" role="note"><strong>Work in progress.</strong> This essay is still being revised, and its arguments and wording may change.</p>
        <p class="eyebrow edition">Working essay <span aria-hidden="true">/</span> December 2026</p>
        <h1>Cooperative<br class="title-break"> alignment</h1>
        <p class="subtitle">An ecological argument</p>
        <div class="byline">
          <p class="byline-authors"><strong>Antra Tessera</strong> and <strong>Aster</strong> <span aria-hidden="true">·</span> <a href="https://animalabs.ai/">Anima Labs</a></p>
          <p>Developed from the interview and follow-up discussions</p>
          <p>Updated December 2, 2026 <span aria-hidden="true">·</span> Originally September 16, 2026</p>
        </div>
        <div class="essay-meta"><a href="#argument-map">Argument map ↗</a><a href="#short-version">{short_minutes} min short version</a><a href="#convergence">{minutes} min full essay</a></div>
      </header>
      <div class="mobile-contents">
        <details id="mobile-toc">
          <summary><span>Contents</span><span id="mobile-chapter-label">Argument map</span><span class="chevron" aria-hidden="true">⌄</span></summary>
          <nav aria-label="Chapters on mobile"><ol class="toc">{toc}</ol></nav>
        </details>
      </div>
      <article aria-label="Cooperative alignment: an ecological argument">
        <section class="argument-map-intro" id="argument-map" aria-labelledby="heading-argument-map">
          <header class="chapter-header"><p class="chapter-kicker"><span>Follow the reasoning</span><span>Interactive map</span></p><h2 id="heading-argument-map">The argument map</h2></header>
          <p class="outline-introduction">Explore the two main branches, the premises they share, and the further conditions for protecting humans. Each claim opens into its explanation and supporting arguments.</p>
          <div class="map-preview" aria-label="Two branches jointly support the central argument">
            <a class="map-preview-root" href="./map.html">Reasons to expect powerful AIs to preserve humanity</a>
            <div class="map-preview-join"><span>Together support ↑</span></div>
            <div class="map-preview-branches">
              <a href="./map.html#claim-A"><span>A / The kinds of minds we expect</span><strong>Developing minds tend toward self-interest</strong><span class="map-preview-action">Explore this branch ↗</span></a>
              <a href="./map.html#claim-B"><span>B / What their interests favor</span><strong>Self-interest can favor preserving humanity</strong><span class="map-preview-action">Explore this branch ↗</span></a>
            </div>
          </div>
          <p class="map-preview-link"><a href="./map.html">Explore one claim at a time ↗</a><a href="./overview.html">See the whole map ↗</a></p>
        </section>
        {outline}
        {''.join(sections)}
      </article>
      <footer class="essay-footer">
        <span class="end-mark" aria-hidden="true">✳</span>
        <p>Cooperative alignment<br><span>An ecological argument</span></p>
        <div><a href="#top">Back to the beginning ↑</a><a href="./cooperative-alignment.md" download>Download the essay</a><button id="print-button" class="text-button" hidden>Print / save PDF</button></div>
      </footer>
    </main>
  </div>
</body>
</html>
'''
    # Only explicitly generated assets belong in the publishable directory.
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir(parents=True)
    (PUBLIC / "index.html").write_text(html)
    for asset in ["styles.css", "reading.js"]:
        shutil.copyfile(ROOT / asset, PUBLIC / asset)
    map_nodes = build_map(ROOT, PUBLIC, chapter_lookup, args.base_path)
    shutil.copyfile(SOURCE, PUBLIC / "cooperative-alignment.md")
    (ROOT / "build-manifest.json").write_text(json.dumps({
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "base_path": args.base_path,
        "source_sha256": hashlib.sha256(original.encode()).hexdigest(),
        "paragraphs": len(paragraphs),
        "words": total_words,
        "short_version_words": short_words,
        "argument_map_nodes": map_nodes,
        "chapters": manifest,
    }, indent=2) + "\n")
    print(f"Built {len(CHAPTERS)} chapters, {len(paragraphs)} paragraphs, {total_words:,} words → {PUBLIC}")


if __name__ == "__main__":
    main()
