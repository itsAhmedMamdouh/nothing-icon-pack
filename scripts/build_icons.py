import json
import math
import os
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw
from svgelements import (
    SVG,
    Arc,
    Close,
    CubicBezier,
    Line,
    Move,
    Path as SvgPath,
    QuadraticBezier,
    Shape,
)

LAWNICONS_DIR = Path(os.environ.get("LAWNICONS_DIR", "lawnicons"))
APP_RES = Path("app/src/main/res")
APP_ASSETS = Path("app/src/main/assets")
DRAWABLE_DIR = APP_RES / "drawable"
DRAWABLE_NODPI_DIR = APP_RES / "drawable-nodpi"
XML_DIR = APP_RES / "xml"
MIPMAP_ANYDPI = APP_RES / "mipmap-anydpi-v26"
MIPMAP_XXXHDPI = APP_RES / "mipmap-xxxhdpi"

VIEWPORT = 108.0
TARGET_BOX = 48.0  # Safe adaptive icon foreground size inside 108dp canvas
CENTER = VIEWPORT / 2.0

GOOGLE_HINTS = (
    "google", "gmail", "youtube", "chrome", "gboard", "gemini", "gpay",
    "play_", "android_auto", "google_", "nest", "fitbit", "waze", "snapseed",
    "keep", "meet", "docs", "sheets", "slides", "drive", "photos", "maps",
)

SYSTEM_PKG_PREFIXES = (
    "com.android.", "android.", "com.samsung.", "com.sec.", "com.miui.",
    "com.xiaomi.", "com.oneplus.", "com.nothing.", "com.oppo.", "com.coloros.",
    "com.vivo.", "com.huawei.", "com.motorola.", "com.sonyericsson.",
    "com.asus.", "com.realme.", "com.transsion.", "com.google.android.dialer",
    "com.google.android.deskclock", "com.google.android.calculator",
    "com.google.android.contacts", "com.google.android.calendar",
    "com.google.android.apps.messaging", "com.google.android.GoogleCamera",
)

SYSTEM_NAME_HINTS = (
    "settings", "clock", "alarm", "camera", "phone", "dialer", "contacts",
    "calculator", "gallery", "files", "file_manager", "calendar", "messages",
    "messaging", "recorder", "weather", "compass", "notes", "radio", "fm_radio",
    "sim_toolkit", "downloads", "system", "security", "themes", "wallpaper",
)


def sanitize_name(raw: str) -> str:
    s = re.sub(r"[^a-z0-9_]", "_", raw.lower().strip())
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        s = "app"
    if s[0].isdigit():
        s = "n_" + s
    return s[:60]


def pretty_label(name: str) -> str:
    clean = name
    if clean.startswith("ic_"):
        clean = clean[3:]
    words = [w for w in clean.split("_") if w]
    return " ".join(w.capitalize() for w in words) if words else "App"


def is_valid_pt(pt) -> bool:
    if pt is None:
        return False
    return math.isfinite(pt.x) and math.isfinite(pt.y)


def split_segments_into_subpaths(path_obj: SvgPath):
    subpaths = []
    current = []
    for seg in path_obj:
        if isinstance(seg, Move):
            if current:
                subpaths.append(current)
            current = [seg]
        else:
            current.append(seg)
    if current:
        subpaths.append(current)
    return subpaths


def expand_arcs(segments):
    out = []
    for seg in segments:
        if isinstance(seg, Arc):
            try:
                sweep = abs(float(seg.sweep)) if seg.sweep is not None else math.pi
                n = max(1, min(8, int(math.ceil(sweep / (math.pi / 2.0)))))
                for c in seg.as_cubic_curves(n):
                    out.append(c)
            except Exception:
                if is_valid_pt(seg.start) and is_valid_pt(seg.end):
                    out.append(Line(seg.start, seg.end))
        else:
            out.append(seg)
    return out


def segments_bbox(segments):
    xs, ys = [], []
    for seg in segments:
        for attr in ("start", "end", "control", "control1", "control2"):
            pt = getattr(seg, attr, None)
            if is_valid_pt(pt):
                xs.append(float(pt.x))
                ys.append(float(pt.y))
    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_contains(outer, inner, pad=0.5):
    return (
        outer[0] - pad <= inner[0]
        and outer[1] - pad <= inner[1]
        and outer[2] + pad >= inner[2]
        and outer[3] + pad >= inner[3]
    )


