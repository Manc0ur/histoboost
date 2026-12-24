# histoboost
Boost je geschiedenisresultaat. Voor eeuwig en altijd gratis.

## Bronbestand en bouwen
- `work.html` is het bronbestand (met de verborgen testonderdelen aan).
- `bash build.sh test` of `bash build.sh live` maakt `site/index.html` en `site/version.json`. Live zet de verborgen onderdelen uit.
- Op de site staat `index.html` en `version.json` in de hoofdmap: kopieer ze na het bouwen uit `site/`.
- De examenvragen, bronnen, hints en herschreven bronnen staan in `data/ex.json` (niet meer in `work.html`). Pas ze daar aan. `build.sh` maakt er met `exmeta.py` het register voor de menu's van.
- `img/` bevat de portretten, bronfoto's en rijkenkaarten. Zet `data/` en `img/` altijd mee op de site.
