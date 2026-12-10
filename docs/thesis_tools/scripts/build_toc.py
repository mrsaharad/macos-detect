"""สร้างสารบัญ สารบัญตาราง และสารบัญรูป ตามรูปแบบคู่มือ (ตัวอย่างที่ 8–10)
- รายการ: บทที่ N + หัวข้อ x.x (Heading2) และ x.x.x (Heading3) ตาม PJTP2 "สารบัญจะปรากฏหัวข้อถึงระดับนี้เท่านั้น",
  บรรณานุกรม, ภาคผนวก, ประวัติผู้เขียน, คำบรรยายตาราง/รูป (ย่อหน้าตัวหนา ไม่นับคำบรรยาย "(ต่อ)" ของตารางที่แบ่งหน้า)
- รายการส่วนหน้า บทที่ บรรณานุกรม ภาคผนวก ประวัติผู้เขียน เป็นตัวหนา (คู่มือตัวอย่างที่ 8); หน้าต่อที่เริ่มกลางบทใส่ "บทที่ N (ต่อ)"
- เลขหน้า: แปลงเป็น PDF ด้วย LibreOffice แล้วอ่านเลขหน้าที่พิมพ์บนหัวกระดาษ วนซ้ำจนเลขหน้าคงที่
- หน้าที่รายการล้นไปหน้าถัดไป ใส่หัว "สารบัญ (ต่อ)" + "หน้า" ตามคู่มือ
ข้อจำกัด: เลขหน้าคิดจากการจัดหน้าของ LibreOffice ถ้า Word ตัดหน้าต่างไปเล็กน้อย ต้องตรวจในเล่มอีกครั้ง
วิธีใช้: python build_toc.py <docx ต้นฉบับ> <โฟลเดอร์ทำงาน>   → <โฟลเดอร์ทำงาน>/out.docx, out.pdf"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402
from thesislib import escape  # noqa: E402

SRC, W = sys.argv[1], sys.argv[2]
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
TAB_POS = 8300          # ความกว้างข้อความของหน้าส่วนต้น (11900 - 2160 - 1440)
PAT = r"<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>"


def text(x):
    x = x.replace("<w:noBreakHyphen/>", "<w:t>-</w:t>")     # ขีดแบบไม่ตัดบรรทัดในรหัสกฎ (MD-0011)
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x)).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")


def norm(s):
    """ตัดช่องว่างและสระบน/ล่าง/วรรณยุกต์ — PDF จาก Word (Quartz) ดึงข้อความไทยออกมาโดยทำเครื่องหมายเหล่านี้หาย
    และแยก ำ เป็น ํ + า บางตัวเป็นรหัส U+F700–F71F (glyph วรรณยุกต์ที่เลื่อนตำแหน่ง)"""
    return re.sub(r"[\sัิ-ฺ็-๎-]", "", s).replace("ำ", "า")


# ---------------- รายการจากเนื้อหา ----------------
def collect(doc):
    ms = list(re.finditer(PAT, doc, re.S))
    body = next(i for i, m in enumerate(ms) if text(m.group(0)).strip() == "บทที่ 1")
    toc, tbls, figs = [], [], []
    for i in range(body, len(ms)):
        g = ms[i].group(0)
        if g.startswith("<w:tbl>") or "<w:drawing" in g:     # ย่อหน้าที่มีรูปภาพมีข้อความคำบรรยายซ้ำอยู่ในตัว
            continue
        t = text(g).strip()
        nxt = text(ms[i + 1].group(0)).strip() if i + 1 < len(ms) else ""
        if re.fullmatch(r"บทที่ \d+", t):
            toc.append(("chapter", f"{t}  {nxt}", t + nxt))
        elif 'w:val="Heading2"' in g and re.match(r"\d+\.\d+ ", t):
            toc.append(("section", t, t))
        elif 'w:val="Heading3"' in g and re.match(r"\d+\.\d+\.\d+ ", t):
            toc.append(("sub", t, t))
        elif t in ("บรรณานุกรม", "ประวัติผู้เขียน") and len(t) < 20:
            toc.append(("chapter", t, t))
        elif re.fullmatch(r"ภาคผนวก [ก-ฮ]", t):
            toc.append(("chapter", f"{t}  {nxt}", t + nxt))
        elif "<w:b/>" in g and re.match(r"ตาราง(ภาคผนวก)?ที่ [ก-ฮ0-9]+\.\d+ ", t) and not t.endswith("(ต่อ)"):
            tbls.append(t)
        elif "<w:b/>" in g and re.match(r"รูป(ภาคผนวก)?ที่ [ก-ฮ0-9]+\.\d+ ", t):
            figs.append(t)
    return toc, tbls, figs


FRONT = ["บทคัดย่อ", "Abstract", "กิตติกรรมประกาศ", "สารบัญ", "สารบัญตาราง", "สารบัญรูป", "สัญลักษณ์และคำย่อ"]
LABEL = {"บทคัดย่อ": "บทคัดย่อภาษาไทย", "Abstract": "บทคัดย่อภาษาอังกฤษ"}      # ชื่อในสารบัญตาม PJTP1


# ---------------- XML ----------------
def ppr(left, hanging, before=0, keep=False, tabs=""):
    return (f'<w:pPr>{"<w:keepNext/>" if keep else ""}<w:tabs>{tabs}'
            f'<w:tab w:val="right" w:leader="dot" w:pos="{TAB_POS}"/></w:tabs>'
            f'<w:spacing w:before="{before}" w:after="0" w:line="240" w:lineRule="auto"/>'
            f'<w:ind w:left="{left}" w:right="400" w:hanging="{hanging}"/>{T.RPR}</w:pPr>')


def entry(label, page, left=0, hanging=0, before=0, num=None, bold=False):
    tabs = f'<w:tab w:val="left" w:pos="{left}"/>' if num else ""
    head = (T.run(num) + '<w:r><w:tab/></w:r>') if num else ""
    rpr = T.RPR_B if bold else T.RPR
    return (f'<w:p>{ppr(left, hanging, before, tabs=tabs)}{head}{T.run(label, rpr)}'
            f'<w:r>{rpr}<w:tab/></w:r>{T.run(str(page), rpr)}</w:p>')


def plain(t, jc="left", before=0, page_break=False, bold=False):
    return (f'<w:p><w:pPr>{"<w:pageBreakBefore/>" if page_break else ""}'
            f'<w:spacing w:before="{before}" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="{jc}"/>'
            f'{T.RPR}</w:pPr>{T.run(t, T.RPR_B if bold else T.RPR)}</w:p>')


def cont_header(title_tpl, title, sub=None):
    """หัวหน้าต่อ: ใช้ย่อหน้าชื่อเดิมเป็นแม่แบบ (มี pageBreakBefore อยู่แล้ว) + 'หน้า' + ป้ายคอลัมน์"""
    t = re.sub(r"<w:t[^>]*>[^<]*</w:t>", f'<w:t xml:space="preserve">{escape(title)}</w:t>', title_tpl, count=1)
    return t + plain("หน้า", "right") + (plain(sub) if sub else "")


def build(doc, pages, breaks):
    toc, tbls, figs = collect(doc)
    ms = list(re.finditer(PAT, doc, re.S))
    idx = {text(m.group(0)).strip(): i for i, m in enumerate(ms[:200]) if text(m.group(0)).strip() in
           ("สารบัญ", "สารบัญตาราง", "สารบัญรูป", "สัญลักษณ์และคำย่อ")}
    tpl = {k: ms[idx[k]].group(0) for k in ("สารบัญ", "สารบัญตาราง", "สารบัญรูป")}

    # --- สารบัญ ---
    out = []
    for k in FRONT:
        out.append(("f:" + k, entry(LABEL.get(k, k), pages.get("f:" + k, "?"), bold=True), None))
    chap = None
    for n, (kind, label, _) in enumerate(toc):
        key = f"t:{n}"
        if kind == "chapter":
            chap = re.match(r"บทที่ \d+", label)
            chap = chap.group(0) if chap else None
            out.append((key, entry(label, pages.get(key, "?"), before=120, bold=True), None))
        elif kind == "section":
            out.append((key, entry(label, pages.get(key, "?"), left=600), chap))
        else:
            out.append((key, entry(label, pages.get(key, "?"), left=1300), chap))
    toc_xml = "".join((cont_header(tpl["สารบัญ"], "สารบัญ (ต่อ)") + (plain(f"{c} (ต่อ)", bold=True) if c else "")
                       if k in breaks else "") + x for k, x, c in out)

    def listing(items, prefix, word, title, appx_word):
        res, appx = [], False
        for n, cap in enumerate(items):
            m = re.match(rf"{prefix}(ภาคผนวก)?ที่ ([ก-ฮ0-9]+\.\d+) (.*)", cap)
            key = f"{prefix}:{n}"
            if m.group(1) and not appx:
                appx = True
                res.append((key + "h", plain(appx_word, before=120)))
            h = cont_header(tpl[title], f"{title} (ต่อ)", appx_word if appx else word) if key in breaks else ""
            res.append((key, h + entry(m.group(3), pages.get(key, "?"), left=720, hanging=720, num=m.group(2))))
        return plain(word) + "".join(x for _, x in res)

    tbl_xml = listing(tbls, "ตาราง", "ตารางที่", "สารบัญตาราง", "ตารางภาคผนวกที่")
    fig_xml = listing(figs, "รูป", "รูปที่", "สารบัญรูป", "รูปภาคผนวกที่")

    # แทนย่อหน้าหลัง 'หน้า' ของแต่ละรายการ (ร่างสีเทาเดิม หรือรายการที่สร้างรอบก่อน) จนถึงหัวรายการถัดไป
    def replace_between(title, next_title, xml):
        nonlocal doc
        ms2 = list(re.finditer(PAT, doc, re.S))
        a = next(i for i, m in enumerate(ms2) if text(m.group(0)).strip() == title)
        b = next(i for i, m in enumerate(ms2) if i > a and text(m.group(0)).strip() == next_title)
        assert text(ms2[a + 1].group(0)).strip() == "หน้า"
        doc = doc[:ms2[a + 1].end()] + xml + doc[ms2[b].start():]

    replace_between("สารบัญ", "สารบัญตาราง", toc_xml)
    replace_between("สารบัญตาราง", "สารบัญรูป", tbl_xml)
    replace_between("สารบัญรูป", "สัญลักษณ์และคำย่อ", fig_xml)
    return doc, toc, tbls, figs


# ---------------- อ่านเลขหน้าจาก PDF ----------------
def pdf_pages(pdf):
    raw = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, check=True).stdout.split("\f")
    labels, texts = [], []
    for p in raw:
        lines = [ln for ln in p.split("\n") if ln.strip()]
        first = lines[0].strip() if lines else ""
        lab = first if re.fullmatch(r"\d+|[ก-ฮ]{1,2}", first) else None
        labels.append(lab)
        texts.append(norm("\n".join(lines[1:] if lab else lines)))
    # หน้าแรกของบทไม่มีเลขหน้า → ใช้เลขของหน้าถัดไป - 1
    for i in range(len(labels) - 2, -1, -1):
        if labels[i] is None and labels[i + 1] and labels[i + 1].isdigit():
            labels[i] = str(int(labels[i + 1]) - 1)
    for i in range(1, len(labels)):              # หน้าสุดท้ายที่ไม่มีเลข (เช่น ประวัติผู้เขียน)
        if labels[i] is None and labels[i - 1] and labels[i - 1].isdigit():
            labels[i] = str(int(labels[i - 1]) + 1)
    return labels, texts


def locate(toc, tbls, figs, labels, texts):
    pages = {}
    body = next(i for i, t in enumerate(texts) if t.startswith(norm("บทที่1")) and norm("สารบัญ") not in t)
    pos = 0
    for k in FRONT:
        h = norm(k)
        if k in ("บทคัดย่อ", "Abstract"):
            hit = next(i for i in range(pos, body) if h in texts[i])
        else:
            hit = next(i for i in range(pos, body) if texts[i].startswith(h) and not texts[i].startswith(h + norm("ตาราง"))
                       and not texts[i].startswith(h + norm("รูป")))
        pages["f:" + k], pos = labels[hit], hit
    for name, items, conv in (("t", toc, lambda e: e[2]), ("ตาราง", tbls, None), ("รูป", figs, None)):
        pos = body
        for n, it in enumerate(items):
            needle = norm(conv(it) if conv else it)[:40]
            hit = next((i for i in range(pos, len(texts)) if needle in texts[i]), None)
            assert hit is not None, f"ไม่พบ {needle}"
            pages[f"{name}:{n}"], pos = labels[hit], hit
    return pages


def overflow_breaks(toc, tbls, figs, texts):
    """หาว่ารายการไหนเป็นรายการแรกของหน้าถัดไปในแต่ละรายการสารบัญ (ไม่นับหน้าที่มีหัว (ต่อ) อยู่แล้ว)"""
    br = set()
    groups = (("สารบัญ", [("f:" + k, norm(k)) for k in FRONT] + [(f"t:{n}", norm(e[1])[:25]) for n, e in enumerate(toc)]),
              ("สารบัญตาราง", [(f"ตาราง:{n}", norm(re.sub(r"^ตาราง(ภาคผนวก)?ที่ [ก-ฮ0-9]+\.\d+ ", "", t))[:25]) for n, t in enumerate(tbls)]),
              ("สารบัญรูป", [(f"รูป:{n}", norm(re.sub(r"^รูป(ภาคผนวก)?ที่ [ก-ฮ0-9]+\.\d+ ", "", t))[:25]) for n, t in enumerate(figs)]))
    for title, items in groups:
        start = next(i for i, t in enumerate(texts) if t.startswith(norm(title) + norm("หน้า")))
        for p in range(start + 1, len(texts)):
            t = texts[p]
            if t.startswith(norm(title) + norm("(ต่อ)")):
                continue
            if not any(t.startswith(norm(x)) for x in ("สารบัญตาราง", "สารบัญรูป", "สัญลักษณ์")) and items:
                # หน้าต่อแบบไม่มีหัว: รายการแรกที่ปรากฏบนหน้านี้
                first = min(((t.find(nd), k) for k, nd in items if t.find(nd) >= 0), default=None)
                if first:
                    br.add(first[1])     # เพิ่มทีละหน้า: หัว (ต่อ) ที่ใส่ใหม่ดันรายการถัดไป ตำแหน่งล้นหน้าถัดไปต้องวัดใหม่
                    break
            break
    return br


def render(doc, tag):
    d = os.path.join(W, "u")
    open(os.path.join(d, "word/document.xml"), "w", encoding="utf-8").write(doc)
    out = os.path.join(W, "out.docx")
    if os.path.exists(out):
        os.remove(out)
    subprocess.run(f'cd "{d}" && zip -XrDyq ../out.docx .', shell=True, check=True)
    if os.environ.get("RENDER") == "word":
        word_pdf(out, os.path.join(W, "out.pdf"))
    else:
        subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", W, out], capture_output=True, check=True)
    return pdf_pages(os.path.join(W, "out.pdf"))


def word_pdf(docx, pdf):
    """ให้ Word จัดหน้าเอง (RENDER=word) — ตั้งแต่ใช้ Thai Distributed แล้ว LibreOffice ตัดบรรทัดไม่ตรงกับ Word
    ทำงานในโฟลเดอร์ container ของ Word เพื่อไม่ให้ Word ถามสิทธิ์เข้าถึงไฟล์"""
    c = os.path.expanduser("~/Library/Containers/com.microsoft.Word/Data/Documents/toc_render")
    os.makedirs(c, exist_ok=True)
    src, dst = os.path.join(c, "toc.docx"), os.path.join(c, "toc.pdf")
    shutil.copy(docx, src)
    if os.path.exists(dst):
        os.remove(dst)
    script = (f'with timeout of 300 seconds\ntell application "Microsoft Word"\nopen POSIX file "{src}"\ndelay 3\n'
              f'save as active document file name "{dst}" file format format PDF\nclose active document saving no\n'
              'end tell\nend timeout')
    for attempt in range(3):          # Word ผ่าน AppleScript ล้มเป็นครั้งคราว: ปิดเอกสารที่ค้างแล้วลองใหม่
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
        if res.returncode == 0:
            break
        subprocess.run(["osascript", "-e", 'tell application "Microsoft Word" to close every document saving no'], capture_output=True)
    else:
        raise RuntimeError(res.stderr)
    shutil.copy(dst, pdf)


shutil.rmtree(os.path.join(W, "u"), ignore_errors=True)
os.makedirs(W, exist_ok=True)
zipfile.ZipFile(SRC).extractall(os.path.join(W, "u"))
T.open_doc(os.path.join(W, "u"))
orig = T.read_doc()

pages, breaks = {}, set()
for it in range(15):
    doc, toc, tbls, figs = build(orig, pages, breaks)
    labels, texts = render(doc, it)
    new_pages = locate(toc, tbls, figs, labels, texts)
    new_breaks = breaks | overflow_breaks(toc, tbls, figs, texts)
    print(f"รอบ {it + 1}: รายการสารบัญ {len(toc)}, ตาราง {len(tbls)}, รูป {len(figs)}, "
          f"เปลี่ยนเลขหน้า {sum(new_pages.get(k) != pages.get(k) for k in new_pages)}, หัว (ต่อ) {sorted(new_breaks)}",
          file=sys.stderr)
    if new_pages == pages and new_breaks == breaks:
        break
    pages, breaks = new_pages, new_breaks
else:
    sys.exit("เลขหน้าไม่นิ่งหลัง 15 รอบ")
