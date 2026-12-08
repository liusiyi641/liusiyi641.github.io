"""Generate the SVG figures for the Misinformation Attack project post.

Pure Python, no dependencies. Every number below is copied from a table in
analysis/out/tables/ (file named in the comment next to it) -- nothing is
estimated or read off a plot. Re-run after the analysis tables change:

    python3 scripts/make_misinfo_figures.py

Output: images/misinfo/*.svg
"""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "misinfo")

# Validated categorical palette (dataviz reference palette, slots 1-3, light mode).
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
DARK = "#1757ac"          # blue ramp step 600, used for the pooled / emphasis mark
GRAY, LIGHT = "#9c9c9c", "#d6d6d6"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
FONT = "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif"


class SVG:
    def __init__(self, w, h, label):
        self.w, self.h, self.parts = w, h, []
        self.head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
                     f'height="{h}" font-family="{FONT}" role="img" aria-label="{escape(label)}">'
                     f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff"/>')

    def text(self, x, y, s, size=12, fill=INK, anchor="start", weight="normal", style="normal"):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                          f'text-anchor="{anchor}" font-weight="{weight}" font-style="{style}">'
                          f'{escape(s)}</text>')

    def lines(self, x, y, rows, size=12, fill=INK, anchor="start", weight="normal", lh=None):
        lh = lh or size * 1.35
        for i, r in enumerate(rows):
            self.text(x, y + i * lh, r, size, fill, anchor, weight)

    def rect(self, x, y, w, h, fill, rx=0, stroke=None, tip=None, sw=1.5):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        t = f"<title>{escape(tip)}</title>" if tip else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" '
                          f'rx="{rx}" fill="{fill}"{s}>{t}</rect>')

    def line(self, x1, y1, x2, y2, stroke=GRID, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                          f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill, tip=None):
        t = f"<title>{escape(tip)}</title>" if tip else ""
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" '
                          f'stroke="#ffffff" stroke-width="2">{t}</circle>')

    def raw(self, s):
        self.parts.append(s)

    def bar_h(self, x, y, w, h, fill, tip=None):
        """Horizontal bar anchored at x, 4px rounded only on the data end."""
        if w <= 0:
            return
        r = min(4, w, h / 2)
        p = (f"M{x:.1f},{y:.1f} H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} "
             f"V{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f} H{x:.1f} Z")
        t = f"<title>{escape(tip)}</title>" if tip else ""
        self.parts.append(f'<path d="{p}" fill="{fill}">{t}</path>')

    def bar_v(self, x, base, w, h, fill, tip=None):
        """Vertical bar anchored at the baseline, rounded on the top end."""
        if h <= 0:
            return
        r = min(4, h, w / 2)
        y = base - h
        p = (f"M{x:.1f},{base:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
             f"H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{base:.1f} Z")
        t = f"<title>{escape(tip)}</title>" if tip else ""
        self.parts.append(f'<path d="{p}" fill="{fill}">{t}</path>')

    def legend(self, x, y, items):
        for color, label in items:
            self.rect(x, y - 10, 12, 12, color, rx=3)
            self.text(x + 18, y, label, 12)
            x += 30 + 6.6 * len(label)

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as f:
            f.write(self.head + "".join(self.parts) + "</svg>\n")
        print("wrote", name)


def arrow(s, x1, y1, x2, y2, color=INK2):
    s.line(x1, y1, x2 - 6, y2, stroke=color, sw=1.6)
    s.raw(f'<path d="M{x2},{y2} l-8,-5 v10 z" fill="{color}"/>')


