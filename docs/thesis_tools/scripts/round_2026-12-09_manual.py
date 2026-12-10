"""รอบตรวจเทียบคู่มือมหาวิทยาลัย (PJTP1–3 + คู่มือการพิมพ์เล่ม) 9 ธ.ค. 2569
M1 ส่วนหน้า (บทคัดย่อ → สัญลักษณ์และคำย่อ) ขอบบน 2 นิ้ว: PJTP1 "หน้าที่มีตัวหนังสือหนาในสารบัญ ขอบกระดาษบน 2 นิ้ว"
M2 หัวบทคัดย่อ: ช่องค่ารวมสองคอลัมน์ (ชื่อเรื่องไม่ต้องขึ้นบรรทัดใหม่) + จำนวนหน้าแบบตัวอย่างที่ 5 + "รหัส :" / "ID :"
M3 ย่อหน้านำใต้ 2.1–2.4: PJTP2 "แต่ละหัวข้อต้องมีเนื้อหาอย่างน้อยหนึ่งย่อหน้า"
M4 เว้น 1 บรรทัดก่อนหัวข้อ x.x และ x.x.x (คู่มือการพิมพ์เล่ม ตัวอย่างที่ 14)
M5 ภาคผนวก: ชื่อภาคผนวกอยู่บนสุด (ขอบบน 2 นิ้ว) แล้วต่อด้วยเนื้อหาในหน้าเดียวกัน (ตัวอย่างที่ 12) แทนหน้าคั่นกลางหน้า
M6 ตารางภาคผนวกที่ ค.1: ขยายคอลัมน์ชื่อไฟล์ ไม่ให้ชื่อไฟล์ถูกตัดกลางคำ
M7 สมการ (2.1)–(2.5) ใช้ TH Sarabun New (normal text ในสมการ) ตามคู่มือ "ใช้ TH Sarabun ทั้งภาษาไทยและอังกฤษ รวมถึงตัวเลข"
M8 กล่องตัวอย่างกฎ YAML ใน 2.3.1 แยกต่อหน้าได้ (เดิมขึ้นหน้าใหม่ทั้งกล่อง หน้าก่อนว่างครึ่งหน้า)
M9 กล่องรูปที่เป็นตารางช่องเดียวอยู่หน้าเดียวกับชื่อรูป   M10 ตารางที่ 2.3 แบ่งหน้าได้   M11 ย่อหน้า SQLite ไม่หนา
M11b ข้อจำกัดข้อสุดท้ายใน 1.3.3 ไม่หนา   M12 ไม่มีหน้าว่าง: ลบย่อหน้าว่างก่อนตัวแบ่งหน้า/section, ตาราง Gantt ขึ้นหน้าใหม่
M13 ภาษาไทยในกล่องโค้ดเป็น TH Sarabun New 14 pt (เดิม Word แสดงเป็น Tahoma)   M14 macOS 27.2 ทุกที่
M15 3.5 ไม่ระบุชื่อเครื่องมือทำต้นแบบหน้าจอ ตามที่อาจารย์ที่ปรึกษาแจ้ง
วิธีใช้: apply.sh round_2026-12-09_manual.py <โฟลเดอร์ทำงาน>  (PAGES=<จำนวนหน้า> เพื่อแก้จำนวนหน้าในบทคัดย่อ)"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402
from thesislib import escape  # noqa: E402

T.open_doc(sys.argv[1])
doc = T.read_doc()
PARA = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>", re.S)
TH = re.compile(r"[฀-๿]")
LAT = re.compile(r"[A-Za-z]")


def text(x):
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x.replace("<w:noBreakHyphen/>", "<w:t>-</w:t>"))))


def find_para(pred, n=1):
    ms = [m for m in PARA.finditer(doc) if pred(m.group(0), text(m.group(0)).strip())]
    assert len(ms) == n, len(ms)
    return ms


def segments(s):
    out = []
    for ch in s:
        kind = "th" if TH.match(ch) else "lat" if LAT.match(ch) else None
        if out and (kind is None or kind == out[-1][0]):
            out[-1][1] += ch
        elif out and out[-1][0] is None:
            out[-1] = [kind, out[-1][1] + ch]
        else:
            out.append([kind, ch])
    return out


def runs_for(s, rpr_cs=T.RPR):
    rpr_lat = rpr_cs.replace("<w:cs/>", "")
    return "".join(f'<w:r>{rpr_cs if k == "th" else rpr_lat}<w:t xml:space="preserve">{escape(x)}</w:t></w:r>'
                   for k, x in segments(s))


# ---------- M1 ส่วนหน้า ขอบบน 2 นิ้ว ----------
secs = list(re.finditer(r"<w:sectPr.*?</w:sectPr>", doc, re.S))
front = secs[1].group(0)
assert 'w:fmt="thaiLetters"' in front and 'w:top="2160"' in front
doc = doc[:secs[1].start()] + front.replace('w:top="2160"', 'w:top="2880"', 1) + doc[secs[1].end():]
# หน้า Abstract เริ่มด้วยย่อหน้าว่าง (pageBreakBefore) สูงหนึ่งบรรทัด ทำให้ตารางหัวเริ่มต่ำกว่าหน้าบทคัดย่อไทย 17 pt
i = doc.index("<w:t>ID 6601190</w:t>")
s = doc.rfind("<w:tbl>", 0, i)
p = doc.rfind("<w:p ", 0, s)
g = doc[p:s]
assert g.endswith("</w:p>") and "<w:pageBreakBefore/>" in g and text(g) == "", g[:200]
g2 = g.replace('<w:spacing w:after="0"/>', '<w:spacing w:after="0" w:line="20" w:lineRule="exact"/>', 1)
assert g2 != g
doc = doc[:p] + g2 + doc[s:]

# ---------- M2 หัวบทคัดย่อ ----------
for key, new in (("<w:t>รหัส 6601190</w:t>", "<w:t>รหัส : 6601190</w:t>"), ("<w:t>ID 6601190</w:t>", "<w:t>ID : 6601190</w:t>")):
    assert doc.count(key) == 1
    doc = doc.replace(key, new)
for key in ("รหัส : 6601190", "ID : 6601190"):
    i = doc.index(key)
    s, e = doc.rfind("<w:tbl>", 0, i), doc.index("</w:tbl>", i) + 8
    tb = doc[s:e]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tb, re.S)
    for r in rows[1:]:
        cs = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
        assert len(cs) == 3 and text(cs[2]).strip() == "", text(r)
        c1 = cs[1].replace('<w:tcW w:w="5000" w:type="dxa"/>', '<w:tcW w:w="6400" w:type="dxa"/><w:gridSpan w:val="2"/>', 1)
        assert c1 != cs[1]
        tb = tb.replace(r, r.replace(cs[1], c1).replace(cs[2], ""), 1)
    doc = doc[:s] + tb + doc[e:]
# ช่อง "รหัส : 6601190" กว้าง 1400 ไม่พอ (ขึ้นสองบรรทัด) -> คอลัมน์ 1900/4600/1800 แถวอื่นรวมสองคอลัมน์หลังยังกว้าง 6400
for key in ("รหัส : 6601190", "ID : 6601190"):
    i = doc.index(key)
    s, e = doc.rfind("<w:tbl>", 0, i), doc.index("</w:tbl>", i) + 8
    tb = doc[s:e]
    for o, nw in (('<w:gridCol w:w="5000"/>', '<w:gridCol w:w="4600"/>'), ('<w:gridCol w:w="1400"/>', '<w:gridCol w:w="1800"/>'),
                  ('<w:tcW w:w="5000" w:type="dxa"/>', '<w:tcW w:w="4600" w:type="dxa"/>'),
                  ('<w:tcW w:w="1400" w:type="dxa"/>', '<w:tcW w:w="1800" w:type="dxa"/>')):
        assert tb.count(o) == 1, (o, tb.count(o))
        tb = tb.replace(o, nw)
    doc = doc[:s] + tb + doc[e:]
# ขอบบน 2 นิ้วทำให้บทคัดย่อไทยล้นหน้า -> ลดระยะรอบชื่อบทคัดย่อ และเรียบเรียงสองย่อหน้าให้สั้นลงโดยไม่ตัดข้อเท็จจริง
for t in ("บทคัดย่อ", "Abstract"):
    m = find_para(lambda g, x: x == t and 'w:before="360" w:after="360"' in g)[0]
    doc = doc[:m.start()] + m.group(0).replace('w:before="360" w:after="360"', 'w:before="240" w:after="240"', 1) + doc[m.end():]
for o, nw in (("จากข้อมูลของ Endpoint Security Framework ผ่านเครื่องมือ eslogger ระบบทำหน้าที่ตรวจจับและแจ้งเตือนเท่านั้น และเปิดเผยกฎตรวจจับทั้งหมด",
               "จากข้อมูล Endpoint Security Framework ผ่าน eslogger ระบบตรวจจับและแจ้งเตือนเท่านั้น และเปิดเผยกฎทั้งหมด"),
              ("ส่วนแปลงข้อมูลตามแนวทางของ Sigma ส่วนตรวจจับที่ใช้กฎรูปแบบ YAML", "ส่วนแปลงข้อมูลตามแนว Sigma ส่วนตรวจจับด้วยกฎ YAML"),
              ("รับเหตุการณ์ 5 ประเภทและมีกฎ 26 กฎ", "รับเหตุการณ์ 5 ประเภท มีกฎ 26 กฎ"),
              ("การประเมินผลใช้ Atomic Red Team โดยแยก", "ประเมินผลด้วย Atomic Red Team โดยแยก")):
    m = find_para(lambda g, x: o in x)[0]
    g = m.group(0)
    assert "<w:drawing" not in g and "<w:tab/>" not in g and "<w:br" not in g
    rpr = next(r for r in re.findall(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)", g, re.S) if "<w:cs/>" in r)
    new = text(g).strip().replace(o, nw)
    doc = doc[:m.start()] + g[:g.index("</w:pPr>") + 8] + runs_for(new, rpr) + "</w:p>" + doc[m.end():]
old = "จำนวนหน้าทั้งหมด "
assert doc.count(escape(old)) == 1
i = doc.index(old)
s, e = doc.rfind("<w:p ", 0, i), doc.index("</w:p>", i)
p2 = doc[s:e]
p2 = p2.replace(old, "", 1)
doc = doc[:s] + p2 + doc[e:]
assert "เกียรติเฉลิมคุณ, 151 หน้า" in text(doc[s:s + len(p2) + 6]), text(doc[s:s + len(p2) + 6])

# ---------- M3 ย่อหน้านำใต้ 2.1–2.4 ----------
INTRO = {
    "2.1 ทฤษฎีเกี่ยวกับความมั่นคงปลอดภัยไซเบอร์":
        "หัวข้อนี้อธิบายแนวคิดด้านความมั่นคงปลอดภัยไซเบอร์ที่โครงงานใช้เป็นพื้นฐาน ได้แก่ กรอบ MITRE ATT&CK "
        "ที่ใช้จัดกลุ่มพฤติกรรมของผู้โจมตี แนวทาง Endpoint Detection and Response และการตรวจจับเชิงพฤติกรรม "
        "ซึ่งจำเป็นต่อการตรวจจับเทคนิค Living off the Land",
    "2.2 สถาปัตยกรรมความปลอดภัยของ macOS":
        "หัวข้อนี้อธิบายกลไกป้องกันที่มาพร้อม macOS และช่องทางที่ระบบปฏิบัติการเปิดให้โปรแกรมภายนอกรับข้อมูลเหตุการณ์ "
        "ได้แก่ Gatekeeper และ XProtect, Endpoint Security Framework และเครื่องมือ eslogger ซึ่งเป็นแหล่งข้อมูลหลักของโครงงานนี้",
    "2.3 มาตรฐานและเครื่องมือด้านการตรวจจับและประเมินผล":
        "หัวข้อนี้อธิบายรูปแบบกฎ Sigma ที่ใช้เป็นแนวทางเขียนกฎตรวจจับ ชุดทดสอบ Atomic Red Team ที่ใช้จำลองการโจมตี "
        "เครื่องมือ ATT&CK Navigator ที่ใช้แสดงความครอบคลุม และตัวชี้วัดที่ใช้ประเมินผลระบบตรวจจับ",
    "2.4 เทคโนโลยีที่ใช้ในการพัฒนาระบบ":
        "หัวข้อนี้อธิบายเทคโนโลยีที่ใช้พัฒนาระบบ ได้แก่ ภาษา Python สำหรับส่วนเก็บข้อมูลและส่วนตรวจจับ "
        "ฐานข้อมูล SQLite สำหรับจัดเก็บเหตุการณ์และการแจ้งเตือน และเฟรมเวิร์ก Streamlit สำหรับส่วนแสดงผล",
}
tpl = find_para(lambda g, t: t.startswith("หัวข้อนี้ทบทวนเครื่องมือบน macOS ที่ใช้ Endpoint Security Framework"))[0].group(0)
ppr = tpl[tpl.index("<w:pPr>"):tpl.index("</w:pPr>") + 8]
assert 'w:firstLine="720"' in ppr and "thaiDistribute" in ppr
for head, body in INTRO.items():
    m = find_para(lambda g, t: t == head and 'w:val="Heading2"' in g)[0]
    nxt = PARA.search(doc, m.end())
    assert 'w:val="Heading3"' in nxt.group(0), head
    doc = doc[:m.end()] + f"<w:p>{ppr}{runs_for(body)}</w:p>" + doc[m.end():]

# ---------- M4 เว้น 1 บรรทัดก่อนหัวข้อ ----------
sp = os.path.join(sys.argv[1], "word/styles.xml")
st = open(sp, encoding="utf-8").read()
for sid in ("Heading2", "Heading3"):
    a = st.index(f'w:styleId="{sid}"')
    b = st.index("</w:style>", a)
    blk = st[a:b]
    nb = blk.replace('<w:spacing w:before="120" w:after="120"', '<w:spacing w:before="600" w:after="120"', 1)
    assert nb != blk, sid
    st = st[:a] + nb + st[b:]
open(sp, "w", encoding="utf-8").write(st)
# หัวข้อแรกที่ตามชื่อบทหรือชื่อภาคผนวกทันที: ชื่อบทเว้นไว้แล้ว 18 pt จึงไม่ต้องเว้นซ้ำ
for head in ("1.1 ความเป็นมาและความสำคัญของปัญหา", "1. ความต้องการของระบบ"):
    m = find_para(lambda g, t: t == head and 'w:val="Heading2"' in g)[0]
    g = m.group(0)
    g2 = g.replace('<w:pStyle w:val="Heading2"/>', '<w:pStyle w:val="Heading2"/><w:spacing w:before="120"/>', 1)
    assert g2 != g and g.count("<w:spacing") == 0
    doc = doc[:m.start()] + g2 + doc[m.end():]

# ---------- M5 ภาคผนวก ----------
n = 0
for m in list(PARA.finditer(doc))[::-1]:
    g = m.group(0)
    if not re.fullmatch(r"ภาคผนวก [ก-ง]", text(g).strip()) or 'w:before="4800"' not in g:
        continue
    name = PARA.search(doc, m.end())
    brk = PARA.search(doc, name.end())
    assert text(brk.group(0)) == "" and '<w:br w:type="page"/>' in brk.group(0)
    ng = name.group(0).replace('<w:spacing w:after="0"/>', '<w:spacing w:after="360"/>', 1)
    assert ng != name.group(0)
    doc = (doc[:m.start()] + g.replace('w:before="4800"', 'w:before="720"', 1) + doc[m.end():name.start()]
           + ng + doc[name.end():brk.start()] + doc[brk.end():])
    n += 1
assert n == 4, n

# ---------- M6 ตาราง ค.1 ----------
i = doc.index(escape("ตารางภาคผนวกที่ ค.1"))
s = doc.index("<w:tbl>", i)
e = doc.index("</w:tbl>", s) + 8
tb = doc[s:e]
for o, nw in (("2900", "3300"), ("3800", "3700"), ("1600", "1300")):
    c = tb.count(f'w:w="{o}"')
    assert c >= 2, (o, c)
    tb = tb.replace(f'<w:gridCol w:w="{o}"/>', f'<w:gridCol w:w="{nw}"/>').replace(f'<w:tcW w:w="{o}" w:type="dxa"/>', f'<w:tcW w:w="{nw}" w:type="dxa"/>')
doc = doc[:s] + tb + doc[e:]

# ---------- M7 สมการเป็น TH Sarabun New ----------
SAR = 'w:ascii="TH Sarabun New" w:hAnsi="TH Sarabun New" w:cs="TH Sarabun New"'


def eq(m):
    x = m.group(0)

    def mr(r):
        y = r.group(0)
        t = "".join(re.findall(r"<m:t[^>]*>([^<]*)</m:t>", y))
        y = y.replace('<m:rPr><m:sty m:val="p"/></m:rPr>', "")
        y = y.replace("<m:r>", "<m:r><m:rPr><m:nor/></m:rPr>", 1)
        it = "<w:i/><w:iCs/>" if t in ("t", "N") else ""
        y = y.replace('<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>', f"<w:rFonts {SAR}/>{it}", 1)
        return y
    return re.sub(r"<m:r>.*?</m:r>", mr, x, flags=re.S)


doc, ne = re.subn(r"<m:oMath>.*?</m:oMath>", eq, doc, flags=re.S)
assert ne == 5, ne
assert doc.count("<m:nor/>") == len(re.findall(r"<m:r>", doc))

# ---------- M8 กล่องตัวอย่างกฎ YAML ใน 2.3.1 ให้แยกต่อหน้าได้ ----------
# กล่องสูงเกือบเต็มหน้าและตั้งห้ามแยก จึงขึ้นหน้าใหม่ทั้งกล่อง หน้า 2.3.1 ว่างครึ่งหน้า -> ให้แยกได้เหมือนโค้ดในภาคผนวก ค
i = doc.index("title: LaunchAgent plist Created by Non-")
s = doc.rfind("<w:tbl>", 0, i)
e = doc.index("</w:tbl>", i) + 8
tb = doc[s:e]
assert len(re.findall(r"<w:tr[ >]", tb)) == 1 and tb.count("<w:cantSplit/>") == 1, tb.count("<w:cantSplit/>")
tb = tb.replace("<w:cantSplit/>", "").replace("<w:keepNext/>", "")
doc = doc[:s] + tb + doc[e:]

# ---------- M9 กล่องรูป (ตารางช่องเดียว) ต้องอยู่หน้าเดียวกับชื่อรูปใต้กล่อง ----------
# กล่องตัวอย่างไฟล์กฎในรูปที่ 3.8 ไม่มี keepNext ชื่อรูปจึงหลุดไปต้นหน้าถัดไปเมื่อหัวข้อเว้นระยะมากขึ้น
ITEM = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>|<w:tbl>.*?</w:tbl>", re.S)
its = list(ITEM.finditer(doc))
fixed = []
for a_, b_ in list(zip(its, its[1:]))[::-1]:
    if a_.group(0).startswith("<w:tbl>") and re.match(r"รูป(?:ภาคผนวก)?ที่ [ก-ฮ0-9]+\.\d+ ", text(b_.group(0)).strip()):
        t = a_.group(0)
        last = re.findall(r"<w:tr[ >].*?</w:tr>", t, re.S)[-1]
        nl = re.sub(r"<w:pPr>(?!<w:keepNext/>)", "<w:pPr><w:keepNext/>", last)
        nl = re.sub(r"<w:p( [^>]*)?>(?!<w:pPr>)", lambda m: m.group(0) + "<w:pPr><w:keepNext/></w:pPr>", nl)
        if nl != last:
            fixed.append(text(b_.group(0))[:12])
            doc = doc[:a_.start()] + t.replace(last, nl) + doc[a_.end():]
assert fixed, fixed
print("M9:", fixed, file=sys.stderr)

# ---------- M10 ตารางที่ 2.3 แบ่งหน้าได้ (ทุกแถวตั้ง keepNext ทั้งตารางจึงขึ้นหน้าใหม่ หน้าก่อนว่าง 42%) ----------
i = find_para(lambda g, x: x.startswith("ตารางที่ 2.3 สรุปตัวชี้วัด"))[0].start()
s = doc.index("<w:tbl>", i)
e = doc.index("</w:tbl>", s) + 8
rows = re.findall(r"<w:tr[ >].*?</w:tr>", doc[s:e], re.S)
tb = doc[s:e]
for r in rows:
    if "<w:tblHeader/>" not in r:
        tb = tb.replace(r, r.replace("<w:keepNext/>", ""), 1)
assert tb != doc[s:e]
doc = doc[:s] + tb + doc[e:]

# ---------- M11 ย่อหน้าเนื้อหาใต้ 2.4.2 SQLite เป็นตัวหนาทั้งย่อหน้า (ตกค้างจากหัวข้อ) ----------
m = find_para(lambda g, x: x.startswith("SQLite เป็นระบบจัดการฐานข้อมูล"))[0]
g = m.group(0)
doc = doc[:m.start()] + g[:g.index("</w:pPr>") + 8] + runs_for(text(g)) + "</w:p>" + doc[m.end():]

# M11b ข้อสุดท้ายของ 1.3.3 เป็นตัวหนาทั้งข้อและไม่จัด Thai Distributed ต่างจากข้ออื่นในรายการเดียวกัน
m = find_para(lambda g, x: x.startswith("รูปแบบผลลัพธ์ของ eslogger อาจเปลี่ยนแปลงระหว่างเวอร์ชัน"))[0]
g = m.group(0)
ppr = g[:g.index("</w:pPr>") + 8]
assert "<w:jc " not in ppr
ppr = ppr.replace('<w:spacing w:after="120"/>', '<w:spacing w:after="120"/><w:jc w:val="thaiDistribute"/>', 1)
assert "thaiDistribute" in ppr
doc = doc[:m.start()] + ppr + runs_for(text(g)) + "</w:p>" + doc[m.end():]

# ---------- M13 ภาษาไทยในกล่องโค้ดใช้ TH Sarabun New ----------
# run โค้ดตั้ง w:cs="TH Sarabun New" ไว้แล้วแต่ไม่มี <w:cs/> Word จึงวาดอักษรไทยด้วย Courier New ซึ่งไม่มีอักษรไทย
# แล้วไปใช้ Tahoma แทน -> แยก run ส่วนที่เป็นไทยออกมาใส่ <w:cs/> และขนาดไทย 14 pt เท่ากับโค้ดภาคผนวก ค
CODE_TH = re.compile(r"[฀-๿]+(?:[ ]+[฀-๿]+)*")


def code_run(m):
    r = m.group(0)
    if "Courier New" not in r or not re.search(r"<w:t[^>]*>[^<]*[฀-๿]", r):
        return r
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", r, re.S).group(0)
    lrpb = "<w:lastRenderedPageBreak/>" if "<w:lastRenderedPageBreak/>" in r else ""
    t = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", r)))
    th_rpr = re.sub(r'<w:szCs w:val="\d+"/>', '<w:szCs w:val="28"/><w:cs/>', rpr)
    assert "<w:cs/>" in th_rpr
    out, pos = [], 0
    for mm in CODE_TH.finditer(t):
        if mm.start() > pos:
            out.append((rpr, t[pos:mm.start()]))
        out.append((th_rpr, mm.group(0)))
        pos = mm.end()
    if pos < len(t):
        out.append((rpr, t[pos:]))
    return "".join(f'<w:r>{rp}{lrpb if k == 0 else ""}<w:t xml:space="preserve">{escape(x)}</w:t></w:r>'
                                    for k, (rp, x) in enumerate(out))


n_before = len(re.findall(r"<w:r[ >]", doc))
doc = re.sub(r"<w:r>(?:(?!</w:r>).)*</w:r>", code_run, doc, flags=re.S)
left = [r for r in re.findall(r"<w:r[ >].*?</w:r>", doc, re.S)
        if "Courier New" in r and re.search(r"<w:t[^>]*>[^<]*[฀-๿]", r) and "<w:cs/>" not in r]
assert not left, len(left)
# กล่องโค้ดนอกภาคผนวก ค (ภาคผนวก ก, 2.3.1, รูปที่ 3.8) ใช้ระยะบรรทัดอัตโนมัติ บรรทัดที่มีไทย 14 pt จะสูงกว่าบรรทัดอื่น
# -> ระยะบรรทัดคงที่ 13 pt เท่าภาคผนวก ค


def code_para(m):
    g = m.group(0)
    if "Courier New" not in g or 'w:lineRule="exact"' in g:
        return g
    ppr = re.search(r"<w:pPr>(.*?)</w:pPr>", g, re.S)
    assert ppr and "<w:spacing" not in ppr.group(1) and re.fullmatch(r"(<w:keepNext/>)?(<w:rPr>.*</w:rPr>)?", ppr.group(1), re.S), g[:200]
    return g.replace(ppr.group(0), ppr.group(0).replace("</w:pPr>", "").replace(
        ppr.group(1), re.sub(r"(<w:rPr>|$)", r'<w:spacing w:after="0" w:line="260" w:lineRule="exact"/>\1', ppr.group(1), count=1)) + "</w:pPr>", 1)


doc = PARA.sub(code_para, doc)
assert not [g for g in PARA.findall(doc) if "Courier New" in g and 'w:lineRule="exact"' not in g]
print(f"M13: run โค้ด {n_before} -> {len(re.findall(r'<w:r[ >]', doc))}", file=sys.stderr)

# ---------- M14 เวอร์ชัน macOS ให้ตรงกันทั้งเล่ม (1.3.3 และตาราง 1.1 เขียน 27.2 build 26B123) ----------
for old, new, n in (("<w:t>27 (</w:t>", "<w:t>27.2 (</w:t>", 1),                       # 1.3.1 (แยก run)
                    ("<w:t>macOS 27</w:t>", "<w:t>macOS 27.2</w:t>", 1),              # ตาราง 1.1 แถว eslogger
                    ('<w:t xml:space="preserve">macOS 27 (Golden Gate) </w:t>',
                     '<w:t xml:space="preserve">macOS 27.2 (Golden Gate) </w:t>', 1)):  # 2.2.3
    assert doc.count(old) == n, (old, doc.count(old))
    doc = doc.replace(old, new)
assert not re.search(r"macOS 27(?![.\d])", "".join(text(m.group(0)) for m in PARA.finditer(doc)))
# "27.2" ทำให้ 1.3.1 ยาวขึ้น 1 บรรทัด ("ตารางที่ 1.1" ตกบรรทัดใหม่) ทุกอย่างหลังจากนั้นเลื่อนลง ตาราง 1.1 หลุดไปหน้าถัดไป
# หน้า 7 เหลือ 4 บรรทัด -> ตัดคำฟุ่มเฟือย "โดยรายละเอียด" และ "ในโครงงาน" (ไม่มีข้อเท็จจริงหาย) ให้กลับมายาวเท่าเดิม
m = find_para(lambda g, x: x.startswith("ระบบทำงานบนเครื่อง MacBook Air M2") and "macOS 27.2 (Golden Gate)" in x)[0]
g = m.group(0)
t = text(g)
old = "ไม่ต้องใช้เซิร์ฟเวอร์แยก โดยรายละเอียดอุปกรณ์และซอฟต์แวร์ที่ใช้ในโครงงานแสดงดังตารางที่ 1.1"
assert t.count(old) == 1 and t.endswith(old)
assert "<w:b/>" not in g and "<w:i/>" not in g
t = t.replace(old, "ไม่ต้องใช้เซิร์ฟเวอร์แยก อุปกรณ์และซอฟต์แวร์ที่ใช้แสดงดังตารางที่ 1.1")
doc = doc[:m.start()] + g[:g.index("</w:pPr>") + 8] + runs_for(t) + "</w:p>" + doc[m.end():]

# ---------- M15 3.5 ไม่ระบุชื่อเครื่องมือทำต้นแบบหน้าจอ (อาจารย์ที่ปรึกษาแจ้งทางโทรศัพท์ 10 ธ.ค. 2569) ----------
# "ที่เขียนเองทั้งหมด" หมายถึงไม่ใช้ widget สำเร็จรูปของ Streamlit จึงเขียนให้ตรงความหมายว่า "ที่เขียนขึ้นเฉพาะ"
m = find_para(lambda g, x: "ด้วยเครื่องมือ Claude Design ก่อน" in x)[0]
g = m.group(0)
t = text(g)
for old, new in (("ผู้จัดทำออกแบบต้นแบบหน้าจอ (mockup) ด้วยเครื่องมือ Claude Design ก่อน", "ขั้นแรกจัดทำต้นแบบหน้าจอ (mockup)"),
                 ("HTML และ CSS ที่เขียนเองทั้งหมดภายใน", "HTML และ CSS ที่เขียนขึ้นเฉพาะภายใน")):
    assert t.count(old) == 1, old
    t = t.replace(old, new)
doc = doc[:m.start()] + g[:g.index("</w:pPr>") + 8] + runs_for(t) + "</w:p>" + doc[m.end():]
assert "Claude Design" not in "".join(text(m.group(0)) for m in PARA.finditer(doc))

# ---------- M12 ไม่ให้มีหน้าว่าง ----------
# ย่อหน้าว่างท้ายหน้าที่เต็มพอดีล้นไปขึ้นหน้าใหม่ แล้วตัวแบ่งหน้า/ตัวแบ่ง section ทำให้หน้านั้นว่างทั้งหน้า
# (หน้า 8 ก่อน Gantt Chart และหน้าก่อนภาคผนวก ค) ย่อหน้าว่างท้ายหน้าไม่มีผลต่อสิ่งที่เห็น จึงลบออกได้
# ตาราง 1.2 (Gantt) สูงเกือบเต็มหน้า ให้ขึ้นหน้าใหม่เสมอ แทนการพึ่งย่อหน้าว่างสองย่อหน้าหลังตาราง 1.1
m = find_para(lambda g, x: x.startswith("ตารางที่ 1.2 Gantt Chart"))[0]
g = m.group(0)
assert "<w:pageBreakBefore/>" not in g and "<w:pPr><w:keepNext/>" in g
doc = doc[:m.start()] + g.replace("<w:pPr><w:keepNext/>", "<w:pPr><w:keepNext/><w:pageBreakBefore/>", 1) + doc[m.end():]


def is_empty(g):
    return g.startswith("<w:p") and not re.search(r"<w:t[ >]|<w:drawing|<w:pict|<w:object|<w:sectPr|<w:br|<m:oMath|<w:fldChar|<w:instrText", g)


def forces_break(g):
    return g.startswith("<w:p") and ("<w:pageBreakBefore/>" in g or ("<w:sectPr" in g and not re.search(r"<w:t[ >]", g)))


removed = 0
while True:
    its = list(ITEM.finditer(doc))
    hit = next((a_ for a_, b_ in zip(its, its[1:]) if is_empty(a_.group(0)) and forces_break(b_.group(0))), None)
    if hit is None:
        break
    doc = doc[:hit.start()] + doc[hit.end():]
    removed += 1
# ย่อหน้าที่ถือตัวแบ่ง section เองก็สูงหนึ่งบรรทัด ทำให้สูงแค่ 1 pt
sect_paras = 0
for m in list(PARA.finditer(doc))[::-1]:
    g = m.group(0)
    if "<w:sectPr" in g and not re.search(r"<w:t[ >]", g) and 'w:lineRule="exact"' not in g:
        g2 = re.sub(r"<w:spacing [^>]*/>", '<w:spacing w:after="0" w:line="20" w:lineRule="exact"/>', g, count=1)
        if g2 == g:
            g2 = g.replace("<w:pPr>", '<w:pPr><w:spacing w:after="0" w:line="20" w:lineRule="exact"/>', 1)
        doc = doc[:m.start()] + g2 + doc[m.end():]
        sect_paras += 1
print(f"M12: ลบย่อหน้าว่างก่อนตัวแบ่งหน้า {removed}, ย่อหน้าแบ่ง section สูง 1 pt {sect_paras}", file=sys.stderr)
assert removed >= 3, removed

# ---------- จำนวนหน้า ----------
pages = os.environ.get("PAGES")
if pages:
    for k in ("เกียรติเฉลิมคุณ, ", "Sumethi Kiatchalermkhun"):
        i = doc.index(k)
        s, e = doc.rfind("<w:p", 0, i), doc.index("</w:p>", i)
        p2, c = re.subn(r'(<w:t(?: xml:space="preserve")?>[^<]*?)\d+( หน้า| pages\.)', rf"\g<1>{pages}\2", doc[s:e])
        if c == 0:
            p2, c = re.subn(r'(<w:t(?: xml:space="preserve")?>)\d+(</w:t>)', rf"\g<1>{pages}\2", doc[s:e])
        assert c == 1, (k, c)
        doc = doc[:s] + p2 + doc[e:]

T.write_doc(doc)
print("manual round: M1–M7", file=sys.stderr)
