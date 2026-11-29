"""สร้าง Navigator layer ที่แสดงเฉพาะเทคนิค/ยุทธวิธีของโครงงาน (รูปที่ 4.3)
- เทคนิคที่ทดสอบหรือมีกฎ (layer_v1.json): ระบายสีในทุกยุทธวิธีที่ ATT&CK v19 จัดไว้ ภายใน 7 ยุทธวิธีที่สนใจ
- เทคนิคแม่ของ sub-technique: เปิดไว้ (ไม่ระบายสี) เพื่อให้แสดงเทคนิคย่อยได้
- เทคนิค macOS อื่นทั้งหมด (macos_techniques_v19.txt จาก enterprise-attack-19.2): ปิด + hideDisabled
รัน: python3 make_focus_layer.py  → layer_v1_focus.json"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE = ["execution", "persistence", "stealth", "defense-impairment", "credential-access", "discovery",
         "command-and-control"]
macos = {}
for item in open(os.path.join(HERE, "macos_techniques_v19.txt")).read().strip().split(","):
    tid, tacs = item.split(":")
    macos[tid] = tacs.split("|")
base = json.load(open(os.path.join(HERE, "layer_v1.json")))
ours = {t["techniqueID"]: t for t in base["techniques"]}
assert set(ours) <= set(macos), set(ours) - set(macos)

techs, shown = [], set()
for tid, t in ours.items():
    for tac in macos[tid]:
        if tac in SCOPE:
            item = {k: v for k, v in t.items() if k != "tactic"}
            item["tactic"] = tac
            techs.append(item)
            shown.add((tid, tac))
parents = {(tid.split(".")[0], tac) for tid, tac in shown if "." in tid}
for tid, tac in parents - shown:
    techs.append({"techniqueID": tid, "tactic": tac, "enabled": True, "showSubtechniques": True})
    shown.add((tid, tac))
for tid, tacs in macos.items():
    for tac in tacs:
        if (tid, tac) not in shown:
            techs.append({"techniqueID": tid, "tactic": tac, "enabled": False})

layer = dict(base, name="macOS Detect v1 — coverage (focused)", techniques=techs, hideDisabled=True,
             layout={"layout": "side", "showID": True, "showName": True, "showAggregateScores": False,
                     "countUnscored": False, "expandedSubtechniques": "annotated"},
             versions={"attack": "19", "navigator": "5.1.0", "layer": "4.5"})
json.dump(layer, open(os.path.join(HERE, "layer_v1_focus.json"), "w"), ensure_ascii=False, indent=1)
print("shown cells:", len(shown), " disabled:", sum(1 for t in techs if t.get("enabled") is False))
for tid, tac in sorted(shown, key=lambda x: (SCOPE.index(x[1]), x[0])):
    print(f"  {tac:20} {tid}{'' if tid in ours else '  (parent)'}")
