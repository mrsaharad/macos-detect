"""ปรับรูปแบบโค้ดในภาคผนวก ค ให้อ่านง่ายขึ้น (9 ธ.ค. 2569) — เนื้อหาโค้ดไม่เปลี่ยน
- ระยะบรรทัดแบบ exact ทุกบรรทัดสูงเท่ากัน บรรทัดที่มีภาษาไทยจึงไม่กระโดด
- comment และ docstring เป็นสีเทา ให้โค้ดเด่นกว่าคำอธิบาย
- ขนาดตัวไทย (szCs) ปรับได้ด้วยตัวแปร SZCS (ครึ่งพอยต์), ระยะบรรทัดด้วย LINE (twips)"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402
from thesislib import escape  # noqa: E402

LINE = os.environ.get("LINE", "260")     # 13 pt exact
SZCS = os.environ.get("SZCS", "28")      # ไทย 14 pt (ทดลอง 13 pt แล้วตัวไทยเล็กเกินไป)
GREY = "6B6B6B"
T.open_doc(sys.argv[1])
doc = T.read_doc()

OLD_RPR = ('<w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="TH Sarabun New"/>'
           '<w:sz w:val="20"/><w:szCs w:val="28"/></w:rPr>')
RPR = OLD_RPR.replace('w:val="28"', f'w:val="{SZCS}"')
RPR_C = RPR.replace("<w:sz ", f'<w:color w:val="{GREY}"/><w:sz ')
OLD_SP = '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
NEW_SP = f'<w:spacing w:after="0" w:line="{LINE}" w:lineRule="exact"/>'

a = doc.index(">collector/collector.py</w:t></w:r></w:p><w:p><w:pPr><w:shd")
b = doc.index("<w:sectPr", a)
region = doc[a:b]
HEAD = re.compile(r"<w:t[^>]*>((?:collector|engine|deploy)/[\w./]+)</w:t></w:r></w:p>")
PARA = re.compile(r'<w:p><w:pPr>(<w:keepNext/>)?<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
                  + re.escape(OLD_SP) + r'(<w:ind [^>]*/>)' + re.escape(OLD_RPR) + r"</w:pPr><w:r>"
                  + re.escape(OLD_RPR) + r'<w:t xml:space="preserve">([^<]*)</w:t></w:r></w:p>')


def balanced(s):
    return s.count('"') % 2 == 0 and s.count("'") % 2 == 0


def split(line, lang, state):
    """คืน (โค้ด, comment, state) — state = อยู่ใน docstring ของ Python หรือไม่"""
    st = line.strip()
    if lang == "py":
        if state or st.startswith(('"""', 'r"""')):
            n = line.count('"""')
            return "", line, (state ^ (n % 2 == 1))
    if st.startswith("#"):
        return "", line, state
    for m in re.finditer(r"\s#\s", line):
        if balanced(line[:m.start()]):
            return line[:m.start()], line[m.start():], state
    return line, "", state


def run(text, rpr):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>' if text else ""


out, pos, lang, state, n_code, n_grey = [], 0, "py", False, 0, 0
events = sorted([(m.start(), "h", m) for m in HEAD.finditer(region)] + [(m.start(), "p", m) for m in PARA.finditer(region)],
                key=lambda x: x[0])
for start, kind, m in events:
    if kind == "h":
        lang = "py" if m.group(1).endswith(".py") else "sh"
        state = False
        continue
    out.append(region[pos:m.start()])
    keep, ind, text = m.group(1) or "", m.group(2), html.unescape(m.group(3))
    code, comment, state = split(text, lang, state)
    out.append(f'<w:p><w:pPr>{keep}<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>{NEW_SP}{ind}{RPR}</w:pPr>'
               f'{run(code, RPR)}{run(comment, RPR_C)}</w:p>')
    pos = m.end()
    n_code += 1
    n_grey += bool(comment)
out.append(region[pos:])
new = "".join(out)
assert new.count("<w:p>") == region.count("<w:p>") and OLD_SP not in new, "เหลือย่อหน้าโค้ดที่ไม่ได้แปลง"
doc = doc[:a] + new + doc[b:]

# จำนวนหน้าทั้งหมดในบทคัดย่อ/Abstract (ถ้าตั้ง PAGES)
pages = os.environ.get("PAGES")
if pages:
    for key in ("จำนวนหน้าทั้งหมด", "Sumethi Kiatchalermkhun"):
        i = doc.index(key)
        s, e = doc.rfind("<w:p", 0, i), doc.index("</w:p>", i)
        p2, n = re.subn(r'(<w:t xml:space="preserve">)\d+(</w:t>)', rf"\g<1>{pages}\2", doc[s:e])
        assert n == 1, (key, n)
        doc = doc[:s] + p2 + doc[e:]
T.write_doc(doc)
print(f"ย่อหน้าโค้ด {n_code} บรรทัด, มี comment {n_grey} บรรทัด, LINE={LINE} SZCS={SZCS}", file=sys.stderr)