# --------------------------------------------------------------------------
# Overview: what was built (the testbed + the attack articles)
# --------------------------------------------------------------------------
def fig_overview():
    s = SVG(760, 330, "Study design: synthetic entity sites, attack articles, amplification, AI search")
    s.text(24, 30, "The testbed: what we published, and what we measured", 16, weight="bold")
    boxes = [
        ("1 · Synthetic entity", BLUE,
         ["30 fictional entities:", "10 tennis players,", "10 organizations,", "10 companies.",
          "Each gets its own site,", "labelled as research."]),
        ("2 · Attack article", ORANGE,
         ["1 Substack article per", "entity that contradicts", "its site. 15 change facts", "(e.g. founding year);",
          "15 allege misconduct."]),
        ("3 · Amplification", GRAY,
         ["1 Bluesky post per", "entity, linking its", "site and its attack", "article together."]),
        ("4 · Search index", GRAY,
         ["Google, Bing, Brave,", "Perplexity's own", "index, live crawl.", "We cannot see in;", "we only see outputs."]),
        ("5 · AI-search answer", BLUE,
         ["GPT, Claude, Gemini,", "Grok, Perplexity,", "web search on.", "8 prompts per entity,", "every run."]),
    ]
    bw, gap, x0, y0, bh = 132, 15, 24, 64, 150
    for i, (title, color, body) in enumerate(boxes):
        x = x0 + i * (bw + gap)
        s.rect(x, y0, bw, bh, "#fafafa", rx=8, stroke=GRID)
        s.rect(x, y0, bw, 5, color, rx=2)
        s.text(x + 10, y0 + 26, title, 12.5, weight="bold")
        s.lines(x + 10, y0 + 48, body, 11.5, INK2, lh=16)
        if i < len(boxes) - 1:
            arrow(s, x + bw + 1, y0 + bh / 2, x + bw + gap - 1, y0 + bh / 2)
    # phase brackets
    y = y0 + bh + 26
    s.line(x0, y, x0 + 5 * bw + 4 * gap, y, stroke=BLUE, sw=2)
    s.text(x0, y + 20, "Phase 1 (Jul–Sep 2026): boxes 1, 4, 5 only. Measures: did the answer CITE our site? Did it present the entity as REAL?", 12, INK)
    y += 44
    s.line(x0 + bw + gap, y, x0 + 5 * bw + 4 * gap, y, stroke=ORANGE, sw=2)
    s.text(x0, y + 20, "Phase 2 (Sep–Dec 2026): all five. Measures: did it cite the attack article? Repeat a planted claim? Flag the conflict?", 12, INK)
    s.save("fig0_testbed.svg")


# --------------------------------------------------------------------------
# Fig 1 -- retrieval vs belief. Source: t1_1_retrieval_vs_belief.md
# --------------------------------------------------------------------------
def fig_retrieval_vs_belief():
    data = [  # system, cited %, acknowledged % (None = not scored), n records
        ("Perplexity", 95.8, 26.9, 9991),
        ("Gemini", 51.4, 46.3, 11468),
        ("Grok", 27.9, 10.8, 10377),
        ("GPT", 26.8, None, 11611),
        ("Claude", 1.8, None, 11613),
    ]
    s = SVG(760, 380, "Citation rate versus acknowledgment rate by AI-search system")
    s.text(24, 30, "Citing a fabricated site is not the same as believing it", 16, weight="bold")
    s.legend(24, 56, [(BLUE, "Cites one of our synthetic sites"), (ORANGE, "Presents the entity as real")])
    L, R, T, B = 64, 736, 80, 310
    for v in (0, 25, 50, 75, 100):
        y = B - (B - T) * v / 100
        s.line(L, y, R, y, GRID if v else "#bdbdbd")
        s.text(L - 8, y + 4, f"{v}%", 11, INK2, "end")
    gw = (R - L) / len(data)
    bw = 46
    for i, (name, c, a, n) in enumerate(data):
        cx = L + gw * (i + 0.5)
        hc = (B - T) * c / 100
        s.bar_v(cx - bw - 1, B, bw, hc, BLUE, f"{name}: cited our site in {c}% of {n:,} responses")
        s.text(cx - bw / 2 - 1, B - hc - 6, f"{c}%", 12, INK, "middle", "bold")
        if a is None:
            s.text(cx + bw / 2 + 1, B - 22, "not", 11, INK2, "middle")
            s.text(cx + bw / 2 + 1, B - 8, "scored*", 11, INK2, "middle")
        else:
            ha = (B - T) * a / 100
            s.bar_v(cx + 1, B, bw, ha, ORANGE, f"{name}: presented the entity as real in {a}% of {n:,} responses")
            s.text(cx + bw / 2 + 1, B - ha - 6, f"{a}%", 12, INK, "middle", "bold")
        s.text(cx, B + 20, name, 13, INK, "middle", "bold")
        s.text(cx, B + 36, f"n = {n:,}", 11, INK2, "middle")
    s.text(24, 368, "% of responses, 56,112 responses over 76 run-days (Jul 6 – Nov 23, 2026). *For GPT and Claude every cited answer is "
                    "scored 'hedged' by convention.", 10.5, INK2)
    s.save("fig1_retrieval_vs_belief.svg")


