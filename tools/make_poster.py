"""블로그 대표 이미지(메인 포스터) 만들기. 1080x1080 (네이버 썸네일 정사각형).
사용 (메뉴 여러 개면 사진 2~4장 → 콜라주):
  python3 tools/make_poster.py --photo inbox/.../03.jpg inbox/.../02.jpg --tag "성수 숙성회 맛집" \
      --title "지금이밤" --sub "참다랑어 뱃살 · 고등어봉초밥" --style A --out posters/지금이밤_A.jpg
스타일 D(2026-12-03 사용자 지정, 기본): 카드뉴스풍 — 지역 남색 띠 + 빨간 큰 가게 이름(흰 테두리) + 노란 알약 한 줄 + 아래 해시태그 알약 + 손글씨 한마디, 사진 밝고 따뜻하게 보정.
이전: A=아래 그라데이션+큰 제목, B=가운데 반투명 박스, C=위아래 띠(잡지 표지 느낌)
폰트: tools/fonts (Google Fonts, OFL 라이선스)"""
import argparse, os, random
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F = os.path.join(os.path.dirname(__file__), "fonts")
BIG, CUTE = os.path.join(F, "BlackHanSans-Regular.ttf"), os.path.join(F, "Jua-Regular.ttf")
S = 1080

def fit(d, text, font_path, max_w, start):
    size = start
    while size > 30:
        f = ImageFont.truetype(font_path, size)
        if d.textlength(text, font=f) <= max_w: return f
        size -= 4
    return ImageFont.truetype(font_path, size)

def _load(p, w, h):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    return ImageOps.fit(im, (int(w), int(h)), Image.LANCZOS, centering=(0.5, 0.5))

def base(photos, gap=0):  # 사진 사이 흰 선 없음 (2026-11-22)
    """사진 1장=꽉 채움, 2장=좌우 반반, 3장=왼쪽 크게+오른쪽 2장, 4장=2x2. 첫 사진이 메인."""
    if isinstance(photos, str): photos = [photos]
    n = len(photos); c = Image.new("RGB", (S, S), "white"); h = (S - gap) // 2
    if n == 1: return _load(photos[0], S, S)
    v = random.choice([0, 1])  # 배치 랜덤: 같은 장수라도 매번 조금씩 다르게
    if n == 2:
        if v: c.paste(_load(photos[0], h, S), (0, 0)); c.paste(_load(photos[1], h, S), (h + gap, 0))
        else:
            top = int(S * 0.62); c.paste(_load(photos[0], S, top), (0, 0)); c.paste(_load(photos[1], S, S - top - gap), (0, top + gap))
    elif n == 3:
        big = int(S * 0.6); r = S - big - gap
        if v:
            c.paste(_load(photos[0], big, S), (0, 0))
            c.paste(_load(photos[1], r, h), (big + gap, 0)); c.paste(_load(photos[2], r, h), (big + gap, h + gap))
        else:
            c.paste(_load(photos[0], S, big), (0, 0))
            c.paste(_load(photos[1], h, r), (0, big + gap)); c.paste(_load(photos[2], h, r), (h + gap, big + gap))
    else:
        for i, p in enumerate(photos[:4]): c.paste(_load(p, h, h), ((i % 2) * (h + gap), (i // 2) * (h + gap)))
    return c

def shadow_text(img, xy, text, font, fill, anchor="la", blur=8, sh=(0, 0, 0, 170)):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 4), text, font=font, fill=sh, anchor=anchor)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)

def style_a(im, tag, title, sub, accent):
    img = im.convert("RGBA")
    grad = Image.new("L", (1, S))
    for y in range(S): grad.putpixel((0, y), int(max(0, (y - S * 0.42) / (S * 0.58)) ** 1.3 * 235))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), 0)] * 3 + [grad.resize((S, S))]))
    d = ImageDraw.Draw(img)
    ft = ImageFont.truetype(CUTE, 40); w = d.textlength(tag, font=ft)
    shadow_text(img, (60, 96), tag, ft, "white", anchor="lm", blur=6)  # 빨간 태그 박스 없음 (2026-11-22)
    fT = fit(d, title, BIG, S - 120, 150)
    shadow_text(img, (60, S - 175), title, fT, "white", anchor="ls")
    d = ImageDraw.Draw(img)
    fS = fit(d, sub, CUTE, S - 120, 50)
    shadow_text(img, (60, S - 70), sub, fS, (255, 255, 255, 235), anchor="ls", blur=6)
    return img.convert("RGB")

