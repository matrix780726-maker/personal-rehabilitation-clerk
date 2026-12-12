import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
KR = 1
CREAM = (237, 225, 187)
def font(p, s): return ImageFont.truetype(p, s, index=KR)

def inset(q, m=0.1):
    q = np.float32(q); c = q.mean(0)
    return c + (q - c) * (1 - m)

def wrap(d, s, f, maxw):
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

def paper_text(img, quad, text, w=600, h=480, size=34, alpha=150):
    cv = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    f = font(SERIF, size)
    lines = wrap(d, text, f, w - 20)
    lh = int(size * 1.6)
    y = (h - lh * len(lines)) / 2
    for ln in lines:
        d.text((10, y), ln, font=f, fill=(70, 70, 70, alpha))   # small and faint
        y += lh
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), inset(quad))
    rgba = cv2.warpPerspective(np.array(cv), M, (img.shape[1], img.shape[0]), flags=cv2.INTER_AREA)
    a = rgba[..., 3:4].astype(np.float32) / 255
    return (img * (1 - a) + rgba[..., :3][..., ::-1].astype(np.float32) * a).astype(np.uint8)

img = cv2.imread("/home/claude/s8.png")
A = ("관련 규정을 종합하면 별제권부 채권 중 담보가액 범위 안의 채권액은 "
     "채권자목록에 기재되었으나 기재되지 아니한 것과 같은 채권으로 볼 여지가 있다.")
B = "다만 이 해석은 채권현재액이 이미 담보가액을 넘는 경우에는 쓰기 어렵다."
img = paper_text(img, [(1076, 696), (1254, 709), (1186, 815), (981, 797)], A)
img = paper_text(img, [(1266, 711), (1457, 726), (1412, 836), (1197, 816)], B)

im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
d = ImageDraw.Draw(im)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S8", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 46 - l if side == "l" else 1626 - r
    d.text((x, 66 - (t + b) / 2), s, font=fh, fill=CREAM)
# bottom band (x 445-1225, y 848-912): same two sentences, small and faint but readable
SANS = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
fs = font(SANS, 15)
rows = wrap(d, A, fs, 740) + wrap(d, B, fs, 740)
lh = 19
y = 880 - lh * len(rows) / 2
for ln in rows:
    l, t, r, b = d.textbbox((0, 0), ln, font=fs)
    d.text((835 - (l + r) / 2, y + (lh - (t + b)) / 2), ln, font=fs, fill=(128, 128, 124))
    y += lh
im.save("/home/claude/out/28-S8_해석책상_화풍5_합성.png")
print("ok")
