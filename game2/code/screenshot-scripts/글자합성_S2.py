from PIL import Image, ImageDraw, ImageFont

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc"
KR = 1
CREAM = (237, 225, 187)
INK = (34, 34, 34)

def font(p, s):
    return ImageFont.truetype(p, s, index=KR)

im = Image.open("/home/claude/s2.png").convert("RGB")
d = ImageDraw.Draw(im)

# header: same as S1 (top band y 14-84)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S2", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 39 - l if side == "l" else 1634 - r
    d.text((x, 49 - (t + b) / 2), s, font=fh, fill=CREAM)

# four blank nameplates (outer frame approx.), text inside
plates = [(411, 334, 577, 378), (684, 334, 850, 378),
          (957, 334, 1123, 378), (1231, 334, 1398, 378)]
names = [
    ["미국 연방파산법", "제13장"],
    ["독일 파산법", "(1877)"],
    ["일본", "민사재생법"],
    ["채무자 회생 및", "파산에 관한 법률"],
]

for (x0, y0, x1, y1), lines in zip(plates, names):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    maxw = (x1 - x0) - 22
    size = 20 if len(lines) == 1 else 16
    f = font(SERIF_B, size)
    while max(d.textlength(s, font=f) for s in lines) > maxw:
        size -= 1
        f = font(SERIF_B, size)
    lh = size * 1.18
    top = cy - lh * len(lines) / 2
    for i, s in enumerate(lines):
        l, t, r, b = d.textbbox((0, 0), s, font=f)
        yc = top + lh * (i + 0.5)
        d.text((cx - (l + r) / 2, yc - (t + b) / 2), s, font=f, fill=INK)

im.save("/home/claude/out/28-S2_검토실_화풍5_합성.png")
print("ok")
