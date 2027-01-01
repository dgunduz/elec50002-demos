#!/usr/bin/env python3
"""Sync all 16 ELEC50002 interactive HTML5 demos into demos_site/docs/ and
regenerate the Imperial landing portal (docs/index.html) plus ready-to-paste
Canvas LMS iframe embed snippets (../canvas_setup/demo_embed_snippets.md).

Usage:
    python3 demos_site/sync_demos.py
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SITE_DIR / "site_config.json"
DOCS_DIR = SITE_DIR / "docs"
DEMOS_OUT_DIR = DOCS_DIR / "demos"
CANVAS_SNIPPETS_PATH = SITE_DIR.parent / "canvas_setup" / "demo_embed_snippets.md"


def validate_demo_html(src: Path, content: str) -> list[str]:
    warnings: list[str] = []
    if re.search(r"blackboard", content, re.IGNORECASE):
        warnings.append(f"{src.name}: contains forbidden 'Blackboard' reference")
    if "<!DOCTYPE html>" not in content and "<!doctype html>" not in content:
        warnings.append(f"{src.name}: missing <!DOCTYPE html>")
    if "<script>" not in content or "</script>" not in content:
        warnings.append(f"{src.name}: missing <script>...</script>")
    return warnings


def build_index_html(cfg: dict) -> str:
    pillars = {p["id"]: p for p in cfg["pillars"]}
    demos = cfg["demos"]
    total = len(demos)
    updated_date = datetime.now(timezone.utc).strftime("%d %b %Y")

    # Build pillar filter buttons
    pillar_buttons = ['<button class="filter-btn active" data-pillar="all" type="button">All ' + str(total) + " Demos</button>"]
    for p in cfg["pillars"]:
        pillar_buttons.append(
            f'<button class="filter-btn" data-pillar="{p["id"]}" type="button">{html.escape(p["name"])}</button>'
        )

    # Build pillar sections and cards
    sections_html: list[str] = []
    for p in cfg["pillars"]:
        pid = p["id"]
        p_demos = [d for d in demos if d["pillar"] == pid]
        if not p_demos:
            continue
        cards_html: list[str] = []
        for d in p_demos:
            lec = d["lecture"]
            week = d["week"]
            title_esc = html.escape(d["title"])
            summary_esc = html.escape(d["summary"])
            href = f'demos/{d["filename"]}'
            search_blob = html.escape(
                f'lecture {lec} l{lec} week {week} {d["title"]} {d["summary"]} {" ".join(d["tags"])}'.lower()
            )
            badge_html = ""
            if d.get("badge"):
                badge_html = f'<span class="feat-badge">{html.escape(d["badge"])}</span>'
            tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in d["tags"])
            cards_html.append(
                f"""      <article class="demo-card" data-pillar="{pid}" data-search="{search_blob}">
        <div class="card-top">
          <div class="lec-meta">
            <span class="lec-pill" style="background:{p["accent"]};">Lecture {lec}</span>
            <span class="week-label">Week {week}</span>
          </div>
          {badge_html}
        </div>
        <h3>{title_esc}</h3>
        <p class="card-desc">{summary_esc}</p>
        <div class="tag-row">{tags_html}</div>
        <div class="card-actions">
          <a class="launch-btn" href="{href}">Launch Visualizer &rarr;</a>
        </div>
      </article>"""
            )
        sections_html.append(
            f"""  <section class="pillar-section" data-pillar="{pid}">
    <div class="pillar-head" style="border-left-color:{p["accent"]};">
      <h2>{html.escape(p["name"])}</h2>
      <span class="pillar-range">{html.escape(p["range"])}</span>
    </div>
    <div class="card-grid">
{chr(10).join(cards_html)}
    </div>
  </section>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>{html.escape(cfg["course_code"])}: {html.escape(cfg["course_title"])} — Interactive Visualizers | {html.escape(cfg["institution"])}</title>
