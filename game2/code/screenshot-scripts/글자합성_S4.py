from PIL import Image, ImageDraw, ImageFont

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
KR = 1
CREAM = (237, 225, 187)
WHITE = (232, 232, 228)
GREY = (160, 160, 156)

def font(p, s):
    return ImageFont.truetype(p, s, index=KR)

im = Image.open("/home/claude/s4.png").convert("RGB")
d = ImageDraw.Draw(im)

# header (top band y 5-70, same as S3)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S4", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 39 - l if side == "l" else 1634 - r
    d.text((x, 38 - (t + b) / 2), s, font=fh, fill=CREAM)

def center(cx, cy, s, f, fill):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), s, font=f, fill=fill)

# side boards: years only
center((262 + 452) / 2, (438 + 586) / 2, "1877", font(SERIF_B, 52), WHITE)
center((1284 + 1457) / 2, (436 + 594) / 2, "1994", font(SERIF_B, 52), WHITE)

# top board: the two provisions
BX0, BY0, BX1, BY1 = 236, 127, 1448, 289
A = "별제권부 채권에 대한 변제는 파산절차와 독립하여 이루어진다."
A_SRC = "독일 파산법(1877) 제4조"
B = ("도산관재인(Insolvenzverwalter)은 별제권의 목적이 된 동산을, "
     "그 물건을 점유하고 있는 경우에는, 임의매각으로 환가할 수 있다.")
B_SRC = "독일 도산법(1994) 제166조 제1항"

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

maxw = BX1 - BX0 - 80
size = 25
while True:
    f = font(SERIF, size)
    fs = font(SANS, max(14, size - 9))
    la, lb = wrap(A, f, maxw), wrap(B, f, maxw)
    lh, sh = int(size * 1.38), int((size - 9) * 1.5)
    total = (len(la) + len(lb)) * lh + 2 * sh + 8
    if total <= BY1 - BY0 - 12 or size <= 18:
        break
    size -= 1

y = BY0 + (BY1 - BY0 - total) / 2
for lines, src in [(la, A_SRC), (lb, B_SRC)]:
    for ln in lines:
        l, t, r, b = d.textbbox((0, 0), ln, font=f)
        d.text(((BX0 + BX1) / 2 - (l + r) / 2, y + (lh - (t + b)) / 2), ln, font=f, fill=WHITE)
        y += lh
    l, t, r, b = d.textbbox((0, 0), src, font=fs)
    d.text((BX1 - 40 - r, y + (sh - (t + b)) / 2), src, font=fs, fill=GREY)
    y += sh + 8

im.save("/home/claude/out/28-S4_오래된나라_화풍5_합성.png")
print("ok", size, len(la), len(lb))
