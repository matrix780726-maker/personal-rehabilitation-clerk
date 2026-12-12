import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
KR = 1
CREAM = (237, 225, 187)
WHITE = (232, 232, 228)
GREY = (160, 160, 156)
INK = (40, 40, 40)

def font(p, s):
    return ImageFont.truetype(p, s, index=KR)

img = cv2.imread("/home/claude/s6.png")

# 1) remove the tiny glyph-like scribbles in the form headers (inpaint dark pixels only)
mask = np.zeros(img.shape[:2], np.uint8)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
for (x0, y0, x1, y1) in [(720, 535, 775, 545), (885, 544, 952, 551), (1058, 544, 1102, 551),
                         (480, 562, 535, 572), (630, 566, 662, 577), (1200, 576, 1245, 587)]:
    sub = gray[y0:y1, x0:x1]
    m = (sub < 165).astype(np.uint8) * 255
    mask[y0:y1, x0:x1] = m
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
img = cv2.inpaint(img, mask, 3, cv2.INPAINT_TELEA)

def warp_text(img, quad, render, w, h):
    """render(draw, w, h) on a flat RGBA canvas, then warp into quad (TL,TR,BR,BL)."""
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    render(ImageDraw.Draw(canvas), w, h)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, np.float32(quad))
    rgba = cv2.warpPerspective(np.array(canvas), M, (img.shape[1], img.shape[0]),
                               flags=cv2.INTER_CUBIC)
    a = rgba[..., 3:4].astype(np.float32) / 255
    rgb = rgba[..., :3][..., ::-1].astype(np.float32)
    return (img * (1 - a) + rgb * a).astype(np.uint8)

def wrap(d, s, f, maxw):
    out, cur = [], ""
    for wd in s.split(" "):
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = wd
    out.append(cur)
    return out

def block(lines_spec, color):
    def r(d, w, h):
        rows = []
        for s, f, gap in lines_spec:
            for ln in wrap(d, s, f, w - 40):
                rows.append((ln, f, gap))
        total = sum(int(f.size * g) for _, f, g in rows)
        y = (h - total) / 2
        for ln, f, g in rows:
            lh = int(f.size * g)
            l, t, rr, b = d.textbbox((0, 0), ln, font=f)
            d.text((w / 2 - (l + rr) / 2, y + (lh - (t + b)) / 2), ln, font=f, fill=color + (255,))
            y += lh
    return r

# 2) top consent form: text slot (inner box)
CONSENT = ("…담보채권자의 동의를 얻어 ① 연체이자 감면, ② 원금 및 정상이자에 대한 "
           "상환유예(거치기간 부여) 및 상환기간 연장의 지원을 받을 수 있습니다.")
img = warp_text(img, [(700, 553), (1094, 557), (1108, 660), (654, 655)],
                block([(CONSENT, font(SERIF, 36), 1.5)], INK), 860, 230)

# 3) grey sign by the house / by the truck
img = warp_text(img, [(875, 424), (1036, 426), (1020, 510), (862, 505)],
                block([("신청 제외대상", font(SANS, 26), 1.4),
                       ("다. 경매개시결정이 있는 경우", font(SANS_B, 30), 1.35)], (35, 35, 35)),
                420, 220)
img = warp_text(img, [(1364, 433), (1530, 439), (1510, 529), (1347, 516)],
                block([("담보주택", font(SANS_B, 34), 1.35),
                       ("(주택법상 주택에 한함)", font(SANS, 28), 1.35)], (35, 35, 35)),
                420, 220)

im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
d = ImageDraw.Draw(im)

# 4) header (thick top band y 14-120)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S6", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 46 - l if side == "l" else 1626 - r
    d.text((x, 66 - (t + b) / 2), s, font=fh, fill=CREAM)

# 5) bottom band (x 445-1225, y 848-912)
cx = 835
f1 = font(SERIF, 20)
s1 = "합의가 이루어지지 않은 경우에는 기존의 방식대로 개인회생절차를 진행한다."
l, t, r, b = d.textbbox((0, 0), s1, font=f1)
d.text((cx - (l + r) / 2, 870 - (t + b) / 2), s1, font=f1, fill=WHITE)
f2 = font(SANS, 14)
s2 = "서울회생법원 회생위원 직무편람 제5판 제7장 15."
l, t, r, b = d.textbbox((0, 0), s2, font=f2)
d.text((cx - (l + r) / 2, 896 - (t + b) / 2), s2, font=f2, fill=GREY)

im.save("/home/claude/out/28-S6_동의서_화풍5_합성.png")
print("ok")
