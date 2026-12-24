import base64
import io
import math
import secrets
from dataclasses import dataclass
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter

SLIDER_WIDTH = 320
SLIDER_HEIGHT = 160
PUZZLE_SIZE = 56
SLIDER_MIN_X = 80
SLIDER_MAX_X = SLIDER_WIDTH - PUZZLE_SIZE - 16  # 248
SLIDER_MIN_Y = 16
SLIDER_MAX_Y = SLIDER_HEIGHT - PUZZLE_SIZE - 16  # 88
DECOY_COUNT = 2


@dataclass(frozen=True)
class SliderPuzzleResult:
    background_image: str
    puzzle_image: str
    width: int
    height: int
    puzzle_size: int
    x: int
    y: int


@dataclass(frozen=True)
class JigsawTabs:
    top: int
    right: int
    bottom: int
    left: int


THEMES = [
    # 0: Aurora Indigo & Teal
    {
        "top_left": (22, 38, 86),
        "top_right": (62, 46, 132),
        "bottom_left": (19, 118, 146),
        "bottom_right": (94, 64, 162),
        "accent1": (72, 229, 204),
        "accent2": (164, 118, 255),
        "accent3": (255, 186, 120),
        "mountain1": (26, 64, 108),
        "mountain2": (18, 46, 84),
        "mountain3": (13, 32, 62),
    },
    # 1: Sunset Coral & Amber
    {
        "top_left": (58, 38, 96),
        "top_right": (184, 76, 108),
        "bottom_left": (244, 146, 96),
        "bottom_right": (250, 196, 114),
        "accent1": (255, 230, 158),
        "accent2": (255, 128, 148),
        "accent3": (142, 98, 204),
        "mountain1": (132, 62, 98),
        "mountain2": (88, 42, 84),
        "mountain3": (52, 28, 66),
    },
    # 2: Emerald Forest & Mint
    {
        "top_left": (16, 82, 92),
        "top_right": (34, 148, 132),
        "bottom_left": (72, 192, 152),
        "bottom_right": (154, 222, 168),
        "accent1": (212, 250, 188),
        "accent2": (66, 216, 206),
        "accent3": (248, 212, 124),
        "mountain1": (24, 112, 104),
        "mountain2": (16, 84, 82),
        "mountain3": (11, 58, 62),
    },
    # 3: Ocean Sky & Cobalt
    {
        "top_left": (26, 104, 196),
        "top_right": (58, 172, 228),
        "bottom_left": (126, 214, 242),
        "bottom_right": (64, 132, 218),
        "accent1": (255, 246, 206),
        "accent2": (116, 236, 255),
        "accent3": (255, 174, 142),
        "mountain1": (34, 98, 162),
        "mountain2": (24, 72, 132),
        "mountain3": (16, 50, 98),
    },
    # 4: Prism Violet & Rose
    {
        "top_left": (74, 44, 146),
        "top_right": (194, 72, 146),
        "bottom_left": (58, 128, 214),
        "bottom_right": (244, 156, 126),
        "accent1": (255, 214, 156),
        "accent2": (134, 224, 255),
        "accent3": (255, 132, 192),
        "mountain1": (84, 52, 128),
        "mountain2": (56, 38, 102),
        "mountain3": (36, 26, 74),
    },
]


def _rand_int(low: int, high_inclusive: int) -> int:
    return low + secrets.randbelow(high_inclusive - low + 1)


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = _clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _smin(a: float, b: float, k: float) -> float:
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def _random_tabs() -> JigsawTabs:
    top = 1 if secrets.randbelow(2) == 0 else -1
    right = 1 if secrets.randbelow(2) == 0 else -1
    pool = (0, 0, 1, -1)
    bottom = pool[secrets.randbelow(4)]
    left = pool[secrets.randbelow(4)]
    if top == right and bottom != -top and left != -top:
        right = -right
    return JigsawTabs(top=top, right=right, bottom=bottom, left=left)


