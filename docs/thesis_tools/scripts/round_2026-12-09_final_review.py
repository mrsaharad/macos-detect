"""ตรวจรอบสุดท้ายแบบผู้เชี่ยวชาญ 2 คน (ผู้ทำโครงงาน + อาจารย์ไซเบอร์) 9 ธ.ค. 2569
แก้ข้อผิดพลาดที่ยืนยันกับข้อมูลจริงแล้ว ไม่แตะกฎตรวจจับและไม่เปลี่ยนผลการวัด
F1  ตาราง 2.1 แถว "ข้อมูลที่ใช้ตรวจสอบ" ฝั่งอิงลายเซ็นคัดลอกซ้ำจากแถว "ช่วงเวลาที่ตรวจสอบ"
F2  รูป 2.5 ห่อด้วยฟิลด์ INCLUDEPICTURE ที่ชี้ไปไฟล์ชั่วคราวในเครื่อง (ถ้า Word อัปเดตฟิลด์ รูปจะหาย) -> เหลือแต่รูป
F3  หัวข้อ 4.4 ใช้ชั่วโมง replay เก่า (6.0 ชม. 3.3/ชม. จากรอบ 22 พ.ย.) ขัดกับ summary.json รอบสุดท้าย 23 พ.ย.
    (14.17 ชม. 20 alert 1.41/ชม.) และตาราง 4.16 (15.15 ชม. = replay + baseline 1 ชม., 22 alert)
F4  5.2 อ้างว่า v19 เป็นรุ่นล่าสุดตอนออกแบบกฎ แต่ v20 ออก 13 ต.ค. 2569 ก่อนเริ่มโปรเจกต์ (25 ต.ค.)
    changelog v19.2-v20.0: เทคนิคที่อ้างในเล่ม 14 ตัวอยู่ใน patches และเปลี่ยนเฉพาะ modified ไม่เปลี่ยนรหัส/ยุทธวิธี
F5  ความเสถียร 24 ชม. อยู่ในแผนหัวข้อ 1.5 ไม่ใช่วัตถุประสงค์ข้อ 1
F6  อ้างหัวข้อ 4.3–4.8 / 4.9–4.12 ไม่ตรงกัน (4.8 เป็นสรุป, 4.11–4.12 วัดทั้งสองรุ่น)
F7  รุ่นที่ 1 ทดสอบ stress/evasion วันที่ 23 พ.ย. แต่ 4.1 เขียนว่าทดสอบวันที่ 22 เท่านั้น
F8  ตาราง 4.14 แถว "สูงสุดที่สร้างได้" ต่ำกว่าแถว 1,000 (ทั้งสองแถวเป็นการรันเต็มความเร็ว) -> "ไม่จำกัดอัตรา"
F9  P95 ไม่ใช่ "ไม่เกิน"
F10 ตาราง 2.3 ค่า System Overhead ไม่ตรงกับที่รายงานจริง (มี มัธยฐาน, P95)
F11 Sigma กำหนดให้ re แยกตัวพิมพ์ แต่ engine ใช้ re.IGNORECASE
F12 ภาคผนวก ข ใช้ชื่อยุทธวิธีภาษาไทยคนละชุดกับบทที่ 2-4 -> ใช้ชื่อ ATT&CK
F13 ภาคผนวก ก Python 3.10 ใช้กับ Dashboard/สคริปต์ ส่วน collector รุ่น 2 ใช้ Python 3.9.6 ของระบบ
F14 ภาคผนวก ง ไม่มีรายชื่อชุด eval2 (40 test, 23 เทคนิค) -> เพิ่มตาราง ง.2 จาก attacksim/eval2_results.csv
F15/F16 ช่องว่างเกิน และวงเล็บซ้อน
F17 การจัดบรรทัด: run ไทยไม่มี cs (หน้า 35), 4 ย่อหน้าที่ถูกยืดเพราะคำอังกฤษยาว, ขีดในรหัสกฎถูกตัดบรรทัด"""
import csv
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402
from thesislib import escape  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
T.open_doc(sys.argv[1])
doc = T.read_doc()
P = r"<w:p[ >](?:(?!</w:p>).)*</w:p>"


def tsub(old, new, count=1, raw=False):
    """แทนข้อความภายใน run เดียว (คงรูปแบบตัวอักษรเดิม) — ต้องพบตรงจำนวน count"""
    global doc
    o, n = (old, new) if raw else (escape(old), escape(new))
    assert doc.count(o) == count, (old, doc.count(o))
    doc = doc.replace(o, n)


