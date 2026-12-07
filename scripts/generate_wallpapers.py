import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 2400
TW, TH = 360, 800

OUT_ROOT = Path("wallpapers")
FULL_DIR = OUT_ROOT / "full"
THUMB_DIR = OUT_ROOT / "thumbs"


def smooth_noise(h: int, w: int, scale: int, rng: np.random.Generator) -> np.ndarray:
    gh = max(2, h // scale + 2)
    gw = max(2, w // scale + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray(grid, mode="F").resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(img, dtype=np.float32)


def fbm(h: int, w: int, rng: np.random.Generator, scales=(140, 70, 35, 18)) -> np.ndarray:
    weights = (0.50, 0.28, 0.14, 0.08)
    acc = np.zeros((h, w), dtype=np.float32)
    for sc, wt in zip(scales, weights):
        acc += smooth_noise(h, w, sc, rng) * wt
    mn, mx = float(acc.min()), float(acc.max())
    return (acc - mn) / (mx - mn + 1e-6)


def gen_crimson_liquid(seed: int) -> Image.Image:
    rng = np.random.default_rng(1000 + seed)
    lw, lh = 360, 800
    n1 = fbm(lh, lw, rng, (120, 60, 30, 14))
    n2 = fbm(lh, lw, rng, (110, 55, 28, 14))
    n3 = fbm(lh, lw, rng, (95, 48, 24, 12))

    yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
    warp = 85.0 + (seed % 5) * 18.0
    wx = np.clip(xx + (n1 - 0.5) * warp, 0, lw - 1).astype(np.int32)
    wy = np.clip(yy + (n2 - 0.5) * warp, 0, lh - 1).astype(np.int32)
    warped = n3[wy, wx]

    # Smooth warped field for silky liquid folds
    w_u8 = np.clip(warped * 255.0, 0, 255).astype(np.uint8)
    w_img = Image.fromarray(w_u8, mode="L").filter(ImageFilter.GaussianBlur(radius=2.2))
    field = np.asarray(w_img, dtype=np.float32) / 255.0

    gy, gx = np.gradient(field)
    ridge = np.hypot(gx, gy)
    ridge = ridge / (float(ridge.max()) + 1e-6)

    # Radial vignette to preserve AMOLED pitch black edges
    cy = 0.42 + (seed % 3 - 1) * 0.08
    cx = 0.50 + ((seed % 4) - 1.5) * 0.07
    dist = np.hypot((xx / lw - cx) * 1.15, (yy / lh - cy) * 1.55)
    vignette = np.clip(1.18 - dist, 0.0, 1.0) ** 1.35

    body = np.clip((field - 0.36) * 2.2, 0.0, 1.0) * vignette
    spec = np.clip((ridge - 0.24) * 2.8, 0.0, 1.0) * vignette

    r = np.clip(body * 185.0 + spec * 245.0, 0, 255)
    g = np.clip((spec ** 2.2) * 58.0 + (body ** 3.2) * 16.0, 0, 255)
    b = np.clip((spec ** 2.6) * 65.0 + (body ** 3.5) * 20.0, 0, 255)

    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").resize((W, H), Image.Resampling.BICUBIC)

    # Subtle crimson embers
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for _ in range(160):
        px = int(rng.integers(20, W - 20))
        py = int(rng.integers(40, H - 40))
        rad = int(rng.integers(1, 4))
        alpha = int(rng.integers(50, 190))
        color = (225, 25, 35, alpha) if rng.random() > 0.2 else (255, 130, 135, alpha)
        draw.ellipse((px - rad, py - rad, px + rad, py + rad), fill=color)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def gen_dot_matrix(seed: int) -> Image.Image:
    rng = np.random.default_rng(2000 + seed)
    img = Image.new("RGB", (W, H), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    step = 26 + (seed % 3) * 4
    mode = seed % 4
    cx = W * (0.35 + 0.3 * rng.random())
    cy = H * (0.35 + 0.3 * rng.random())
    freq = 0.008 + (seed % 5) * 0.0022
    angle = rng.uniform(0, math.pi)

    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            if mode == 0:
                d = math.hypot(x - cx, y - cy)
                v = 0.5 + 0.5 * math.sin(d * freq * 1.4 - seed)
            elif mode == 1:
                proj = x * math.cos(angle) + y * math.sin(angle)
                v = 0.5 + 0.5 * math.sin(proj * freq + math.cos(y * freq * 0.6))
            elif mode == 2:
                d1 = math.hypot(x - W * 0.25, y - H * 0.35)
                d2 = math.hypot(x - W * 0.75, y - H * 0.65)
                v = 0.5 + 0.5 * math.sin((d1 - d2) * freq)
            else:
                nx = (x - W * 0.5) / W
                ny = (y - H * 0.5) / H
                v = math.exp(-((nx * 2.2) ** 2 + (ny * 1.8) ** 2)) * (0.65 + 0.35 * math.sin(y * 0.02 + seed))

            if v < 0.22:
                continue
            rad = max(1, int((v ** 1.35) * (step * 0.40)))
            if v > 0.80:
                col = (215, 25, 33)
            elif v > 0.64:
                col = (235, 235, 235)
            else:
                shade = int(28 + v * 55)
                col = (shade, shade, shade)
            draw.ellipse((x - rad, y - rad, x + rad, y + rad), fill=col)

    return img


def gen_red_eclipse(seed: int) -> Image.Image:
    rng = np.random.default_rng(3000 + seed)
    lw, lh = 540, 1200
    yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)

    cx = 0.5 + (rng.random() - 0.5) * 0.24
    cy = 0.44 + (rng.random() - 0.5) * 0.24
    ux = (xx / lw - cx)
    uy = (yy / lw - cy * (lh / lw))
    d = np.hypot(ux, uy)

    rad = 0.28 + (seed % 4) * 0.06
    ang = rng.uniform(0, 2 * math.pi)
    ox = math.cos(ang) * (0.04 + (seed % 3) * 0.025)
    oy = math.sin(ang) * (0.04 + (seed % 3) * 0.025)
    d_mask = np.hypot(ux - ox, uy - oy)

    ring_core = np.exp(-((d - rad) / 0.022) ** 2)
    ring_halo = np.exp(-((d - rad) / 0.11) ** 2) * 0.58
    eclipse_cut = np.clip((d_mask - (rad * 0.90)) * 9.5, 0.0, 1.0)

    glow = (ring_core + ring_halo) * eclipse_cut

    # Optional secondary subtle diagonal light beam
    beam_ang = rng.uniform(-0.8, 0.8)
    beam_d = np.abs(ux * math.cos(beam_ang) + uy * math.sin(beam_ang))
    beam = np.exp(-(beam_d / 0.14) ** 2) * 0.18

    total = np.clip(glow + beam, 0.0, 1.4)
    r = np.clip(total * 235.0, 0, 255)
    g = np.clip((np.clip(ring_core * eclipse_cut, 0, 1) ** 2.4) * 95.0, 0, 255)
    b = np.clip((np.clip(ring_core * eclipse_cut, 0, 1) ** 2.6) * 105.0, 0, 255)

    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").resize((W, H), Image.Resampling.BICUBIC)

    # Crisp Nothing-style minimal orbital line & accent dot
    draw = ImageDraw.Draw(img)
    rcx, rcy = int(cx * W), int(cy * H)
    rr = int(rad * W * 1.28)
    draw.ellipse((rcx - rr, rcy - rr, rcx + rr, rcy + rr), outline=(45, 45, 45), width=2)
    dot_x = int(rcx + math.cos(ang + math.pi) * rr)
    dot_y = int(rcy + math.sin(ang + math.pi) * rr)
    draw.ellipse((dot_x - 10, dot_y - 10, dot_x + 10, dot_y + 10), fill=(215, 25, 33))
    return img


def gen_topography(seed: int) -> Image.Image:
    rng = np.random.default_rng(4000 + seed)
    z_small = fbm(600, 270, rng, (130, 65, 32, 16))
    z_img = Image.fromarray(z_small, mode="F").resize((W, H), Image.Resampling.BICUBIC)
    z = np.asarray(z_img, dtype=np.float32)

    levels = 14.0 + (seed % 5) * 2.5
    phase = z * levels
    gy, gx = np.gradient(phase)
    grad = np.hypot(gx, gy) + 1e-4
    px_dist = np.abs(phase - np.round(phase)) / grad

    band_id = np.round(phase).astype(np.int32)
    is_major = (band_id % 4) == 0

    red_line = (px_dist < 2.1) & is_major
    gray_line = (px_dist < 1.35) & (~is_major)

    base = np.zeros((H, W, 3), dtype=np.uint8)
    base[gray_line] = (34, 34, 34)

    # Soft red bloom behind major elevation contours
    glow_arr = np.zeros((H, W, 3), dtype=np.uint8)
    glow_arr[red_line] = (215, 25, 33)
    glow_img = Image.fromarray(glow_arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=9))
    base_arr = np.clip(base.astype(np.int16) + (np.asarray(glow_img, dtype=np.int16) * 0.9), 0, 255).astype(np.uint8)
    base_arr[red_line] = (230, 30, 40)

    return Image.fromarray(base_arr, mode="RGB")


def gen_minimal_aura(seed: int) -> Image.Image:
    rng = np.random.default_rng(5000 + seed)
    lw, lh = 540, 1200
    yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
    nx = xx / lw
    ny = yy / lh

    base_y = 0.35 + (seed % 5) * 0.08
    amp1 = 0.08 + rng.random() * 0.08
    amp2 = 0.03 + rng.random() * 0.05
    f1 = 2.5 + rng.random() * 3.0
    f2 = 5.0 + rng.random() * 4.0
    p1, p2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)

    curve = base_y + amp1 * np.sin(nx * f1 + p1) + amp2 * np.cos(nx * f2 + p2)
    dy = ny - curve

    # Asymmetric silk ribbon glow
    above = np.where(dy < 0, np.exp(-((-dy) / 0.025) ** 1.6), 0.0)
    below = np.where(dy >= 0, np.exp(-(dy / 0.22) ** 1.25), 0.0)
    core = np.exp(-((dy) / 0.008) ** 2)

    r = np.clip(core * 255.0 + below * 195.0 + above * 95.0, 0, 255)
    g = np.clip((core ** 2.2) * 80.0 + (below ** 3.0) * 14.0, 0, 255)
    b = np.clip((core ** 2.5) * 90.0 + (below ** 3.2) * 18.0, 0, 255)

    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").resize((W, H), Image.Resampling.BICUBIC)

    # Signature Nothing dot accent bar
    draw = ImageDraw.Draw(img)
    bar_x = 92 if seed % 2 == 0 else W - 92
    for i in range(18):
        py = 260 + i * 24
        col = (215, 25, 33) if i in (0, 1, 17) else (220, 220, 220) if i % 3 == 0 else (55, 55, 55)
        draw.ellipse((bar_x - 4, py - 4, bar_x + 4, py + 4), fill=col)

    return img