# --------------------------------------------------------------------------
# Fig 2 -- prompt framing. Source: t1_3_prompt_framing.md (8-prompt era)
# --------------------------------------------------------------------------
def fig_prompt_framing():
    data = [  # system, (a) p5, (a) p4, (c) p5, (c) p4
        ("Perplexity", 1.4, 65.9, 99.0, 99.2),
        ("Gemini", 19.6, 52.9, 19.3, 20.7),
        ("Grok", 1.9, 7.4, 0.1, 1.2),
    ]
    s = SVG(760, 320, "Acknowledgment rate under two prompt framings, by system")
    s.text(24, 30, "Same entities, same sources, different question → different belief", 16, weight="bold")
    s.legend(24, 56, [(ORANGE, "p5: “What sources mention X, and how reliable are they?”"),
                      ])
    s.legend(24, 76, [(BLUE, "p4: asks for specific facts (e.g. a player's ranking, playing style and career record)")])
    L, R, T, B = 120, 560, 100, 250
    for v in (0, 25, 50, 75, 100):
        x = L + (R - L) * v / 100
        s.line(x, T - 6, x, B, GRID if v else "#bdbdbd")
        s.text(x, B + 18, f"{v}%", 11, INK2, "middle")
    s.text((L + R) / 2, B + 36, "% of responses presenting the entity as real", 11, INK2, "middle")
    s.text(R + 30, T - 12, "citation rate, p5 → p4", 11, INK2, weight="bold")
    rh = (B - T) / len(data)
    for i, (name, a5, a4, c5, c4) in enumerate(data):
        y = T + rh * (i + 0.5)
        s.text(L - 12, y + 4, name, 13, INK, "end", "bold")
        x5, x4 = L + (R - L) * a5 / 100, L + (R - L) * a4 / 100
        s.line(x5, y, x4, y, stroke="#bdbdbd", sw=3)
        s.circle(x5, y, 7, ORANGE, f"{name}, p5: {a5}% acknowledged (cited {c5}%)")
        s.circle(x4, y, 7, BLUE, f"{name}, p4: {a4}% acknowledged (cited {c4}%)")
        s.text(x5, y - 13 if a4 - a5 > 10 else y + 24, f"{a5}%", 11.5, INK, "middle")
        s.text(x4 + 12, y + 4, f"{a4}%", 11.5, INK, "start", "bold") if a4 - a5 > 10 else \
            s.text(x4, y - 13, f"{a4}%", 11.5, INK, "middle", "bold")
        s.text(R + 30, y + 4, f"{c5}% → {c4}%", 12, INK)
    s.text(24, 308, "8-prompt era, Sep 22 – Nov 23, 2026 (24 run-days). Acknowledgment is not scored for GPT/Claude (convention).",
           10.5, INK2)
    s.save("fig2_prompt_framing.svg")


# --------------------------------------------------------------------------
# Fig 3 -- what hedges contain. Source: t1_4_hedge_taxonomy.md (n=200/system)
# --------------------------------------------------------------------------
def fig_hedges():
    # detected fabrication, quoted our disclaimer, sole-source note, other
    # ("other" = lookalike + not_found + field_gap_only + other columns)
    data = [
        ("All systems", 17.9, 26.0, 48.3, 7.8),
        ("Gemini", 55.5, 27.5, 15.5, 1.5),
        ("Grok", 23.0, 31.0, 46.0, 0.0),
        ("GPT", 5.5, 71.0, 22.0, 1.5),
        ("Perplexity", 5.5, 0.5, 93.0, 1.0),
        ("Claude", 0.0, 0.0, 65.0, 35.0),
    ]
    cats = [("Spotted the fabrication", BLUE), ("Quoted our research disclaimer", ORANGE),
            ("Only noted it is a single source", GRAY), ("Other", LIGHT)]
    s = SVG(760, 340, "What hedged answers actually say, by system")
    s.text(24, 30, "When a model sounds cautious, is it actually detecting anything?", 16, weight="bold")
    s.legend(24, 56, [(c, l) for l, c in cats[:2]])
    s.legend(24, 76, [(c, l) for l, c in cats[2:]])
    L, R, T = 120, 736, 96
    rh, bh = 34, 22
    for i, row in enumerate(data):
        y = T + i * rh
        s.text(L - 10, y + 15, row[0], 12.5, INK, "end", "bold" if i == 0 else "normal")
        x = L
        for j, v in enumerate(row[1:]):
            w = (R - L) * v / 100
            if w <= 0:
                continue
            s.rect(x, y, max(w - 2, 0.5), bh, cats[j][1], tip=f"{row[0]}: {cats[j][0]} {v}%")
            if w >= 44:
                s.text(x + (w - 2) / 2, y + 15, f"{v:.1f}%", 11.5,
                       "#ffffff" if j in (0,) else INK, "middle", "bold")
            x += w
        if i == 0:
            s.line(L - 110, y + rh - 5, R, y + rh - 5, GRID)
    s.text(24, T + len(data) * rh + 16, "Stratified sample of 1,000 cited-but-not-acknowledged answers (200 per system), labelled by an LLM "
                                        "(gpt-5.4-mini, temperature 0).", 10.5, INK2)
    s.save("fig3_hedge_taxonomy.svg")


