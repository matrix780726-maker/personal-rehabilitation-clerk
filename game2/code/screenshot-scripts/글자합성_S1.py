from PIL import Image, ImageDraw, ImageFont, ImageFilter

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
KR = 1  # ttc index for KR

def font(path, size):
    return ImageFont.truetype(path, size, index=KR)

CREAM = (237, 225, 187)
WHITE = (232, 232, 228)
GREY = (165, 165, 160)

base = Image.open("/home/claude/s1.png").convert("RGB")
W, H = base.size

def text_center(d, cx, cy, s, f, fill):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), s, font=f, fill=fill)

def compose_main():
    im = base.copy()
    d = ImageDraw.Draw(im)
    # header (same size / x as the 31 screenshots, centred in the top band y 14-84)
    fh = font(SERIF, 32)
    cy = 49
    left = "개인회생 게임 2 | 사건 1"
    l, t, r, b = d.textbbox((0, 0), left, font=fh)
    d.text((39 - l, cy - (t + b) / 2), left, font=fh, fill=CREAM)
    right = "제4막 28/31 플레이어의 검토 S1"
    l, t, r, b = d.textbbox((0, 0), right, font=fh)
    d.text((1634 - r, cy - (t + b) / 2), right, font=fh, fill=CREAM)

    # red signs: 「별제권」
    for (x, y, w, h) in [(1220, 359, 96, 46), (1408, 398, 88, 41)]:
        fs = 26 if w > 90 else 24
        text_center(d, x + w / 2, y + h / 2, "별제권", font(SANS_B, fs), (255, 245, 240))

    # small band (y 756-800): source
    text_center(d, 837, 778, "채무자 회생 및 파산에 관한 법률 제412조 · 제586조",
                font(SANS, 20), GREY)

    # bottom band (y 818-926): main line + small line
    text_center(d, W / 2, 855, "별제권은 파산절차에 의하지 아니하고 행사한다.",
                font(SERIF_B, 34), WHITE)
    text_center(d, W / 2, 900,
                "제411조 내지 제415조의 규정은 개인회생절차에 관하여 준용한다.",
                font(SERIF, 22), GREY)
    return im

SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

LINES = [
    "비교법을 검토하겠습니다.",
    "플레이어에게 적합한 저장 자료가 있습니다.",
    "종전 플레이어가 저장해 둔 자료이고, 적합도 심사 결과 적합 판정을 받았으며, 독립된 검증도 통과했습니다.",
    "위 자료의 비교법적 추론 중 핵심에 해당하는 부분을 추출할까요?",
]

def wrap(d, s, f, maxw):
    out, cur = [], ""
    for word in s.split(" "):
        test = (cur + " " + word).strip()
        if d.textlength(test, font=f) <= maxw:
            cur = test
        else:
            out.append(cur)
            cur = word
    out.append(cur)
    return out

def compose_dialogue(main, idx):
    im = main.copy()
    # dim the scene a little so the dialogue box reads as an overlay
    dark = Image.new("RGB", im.size, (0, 0, 0))
    im = Image.blend(im, dark, 0.35)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # box sits over the lower band area, keeps header visible
    x0, y0, x1, y1 = 180, 712, W - 180, 922
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=(18, 18, 18, 255),
                        outline=(150, 150, 146, 255), width=2)
    
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    # re-draw header on top so it stays crisp
    fh = font(SERIF, 32)
    for s, anchor in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S1", "r")]:
        l, t, r, b = d.textbbox((0, 0), s, font=fh)
        x = 39 - l if anchor == "l" else 1634 - r
        d.text((x, 49 - (t + b) / 2), s, font=fh, fill=CREAM)
    # speaker label: system voice, no person

    d.text((x1 - 28 - d.textlength(f"{idx+1} / 4", font=font(SANS, 20)), y0 + 16),
           f"{idx+1} / 4", font=font(SANS, 20), fill=(120, 120, 116))
    f = font(SERIF, 32)
    lines = wrap(d, LINES[idx], f, x1 - x0 - 80)
    y = y0 + 78
    for ln in lines:
        d.text((x0 + 40, y), ln, font=f, fill=WHITE)
        y += 48
    # small continue mark
    d.polygon([(x1 - 40, y1 - 30), (x1 - 24, y1 - 30), (x1 - 32, y1 - 20)], fill=GREY)
    return im

main = compose_main()
main.save("/home/claude/out/28-S1_붉은표지_화풍5_합성.png")
for i in range(4):
    compose_dialogue(main, i).save(f"/home/claude/out/28-S1_도입대사{i+1}_화풍5_합성.png")
print("ok")
