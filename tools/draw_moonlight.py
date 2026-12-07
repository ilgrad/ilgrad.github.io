"""Draw assets/moonlight.svg, the night landscape in the footer corner.

Two snow peaks under a low moon, mist at their feet and dark foothills in
front. The peaks are flat lit and shaded planes, as Roerich painted mountains;
the moon and its glow carry the picture by contrast with the dark, as Kuindzhi
painted light. Neither copies a painting. The sky is left unpainted: the
footer's navy shows through. The output is deterministic.

Run from the repository root:
    uv run --no-project python tools/draw_moonlight.py
"""

import math
import random
from itertools import pairwise
from pathlib import Path

W, H = 600, 340
OUT = Path(__file__).resolve().parent.parent / "assets" / "moonlight.svg"

Point = tuple[float, float]
Stop = tuple[float, str, float]

MOON: Point = (170, 92)
PEAK_A: Point = (430, 70)
COL: Point = (506, 150)
PEAK_B: Point = (560, 112)
FOOT = 300  # below the foothills' crest, so the peaks' lower edges stay hidden
LEFT_RIDGE: list[Point] = [
    (236, 310),
    (268, 262),
    (300, 230),
    (330, 196),
    (356, 160),
    (370, 142),
    (384, 128),
    (394, 126),
    (410, 90),
]
SKYLINE: list[Point] = [
    *LEFT_RIDGE, PEAK_A, (452, 94), (474, 118), (492, 138), COL,
    (522, 138), (540, 122), PEAK_B, (576, 124), (600, 134),
]  # fmt: skip
# Each arête runs from a summit down and to the left; the face right of it is in shadow.
ARETE_A: list[Point] = [PEAK_A, (420, 130), (404, 200), (394, FOOT)]
ARETE_B: list[Point] = [PEAK_B, (552, 160), (544, 214), (538, FOOT)]
VALLEY: list[Point] = [COL, (512, 210), (516, FOOT)]
FOOTHILLS: list[Point] = [
    (200, H), (250, 296), (300, 270), (350, 262), (400, 268), (450, 256), (500, 264),
    (550, 252), (600, 258),
]  # fmt: skip


def n(v: float) -> str:
    return f"{v:.1f}".removesuffix(".0")


def pts(points: list[Point]) -> str:
    return " ".join(f"{n(x)},{n(y)}" for x, y in points)


def rough(rng: random.Random, points: list[Point], amount: float) -> list[Point]:
    """Make each segment jagged. The given points stay in the result unchanged."""
    for _ in range(3):
        out = [points[0]]
        for (x0, y0), (x1, y1) in pairwise(points):
            k = rng.uniform(-amount, amount)  # offset as a share of the segment length
            out += [
                ((x0 + x1) / 2 - k * (y1 - y0), (y0 + y1) / 2 + k * (x1 - x0)),
                (x1, y1),
            ]
        points = out
    return points


def stops(items: list[Stop]) -> str:
    return "".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in items
    )


def vertical(gid: str, items: list[Stop], y1: float, y2: float) -> str:
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
        f'x1="0" y1="{n(y1)}" x2="0" y2="{n(y2)}">{stops(items)}</linearGradient>'
    )


def glow(gid: str, items: list[Stop]) -> str:
    return f'<radialGradient id="{gid}">{stops(items)}</radialGradient>'


def height_at(line: list[Point], x: float) -> float:
    for (x0, y0), (x1, y1) in pairwise(line):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return H


def gullies(
    rng: random.Random, sky: list[Point], starts: list[tuple[int, int]], lean: float
) -> str:
    """Short strokes down a face, parallel to its arête."""
    return "".join(
        f"M{x},{n(height_at(sky, x) + rng.uniform(5, 12))} l{n(-lean * dy)},{dy}"
        for x, dy in starts
    )