def fmt(v: float) -> str:
    s = f"{v:.2f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def serialize_segments(segments, scale: float, tx: float, ty: float) -> str:
    parts = []
    draw_cmds = 0
    last_end = None

    def tx_pt(pt):
        return (pt.x * scale + tx, pt.y * scale + ty)

    for seg in segments:
        if isinstance(seg, Move):
            if not is_valid_pt(seg.end):
                continue
            x, y = tx_pt(seg.end)
            parts.append(f"M{fmt(x)},{fmt(y)}")
            last_end = seg.end
        elif isinstance(seg, Line):
            if not is_valid_pt(seg.end):
                continue
            if not parts and is_valid_pt(seg.start):
                sx, sy = tx_pt(seg.start)
                parts.append(f"M{fmt(sx)},{fmt(sy)}")
            x, y = tx_pt(seg.end)
            parts.append(f"L{fmt(x)},{fmt(y)}")
            draw_cmds += 1
            last_end = seg.end
        elif isinstance(seg, CubicBezier):
            if not (is_valid_pt(seg.control1) and is_valid_pt(seg.control2) and is_valid_pt(seg.end)):
                continue
            if not parts and is_valid_pt(seg.start):
                sx, sy = tx_pt(seg.start)
                parts.append(f"M{fmt(sx)},{fmt(sy)}")
            x1, y1 = tx_pt(seg.control1)
            x2, y2 = tx_pt(seg.control2)
            x, y = tx_pt(seg.end)
            parts.append(f"C{fmt(x1)},{fmt(y1)} {fmt(x2)},{fmt(y2)} {fmt(x)},{fmt(y)}")
            draw_cmds += 1
            last_end = seg.end
        elif isinstance(seg, QuadraticBezier):
            if not (is_valid_pt(seg.control) and is_valid_pt(seg.end)):
                continue
            if not parts and is_valid_pt(seg.start):
                sx, sy = tx_pt(seg.start)
                parts.append(f"M{fmt(sx)},{fmt(sy)}")
            x1, y1 = tx_pt(seg.control)
            x, y = tx_pt(seg.end)
            parts.append(f"Q{fmt(x1)},{fmt(y1)} {fmt(x)},{fmt(y)}")
            draw_cmds += 1
            last_end = seg.end
        elif isinstance(seg, Close):
            if parts:
                parts.append("Z")

    if draw_cmds == 0 or not parts or not parts[0].startswith("M"):
        return ""
    d = " ".join(parts)
    if len(d) > 22000:
        return ""
    return d


def extract_icon_items(svg_file: Path):
    svg = SVG.parse(str(svg_file))
    items = []

    for elem in svg.elements():
        if not isinstance(elem, Shape):
            continue
        vals = getattr(elem, "values", {}) or {}
        if vals.get("visibility") == "hidden" or vals.get("display") == "none":
            continue

        fill_col = getattr(elem, "fill", None)
        stroke_col = getattr(elem, "stroke", None)
        has_fill = bool(fill_col) and getattr(fill_col, "alpha", 255) > 0
        has_stroke = bool(stroke_col) and getattr(stroke_col, "alpha", 255) > 0

        if not has_fill and not has_stroke:
            continue

        sw = getattr(elem, "implicit_stroke_width", None)
        if sw is None or not math.isfinite(float(sw)) or float(sw) <= 0:
            sw = getattr(elem, "stroke_width", 12.0) or 12.0
        sw = float(sw)

        line_cap = str(vals.get("stroke-linecap", "round")).lower()
        if line_cap not in ("butt", "round", "square"):
            line_cap = "round"
        line_join = str(vals.get("stroke-linejoin", "round")).lower()
        if line_join not in ("miter", "round", "bevel"):
            line_join = "round"
        fill_rule = str(vals.get("fill-rule", "nonzero")).lower()
        fill_type = "evenOdd" if fill_rule == "evenodd" else "nonZero"

        p = SvgPath(elem)
        p.reify()
        raw_subpaths = split_segments_into_subpaths(p)
        expanded = []
        for sp in raw_subpaths:
            esp = expand_arcs(sp)
            bb = segments_bbox(esp)
            if bb is not None:
                expanded.append((esp, bb))

        if not expanded:
            continue

        if has_fill and len(expanded) > 1:
            # Group nested subpaths (like holes inside letters) together so cutouts stay intact
            groups = []
            for esp, bb in expanded:
                merged = False
                for g in groups:
                    if bbox_contains(g["bbox"], bb) or bbox_contains(bb, g["bbox"]):
                        g["segments"].extend(esp)
                        gb = g["bbox"]
                        g["bbox"] = (
                            min(gb[0], bb[0]),
                            min(gb[1], bb[1]),
                            max(gb[2], bb[2]),
                            max(gb[3], bb[3]),
                        )
                        merged = True
                        break
                if not merged:
                    groups.append({"segments": list(esp), "bbox": bb})

            for g in groups:
                items.append({
                    "segments": g["segments"],
                    "bbox": g["bbox"],
                    "has_fill": has_fill,
                    "has_stroke": has_stroke,
                    "stroke_width": sw,
                    "line_cap": line_cap,
                    "line_join": line_join,
                    "fill_type": fill_type,
                })
        else:
            for esp, bb in expanded:
                items.append({
                    "segments": esp,
                    "bbox": bb,
                    "has_fill": has_fill,
                    "has_stroke": has_stroke,
                    "stroke_width": sw,
                    "line_cap": line_cap,
                    "line_join": line_join,
                    "fill_type": fill_type,
                })

    return items


