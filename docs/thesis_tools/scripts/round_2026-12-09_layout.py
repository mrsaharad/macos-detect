"""แก้การจัดหน้าที่ทำให้เกิดหน้าโล่ง (9 ธ.ค. 2569)
L1 ย่อหน้าก่อนตารางที่ 1.1 ตัดรายชื่อซอฟต์แวร์ที่ซ้ำกับตาราง (หน้า 7 เหลือ 3 บรรทัดเพราะตารางเต็มหน้าถูกดันไปหน้า 8)
L2 3.4.4 ใส่ประโยคนำแล้วตามด้วยรูปที่ 3.9 (ย่อ 95%) ย้ายย่อหน้าอธิบายไปหลังรูป (หน้า 55 เดิมโล่งประมาณ 70%)
ตรวจหน้าโล่งที่เหลือด้วย layout_check.py: ทุกหน้าเกิดก่อนรูปที่สูงเกือบเต็มหน้า (2.1, 3.2, 3.5, 4.1) ย่อรูปไม่ได้เพราะจะอ่านไม่ออก
ถ้าตั้ง PAGES จะแก้จำนวนหน้าในบทคัดย่อ/Abstract"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402

T.open_doc(sys.argv[1])
E = T.Ed(T.read_doc())

# ---------- L1 ----------
E.rewrite("อุปกรณ์และซอฟต์แวร์ที่ใช้ในโครงงานแบ่งเป็นสองส่วน", (
    "อุปกรณ์และซอฟต์แวร์ที่ใช้ในโครงงานแสดงในตารางที่ 1.1 ฮาร์ดแวร์ใช้เครื่อง MacBook Air M2 ที่ผู้จัดทำมีอยู่แล้ว "
    "ทำหน้าที่เป็นทั้งเครื่องพัฒนาและเครื่องทดสอบ ส่วนซอฟต์แวร์ทั้งหมดมาพร้อมระบบปฏิบัติการหรือใช้งานได้โดยไม่เสียค่าใช้จ่าย "
    "โครงงานนี้จึงไม่มีค่าใช้จ่ายเพิ่มเติม"))

# ---------- L2: 3.4.4 หน้า 55 มีแค่หัวข้อกับหนึ่งย่อหน้า แล้วรูปที่ 3.9 สูงเต็มหน้าถูกดันไปหน้าถัดไป ----------
# เรียงใหม่: หัวข้อ → ประโยคนำหนึ่งบรรทัด (อ้างรูปก่อนแสดง) → รูป → ชื่อรูป → ย่อหน้าอธิบาย
SCALE = float(os.environ.get("FIG39_SCALE", "0.95"))   # เผื่อ Word จัดหน้าต่างจาก LibreOffice เล็กน้อย
h = E.doc.index(">3.4.4 Flow Chart")
pm = E.para("รูปที่ 3.9 แสดงขั้นตอนของโปรแกรม")
assert pm.start() > h
explain = pm.group(0)
rest = E.doc[pm.end():]
dm = re.match(r"\s*(<w:p[ >](?:(?!</w:p>).)*?<w:drawing.*?</w:p>)", rest, re.S)
cm = re.match(r"\s*(<w:p[ >](?:(?!</w:p>).)*?รูปที่ 3\.9 Flow Chart.*?</w:p>)", rest[dm.end():], re.S)
assert dm and cm
draw, cap = dm.group(1), cm.group(1)
if SCALE != 1.0:
    def sc(m):
        return f'{m.group(1)}cx="{int(int(m.group(2)) * SCALE)}" cy="{int(int(m.group(3)) * SCALE)}"'
    draw = re.sub(r'(<wp:extent |<a:ext )cx="(\d+)" cy="(\d+)"', sc, draw)
lead = T.rewrite_para(pm, "ขั้นตอนการเทียบกฎกับเหตุการณ์ของ Rule Engine แสดงดังรูปที่ 3.9")
end = pm.end() + dm.end() + cm.end()
E.doc = E.doc[:pm.start()] + lead + draw + cap + explain + E.doc[end:]

# ---------- จำนวนหน้า ----------
pages = os.environ.get("PAGES")
if pages:
    for key in ("จำนวนหน้าทั้งหมด", "Sumethi Kiatchalermkhun"):
        i = E.doc.index(key)
        s, e = E.doc.rfind("<w:p", 0, i), E.doc.index("</w:p>", i)
        p2, n = re.subn(r'(<w:t(?: xml:space="preserve")?>)\d+(</w:t>)', rf"\g<1>{pages}\2", E.doc[s:e])
        assert n == 1, (key, n)
        E.doc = E.doc[:s] + p2 + E.doc[e:]

T.write_doc(E.doc)
