# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Repo `knedle/poe1` = všechny statické pomůcky pro Path of Exile 1 na GitHub Pages `https://knedle.github.io/poe1/`. Lokální složka se jmenuje stejně (`poe1/`, dřív `poe-vendor/`).

| Cesta | URL | Co to je |
|---|---|---|
| `index.html` + `_layouts/default.html` | `/poe1/` | rozcestník: dlaždice „Stránky“ (tady) a „Jinde“ (Render, PoE2 na 3tecky); `README.md` je jen pro GitHub a nepublikuje se |
| `vendor-prices.html` | `/poe1/vendor-prices.html` | přepočet měn přes vendor kurzy |
| `armour/` | `/poe1/armour/` | seznam armour základů s filtrem, data v `armour/json/` (ručně udržovaná, dřív `poe-armour.3tecky.cz`, na 3tecky zůstává jen přesměrování) |
| `heist/` | `/poe1/heist/` | Heist brooch helper, vlastní `heist/CLAUDE.md` |
| `debuff/` | `/poe1/debuff/` | ikonkový přehled debuffů, vlastní `debuff/CLAUDE.md` |
| `nav.js` | – | společná lišta odkazů nahoře na všech stránkách (pole `LINKS`) |
| `tools/` | – | společné čtení herních dat: `bundle.py`, `datc.py`, `poeindex.py` |

- Nová pomůcka = nová podsložka s `index.html` (bez Jekyll front matteru → kopíruje se beze změny), řádek v `LINKS` v `nav.js`, dlaždice v `index.html` (a řádek v `README.md`), interní soubory (`CLAUDE.md`, `README.md`, `tools/`, `docs/`) do `exclude` v `_config.yml` – jinak je Jekyll publikuje (`.md` i bez front matteru vyrenderuje jako stránku).
- Názvy souborů a složek nezačínat `_` ani `.` (Jekyll je nepublikuje).
- Lokálně: `python -m http.server 8000` z kořene repa (stránky čtou JSON přes `fetch`, `file://` nejde). Rozcestník lokálně nevypadá jako na webu (Jekyll se neprovádí).
- `heist/` a `debuff/` byly samostatná repa, převzatá i s historií (`git subtree`). Repa `knedle/poe-heist` a `knedle/poe1-debuff` teď obsahují jen přesměrování sem; nová práce jen tady.
