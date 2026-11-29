import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

font_path = "/home/user/media-empire-autopilot/fonts/Cairo-Variable.ttf"
out_dir = Path("/home/user/production_vault/video_03_desert_vault")

def draw_ar(draw, text, xy, font, fill, shadow_fill=None, shadow_offset=(3, 3)):
    reshaped = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped)
    x, y = xy
    if shadow_fill:
        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2), shadow_offset]:
            draw.text((x + dx, y + dy), bidi_text, font=font, fill=shadow_fill)
    draw.text((x, y), bidi_text, font=font, fill=fill)

def get_text_size(font, text):
    reshaped = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped)
    bbox = font.getbbox(bidi_text)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1])

# 1. CREATE INTRO TITLE CARD IMAGE
w, h = 1280, 720
img_intro = Image.new("RGB", (w, h), (10, 14, 23))
draw_i = ImageDraw.Draw(img_intro)

# Draw subtle background nebula gradient & grid
for y in range(h):
    r = int(12 + (y / h) * 15)
    g = int(16 + (y / h) * 10)
    b = int(28 + (y / h) * 10)
    draw_i.line([(0, y), (w, y)], fill=(r, g, b))

# Add warm golden desert glow at bottom
overlay_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
og_draw = ImageDraw.Draw(overlay_glow)
og_draw.ellipse([w//2 - 400, h - 250, w//2 + 400, h + 300], fill=(212, 143, 24, 60))
og_draw.ellipse([w//2 - 250, -150, w//2 + 250, 250], fill=(56, 139, 253, 50))
img_intro = Image.alpha_composite(img_intro.convert("RGBA"), overlay_glow).convert("RGB")
draw_i = ImageDraw.Draw(img_intro)

font_badge = ImageFont.truetype(font_path, 28)
font_title = ImageFont.truetype(font_path, 68)
font_sub = ImageFont.truetype(font_path, 32)
font_en = ImageFont.truetype(font_path, 22)

# Badge
badge_txt = "دفتر راوي  |  حكايات مش تحقيقات"
bw, bh = get_text_size(font_badge, badge_txt)
bx = (w - bw) // 2
by = 160

badge_bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
bb_draw = ImageDraw.Draw(badge_bg)
bb_draw.rounded_rectangle([bx - 24, by - 8, bx + bw + 24, by + bh + 14], radius=16, fill=(185, 28, 28, 230), outline=(255, 215, 0, 240), width=2)
img_intro = Image.alpha_composite(img_intro.convert("RGBA"), badge_bg).convert("RGB")
draw_i = ImageDraw.Draw(img_intro)
draw_ar(draw_i, badge_txt, (bx, by), font_badge, fill=(255, 255, 255), shadow_fill=(0, 0, 0))

# Title
title_txt = "سر صرح الربع الخالي"
tw, th = get_text_size(font_title, title_txt)
tx = (w - tw) // 2
ty = 270

# Title backdrop
t_bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
tb_draw = ImageDraw.Draw(t_bg)
tb_draw.rounded_rectangle([tx - 40, ty - 15, tx + tw + 40, ty + th + 25], radius=20, fill=(0, 0, 0, 160), outline=(212, 143, 24, 200), width=3)
img_intro = Image.alpha_composite(img_intro.convert("RGBA"), t_bg).convert("RGB")
draw_i = ImageDraw.Draw(img_intro)
draw_ar(draw_i, title_txt, (tx, ty), font_title, fill=(255, 220, 100), shadow_fill=(0, 0, 0), shadow_offset=(4, 4))

# Subtitle
sub_txt = "الوثائقي الكامل  •  الحقيقة المدفونة تحت الرمال"
sw, sh = get_text_size(font_sub, sub_txt)
sx = (w - sw) // 2
sy = 420
draw_ar(draw_i, sub_txt, (sx, sy), font_sub, fill=(220, 230, 242), shadow_fill=(0, 0, 0))

# English Sub
en_txt = "THE LOST SUBTERRANEAN MONOLITH  |  @daftarrawi"
ew, eh = get_text_size(font_en, en_txt)
ex = (w - ew) // 2
ey = 490
draw_ar(draw_i, en_txt, (ex, ey), font_en, fill=(140, 160, 185), shadow_fill=(0, 0, 0))

intro_img_path = out_dir / "title_intro_card.jpg"
img_intro.save(str(intro_img_path), quality=95)
print(f"Saved {intro_img_path}")

# 2. CREATE OUTRO END CARD IMAGE
img_outro = Image.new("RGB", (w, h), (10, 14, 23))
draw_o = ImageDraw.Draw(img_outro)

for y in range(h):
    r = int(10 + (y / h) * 12)
    g = int(14 + (y / h) * 16)
    b = int(24 + (y / h) * 20)
    draw_o.line([(0, y), (w, y)], fill=(r, g, b))

# Center Frosted Box
box_w, box_h = 860, 480
box_x = (w - box_w) // 2
box_y = (h - box_h) // 2

c_bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
cb_draw = ImageDraw.Draw(c_bg)
cb_draw.rounded_rectangle([box_x, box_y, box_x + box_w, box_y + box_h], radius=24, fill=(16, 24, 39, 210), outline=(56, 139, 253, 200), width=3)

# Button 1: Subscribe
b1_w, b1_h = 380, 70
b1_x = box_x + (box_w - b1_w) // 2
b1_y = box_y + 240
cb_draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=35, fill=(185, 28, 28, 240), outline=(255, 215, 0, 240), width=2)

img_outro = Image.alpha_composite(img_outro.convert("RGBA"), c_bg).convert("RGB")
draw_o = ImageDraw.Draw(img_outro)

font_o_head = ImageFont.truetype(font_path, 54)
font_o_tag = ImageFont.truetype(font_path, 28)
font_o_btn = ImageFont.truetype(font_path, 26)
font_o_handle = ImageFont.truetype(font_path, 24)

# Header
oh_txt = "دفتر راوي"
oh_w, oh_h = get_text_size(font_o_head, oh_txt)
draw_ar(draw_o, oh_txt, (box_x + (box_w - oh_w) // 2, box_y + 40), font_o_head, fill=(255, 220, 100), shadow_fill=(0, 0, 0))

# Tagline
ot_txt = "حكايات مش تحقيقات  •  أسرار وغموض من قلب الواقع"
ot_w, ot_h = get_text_size(font_o_tag, ot_txt)
draw_ar(draw_o, ot_txt, (box_x + (box_w - ot_w) // 2, box_y + 130), font_o_tag, fill=(200, 215, 230), shadow_fill=(0, 0, 0))

# Handle
ha_txt = "@daftarrawi"
ha_w, ha_h = get_text_size(font_o_handle, ha_txt)
draw_ar(draw_o, ha_txt, (box_x + (box_w - ha_w) // 2, box_y + 185), font_o_handle, fill=(88, 166, 255), shadow_fill=(0, 0, 0))

# Button text
btn_txt = "اشترك في القناة وفعل الجرس 🔔"
btn_w, btn_h = get_text_size(font_o_btn, btn_txt)
draw_ar(draw_o, btn_txt, (b1_x + (b1_w - btn_w) // 2, b1_y + 15), font_o_btn, fill=(255, 255, 255), shadow_fill=(0, 0, 0))

# Bottom invitation
inv_txt = "اكتب لنا رأيك في التعليقات: تفتكروا الإشارة الكونية كانت رايحة لفين؟"
inv_w, inv_h = get_text_size(font_badge, inv_txt)
draw_ar(draw_o, inv_txt, (box_x + (box_w - inv_w) // 2, box_y + 360), font_badge, fill=(240, 180, 50), shadow_fill=(0, 0, 0))

outro_img_path = out_dir / "outro_end_card.jpg"
img_outro.save(str(outro_img_path), quality=95)
print(f"Saved {outro_img_path}")
