"""블로그 대표 이미지(메인 포스터) 만들기. 1080x1080 (네이버 썸네일 정사각형).
사용:
  python3 tools/make_poster.py --photo inbox/.../03.jpg --tag "성수 숙성회 맛집" \
      --title "지금이밤" --sub "참다랑어 뱃살 · 고등어봉초밥" --style A --out posters/지금이밤_A.jpg
스타일: A=아래 그라데이션+큰 제목, B=가운데 반투명 박스, C=위아래 띠(잡지 표지 느낌)
폰트: tools/fonts (Google Fonts, OFL 라이선스)"""
import argparse, os
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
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

def base(photo):
    im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
    return ImageOps.fit(im, (S, S), Image.LANCZOS, centering=(0.5, 0.5))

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
    d.rounded_rectangle((60, 60, 60 + w + 56, 60 + 72), radius=36, fill=accent)
    d.text((60 + 28, 60 + 36), tag, font=ft, fill="white", anchor="lm")
    fT = fit(d, title, BIG, S - 120, 150)
    shadow_text(img, (60, S - 175), title, fT, "white", anchor="ls")
    d = ImageDraw.Draw(img)
    d.rectangle((62, S - 150, 62 + 90, S - 142), fill=accent)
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

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--photo", required=True); a.add_argument("--tag", required=True)
    a.add_argument("--title", required=True); a.add_argument("--sub", default="")
    a.add_argument("--style", default="A"); a.add_argument("--accent", default="235,59,90")
    a.add_argument("--out", required=True)
    o = a.parse_args(); o.sub = o.sub.replace("·", "|"); o.tag = o.tag.replace("·", "|"); acc = tuple(int(x) for x in o.accent.split(","))
    os.makedirs(os.path.dirname(o.out) or ".", exist_ok=True)
    {"A": style_a, "B": style_b, "C": style_c}[o.style.upper()](base(o.photo), o.tag, o.title, o.sub, acc).save(o.out, quality=92)
    print(o.out)
