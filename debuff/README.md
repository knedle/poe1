# poe1-debuff

Path of Exile 1: ikonkový přehled debuffů (debuffy, curse, marky) ve dvou blocích – jak je vidí hráč u sebe a jak se ukazují u lišty života nepřítele. Po najetí myší (na mobilu klepnutím) se ukáže název a popis ze hry. Nahoře je vyhledávání (název i popis) a filtr podle hlavní barvy ikony (automaticky detekované).

Živě: https://knedle.github.io/poe1-debuff/

Data: `json/debuffs.json` + atlas ikon `img/icons.webp` a rámečky `img/frame-*.png`, vše vygenerované z klienta hry skriptem `tools/sync-from-game.py` (postup v `CLAUDE.md`).

Stránka načítá JSON přes `fetch`, lokálně ji tedy spouštěj přes HTTP: `python -m http.server 8000`.
