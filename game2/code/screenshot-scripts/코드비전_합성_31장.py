"""개인회생게임 2 — 스크린샷 31장을 08~11번 '코드비전' 틀로 통일 (2026-12-13).
「개인회생게임2_코드비전_합성_S1-S9.py」의 build()를 일반화한 것.
필요: SRC 폴더에 t11.png(11_둘째출산_코드비전)와 장면 원본, 같은 폴더에 fx.py(코드비전_효과).
문구는 「개인회생 게임 2 기본 도입」 31장 표에 있는 것만 쓴다. 없는 칸은 비운다.
사용: python3 compose31.py 27 15   (번호 없으면 SC 전부)"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import code_vision, rain_layer

SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(p, s): return ImageFont.truetype(p, s, index=1)
NEON = (90, 255, 120); TXT = (220, 255, 225); DIM = (120, 190, 130)
SRC = os.environ.get("CV_SRC", "/tmp/w/src/")
OUT = os.environ.get("CV_OUT", "/tmp/w/out/")

# ---------- template ----------
tpl = cv2.imread(SRC + "t11.png")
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

def brighten(img, gamma=0.55, clip=3.0):
    """Lift dark 화풍5 pictures before code vision: CLAHE on lightness, then gamma."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(lab[..., 0])
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255
    return np.clip(255 * out ** gamma, 0, 255).astype(np.uint8)

