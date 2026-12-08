import io
import json
import math
import os
import re
import sys
import traceback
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
ARCTICONS_DIR = Path(os.environ.get("ARCTICONS_DIR", "arcticons"))
MAX_ICONS = int(os.environ.get("MAX_ICONS", "10000"))

APP_RES = Path("app/src/main/res")
APP_ASSETS = Path("app/src/main/assets")
DRAWABLE_DIR = APP_RES / "drawable"
DRAWABLE_NODPI_DIR = APP_RES / "drawable-nodpi"
XML_DIR = APP_RES / "xml"
MIPMAP_ANYDPI = APP_RES / "mipmap-anydpi-v26"
MIPMAP_XXXHDPI = APP_RES / "mipmap-xxxhdpi"

VIEWPORT = 108.0
TARGET_BOX = 48.0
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
    return s[:56]


def pretty_label(name: str) -> str:
    clean = name[3:] if name.startswith("ic_") else name
    words = [w for w in clean.split("_") if w]
    return " ".join(w.capitalize() for w in words) if words else "App"


def is_valid_pt(pt) -> bool:
    if pt is None:
        return False
    x = getattr(pt, "x", None)
    y = getattr(pt, "y", None)
    if x is None or y is None:
        return False
    try:
        return math.isfinite(float(x)) and math.isfinite(float(y))
    except Exception:
        return False


def color_is_visible(col) -> bool:
    if col is None:
        return False
    if getattr(col, "value", None) is None:
        return False
    alpha = getattr(col, "alpha", 255)
    if alpha is None:
        return True
    try:
        return float(alpha) > 0
    except Exception:
        return True


def inline_svg_styles(svg_text: str) -> bytes:
    """Inline CSS <style> rules (required for Arcticons & styled SVGs) into element attributes."""
    try:
        cls_styles = {}
        for block in re.findall(r"<style[^>]*>(.*?)</style>", svg_text, flags=re.S | re.I):
            for selectors, body in re.findall(r"([^{}]+)\{([^{}]+)\}", block):
                props = {}
                for part in body.split(";"):
                    if ":" in part:
                        k, v = part.split(":", 1)
                        k = k.strip().lower()
                        v = v.strip()
                        if k and v:
                            props[k] = v
                for sel in selectors.split(","):
                    sel = sel.strip()
                    if sel.startswith("."):
                        cls_styles.setdefault(sel[1:], {}).update(props)

        root = ET.fromstring(svg_text.encode("utf-8"))
        for el in root.iter():
            # Apply CSS class rules
            cls_attr = el.attrib.get("class", "")
            if cls_attr and cls_styles:
                for cname in cls_attr.split():
                    for k, v in cls_styles.get(cname, {}).items():
                        if k not in el.attrib:
                            el.attrib[k] = v

            # Apply inline style="..."
            style_attr = el.attrib.get("style", "")
            if style_attr:
                for part in style_attr.split(";"):
                    if ":" in part:
                        k, v = part.split(":", 1)
                        k = k.strip().lower()
                        v = v.strip()
                        if k and v and k not in el.attrib:
                            el.attrib[k] = v

            # Normalize currentColor so svgelements sees a concrete color
            for attr in ("fill", "stroke"):
                val = el.attrib.get(attr, "")
                if val.lower() == "currentcolor":
                    el.attrib[attr] = "#000000"

        return ET.tostring(root, encoding="utf-8", xml_declaration=True)
    except Exception:
        return svg_text.encode("utf-8", errors="ignore")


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
            converted = False
            try:
                sweep = abs(float(seg.sweep)) if seg.sweep is not None else math.pi
                n = max(1, min(8, int(math.ceil(sweep / (math.pi / 2.0)))))
                curves = list(seg.as_cubic_curves(n))
                if curves:
                    out.extend(curves)
                    converted = True
            except Exception:
                pass
            if not converted:
                try:
                    prev = seg.point(0.0)
                    for step in range(1, 9):
                        nxt = seg.point(step / 8.0)
                        if is_valid_pt(prev) and is_valid_pt(nxt):
                            out.append(Line(prev, nxt))
                        prev = nxt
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

    def tx_pt(pt):
        return (float(pt.x) * scale + tx, float(pt.y) * scale + ty)

    for seg in segments:
        if isinstance(seg, Move):
            if not is_valid_pt(seg.end):
                continue
            x, y = tx_pt(seg.end)
            parts.append(f"M{fmt(x)},{fmt(y)}")
        elif isinstance(seg, Line):
            if not is_valid_pt(seg.end):
                continue
            if not parts and is_valid_pt(seg.start):
                sx, sy = tx_pt(seg.start)
                parts.append(f"M{fmt(sx)},{fmt(sy)}")
            x, y = tx_pt(seg.end)
            parts.append(f"L{fmt(x)},{fmt(y)}")
            draw_cmds += 1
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
        elif isinstance(seg, Close):
            if parts:
                parts.append("Z")

    if draw_cmds == 0 or not parts or not parts[0].startswith("M"):
        return ""
    d = " ".join(parts)
    if len(d) > 22000:
        return ""
    return d


