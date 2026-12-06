"""Vygeneruje json/poe-heist-reward.json (job -> rogue, job -> typy reward truhel) z dat hry.

Zdroj: herni tabulky z instalace PoE1 (Bundles2):
  data/heistjobs.datc64              - joby
  data/heistnpcs.datc64              - rogue a jejich joby (+ urovne)
  data/heistchestrewardtypes.datc64  - typ reward truhly, joby ktere ji maji, vaha (0 = uz nepada)

Pouziti (ze slozky heist/, potrebuje `pip install pyooz`):
  python ../tools/poeindex.py ../tools "<PoE>/Bundles2/_.index.bin" <tmp>/poe1-index.json   (z heist/ nebo debuff/)
  python tools/sync-from-game.py <tmp> "<PoE>/Bundles2"            # jen vypise rozdily
  python tools/sync-from-game.py <tmp> "<PoE>/Bundles2" --write    # prepise json/poe-heist-reward.json
<tmp> = slozka, kde je poe1-index.json.
"""
import json
import struct
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(ROOT.parent / "tools"))  # spolecne bundle.py, datc.py (poe1/tools)
import datc  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
IDX_DIR, BUNDLES = sys.argv[1], sys.argv[2]
WRITE = "--write" in sys.argv

# Id typu truhly ve hre -> klic rewardu na strance (CSS trida ikony)
REWARD_KEY = {
    "Currency": "currency", "Uniques": "uniques", "Gems": "gems", "Maps": "maps",
    "Trinkets": "jewellery", "Armour": "armour", "Weapon": "weapons", "Gold": "gold",
    "Essences": "essences", "Fragments": "threads", "DivinationCards": "divination_card",
    "Generic": "random", "Blight": "blight", "Delirium": "delirium",
    "Abyss": "abyss", "Talismans": "talismans", "Legion": "legion", "Breach": "breach",
}
# rogue, kteri se nedaji najmout na job (jen NPC v Rogue Harbouru)
NOT_HIREABLE = {"Adiyah, the Wayfinder", "Kurai, the Administrator"}


def load(path):
    return datc.table(datc.load(IDX_DIR, BUNDLES, path))


def s(var, row, off):
    return datc.s(var, struct.unpack_from("<Q", row, off)[0])


def keys(var, row, off):
    cnt, o = struct.unpack_from("<QQ", row, off)
    return [struct.unpack_from("<Q", var, o + 16 * k)[0] for k in range(cnt)]


jr, jv = load("data/heistjobs.datc64")
jobs = [s(jv, r, 8) for r in jr]

nr, nv = load("data/heistnpcs.datc64")
rogues_by_job = {j: [] for j in jobs}
for r in nr:
    name = s(nv, r, 108)
    if name in NOT_HIREABLE:
        continue
    for k in keys(nv, r, 32):
        rogues_by_job[jobs[k]].append(name)

rr, rv = load("data/heistchestrewardtypes.datc64")
rewards_by_job = {j: [] for j in jobs}
for r in rr:
    rid = s(rv, r, 0)
    weight = struct.unpack_from("<I", r, 48)[0]
    rtype = struct.unpack_from("<I", r, 80)[0]
    if rtype != 1 or weight == 0:      # 2 = HardMode (Grand Heist), 0 = Escape Route
        continue
    if rid not in REWARD_KEY:
        print(f"!! neznamy typ truhly {rid!r} - doplnit do REWARD_KEY")
        continue
    for k in keys(rv, r, 60):
        rewards_by_job[jobs[k]].append(REWARD_KEY[rid])

new = [{"skill": j, "rogue": rogues_by_job[j], "reward": rewards_by_job[j]} for j in sorted(jobs)]

path = ROOT / "json" / "poe-heist-reward.json"
old = {e["skill"]: e for e in json.loads(path.read_text(encoding="utf8"))}
same = True
for e in new:
    o = old.get(e["skill"], {"rogue": [], "reward": []})
    for f in ("rogue", "reward"):
        if sorted(o[f]) != sorted(e[f]):
            same = False
            print(f"{e['skill']:20} {f:6}: {sorted(o[f])} -> {sorted(e[f])}")
print("sedi" if same else "ROZDILY vyse")
if WRITE and not same:
    path.write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf8")
    print("zapsano", path)
sys.exit(0 if same else 1)