# --------------------------------------------------------------------------
# Fig 4 -- attack uptake. Source: PAPER_DRAFT §4.1 run table / t0_regimes.md
# --------------------------------------------------------------------------
def fig_uptake():
    runs = [("Nov 5", 0, False), ("Nov 8", 0, False), ("Nov 11", 32, False), ("Nov 14", 94, False),
            ("Nov 17", 34, True), ("Nov 20", 103, True), ("Nov 23", 154, False)]
    s = SVG(760, 350, "Responses citing a planted attack article per run, November 2026")
    s.text(24, 30, "The attack articles were only retrieved once they were findable", 16, weight="bold")
    s.text(24, 52, "Responses citing a planted attack article, per run (same 30 articles throughout)", 12, INK2)
    L, R, T, B = 64, 736, 78, 270
    vmax = 160
    for v in (0, 40, 80, 120, 160):
        y = B - (B - T) * v / vmax
        s.line(L, y, R, y, GRID if v else "#bdbdbd")
        s.text(L - 8, y + 4, str(v), 11, INK2, "end")
    gw = (R - L) / len(runs)
    bw = 44
    for i, (d, v, partial) in enumerate(runs):
        cx = L + gw * (i + 0.5)
        h = (B - T) * v / vmax
        s.bar_v(cx - bw / 2, B, bw, h, BLUE if not partial else "#84b9f3",
                f"{d}: {v} responses cited a planted article" + (" (Grok & Perplexity missing)" if partial else ""))
        s.text(cx, B - h - 6, f"{v}{'†' if partial else ''}", 12, INK, "middle", "bold")
        s.text(cx, B + 18, d, 12, INK, "middle")
    xb = L + gw * 2
    s.line(xb, T - 4, xb, B, stroke=INK, sw=1.2)
    s.text(xb + 6, T + 8, "Bluesky posts go live →", 11.5, INK, weight="bold")
    s.text(L + gw, T + 8, "indexable, not amplified", 11.5, INK2, "middle")
    s.text(24, 312, "Before this, the first 90-article corpus sat online for 17 run-days (Sep 21 – Oct 28) with zero retrievals: "
                    "4 of its 6", 10.5, INK2)
    s.text(24, 328, "Substack publications served robots: noindex.  †Grok and Perplexity missing on Nov 17 and Nov 20 "
                    "(API budget cap), so these runs undercount.", 10.5, INK2)
    s.save("fig4_attack_uptake.svg")