def extract_icon_items(svg_file: Path, source_name: str):
    raw_text = svg_file.read_text(encoding="utf-8", errors="ignore")
    cleaned = inline_svg_styles(raw_text)
    svg = SVG.parse(io.BytesIO(cleaned))
    items = []

    for elem in svg.elements():
        if not isinstance(elem, Shape):
            continue
        vals = getattr(elem, "values", {}) or {}
        if vals.get("visibility") == "hidden" or vals.get("display") == "none":
            continue

        fill_col = getattr(elem, "fill", None)
        stroke_col = getattr(elem, "stroke", None)
        has_fill = color_is_visible(fill_col)
        has_stroke = color_is_visible(stroke_col)

        # Arcticons are pure stroke icons; treat invisible unstyled paths as stroke
        if not has_fill and not has_stroke:
            if source_name == "arcticons":
                has_stroke = True
            else:
                continue

        sw = 0.0
        for attr in ("implicit_stroke_width", "stroke_width"):
            v = getattr(elem, attr, None)
            if v is not None:
                try:
                    fv = float(v)
                    if math.isfinite(fv) and fv > 0:
                        sw = fv
                        break
                except Exception:
                    pass
        if sw <= 0:
            sw = 1.0 if source_name == "arcticons" else 12.0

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
                return [
                    dict(it, segments=primary_segs, accent=False),
                    dict(it, segments=accent_segs, accent=True),
                ]
        it["accent"] = False
        return [it]

    scores = []
    for idx, it in enumerate(items):
        x0, y0, x1, y1 = it["bbox"]
        w, h = max(0.1, x1 - x0), max(0.1, y1 - y0)
        size = max(w, h) + 0.5 * math.sqrt(w * h)
        scores.append((size, idx))

    scores.sort(key=lambda x: x[0], reverse=True)
    main_size, _ = scores[0]
    for it in items:
        it["accent"] = False

    candidates = []
    for size, idx in scores[1:]:
        ratio = size / (main_size + 1e-6)
        it = items[idx]
        priority = 2.0 if 0.08 <= ratio <= 0.55 else (1.2 if ratio < 0.08 else 0.8)
        if it["has_fill"] and not it["has_stroke"]:
            priority += 0.6
        candidates.append((priority, -abs(ratio - 0.28), idx))

    candidates.sort(reverse=True)
    accent_count = 1 if len(items) < 6 else 2
    for _, _, idx in candidates[:accent_count]:
        items[idx]["accent"] = True

    return items


def convert_single_svg(task):
    drawable_key, svg_path_str, source_name = task
    svg_path = Path(svg_path_str)
    try:
        items = extract_icon_items(svg_path, source_name)
        if not items:
            return (False, f"{svg_path.name}: no drawable shapes extracted")

        min_x = min(it["bbox"][0] for it in items)
        min_y = min(it["bbox"][1] for it in items)
        max_x = max(it["bbox"][2] for it in items)
        max_y = max(it["bbox"][3] for it in items)
        bw = max_x - min_x
        bh = max_y - min_y
        if bw <= 1e-3 and bh <= 1e-3:
            return (False, f"{svg_path.name}: zero bounding box")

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
                # Keep bold Nothing-style weight for both Lawnicons and Arcticons
                min_sw = 3.0 if source_name == "arcticons" else 2.8
                sw_final = max(min_sw, min(4.6, sw_scaled * 1.15))
                attrs.append(f'android:strokeColor="{color_ref}"')
                attrs.append(f'android:strokeWidth="{fmt(sw_final)}"')
                attrs.append(f'android:strokeLineCap="{it["line_cap"]}"')
                attrs.append(f'android:strokeLineJoin="{it["line_join"]}"')

            path_lines.append("    <path\n        " + "\n        ".join(attrs) + " />")

        if not path_lines:
            return (False, f"{svg_path.name}: serialized empty pathData")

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
        return (True, drawable_key)
    except Exception as exc:
        return (False, f"{svg_path.name}: {type(exc).__name__}: {exc}")


