"""Overi aktualni Heist sufixy "Heist Chests have a #% chance to Duplicate contained ..."
proti hernim datum (RePoE = data vytazena z klienta PoE1) a porovna je s json/poe-heist.json.

Spusteni (z korene repa):  python tools/check-heist-mods.py
Stahuje ~35 MB (https://repoe-fork.github.io/mods.json).
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://repoe-fork.github.io/mods.json"
UA = "poe-heist/1.0 (https://knedle.github.io/poe-heist/)"
ROOT = Path(__file__).resolve().parent.parent

req = urllib.request.Request(URL, headers={"User-Agent": UA})
with urllib.request.urlopen(req, timeout=120) as r:
    mods = json.load(r)

# mod ID -> (text sufixu, interni stat, lze dnes nahodit?)
found = {}
for mod_id, m in mods.items():
    text = (m.get("text") or "").splitlines()[0] if m.get("text") else ""
    if m.get("domain") != "heist_npc" or "Duplicate contained" not in text:
        continue
    name = re.sub(r"\[(?:[^|\]]*\|)?([^\]]*)\]", r"\1", text.split("Duplicate contained ", 1)[1])
    stat = m["stats"][0]["id"]
    spawnable = any(w["weight"] > 0 for w in m.get("spawn_weights", []))
    key = (name, stat)
    found[key] = found.get(key, False) or spawnable

print("Sufix (in-game text)                  | interni stat                                   | dnes pada")
print("-" * 110)
for (name, stat), sp in sorted(found.items()):
    print(f"{name:38}| {stat:47}| {'ANO' if sp else 'ne (legacy)'}")

current = {name for (name, _), sp in found.items() if sp}
ours = {re.sub(r"\s*\(.*\)$", "", e["contained"])
        for e in json.loads((ROOT / "json" / "poe-heist.json").read_text(encoding="utf8"))}

print()
print("Chybi v json/poe-heist.json:", sorted(current - ours) or "nic")
print("Navic v json/poe-heist.json (uz nepada):", sorted(ours - current) or "nic")
sys.exit(1 if current != ours else 0)
