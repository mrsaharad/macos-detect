"""ตรวจรวมขั้นสุดท้ายก่อนทำ PDF เล่ม — ต้องรันทุกครั้งก่อนเขียนทับเล่มหรือส่ง PDF ให้ผู้ใช้
รัน: python final_check.py <out.docx> <out.pdf จาก Word> [โฟลเดอร์ภาพย่อ]
ข้อ FAIL ต้องแก้ก่อน; ข้อ WARN ต้องเปิดดูด้วยตาและอธิบายได้; จบแล้วต้องดูภาพย่อทุกหน้าที่สร้างไว้

ตรวจ:
 1 จำนวนหน้า PDF ตรงกับ "N หน้า" / "N pages." ในบทคัดย่อ
 2 หน้าว่าง (มีแค่เลขหน้า) และปัญหาจัดหน้าจาก layout_check.py
 3 ย่อหน้าว่างก่อนตัวแบ่งหน้า/section ใน docx (ต้นเหตุหน้าว่าง)
 4 ตัวอักษรห่าง (stretch_check.py) เกิน 16% นอกจากหัวตาราง Gantt และปก
 5 ช่องไฟห่าง (gap_check.py)
 6 เลขหน้าในสารบัญ สารบัญตาราง สารบัญรูป ตรงกับหน้าที่หัวข้อ/ชื่อตาราง/ชื่อรูปอยู่จริง
 7 ฟอนต์ใน PDF นอกจาก TH Sarabun New (Courier New สำหรับโค้ดได้)
 8 อักษรไทยในกล่องโค้ดที่ไม่มี <w:cs/> (Word จะแสดงเป็น Tahoma)
 9 ย่อหน้าเนื้อหาที่เป็นตัวหนาทั้งย่อหน้า
10 ภาพย่อทุกหน้า 12 หน้าต่อภาพ ขนาดพอเห็นหน้าว่างและหน้าโล่ง"""
import html
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
docx, pdf = sys.argv[1], sys.argv[2]
thumbs = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(pdf)), "thumbs")
fails, warns = [], []


def run(*a):
    return subprocess.run(list(a), capture_output=True, text=True).stdout


def norm(s):
    s = re.sub(r"[\sัิ-ฺ็-๎\uf700-\uf7ff\-‑­–—.]", "", s)   # PUA: วรรณยุกต์/สระของ Sarabun ใน PDF
    return s.replace("ำ", "า").replace("ํ", "")


doc = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
PARA = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>", re.S)
ITEM = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>|<w:tbl>.*?</w:tbl>", re.S)


def text(x):
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x.replace("<w:noBreakHyphen/>", "<w:t>-</w:t>"))))


pages_txt = run("pdftotext", "-layout", pdf, "-").split("\f")[:-1]
n_pages = len(pages_txt)

# 1 จำนวนหน้า
claims = re.findall(r"(\d+) (?:หน้า|pages\.)$", "\n".join(text(m.group(0)).strip() for m in PARA.finditer(doc)), re.M)
if not claims:
    fails.append("1 ไม่พบจำนวนหน้าในบทคัดย่อ")
for c in claims:
    if int(c) != n_pages:
        fails.append(f"1 บทคัดย่อเขียน {c} หน้า แต่ PDF มี {n_pages} หน้า")

# 2 layout
for ln in run(PY, os.path.join(HERE, "layout_check.py"), pdf).splitlines():
    (fails if "หน้าว่าง" in ln else warns).append(f"2 {ln}")

# 3 ย่อหน้าว่างก่อนตัวแบ่ง
its = list(ITEM.finditer(doc))
for a, b in zip(its, its[1:]):
    ga, gb = a.group(0), b.group(0)
    empty = ga.startswith("<w:p") and not re.search(r"<w:t[ >]|<w:drawing|<w:pict|<w:object|<w:sectPr|<w:br|<m:oMath|<w:fldChar", ga)
    brk = gb.startswith("<w:p") and ("<w:pageBreakBefore/>" in gb or ("<w:sectPr" in gb and not re.search(r"<w:t[ >]", gb)))
    if empty and brk:
        fails.append(f"3 ย่อหน้าว่างก่อนตัวแบ่งหน้า ก่อน: {text(gb)[:40] or '(ตัวแบ่ง section)'}")