def para_at(i):
    s = max(doc.rfind("<w:p ", 0, i), doc.rfind("<w:p>", 0, i))
    return s, doc.index("</w:p>", i) + 6


# F1
i = doc.index(escape("ข้อมูลที่ใช้ตรวจสอบ"))
old = escape("เมื่อเปิดไฟล์ครั้งแรก เมื่อไฟล์ถูกแก้ไขหรือเมื่อมีการสแกนตามรอบ")
j = doc.index(old, i)
assert j < doc.index(escape("ช่วงเวลาที่ตรวจสอบ"), i)
doc = doc[:j] + escape("ค่าแฮช ลายเซ็นดิจิทัล และรูปแบบไบต์ของตัวไฟล์ (เช่น กฎ YARA)") + doc[j + len(old):]

# F2
i = doc.index("INCLUDEPICTURE")
s, e = para_at(i)
p = doc[s:e]
runs = re.findall(r"<w:r>(?:(?!</w:r>).)*</w:r>", p, re.S)
drop = [r for r in runs if "<w:fldChar" in r or "<w:instrText" in r]
assert len(drop) == 4 and sum("<w:drawing>" in r for r in runs) == 1, len(drop)
for r in drop:
    p = p.replace(r, "", 1)
doc = doc[:s] + p + doc[e:]

# F3
tsub("กับเหตุการณ์ทั้งหมดที่บันทึกไว้ตั้งแต่วันที่ 21 พฤศจิกายน 2569 โดยตัด",
     "กับเหตุการณ์ทั้งหมดที่ระบบรุ่นที่ 1 บันทึกไว้ระหว่างวันที่ 21–23 พฤศจิกายน 2569 โดยตัด")
tsub("ผลการรันกฎชุดสุดท้ายย้อนหลังกับเหตุการณ์ช่วงที่ไม่ได้ทดสอบ ซึ่งระบบทำงานรวม 6.0 ชั่วโมง พบการแจ้งเตือน 20 รายการ หรือ 3.3 รายการต่อชั่วโมง",
     "ผลการรันกฎชุดสุดท้ายย้อนหลังกับเหตุการณ์ช่วงที่ไม่ได้ทดสอบระหว่างวันที่ 21–23 พฤศจิกายน 2569 ซึ่งระบบบันทึกเหตุการณ์รวม 14.2 ชั่วโมง "
     "พบการแจ้งเตือน 20 รายการ หรือ 1.4 รายการต่อชั่วโมง")
tsub("ค่า 3.3 รายการต่อชั่วโมงสูงกว่าช่วง baseline เพราะช่วงนี้เป็นช่วงพัฒนาโครงงาน มีคำสั่งตรวจระบบที่ผู้จัดทำและเครื่องมือช่วยเขียนโค้ดรันปนอยู่",
     "อัตรานี้ใกล้เคียงกับช่วง baseline แต่ที่มาต่างกัน เพราะช่วงนี้เป็นช่วงพัฒนาโครงงาน การแจ้งเตือนส่วนใหญ่จึงมาจากคำสั่งตรวจระบบที่ผู้จัดทำและเครื่องมือช่วยเขียนโค้ดรัน")
tsub("การแจ้งเตือนช่วงที่ไม่ได้ทดสอบ 15.2 ชม.", "การแจ้งเตือนช่วงที่ไม่ได้ทดสอบ 15.2 ชม. (รวม baseline 1 ชม.)")

# F4
tsub("กฎตรวจจับและการจับคู่เทคนิคทั้งหมดอ้างอิง MITRE ATT&CK v19 ซึ่งเป็นเวอร์ชันล่าสุดในช่วงที่ออกแบบกฎ ต่อมา MITRE เผยแพร่ ATT&CK v20 "
     "เมื่อวันที่ 13 ตุลาคม 2569 ผู้จัดทำไม่ได้ปรับการจับคู่ตาม v20 เพราะกฎถูกล็อกไว้ก่อนวัดผล",
     "กฎตรวจจับและการจับคู่เทคนิคทั้งหมดอ้างอิง MITRE ATT&CK v19 ตามที่ศึกษาไว้ในบทที่ 2 แต่ MITRE เผยแพร่ ATT&CK v20 ไปแล้วเมื่อวันที่ "
     "13 ตุลาคม 2569 ก่อนเริ่มเขียนกฎ ผู้จัดทำจึงตรวจรายการเปลี่ยนแปลงจาก v19 เป็น v20 ภายหลัง พบว่าเทคนิคที่อ้างถึงในเล่มนี้ "
     "ถูกแก้ไข 14 เทคนิค และทุกเทคนิคเปลี่ยนเพียงวันที่ปรับปรุงข้อมูล ไม่มีการเปลี่ยนรหัส ชื่อ หรือยุทธวิธี (MITRE Corporation, 2026b) "
     "ผลในบทที่ 4 จึงยังใช้ได้กับ v20")
