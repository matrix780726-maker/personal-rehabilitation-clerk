"""Matrix code-vision effects for 개인회생게임2 S1-S9."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

GLYPHS = list("ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜ0123456789")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def rain_layer(w, h, cell=16, density=0.55, seed=1):
    """RGBA layer of falling green glyph columns with fading tails."""
    rng = np.random.default_rng(seed)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONT, cell - 2, index=1)
    rows = h // cell + 1
    for cx in range(0, w, cell):
        if rng.random() > density:
            continue
        for _ in range(rng.integers(1, 3)):
            head = rng.integers(0, rows + 8)
            tail = rng.integers(6, 22)
            for k in range(tail):
                r = head - k
                if 0 <= r < rows:
                    fade = 1 - k / tail
                    g = int(120 + 135 * fade)
                    a = int(40 + 200 * fade ** 1.5)
                    col = (190, 255, 190, 255) if k == 0 else (20, g, 40, a)
                    d.text((cx, r * cell), GLYPHS[rng.integers(len(GLYPHS))], font=f, fill=col)
    return lay

def code_board(img_bgr, box, alpha=0.55, cell=16, seed=1, tint=True):
    """Fill a rectangular board with dark green + code rain (under any text drawn later)."""
    x0, y0, x1, y1 = box
    roi = img_bgr[y0:y1, x0:x1].astype(np.float32)
    if tint:
        base = np.zeros_like(roi); base[..., 1] = 18; base[..., 0] = 6
        roi = roi * 0.25 + base * 0.75
    lay = np.array(rain_layer(x1 - x0, y1 - y0, cell, seed=seed))
    a = lay[..., 3:4].astype(np.float32) / 255 * alpha
    roi = roi * (1 - a) + lay[..., :3][..., ::-1].astype(np.float32) * a
    out = img_bgr.copy(); out[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)
    return out

def code_vision(img_bgr, keep_mask=None, alpha=0.6, seed=3):
    """Whole frame in green code vision; pixels in keep_mask keep their colour."""
    h, w = img_bgr.shape[:2]
    L = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = np.zeros_like(img_bgr, np.float32)
    base = 150 * L ** 1.6                       # dark, like the 08-11 code-vision frames
    e = cv2.Canny(cv2.bilateralFilter((L * 255).astype(np.uint8), 9, 40, 9), 60, 150).astype(np.float32) / 255
    glow = cv2.GaussianBlur(e, (0, 0), 2.2) * 2.2 + e
    g[..., 1] = base + 230 * np.clip(glow, 0, 1)
    g[..., 2] = 0.18 * base + 120 * np.clip(e, 0, 1)
    g[..., 0] = 0.10 * base + 60 * np.clip(e, 0, 1)
    lay = np.array(rain_layer(w, h, 14, density=0.5, seed=seed))
    a = lay[..., 3:4].astype(np.float32) / 255 * alpha
    g = g * (1 - a) + lay[..., :3][..., ::-1].astype(np.float32) * a
    if keep_mask is not None:
        m = cv2.GaussianBlur(keep_mask.astype(np.float32), (0, 0), 1.5)[..., None]
        g = g * (1 - m) + img_bgr.astype(np.float32) * m
    return np.clip(g, 0, 255).astype(np.uint8)
