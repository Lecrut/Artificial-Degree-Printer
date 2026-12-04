"""Animated GIF: how the project hypergraph works (vertices, hyperedges I/R/N, change propagation)."""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
S = 2                      # supersampling
W, H = 1600, 660
F = "C:/Windows/Fonts/"

def font(name, size):
    return ImageFont.truetype(F + name, size * S)

DARK = (27, 35, 51)
MUTED = (82, 97, 122)
TEAL = (14, 124, 134)
ORANGE = (217, 138, 28)
SLATE = (84, 96, 170)
RED = (200, 55, 45)
WHITE = (255, 255, 255)

# vertex: label, kind, centre (final px)
V = {
    "test":  ("test_model.py", "test",   (190, 330)),
    "model": ("model.py",      "kod",    (500, 180)),
    "run":   ("run.py",        "kod",    (790, 330)),
    "csv":   ("results.csv",   "wyniki", (1100, 180)),
    "ch":    ("Rozdział 4",    "tekst",  (1410, 330)),
}
VW, VH = 230, 78
EDGES = [  # name, members, colour, padding, label, label anchor
    ("I", ["test", "model", "run"], TEAL,   34, "I · moduł",     (190, 230)),
    ("R", ["model", "run", "csv"],  ORANGE, 58, "R · przebieg",  (800, 84)),
    ("N", ["csv", "ch"],            SLATE,  34, "N · rozdział",  (1410, 225)),
]
CAPTIONS = [
    ("Wierzchołki = artefakty projektu", "moduły, testy, plik wyników i rozdziały pracy"),
    ("Hiperkrawędź I łączy naraz 3 wierzchołki", "moduł model.py, jego test i moduł, który go używa"),
    ("Hiperkrawędź R: przebieg eksperymentu", "run.py uruchamia model.py i zapisuje results.csv"),
    ("Hiperkrawędź N: rozdział i to, co cytuje", "liczby w rozdziale 4 to wskaźniki do results.csv"),
    ("Zmiana w model.py…", "np. poprawka po uwadze promotora"),
    ("…sama struktura mówi, co unieważnić", "test → ponownie, wyniki → nieaktualne, rozdział → do odświeżenia"),
]
STALE_TAG = {"test": "ponów test", "csv": "nieaktualne", "ch": "odśwież"}


def rect_of(key):
    x, y = V[key][2]
    return (x - VW / 2, y - VH / 2, x + VW / 2, y + VH / 2)


def hull(points):
    pts = sorted(set(points))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def edge_polygon(members, pad):
    pts = []
    for k in members:
        x0, y0, x1, y1 = rect_of(k)
        for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            for a in range(0, 360, 6):
                r = math.radians(a)
                pts.append((round((cx + pad * math.cos(r)) * S, 1), round((cy + pad * math.sin(r)) * S, 1)))
    return hull(pts)


def text_c(d, xy, s, f, fill):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, anchor="mm")


def frame(step):
    img = Image.new("RGBA", (W * S, H * S), WHITE + (255,))
    shown = EDGES[:max(0, min(step, 3))]
    # hyperedges: translucent fill, then outlines
    for name, members, col, pad, *_ in shown:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(edge_polygon(members, pad), fill=col + (38,))
        img = Image.alpha_composite(img, layer)
    d = ImageDraw.Draw(img)
    for name, members, col, pad, *_ in shown:
        poly = edge_polygon(members, pad)
        d.line(poly + [poly[0]], fill=col + (255,), width=3 * S, joint="curve")
    for name, members, col, pad, label, (lx, ly) in shown:
        fl = font("calibrib.ttf", 22)
        tw = d.textlength(label, font=fl) / S
        d.rounded_rectangle(((lx - tw / 2 - 12) * S, (ly - 16) * S, (lx + tw / 2 + 12) * S, (ly + 16) * S),
                            radius=16 * S, fill=col + (255,))
        text_c(d, (lx, ly), label, fl, WHITE)
    # vertices
    changed = step >= 4
    stale = step >= 5
    for key, (label, kind, _) in V.items():
        x0, y0, x1, y1 = rect_of(key)
        hot = (changed and key == "model") or (stale and key in STALE_TAG)
        border = RED if hot else DARK
        fill = (252, 232, 229) if hot else WHITE
        d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=14 * S, fill=fill,
                            outline=border, width=(4 if hot else 2) * S)
        cx = (x0 + x1) / 2
        text_c(d, (cx, y0 + 30), label, font("calibrib.ttf", 26), DARK)
        text_c(d, (cx, y0 + 56), kind, font("calibri.ttf", 19), MUTED)
        if stale and key in STALE_TAG:
            tag = STALE_TAG[key]
            ft = font("calibrib.ttf", 19)
            tw = d.textlength(tag, font=ft) / S
            ty = y1 + 4 if key != "csv" else y0 - 4
            d.rounded_rectangle(((cx - tw / 2 - 10) * S, (ty - 14) * S, (cx + tw / 2 + 10) * S, (ty + 14) * S),
                                radius=14 * S, fill=RED)
            text_c(d, (cx, ty), tag, ft, WHITE)
    if changed:
        x0, y0, x1, y1 = rect_of("model")
        d.ellipse(((x1 - 18) * S, (y0 - 18) * S, (x1 + 18) * S, (y0 + 18) * S), fill=RED)
        text_c(d, (x1, y0 - 1), "!", font("calibrib.ttf", 26), WHITE)
    # caption + progress dots
    head, sub = CAPTIONS[step]
    text_c(d, (W / 2, 520), head, font("calibrib.ttf", 34), RED if step >= 4 else DARK)
    text_c(d, (W / 2, 565), sub, font("calibri.ttf", 26), MUTED)
    for i in range(len(CAPTIONS)):
        cx = W / 2 + (i - (len(CAPTIONS) - 1) / 2) * 26
        d.ellipse(((cx - 6) * S, (622 - 6) * S, (cx + 6) * S, (622 + 6) * S),
                  fill=(DARK if i == step else (205, 211, 220)))
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


# first frame shown in static views (PDF, thumbnails) = the full structure
order = [3, 0, 1, 2, 3, 4, 5]
durations = [2600, 2200, 2600, 2600, 2600, 2000, 4500]
frames = [frame(s).quantize(colors=255, method=Image.Quantize.MEDIANCUT) for s in order]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=False)
for s in range(6):
    frame(s).save(OUT.replace(".gif", f"_f{s}.png"))
print("ok")