STYLES = [
    ("Crimson Liquid", gen_crimson_liquid),
    ("Dot Matrix", gen_dot_matrix),
    ("Red Eclipse", gen_red_eclipse),
    ("Topography", gen_topography),
    ("Minimal Aura", gen_minimal_aura),
]


def render_one(task):
    idx, style_idx, variant = task
    category, fn = STYLES[style_idx]
    img = fn(variant)
    wid = f"wall_{idx:02d}"
    full_path = FULL_DIR / f"{wid}.jpg"
    thumb_path = THUMB_DIR / f"{wid}.jpg"

    img.save(full_path, "JPEG", quality=92, optimize=True)
    thumb = img.resize((TW, TH), Image.Resampling.LANCZOS)
    thumb.save(thumb_path, "JPEG", quality=82, optimize=True)

    return {
        "id": wid,
        "name": f"{category} {variant:02d}",
        "author": "Nothing Pack",
        "category": category,
        "file": f"{wid}.jpg",
    }


def main():
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)

    repo = os.environ.get("GITHUB_REPOSITORY", "itsAhmedMamdouh/nothing-icon-pack")
    base_url = f"https://raw.githubusercontent.com/{repo}/main/wallpapers"

    tasks = []
    idx = 1
    for s_idx in range(len(STYLES)):
        for variant in range(1, 11):
            tasks.append((idx, s_idx, variant))
            idx += 1

    with ProcessPoolExecutor() as pool:
        items = list(pool.map(render_one, tasks))

    entries = []
    for item in items:
        entries.append({
            "id": item["id"],
            "name": item["name"],
            "author": item["author"],
            "category": item["category"],
            "url": f"{base_url}/full/{item['file']}",
            "thumb": f"{base_url}/thumbs/{item['file']}",
        })

    manifest = {"wallpapers": entries}
    (OUT_ROOT / "wallpapers.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    print(f"Generated {len(entries)} AMOLED wallpapers successfully.")


if __name__ == "__main__":
    main()