tsub("(MITRE Corporation, 2026)", "(MITRE Corporation, 2026a)")
i = doc.index(escape("Updates – April 2026 (ATT&CK v19)"))
s, e = para_at(i)
bib = doc[s:e]
assert bib.count("MITRE Corporation. (2026). ") == 1
NOID = lambda x: re.sub(r' w14:(?:paraId|textId)="[0-9A-F]+"', "", x, count=2)  # noqa: E731  สำเนาย่อหน้าต้องไม่ใช้ id ซ้ำ
doc = doc[:s] + bib.replace("MITRE Corporation. (2026). ", "MITRE Corporation. (2026a). ") + NOID(bib).replace(
    "MITRE Corporation. (2026). ", "MITRE Corporation. (2026b). ").replace(
    escape("Updates – April 2026 (ATT&CK v19)"), escape("Updates – October 2026 (ATT&CK v20)")).replace(
    "updates-april-2026", "updates-october-2026") + doc[e:]

# F5
tsub("ระบบจึงผ่านเกณฑ์ความเสถียรต่อเนื่องไม่น้อยกว่า 24 ชั่วโมงตามวัตถุประสงค์ข้อที่ 1",
     "ระบบจึงผ่านเกณฑ์ความเสถียรต่อเนื่องไม่น้อยกว่า 24 ชั่วโมงตามแผนการดำเนินงานในหัวข้อ 1.5")

# F6
tsub("ซึ่งใช้วัดผลในหัวข้อ 4.3–4.8 ส่วนการเปลี่ยนแปลงในระบบรุ่นที่ 2 ซึ่งใช้วัดผลในหัวข้อ 4.9–4.12 อธิบายในหัวข้อ 3.6",
     "ซึ่งใช้วัดผลในหัวข้อ 4.3–4.7 ส่วนการเปลี่ยนแปลงในระบบรุ่นที่ 2 ซึ่งใช้วัดผลในหัวข้อ 4.9–4.10 อธิบายในหัวข้อ 3.6 "
     "และหัวข้อ 4.11–4.12 วัดผลทั้งสองรุ่นเทียบกัน")
tsub("ผลของรุ่นที่ 2 มาจากหัวข้อ 4.9–4.12",
     "ผลของรุ่นที่ 2 มาจากหัวข้อ 4.9–4.10 และผลการทดสอบภาระสูงกับการหลบเลี่ยงของทั้งสองรุ่นมาจากหัวข้อ 4.11")
tsub("ผลของรุ่นที่ 1 มาจากหัวข้อ 4.3–4.7 และผลของรุ่นที่ 2", "ผลของรุ่นที่ 1 มาจากหัวข้อ 4.3–4.7 ผลของรุ่นที่ 2")
tsub("หลังการทดสอบในหัวข้อ 4.3–4.8", "หลังการทดสอบในหัวข้อ 4.3–4.7")
tsub("ในหัวข้อ 4.3–4.8 รุ่นที่ 2 แก้จุดอ่อนที่พบแล้ววัดผลด้วยชุดทดสอบใหม่ที่ไม่เคยใช้ในหัวข้อ 4.9–4.12",
     "ในหัวข้อ 4.3–4.7 รุ่นที่ 2 แก้จุดอ่อนที่พบแล้ววัดผลด้วยชุดทดสอบใหม่ที่ไม่เคยใช้ในหัวข้อ 4.9–4.10 "
     "และหัวข้อ 4.11–4.12 วัดผลทั้งสองรุ่นเทียบกัน")

# F7
tsub("ระบบรุ่นที่ 1 ทดสอบในวันที่ 22 พฤศจิกายน 2569", "ระบบรุ่นที่ 1 ทดสอบในวันที่ 22–23 พฤศจิกายน 2569")
tsub("baseline 16.58–17.58 น. ของวันที่ 22 พฤศจิกายน 2569",
     "baseline 16.58–17.58 น. ของวันที่ 22 พฤศจิกายน 2569, stress และ evasion 23 พ.ย. 2569")