def assign_nothing_dualtone(items):
    """Assign primary (white/black) and Nothing Red accent (#D71921) to subpaths."""
    if not items:
        return items

    if len(items) == 1:
        it = items[0]
        # For a single stroke-only path with multiple segments, tint a clean accent tail in red
        draw_segs = [s for s in it["segments"] if not isinstance(s, (Move, Close))]
        if it["has_stroke"] and not it["has_fill"] and len(draw_segs) >= 4:
            cut = max(1, int(round(len(draw_segs) * 0.72)))
            primary_segs = []
            accent_segs = []
            seen = 0
            for seg in it["segments"]:
                if isinstance(seg, Move):
                    if seen == 0:
                        primary_segs.append(seg)
                elif isinstance(seg, Close):
                    # Avoid closing across split cut
                    continue
                else:
                    if seen < cut:
                        primary_segs.append(seg)
                    else:
                        if not accent_segs and is_valid_pt(seg.start):
                            accent_segs.append(Move(seg.start))
                        accent_segs.append(seg)
                    seen += 1
            if primary_segs and len(accent_segs) >= 2:
                p_item = dict(it, segments=primary_segs, accent=False)
                a_item = dict(it, segments=accent_segs, accent=True)
                return [p_item, a_item]

        it["accent"] = False
        return [it]

    scores = []
    for idx, it in enumerate(items):
        x0, y0, x1, y1 = it["bbox"]
        w, h = max(0.1, x1 - x0), max(0.1, y1 - y0)
        size = max(w, h) + 0.5 * math.sqrt(w * h)
        scores.append((size, idx))

    scores.sort(key=lambda x: x[0], reverse=True)
    main_size, main_idx = scores[0]
    for it in items:
        it["accent"] = False

    # Prefer distinct secondary accent pieces (dots, inner marks, secondary strokes)
    candidates = []
    for size, idx in scores[1:]:
        ratio = size / (main_size + 1e-6)
        it = items[idx]
        # Bonus if it's a compact filled dot/badge or clean secondary proportion
        priority = 0.0
        if 0.08 <= ratio <= 0.55:
            priority += 2.0
        elif ratio < 0.08:
            priority += 1.2
        else:
            priority += 0.8
        if it["has_fill"] and not it["has_stroke"]:
            priority += 0.6
        candidates.append((priority, -abs(ratio - 0.28), idx))

    candidates.sort(reverse=True)
    accent_count = 1 if len(items) < 6 else 2
    for _, _, idx in candidates[:accent_count]:
        items[idx]["accent"] = True

    return items


