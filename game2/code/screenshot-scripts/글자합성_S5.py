from PIL import Image, ImageDraw, ImageFont

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
KR = 1
CREAM = (237, 225, 187)
WHITE = (232, 232, 228)
GREY = (160, 160, 156)

def font(p, s):
    return ImageFont.truetype(p, s, index=KR)

base = Image.open("/home/claude/s5.png").convert("RGBA")

# S5 attempt 1 has no blank board: add a plain dark text panel over the floor
ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
PX0, PY0, PX1, PY1 = 480, 788, 1650, 878
od.rounded_rectangle((PX0, PY0, PX1, PY1), radius=6, fill=(16, 16, 16, 215),
                     outline=(140, 140, 136, 255), width=2)
im = Image.alpha_composite(base, ov).convert("RGB")
d = ImageDraw.Draw(im)

# header (top band y 14-86)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S5", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 39 - l if side == "l" else 1634 - r
    d.text((x, 50 - (t + b) / 2), s, font=fh, fill=CREAM)

MAIN = ("…당해 재산이 재생채무자의 사업 계속에 없어서는 안 되는 것인 때에는, "
        "…당해 재산의 가액에 상당하는 금전을 재판소에 납부하여 "
        "당해 재산에 존재하는 모든 담보권을 소멸시키는 것에 대한 허가를 신청할 수 있다.")
MAIN_SRC = "일본 민사재생법 제148조 제1항"
SMALL = ("…변제계획의 인가결정일 또는 개인회생절차 폐지결정의 확정일 중 먼저 도래하는 날까지 "
         "…경매는 중지 또는 금지된다.")
SMALL_SRC = "채무자회생법 제600조 제2항"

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

size = 21
while True:
    f = font(SERIF, size)
    lines = wrap(MAIN, f, PX1 - PX0 - 50)
    lh = int(size * 1.4)
    if len(lines) * lh + 20 <= PY1 - PY0 - 8 or size <= 16:
        break
    size -= 1
fs = font(SANS, 15)
y = PY0 + (PY1 - PY0 - (len(lines) * lh + 18)) / 2
for ln in lines:
    l, t, r, b = d.textbbox((0, 0), ln, font=f)
    d.text((PX0 + 25 - l, y + (lh - (t + b)) / 2), ln, font=f, fill=WHITE)
    y += lh
l, t, r, b = d.textbbox((0, 0), MAIN_SRC, font=fs)
d.text((PX1 - 22 - r, y + 2), MAIN_SRC, font=fs, fill=GREY)

# bottom band (y 908-941): small text, our law
fsm = font(SERIF, 17)
line = SMALL + "  (" + SMALL_SRC + ")"
l, t, r, b = d.textbbox((0, 0), line, font=fsm)
d.text((836 - (l + r) / 2, 924 - (t + b) / 2), line, font=fsm, fill=GREY)

im.save("/home/claude/out/28-S5_이웃나라_화풍5_합성.png")
print("ok", size, len(lines), r - l)
