"""Rebuild 28-S1..S9 in the 08-11 '코드비전' layout: purple space + green code screen.
Inputs: raw chat pictures /home/claude/sN.png, earlier composites (for in-picture labels),
template /home/claude/t11.png (11_둘째출산_코드비전)."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude")
from fx import code_vision, rain_layer

SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(p, s): return ImageFont.truetype(p, s, index=1)
NEON = (90, 255, 120); TXT = (220, 255, 225); DIM = (120, 190, 130)
OUT = "/home/claude/out/"

# ---------- template ----------
tpl = cv2.imread("/home/claude/t11.png")
H, W = tpl.shape[:2]
def inpaint_text(img, box, thr=150):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    m = ((g[..., 2] > thr) & (g[..., 1] < 90)).astype(np.uint8) * 255
    mask = np.zeros(img.shape[:2], np.uint8); mask[y0:y1, x0:x1] = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return cv2.inpaint(img, mask, 4, cv2.INPAINT_TELEA)
tpl = inpaint_text(tpl, (1150, 22, 1642, 66))           # old act/title text
tpl_noenter = inpaint_text(tpl, (1420, 845, 1640, 905))  # "엔터: 다음" removed (S9)

INNER = np.array([(448, 140), (1560, 140), (1586, 166), (1586, 700), (1562, 714),
                  (432, 714), (408, 692), (408, 182)], np.int32)

TITLE = (425, 156, 1070, 214)
PIC0 = PIC = (425, 228, 1182, 606)
PANEL0 = PANEL = (1196, 156, 1572, 606)
STRIP = (425, 620, 1572, 702)

def frame(d, box, w=2, title_cut=False):
    x0, y0, x1, y1 = box
    c = 14
    pts = [(x0 + c, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0, y1), (x0, y0 + c), (x0 + c, y0)]
    d.line(pts, fill=NEON + (255,), width=w)

def base_frame(no_enter=False):
    img = (tpl_noenter if no_enter else tpl).copy()
    cv2.fillPoly(img, [INNER], (8, 20, 6))
    # faint code rain over the whole screen interior
    x0, y0 = INNER[:, 0].min(), INNER[:, 1].min(); x1, y1 = INNER[:, 0].max(), INNER[:, 1].max()
    lay = np.array(rain_layer(x1 - x0, y1 - y0, 14, density=0.45, seed=11))
    a = lay[..., 3:4].astype(np.float32) / 255 * 0.35
    roi = img[y0:y1, x0:x1].astype(np.float32)
    roi = roi * (1 - a) + lay[..., :3][..., ::-1].astype(np.float32) * a
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [INNER], 1)
    sub = m[y0:y1, x0:x1, None]
    img[y0:y1, x0:x1] = np.where(sub, roi, img[y0:y1, x0:x1]).astype(np.uint8)
    return img

def wrap(d, s, f, maxw):
    out = []
    for para in s.split("\n"):
        cur = ""
        for wd in para.split(" "):
            t = (cur + " " + wd).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: out.append(cur); cur = wd
        out.append(cur)
    return out

def scene_picture(n, crop, labels=True):
    raw = cv2.imread(f"/home/claude/s{n}.png")
    comp_name = {1: "28-S1_붉은표지", 2: "28-S2_검토실", 3: "28-S3_바다건너", 4: "28-S4_오래된나라",
                 5: "28-S5_이웃나라", 6: "28-S6_동의서", 7: "28-S7_서랍", 8: "28-S8_해석책상",
                 9: "28-S9_문닫힘"}[n]
    comp = cv2.imread(OUT + comp_name + "_화풍5_합성.png")
    hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)
    red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 140) & (hsv[..., 2] > 90)).astype(np.uint8)
    red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cvz = code_vision(raw, keep_mask=red, alpha=0.5, seed=20 + n)
    if labels:   # in-picture labels drawn earlier (signs, nameplates, years, stamp, papers)
        diff = cv2.absdiff(comp, raw).max(2)
        lm = cv2.dilate((diff > 40).astype(np.uint8), np.ones((3, 3), np.uint8))
        lm = cv2.GaussianBlur(lm.astype(np.float32), (0, 0), 0.8)[..., None]
        cvz = (cvz * (1 - lm) + comp * lm).astype(np.uint8)
    x0, y0, x1, y1 = crop
    return cvz[y0:y1, x0:x1]

def paste_fit(img, pic, box):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0 - 8, y1 - y0 - 8
    s = min(bw / pic.shape[1], bh / pic.shape[0])
    p = cv2.resize(pic, (int(pic.shape[1] * s), int(pic.shape[0] * s)), interpolation=cv2.INTER_AREA)
    ox = x0 + 4 + (bw - p.shape[1]) // 2; oy = y0 + 4 + (bh - p.shape[0]) // 2
    img[oy:oy + p.shape[0], ox:ox + p.shape[1]] = p

def build(n, title, crop, panel, strip=None, no_enter=False, labels=True):
    global PIC, PANEL
    PIC = PIC0 if strip else (PIC0[0], PIC0[1], PIC0[2], STRIP[3])
    PANEL = PANEL0 if strip else (PANEL0[0], PANEL0[1], PANEL0[2], STRIP[3])
    img = base_frame(no_enter)
    paste_fit(img, scene_picture(n, crop, labels), PIC)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for b in ((PANEL, STRIP) if strip else (PANEL,)):
        d.rectangle(b, fill=(6, 18, 6, 200))
    d.polygon([(TITLE[0], TITLE[1]), (TITLE[2], TITLE[1]), (TITLE[2] - 40, TITLE[3]), (TITLE[0], TITLE[3])],
              fill=(6, 18, 6, 230))
    for b in ((PIC, PANEL, STRIP) if strip else (PIC, PANEL)): frame(d, b)
    d.line([(TITLE[0], TITLE[3]), (TITLE[2] - 40, TITLE[3]), (TITLE[2], TITLE[1])], fill=NEON + (255,), width=2)
    im = Image.alpha_composite(im, ov).convert("RGB")
    d = ImageDraw.Draw(im)
    # header (template boxes)
    fh = font(SANS_M, 30)
    s = f"제4막  28/31   플레이어의 검토 S{n}"
    l, t, r, b = d.textbbox((0, 0), s, font=fh)
    d.text((1633 - r, 43 - (t + b) / 2), s, font=fh, fill=(240, 236, 255))
    # screen title
    ft = font(SANS_M, 30)
    l, t, r, b = d.textbbox((0, 0), title, font=ft)
    d.text((TITLE[0] + 24 - l, (TITLE[1] + TITLE[3]) / 2 - (t + b) / 2), title, font=ft, fill=TXT)
    # right panel: list of (text, size, colour, gap_after)
    x0, y0, x1, y1 = PANEL
    maxw = x1 - x0 - 36
    scale = 1.0
    while True:
        rows = []
        for (txt, size, col, gap, bold) in panel:
            f = font(SANS_B if bold else SANS, max(11, int(size * scale)))
            for ln in wrap(d, txt, f, maxw):
                rows.append((ln, f, col, int(f.size * 1.5)))
            rows.append((None, None, None, int(gap * scale)))
        total = sum(r[3] for r in rows)
        if total <= y1 - y0 - 30 or scale < 0.55: break
        scale -= 0.04
    y = y0 + 18 + max(0, (y1 - y0 - 30 - total) / 2)
    for ln, f, col, lh in rows:
        if ln:
            l, t, r, b = d.textbbox((0, 0), ln, font=f)
            d.text((x0 + 18 - l, y + (lh - (t + b)) / 2), ln, font=f, fill=col)
        y += lh
    # bottom strip
    if strip:
        sx0, sy0, sx1, sy1 = STRIP
        rows = []
        for (txt, size, col) in strip:
            f = font(SANS, size)
            for ln in wrap(d, txt, f, sx1 - sx0 - 40):
                rows.append((ln, f, col, int(size * 1.45)))
        total = sum(r[3] for r in rows)
        y = (sy0 + sy1) / 2 - total / 2
        for ln, f, col, lh in rows:
            l, t, r, b = d.textbbox((0, 0), ln, font=f)
            d.text(((sx0 + sx1) / 2 - (l + r) / 2, y + (lh - (t + b)) / 2), ln, font=f, fill=col)
            y += lh
    return im

LAW = "채무자 회생 및 파산에 관한 법률"
SC = {
 1: dict(title="플레이어의 검토 | 두 개의 붉은 표지", crop=(430, 110, 1672, 750),
        panel=[("별제권은 파산절차에 의하지 아니하고 행사한다.", 24, TXT, 10, True),
               (f"{LAW} 제412조", 15, DIM, 0, False)],
        strip=[("제411조 내지 제415조의 규정은 개인회생절차에 관하여 준용한다.", 19, TXT),
               (f"{LAW} 제586조", 14, DIM)]),
 2: dict(title="플레이어의 검토 | 검토실", crop=(380, 100, 1440, 760),
        panel=[("미국 연방파산법 제13장", 21, TXT, 14, True), ("독일 파산법(1877)", 21, TXT, 14, True),
               ("일본 민사재생법", 21, TXT, 14, True), (LAW, 21, TXT, 0, True)]),
 3: dict(title="플레이어의 검토 | 바다 건너", crop=(330, 295, 1480, 745), labels=False,
        panel=[("파산재단에 속하는 재산상에 존재하는 리엔(lien)의 피담보채권으로서 시인된 부분은, "
                "그 목적인 재산의 가액 범위 내에서 담보부채권이 되고, 그 가액을 초과한 범위에서 "
                "무담보채권이 된다.", 20, TXT, 10, False),
               ("미국 연방파산법 §506(a)(1)", 15, DIM, 0, False)]),
 4: dict(title="플레이어의 검토 | 오래된 나라", crop=(250, 300, 1480, 770),
        panel=[("별제권부 채권에 대한 변제는 파산절차와 독립하여 이루어진다.", 19, TXT, 4, False),
               ("독일 파산법(1877) 제4조", 14, DIM, 18, False),
               ("도산관재인(Insolvenzverwalter)은 별제권의 목적이 된 동산을, 그 물건을 점유하고 있는 "
                "경우에는, 임의매각으로 환가할 수 있다.", 19, TXT, 4, False),
               ("독일 도산법(1994) 제166조 제1항", 14, DIM, 0, False)]),
 5: dict(title="플레이어의 검토 | 이웃 나라", crop=(400, 95, 1672, 785), labels=False,
        panel=[("…당해 재산이 재생채무자의 사업 계속에 없어서는 안 되는 것인 때에는, …당해 재산의 "
                "가액에 상당하는 금전을 재판소에 납부하여 당해 재산에 존재하는 모든 담보권을 "
                "소멸시키는 것에 대한 허가를 신청할 수 있다.", 19, TXT, 6, False),
               ("일본 민사재생법 제148조 제1항", 14, DIM, 0, False)],
        strip=[("…변제계획의 인가결정일 또는 개인회생절차 폐지결정의 확정일 중 먼저 도래하는 날까지 "
                "…경매는 중지 또는 금지된다.", 17, TXT), (f"{LAW} 제600조 제2항", 14, DIM)]),
 6: dict(title="플레이어의 검토 | 이 나라: 동의서", crop=(400, 130, 1665, 835),
        panel=[("…담보채권자의 동의를 얻어 ① 연체이자 감면, ② 원금 및 정상이자에 대한 상환유예"
                "(거치기간 부여) 및 상환기간 연장의 지원을 받을 수 있습니다.", 19, TXT, 14, False),
               ("신청 제외대상: 다. 경매개시결정이 있는 경우", 17, TXT, 8, False),
               ("담보주택(주택법상 주택에 한함)", 17, TXT, 8, False),
               ("서울회생법원 회생위원 직무편람 제5판 제7장 15.", 14, DIM, 0, False)],
        strip=[("합의가 이루어지지 않은 경우에는 기존의 방식대로 개인회생절차를 진행한다.", 19, TXT)]),
 7: dict(title="플레이어의 검토 | 이 나라: 서랍", crop=(430, 130, 1560, 835),
        panel=[("임기만료폐기", 34, TXT, 0, True)]),
 8: dict(title="플레이어의 검토 | 이 나라: 해석의 책상", crop=(380, 240, 1610, 840),
        panel=[("관련 규정을 종합하면 별제권부 채권 중 담보가액 범위 안의 채권액은 채권자목록에 "
                "기재되었으나 기재되지 아니한 것과 같은 채권으로 볼 여지가 있다.", 16, DIM, 16, False),
               ("다만 이 해석은 채권현재액이 이미 담보가액을 넘는 경우에는 쓰기 어렵다.", 16, DIM, 0, False)]),
 9: dict(title="플레이어의 검토 | 문이 닫힘", crop=(420, 130, 1665, 810), no_enter=True,
        panel=[("면책은 …개인회생채권자를 위하여 제공한 담보에 영향을 미치지 아니한다.", 23, TXT, 10, True),
               (f"{LAW} 제625조 제3항", 15, DIM, 0, False)]),
}
NAMES = {1: "붉은표지", 2: "검토실", 3: "바다건너", 4: "오래된나라", 5: "이웃나라", 6: "동의서",
         7: "서랍", 8: "해석책상", 9: "문닫힘"}

LINES = ["비교법을 검토하겠습니다.",
         "플레이어에게 적합한 저장 자료가 있습니다.",
         "종전 플레이어가 저장해 둔 자료이고, 적합도 심사 결과 적합 판정을 받았으며, 독립된 검증도 통과했습니다.",
         "위 자료의 비교법적 추론 중 핵심에 해당하는 부분을 추출할까요?"]

def dialogue(main, i):
    im = main.convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    box = (425, 520, 1572, 702)
    d.rectangle(box, fill=(4, 14, 4, 248)); frame(d, box, w=3)
    im = Image.alpha_composite(im, ov).convert("RGB"); d = ImageDraw.Draw(im)
    f = font(SANS, 27)
    y = box[1] + 34
    for ln in wrap(d, LINES[i], f, box[2] - box[0] - 80):
        d.text((box[0] + 40, y), ln, font=f, fill=TXT); y += 42
    fs = font(SANS, 18); s = f"{i + 1} / 4"
    d.text((box[2] - 30 - d.textlength(s, font=fs), box[1] + 12), s, font=fs, fill=DIM)
    return im

if __name__ == "__main__":
    which = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    for n in which:
        c = SC[n]
        im = build(n, c["title"], c["crop"], c["panel"], c.get("strip"), c.get("no_enter", False), c.get("labels", True))
        im.save(OUT + f"cv/28-S{n}_{NAMES[n]}_코드비전.png")
        if n == 1:
            for i in range(4):
                dialogue(im, i).save(OUT + f"cv/28-S1_도입대사{i + 1}_코드비전.png")
        print("ok", n)