def convert_single_svg(task):
    drawable_key, svg_path_str = task
    svg_path = Path(svg_path_str)
    try:
        items = extract_icon_items(svg_path)
        if not items:
            return None

        # Compute overall tight bounding box
        min_x = min(it["bbox"][0] for it in items)
        min_y = min(it["bbox"][1] for it in items)
        max_x = max(it["bbox"][2] for it in items)
        max_y = max(it["bbox"][3] for it in items)
        bw = max_x - min_x
        bh = max_y - min_y
        if bw <= 1e-3 and bh <= 1e-3:
            return None

        span = max(bw, bh, 1.0)
        scale = TARGET_BOX / span
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0
        tx = CENTER - cx * scale
        ty = CENTER - cy * scale

        items = assign_nothing_dualtone(items)

        path_lines = []
        for it in items:
            d = serialize_segments(it["segments"], scale, tx, ty)
            if not d:
                continue

            color_ref = "@color/icon_fg_accent" if it.get("accent") else "@color/icon_fg_primary"
            attrs = [f'android:pathData="{d}"']

            if it["has_fill"]:
                attrs.append(f'android:fillColor="{color_ref}"')
                if it["fill_type"] == "evenOdd":
                    attrs.append('android:fillType="evenOdd"')
            if it["has_stroke"]:
                sw_scaled = it["stroke_width"] * scale
                # Slightly bolder crisp Nothing-style stroke weight
                sw_final = max(2.6, min(4.6, sw_scaled * 1.15))
                attrs.append(f'android:strokeColor="{color_ref}"')
                attrs.append(f'android:strokeWidth="{fmt(sw_final)}"')
                attrs.append(f'android:strokeLineCap="{it["line_cap"]}"')
                attrs.append(f'android:strokeLineJoin="{it["line_join"]}"')

            path_lines.append("    <path\n        " + "\n        ".join(attrs) + " />")

        if not path_lines:
            return None

        fg_name = f"fg_{drawable_key}"
        ic_name = f"ic_{drawable_key}"

        fg_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp"\n'
            '    android:height="108dp"\n'
            '    android:viewportWidth="108"\n'
            '    android:viewportHeight="108">\n'
            + "\n".join(path_lines)
            + "\n</vector>\n"
        )

        ic_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/icon_bg" />\n'
            f'    <foreground android:drawable="@drawable/{fg_name}" />\n'
            '</adaptive-icon>\n'
        )

        (DRAWABLE_DIR / f"{fg_name}.xml").write_text(fg_xml, encoding="utf-8")
        (DRAWABLE_DIR / f"{ic_name}.xml").write_text(ic_xml, encoding="utf-8")
        return drawable_key
    except Exception:
        return None


