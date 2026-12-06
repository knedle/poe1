# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Podsložka `debuff/` repa `knedle/poe1` (GitHub Pages, `https://knedle.github.io/poe1/debuff/`; dřív samostatné repo `knedle/poe1-debuff`, teď jen přesměrování). Cesty níže jsou relativně k `debuff/`, příkazy se spouští odsud. Stránka: ikonkový přehled debuffů PoE1, bloky Player / Monster, tooltip s názvem a popisem, nahoře vyhledávání a filtr podle barvy ikony. Bez buildu; `index.html` načítá `json/debuffs.json` přes `fetch`, lokálně jen přes HTTP (z kořene repa `python -m http.server 8000` → `/debuff/`). UI texty anglicky (jako ve hře), README a commity česky.

## Aktualizace dat z hry (zdroj pravdy)

Potřebuje lokální instalaci PoE1 a `pip install pyooz pillow`:

```
python ../tools/poeindex.py ../tools "<PoE>/Bundles2/_.index.bin" <tmp>/poe1-index.json
python tools/sync-from-game.py <tmp> "<PoE>/Bundles2"
```

Přepíše `json/debuffs.json`, `img/icons.webp`, `img/frame-*.png`, `img/favicon.png`. Na konci asserty (250–400 ikon, 15 ikon nepřítele, žádná prázdná buňka atlasu). `bundle.py`, `datc.py`, `poeindex.py` jsou společné v `../tools/` (sdílí je i `heist/`).

- Tabulky `data/buffdefinitions.datc64` (Name, Description, Invisible, BuffCategory, BuffVisualsKey) a `data/buffvisuals.datc64` (BuffDDSFile = `Art/2DArt/BuffIcons/*.dds`). Layout sloupců je v `tools/schema-buffs.json` (výřez z `poe-tool-dev/dat-schema`); když po patchi nesedí velikost řádku, skript spadne – stáhnout nové `schema.min.json` z releases toho repa a výřez obnovit.
- Kategorie: `BuffCategory` 2 = debuff, 5 = curse, 14 = mark (1 = buff, 3 = charge, 4 = flask, 18 = testovací…; význam odvozen z příkladů, data ho nepopisují).
- Vyřazeno: `Invisible`, bez ikony, prázdné `Name`, `[DNT`/`UNUSED`. Seskupuje se podle souboru ikony; jedna ikona může mít víc názvů (oheň ~16).
- Hráč vs. mob: herní data neříkají, jestli debuff jde na hráče nebo na moba. Ikony jsou stejné, liší se jen rámeček: hráč `InGame/Debuff`, `InGame/CurseDebuff`; mob `InGame/EnemyHealthBars/DebuffEnemyFrame` (souřadnice v `art/uiimages1.txt`, UTF-16, `"název" "atlas.dds" x1 y1 x2 y2` včetně).
- Sekce „Resistances & armour“ u moba je dočasná: ikony `IconEnemyResistance*` / `IconEnemyArmour*` (weak/strong) nemají v datech popis, popisky jsou ručně v `ENEMY` v generátoru.
- Barva ikony (`color` v JSON, filtr na stránce) se počítá v generátoru (`main_color`): převažující odstín pixelů vážený sytostí a jasem, intervaly v `HUES` (red/orange/yellow/green/blue/purple), málo syté nebo tmavé ikony = `grey`. Tyrkysová spadá do `blue`. Seznam barev na stránce (`COLORS` v `index.html`) musí odpovídat.
- Herní markup v textech (`[PlayerItemRarity|Item Rarity]`) se čistí funkcí `clean`; filtr `[DNT`/`UNUSED` se kontroluje na surovém textu, před čištěním.
- Popisy jsou ve hře psané pro hráče („You are…“). Blok Monster je převádí za běhu funkcí `toEnemy` v `index.html` na 3. osobu („The enemy is…“, „…its…“, předmět „against you“ → „against it“); JSON zůstává původní. Heuristika: „you“ je podmět na začátku věty/vedlejší věty (`SUBJ_BEFORE`), sloveso se časuje (`third`), výjimky v `KEEP`/`NOT_VERB`. Po přegenerování dat projít výstup na nové popisy.
- Lišta odkazů nahoře je společná `../nav.js` (pole `LINKS`).
- DDS: sRGB formáty (DXGI 29/72/78/99) se v hlavičce přepisují na UNORM (−1), jinak je Pillow neotevře.

`data/` je v `.gitignore` (lokálně rozbalená surová data), grafika GGG jde do repa jen jako vygenerované výstupy v `img/`.
