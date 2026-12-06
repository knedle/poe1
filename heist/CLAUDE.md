# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Podsložka `heist/` repa `knedle/poe1` (GitHub Pages, `https://knedle.github.io/poe1/heist/`): helper pro výběr Heist brože v PoE1. Dřív samostatné repo `knedle/poe-heist` (teď jen přesměrování) a ještě dřív `poe-heist.3tecky.cz`. Bez buildu; `index.html` načítá přes `fetch` `json/poe-heist.json` a `json/poe-heist-reward.json`, takže lokálně jen přes HTTP (z kořene repa `python -m http.server 8000` → `/heist/`). Lišta odkazů nahoře je společná `../nav.js`. Cesty níže jsou relativně k `heist/`, příkazy se spouští odsud.

## Ověření, že data odpovídají hře (zdroj pravdy)

```
python tools/check-heist-mods.py
```

Stáhne herní data modů z RePoE (`https://repoe-fork.github.io/mods.json`, vytažená z klienta PoE1), vypíše všechny sufixy `Heist Chests have a #% chance to Duplicate contained …`, jestli dnes padají (`spawn_weights` > 0), a porovná je se seznamem v `json/poe-heist.json`. Exit 0 = sedí.

- **poewiki.net blokuje automatické stahování** (Anubis), nezkoušet; RePoE je spolehlivější a strojově čitelné.
- **Pojmenování se mění, interní stat ne.** Vždy párovat podle statu (`heist_chests_double_<x>_%`), ne podle textu. Příklad: sufix „Scarabs“ se ve hře přejmenoval na **„Threads“**, stat zůstal `heist_chests_double_scarabs_%` → stejní rogue/skilly jako dřív Scarabs. Scaraby z Heistu úplně zmizely (dřív padaly i z ligových truhel, ty už nejsou); Threads padají z truhly Threads (interně `Fragments`). Na stránce se o scarabech nepíše.
- Legacy (váha 0, na nové itemy už nepadají, proto ze seznamu vyřazené): Breach Splinters, Legion Splinters, Map Fragments, Catalysts, Blighted Maps and Catalysts. Sextants už v datech nejsou vůbec.
- Mapování **job → rogue a job → typy reward truhel** je v `json/poe-heist-reward.json` a generuje se **z herních tabulek** skriptem `tools/sync-from-game.py` (`HeistNPCs`, `HeistChestRewardTypes` – jen typ 1 s vahou > 0; váha 0 = truhla už nepadá, typ 2 = Grand Heist). Bez `--write` jen vypíše rozdíly. Nehádat z wiki ani z paměti.
- Skilly/rogue u sufixu v `json/poe-heist.json` = joby, jejichž truhly obsahují reward klíč sufixu (a jejich rogue); po změně reward JSONu přepočítat.
- Truhla Gold nemá na minimapě vlastní ikonu „truhla + obsah“; používá se ikona mincí `SanctumGoldConvert` (index 673) ze stejného atlasu.

## Kde sedí jedna mechanika (při mazání/přidávání projít všechna místa)

1. `json/poe-heist.json` – vlastní blok `{contained, reward, skill, rogue}`
2. `json/poe-heist.json` – klíč rewardu v poli `reward` u „Threads“ (pozor: reward klíč `threads` = truhla Fragments/Threads, jiná věc než sufix Threads)
3. `json/poe-heist-reward.json` – klíč rewardu u skillů
4. `index.html` – CSS `.minimap_icon.<klic>`
5. `index.html` – `<span class="minimap_icon minimap_64 <klic>">` v „All Heist reward chests“
6. `json/poe-heist.txt` – referenční seznam aktuálních sufixů (stránka ho nenačítá)

Sloupce Skill a Rogue se skládají ze sufixů a navíc vždy ze všech záznamů v `poe-heist-reward.json`, takže vyřazení sufixu job ze stránky neschová.

Název truhly ≠ klíč rewardu (Oils→`blight`, Breach Splinters→`breach`, Delirium Orbs→`delirium`). Konce řádků řeší git (`core.autocrlf`), v repu jsou LF.

## Ikony truhel (`img/Minimap_icons.png`)

Sprite je **herní atlas minimapy** `art/2dart/minimap/player.dds` (896 px široký, mřížka 14 × 64 px), převedený do PNG. Ikona s indexem `i` z herní tabulky `data/minimapicons.datc64` leží na `x = (i % 14) * 64`, `y = (i // 14) * 64`. Truhly heistu jsou `RewardChest*` (indexy 541–566), např. `currency` = 542 `RewardChestCurrency`, `threads` = 554 `RewardChestFragment` (ve hře se typ `Fragments` zobrazuje jako „Threads“, viz `data/heistchestrewardtypes.datc64`).

Aktualizace z vlastní instalace PoE (potřebuje `pip install pyooz` kvůli Oodle):
- `python ../tools/poeindex.py ../tools "<PoE>/Bundles2/_.index.bin" <vystup>/poe1-index.json` (1. argument = složka s `bundle.py`) – rozbalí index (cesta → bundle, offset, velikost),
- společné `../tools/bundle.py` (rozbalení `*.bundle.bin`), `../tools/datc.py` (čtení `.datc64` tabulek) – sdílí je i `debuff/`; `tools/sync-from-game.py` si je přidává do `sys.path`.
- Pillow umí BC1/BC7 DDS; sRGB varianty (DXGI 72/78/99) přepsat v hlavičce na UNORM (−1).

`data/` je v `.gitignore` – lokálně tam jsou vytažené obrázky (`data/extracted/index.html` = galerie), grafika GGG se do repa nedává.

## Mody na broži (úvod stránky)

Zdroj: RePoE `mods.json` + `base_items.json`. Brože (Silver/Golden/Enamel/Foliate Brooch, item class `HeistEquipmentReward`) mají tagy `heist_equipment_reward, heist_equipment, default`; mod (domain `heist_npc`, prefix/suffix) na ně padá podle **první** položky `spawn_weights`, jejíž tag brož má (váha 0 = nepadá). Stav 2026-12: prefixy Rarity, Rogue's Marker value of primary target, Job speed, time before Lockdown, Damage; sufixy 8× „Duplicate contained“ + Ring's Cut, Hiring Fee, Travel Fee. Quantity už nepadá (váha 0). Úvod stránky uvádí T1 hodnoty a ilvl (`required_level` nejvyššího tieru).
Ve výchozím zobrazení úvodu jsou jen T1 affixy, o které jde (Rogue's Marker value, Job speed, Duplicate contained); ostatní mody brože jsou schované v `<details>` „show all brooch affixes“.