def generate_masking_and_launcher_assets():
    """Create PNG icon masks for unthemed apps (Smart Launcher 6 compatible) and app launcher icon."""
    size = 192
    pad = 12
    radius = 48

    # iconback.png: dark charcoal rounded tile for unthemed apps
    back = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d_back = ImageDraw.Draw(back)
    d_back.rounded_rectangle((pad, pad, size - pad, size - pad), radius=radius, fill=(26, 26, 26, 255))
    back.save(DRAWABLE_NODPI_DIR / "iconback.png", "PNG")

    # iconmask.png: white rounded shape defining the clip mask for unthemed icons
    mask = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d_mask = ImageDraw.Draw(mask)
    d_mask.rounded_rectangle((pad + 18, pad + 18, size - pad - 18, size - pad - 18), radius=34, fill=(255, 255, 255, 255))
    mask.save(DRAWABLE_NODPI_DIR / "iconmask.png", "PNG")

    # iconupon.png: subtle thin glossy dark border overlay
    upon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d_upon = ImageDraw.Draw(upon)
    d_upon.rounded_rectangle((pad, pad, size - pad, size - pad), radius=radius, outline=(255, 255, 255, 24), width=2)
    upon.save(DRAWABLE_NODPI_DIR / "iconupon.png", "PNG")

    # App Launcher Icon (Nothing dot-matrix 'N' in White + Red on #141414)
    launcher_bg = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="108dp"\n'
        '    android:height="108dp"\n'
        '    android:viewportWidth="108"\n'
        '    android:viewportHeight="108">\n'
        '    <path android:fillColor="#141414" android:pathData="M0,0h108v108h-108z"/>\n'
        '</vector>\n'
    )
    (DRAWABLE_DIR / "ic_launcher_background.xml").write_text(launcher_bg, encoding="utf-8")

    # Dot-matrix stylized N + signature red dot
    dots = [
        # Left column
        (36, 34, False), (36, 44, False), (36, 54, False), (36, 64, False), (36, 74, False),
        # Diagonal
        (45, 44, True), (54, 54, True), (63, 64, True),
        # Right column
        (72, 34, False), (72, 44, False), (72, 54, False), (72, 64, False), (72, 74, False),
    ]
    dot_paths = []
    for cx, cy, is_red in dots:
        r = 3.8
        col = "#D71921" if is_red else "#FFFFFF"
        d = f"M{cx - r},{cy} a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0"
        dot_paths.append(f'    <path android:fillColor="{col}" android:pathData="{d}" />')

    launcher_fg = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="108dp"\n'
        '    android:height="108dp"\n'
        '    android:viewportWidth="108"\n'
        '    android:viewportHeight="108">\n'
        + "\n".join(dot_paths)
        + "\n</vector>\n"
    )
    (DRAWABLE_DIR / "ic_launcher_foreground.xml").write_text(launcher_fg, encoding="utf-8")

    adaptive_launcher = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@drawable/ic_launcher_background" />\n'
        '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
        '</adaptive-icon>\n'
    )
    (MIPMAP_ANYDPI / "ic_launcher.xml").write_text(adaptive_launcher, encoding="utf-8")
    (MIPMAP_ANYDPI / "ic_launcher_round.xml").write_text(adaptive_launcher, encoding="utf-8")

    # Fallback PNG icon
    png_icon = Image.new("RGBA", (192, 192), (20, 20, 20, 255))
    d_png = ImageDraw.Draw(png_icon)
    for cx, cy, is_red in dots:
        px, py = cx * (192 / 108), cy * (192 / 108)
        pr = 7
        col = (215, 25, 33, 255) if is_red else (255, 255, 255, 255)
        d_png.ellipse((px - pr, py - pr, px + pr, py + pr), fill=col)
    png_icon.save(MIPMAP_XXXHDPI / "ic_launcher.png", "PNG")
    png_icon.save(MIPMAP_XXXHDPI / "ic_launcher_round.png", "PNG")


def find_appfilter(root: Path):
    for candidate in (
        root / "app/assets/appfilter.xml",
        root / "app/src/main/assets/appfilter.xml",
        root / "app/src/main/res/xml/appfilter.xml",
    ):
        if candidate.exists():
            return candidate
    found = list(root.rglob("appfilter.xml"))
    return found[0] if found else None


def classify_icon(key: str, pkgs: list) -> str:
    low_key = key.lower()
    if any(p.startswith("com.google.") for p in pkgs) or any(h in low_key for h in GOOGLE_HINTS):
        # Keep pure Android dialer/clock/camera/calculator in System
        if any(p.startswith(sp) for p in pkgs for sp in SYSTEM_PKG_PREFIXES if sp.startswith("com.google.")):
            return "system"
        return "google"
    if any(p.startswith(sp) for p in pkgs for sp in SYSTEM_PKG_PREFIXES):
        return "system"
    if any(low_key == h or low_key.startswith(h + "_") or low_key.endswith("_" + h) for h in SYSTEM_NAME_HINTS):
        return "system"
    return "apps"


