# poe1-debuff – návrh (schváleno 2026-12-06)

## Záměr

Statická stránka `https://knedle.github.io/poe1-debuff/`: ikonkový přehled debuffů z Path of Exile 1. Hráč ve hře vidí ikonu a neví, co znamená – tady ji najde a po najetí myší uvidí název a popis.

## Cíle

- Mřížka samotných ikon, tooltip (najetí myší) s názvem/názvy a popisem z hry.
- Dva bloky: **Player** (ikony v hráčském rámečku debuffu, curse ve vlastním rámečku) a **Monster** (stejné ikony v rámečku `DebuffEnemyFrame` od lišty života nepřítele).
- V bloku Monster dočasně i 15 ikon odolností/armouru nepřítele (`IconEnemyResistance*`, `IconEnemyArmour*`, varianty weak/strong) s ručně psaným popiskem.
- Data a obrázky generované skriptem z instalace hry, po patchi jde přegenerovat.

## Ne-cíle

- Buffy, flasky, charge, shriny (jen debuffy: `BuffCategory` 2 = debuff, 5 = curse, 14 = mark).
- Rozlišení, jestli se konkrétní debuff dá dostat na hráče nebo na moba – herní data to neříkají, oba bloky ukazují stejnou sadu.
- Backend, build, závislosti za běhu stránky.

## Přístupy

1. **Atlas + JSON generované skriptem (zvoleno)** – jeden `img/debuffs.png`, `json/debuffs.json`; stejný princip jako `Minimap_icons.png` v poe-heist. Málo souborů, snadná aktualizace.
2. ~320 samostatných PNG – jednodušší skript, ale víc souborů a requestů.
3. Načítání ikon za běhu z cizího webu – bez spolehlivého zdroje, zamítnuto.

## Data (zjištěno z klienta hry)

- `data/buffdefinitions.datc64`: `Id`, `Name`, `Description`, `Invisible`, `BuffCategory`, `BuffVisualsKey` (layout sloupců podle `poe-tool-dev/dat-schema`, velikost řádku 314 B sedí).
- `data/buffvisuals.datc64`: `BuffDDSFile` → `Art/2DArt/BuffIcons/*.dds` (64×64, BC7, DX10 hlavička; `4k/` varianta 88×88).
- Rámečky a ikony nepřítele: `art/uiimages1.txt` (UTF-16, řádek = název, atlas `.dds`, x1 y1 x2 y2): `InGame/Debuff`, `InGame/CurseDebuff`, `InGame/EnemyHealthBars/DebuffEnemyFrame`, `…/DebuffEnemyFill`, `…/IconEnemy*`.
- Filtr: nevidět (`Invisible`), bez ikony, `Name` prázdné nebo obsahuje `[DNT`/`UNUSED`. Seskupení podle souboru ikony → ~304 ikon; u ikony se zobrazí všechny unikátní dvojice název + popis.

## Rozhodnutí (moje, odsouhlaseno)

- Samostatné repo `knedle/poe1-debuff`, větev `main`, složka `E:\docker\githubpages\poe1-debuff`.
- UI texty anglicky (názvy ve hře jsou anglicky), README a commity česky.
- Rozbalovací nástroje (`bundle.py`, `datc.py`, `poeindex.py`) zkopírovány z poe-heist.
- GitHub repo, Pages a push až po souhlasu uživatele.

## Necháno na implementaci

- Přesný vzhled tooltipu, velikost mřížky, pořadí ikon v sekcích (podle názvu).
- Text popisků ikon odolností/armouru.
