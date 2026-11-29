"""ส่งออกรูปที่ 4.3 จาก ATT&CK Navigator จริง (layer_v1_focus.json บน GitHub)
1) เปิด Navigator ด้วย #layerURL แล้วสั่ง "render layer to SVG" แบบ Portrait และปิดส่วนหัว
2) แปลง SVG เป็น PNG (3 เท่า) แล้วเติมคำอธิบายสีด้านล่าง
รัน: .venv/bin/python docs/thesis_tools/figs/navigator/export_figure.py
→ docs/thesis_tools/figs/navigator/layer_v1_focus.svg และ figs/out/fig43_navigator_focus.png"""
import json
import os

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PNG = os.path.join(HERE, "..", "out", "fig43_navigator_focus.png")
RAW = ("https://raw.githubusercontent.com/mrsaharad/macos-detect/main/"
       "docs/thesis_tools/figs/navigator/layer_v1_focus.json")
URL = "https://mitre-attack.github.io/attack-navigator/#layerURL=" + RAW.replace(":", "%3A").replace("/", "%2F")
LEGEND = [("#5aa469", "Detected in all tests"), ("#f2c94c", "Detected in some tests"),
          ("#f2994a", "Rule exists, missed"), ("#eb5757", "No rule (tested)"),
          ("#9ec5fe", "Rule exists, not tested")]
D = "mat-dialog-container "

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 1000})
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(8000)
    pg.get_by_text("layer controls", exact=False).first.click()
    pg.wait_for_timeout(1000)
    pg.locator('[mattooltip="export"]').first.click()
    pg.wait_for_timeout(1000)
    pg.locator('[mattooltip="render layer to SVG"]').first.click()
    pg.wait_for_timeout(5000)
    pg.locator(D + '[mattooltip="display settings"]').first.click()
    pg.wait_for_timeout(500)
    pg.locator(D + 'label:has-text("show header")').first.click()        # ซ่อน about/domain/legend ของ Navigator
    pg.wait_for_timeout(800)
    pg.locator(D + '[mattooltip="display settings"]').first.click()
    pg.locator(D + '[mattooltip="image size"]').first.click()
    pg.wait_for_timeout(500)
    pg.locator(D + "mat-select").first.click()
    pg.locator('mat-option:has-text("Portrait")').first.click()
    pg.wait_for_timeout(3000)
    svg = pg.evaluate("() => [...document.querySelectorAll('svg')]"
                      ".sort((a, b) => b.outerHTML.length - a.outerHTML.length)[0].outerHTML")
    open(os.path.join(HERE, "layer_v1_focus.svg"), "w").write(svg)
    pg2 = b.new_page(device_scale_factor=3)
    pg2.set_content(f"<html><body style='margin:0;background:#fff'>{svg}</body></html>")
    tmp = OUT_PNG + ".tmp.png"
    pg2.locator("svg").first.screenshot(path=tmp)
    b.close()

# ---------- เติมคำอธิบายสี ----------
assert [c for c, _ in LEGEND] == [i["color"] for i in json.load(open(os.path.join(HERE, "layer_v1.json")))["legendItems"]]
img = Image.open(tmp).convert("RGB")
W, H = img.size
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 38)
box, gap, row_h = 46, 18, 70
rows, x, cur = [[]], 30, []
for c, label in LEGEND:                                     # จัดเรียงเป็นแถวตามความกว้างภาพ
    w = box + gap + int(font.getlength(label)) + 60
    if x + w > W - 30:
        rows.append([])
        x = 30
    rows[-1].append((x, c, label))
    x += w
out = Image.new("RGB", (W, H + 30 + row_h * len(rows)), "white")
out.paste(img, (0, 0))
dr = ImageDraw.Draw(out)
for r, row in enumerate(rows):
    y = H + 30 + r * row_h
    for x, c, label in row:
        dr.rectangle([x, y, x + box, y + box], fill=c, outline="#6B7279", width=2)
        dr.text((x + box + gap, y + box / 2), label, font=font, fill="black", anchor="lm")
out.save(OUT_PNG)
os.remove(tmp)
print(OUT_PNG, out.size)
