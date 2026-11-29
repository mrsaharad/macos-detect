"""รูปที่ 4.3 ใช้ภาพจาก ATT&CK Navigator จริง (29 พ.ย. 2569)
- แทนภาพเดิม (media/image_fig41_coverage.png) ด้วย figs/out/fig43_navigator_focus.png
  ซึ่งสร้างจาก figs/navigator/export_figure.py (layer_v1_focus.json: 7 ยุทธวิธี เฉพาะเทคนิคของโครงงาน)
- เขียนย่อหน้านำรูปใหม่ให้ตรงกับภาพ"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402

FIG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "figs", "out", "fig43_navigator_focus.png"))
T.open_doc(sys.argv[1])
E = T.Ed(T.read_doc())

# ---------- ภาพ ----------
cap = E.doc.index(">รูปที่ 4.3 แผนที่ความครอบคลุม")
s = E.doc.rfind("<w:drawing", 0, cap)
e = E.doc.index("</w:drawing>", s)
seg = E.doc[s:e]
rid = re.search(r'r:embed="(rId\d+)"', seg).group(1)
target = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"', T.rels).group(1)
assert target == "media/image_fig41_coverage.png" and E.doc.count(f'r:embed="{rid}"') == 1, target
shutil.copy(FIG, os.path.join(T.U, "word", target))
cx = int(re.search(r'<wp:extent cx="(\d+)"', seg).group(1))
cy = int(cx * 3268 / 2448)
seg2 = re.sub(r'<wp:extent cx="\d+" cy="\d+"/>', f'<wp:extent cx="{cx}" cy="{cy}"/>', seg)
seg2 = re.sub(r'<a:ext cx="\d+" cy="\d+"/>', f'<a:ext cx="{cx}" cy="{cy}"/>', seg2)
E.doc = E.doc[:s] + seg2 + E.doc[e:]

# ---------- ย่อหน้านำรูป ----------
E.rewrite("รูปที่ 4.3 แสดงความครอบคลุม", (
    "รูปที่ 4.3 แสดงความครอบคลุมของกฎและผลการทดสอบบนแผนที่ MITRE ATT&CK v19 ภาพนี้สร้างด้วย ATT&CK Navigator "
    "จาก layer ที่แสดงเฉพาะ 7 ยุทธวิธีและเทคนิคที่เกี่ยวข้องกับโครงงาน "
    "(docs/thesis_tools/figs/navigator/layer_v1_focus.json) โดยใช้ผลชุดเดียวกับไฟล์ layer ที่ report.py สร้าง "
    "(data/results/navigator_layer.json) แต่ละช่องคือหนึ่งเทคนิค ระบายสีตามผลการทดสอบ "
    "ช่องสีขาวคือเทคนิคหลักที่แสดงไว้เพื่อจัดกลุ่มเทคนิคย่อยเท่านั้น เทคนิคในชุด dev ใช้ผลหลังปรับปรุงกฎ "
    "ส่วนร้อยละของ test ที่ตรวจจับได้แสดงไว้ในตารางที่ 4.3 และ 4.4 เทคนิคที่ ATT&CK จัดไว้หลายยุทธวิธีจะปรากฏในทุกยุทธวิธีนั้น "
    "เช่น T1053.003 อยู่ทั้งใน Execution และ Persistence และ T1553.001 ปรากฏใต้ Defense Impairment ตามการจัดของ ATT&CK v19 "
    "เทคนิคสีฟ้ามีกฎรองรับแต่ไม่ได้อยู่ในแผนการทดสอบ เช่น T1555.001 "
    "ซึ่งไม่ได้รันอัตโนมัติเพราะเกี่ยวข้องกับรหัสผ่านจริงใน Keychain"))

T.write_doc(E.doc)
T.save_rels()
