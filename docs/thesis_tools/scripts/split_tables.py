"""แบ่งตารางที่ข้ามหน้าเป็นหลายตาราง และใส่คำบรรยาย "ตารางที่ X.Y ชื่อ (ต่อ)" บนหน้าถัดไป
ตาม PJTP2 "เป็นตารางเดียวแต่แบ่งใส่สองหน้า (หมายเลขตารางเดียวกัน แต่ใช้คำว่า ต่อ)" และคู่มือการพิมพ์เล่ม ตัวอย่างที่ 17
- ให้ Word จัดหน้า (ข้อความไทยตัดบรรทัดต่างจาก LibreOffice) แล้วถาม Word ตรงๆ ว่าแต่ละแถวของแต่ละตารางอยู่หน้าไหน
  (AppleScript: get range information ... active end page number) — เดาจากข้อความใน PDF ผิดเมื่อข้อความในแถวซ้ำกับที่อื่นในหน้า
- คำบรรยาย (ต่อ) ใช้ pageBreakBefore เพื่อให้อยู่หน้าใหม่เสมอ ตารางใหม่มีแถวหัวเดิม และทุกแถวตั้ง cantSplit
- วนจนไม่มีตารางส่วนใดข้ามหน้า (ตารางยาวหลายหน้าแบ่งได้หลายครั้ง)
วิธีใช้: python split_tables.py <docx เข้า> <โฟลเดอร์ทำงาน>   → <โฟลเดอร์ทำงาน>/out.docx"""
import html
import os
import re
import shutil
import subprocess
import sys
import zipfile

SRC, W = sys.argv[1], sys.argv[2]
ITEM = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>|<w:tbl>.*?</w:tbl>", re.S)
CAP = re.compile(r"ตาราง(?:ภาคผนวก)?ที่ ([ก-ฮ0-9]+\.\d+) ")


def word_rows(docx):
    """เลขหน้าของทุกแถวในทุกตาราง (ลำดับตารางระดับบนสุดเหมือนใน document.xml)"""
    c = os.path.expanduser("~/Library/Containers/com.microsoft.Word/Data/Documents/toc_render")
    os.makedirs(c, exist_ok=True)
    src = os.path.join(c, "split.docx")
    shutil.copy(docx, src)
    script = (f'with timeout of 900 seconds\ntell application "Microsoft Word"\nopen POSIX file "{src}"\ndelay 3\n'
              'set d to active document\nset out to ""\nrepeat with i from 1 to (count of tables of d)\n'
              'set t to table i of d\nset s to ""\ntry\nrepeat with r from 1 to (count of rows of t)\n'
              'set s to s & " " & (get range information (text object of row r of t) information type active end page number)\n'
              'end repeat\non error\nset s to " X"\nend try\n'      # ตารางที่มีช่องผสานแนวตั้ง Word เข้าถึงทีละแถวไม่ได้
              'set out to out & s & linefeed\nend repeat\nclose d saving no\nreturn out\nend tell\nend timeout')
    for attempt in range(3):          # Word ผ่าน AppleScript ล้มเป็นครั้งคราว: ปิดเอกสารที่ค้างแล้วลองใหม่
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
        if res.returncode == 0:
            break
        subprocess.run(["osascript", "-e", 'tell application "Microsoft Word" to close every document saving no'], capture_output=True)
    else:
        raise RuntimeError(res.stderr)
    r = res.stdout
    return [None if ln.split() == ["X"] else [int(x) for x in ln.split()] for ln in r.strip("\n").split("\n")]




def text(x):
    x = x.replace("<w:noBreakHyphen/>", "<w:t>-</w:t>")
    return html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x)))






def pieces(doc):
    """(caption match, table match) ทุกคู่ในเนื้อหา (หลังบทที่ 1)"""
    its = list(ITEM.finditer(doc))
    start = next(i for i, m in enumerate(its) if text(m.group(0)).strip() == "บทที่ 1")
    out = []
    for a, b in zip(its[start:], its[start + 1:]):
        g = a.group(0)
        if g.startswith("<w:p") and "<w:b/>" in g and CAP.match(text(g).strip()) and b.group(0).startswith("<w:tbl>"):
            out.append((a, b))
    return out




def find_breaks(doc, rowpages):
    tbls = [m.start() for m in re.finditer(r"<w:tbl>", doc)]
    assert len(tbls) == len(rowpages), (len(tbls), len(rowpages))
    res = []
    for cap, tb in pieces(doc):
        pg = rowpages[tbls.index(tb.start())]
        if pg is None:
            print(f"  ข้าม (Word อ่านทีละแถวไม่ได้): {text(cap.group(0))[:50]}", file=sys.stderr)
            continue
        rows = re.findall(r"<w:tr[ >].*?</w:tr>", tb.group(0), re.S)
        assert len(rows) == len(pg), (text(cap.group(0)), len(rows), len(pg))
        ri = next((i for i in range(1, len(pg)) if pg[i] > pg[0]), None)
        if ri is not None:
            hdr = sum(1 for r in rows if "<w:tblHeader/>" in r)
            assert ri > hdr, (text(cap.group(0)), ri, hdr)       # หัวตารางต้องไม่แยกจากแถวแรก
            res.append((cap, tb, ri, pg[ri]))
    return res