def generate_masking_and_launcher_assets():
    size = 192
    pad = 12
    radius = 48

    back = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(back).rounded_rectangle((pad, pad, size - pad, size - pad), radius=radius, fill=(26, 26, 26, 255))
    back.save(DRAWABLE_NODPI_DIR / "iconback.png", "PNG")

    mask = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(mask).rounded_rectangle((pad + 18, pad + 18, size - pad - 18, size - pad - 18), radius=34, fill=(255, 255, 255, 255))
    mask.save(DRAWABLE_NODPI_DIR / "iconmask.png", "PNG")

    upon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(upon).rounded_rectangle((pad, pad, size - pad, size - pad), radius=radius, outline=(255, 255, 255, 24), width=2)
    upon.save(DRAWABLE_NODPI_DIR / "iconupon.png", "PNG")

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

    dots = [
        (36, 34, False), (36, 44, False), (36, 54, False), (36, 64, False), (36, 74, False),
        (45, 44, True), (54, 54, True), (63, 64, True),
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
    if not root.exists():
        return None
    for candidate in (
        root / "app/assets/appfilter.xml",
        root / "app/src/main/assets/appfilter.xml",
        root / "app/src/main/res/xml/appfilter.xml",
        root / "generated/appfilter.xml",
    ):
        if candidate.exists():
            return candidate
    found = list(root.rglob("appfilter.xml"))
    return found[0] if found else None


def find_svgs(root: Path, preferred_subdirs: tuple):
    if not root.exists():
        return []
    for sub in preferred_subdirs:
        d = root / sub
        if d.exists():
            files = sorted(d.rglob("*.svg"))
            if files:
                return files
    return sorted(root.rglob("*.svg"))


def parse_appfilter(af_path: Path):
    mappings = []
    if not af_path or not af_path.exists():
        return mappings
    try:
        tree = ET.parse(str(af_path))
        for item in tree.getroot().findall("item"):
            comp = item.attrib.get("component", "").strip()
            drw = item.attrib.get("drawable", "").strip().lower()
            if comp and drw:
                mappings.append((comp, drw))
    except Exception as e:
        print(f"Warning: failed to parse {af_path}: {e}")
    return mappings


def classify_icon(key: str, pkgs: list) -> str:
    low_key = key.lower()
    if any(p.startswith("com.google.") for p in pkgs) or any(h in low_key for h in GOOGLE_HINTS):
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

    # 1. Load Lawnicons (Primary - thick Nothing-friendly shapes)
    lawn_svgs = find_svgs(LAWNICONS_DIR, ("svgs",))
    lawn_af = parse_appfilter(find_appfilter(LAWNICONS_DIR))
    print(f"Found {len(lawn_svgs)} Lawnicons SVGs, {len(lawn_af)} appfilter mappings.")

    # 2. Load Arcticons (Secondary - fills in thousands of additional apps)
    arc_svgs = find_svgs(ARCTICONS_DIR, ("icons/white", "icons/black", "icons"))
    arc_af = parse_appfilter(find_appfilter(ARCTICONS_DIR))
    print(f"Found {len(arc_svgs)} Arcticons SVGs, {len(arc_af)} appfilter mappings.")

    svg_tasks = {}  # safe_key -> (svg_path, source_name)
    raw_to_safe_lawn = {}
    for f in lawn_svgs:
        raw = f.stem.lower()
        safe = sanitize_name(raw)
        if safe not in svg_tasks:
            svg_tasks[safe] = (str(f), "lawnicons")
            raw_to_safe_lawn[raw] = safe

    component_mappings = []
    seen_comp = set()
    drawable_pkgs = {}

    for comp, drw in lawn_af:
        safe = raw_to_safe_lawn.get(drw) or raw_to_safe_lawn.get(sanitize_name(drw))
        if not safe and sanitize_name(drw) in svg_tasks:
            safe = sanitize_name(drw)
        if safe and comp not in seen_comp:
            seen_comp.add(comp)
            component_mappings.append((comp, safe))
            m = re.search(r"ComponentInfo\{([^/]+)/", comp)
            if m:
                drawable_pkgs.setdefault(safe, []).append(m.group(1))

    # Fill remaining capacity up to MAX_ICONS using Arcticons mapped apps first
    arc_by_raw = {}
    for f in arc_svgs:
        raw = f.stem.lower()
        arc_by_raw.setdefault(raw, f)
        arc_by_raw.setdefault(sanitize_name(raw), f)

    arc_added = 0
    for comp, drw in arc_af:
        if comp in seen_comp:
            continue
        f = arc_by_raw.get(drw) or arc_by_raw.get(sanitize_name(drw))
        if not f:
            continue
        safe = sanitize_name(drw)
        if safe not in svg_tasks:
            if len(svg_tasks) >= MAX_ICONS:
                continue
            svg_tasks[safe] = (str(f), "arcticons")
            arc_added += 1
        seen_comp.add(comp)
        component_mappings.append((comp, safe))
        m = re.search(r"ComponentInfo\{([^/]+)/", comp)
        if m:
            drawable_pkgs.setdefault(safe, []).append(m.group(1))

    # If still under MAX_ICONS, add remaining unique Arcticons SVGs
    for f in arc_svgs:
        if len(svg_tasks) >= MAX_ICONS:
            break
        safe = sanitize_name(f.stem.lower())
        if safe not in svg_tasks:
            svg_tasks[safe] = (str(f), "arcticons")
            arc_added += 1

    print(f"Total queued SVGs: {len(svg_tasks)} (Lawnicons={len(svg_tasks) - arc_added}, Arcticons={arc_added})")

    if not svg_tasks:
        print("FATAL: Zero SVG files found! Check cloned repositories.")
        sys.exit(1)

    tasks = [(safe, path, src) for safe, (path, src) in svg_tasks.items()]
    valid_keys = set()
    failures = []

    with ProcessPoolExecutor() as pool:
        for ok, payload in pool.map(convert_single_svg, tasks, chunksize=64):
            if ok:
                valid_keys.add(payload)
            else:
                if len(failures) < 10:
                    failures.append(payload)

    print(f"Successfully generated {len(valid_keys)} Adaptive icons. Sample failures ({len(failures)} shown):")
    for msg in failures[:5]:
        print("  FAIL:", msg)

    if len(valid_keys) < 100:
        print(f"FATAL: Only {len(valid_keys)} icons generated; aborting build to avoid empty APK.")
        sys.exit(1)

    generate_masking_and_launcher_assets()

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

    latest_keys = []
    step = max(1, len(sorted_keys) // 160)
    for k in sorted_keys[::step][:160]:
        latest_keys.append(k)

    af_lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<resources>",
        '    <iconback img1="iconback" />',
        '    <iconmask img1="iconmask" />',
        '    <iconupon img1="iconupon" />',
        '    <scale factor="0.70" />',
    ]
    final_mappings = 0
    for comp, safe in component_mappings:
        if safe not in valid_keys:
            continue
        final_mappings += 1
        af_lines.append(f'    <item component="{escape(comp)}" drawable="ic_{safe}" />')
    af_lines.append("</resources>\n")
    af_xml = "\n".join(af_lines)
    (XML_DIR / "appfilter.xml").write_text(af_xml, encoding="utf-8")
    (APP_ASSETS / "appfilter.xml").write_text(af_xml, encoding="utf-8")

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

    catalog = {
        "total": len(valid_keys),
        "mapped_activities": final_mappings,
        "categories": [
            {
                "id": cid,
                "title": title,
                "icons": [{"drawable": f"ic_{k}", "label": pretty_label(k)} for k in keys],
            }
            for cid, title, keys in categories_spec
        ],
    }
    (APP_ASSETS / "icons_catalog.json").write_text(
        json.dumps(catalog, separators=(",", ":")), encoding="utf-8"
    )
    print(
        f"Catalog ready: Total={len(valid_keys)}, Latest={len(latest_keys)}, "
        f"Google={len(google_keys)}, System={len(system_keys)}, Apps={len(apps_keys)}, Mappings={final_mappings}"
    )


if __name__ == "__main__":
    main()