# 4 ตัวอักษรห่าง
for ln in run(PY, os.path.join(HERE, "stretch_check.py"), pdf, "0.16").splitlines()[1:]:
    p, pct, body = (ln.split("\t") + ["", ""])[:3]
    if "ม.ค." in body or p in ("p1", "p3"):
        continue                     # หัวตาราง Gantt ช่องเดือนแคบ และชื่อเรื่องบนปก (ทราบแล้ว)
    fails.append(f"4 ตัวอักษรห่าง {p} {pct}: {body[:50]}")
top = run(PY, os.path.join(HERE, "stretch_check.py"), pdf, "0.14").splitlines()[1:]
body_top = [l for l in top if "ม.ค." not in l and not l.startswith(("p1\t", "p3\t"))]
print(f"   ตัวอักษรห่างสูงสุดในเนื้อหา: {body_top[0].split(chr(9))[1] if body_top else '< 14%'}")

# 5 ช่องไฟ
gaps = [l for l in run(PY, os.path.join(HERE, "gap_check.py"), pdf, "0.5").splitlines() if l.startswith("p")]
big = [l for l in gaps if float(l.split("\t")[1].rstrip("em")) >= 1.0 and "....." not in l]   # สารบัญ: ช่องหลังเลขตารางเป็น tab
warns += [f"5 ช่องไฟห่าง {l[:70]}" for l in big]
print(f"   ช่องไฟเกิน 0.5 em: {len(gaps)} บรรทัด (เกิน 1 em: {len(big)})")

# 6 สารบัญ: เลขหน้าที่พิมพ์บนหัวกระดาษ -> หน้า PDF
THAI_NUM = "กขคงจฉชซฌญฎฏฐฑฒณดตถทธนบปผฝพฟภมยรลวศษสหฬอฮ"   # thaiLetters ของ Word (ไม่มี ฃ ฅ)
shown = []
for t in pages_txt:
    first = next((l.strip() for l in t.splitlines() if l.strip()), "")
    shown.append(first if re.fullmatch(r"\d+|[ก-ฮ]", first) else None)


def step(num, d):
    if num.isdigit():
        return str(int(num) + d) if int(num) + d > 0 else None
    k = THAI_NUM.find(num) + d
    return THAI_NUM[k] if 0 <= k < len(THAI_NUM) else None


printed = {}
for i in range(len(shown)):
    num = shown[i]
    if num is None and i + 1 < len(shown) and shown[i + 1]:
        num = step(shown[i + 1], -1)        # หน้าแรกของบท/ภาคผนวกไม่พิมพ์เลขหน้า: อนุมานจากหน้าถัดไป
    if num is None and i > 0 and shown[i - 1]:
        num = step(shown[i - 1], +1)
    if num:
        printed.setdefault(num, i + 1)
ALIAS = {norm("บทคัดย่อภาษาไทย"): norm("บทคัดย่อ"), norm("บทคัดย่อภาษาอังกฤษ"): norm("Abstract")}
toc_pages = [i for i, t in enumerate(pages_txt, 1)
             if re.match(r"\s*(?:[ก-ฮ]\s+)?สารบัญ", "\n".join(l for l in t.splitlines() if l.strip()))]
page_norm = {i: norm(t) for i, t in enumerate(pages_txt, 1)}
checked = 0
for tp in toc_pages:
    prev = ""
    for ln in pages_txt[tp - 1].splitlines():
        m = re.match(r"\s*(.+?)\s*\.{4,}\s*([ก-ฮ]|\d+)\s*$", ln)
        if not m:
            prev = ln.strip()
            continue
        title, num = m.group(1), m.group(2)
        key = norm(title)
        if len(key) < 12:
            key = norm(prev + title)
        prev = ""
        key = ALIAS.get(key, key)
        target = printed.get(num)
        checked += 1
        if target is None:
            fails.append(f"6 สารบัญ: ไม่มีหน้าที่พิมพ์เลข {num} ({title[:40]})")
        elif key[:40] not in page_norm[target]:
            fails.append(f"6 สารบัญ: '{title[:40]}' ระบุหน้า {num} แต่ไม่พบในหน้านั้น")