# F8
tsub("<w:t>สูงสุดที่สร้างได้</w:t>", "<w:t>ไม่จำกัดอัตรา</w:t>", raw=True)
tsub("และในอัตราสูงสุดที่สร้างได้", "และแบบไม่จำกัดอัตรา")
tsub("ทุกระดับและทุกรุ่นบันทึกเหตุการณ์ได้ครบ ไม่มีเหตุการณ์สูญหาย",
     "ทุกระดับและทุกรุ่นบันทึกเหตุการณ์ได้ครบ ไม่มีเหตุการณ์สูญหาย ที่อัตราเป้าหมาย 1,000 โปรเซสต่อวินาที ตัวสร้างโปรเซสทำได้ไม่ถึงเป้า "
     "จึงทำงานเต็มความเร็วเช่นเดียวกับแบบไม่จำกัดอัตรา สองแถวนี้จึงเป็นการวัดอัตราสูงสุดที่เครื่องสร้างได้ซ้ำสองรอบ "
     "ซึ่งต่างกันได้ตามภาระอื่นของเครื่องในแต่ละรอบ")
tsub("ไม่มีเหตุการณ์สูญหายที่ 743 โปรเซสต่อวินาที", "ไม่มีเหตุการณ์สูญหายที่อัตราสูงสุดที่ทดสอบ 743–817 โปรเซสต่อวินาที")
tsub("ภายใน 0.3 วินาทีที่ 583 โปรเซสต่อวินาที", "ภายใน 0.3 วินาทีที่ 583–641 โปรเซสต่อวินาที")
tsub("ขณะสร้างโปรเซส 583 โปรเซสต่อวินาที", "ขณะสร้างโปรเซส 583–641 โปรเซสต่อวินาที")

# F9
tsub("ระบบทั้งสองโปรเซสใช้ CPU ไม่เกินร้อยละ 3.93", "ในร้อยละ 95 ของการวัด ระบบทั้งสองโปรเซสใช้ CPU ไม่เกินร้อยละ 3.93")

# F10
tsub('<w:t xml:space="preserve">สูงสุด) และ </w:t>', '<w:t xml:space="preserve">มัธยฐาน, P95, สูงสุด) และ </w:t>', raw=True)

# F11
tsub("ตามมาตรฐานของ Sigma",
     "ซึ่งตรงกับมาตรฐานของ Sigma ยกเว้น re ที่มาตรฐานกำหนดให้แยกตัวพิมพ์ แต่ระบบนี้ไม่แยก")

# F12
TAC = {"ขโมยรหัสผ่าน": "Credential Access", "รันคำสั่ง": "Execution", "ฝังตัวถาวร": "Persistence",
       "ซ่อนร่องรอย": "Stealth", "ปิดระบบป้องกัน": "Defense Impairment", "สำรวจเครื่อง": "Discovery"}
i = doc.index(escape("ตารางภาคผนวกที่ ข.1 กฎตรวจจับทั้งหมด"))
a = doc.index("<w:tbl>", i)
b = doc.index("</w:tbl>", a) + 8
tbl = doc[a:b]
n = 0
for th, en in TAC.items():
    n += tbl.count(f">{th}</w:t>")
    tbl = tbl.replace(f">{th}</w:t>", f">{en}</w:t>")
assert n == 33, n
tbl = tbl.replace('w:w="3000"', 'w:w="2800"').replace('w:w="1400"', 'w:w="1600"')
doc = doc[:a] + tbl + doc[b:]
tsub("ส่วนกฎ MD-0001, MD-0002, MD-0006, MD-0019 และ MD-0026 ปรับเงื่อนไขในรุ่นที่ 2 ตามหัวข้อ 3.6",
     "ส่วนกฎ MD-0001, MD-0002, MD-0006, MD-0019 และ MD-0026 ปรับเงื่อนไขในรุ่นที่ 2 ตามหัวข้อ 3.6 "
     "คอลัมน์ยุทธวิธีใช้ชื่อตาม ATT&CK v19 ตามแท็กในไฟล์กฎ ซึ่งกำกับ T1553.001 ไว้ใต้ Stealth "
     "ขณะที่ ATT&CK v19 จัดเทคนิคนี้ไว้ใต้ Defense Impairment ตามที่แสดงในรูปที่ 4.3")

# F13
tsub("ติดตั้ง Python 3.10 ขึ้นไป", "ติดตั้ง Python 3.10 ขึ้นไปสำหรับ Dashboard และสคริปต์วัดผล")

# F15 / F16
tsub("เสียงแจ้งเตือน จากระบบ", "เสียงแจ้งเตือนจากระบบ")
tsub("กฎ MD-0022 (สำรวจข้อมูลระบบ (system_profiler / sw_vers / csrutil / sysctl))",
     "กฎ MD-0022 ซึ่งตรวจคำสั่งสำรวจข้อมูลระบบ (system_profiler, sw_vers, csrutil และ sysctl)")