def scene_picture(n, src, crop, raw=None, seed=None, relabel=None, bright=False):
    """src: picture to put on the screen (composite if any). raw: the uncomposited
    picture of the same scene, if one exists; then in-picture labels are recovered
    from src as in S1-S9 (labels=True). Without raw, labels=False."""
    pic = cv2.imread(SRC + src)
    base = cv2.imread(SRC + raw) if raw else pic
    if bright: base = brighten(base); pic = base if not raw else pic
    hsv = cv2.cvtColor(base, cv2.COLOR_BGR2HSV)
    # colour rule from 08-11 + S1: only red signs keep their colour
    red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 140) & (hsv[..., 2] > 90)).astype(np.uint8)
    red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cvz = code_vision(base, keep_mask=red, alpha=0.5, seed=seed or 100 + n)
    if raw:
        diff = cv2.absdiff(pic, base).max(2)
        lm = cv2.dilate((diff > 40).astype(np.uint8), np.ones((3, 3), np.uint8))
        lm = cv2.GaussianBlur(lm.astype(np.float32), (0, 0), 0.8)[..., None]
        cvz = (cvz * (1 - lm) + pic * lm).astype(np.uint8)
    if relabel:   # replace in-picture tag text: [((x0, y0, x1, y1), text, size), ...]
        im = Image.fromarray(cv2.cvtColor(cvz, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        for (bx0, by0, bx1, by1), txt, size in relabel:
            f = font(SANS_M, size)
            tw = d.textlength(txt, font=f); bx1 = max(bx1, int(bx0 + tw + 36))
            d.rounded_rectangle((bx0, by0, bx1, by1), 6, fill=(4, 16, 6), outline=NEON, width=3)
            l, t, r, b = d.textbbox((0, 0), txt, font=f)
            d.text((bx0 + 18 - l, (by0 + by1) / 2 - (t + b) / 2), txt, font=f, fill=(120, 255, 140))
        cvz = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    x0, y0, x1, y1 = crop
    return cvz[y0:y1, x0:x1]

def paste_fit(img, pic, box):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0 - 8, y1 - y0 - 8
    s = min(bw / pic.shape[1], bh / pic.shape[0])
    p = cv2.resize(pic, (int(pic.shape[1] * s), int(pic.shape[0] * s)), interpolation=cv2.INTER_AREA)
    ox = x0 + 4 + (bw - p.shape[1]) // 2; oy = y0 + 4 + (bh - p.shape[0]) // 2
    img[oy:oy + p.shape[0], ox:ox + p.shape[1]] = p

def build(n, header, title, src, crop, panel, strip=None, no_enter=False, raw=None, relabel=None, bright=False):
    global PIC, PANEL
    PIC = PIC0 if strip else (PIC0[0], PIC0[1], PIC0[2], STRIP[3])
    PANEL = PANEL0 if strip else (PANEL0[0], PANEL0[1], PANEL0[2], STRIP[3])
    img = base_frame(no_enter)
    paste_fit(img, scene_picture(n, src, crop, raw, relabel=relabel, bright=bright), PIC)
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
    s = header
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
ACT = {1: "배정", 2: "생애 연표", 3: "분기 탐색", 4: "구제와 결말"}
def act_of(no): return 1 if no <= 6 else 2 if no <= 12 else 3 if no <= 24 else 4
def hdr(no, name): return f"제{act_of(no)}막  {no:02d}/31   {name}"
def ttl(no, name): return f"{ACT[act_of(no)]} | {name}"

# 장면 사전: name(헤더·제목용 장면명), file(파일 이름용), src, raw(합성 전 원본이 따로 있을 때),
# crop, panel[(글, 크기, 색, 아래 간격, 굵게)], strip[(글, 크기, 색)], lines(기계 목소리 대사)
SC = {
 1: dict(name="진입", file="진입", src="01.png", crop=(0, 0, 1672, 941), panel=[]),
 2: dict(name="사건 배정", file="사건배정", src="02.png", crop=(80, 60, 1600, 941),
         panel=[("사건기록", 26, TXT, 0, True)], strip=[("기록 열람", 21, TXT)],
         lines=["사건을 배정하겠습니다."], keep_main=True),
 3: dict(name="생애 구성", file="생애구성", src="03.png", crop=(0, 70, 1672, 941),
         panel=[("채무자", 26, TXT, 0, True)],
         lines=["생애를 구성하겠습니다."], keep_main=True),
 4: dict(name="직업", file="직업", src="04.png", crop=(0, 70, 1672, 941),
         panel=[("직업", 20, DIM, 6, False), ("택배기사(개인사업자)", 24, TXT, 0, True)],
         strip=[("직업 선택", 21, TXT)]),
 5: dict(name="거주·학력", file="거주학력", src="05.png", crop=(0, 70, 1672, 941),
         panel=[("거주지", 20, DIM, 6, False), ("경기 북부", 24, TXT, 16, True),
                ("학력", 20, DIM, 6, False), ("수도권 소재 대학 졸업", 24, TXT, 0, True)],
         strip=[("거주지·학력 선택", 21, TXT)]),
 6: dict(name="가족", file="가족", src="06.png", crop=(0, 70, 1672, 941),
         panel=[("가족관계", 20, DIM, 6, False), ("배우자", 24, TXT, 8, True), ("자녀 2명", 24, TXT, 0, True)],
         strip=[("가족관계 설정", 21, TXT)]),
 7: dict(name="연표 시작", file="연표시작", src="07.png", crop=(0, 70, 1672, 941),
         panel=[("연도별 현금흐름", 24, TXT, 0, True)], strip=[("연도별 현금흐름 열람", 21, TXT)]),
 12: dict(name="연표 멈춤", file="연표멈춤", src="12.png", crop=(380, 90, 1660, 800),
          panel=[("담보권 실행을 위한 경매개시결정", 21, TXT, 12, True), ("채권압류 및 추심명령", 21, TXT, 18, True),
                 ("지급불능", 24, TXT, 6, True), (f"{LAW} 제305조 제1항", 14, DIM, 0, False)]),
 13: dict(name="물음", file="물음", src="13b.png", crop=(350, 60, 1672, 790),
          panel=[], strip=[("질문 선택", 21, TXT)],
          lines=["왜 사건 당사자가 되지?"], keep_main=True),
 14: dict(name="결정적 분기", file="결정적분기", src="14.png", crop=(240, 110, 1660, 800),
          panel=[("결정적 분기", 24, TXT, 0, True)], strip=[("분기 연도 특정", 21, TXT)]),
 16: dict(name="선택 카드", file="선택카드", src="16.png", crop=(240, 110, 1660, 800),
          panel=[("행위 당시의 선택", 24, TXT, 16, True), ("파업 참여", 21, TXT, 4, True),
                 ("정당한 쟁의행위", 19, DIM, 0, False)], strip=[("선택 검토", 21, TXT)]),
 17: dict(name="그 시점으로", file="그시점으로", src="17.png", crop=(240, 110, 1660, 800),
          panel=[("행위 당시의 정보", 23, TXT, 14, True), ("사후적 정보", 23, TXT, 0, True)],
          lines=["그 시점에도 같은 결정을 내리시겠습니까?"], keep_main=True),
 18: dict(name="경로 전개", file="경로전개", src="18.png", crop=(240, 110, 1660, 800),
          panel=[("가정적 경과", 24, TXT, 0, True)]),
 19: dict(name="비교", file="비교", src="19.png", crop=(240, 110, 1660, 800),
          panel=[("현실의 경과", 23, TXT, 14, True), ("가정적 경과", 23, TXT, 0, True)],
          strip=[("분기 연도 특정", 21, TXT)]),
 20: dict(name="되돌아가기", file="되돌아가기", src="20.png", crop=(240, 110, 1660, 800),
          panel=[], strip=[("예   ·   아니오", 21, TXT)],
          lines=["그 경로를 다시 보시겠습니까?"], keep_main=True),
 21: dict(name="다른 선택", file="다른선택", src="21.png", crop=(260, 80, 1672, 941),
          panel=[("주택 매도", 24, TXT, 14, True), ("이사·전학 등 부수적 부담", 20, TXT, 0, False)],
          strip=[("부담 확인", 21, TXT)]),
 22: dict(name="누적 불이익", file="누적불이익", src="22.png", crop=(200, 80, 1672, 941),
          panel=[("소액 손실의 누적", 24, TXT, 0, True)], strip=[("사유 병합", 21, TXT)]),
 23: dict(name="큰 불운", file="큰불운", src="23.png", crop=(200, 80, 1672, 941),
          panel=[("중대한 우발적 사정", 24, TXT, 0, True)], strip=[("인과관계 특정", 21, TXT)]),
 24: dict(name="수렴", file="수렴", src="24.png", crop=(0, 70, 1672, 941),
          panel=[("지급불능으로의 수렴", 24, TXT, 0, True)]),
 25: dict(name="책상 복귀", file="책상복귀", src="25.png", crop=(0, 70, 1672, 941),
          panel=[("사건기록", 26, TXT, 0, True)], strip=[("기록 열람", 21, TXT)]),
 26: dict(name="법률대리인", file="법률대리인", src="26.png", crop=(180, 100, 1500, 941), panel=[],
          lines=["해당 시점에 법률대리인이 존재했습니다.", "누구지?", "귀하입니다."]),
 29: dict(name="파산으로", file="파산으로", src="29.png", crop=(0, 80, 1672, 941),
          panel=[("파산신청서", 26, TXT, 0, True)]),
 30: dict(name="사건 종결", file="사건종결", src="30.png", crop=(0, 70, 1672, 941), panel=[],
          lines=["사건 처리가 완료되었습니다."]),
 31: dict(name="결말", file="결말", src="31.png", crop=(0, 80, 1672, 941), panel=[],
          lines=["생애는 당신 손을 떠났습니다. 당신은 한참 후에 다시 재판을 받게 됩니다."]),
 15: dict(name="분기점", file="분기점", src="15.png", crop=(255, 115, 1640, 785),
          panel=[("소액 손실의 누적", 23, TXT, 12, True), ("경미한 판단 착오의 누적", 23, TXT, 12, True),
                 ("중대한 우발적 사정", 23, TXT, 18, True), ("각 사유는 서로 경합할 수 있다.", 17, DIM, 0, False)],
          strip=[("사유 선택", 21, TXT)],
          relabel=[((1264, 256, 1589, 325), "소액 손실의 누적", 30),
                   ((1264, 451, 1556, 520), "경미한 판단 착오의 누적", 26),
                   ((1264, 646, 1414, 715), "중대한 우발적 사정", 30)]),
 27: dict(name="회생 시도", file="회생시도", src="27.png", crop=(200, 150, 1500, 800),
          panel=[("변제계획", 26, TXT, 12, True), ("수치 분석", 22, TXT, 0, False)],
          strip=[("수치 조정", 21, TXT)]),
}

BRIGHT = {2, 27, 29, 30, 31}   # 대장님 2026-12-13: 어두운 화풍5 그림은 밝게

def dialogue(main, line, i, total):
    im = main.convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    box = (425, 520, 1572, 702)
    d.rectangle(box, fill=(4, 14, 4, 248)); frame(d, box, w=3)
    im = Image.alpha_composite(im, ov).convert("RGB"); d = ImageDraw.Draw(im)
    f = font(SANS, 27)
    y = box[1] + 34
    for ln in wrap(d, line, f, box[2] - box[0] - 80):
        d.text((box[0] + 40, y), ln, font=f, fill=TXT); y += 42
    fs = font(SANS, 18); s = f"{i + 1} / {total}"
    d.text((box[2] - 30 - d.textlength(s, font=fs), box[1] + 12), s, font=fs, fill=DIM)
    return im

def make(no):
    c = SC[no]
    im = build(no, hdr(no, c["name"]), ttl(no, c["name"]), c["src"], c["crop"], c["panel"],
               c.get("strip"), no_enter=no >= 29, raw=c.get("raw"), relabel=c.get("relabel"), bright=no in BRIGHT)
    outs = []
    lines = c.get("lines")
    if not lines or c.get("keep_main"):
        p = OUT + f"{no:02d}_{c['file']}_코드비전.png"; im.save(p); outs.append(p)
    for i, ln in enumerate(lines or []):
        p = OUT + f"{no:02d}_{c['file']}_대사{i + 1}_코드비전.png"
        dialogue(im, ln, i, len(lines)).save(p); outs.append(p)
    return outs

if __name__ == "__main__":
    which = [int(a) for a in sys.argv[1:]] or sorted(SC)
    for no in which:
        for p in make(no): print("ok", p)