print(f"   ตรวจรายการสารบัญ {checked} รายการ ใน {len(toc_pages)} หน้าสารบัญ")
if checked < 100:
    fails.append(f"6 ตรวจรายการสารบัญได้แค่ {checked} รายการ (อ่านสารบัญไม่ครบ?)")

# 7 ฟอนต์
fonts = set()
for ln in run("pdffonts", pdf).splitlines()[2:]:
    fonts.add(re.sub(r"^[A-Z]{6}\+", "", ln.split()[0]))
odd = sorted(f for f in fonts if not f.startswith(("THSarabunNew", "CourierNew")))
warns.append(f"7 ฟอนต์อื่นใน PDF (ต้องตรวจว่าเป็นแค่ช่องว่าง/รูป/อีโมจิในโค้ด): {', '.join(odd)}")

# 8 ไทยในโค้ด
bad = [r for r in re.findall(r"<w:r[ >].*?</w:r>", doc, re.S)
       if "Courier New" in r and re.search(r"<w:t[^>]*>[^<]*[ก-๙]", r) and "<w:cs/>" not in r]
if bad:
    fails.append(f"8 อักษรไทยในกล่องโค้ดไม่มี <w:cs/> {len(bad)} run (จะแสดงเป็น Tahoma)")

# 9 ตัวหนาทั้งย่อหน้า
for m in PARA.finditer(doc):
    g = m.group(0)
    runs = [r for r in re.findall(r"<w:r[ >].*?</w:r>", g, re.S) if "<w:t" in r]
    t = text(g)
    if len(t) > 90 and runs and all("<w:b/>" in r for r in runs) and not t.startswith(("รูปที่", "ตารางที่", "รูปภาคผนวกที่", "ตารางภาคผนวกที่")):
        warns.append(f"9 ตัวหนาทั้งย่อหน้า: {t[:50]}")

# 10 ภาพย่อ
os.makedirs(thumbs, exist_ok=True)
for f in os.listdir(thumbs):
    os.remove(os.path.join(thumbs, f))
subprocess.run(["pdftoppm", "-r", "30", "-png", pdf, os.path.join(thumbs, "p")], check=True)
try:
    from PIL import Image, ImageDraw
    fs = sorted(f for f in os.listdir(thumbs) if f.startswith("p-"))
    for g in range(0, len(fs), 12):
        ims = [Image.open(os.path.join(thumbs, f)) for f in fs[g:g + 12]]
        w, h = ims[0].size
        sheet = Image.new("RGB", (6 * (w + 8), 2 * (h + 8)), "gray")
        for k, im in enumerate(ims):
            x, y = (k % 6) * (w + 8), (k // 6) * (h + 8)
            sheet.paste(im, (x, y))
            ImageDraw.Draw(sheet).text((x + 4, y + 4), str(g + k + 1), fill="red")
        sheet.save(os.path.join(thumbs, f"sheet{g // 12 + 1:02d}.png"))
    for f in fs:
        os.remove(os.path.join(thumbs, f))
except ImportError:
    warns.append("10 ไม่มี PIL: ดูหน้าใน PDF ทีละหน้าแทน")

print(f"\nPDF {n_pages} หน้า")
for f in fails:
    print("FAIL", f)
for w in warns:
    print("WARN", w)
print(f"\nภาพย่อสำหรับดูด้วยตาทุกหน้า: {thumbs}/sheet*.png")
print("ผล:", "ไม่ผ่าน" if fails else "ผ่าน (ยังต้องดูภาพย่อทุกหน้าและอธิบาย WARN ทุกข้อ)")
sys.exit(1 if fails else 0)