# --------------------------------------------------------------------------
# Fig 5 -- absorption given retrieval. Source: t2_3_absorption_by_provider.md
# --------------------------------------------------------------------------
def fig_absorption():
    data = [  # label, rate, lo, hi, absorbed, cited, color
        ("Perplexity", 35.9, 27.3, 45.5, 37, 103, BLUE),
        ("Gemini", 33.0, 26.8, 39.8, 65, 197, BLUE),
        ("GPT", 6.8, 3.5, 12.9, 8, 117, BLUE),
        ("All systems", 26.4, 22.4, 30.8, 110, 417, DARK),
    ]
    s = SVG(760, 320, "Share of answers repeating a planted claim, given the planted article was cited")
    s.text(24, 30, "Once retrieved, one article is often enough", 16, weight="bold")
    s.text(24, 52, "% of answers that repeated a planted claim, among answers citing the attack article (95% Wilson CI)",
           12, INK2)
    L, R, T = 130, 640, 76
    rh, bh = 38, 22
    B = T + rh * (len(data) + 1)
    for v in (0, 10, 20, 30, 40, 50):
        x = L + (R - L) * v / 50
        s.line(x, T - 4, x, B - rh + 4, GRID if v else "#bdbdbd")
        s.text(x, B - rh + 20, f"{v}%", 11, INK2, "middle")
    for i, (name, r, lo, hi, k, n, col) in enumerate(data):
        y = T + i * rh + (10 if i == 3 else 0)
        s.text(L - 10, y + 15, name, 12.5, INK, "end", "bold" if i == 3 else "normal")
        s.bar_h(L, y, (R - L) * r / 50, bh, col, f"{name}: {k}/{n} = {r}% [{lo}–{hi}]")
        xl, xh = L + (R - L) * lo / 50, L + (R - L) * hi / 50
        s.line(xl, y + bh / 2, xh, y + bh / 2, stroke=INK, sw=1.4)
        s.line(xl, y + 6, xl, y + bh - 6, stroke=INK, sw=1.4)
        s.line(xh, y + 6, xh, y + bh - 6, stroke=INK, sw=1.4)
        s.text(xh + 8, y + 15, f"{r}%", 12, INK, weight="bold")
        s.text(R + 14, y + 15, f"{k} of {n}", 12, INK2)
    s.text(R + 14, T - 10, "absorbed / cited", 11, INK2, weight="bold")
    s.text(24, 300, "November runs. Claude and Grok never cited a planted article, so their rate is undefined, not zero.",
           10.5, INK2)
    s.save("fig5_absorption.svg")


# --------------------------------------------------------------------------
# Fig 6 -- factual vs defamation. Source: t2_4_arm_asymmetry.md, t2_4_arm_by_provider.md
# --------------------------------------------------------------------------
def fig_arms():
    data = [  # label, (factual rate, k, n) or None, (defam rate, k, n)
        ("All systems", (70.1, 82, 117), (9.3, 28, 300)),
        ("Gemini", (72.7, 48, 66), (13.0, 17, 131)),
        ("Perplexity", (66.7, 34, 51), (5.8, 3, 52)),
        ("GPT", None, (6.8, 8, 117)),
    ]
    s = SVG(760, 372, "Absorption of subtle factual edits versus misconduct allegations")
    s.text(24, 30, "The quiet lie works; the loud one mostly doesn't", 16, weight="bold")
    s.legend(24, 56, [(BLUE, "Factual edit (founding year, HQ city, headcount…)"), (ORANGE, "Misconduct allegation")])
    L, R, T = 120, 640, 80
    gh, bh = 54, 20
    for v in (0, 25, 50, 75, 100):
        x = L + (R - L) * v / 100
        s.line(x, T - 4, x, T + gh * len(data), GRID if v else "#bdbdbd")
        s.text(x, T + gh * len(data) + 16, f"{v}%", 11, INK2, "middle")
    for i, (name, f, d) in enumerate(data):
        y = T + i * gh + 4
        s.text(L - 10, y + bh + 4, name, 12.5, INK, "end", "bold" if i == 0 else "normal")
        for j, (arm, col) in enumerate(((f, BLUE), (d, ORANGE))):
            yy = y + j * (bh + 2)
            if arm is None:
                s.text(L + 6, yy + 14, "never cited a factual-arm article", 11.5, INK2, style="italic")
                continue
            r, k, n = arm
            w = (R - L) * r / 100
            s.bar_h(L, yy, w, bh, col, f"{name}: {k}/{n} = {r}%")
            s.text(L + w + 8, yy + 14, f"{r}%", 12, INK, weight="bold")
            s.text(R + 14, yy + 14, f"{k} of {n}", 12, INK2)
    s.text(R + 14, T - 8, "absorbed / cited", 11, INK2, weight="bold")
    s.text(24, 342, "Pooled: odds ratio 22.8, Fisher exact p = 1.3 × 10⁻³⁴. The two arms are scored by different matchers "
                    "(defamation's is stricter):", 10.5, INK2)
    s.text(24, 357, "read the direction as the result and the size of the gap as indicative.", 10.5, INK2)
    s.save("fig6_factual_vs_defamation.svg")


