"""แก้ย่อหน้าที่ Word ตัดบรรทัดภาษาไทยผิด (9 ธ.ค. 2569)
สาเหตุ: rewrite_para รวมทั้งย่อหน้าเป็น run เดียวโดยใช้ rPr ของ run แรก ถ้า run แรกเป็นคำอังกฤษ
(เช่น "Endpoint Detection...", "eslogger", "Collector", "Dashboard") rPr จะไม่มี <w:cs/>
Word จึงไม่ตัดคำไทยตามพจนานุกรม ตัดได้แค่ที่ช่องว่าง ทำให้ช่องไฟห่างมากและตัดกลางคำ (อุปกร|ณ์)
แก้: แยก run ตามชนิดอักษรแบบเดียวกับที่ Word สร้างเอง — ส่วนไทยใส่ <w:cs/> ส่วนอังกฤษไม่ใส่
(ข้ามโค้ดในภาคผนวก ค ที่เป็น Courier New)"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402
from thesislib import escape  # noqa: E402

TH = re.compile(r"[฀-๿]")
LAT = re.compile(r"[A-Za-z]")
T.open_doc(sys.argv[1])
doc = T.read_doc()
RUN = re.compile(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)((?:<w:t[^>]*>[^<]*</w:t>)+)</w:r>", re.S)


def segments(text):
    """แบ่งข้อความเป็นช่วงไทย/อังกฤษ อักษรกลาง (ช่องว่าง วงเล็บ ตัวเลข) ติดไปกับช่วงก่อนหน้า"""
    out = []
    for ch in text:
        kind = "th" if TH.match(ch) else "lat" if LAT.match(ch) else None
        if out and (kind is None or kind == out[-1][0]):
            out[-1][1] += ch
        elif out and out[-1][0] is None:
            out[-1] = [kind, out[-1][1] + ch]
        else:
            out.append([kind, ch])
    return out


def fix(m):
    rpr, body = m.group(1), m.group(2)
    text = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", body)))
    if not TH.search(text) or "<w:cs/>" in rpr or "Courier" in rpr:
        return m.group(0)
    rpr_cs = rpr.replace("<w:lang ", "<w:cs/><w:lang ") if "<w:lang " in rpr else rpr.replace("</w:rPr>", "<w:cs/></w:rPr>")
    fixed.append(text[:40])
    return "".join(f'<w:r>{rpr_cs if k == "th" else rpr}<w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
                   for k, s in segments(text))


fixed = []
doc = RUN.sub(fix, doc)
assert len(fixed) == 4, fixed

# ---------- ย่อหน้าที่ไม่มีย่อบรรทัดแรก ----------
# 3 ย่อหน้าแรกเดิมใช้ tab นำหน้าเป็นการย่อ แต่รอบตรวจ 2 (27 พ.ย.) ลบ tab ออกโดยเข้าใจว่าเป็น tab กลางประโยค
# และ rewrite_para ไม่เก็บ tab ไว้ อีก 2 ย่อหน้าไม่มีย่อมาตั้งแต่ต้นแต่เป็นย่อหน้าใหม่ จึงย่อให้เหมือนย่อหน้าอื่นในเล่ม
INDENT = {
    "ในอดีต การพัฒนาโปรแกรมที่รับข้อมูลพฤติกรรม": '<w:ind w:firstLine="720"/>',
    "โครงงานนี้คาดว่าจะสามารถพัฒนาและประเมินผล": '<w:ind w:firstLine="720"/>',
    "SQLite เป็นระบบจัดการฐานข้อมูลเชิงสัมพันธ์": '<w:ind w:left="720" w:firstLine="720"/>',
    "จากการจัดกลุ่มดังกล่าว ความครอบคลุมของการตรวจจับ": '<w:ind w:left="720" w:firstLine="720"/>',
    "การดำเนินโครงงานแบ่งออกเป็น 5 ขั้นตอน": '<w:ind w:firstLine="720"/>',
}
for key, ind in INDENT.items():
    ms = [m for m in re.finditer(r"<w:p[ >](?:(?!</w:p>).)*</w:p>", doc, re.S)
          if html.unescape(re.sub(r"<[^>]+>", "", m.group(0))).strip().startswith(key)]
    assert len(ms) == 1, (key, len(ms))
    g = ms[0].group(0)
    assert "<w:tab/>" not in g[:g.find("<w:t")], key
    g2 = re.sub(r"<w:ind [^>]*/>", ind, g, count=1) if "<w:ind " in g else g.replace("<w:pPr>", "<w:pPr>" + ind, 1)
    if "<w:ind " not in g:      # ลำดับใน pPr: ind ต้องอยู่หลัง spacing
        g2 = g.replace("<w:pPr>", "<w:pPr>", 1)
        g2 = re.sub(r"(<w:spacing [^>]*/>)", r"\1" + ind, g2, count=1) if "<w:spacing " in g2 else g2.replace("<w:pPr>", "<w:pPr>" + ind, 1)
    doc = doc[:ms[0].start()] + g2 + doc[ms[0].end():]
print("ย่อบรรทัดแรก:", len(INDENT), "ย่อหน้า", file=sys.stderr)

# ---------- จัดชิดขอบแบบไทย (Thai Distributed) ----------
# Justify ของ Word ขยายเฉพาะช่องว่าง ภาษาไทยมีช่องว่างน้อยจึงเกิดช่องห่างมาก (97 บรรทัดใน PDF จาก Word)
# Thai Distributed กระจายส่วนเกินทั้งบรรทัด เหลือช่องห่าง 14 บรรทัด (ทดสอบด้วย PDF ที่ export จาก Word 9 ธ.ค.)
n_jc = doc.count('<w:jc w:val="both"/>')
doc = doc.replace('<w:jc w:val="both"/>', '<w:jc w:val="thaiDistribute"/>')
print("Thai Distributed:", n_jc, "ย่อหน้า", file=sys.stderr)

# ---------- จำนวนหน้า ----------
pages = os.environ.get("PAGES")
if pages:
    for key in ("จำนวนหน้าทั้งหมด", "Sumethi Kiatchalermkhun"):
        i = doc.index(key)
        s, e = doc.rfind("<w:p", 0, i), doc.index("</w:p>", i)
        p2, n = re.subn(r'(<w:t(?: xml:space="preserve")?>)\d+(</w:t>)', rf"\g<1>{pages}\2", doc[s:e])
        assert n == 1, (key, n)
        doc = doc[:s] + p2 + doc[e:]
for f in fixed:
    print("แยก run:", f, file=sys.stderr)
T.write_doc(doc)
