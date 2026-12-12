import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
KR = 1
CREAM = (237, 225, 187)
def font(p, s): return ImageFont.truetype(p, s, index=KR)

img = cv2.imread("/home/claude/s7.png")
# stamp text inside the blank stamp frame, dark ink (colour is kept for house/truck/red sign only)
w, h = 520, 160
canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(canvas)
f = font(SERIF_B, 92)
s = "임기만료폐기"
l, t, r, b = d.textbbox((0, 0), s, font=f)
sc = min(1.0, (w - 40) / (r - l))
f = font(SERIF_B, int(92 * sc))
l, t, r, b = d.textbbox((0, 0), s, font=f)
d.text((w / 2 - (l + r) / 2, h / 2 - (t + b) / 2), s, font=f, fill=(48, 48, 48, 230))
# slight ink texture: knock out a few random pixels
a = np.array(canvas)
rng = np.random.default_rng(7)
holes = rng.random(a.shape[:2]) < 0.06
a[..., 3][holes] = (a[..., 3][holes] * 0.35).astype(np.uint8)
quad = np.float32([(1339, 698), (1461, 709), (1457, 747), (1329, 734)])
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad)
rgba = cv2.warpPerspective(a, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC)
al = rgba[..., 3:4].astype(np.float32) / 255
img = (img * (1 - al) + rgba[..., :3][..., ::-1].astype(np.float32) * al).astype(np.uint8)

im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
d = ImageDraw.Draw(im)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S7", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 46 - l if side == "l" else 1626 - r
    d.text((x, 66 - (t + b) / 2), s, font=fh, fill=CREAM)
im.save("/home/claude/out/28-S7_서랍_화풍5_합성.png")
print("ok")
