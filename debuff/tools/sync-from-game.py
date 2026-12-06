"""Vygeneruje json/debuffs.json, img/icons.webp a img/frame-*.png z dat PoE1.

Zdroj: lokalni instalace PoE1 (Bundles2):
  data/buffdefinitions.datc64  - buffy/debuffy: Name, Description, Invisible, BuffCategory, BuffVisualsKey
  data/buffvisuals.datc64      - BuffDDSFile = ikona (Art/2DArt/BuffIcons/*.dds)
  art/uiimages1.txt            - rameccky a ikony nepritele v atlasech UI
Layout sloupcu: tools/schema-buffs.json (vyrez z poe-tool-dev/dat-schema).

Pouziti (ze slozky debuff/, potrebuje `pip install pyooz pillow`):
  python ../tools/poeindex.py ../tools "<PoE>/Bundles2/_.index.bin" <tmp>/poe1-index.json   (z heist/ nebo debuff/)
  python tools/sync-from-game.py <tmp> "<PoE>/Bundles2"
"""
import colorsys
import io
import json
import re
import struct
import sys
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(ROOT.parent / "tools"))  # spolecne bundle.py, datc.py (poe1/tools)
import bundle  # noqa: E402
import datc  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
IDX_DIR, BUNDLES = sys.argv[1], sys.argv[2]

CELL, COLS = 64, 16
# BuffCategory -> kategorie na strance (poradi = poradi sekci)
CATS = {2: "debuff", 5: "curse", 14: "mark"}
ENEMY = [  # ikony u listy zivota nepritele (nemaji popis v datech)
    ("IconEnemyArmour", "Armour"), ("IconEnemyArmourWeak", "Armour – weak"), ("IconEnemyArmourStrong", "Armour – strong"),
] + [
    (f"IconEnemyResistance{el}{v}", f"{el} resistance" + (f" – {v.lower()}" if v else ""))
    for el in ("Fire", "Cold", "Lightning", "Chaos") for v in ("", "Weak", "Strong")
]
FRAMES = {
    "frame-debuff": "Art/2DArt/UIImages/InGame/Debuff",
    "frame-curse": "Art/2DArt/UIImages/InGame/CurseDebuff",
    "frame-enemy": "Art/2DArt/UIImages/InGame/EnemyHealthBars/DebuffEnemyFrame",
}

print("nacitam index...", file=sys.stderr)
INDEX = {x[0]: x for x in json.load(open(f"{IDX_DIR}/poe1-index.json"))}
_bundles = {}


def load(path):
    e = INDEX[path.lower()]
    if e[1] is None:
        raise KeyError(path)
    if e[1] not in _bundles:
        _bundles[e[1]] = bundle.read_bundle(open(f"{BUNDLES}/{e[1]}.bundle.bin", "rb").read())
    return _bundles[e[1]][e[2]:e[2] + e[3]]


SZ = {"string": 8, "bool": 1, "i32": 4, "f32": 4, "foreignrow": 16}
SCHEMA = {t["name"]: t["columns"] for t in json.load(open(TOOLS / "schema-buffs.json"))["tables"]}


def parse(name):
    rows, var = datc.table(load(f"data/{name.lower()}.datc64"))
    cols = SCHEMA[name]
    size = sum(16 if c["array"] else SZ[c["type"]] for c in cols)
    assert rows and len(rows[0]) == size, f"{name}: radek {len(rows[0])} B, schema {size} B – schema neodpovida verzi hry"
    out = []
    for r in rows:
        o, d = 0, {}
        for c in cols:
            if c["array"]:
                o += 16
                continue
            t, n = c["type"], c["name"]
            if n:
                if t == "string":
                    d[n] = datc.s(var, struct.unpack_from("<Q", r, o)[0]) or ""
                elif t == "bool":
                    d[n] = r[o]
                elif t == "i32":
                    d[n] = struct.unpack_from("<i", r, o)[0]
                elif t == "foreignrow":
                    v = struct.unpack_from("<Q", r, o)[0]
                    d[n] = None if v == 0xFEFEFEFEFEFEFEFE else v
            o += SZ[t]
        out.append(d)
    return out


def dds(raw):
    b = bytearray(raw)
    if b[84:88] == b"DX10":  # sRGB varianty -> UNORM, Pillow je jinak neumi
        fmt = int.from_bytes(b[128:132], "little")
        if fmt in (29, 72, 78, 99):
            b[128:132] = (fmt - 1).to_bytes(4, "little")
    return Image.open(io.BytesIO(bytes(b))).convert("RGBA")


def ui_images():
    txt = load("art/uiimages1.txt").decode("utf-16-le")
    out = {}
    for line in txt.splitlines():
        m = re.match(r'"([^"]+)" "([^"]+)" (\d+) (\d+) (\d+) (\d+)', line)
        if m:
            out[m[1]] = (m[2], *map(int, m.groups()[2:]))
    return out


_atlas = {}


def ui_crop(ui, name):
    f, x1, y1, x2, y2 = ui[name]
    if f not in _atlas:
        _atlas[f] = dds(load(f))
    return _atlas[f].crop((x1, y1, x2 + 1, y2 + 1))


