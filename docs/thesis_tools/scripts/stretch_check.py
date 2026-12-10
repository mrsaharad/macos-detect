"""วัดว่าบรรทัดไหนตัวอักษรถูกยืด (Thai Distributed) มากเกินไป ใน PDF ที่ export จาก Word
วิธี: เทียบความกว้างจริงของแต่ละคำ (pdftotext -bbox) กับความกว้างปกติที่วัดจากฟอนต์ TH Sarabun New 16 pt
ยืด = ผลรวมความกว้างจริง / ผลรวมความกว้างปกติ - 1  (เฉพาะบรรทัดเต็มที่ชิดขอบขวา)
รัน: python3 stretch_check.py <pdf> [เกณฑ์=0.06]  — พิมพ์ หน้า, % ยืด, ข้อความ เรียงจากมากไปน้อย
หมายเหตุ: Word ใส่สระบน/ล่างและวรรณยุกต์เป็นอักษร PUA ความกว้างศูนย์ ฟอนต์จึงวัดได้ตรงกับที่ export"""
import html
import os
import re
import subprocess
import sys

from PIL import ImageFont

pdf = sys.argv[1]
LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 0.06
FONT = ImageFont.truetype(os.path.expanduser("~/Library/Fonts/THSarabunNew.ttf"), 1000)
SPACE = 0.17 * 16      # ช่องว่างปกติของ TH Sarabun New 16 pt ราว 0.22 em; ช่องไฟที่ถูกยืดแคบกว่านี้
ZW = re.compile(r"[ัิ-ฺ็-๎-]")


def natural(w):
    return FONT.getlength(ZW.sub("", w)) * 16 / 1000


xml = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True).stdout
out = []
for pno, body in enumerate(re.findall(r"<page [^>]*>(.*?)</page>", xml, re.S), 1):
    lines = re.findall(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', body, re.S)
    right = max((float(l[2]) for l in lines), default=0)
    for x0, y0, x1, y1, ln in lines:
        ws = [(float(a), float(b), html.unescape(t)) for a, b, t in
              re.findall(r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>', ln)]
        if len(ws) < 3 or float(x1) < right - 4 or not 14 < float(y1) - float(y0) < 30:
            continue
        # บรรทัดโค้ด: Courier New 10 pt กว้างตัวละ 6.0 pt พอดี และชิดซ้าย จึงไม่มีการยืด แต่ถ้ามีภาษาไทย (Sarabun) ปนอยู่
        # ความกว้างจะผ่านเกณฑ์ 0.6 ด้านล่างและถูกนับผิดว่ายืด -> ข้ามบรรทัดที่มีคำอังกฤษ >= 2 คำ กว้างตัวละ 6.0 pt
        if sum(len(t) >= 3 and t.isascii() and abs((b - a) / len(t) - 6.0) < 0.03 for a, b, t in ws) >= 2:
            continue
        act = float(x1) - float(x0)                     # รวมช่องว่าง: Thai Distributed ยืดทั้งตัวอักษรและช่องว่าง
        # pdftotext แยกตัวอักษรที่ถูกยืดออกเป็นคำย่อย ("ทํ า งาน") — ช่องที่แคบกว่าช่องว่างจริงคือช่องไฟที่ถูกยืด ให้ต่อกลับเป็นคำเดียว
        text = ws[0][2]
        for (a0, a1, _), (b0, _, t) in zip(ws, ws[1:]):
            text += ("" if b0 - a1 < SPACE else " ") + t
        nat = natural(text)
        if nat > 0.6 * act:                             # ตัดบรรทัดที่ไม่ใช่ฟอนต์นี้ (โค้ด Courier ฯลฯ)
            out.append((act / nat - 1, pno, " ".join(w[2] for w in ws)))
out.sort(reverse=True)
for s, p, t in out:
    if s >= LIM:
        print(f"p{p}\t{s * 100:4.1f}%\t{t[:95]}")
print(f"บรรทัดเต็ม {len(out)}, ยืดเกิน {LIM * 100:.0f}%: {sum(s >= LIM for s, _, _ in out)}, "
      f"มัธยฐาน {sorted(s for s, _, _ in out)[len(out) // 2] * 100:.1f}%", file=sys.stderr)