<style>
  :root {{
    --navy: #002147;
    --blue: #003E74;
    --cyan: #0091D4;
    --ice: #EFF6FF;
    --bg: #F8FAFC;
    --card: #FFFFFF;
    --slate: #1E293B;
    --muted: #64748B;
    --border: #CBD5E1;
    --teal: #0F766E;
    --amber: #B45309;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--slate);
    line-height: 1.5;
  }}
  header {{
    background: linear-gradient(125deg, var(--navy) 0%, #002D5E 68%, var(--blue) 100%);
    color: #fff;
    border-bottom: 4px solid var(--cyan);
    padding: 26px 24px 24px;
    position: relative;
    overflow: hidden;
  }}
  .header-inner {{
    max-width: 1160px;
    margin: 0 auto;
    position: relative;
    z-index: 2;
  }}
  .header-wave {{
    position: absolute;
    right: -20px;
    top: 50%;
    transform: translateY(-50%);
    width: 420px;
    height: 140px;
    opacity: 0.16;
    pointer-events: none;
  }}
  .brand-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 10px;
  }}
  .wordmark {{
    font-size: 1.15rem;
    font-weight: 800;
    letter-spacing: 0.1em;
  }}
  .wordmark span {{
    color: #93C5FD;
    font-weight: 400;
    letter-spacing: 0.01em;
    font-size: 0.88rem;
    margin-left: 10px;
  }}
  .module-pill {{
    background: var(--cyan);
    color: #fff;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 4px 11px;
    border-radius: 4px;
    letter-spacing: 0.04em;
  }}
  header h1 {{
    font-size: clamp(1.45rem, 2.6vw, 1.95rem);
    font-weight: 800;
    letter-spacing: -0.01em;
    margin-bottom: 6px;
  }}
  header p.subtitle {{
    color: #CBD5E1;
    max-width: 780px;
    font-size: 0.95rem;
  }}
  .toolbar-wrap {{
    background: #fff;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 10;
  }}
  .toolbar {{
    max-width: 1160px;
    margin: 0 auto;
    padding: 12px 24px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }}
  .filter-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }}
  .filter-btn {{
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--navy);
    padding: 6px 11px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .filter-btn:hover {{
    border-color: var(--cyan);
    background: var(--ice);
  }}
  .filter-btn.active {{
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }}
  .search-input {{
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 0.86rem;
    min-width: 230px;
    color: var(--slate);
    background: var(--bg);
  }}
  .search-input:focus {{
    outline: none;
    border-color: var(--cyan);
    background: #fff;
    box-shadow: 0 0 0 3px rgba(0, 145, 212, 0.14);
  }}
  main {{
    max-width: 1160px;
    margin: 22px auto 44px;
    padding: 0 24px;
  }}
  .pillar-section {{
    margin-bottom: 30px;
  }}
  .pillar-section.hidden {{
    display: none;
  }}
  .pillar-head {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    border-left: 4px solid var(--navy);
    padding-left: 12px;
    margin-bottom: 14px;
  }}
  .pillar-head h2 {{
    font-size: 1.12rem;
    color: var(--navy);
    font-weight: 800;
  }}
  .pillar-range {{
    font-size: 0.82rem;
    color: var(--muted);
    font-weight: 600;
  }}
  .card-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 16px;
  }}
  .demo-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 1px 3px rgba(0, 33, 71, 0.05);
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
  }}
  .demo-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(0, 33, 71, 0.1);
    border-color: var(--cyan);
  }}
  .demo-card.hidden {{
    display: none;
  }}
  .card-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .lec-meta {{
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .lec-pill {{
    color: #fff;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 4px;
    letter-spacing: 0.02em;
  }}
  .week-label {{
    font-size: 0.76rem;
    color: var(--muted);
    font-weight: 600;
  }}
  .feat-badge {{
    font-size: 0.71rem;
    font-weight: 700;
    color: var(--teal);
    background: #F0FDFA;
    border: 1px solid #99F6E4;
    padding: 2px 8px;
    border-radius: 999px;
  }}
  .demo-card h3 {{
    font-size: 1rem;
    color: var(--navy);
    margin-bottom: 6px;
    line-height: 1.3;
  }}
  .card-desc {{
    font-size: 0.85rem;
    color: #475569;
    margin-bottom: 12px;
    flex: 1;
  }}
  .tag-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 14px;
  }}
  .tag {{
    font-size: 0.72rem;
    color: var(--blue);
    background: var(--ice);
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: 600;
  }}
  .card-actions {{
    display: flex;
    align-items: center;
  }}
  .launch-btn {{
    display: inline-block;
    width: 100%;
    text-align: center;
    background: var(--navy);
    color: #fff;
    text-decoration: none;
    font-size: 0.85rem;
    font-weight: 700;
    padding: 8px 12px;
    border-radius: 6px;
    transition: background 0.15s ease;
  }}
  .launch-btn:hover {{
    background: var(--cyan);
  }}
  .empty-state {{
    display: none;
    text-align: center;
    padding: 40px 20px;
    color: var(--muted);
    background: #fff;
    border: 1px dashed var(--border);
    border-radius: 8px;
  }}
  footer {{
    border-top: 1px solid var(--border);
    background: #fff;
    padding: 18px 24px;
    text-align: center;
    font-size: 0.82rem;
    color: var(--muted);
  }}
  @media (max-width: 640px) {{
    .search-input {{ width: 100%; min-width: 0; }}
    .card-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<header>
  <svg class="header-wave" viewBox="0 0 420 140" fill="none" aria-hidden="true">
    <path d="M0 70 Q26 10 52 70 T104 70 T156 70 T208 70 T260 70 T312 70 T364 70 T420 70" stroke="#0091D4" stroke-width="3"/>
    <path d="M0 70 Q35 28 70 70 T140 70 T210 70 T280 70 T350 70 T420 70" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="5 5"/>
  </svg>
  <div class="header-inner">
    <div class="brand-row">
      <div class="wordmark">IMPERIAL <span>{html.escape(cfg["department"])}</span></div>
      <div class="module-pill">{html.escape(cfg["course_code"])} &middot; {html.escape(cfg["term"])}</div>
    </div>
    <h1>{html.escape(cfg["course_title"])}: Interactive HTML5 Visualizers</h1>
    <p class="subtitle">Zero-install browser labs paired with all {total} lectures&mdash;drag sliders, test edge cases, and build physical intuition alongside the mathematics. Runs directly in your browser or embedded inside Canvas.</p>
  </div>
</header>

<div class="toolbar-wrap">
  <div class="toolbar">
    <div class="filter-group" role="tablist" aria-label="Filter by module pillar">
      {" ".join(pillar_buttons)}
    </div>
    <input id="searchBox" class="search-input" type="search" placeholder="Search demos (e.g. QAM, OFDM, Shannon)..." aria-label="Search interactive demos" />
  </div>
</div>

<main>
{chr(10).join(sections_html)}
  <div id="emptyState" class="empty-state">No demos match your search. Clear the filter to view all {total} visualizers.</div>
</main>

<footer>
  <strong>{html.escape(cfg["institution"])}</strong> &middot; {html.escape(cfg["course_code"])}: {html.escape(cfg["course_title"])} ({html.escape(cfg["instructor"])}) &middot; Updated {updated_date}
</footer>

<script>
(function () {{
  const buttons = document.querySelectorAll('.filter-btn');
  const searchBox = document.getElementById('searchBox');
  const cards = document.querySelectorAll('.demo-card');
  const sections = document.querySelectorAll('.pillar-section');
  const emptyState = document.getElementById('emptyState');
  let activePillar = 'all';

  function applyFilters() {{
    const q = searchBox.value.trim().toLowerCase();
    let visibleCount = 0;
    cards.forEach((card) => {{
      const matchPillar = activePillar === 'all' || card.dataset.pillar === activePillar;
      const matchQuery = !q || card.dataset.search.includes(q);
      const show = matchPillar && matchQuery;
      card.classList.toggle('hidden', !show);
      if (show) visibleCount += 1;
    }});
    sections.forEach((sec) => {{
      const anyVisible = sec.querySelectorAll('.demo-card:not(.hidden)').length > 0;
      sec.classList.toggle('hidden', !anyVisible);
    }});
    emptyState.style.display = visibleCount === 0 ? 'block' : 'none';
  }}

  buttons.forEach((btn) => {{
    btn.addEventListener('click', () => {{
      buttons.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      activePillar = btn.dataset.pillar;
      applyFilters();
    }});
  }});
  searchBox.addEventListener('input', applyFilters);
}})();
</script>
</body>
</html>
"""


def build_canvas_snippets_md(cfg: dict) -> str:
    base_url = cfg["base_url"].rstrip("/")
    lines: list[str] = [
        f'# {cfg["course_code"]} Canvas LMS Embed Snippets (All {len(cfg["demos"])} Interactive Demos)',
        "",
        "Generated automatically by `demos_site/sync_demos.py` from `demos_site/site_config.json`.",
        "",
        f"**Current `base_url`:** `{base_url}`",
        "",
        "> **First-time setup:** After enabling GitHub Pages (or uploading `demos_site/docs/` to Imperial web space), set your live HTTPS URL in `demos_site/site_config.json` and run `./demos_site/update_site.sh` to regenerate every URL below automatically.",
        "",
        "### Two Ways to Add a Demo in Canvas",
        "1. **Embed inside a Canvas Page (Recommended):** Open a Canvas Page (either the Lecture Overview page or a dedicated `Lecture N: Interactive Demo` page), switch to the **Raw HTML Editor (`</>`)**, and paste the snippet below.",
        "2. **Module External URL item:** In **Modules**, click `+` -> **External URL**, paste the direct HTTPS demo URL, and leave **Load in a new tab** unchecked so Canvas displays it inline.",
        "",
        f"**All-Demos Portal URL:** `{base_url}/`",
        "",
        "---",
        "",
    ]

    for d in cfg["demos"]:
        lec = d["lecture"]
        week = d["week"]
        url = f'{base_url}/demos/{d["filename"]}'
        height = d.get("iframe_height", 860)
        allow_attr = ' allow="microphone"' if d.get("allow_microphone") else ""
        title_esc = html.escape(f'Lecture {lec} Interactive Demo: {d["title"]}')

        snippet = f"""<div style="max-width: 1080px; margin: 1rem 0; font-family: inherit;">
  <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; padding: 0.65rem 1rem; background-color: #002147; color: #ffffff; border-radius: 8px 8px 0 0; border-bottom: 3px solid #0091D4;">
    <span style="font-weight: 600; font-size: 0.95em;">Interactive Visualizer &middot; Lecture {lec}: {html.escape(d["title"])}</span>
    <a href="{url}" target="_blank" rel="noopener" style="display: inline-block; background-color: #0091D4; color: #ffffff; text-decoration: none; padding: 0.3rem 0.75rem; border-radius: 4px; font-size: 0.85em; font-weight: 600;">Open Full Screen &#8599;</a>
  </div>
  <iframe src="{url}" width="100%" height="{height}" style="border: 1px solid #cbd5e1; border-top: 0; border-radius: 0 0 8px 8px; display: block; background-color: #f8fafc;"{allow_attr} title="{title_esc}"></iframe>
</div>"""

        lines.extend(
            [
                f'## Lecture {lec} (Week {week}): {d["title"]}',
                f"- **Direct URL:** `{url}`",
                f'- **Source file:** `revised_lectures/lecture_{lec}/{d["filename"]}`',
                "",
                "```html",
                snippet,
                "```",
                "",
            ]
        )

    return "\n".join(lines)


def main() -> int:
    if not CONFIG_PATH.exists():
        print(f"ERROR: Missing config {CONFIG_PATH}", file=sys.stderr)
        return 1

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DEMOS_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Ensure .nojekyll and robots.txt (low-visibility: discourage search indexing)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")

    noindex_tag = '<meta name="robots" content="noindex, nofollow, noarchive">'
    expected_files: set[str] = set()
    all_warnings: list[str] = []

    for d in cfg["demos"]:
        src = (SITE_DIR / d["source"]).resolve()
        if not src.exists():
            print(f"ERROR: Source demo not found: {src}", file=sys.stderr)
            return 1
        content = src.read_text(encoding="utf-8")
        all_warnings.extend(validate_demo_html(src, content))
        # Inject noindex meta tag into published copy only (source files stay untouched)
        if 'name="robots"' not in content:
            if "<head>" in content:
                content = content.replace("<head>", f"<head>\n{noindex_tag}", 1)
            elif "<HEAD>" in content:
                content = content.replace("<HEAD>", f"<HEAD>\n{noindex_tag}", 1)
        dst = DEMOS_OUT_DIR / d["filename"]
        dst.write_text(content, encoding="utf-8")
        expected_files.add(d["filename"])

    # Remove stale demo HTML files no longer in config
    for existing in DEMOS_OUT_DIR.glob("*.html"):
        if existing.name not in expected_files:
            existing.unlink()
            print(f"Removed stale demo: {existing.name}")

    # Write landing page
    index_path = DOCS_DIR / "index.html"
    index_path.write_text(build_index_html(cfg), encoding="utf-8")

    # Write Canvas embed snippets
    CANVAS_SNIPPETS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CANVAS_SNIPPETS_PATH.write_text(build_canvas_snippets_md(cfg), encoding="utf-8")

    print(f"Synced {len(expected_files)} demos -> {DEMOS_OUT_DIR}")
    print(f"Generated portal     -> {index_path}")
    print(f"Generated snippets   -> {CANVAS_SNIPPETS_PATH}")

    if all_warnings:
        print("\nWARNINGS:", file=sys.stderr)
        for w in all_warnings:
            print(f"  - {w}", file=sys.stderr)
        return 1

    print("Validation: OK (0 Blackboard refs, valid HTML5/JS across all demos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
