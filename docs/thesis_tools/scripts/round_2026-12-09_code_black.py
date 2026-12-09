"""comment ในภาคผนวก ค ใช้สีดำเหมือนโค้ด (9 ธ.ค. 2569) — ยกเลิกสีเทาจาก round_2026-12-09_code_style.py
คงระยะบรรทัด exact 13 pt ไว้ เนื้อหาโค้ดไม่เปลี่ยน"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesislib as T  # noqa: E402

GREY = '<w:color w:val="6B6B6B"/>'
T.open_doc(sys.argv[1])
doc = T.read_doc()
a = doc.index(">collector/collector.py</w:t></w:r></w:p><w:p><w:pPr><w:shd")
b = doc.index("<w:sectPr", a)
n = doc[a:b].count(GREY)
assert n > 100 and doc.count(GREY) == n, (n, doc.count(GREY))
T.write_doc(doc[:a] + doc[a:b].replace(GREY, "") + doc[b:])
print(f"เปลี่ยน comment {n} ช่วงเป็นสีดำ", file=sys.stderr)