def _jigsaw_sdf(dx: float, dy: float, tabs: JigsawTabs) -> float:
    body_half = 16.0
    corner_radius = 3.2
    tab_radius = 6.0
    tab_center_offset = 1.6
    smooth_k = 1.8

    bx = abs(dx) - (body_half - corner_radius)
    by = abs(dy) - (body_half - corner_radius)
    d = (
        math.hypot(max(bx, 0.0), max(by, 0.0))
        + min(max(bx, by), 0.0)
        - corner_radius
    )

    def apply_tab(cx: float, cy: float, sign: int) -> None:
        nonlocal d
        if sign == 0:
            return
        cd = math.hypot(dx - cx, dy - cy) - tab_radius
        if sign == 1:
            d = _smin(d, cd, smooth_k)
        else:
            d = -_smin(-d, cd, smooth_k)

    apply_tab(0.0, -(body_half + tabs.top * tab_center_offset), tabs.top)
    apply_tab(body_half + tabs.right * tab_center_offset, 0.0, tabs.right)
    apply_tab(0.0, body_half + tabs.bottom * tab_center_offset, tabs.bottom)
    apply_tab(-(body_half + tabs.left * tab_center_offset), 0.0, tabs.left)
    return d


def _generate_procedural_background(width: int, height: int) -> Image.Image:
    theme = THEMES[secrets.randbelow(len(THEMES))]

    # 1. Fast bilinear gradient via 2x2 image upscaled with BILINEAR
    tiny = Image.new("RGB", (2, 2))
    tiny.putdata(
        [
            theme["top_left"],
            theme["top_right"],
            theme["bottom_left"],
            theme["bottom_right"],
        ]
    )
    base = tiny.resize((width, height), Image.Resampling.BILINEAR).convert("RGBA")

    phase1 = _rand_int(0, 628) / 100.0
    phase2 = _rand_int(0, 628) / 100.0
    phase3 = _rand_int(0, 628) / 100.0
    ribbon_amp = _rand_int(14, 28)
    ribbon_y = _rand_int(32, 76)
    sun_x = _rand_int(48, width - 48)
    sun_y = _rand_int(24, 80)
    sun_r = _rand_int(18, 32)

    # 2. Glowing aurora ribbon + sun halo (soft blurred overlay)
    glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    a1 = theme["accent1"]
    ribbon_pts = []
    for x in range(0, width + 1, 8):
        tx = x / (width - 1)
        y = (
            ribbon_y
            + math.sin(tx * math.pi * 2.4 + phase1) * ribbon_amp
            + math.cos(tx * math.pi * 4.2 + phase2) * 5.0
        )
        ribbon_pts.append((x, y))
    glow_draw.line(ribbon_pts, fill=(*a1, 120), width=22, joint="curve")
    glow_draw.ellipse(
        (sun_x - sun_r * 1.9, sun_y - sun_r * 1.9, sun_x + sun_r * 1.9, sun_y + sun_r * 1.9),
        fill=(*a1, 95),
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=9))
    base = Image.alpha_composite(base, glow_layer)

    # 3. Crisp sun core + diagonal geometric bands
    mid_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mid_draw = ImageDraw.Draw(mid_layer)
    mid_draw.ellipse(
        (sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r),
        fill=(255, 250, 232, 210),
    )
    for i in range(4):
        c = theme["accent1"] if i % 2 == 0 else theme["accent2"]
        alpha = _rand_int(22, 42)
        x0 = -60 + i * 90 + _rand_int(-20, 20)
        bw = _rand_int(18, 34)
        mid_draw.polygon(
            [(x0, 0), (x0 + bw, 0), (x0 + bw + 95, height), (x0 + 95, height)],
            fill=(*c, alpha),
        )
    base = Image.alpha_composite(base, mid_layer)

    # 4. Layered parallax hills / waves
    hill_specs = [
        (0.62, 2.1, phase1, 16.0, 5.0, phase2, 6.0, theme["mountain1"], 220),
        (0.74, 2.8, phase2 + 1.2, 13.0, 6.2, phase3, 4.0, theme["mountain2"], 235),
        (0.85, 3.5, phase3, 9.0, 7.5, phase1, 3.0, theme["mountain3"], 246),
    ]
    for base_ratio, f1, p1, amp1, f2, p2, amp2, color, alpha in hill_specs:
        hill_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        hill_draw = ImageDraw.Draw(hill_layer)
        pts = [(0, height)]
        for x in range(0, width + 1, 4):
            tx = x / (width - 1)
            y = (
                height * base_ratio
                + math.sin(tx * math.pi * f1 + p1) * amp1
                + math.cos(tx * math.pi * f2 + p2) * amp2
            )
            pts.append((x, y))
        pts.append((width, height))
        hill_draw.polygon(pts, fill=(*color, alpha))
        base = Image.alpha_composite(base, hill_layer)

    # 5. Bokeh circles, rings & starlight dots for rich visual alignment landmarks
    accent_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    accent_draw = ImageDraw.Draw(accent_layer)
    accents = (theme["accent1"], theme["accent2"], theme["accent3"])
    for i in range(7):
        cx = _rand_int(16, width - 16)
        cy = _rand_int(14, height - 14)
        r = _rand_int(14, 40)
        color = accents[i % 3]
        alpha = _rand_int(38, 72)
        bbox = (cx - r, cy - r, cx + r, cy + r)
        if i % 2 == 0:
            accent_draw.ellipse(bbox, outline=(*color, min(255, int(alpha * 1.6))), width=3)
        else:
            accent_draw.ellipse(bbox, fill=(*color, alpha))

    for i in range(28):
        sx = _rand_int(8, width - 8)
        sy = _rand_int(8, int(height * 0.7))
        sr = 2 if i % 3 == 0 else 1
        accent_draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 255, 255, 175))

    base = Image.alpha_composite(base, accent_layer)
    return base.convert("RGB")


