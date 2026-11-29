import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

font_path = "/home/user/media-empire-autopilot/fonts/Cairo-Variable.ttf"
base_thumb = Path("/home/user/production_vault/video_03_desert_vault/thumbnail_base.jpg")
vault = Path("/home/user/production_vault/video_03_desert_vault")

def draw_ar_text(draw, text, xy, font, fill, shadow_fill=None, shadow_offset=(4, 4)):
    reshaped = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped)
    x, y = xy
    if shadow_fill:
        for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (0, 5), (5, 0), shadow_offset]:
            draw.text((x + dx, y + dy), bidi_text, font=font, fill=shadow_fill)
    draw.text((x, y), bidi_text, font=font, fill=fill)

def get_ar_size(font, text):
    reshaped = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped)
    bbox = font.getbbox(bidi_text)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1])

# 1. ARABIC THUMBNAIL («دفتر راوي»)
img_ar = Image.open(base_thumb).convert("RGB")
w, h = img_ar.size
draw = ImageDraw.Draw(img_ar)

font_badge = ImageFont.truetype(font_path, int(h * 0.052))
font_main = ImageFont.truetype(font_path, int(h * 0.115))
font_sub = ImageFont.truetype(font_path, int(h * 0.055))

# Top-Right Badge
badge_txt = "حكاية من بطن الرمل | دفتر راوي"
bw, bh = get_ar_size(font_badge, badge_txt)
pad_x, pad_y = 28, 12
bx1 = w - 40
bx0 = bx1 - bw - pad_x * 2
by0 = 40
by1 = by0 + bh + pad_y * 2

overlay = Image.new("RGBA", img_ar.size, (0, 0, 0, 0))
odraw = ImageDraw.Draw(overlay)
odraw.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(185, 28, 28, 230), outline=(255, 215, 0, 255), width=3)
img_ar = Image.alpha_composite(img_ar.convert("RGBA"), overlay).convert("RGB")
draw = ImageDraw.Draw(img_ar)
draw_ar_text(draw, badge_txt, (bx0 + pad_x, by0 + pad_y - 4), font_badge, fill=(255, 255, 255), shadow_fill=(0, 0, 0))

# Main Hook Text at Bottom-Right
hook_txt = "صرح فضائي تحت الكثيب 104!"
hw, hh = get_ar_size(font_main, hook_txt)
hx = w - hw - 50
hy = h - hh - 120

poverlay = Image.new("RGBA", img_ar.size, (0, 0, 0, 0))
podraw = ImageDraw.Draw(poverlay)
podraw.rounded_rectangle([hx - 30, hy - 15, w - 30, hy + hh + 20], radius=20, fill=(0, 0, 0, 195), outline=(255, 220, 0, 240), width=4)
img_ar = Image.alpha_composite(img_ar.convert("RGBA"), poverlay).convert("RGB")
draw = ImageDraw.Draw(img_ar)
draw_ar_text(draw, hook_txt, (hx, hy), font_main, fill=(255, 225, 0), shadow_fill=(0, 0, 0), shadow_offset=(5, 5))

# Sub Hook
sub_txt = "السر المدفون من 12 ألف سنة!"
sw, sh = get_ar_size(font_sub, sub_txt)
sx = w - sw - 50
sy = hy + hh + 30
soverlay = Image.new("RGBA", img_ar.size, (0, 0, 0, 0))
sodraw = ImageDraw.Draw(soverlay)
sodraw.rounded_rectangle([sx - 20, sy - 8, w - 30, sy + sh + 12], radius=14, fill=(15, 23, 42, 220), outline=(56, 139, 253, 240), width=2)
img_ar = Image.alpha_composite(img_ar.convert("RGBA"), soverlay).convert("RGB")
draw = ImageDraw.Draw(img_ar)
draw_ar_text(draw, sub_txt, (sx, sy), font_sub, fill=(240, 246, 252), shadow_fill=(0, 0, 0))

ar_thumb_path = vault / "thumbnail_arabic_daftar_rawi.jpg"
img_ar.save(str(ar_thumb_path), quality=95)
print(f"Saved {ar_thumb_path}")

# 2. ENGLISH THUMBNAIL («Velvet Tales»)
img_en = Image.open(base_thumb).convert("RGB")
draw_e = ImageDraw.Draw(img_en)

font_en_badge = ImageFont.truetype(font_path, int(h * 0.048))
font_en_main = ImageFont.truetype(font_path, int(h * 0.11))
font_en_sub = ImageFont.truetype(font_path, int(h * 0.052))

# Top-Left Badge
en_badge = "UNTOLD MYSTERY | VELVET TALES"
eb_bbox = font_en_badge.getbbox(en_badge)
eb_w = eb_bbox[2] - eb_bbox[0]
eb_h = eb_bbox[3] - eb_bbox[1]

e_overlay = Image.new("RGBA", img_en.size, (0, 0, 0, 0))
e_odraw = ImageDraw.Draw(e_overlay)
e_odraw.rounded_rectangle([40, 40, 40 + eb_w + 50, 40 + eb_h + 24], radius=16, fill=(185, 28, 28, 230), outline=(255, 215, 0, 255), width=3)
img_en = Image.alpha_composite(img_en.convert("RGBA"), e_overlay).convert("RGB")
draw_e = ImageDraw.Draw(img_en)
draw_e.text((65, 50), en_badge, font=font_en_badge, fill=(255, 255, 255))

# Bottom-Left Main Hook
en_main = "BURIED ALIEN MONOLITH!"
em_bbox = font_en_main.getbbox(en_main)
em_w = em_bbox[2] - em_bbox[0]
em_h = em_bbox[3] - em_bbox[1]

em_x = 50
em_y = h - em_h - 120

ep_overlay = Image.new("RGBA", img_en.size, (0, 0, 0, 0))
ep_draw = ImageDraw.Draw(ep_overlay)
ep_draw.rounded_rectangle([em_x - 20, em_y - 15, em_x + em_w + 30, em_y + em_h + 20], radius=20, fill=(0, 0, 0, 195), outline=(255, 220, 0, 240), width=4)
img_en = Image.alpha_composite(img_en.convert("RGBA"), ep_overlay).convert("RGB")
draw_e = ImageDraw.Draw(img_en)
draw_e.text((em_x, em_y), en_main, font=font_en_main, fill=(255, 225, 0))

# Sub Hook
en_sub = "THE 12,000-YEAR-OLD ANOMALY"
es_bbox = font_en_sub.getbbox(en_sub)
es_w = es_bbox[2] - es_bbox[0]
es_h = es_bbox[3] - es_bbox[1]
es_y = em_y + em_h + 30

es_overlay = Image.new("RGBA", img_en.size, (0, 0, 0, 0))
es_draw = ImageDraw.Draw(es_overlay)
es_draw.rounded_rectangle([em_x - 15, es_y - 8, em_x + es_w + 25, es_y + es_h + 12], radius=14, fill=(15, 23, 42, 220), outline=(56, 139, 253, 240), width=2)
img_en = Image.alpha_composite(img_en.convert("RGBA"), es_overlay).convert("RGB")
draw_e = ImageDraw.Draw(img_en)
draw_e.text((em_x, es_y), en_sub, font=font_en_sub, fill=(240, 246, 252))

en_thumb_path = vault / "thumbnail_english_velvet_tales.jpg"
img_en.save(str(en_thumb_path), quality=95)
print(f"Saved {en_thumb_path}")
