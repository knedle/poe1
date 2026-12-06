# poe-heist

Path of Exile 1 – Heist: pomůcka pro výběr brože (Brooch). Vybereš sufix „Heist Chests have a #% chance to Duplicate contained …“ a ukáže se, kteří rogue a skilly k němu sedí.

Živě: https://knedle.github.io/poe-heist/

Data: `json/poe-heist.json` (sufix → reward, skill, rogue), `json/poe-heist-reward.json` (skill → typy reward truhel), `json/poe-heist.txt` (referenční seznam aktuálních sufixů, stránka ho nenačítá).

Stránka načítá JSON přes `fetch`, lokálně ji tedy spouštěj přes HTTP: `python -m http.server 8000`.

Ověření, že seznam sufixů odpovídá aktuální hře: `python tools/check-heist-mods.py` (podrobnosti v `CLAUDE.md`).
