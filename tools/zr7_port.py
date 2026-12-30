#!/usr/bin/env python3
"""Write the corrected ZR7PACK art into the pack data so the generator ships it."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import zr7_all_preview as A

P = os.path.join(ROOT, "tools", "data", "zr7pack.json")
d = json.load(open(P))
n = 0
for ic in d["icons"]:
    art = A.V.art_for(ic["name"], 3.66) if ic["name"] in A.SIX else A.art_all(ic)
    ic["art"] = {"layers": art["art"]["layers"]}
    n += 1
json.dump(d, open(P, "w"), indent=1)
print("ported", n, "icons")
