"""หาบรรทัดที่ช่องไฟห่างผิดปกติใน PDF (จาก Word) — ใช้ตำแหน่งคำจาก pdftotext -bbox
รายงานบรรทัดที่มีช่องว่างระหว่างคำกว้างเกิน GAP เท่าของความสูงตัวอักษร
รัน: python3 gap_check.py <pdf> [GAP=1.2]"""
import html
import re
import subprocess
import sys

pdf, GAP = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
xml = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True).stdout
total = 0
for pno, body in enumerate(re.findall(r"<page [^>]*>(.*?)</page>", xml, re.S), 1):
    lines = re.findall(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', body, re.S)
    right = max((float(l[2]) for l in lines), default=0)
    if True:
        for k, (x0, y0, x1, y1, ln) in enumerate(lines):
            ws = [(float(a), float(b), html.unescape(t)) for a, b, t in
                  re.findall(r'<word xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>', ln)]
            if len(ws) < 2 or float(x1) < right - 4:          # บรรทัดที่ไม่ถึงขอบขวา = บรรทัดสุดท้ายของย่อหน้า ไม่ถูกยืด
                continue
            h = float(y1) - float(y0)
            gaps = [(ws[i + 1][0] - ws[i][1], i) for i in range(len(ws) - 1)]
            g, i = max(gaps)
            if g > GAP * h:
                total += 1
                text = " ".join(w[2] for w in ws)
                print(f"p{pno}\t{g / h:.1f}em\t{text[:110]}")
print("รวม", total, "บรรทัด", file=sys.stderr)
