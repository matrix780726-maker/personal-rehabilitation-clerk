from PIL import Image, ImageDraw, ImageFont

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
KR = 1
CREAM = (237, 225, 187)
WHITE = (232, 232, 228)
GREY = (160, 160, 156)

def font(p, s):
    return ImageFont.truetype(p, s, index=KR)

im = Image.open("/home/claude/s3.png").convert("RGB")
d = ImageDraw.Draw(im)

# header: same size and x as before; S3 top band is y 5-70
fh = font(SERIF, 32)
HY = 38
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S3", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 39 - l if side == "l" else 1634 - r
    d.text((x, HY - (t + b) / 2), s, font=fh, fill=CREAM)

# board inner area
BX0, BY0, BX1, BY1 = 236, 130, 1447, 289
TEXT = ("파산재단에 속하는 재산상에 존재하는 리엔(lien)의 피담보채권으로서 시인된 부분은, "
        "그 목적인 재산의 가액 범위 내에서 담보부채권이 되고, "
        "그 가액을 초과한 범위에서 무담보채권이 된다.")
SRC = "미국 연방파산법 11 U.S.C. §506(a)(1)"

def wrap(s, f, maxw):
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    out.append(cur)
    return out

size = 30
while True:
    f = font(SERIF, size)
    lines = wrap(TEXT, f, BX1 - BX0 - 90)
    lh = int(size * 1.55)
    if len(lines) * lh + 34 <= BY1 - BY0 - 20 or size <= 20:
        break
    size -= 1

fs = font(SANS, 18)
total = len(lines) * lh + 30
y = BY0 + (BY1 - BY0 - total) / 2
for ln in lines:
    l, t, r, b = d.textbbox((0, 0), ln, font=f)
    d.text(((BX0 + BX1) / 2 - (l + r) / 2, y + (lh - (t + b)) / 2), ln, font=f, fill=WHITE)
    y += lh
l, t, r, b = d.textbbox((0, 0), SRC, font=fs)
d.text((BX1 - 40 - r, y + 6), SRC, font=fs, fill=GREY)

im.save("/home/claude/out/28-S3_바다건너_화풍5_합성.png")
print("ok", size, len(lines))