# F14 ตาราง ง.2
tsub("ผลแสดงดังตารางที่ 4.12", "ผลแสดงดังตารางที่ 4.12 และรายชื่อ test แสดงในตารางภาคผนวกที่ ง.2")
tsub("เทคนิค T1555.001 ไม่ได้รัน", "ชุดของรุ่นที่ 1 ไม่ได้รันเทคนิค T1555.001")
rows = list(csv.DictReader(open(os.path.join(REPO, "attacksim/eval2_results.csv"))))
assert len(rows) == 40
names = {}
for r in rows:
    y = os.path.expanduser(f"~/AtomicRedTeam/atomics/{r['technique']}/{r['technique']}.yaml")
    names[r["technique"]] = re.search(r"^display_name:\s*['\"]?(.+?)['\"]?\s*$", open(y).read(), re.M).group(1)
by = {}
for r in rows:
    by.setdefault(r["technique"], []).append(r)
key = lambda t: [int(x) for x in re.findall(r"\d+", t)]  # noqa: E731
out = []
for k, t in enumerate(sorted(by, key=key), 1):
    rs = sorted(by[t], key=lambda r: int(r["test"]))
    out.append([str(k), t, names[t], ", ".join(r["test"] + ("!" if r["root"] == "1" else "") for r in rs),
                f"{sum(r['executed'] == 'yes' for r in rs)}/{len(rs)}",
                str(sum(r["detected_other_technique"] == "1" for r in rs))])
assert sum(int(o[5]) for o in out) == 7 and sum(int(o[4].split("/")[0]) for o in out) == 30
assert sum(1 for o in out if o[4][0] != "0") == 20 and len(out) == 23
out.append(["", "รวม", "23 เทคนิค (ทำงานจริง 20 เทคนิค)", "40 test", "30/40", "7"])
i = doc.index(escape("หมายเหตุ: คอลัมน์ตรวจจับได้ของชุด dev"))
s, e = para_at(i)
note = doc[s:e]
intro = T.rewrite_para(re.match(P, NOID(note), re.S),
    "ตารางภาคผนวกที่ ง.2 แสดงชุดทดสอบ eval2 ที่ใช้วัดผลระบบรุ่นที่ 2 ในหัวข้อ 4.9 ซึ่งคัดด้วยสคริปต์ select_eval2.py "
    "จาก Atomic Test สำหรับ macOS ที่ไม่ซ้ำกับชุด dev และ eval ของรุ่นที่ 1 คอลัมน์ทำงานจริงแสดงจำนวน test ที่ทำงานจริงต่อจำนวน test ที่คัดเลือก "
    "test ที่เหลือคือคำสั่งไม่เกิดผลหรือ macOS หยุดโปรเซสก่อนทำงาน ไม่มี test ใดที่ระบบตรวจจับได้ตรงเทคนิค "
    "คอลัมน์แจ้งเตือนข้ามเทคนิคคือจำนวน test ที่มีการแจ้งเตือนจากกฎของเทคนิคอื่น เลข test ที่มีเครื่องหมาย ! รันด้วยสิทธิ์ผู้ดูแลระบบ")
intro = intro.replace('<w:jc w:val="thaiDistribute"/>', '<w:ind w:firstLine="720"/><w:jc w:val="thaiDistribute"/>', 1)
new = (intro + T.caption_tbl("ตารางภาคผนวกที่ ง.2 เทคนิคในชุดทดสอบ eval2 ของระบบรุ่นที่ 2")
       + T.table(["ลำดับ", "รหัสเทคนิค", "ชื่อเทคนิค", "test ที่รัน", "ทำงานจริง", "แจ้งเตือนข้ามเทคนิค"], out,
                 [800, 1250, 3000, 1200, 900, 1150], center_cols=(0, 1, 3, 4, 5))
       + T.after_table())
doc = doc[:e] + new + doc[e:]

# หัวตาราง ง.1 "ลำดับ" ตัดกลางคำในคอลัมน์ 650 -> ขยายเป็น 800 โดยลดคอลัมน์ชื่อเทคนิค
i = doc.index(escape("ตารางภาคผนวกที่ ง.1 เทคนิคที่ใช้ทดสอบ"))
a = doc.index("<w:tbl>", i)
b = doc.index("</w:tbl>", a) + 8
tbl = doc[a:b]
assert tbl.count('w:w="650"') == tbl.count('w:w="3050"') > 20
doc = doc[:a] + tbl.replace('w:w="650"', 'w:w="800"').replace('w:w="3050"', 'w:w="2900"') + doc[b:]