def fix(r):
    """แถวไม่แยกข้ามหน้า — ต้องตั้งก่อนจัดหน้ารอบแรก ไม่งั้นแถวที่เคยแยกจะย้ายหน้าหลังแบ่งตาราง"""
    if "<w:cantSplit/>" in r:
        return r
    if "<w:trPr>" in r:
        return r.replace("<w:trPr>", "<w:trPr><w:cantSplit/>", 1)
    return re.sub(r"(<w:tr(?: [^>]*)?>)", r"\1<w:trPr><w:cantSplit/></w:trPr>", r, count=1)


def cant_split_all(doc):
    for cap, tb in pieces(doc)[::-1]:
        t = tb.group(0)
        doc = doc[:tb.start()] + re.sub(r"<w:tr[ >].*?</w:tr>", lambda m: fix(m.group(0)), t, flags=re.S) + doc[tb.end():]
    return doc


def split(doc, cap, tb, ri):
    t = tb.group(0)
    head = t[:t.index("<w:tr")]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", t, re.S)
    hdr = [r for r in rows if "<w:tblHeader/>" in r]
    # ถ้าส่วนต่อของตารางเดียวกันตามมาทันที (แถวท้ายถูกดันลงหน้าถัดไปเพราะตารางก่อนหน้าถูกแบ่ง) ย้ายแถวไปรวมกับส่วนต่อนั้น
    # แทนการสร้างส่วนต่อใหม่ที่มีแถวเดียวในหน้า
    nc = ITEM.search(doc, tb.end())
    nt = ITEM.search(doc, nc.end()) if nc else None
    num = CAP.match(text(cap.group(0)).strip()).group(1)
    ncap = text(nc.group(0)).strip() if nc else ""
    if nt and nt.group(0).startswith("<w:tbl>") and ncap.endswith("(ต่อ)") and CAP.match(ncap) and CAP.match(ncap).group(1) == num:
        t2 = nt.group(0)
        r2 = re.findall(r"<w:tr[ >].*?</w:tr>", t2, re.S)
        h2 = sum(1 for r in r2 if "<w:tblHeader/>" in r)
        k = t2.index(r2[h2])
        t2 = t2[:k] + "".join(rows[ri:]) + t2[k:]
        t1 = head + "".join(rows[:ri]) + "</w:tbl>"
        return doc[:tb.start()] + t1 + doc[tb.end():nt.start()] + t2 + doc[nt.end():]
    t1 = head + "".join(rows[:ri]) + "</w:tbl>"
    t2 = head + "".join(hdr + rows[ri:]) + "</w:tbl>"
    c = re.sub(r' w14:(?:paraId|textId)="[0-9A-F]+"', "", cap.group(0))
    if not text(c).strip().endswith("(ต่อ)"):
        c = re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)(?!.*<w:t[ >])", lambda m: m.group(1) + m.group(2).rstrip() + " (ต่อ)" + m.group(3),
                   c, count=1, flags=re.S)
    if "<w:pageBreakBefore/>" not in c:
        c = re.sub(r"(<w:pPr>(?:<w:pStyle [^>]*/>)?(?:<w:keepNext/>)?(?:<w:keepLines/>)?)", r"\1<w:pageBreakBefore/>", c, count=1)
    assert "<w:pageBreakBefore/>" in c and text(c).endswith("(ต่อ)"), text(c)
    return doc[:tb.start()] + t1 + c + t2 + doc[tb.end():]


if __name__ == "__main__":
    shutil.rmtree(os.path.join(W, "u"), ignore_errors=True)
    os.makedirs(W, exist_ok=True)
    zipfile.ZipFile(SRC).extractall(os.path.join(W, "u"))
    dx = os.path.join(W, "u", "word", "document.xml")
    doc = open(dx, encoding="utf-8").read()
    out = os.path.join(W, "out.docx")
    doc = cant_split_all(doc)
    for it in range(30):
        open(dx, "w", encoding="utf-8").write(doc)
        if os.path.exists(out):
            os.remove(out)
        subprocess.run(f'cd "{W}/u" && zip -XrDyq ../out.docx .', shell=True, check=True)
        br = find_breaks(doc, word_rows(out))
        print(f"รอบ {it + 1}: ตารางข้ามหน้า {[(CAP.match(text(c.group(0)).strip()).group(1), ri, p) for c, _, ri, p in br[:1]]}", file=sys.stderr)
        if not br:
            break
        cap, tb, ri, _ = br[0]       # ทีละตาราง: ส่วนต่อที่เพิ่มขึ้นดันตารางถัดไป ต้องจัดหน้าใหม่ก่อนตัดสินตารางถัดไป
        doc = split(doc, cap, tb, ri)
    else:
        sys.exit("ยังมีตารางข้ามหน้าหลัง 30 รอบ")