def _blend_rgb(
    base_rgb: tuple[int, int, int], overlay_rgb: tuple[int, int, int], alpha: float
) -> tuple[int, int, int]:
    a = _clamp(alpha, 0.0, 1.0)
    if a <= 0.0:
        return base_rgb
    inv = 1.0 - a
    return (
        round(base_rgb[0] * inv + overlay_rgb[0] * a),
        round(base_rgb[1] * inv + overlay_rgb[1] * a),
        round(base_rgb[2] * inv + overlay_rgb[2] * a),
    )


def _random_distinct_tabs(exclude: JigsawTabs) -> JigsawTabs:
    for _ in range(20):
        candidate = _random_tabs()
        if candidate != exclude:
            return candidate
    return JigsawTabs(
        top=-exclude.top,
        right=-exclude.right,
        bottom=exclude.bottom,
        left=exclude.left,
    )


def _pick_decoy_positions(
    width: int,
    height: int,
    puzzle_size: int,
    target_x: int,
    target_y: int,
    count: int,
) -> list[tuple[int, int]]:
    min_x = 16
    max_x = max(min_x, width - puzzle_size - 16)
    min_y = SLIDER_MIN_Y
    max_y = max(min_y, height - puzzle_size - 16)
    min_center_dist = puzzle_size + 6
    occupied = [(target_x, target_y)]
    decoys: list[tuple[int, int]] = []

    def is_free(cx: int, cy: int) -> bool:
        return all(math.hypot(cx - ox, cy - oy) >= min_center_dist for ox, oy in occupied)

    for idx in range(count):
        placed = None
        if idx == 0:
            band_min_y = max(min_y, target_y - 14)
            band_max_y = min(max_y, target_y + 14)
            for _ in range(40):
                cx = _rand_int(min_x, max_x)
                cy = _rand_int(band_min_y, band_max_y)
                if is_free(cx, cy):
                    placed = (cx, cy)
                    break
        if placed is None:
            for _ in range(80):
                cx = _rand_int(min_x, max_x)
                cy = _rand_int(min_y, max_y)
                if is_free(cx, cy):
                    placed = (cx, cy)
                    break
        if placed is not None:
            occupied.append(placed)
            decoys.append(placed)

    return decoys


def _carve_recessed_slot(
    bg_px, puzzle_size: int, slot_x: int, slot_y: int, tabs: JigsawTabs
) -> None:
    half = puzzle_size / 2.0
    for ly in range(puzzle_size):
        by = slot_y + ly
        dy = ly - half
        for lx in range(puzzle_size):
            bx = slot_x + lx
            dx = lx - half
            d = _jigsaw_sdf(dx, dy, tabs)
            coverage = _clamp(0.5 - d, 0.0, 1.0)
            if coverage <= 0.0:
                continue

            sr, sg, sb = bg_px[bx, by]
            d_inner_shadow = _jigsaw_sdf(dx - 2.0, dy - 2.0, tabs)
            inner_shadow = (
                _clamp((d_inner_shadow + 0.5) / 2.2, 0.0, 1.0) * 0.45
                if (d < 0.0 and d_inner_shadow > -0.5)
                else 0.0
            )
            slot_darken = 0.56 + inner_shadow * 0.34
            cur = _blend_rgb((sr, sg, sb), (12, 18, 32), coverage * slot_darken)

            border_band = 1.0 - _smoothstep(0.0, 1.35, abs(d + 0.35))
            if border_band > 0.0:
                cur = _blend_rgb(cur, (255, 255, 255), border_band * 0.55)
            bg_px[bx, by] = cur