# ---------- F17 การจัดบรรทัดหลังแก้เนื้อหา (letter_check.py + ภาพตัดบรรทัดจาก PDF ของ Word) ----------
TH = re.compile(r"[฀-๿]")
LAT = re.compile(r"[A-Za-z]")


def segments(text):
    """แบ่งข้อความเป็นช่วงไทย/อังกฤษ อักษรกลาง (ช่องว่าง วงเล็บ ตัวเลข) ติดไปกับช่วงก่อนหน้า (เหมือน thai_runs)"""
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


def runs_for(text, rpr_cs):
    rpr_lat = rpr_cs.replace("<w:cs/>", "")
    return "".join(f'<w:r>{rpr_cs if k == "th" else rpr_lat}<w:t xml:space="preserve">{escape(x)}</w:t></w:r>'
                   for k, x in segments(text))


# (ก) run ไทยที่ไม่มี <w:cs/> แต่มี <w:lastRenderedPageBreak/> นำหน้า regex ของรอบ thai_runs จึงหาไม่เจอ
# Word ไม่ตัดคำไทยใน run นี้ ตัดได้แค่ที่ช่องว่าง หน้า 35 จึงมีบรรทัดที่ตัวอักษรห่างมาก (จ ำ น ว น ..., M I T R E)
RUN2 = re.compile(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)((?:<w:lastRenderedPageBreak/>)?(?:<w:t[^>]*>[^<]*</w:t>)+)</w:r>", re.S)
split = []


def fixrun(m):
    rpr, body = m.group(1), m.group(2)
    text = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", body)))
    if not TH.search(text) or "<w:cs/>" in rpr or "Courier" in rpr:
        return m.group(0)
    split.append(text[:30])
    return runs_for(text, rpr.replace("</w:rPr>", "<w:cs/></w:rPr>"))


doc = RUN2.sub(fixrun, doc)
assert len(split) == 1 and split[0].startswith("แล้วแสดงตัวเลขสรุป"), split

# (ข) ย่อหน้าที่บรรทัดถูกยืดเพราะคำอังกฤษยาวตัดไม่ได้ (เส้นทางไฟล์ URL รายชื่อคำสั่ง) -> เรียงประโยคใหม่ ความหมายเดิม
PARA = re.compile(r"<w:p[ >](?:(?!</w:p>).)*</w:p>", re.S)