def main() -> None:
    rng = random.Random(1897)
    sky = rough(rng, SKYLINE, 0.08)
    at = {p: i for i, p in enumerate(sky)}
    arete_a = rough(rng, ARETE_A, 0.07)
    arete_b = rough(rng, ARETE_B, 0.07)
    valley = rough(rng, VALLEY, 0.05)
    hills = rough(rng, FOOTHILLS, 0.05)

    massif = [*sky, (W, H), (sky[0][0], H)]
    shade_a = sky[at[PEAK_A] : at[COL] + 1] + valley[1:] + arete_a[:0:-1]
    shade_b = [*sky[at[PEAK_B] :], (W, FOOT), *arete_b[:0:-1]]
    far_b = [*sky[at[COL] :], (W, FOOT), valley[-1], *valley[-2:0:-1]]

    stars: list[str] = []
    for _ in range(500):
        x, y = rng.uniform(60, 590), rng.uniform(14, 140)
        near = ((x - 400) / 260) ** 2 + ((y - 110) / 110) ** 2 < 1
        if near and math.dist((x, y), MOON) > 60 and y < height_at(sky, x) - 16:
            r, a = rng.uniform(0.7, 1.3), rng.uniform(0.35, 0.8)
            stars.append(
                f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill-opacity="{a:.2f}"/>'
            )
        if len(stars) == 9:
            break

    # Warm at the summits, as in an afterglow; cool lower down.
    lit: list[Stop] = [
        (0, "#ffe3cf", 1),
        (0.22, "#f6d6e4", 1),
        (0.5, "#c4bdea", 1),
        (0.8, "#9592d2", 1),
        (1, "#7d7fc2", 1),
    ]
    defs = [
        glow(
            "sky-glow",
            [(0, "#8a82c6", 0.34), (0.6, "#6e70ac", 0.12), (1, "#6e70ac", 0)],
        ),
        glow("halo", [(0, "#fff3d6", 0.5), (0.35, "#f6dcc0", 0.18), (1, "#f6dcc0", 0)]),
        glow("mist", [(0, "#fff8ee", 0.34), (0.5, "#e9e4fb", 0.14), (1, "#e9e4fb", 0)]),
        vertical("lit", lit, PEAK_A[1], FOOT),
        vertical(
            "shade",
            [(0, "#6a62b8", 1), (0.45, "#4a539c", 1), (1, "#353f82", 1)],
            PEAK_A[1],
            FOOT,
        ),
        vertical("hills", [(0, "#34407e", 1), (1, "#262b52", 1)], 250, H),
    ]
    mx, my = MOON
    lit_gullies = gullies(rng, sky, [(352, 40), (372, 64), (392, 52)], 0.16)
    shade_gullies = gullies(rng, sky, [(448, 70), (466, 86), (484, 60), (580, 56)], 0.2)
    rim_a = pts(sky[at[LEFT_RIDGE[1]] : at[PEAK_A] + 1])
    rim_b = pts(sky[at[COL] : at[PEAK_B] + 1])
    front = "M100,340 C170,326 220,318 300,322 S440,334 520,318 S580,310 600,310 V340 Z"
    rim = 'fill="none" stroke="#fffaf0"'
    body = [
        '<ellipse cx="250" cy="118" rx="230" ry="110" fill="url(#sky-glow)"/>',
        f'<g fill="#fff8ee">{"".join(stars)}</g>',
        f'<circle cx="{mx}" cy="{my}" r="64" fill="url(#halo)"/>',
        f'<circle cx="{mx}" cy="{my}" r="14" fill="#fff7e2"/>',
        f'<polygon points="{pts(massif)}" fill="url(#lit)"/>',
        f'<path d="{lit_gullies}" fill="none" stroke="#8c88cc" stroke-opacity=".5" stroke-width="1.2"/>',
        f'<polygon points="{pts(shade_a)}" fill="url(#shade)"/>',
        f'<polygon points="{pts(shade_b)}" fill="url(#shade)"/>',
        f'<path d="{shade_gullies}" fill="none" stroke="#7e89d2" stroke-opacity=".45" stroke-width="1.1"/>',
        f'<polygon points="{pts(far_b)}" fill="#6e70ac" fill-opacity=".2"/>',
        f'<polyline points="{rim_a}" {rim} stroke-opacity=".7" stroke-width="1.3"/>',
        f'<polyline points="{rim_b}" {rim} stroke-opacity=".45" stroke-width="1.2"/>',
        '<ellipse cx="420" cy="254" rx="240" ry="26" fill="url(#mist)"/>',
        f'<polygon points="{pts([*hills, (W, H)])}" fill="url(#hills)"/>',
        f'<polyline points="{pts(hills)}" fill="none" stroke="#fff8ee" stroke-opacity=".18"/>',
        f'<path d="{front}" fill="#1c2045"/>',
    ]
    OUT.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f"<defs>\n{chr(10).join(defs)}\n</defs>\n{chr(10).join(body)}\n</svg>\n"
    )


if __name__ == "__main__":
    main()
