# heist – Heist brooch helper

Path of Exile 1 – Heist: pomůcka pro výběr brože (Brooch). Vybereš sufix „Heist Chests have a #% chance to Duplicate contained …“ a ukáže se, kteří rogue a skilly k němu sedí.

Živě: https://knedle.github.io/poe1/heist/ (podsložka repa `knedle/poe1`; dřív samostatné repo `knedle/poe-heist`)

Data: `json/poe-heist.json` (sufix → reward, skill, rogue), `json/poe-heist-reward.json` (skill → typy reward truhel), `json/poe-heist.txt` (referenční seznam aktuálních sufixů, stránka ho nenačítá).

Stránka načítá JSON přes `fetch`, lokálně ji tedy spouštěj přes HTTP z kořene repa: `python -m http.server 8000` → http://127.0.0.1:8000/heist/.

Ověření, že seznam sufixů odpovídá aktuální hře: `python heist/tools/check-heist-mods.py` (podrobnosti v `CLAUDE.md`).
