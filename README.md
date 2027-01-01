# ELEC50002 Interactive Visualizers

Companion HTML5 teaching visualizers for **ELEC50002: Communications** (Imperial College London, EEE), intended for embedded course use via Canvas.

- Published static files: `docs/` (`robots.txt` + `noindex` enabled)
- Configuration: `site_config.json`
- Update & publish from parent workspace:
  ```bash
  ./demos_site/update_site.sh --serve                 # Local preview
  ./demos_site/update_site.sh --push "Update message" # Sync, commit & push
  ```