def generate_slider_captcha_images(
    custom_background: Optional[Image.Image] = None,
) -> SliderPuzzleResult:
    if custom_background is not None:
        base_img = custom_background.convert("RGB")
        width, height = base_img.size
    else:
        width, height = SLIDER_WIDTH, SLIDER_HEIGHT
        base_img = _generate_procedural_background(width, height)

    puzzle_size = PUZZLE_SIZE
    max_x = max(SLIDER_MIN_X, width - puzzle_size - 16)
    max_y = max(SLIDER_MIN_Y, height - puzzle_size - 16)
    target_x = _rand_int(SLIDER_MIN_X, max_x)
    target_y = _rand_int(SLIDER_MIN_Y, max_y)
    tabs = _random_tabs()
    half = puzzle_size / 2.0

    bg_img = base_img.copy()
    puzzle_img = Image.new("RGBA", (puzzle_size, puzzle_size), (0, 0, 0, 0))

    base_px = base_img.load()
    bg_px = bg_img.load()
    puzzle_px = puzzle_img.load()

    # 1. Carve real target slot + 2 decoy slots with distinct jigsaw silhouettes
    _carve_recessed_slot(bg_px, puzzle_size, target_x, target_y, tabs)
    for decoy_x, decoy_y in _pick_decoy_positions(
        width, height, puzzle_size, target_x, target_y, DECOY_COUNT
    ):
        _carve_recessed_slot(
            bg_px, puzzle_size, decoy_x, decoy_y, _random_distinct_tabs(tabs)
        )

    # 2. Render jigsaw puzzle piece with white bevel stroke + soft drop shadow
    for ly in range(puzzle_size):
        by = target_y + ly
        dy = ly - half
        for lx in range(puzzle_size):
            bx = target_x + lx
            dx = lx - half

            d = _jigsaw_sdf(dx, dy, tabs)
            coverage = _clamp(0.5 - d, 0.0, 1.0)
            sr, sg, sb = base_px[bx, by]

            d_shadow = _jigsaw_sdf(dx - 1.2, dy - 1.8, tabs)
            shadow_alpha = 0.0
            if -0.5 < d_shadow < 3.6:
                s_norm = _clamp(1.0 - max(d_shadow, 0.0) / 3.6, 0.0, 1.0)
                shadow_alpha = s_norm * s_norm * 0.46

            if coverage > 0.0:
                pr = int(_clamp(round(sr * 1.07 + 8), 0, 255))
                pg = int(_clamp(round(sg * 1.07 + 8), 0, 255))
                pb = int(_clamp(round(sb * 1.07 + 8), 0, 255))

                if d > -2.0:
                    stroke_strength = _smoothstep(-2.0, -0.3, d)
                    light_bias = 0.92 if (dx + dy < 0.0) else 0.72
                    stroke_alpha = stroke_strength * light_bias
                    pr = round(_lerp(pr, 255.0, stroke_alpha))
                    pg = round(_lerp(pg, 255.0, stroke_alpha))
                    pb = round(_lerp(pb, 255.0, stroke_alpha))

                out_alpha = coverage + shadow_alpha * (1.0 - coverage)
                if out_alpha > 0.0:
                    inv_cov = 1.0 - coverage
                    r = round((pr * coverage + 10.0 * shadow_alpha * inv_cov) / out_alpha)
                    g = round((pg * coverage + 16.0 * shadow_alpha * inv_cov) / out_alpha)
                    b = round((pb * coverage + 30.0 * shadow_alpha * inv_cov) / out_alpha)
                    a = round(_clamp(out_alpha, 0.0, 1.0) * 255)
                    puzzle_px[lx, ly] = (r, g, b, a)
            elif shadow_alpha > 0.0:
                puzzle_px[lx, ly] = (10, 16, 30, round(shadow_alpha * 255))

    bg_buf = io.BytesIO()
    bg_img.save(bg_buf, format="PNG", optimize=False)
    bg_b64 = base64.b64encode(bg_buf.getvalue()).decode("utf-8")

    puzzle_buf = io.BytesIO()
    puzzle_img.save(puzzle_buf, format="PNG", optimize=False)
    puzzle_b64 = base64.b64encode(puzzle_buf.getvalue()).decode("utf-8")

    return SliderPuzzleResult(
        background_image=f"data:image/png;base64,{bg_b64}",
        puzzle_image=f"data:image/png;base64,{puzzle_b64}",
        width=width,
        height=height,
        puzzle_size=puzzle_size,
        x=target_x,
        y=target_y,
    )