# odstin (stupne) -> barva; cislo = horni mez intervalu
HUES = [(15, "red"), (40, "orange"), (70, "yellow"), (160, "green"), (250, "blue"), (330, "purple"), (360, "red")]


def main_color(im):
    """Prevazujici barva ikony podle odstinu; pixely vazene sytosti a jasem, tmave/sede zvlast."""
    im = im.convert("RGBA").resize((32, 32), Image.BILINEAR)
    px = im.tobytes()
    score, grey = {}, 0.0
    for k in range(0, len(px), 4):
        r, g, b, a = px[k:k + 4]
        if a < 128:
            continue
        h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if v < 0.2:
            continue
        if sat < 0.25:
            grey += v
            continue
        name = next(n for lim, n in HUES if h * 360 < lim)
        score[name] = score.get(name, 0) + sat * v * v
    if not score or sum(score.values()) < grey * 0.15:
        return "grey"
    return max(score, key=score.get)


def clean(s):
    """Herni markup [Id|Text] -> Text, [Text] -> Text."""
    return re.sub(r"\[(?:[^|\]]*\|)?([^\]]*)\]", r"\1", s).strip()


def bad(s):
    return "[DNT" in s or "UNUSED" in s


def main():
    bd, bv = parse("BuffDefinitions"), parse("BuffVisuals")
    groups = {}  # soubor ikony -> {cat, entries}
    for b in bd:
        cat = CATS.get(b["BuffCategory"])
        if not cat or b["Invisible"] or b["BuffVisualsKey"] is None:
            continue
        f = bv[b["BuffVisualsKey"]]["BuffDDSFile"]
        if bad(b["Name"]) or bad(b["Description"]):
            continue
        name, desc = clean(b["Name"]), clean(b["Description"])
        if not f or not name:
            continue
            continue
        g = groups.setdefault(f, {"cat": cat, "entries": []})
        # ikona sdilena napric kategoriemi -> nizsi poradi (debuff < curse < mark)
        if list(CATS.values()).index(cat) < list(CATS.values()).index(g["cat"]):
            g["cat"] = cat
        if {"name": name, "desc": desc} not in g["entries"]:
            g["entries"].append({"name": name, "desc": desc})
    order = list(CATS.values())
    items = sorted(groups.items(), key=lambda kv: (order.index(kv[1]["cat"]), kv[1]["entries"][0]["name"].lower()))

    ui = ui_images()
    n = len(items) + len(ENEMY)
    atlas = Image.new("RGBA", (COLS * CELL, -(-n // COLS) * CELL))
    debuffs, enemy = [], []
    for i, (f, g) in enumerate(items):
        im = dds(load(f)).resize((CELL, CELL), Image.LANCZOS)
        atlas.paste(im, ((i % COLS) * CELL, (i // COLS) * CELL))
        debuffs.append({"icon": i, "cat": g["cat"], "color": main_color(im), "entries": g["entries"]})
    for j, (key, label) in enumerate(ENEMY):
        i = len(items) + j
        im = ui_crop(ui, f"Art/2DArt/UIImages/InGame/EnemyHealthBars/{key}")
        assert im.width <= CELL and im.height <= CELL, (key, im.size)
        x, y = (i % COLS) * CELL + (CELL - im.width) // 2, (i // COLS) * CELL + (CELL - im.height) // 2
        atlas.paste(im, (x, y))
        enemy.append({"icon": i, "color": main_color(im), "label": label})

    # kontroly
    assert 250 <= len(debuffs) <= 400, len(debuffs)
    assert len(enemy) == 15
    for i in range(n):
        cell = atlas.crop(((i % COLS) * CELL, (i // COLS) * CELL, (i % COLS + 1) * CELL, (i // COLS + 1) * CELL))
        assert cell.getchannel("A").getextrema()[1] > 0, f"prazdna bunka {i}"

    (ROOT / "img").mkdir(exist_ok=True)
    (ROOT / "json").mkdir(exist_ok=True)
    atlas.save(ROOT / "img/icons.webp", quality=90, method=6)
    fav = next((i for i, (f, g) in enumerate(items) if any(e["name"] == "Shocked" for e in g["entries"])), 0)
    atlas.crop(((fav % COLS) * CELL, (fav // COLS) * CELL, (fav % COLS + 1) * CELL, (fav // COLS + 1) * CELL)).resize((32, 32), Image.LANCZOS).save(ROOT / "img/favicon.png")
    for out, name in FRAMES.items():
        im = ui_crop(ui, name)
        im.save(ROOT / f"img/{out}.png", optimize=True)
        print(out, im.size)
    data = {"cell": CELL, "cols": COLS, "debuffs": debuffs, "enemy": enemy}
    (ROOT / "json/debuffs.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    cnt = {c: sum(1 for d in debuffs if d["cat"] == c) for c in order}
    colors = {}
    for d in debuffs + enemy:
        colors[d["color"]] = colors.get(d["color"], 0) + 1
    print("barvy", colors)
    print("debuffs", len(debuffs), cnt, "enemy", len(enemy), "atlas", atlas.size)


main()