def main():
    for d in (DRAWABLE_DIR, DRAWABLE_NODPI_DIR, XML_DIR, MIPMAP_ANYDPI, MIPMAP_XXXHDPI, APP_ASSETS):
        d.mkdir(parents=True, exist_ok=True)

    # Locate all SVGs in Lawnicons
    svg_dir = LAWNICONS_DIR / "svgs"
    if not svg_dir.exists():
        svg_files = list(LAWNICONS_DIR.rglob("*.svg"))
    else:
        svg_files = list(svg_dir.glob("*.svg"))

    svg_map = {}
    for f in svg_files:
        raw_stem = f.stem.lower()
        safe = sanitize_name(raw_stem)
        if safe not in svg_map:
            svg_map[safe] = (raw_stem, f)

    raw_to_safe = {raw: safe for safe, (raw, _) in svg_map.items()}

    # Parse appfilter.xml
    appfilter_src = find_appfilter(LAWNICONS_DIR)
    component_mappings = []
    drawable_pkgs = {}

    if appfilter_src and appfilter_src.exists():
        tree = ET.parse(str(appfilter_src))
        root_el = tree.getroot()
        for item in root_el.findall("item"):
            comp = item.attrib.get("component", "").strip()
            drw = item.attrib.get("drawable", "").strip().lower()
            if not comp or not drw:
                continue
            safe = raw_to_safe.get(drw) or raw_to_safe.get(sanitize_name(drw))
            if not safe and sanitize_name(drw) in svg_map:
                safe = sanitize_name(drw)
            if safe:
                component_mappings.append((comp, safe))
                m = re.search(r"ComponentInfo\{([^/]+)/", comp)
                if m:
                    drawable_pkgs.setdefault(safe, []).append(m.group(1))

    # Build Adaptive VectorDrawables in parallel
    tasks = [(safe, str(path)) for safe, (_, path) in svg_map.items()]
    print(f"Converting {len(tasks)} SVGs into Nothing Adaptive VectorDrawables...")

    valid_keys = set()
    with ProcessPoolExecutor() as pool:
        for res in pool.map(convert_single_svg, tasks, chunksize=64):
            if res:
                valid_keys.add(res)

    print(f"Successfully generated {len(valid_keys)} Adaptive icons.")

    # Generate masking & app launcher assets
    generate_masking_and_launcher_assets()

    # Categorize icons into Latest, Google, System, Apps
    sorted_keys = sorted(valid_keys)
    google_keys, system_keys, apps_keys = [], [], []
    for k in sorted_keys:
        cat = classify_icon(k, drawable_pkgs.get(k, []))
        if cat == "google":
            google_keys.append(k)
        elif cat == "system":
            system_keys.append(k)
        else:
            apps_keys.append(k)

    # Latest: pick 160 diverse recent-looking icons across all packs
    latest_keys = []
    step = max(1, len(sorted_keys) // 160)
    for k in sorted_keys[::step][:160]:
        latest_keys.append(k)

    # Write appfilter.xml (in both res/xml and assets)
    af_lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<resources>",
        '    <iconback img1="iconback" />',
        '    <iconmask img1="iconmask" />',
        '    <iconupon img1="iconupon" />',
        '    <scale factor="0.70" />',
    ]
    seen_comp = set()
    for comp, safe in component_mappings:
        if safe not in valid_keys or comp in seen_comp:
            continue
        seen_comp.add(comp)
        af_lines.append(
            f'    <item component="{escape(comp)}" drawable="ic_{safe}" />'
        )
    af_lines.append("</resources>\n")
    af_xml = "\n".join(af_lines)
    (XML_DIR / "appfilter.xml").write_text(af_xml, encoding="utf-8")
    (APP_ASSETS / "appfilter.xml").write_text(af_xml, encoding="utf-8")

    # Write drawable.xml (for launchers' manual icon picker)
    categories_spec = [
        ("latest", "Latest", latest_keys),
        ("google", "Google", google_keys),
        ("system", "System", system_keys),
        ("apps", "Apps", apps_keys),
    ]

    drw_lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<resources>",
        "    <version>1</version>",
    ]
    for _, title, keys in categories_spec:
        drw_lines.append(f'    <category title="{escape(title)}" />')
        for k in keys:
            drw_lines.append(f'    <item drawable="ic_{k}" />')
    drw_lines.append("</resources>\n")
    drw_xml = "\n".join(drw_lines)
    (XML_DIR / "drawable.xml").write_text(drw_xml, encoding="utf-8")
    (APP_ASSETS / "drawable.xml").write_text(drw_xml, encoding="utf-8")

    # Write fast JSON catalog for the Nothing app UI
    catalog = {
        "total": len(valid_keys),
        "mapped_activities": len(seen_comp),
        "categories": [
            {
                "id": cid,
                "title": title,
                "icons": [
                    {"drawable": f"ic_{k}", "label": pretty_label(k)}
                    for k in keys
                ],
            }
            for cid, title, keys in categories_spec
        ],
    }
    (APP_ASSETS / "icons_catalog.json").write_text(
        json.dumps(catalog, separators=(",", ":")), encoding="utf-8"
    )
    print(
        f"Catalog ready: Latest={len(latest_keys)}, Google={len(google_keys)}, "
        f"System={len(system_keys)}, Apps={len(apps_keys)}, Mappings={len(seen_comp)}"
    )


if __name__ == "__main__":
    main()