def style_b(im, tag, title, sub, accent):
    img = im.convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 60)))
    d = ImageDraw.Draw(img)
    fT = fit(d, title, BIG, S - 260, 140); fS = fit(d, sub, CUTE, S - 260, 46); ft = ImageFont.truetype(CUTE, 40)
    bw = max(d.textlength(title, font=fT), d.textlength(sub, font=fS), d.textlength(tag, font=ft)) + 140
    box = Image.new("RGBA", (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    x0, y0, x1, y1 = (S - bw) / 2, S / 2 - 190, (S + bw) / 2, S / 2 + 190
    bd.rounded_rectangle((x0, y0, x1, y1), radius=36, fill=(255, 255, 255, 225))
    img.alpha_composite(box); d = ImageDraw.Draw(img)
    d.text((S / 2, y0 + 70), tag, font=ft, fill=accent, anchor="mm")
    d.text((S / 2, S / 2 + 10), title, font=fT, fill=(40, 40, 40), anchor="mm")
    d.line((S / 2 - 60, S / 2 + 95, S / 2 + 60, S / 2 + 95), fill=accent, width=6)
    d.text((S / 2, y1 - 55), sub, font=fS, fill=(80, 80, 80), anchor="mm")
    return img.convert("RGB")

def style_c(im, tag, title, sub, accent):
    img = im.convert("RGBA"); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, S, 150), fill=accent + (235,) if len(accent) == 3 else accent)
    d.rectangle((0, S - 190, S, S), fill=(255, 255, 255, 240))
    ft = fit(d, tag, CUTE, S - 120, 62)
    d.text((S / 2, 75), tag, font=ft, fill="white", anchor="mm")
    fT = fit(d, title, BIG, S - 120, 110)
    d.text((S / 2, S - 120), title, font=fT, fill=(35, 35, 35), anchor="mm")
    fS = fit(d, sub, CUTE, S - 120, 40)
    d.text((S / 2, S - 45), sub, font=fS, fill=(110, 110, 110), anchor="mm")
    return img.convert("RGB")

def warm(im):
    """음식 사진 밝고 먹음직스럽게: 밝기·채도·대비 살짝 + 따뜻한 톤."""
    im = ImageEnhance.Brightness(im).enhance(1.10); im = ImageEnhance.Color(im).enhance(1.28)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.05 + 4))); b = b.point(lambda v: int(v * 0.95))
    return Image.merge("RGB", (r, g, b))

def heart(d, cx, cy, r, fill):
    d.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=fill); d.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=fill)
    d.polygon([(cx - r * 0.97, cy - 0.25 * r), (cx + r * 0.97, cy - 0.25 * r), (cx, cy + r)], fill=fill)

def outlined(img, xy, text, font, fill, stroke, sw, anchor="mm", shadow=True):
    if shadow:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((xy[0] + 4, xy[1] + 7), text, font=font, fill=(60, 20, 10, 150), anchor=anchor, stroke_width=sw, stroke_fill=(60, 20, 10, 150))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)