def para_set(key, new):
    global doc
    ms = [m for m in PARA.finditer(doc) if key in html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", m.group(0))))]
    assert len(ms) == 1, (key, len(ms))
    g = ms[0].group(0)
    assert "<w:drawing" not in g and "<w:tab/>" not in g and "<w:br" not in g, key
    rpr = next(r for r in re.findall(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)", g, re.S) if "<w:cs/>" in r)
    head = g[:g.index("</w:pPr>") + 8]
    doc = doc[:ms[0].start()] + head + runs_for(new, rpr) + "</w:p>" + doc[ms[0].end():]


para_set("ตั้งชื่อตามรหัสกฎ เช่น MD-0011.yml",
         "กฎตรวจจับแต่ละข้อเก็บเป็นไฟล์ YAML หนึ่งไฟล์ที่ตั้งชื่อตามรหัสกฎ เช่น กฎ MD-0011 อยู่ในไฟล์ MD-0011.yml "
         "โครงสร้างของไฟล์ดัดแปลงจากรูปแบบของ Sigma โดยเพิ่มฟิลด์ภาษาไทยสำหรับใช้อ้างอิงในเอกสาร "
         "ฟิลด์ทั้งหมดแสดงในตารางที่ 3.7 และตัวอย่างไฟล์กฎแสดงในรูปที่ 3.8")
para_set("และกลุ่ม selection กำหนดให้เส้นทางไฟล์ต้องมีข้อความ",
         "กฎในรูปที่ 3.8 ตรวจจับการสร้างไฟล์ .plist ในโฟลเดอร์ LaunchAgents ซึ่งทำให้โปรแกรมเปิดขึ้นเองทุกครั้งที่ผู้ใช้เข้าสู่ระบบ "
         "และเป็นวิธีฝังตัวที่มัลแวร์บน macOS ใช้บ่อย กฎใช้ category เป็น file_event จึงถูกนำไปเทียบกับเหตุการณ์ create และ rename เท่านั้น "
         "ส่วนกลุ่ม selection มีสองเงื่อนไขที่ต้องตรงพร้อมกัน คือเส้นทางไฟล์มีข้อความ /Library/LaunchAgents/ และลงท้ายด้วย .plist")
para_set("การแจ้งเตือนทั้ง 2 รายการมาจากกฎ MD-0022",
         "การแจ้งเตือนทั้ง 2 รายการมาจากกฎ MD-0022 ซึ่งตรวจคำสั่งที่ใช้สำรวจข้อมูลระบบ ได้แก่ system_profiler, sw_vers, csrutil และ sysctl "
         "โดยเกิดเมื่อแอป CleanMyMac 5 เรียกคำสั่ง system_profiler SPHardwareDataType และ system_profiler SPDisplaysDataType "
         "เพื่ออ่านข้อมูลเครื่อง ซึ่งเป็นคำสั่งเดียวกับที่ผู้โจมตีใช้สำรวจระบบ กฎนี้ตั้งระดับความรุนแรงไว้ที่ low "
         "เพราะคาดไว้แล้วว่าจะพบการใช้งานปกติ ผู้จัดทำไม่ได้แก้กฎหลังพบการแจ้งเตือนนี้ เพราะหากแก้ต้องวัดผลใหม่ทั้งหมด")
para_set("ต้องระบุตำแหน่งฐานข้อมูลนี้ด้วยตัวแปร DETECT_DB",
         "ระบบรุ่นที่ 2 ติดตั้งส่วนเก็บข้อมูลเป็น LaunchDaemon ด้วยคำสั่งด้านล่าง ระบบจะเริ่มทำงานทันที เริ่มเองทุกครั้งที่เปิดเครื่อง "
         "และ launchd จะเปิดใหม่หากหยุดทำงาน โค้ด กฎ และฐานข้อมูลถูกคัดลอกไปไว้ที่ /Library/Application Support/macdetect "
         "การเปิด Dashboard ต้องระบุตำแหน่งฐานข้อมูลนี้ด้วยตัวแปร DETECT_DB ตามคำสั่งด้านล่าง แล้วเปิดเบราว์เซอร์ไปที่ "
         "http://localhost:8501 หากแก้กฎในโฟลเดอร์ rules ต้องรันคำสั่งติดตั้งซ้ำเพื่อคัดลอกกฎใหม่")

# (ข2) บรรทัดที่ยืดเกิน 18% (stretch_check.py) ก่อนรอบนี้ เพราะคำอังกฤษยาวถัดไปขึ้นบรรทัดใหม่ทั้งคำ
# วัดที่ว่างท้ายบรรทัดได้ 3.3–4.7 em จึงเติมคำไทยที่กว้างพอ (วัดด้วยฟอนต์) ไว้หน้าคำนั้น ให้ Word เติมบรรทัดด้วยคำไทยที่ตัดได้
tsub("รุ่นที่ 2 จึงติดตั้ง collector เป็น LaunchDaemon ด้วยสคริปต์ install_daemon.sh ซึ่งคัดลอกโค้ด",
     "รุ่นที่ 2 จึงติดตั้ง collector เป็น LaunchDaemon ด้วยสคริปต์ติดตั้งที่ผู้จัดทำเขียนขึ้น (install_daemon.sh) ซึ่งคัดลอกโค้ด")
tsub("ระบบรุ่นที่ 2 ทำงานเป็น LaunchDaemon ตั้งแต่วันที่ 23 ถึง 27 พฤศจิกายน 2569",
     "ระบบรุ่นที่ 2 ทำงานเป็นบริการเบื้องหลังแบบ LaunchDaemon ตั้งแต่วันที่ 23 ถึง 27 พฤศจิกายน 2569")
tsub("รูปแบบแรกคือฐานข้อมูล SQLite ได้แก่ ไฟล์ data/detect.db", "รูปแบบแรกคือฐานข้อมูล SQLite ได้แก่ ไฟล์ฐานข้อมูลหลัก data/detect.db")
tsub("รุ่นที่ 2 เพิ่มเหตุการณ์ close, truncate, setflags, setextattr, deleteextattr และ btm_launch_item_add รวมเป็น 11 ประเภท",
     "รุ่นที่ 2 เพิ่มเหตุการณ์ close, truncate, setflags, setextattr, deleteextattr และเหตุการณ์ btm_launch_item_add รวมเป็น 11 ประเภท")
tsub("เฝ้าดูตำแหน่งที่มัลแวร์ใช้ฝังตัว เช่น LaunchAgent และ LaunchDaemon", "เฝ้าดูตำแหน่งที่มัลแวร์ใช้ฝังตัว เช่น รายการ LaunchAgent และ LaunchDaemon")
tsub("และฐานข้อมูลไปไว้ที่ /Library/Application Support/macdetect เป็นของ root:wheel และใช้ /usr/bin/python3 ของระบบ แทน Python ที่ติดตั้งเพิ่ม",
     "และฐานข้อมูลไปไว้ในโฟลเดอร์ระบบ /Library/Application Support/macdetect เป็นของ root:wheel และใช้ Python ของระบบ (/usr/bin/python3) แทน Python ที่ติดตั้งเพิ่ม")
para_set("process.signing_id และ process.team_id ระบุข้อมูลลายเซ็นดิจิทัล",
         "ข้อมูลแต่ละเหตุการณ์มีโครงสร้างเป็น JSON ที่ประกอบด้วยฟิลด์สำคัญ เช่น time ระบุเวลาที่เกิดเหตุการณ์ event_type ระบุประเภทเหตุการณ์ "
         "process.executable.path ระบุเส้นทางไฟล์ของโปรเซสที่ก่อให้เกิดเหตุการณ์ process.ppid ระบุหมายเลขโปรเซสแม่ "
         "process.signing_id และ process.team_id ระบุข้อมูลลายเซ็นดิจิทัล รวมทั้งฟิลด์ process.is_platform_binary "
         "ซึ่งระบุว่าเป็นไบนารีของระบบที่มาจาก Apple หรือไม่ สำหรับเหตุการณ์ exec จะมีฟิลด์ event.exec.target.executable.path "
         "ระบุไฟล์ที่ถูกรัน และ event.exec.args ระบุอาร์กิวเมนต์ของคำสั่งเพิ่มเติม")

# (ค) Word ตัดบรรทัดหลังขีดในรหัสกฎ (MD- | 0019) และชื่อคำสั่ง -> ใช้ขีดแบบไม่ตัดบรรทัด (ไม่แตะโค้ด Courier)
NBH = re.compile(r"MD-\d{4}|find-generic-password")   # Invoke-AtomicTest ปล่อยให้ตัดที่ขีดได้ (ไม่ตัดแล้วบรรทัดหน้า 54 ยืด 20%)
nbh = [0]


def t_nbh(m):
    text = html.unescape(m.group(2))
    if not NBH.search(text):
        return m.group(0)
    out, last = [], 0
    for x in NBH.finditer(text):
        out.append(text[last:x.start()])
        out.extend(sum(([p, None] for p in x.group(0).split("-")), [])[:-1])
        last = x.end()
        nbh[0] += 1
    out.append(text[last:])
    return "".join("<w:noBreakHyphen/>" if p is None else f'<w:t xml:space="preserve">{escape(p)}</w:t>' for p in out if p != "")


def r_nbh(m):
    r = m.group(0)
    if "Courier" in r or "<w:drawing" in r or "<mc:" in r:
        return r
    return re.sub(r"<w:t( [^>]*)?>([^<]*)</w:t>", t_nbh, r)


doc = re.sub(r"<w:r>(?:(?!</w:r>).)*</w:r>", r_nbh, doc, flags=re.S)
assert nbh[0] > 50, nbh
print("ขีดไม่ตัดบรรทัด:", nbh[0], "จุด", file=sys.stderr)

# ---------- run ไทยที่ไม่มี <w:cs/> (กันพลาดแบบรอบ thai_runs) ----------
TH = re.compile(r"[฀-๿]")
bad = []
for r in re.findall(r"<w:r>(?:(?!</w:r>).)*</w:r>", doc, re.S):
    if "<mc:" in r or "<w:drawing" in r:
        continue
    rp = re.match(r"<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?", r).group(1) or ""
    t = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", r)))
    if TH.search(t) and "<w:cs/>" not in rp and "Courier" not in rp:
        bad.append(t[:40])
assert not bad, bad

# ---------- จำนวนหน้า ----------
pages = os.environ.get("PAGES")
if pages:
    for k in ("จำนวนหน้าทั้งหมด", "Sumethi Kiatchalermkhun"):
        i = doc.index(k)
        s, e = doc.rfind("<w:p", 0, i), doc.index("</w:p>", i)
        p2, c = re.subn(r'(<w:t(?: xml:space="preserve")?>)\d+(</w:t>)', rf"\g<1>{pages}\2", doc[s:e])
        assert c == 1, (k, c)
        doc = doc[:s] + p2 + doc[e:]

T.write_doc(doc)
print("final review: 16 จุด", file=sys.stderr)
