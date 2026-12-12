from PIL import Image, ImageDraw, ImageFont
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
SERIF_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
KR = 1
CREAM = (237, 225, 187); WHITE = (232, 232, 228); GREY = (160, 160, 156)
def font(p, s): return ImageFont.truetype(p, s, index=KR)
im = Image.open("/home/claude/s9.png").convert("RGB")
d = ImageDraw.Draw(im)
def center(cx, cy, s, f, fill):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text((cx - (l + r) / 2, cy - (t + b) / 2), s, font=f, fill=fill)
# header (thick top band y 14-120)
fh = font(SERIF, 32)
for s, side in [("개인회생 게임 2 | 사건 1", "l"), ("제4막 28/31 플레이어의 검토 S9", "r")]:
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    x = 46 - l if side == "l" else 1626 - r
    d.text((x, 66 - (t + b) / 2), s, font=fh, fill=CREAM)
# red signs: same text as S1
for (x, y, w, h) in [(1190, 529, 94, 35), (1410, 532, 94, 36)]:
    center(x + w / 2, y + h / 2, "별제권", font(SANS_B, 24), (255, 245, 240))
# bottom band (x 445-1225, y 848-912)
center(835, 870, "면책은 …개인회생채권자를 위하여 제공한 담보에 영향을 미치지 아니한다.",
       font(SERIF, 21), WHITE)
center(835, 897, "채무자회생법 제625조 제3항", font(SANS, 14), GREY)
im.save("/home/claude/out/28-S9_문닫힘_화풍5_합성.png")
print("ok")