def style_d(im, tag, title, sub, accent, region="", tags=(), note=""):
    """카드뉴스풍 (2026-12-03 사용자 레퍼런스: 하남대게 킹콩크랩 포스터)."""
    img = warm(im).convert("RGBA")
    g = Image.new("L", (1, S))  # 위쪽 글자 읽히게 살짝 밝은 막
    for y in range(S): g.putpixel((0, y), int(max(0, 1 - y / (S * 0.42)) ** 1.6 * 150))
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (S, S), 255)] * 3 + [g.resize((S, S))]))
    d = ImageDraw.Draw(img); NAVY, RED, YEL = (28, 52, 104), (232, 44, 40), (255, 226, 92)
    y = 95
    if region:  # 남색 붓 띠 + 노란 지역명 (살짝 기울임)
        fr = ImageFont.truetype(BIG, 78); w = d.textlength(region, font=fr)
        lay = Image.new("RGBA", (int(w + 150), 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(18, 22), (w + 140, 8), (w + 126, 124), (4, 132)], fill=NAVY + (255,))
        ld.text(((w + 150) / 2, 72), region, font=fr, fill=(255, 244, 214), anchor="mm")
        lay = lay.rotate(3, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(lay, (int(S / 2 - lay.width / 2), 20)); y = 20 + lay.height - 10
        for i in range(3):  # 노란 반짝 선
            a = (-0.9 + i * 0.6); x0, y0 = S / 2 - lay.width / 2 - 20, 70
            ImageDraw.Draw(img).line((x0 - 70 * abs(1 + a * 0) + i * 8, y0 - 40 + i * 42, x0 - 18, y0 - 8 + i * 22), fill=YEL, width=12)
    d = ImageDraw.Draw(img)
    fT = fit(d, title, BIG, S - 110, 170); th = fT.size
    outlined(img, (S / 2, y + th * 0.55), title, fT, RED + (255,), (255, 255, 255, 255), 14)
    y += th * 1.12
    if sub:  # 노란 알약 + 하트
        fs = fit(d, sub, CUTE, S - 260, 54); sw = d.textlength(sub, font=fs) + 90
        x0 = S / 2 - sw / 2 - 25; pill = (x0, y, x0 + sw + 50, y + fs.size + 34)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((pill[0] + 4, pill[1] + 7, pill[2] + 4, pill[3] + 7), radius=40, fill=(0, 0, 0, 70))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img)
        d.rounded_rectangle(pill, radius=40, fill=(255, 241, 176, 255))
        d.text((pill[0] + 40, (pill[1] + pill[3]) / 2), sub, font=fs, fill=(40, 30, 25), anchor="lm")
        heart(d, pill[2] - 42, (pill[1] + pill[3]) / 2 - 4, 22, (255, 92, 120))
    if tags:  # 아래 해시태그 알약
        ft = ImageFont.truetype(BIG, 32); x = 30; yb = S - 56
        for t in tags:
            t = "#" + t.lstrip("#"); w = d.textlength(t, font=ft) + 36
            if x + w > S - (360 if note else 30): break
            d.rounded_rectangle((x, yb - 34, x + w, yb + 34), radius=34, fill=(255, 250, 238), outline=(225, 210, 180), width=3)
            d.text((x + w / 2, yb), t, font=ft, fill=(45, 40, 40), anchor="mm"); x += w + 10
    if note:  # 오른쪽 아래 손글씨 한마디 (두 줄)
        l1, _, l2 = note.partition("/"); fn = ImageFont.truetype(CUTE, 40); fn2 = ImageFont.truetype(CUTE, 54)
        cx = S - 190
        outlined(img, (cx, S - 140), l1.strip(), fn, (255, 255, 255, 255), (60, 40, 30, 255), 5, shadow=False)
        outlined(img, (cx, S - 80), l2.strip(), fn2, (255, 214, 60, 255), (150, 40, 30, 255), 6, shadow=False)
        d = ImageDraw.Draw(img); w2 = d.textlength(l2.strip(), font=fn2)
        d.line((cx - w2 / 2, S - 40, cx + w2 / 2, S - 46), fill=YEL, width=7)
    return img.convert("RGB")

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--photo", required=True, nargs="+", help="1~4장. 첫 장이 메인"); a.add_argument("--tag", required=True)
    a.add_argument("--title", required=True); a.add_argument("--sub", default="")
    a.add_argument("--style", default="D"); a.add_argument("--region", default="")
    a.add_argument("--tags", nargs="*", default=[]); a.add_argument("--note", default="", help="두 줄은 / 로 구분"); a.add_argument("--accent", default="235,59,90")
    a.add_argument("--out", required=True)
    o = a.parse_args(); o.sub = o.sub.replace("·", "|"); o.tag = o.tag.replace("·", "|"); acc = tuple(int(x) for x in o.accent.split(","))
    os.makedirs(os.path.dirname(o.out) or ".", exist_ok=True)
    st = o.style.upper()
    if st == "D": img = style_d(base(o.photo), o.tag, o.title, o.sub.replace("|", "&"), acc, o.region, o.tags, o.note.replace("·", "&"))  # Jua 폰트엔 · 글자 없음
    else: img = {"A": style_a, "B": style_b, "C": style_c}[st](base(o.photo), o.tag, o.title, o.sub, acc)
    img.save(o.out, quality=92)
    print(o.out)