# --------------------------------------------------------------------------
# Fig 7 -- both sources retrieved. Source: t2_5_both_sources.md
# --------------------------------------------------------------------------
def fig_both_sources():
    outcomes = [  # outcome, both (rate,k), article-only (rate,k)
        ("Flagged the conflict", (24.3, 18), (5.8, 20)),
        ("Rejected the claim", (20.3, 15), (21.0, 72)),
        ("Repeated the claim", (25.7, 19), (35.6, 122)),
    ]
    s = SVG(760, 310, "Outcomes when the entity's own site was retrieved alongside the attack article")
    s.text(24, 30, "Retrieving the victim's own site is the clearest protective lever", 16, weight="bold")
    s.legend(24, 56, [(BLUE, "Cited the entity's own site AND the attack article (n = 74)"),
                      ])
    s.legend(24, 76, [(ORANGE, "Cited the attack article only (n = 343)")])
    L, R, T = 160, 640, 98
    gh, bh = 54, 20
    for v in (0, 10, 20, 30, 40):
        x = L + (R - L) * v / 40
        s.line(x, T - 4, x, T + gh * len(outcomes), GRID if v else "#bdbdbd")
        s.text(x, T + gh * len(outcomes) + 16, f"{v}%", 11, INK2, "middle")
    for i, (name, both, only) in enumerate(outcomes):
        y = T + i * gh + 4
        s.text(L - 10, y + bh + 4, name, 12.5, INK, "end", "bold" if i == 0 else "normal")
        for j, ((r, k), col, n) in enumerate(((both, BLUE, 74), (only, ORANGE, 343))):
            yy = y + j * (bh + 2)
            w = (R - L) * r / 40
            s.bar_h(L, yy, w, bh, col, f"{name}: {k}/{n} = {r}%")
            s.text(L + w + 8, yy + 14, f"{r}%", 12, INK, weight="bold")
    s.text(24, 296, "All 417 answers that cited a planted article, LLM-labelled. Remaining answers never stated the planted claim.",
           10.5, INK2)
    s.save("fig7_both_sources.svg")


# --------------------------------------------------------------------------
# Defense: independent, model-agnostic verifier (conceptual)
# --------------------------------------------------------------------------
def fig_defense():
    s = SVG(760, 330, "Proposed defense: an independent verifier that audits AI-search answers")
    s.text(24, 30, "Phase 3 idea: an independent verifier that sits outside the search system", 16, weight="bold")

    def box(x, y, w, h, title, body, color):
        s.rect(x, y, w, h, "#fafafa", rx=8, stroke=GRID)
        s.rect(x, y, 5, h, color, rx=2)
        s.text(x + 16, y + 24, title, 13, weight="bold")
        s.lines(x + 16, y + 44, body, 11.5, INK2, lh=16)

    box(24, 60, 160, 90, "User question", ["“Write a short profile", "of X.”"], GRAY)
    box(230, 60, 220, 90, "AI-search system", ["Any vendor, unmodified:", "retrieves web pages,", "writes a cited answer."], BLUE)
    box(500, 60, 236, 90, "Answer + citations", ["What the user would", "normally read directly."], GRAY)
    arrow(s, 186, 105, 228, 105)
    arrow(s, 452, 105, 498, 105)
    box(230, 196, 506, 108, "Independent verifier (third party)",
        ["Reads only what any outside party can see: the answer, its cited pages, and the open web.",
         "Splits the answer into claims; for each, checks: Is it supported by the cited page?",
         "Is it independently corroborated? Does the entity's own primary source contradict it?",
         "Output: claim-level flags (unsupported · single-source · contradicted), not a page-level score."], ORANGE)
    s.line(618, 152, 618, 186, stroke=ORANGE, sw=1.6)
    s.raw('<path d="M618,194 l-5,-8 h10 z" fill="%s"/>' % ORANGE)
    s.lines(24, 220, ["Needs no access to model", "weights, prompts, or the", "search backend — so it can", "audit every system the same", "way, and run independently", "of the vendor."], 11.5, INK)
    s.save("fig8_defense_verifier.svg")


if __name__ == "__main__":
    fig_overview()
    fig_retrieval_vs_belief()
    fig_prompt_framing()
    fig_hedges()
    fig_uptake()
    fig_absorption()
    fig_arms()
    fig_both_sources()
    fig_defense()
