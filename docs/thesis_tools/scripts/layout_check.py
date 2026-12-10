"""ตรวจปัญหาการจัดหน้าจาก PDF ที่ render แล้ว: หน้าโล่งกลางบท, หัวข้อ/ชื่อตารางค้างท้ายหน้า,
ชื่อรูปหลุดไปต้นหน้า, หน้าที่มีเนื้อหาไม่กี่บรรทัด, หน้าว่าง
รัน: python3 layout_check.py <out.pdf>"""
import re
import subprocess
import sys
import html

pdf = sys.argv[1]
xml = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True).stdout
pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
HEAD = re.compile(r"^\d+(\.\d+){1,2}\s+\S")
START = ("บทที่", "ภาคผนวก", "บรรณานุกรม", "ประวัติผู้เขียน", "สารบัญ", "บทคัดย่อ", "Abstract", "กิตติกรรมประกาศ")


def lines_of(body):
    out = []
    for ln in re.findall(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', body, re.S):
        words = re.findall(r">([^<]*)</word>", ln[4])
        out.append((float(ln[1]), float(ln[3]), html.unescape(" ".join(words)).strip()))
    out.sort()
    return [l for l in out if l[2]]


info = []
for i, (w, h, body) in enumerate(pages, 1):
    h = float(h)
    ls = [l for l in lines_of(body) if not (l[0] < 0.11 * h and re.fullmatch(r"[\dก-ฮ]+", l[2]))]  # ตัดเลขหน้า
    info.append((i, h, ls))

for k, (i, h, ls) in enumerate(info):
    if not ls:
        print(f"PDF {i}: หน้าว่าง (มีแค่เลขหน้า)")
        continue
    top, bottom = 0.12 * h, 0.92 * h
    fill = (ls[-1][1] - top) / (bottom - top)
    nxt = info[k + 1][2] if k + 1 < len(info) else []
    nxt_first = nxt[0][2] if nxt else ""
    flags = []
    if fill < 0.6 and nxt and not nxt_first.startswith(START) and not ls[0][2].startswith(START[1:2]):
        flags.append(f"โล่ง {fill:.0%} หน้าถัดไปเริ่ม: {nxt_first[:40]}")
    last = ls[-1][2]
    if HEAD.match(last) and len(last) < 70:
        flags.append(f"หัวข้อค้างท้ายหน้า: {last[:50]}")
    if last.startswith("ตารางที่") and "(ต่อ)" not in last:
        flags.append(f"ชื่อตารางค้างท้ายหน้า: {last[:50]}")
    if ls[0][2].startswith("รูปที่") and ls[0][0] < 0.2 * h:
        flags.append(f"ชื่อรูปอยู่ต้นหน้า: {ls[0][2][:50]}")
    if len(ls) <= 4 and nxt and not nxt_first.startswith(START):
        flags.append(f"มีแค่ {len(ls)} บรรทัด")
    if flags:
        print(f"PDF {i}: " + " | ".join(flags))
