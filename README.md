# ELEC50002: Communications — Interactive Visualizers Website

Standalone static website hosting all **16 offline-capable HTML5/JavaScript visualizers** for Imperial College London's **ELEC50002: Communications**, ready to embed directly inside **Canvas** via `<iframe>`.

> **Privacy & Repo Safety:** This folder is its own isolated git repository containing **only** the public interactive visualizers (`docs/`). Private exams, homework solutions, and `lecture_*_solutions.pdf` stay completely outside this repository and can never be pushed accidentally.

---

## Folder Layout

- `docs/` — **The published static site** (served directly by GitHub Pages from `/docs`, or copyable to Imperial web space / Cloudflare Pages / Netlify):
  - `docs/index.html` — Imperial-branded searchable portal linking all 16 demos across the 4 course pillars.
  - `docs/demos/demo_*.html` — Synced copies of all 16 demos from `../revised_lectures/lecture_<N>/`.
  - `docs/.nojekyll` — Tells GitHub Pages to serve files raw without Jekyll processing.
- `site_config.json` — Single configuration file (`base_url` + titles, summaries, tags, and iframe heights for all 16 demos).
- `sync_demos.py` — Syncs edited demos from `../revised_lectures/`, rebuilds `docs/index.html`, and regenerates `../canvas_setup/demo_embed_snippets.md`.
- `update_site.sh` — One-command sync, local preview, and GitHub Pages publish script.

---

## First-Time Publish to GitHub Pages (2 Minutes)

1. **Create an empty GitHub repository** (e.g. `elec50002-demos` on [github.com/new](https://github.com/new) — do **not** check "Add a README").
2. **Push `demos_site/` from Terminal:**
   ```bash
   cd "demos_site"
   git remote add origin https://github.com/<YOUR-USERNAME>/elec50002-demos.git
   git push -u origin main
   ```
3. **Enable GitHub Pages:**
   - Open your repo on GitHub -> **Settings** -> **Pages**.
   - Under **Build and deployment**, select **Deploy from a branch**.
   - Choose **Branch: `main`** and **Folder: `/docs`**, then click **Save**.
   - Within ~1 minute your site will be live at `https://<YOUR-USERNAME>.github.io/elec50002-demos/`.
4. **Update your live URL once to generate ready-to-paste Canvas embeds:**
   - Replace `"base_url"` in `demos_site/site_config.json` with `https://<YOUR-USERNAME>.github.io/elec50002-demos`.
   - Run `./demos_site/update_site.sh` — all 16 Canvas `<iframe>` snippets in `canvas_setup/demo_embed_snippets.md` will immediately point to your live HTTPS URLs.

*(Hosting on Imperial web space, Cloudflare Pages, or Netlify instead? Simply upload or point the host at `demos_site/docs/` and set `"base_url"` in `site_config.json`.)*

---

## Easy Future Updates (1 Command!)

Whenever you edit **any** demo inside `revised_lectures/lecture_<N>/demo_*.html` (or update descriptions in `demos_site/site_config.json`):

```bash
# 1. Sync + preview locally at http://localhost:8000 (optional)
./demos_site/update_site.sh --serve

# 2. Sync + commit + push live to GitHub Pages
./demos_site/update_site.sh --push "Improved Lecture 3 comb-filter demo"
```

Because Canvas embeds the live HTTPS URL via `<iframe>`, **every embedded Canvas page updates automatically** as soon as GitHub Pages refreshes (~30–60 seconds)—no need to touch Canvas again!
