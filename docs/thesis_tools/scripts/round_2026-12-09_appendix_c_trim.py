"""ย่อภาคผนวก ค ให้เหลือโค้ดหลักของระบบ (9 ธ.ค. 2569)
- คงรายการโปรแกรมเฉพาะ collector/, engine/ และ deploy/ (ประมาณ 890 บรรทัด)
- Dashboard, สคริปต์ทดสอบ/วัดผล และชุดทดสอบกฎ ไม่แสดงในเล่ม ให้ดูฉบับเต็มบน GitHub ที่ commit 9e54164
- ตารางภาคผนวกที่ ค.1 เพิ่มคอลัมน์บอกว่าโค้ดของแต่ละไฟล์อยู่ที่ใด
- ถ้าตั้ง PAGES=<จำนวนหน้า> จะแก้จำนวนหน้าทั้งหมดในบทคัดย่อและ Abstract ด้วย"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import thesislib as T  # noqa: E402

# รายชื่อไฟล์และหน้าที่ ใช้ชุดเดียวกับรอบที่ใส่โค้ด (round_2026-11-27_appendix_code.py)
_src = ast.parse(open(os.path.join(HERE, "round_2026-11-27_appendix_code.py"), encoding="utf-8").read())
FILES = next(ast.literal_eval(n.value) for n in _src.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "FILES")

COMMIT = "9e54164"
REPO = "https://github.com/mrsaharad/macos-detect"
CORE = ("collector/", "engine/", "deploy/")
T.open_doc(sys.argv[1])
E = T.Ed(T.read_doc())

# ---------- คำนำภาคผนวก ค ----------
E.rewrite("โปรแกรมของระบบประกอบด้วยไฟล์ตามตารางภาคผนวกที่ ค.1", (
    "โปรแกรมของระบบประกอบด้วยไฟล์ตามตารางภาคผนวกที่ ค.1 ภาคผนวกนี้แสดงรายการโปรแกรมพร้อมคำอธิบาย (comment) "
    "เฉพาะส่วนหลักของระบบ ได้แก่ ส่วนเก็บข้อมูล (collector) ส่วนตรวจจับ (engine) และสคริปต์ติดตั้ง (deploy) "
    "ส่วน Dashboard สคริปต์ทดสอบและวัดผล และชุดทดสอบกฎ ไม่ได้แสดงในเล่มเนื่องจากมีความยาวมาก "
    f"ดูโค้ดฉบับเต็มของทุกไฟล์ได้ที่ {REPO} ที่ commit {COMMIT} ซึ่งเป็นฉบับที่ใช้วัดผลระบบรุ่นที่ 2 "
    "และเป็นฉบับเดียวกับโค้ดในภาคผนวกนี้"))

# ---------- ตารางภาคผนวกที่ ค.1 ----------
rows = [(f, desc, "ภาคผนวก ค" if f.startswith(CORE) else "GitHub") for f, desc in FILES]
E.table_after("ตารางภาคผนวกที่ ค.1 ไฟล์โปรแกรมของระบบ",
              T.table(["ไฟล์", "หน้าที่", "โค้ดอยู่ที่"], rows, [2900, 3800, 1600], center_cols=(2,)))

# ---------- ตัดรายการโปรแกรมที่ไม่ใช่โค้ดหลัก ----------
doc = E.doc
start = doc.index("</w:tbl>", doc.index("ตารางภาคผนวกที่ ค.1 ไฟล์โปรแกรมของระบบ"))
heads = []
for f, _ in FILES:
    m = re.compile(r"<w:p><w:pPr><w:keepNext/><w:spacing w:before=\"240\" w:after=\"60\"/>"
                   r"(?:(?!</w:p>).)*?<w:t[^>]*>" + re.escape(f) + r"</w:t></w:r></w:p>", re.S).search(doc, start)
    assert m, f
    heads.append((m.start(), f))
assert [p for p, _ in heads] == sorted(p for p, _ in heads), "ลำดับหัวข้อไฟล์ไม่ตรงตาราง"
sect = doc.index("<w:sectPr", heads[-1][0])
end = doc.rfind("<w:p>", 0, sect)
end = max(end, doc.rfind("<w:p ", 0, sect))
assert "ภาคผนวก ง" not in doc[heads[0][0]:end]
bounds = [p for p, _ in heads] + [end]


def block(i):
    """โค้ดของไฟล์ที่ i; ไฟล์สั้น (ไม่เกิน 20 บรรทัด) ให้อยู่หน้าเดียวกันทั้งไฟล์ด้วย keepNext"""
    seg = doc[bounds[i]:bounds[i + 1]]
    paras = re.findall(r"<w:p>.*?</w:p>", seg, re.S)
    if len(paras) - 1 <= 20:
        for p in paras[1:-1]:
            seg = seg.replace(p, p.replace("<w:pPr>", "<w:pPr><w:keepNext/>", 1), 1)
    return seg


keep = "".join(block(i) for i, (_, f) in enumerate(heads) if f.startswith(CORE))
E.doc = doc[:heads[0][0]] + keep + doc[end:]
kept = [f for _, f in heads if f.startswith(CORE)]
print("คงไว้:", ", ".join(kept), file=sys.stderr)

# ---------- จำนวนหน้า ----------
pages = os.environ.get("PAGES")
if pages:
    for key in ("จำนวนหน้าทั้งหมด", "Sumethi Kiatchalermkhun"):
        i = E.doc.index(key)
        s, e = E.doc.rfind("<w:p", 0, i), E.doc.index("</w:p>", i)
        p = E.doc[s:e]
        p2, n = re.subn(r'(<w:t xml:space="preserve">)\d+(</w:t>)', rf"\g<1>{pages}\2", p)
        assert n == 1, (key, n)
        E.doc = E.doc[:s] + p2 + E.doc[e:]
    print("จำนวนหน้า:", pages, file=sys.stderr)

T.write_doc(E.doc)
