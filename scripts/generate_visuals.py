"""Generate a crisp 1200x900 dark-slate architecture visual for rag-over-docs-kit."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_PATH = Path(__file__).resolve().parents[1] / "docs" / "images" / "rag_over_docs_architecture.png"
FONTS_DIR = Path("C:/Windows/Fonts")
SCALE = 2
W, H = 1200 * SCALE, 900 * SCALE

BG = (10, 16, 30)
CARD = (19, 29, 49)
BORDER = (52, 70, 99)
WHITE = (244, 247, 252)
MUTED = (165, 180, 204)
DIM = (122, 138, 165)
CYAN = (56, 189, 248)
EMERALD = (52, 211, 153)
VIOLET = (167, 139, 250)
AMBER = (251, 191, 36)
ROSE = (251, 113, 133)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size * SCALE)


def _canvas() -> Image.Image:
    gw, gh = W // 4, H // 4
    glow = Image.new("RGB", (gw, gh), BG)
    px = glow.load()
    cx, cy, rad = int(gw * 0.78), int(gh * 0.22), gw * 0.55
    for y in range(gh):
        for x in range(gw):
            t = max(0.0, 1.0 - math.hypot(x - cx, y - cy) / rad)
            s = (t * t) * 0.22
            px[x, y] = (
                int(BG[0] + (VIOLET[0] - BG[0]) * s),
                int(BG[1] + (VIOLET[1] - BG[1]) * s),
                int(BG[2] + (VIOLET[2] - BG[2]) * s),
            )
    img = glow.resize((W, H), Image.Resampling.BILINEAR)
    draw = ImageDraw.Draw(img)
    step = 32 * SCALE
    for y in range(step, H, step):
        for x in range(step, W, step):
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(26, 38, 60))
    return img


def main() -> None:
    img = _canvas()
    draw = ImageDraw.Draw(img)
    f_pill = _font("segoeuib.ttf", 14)
    f_title = _font("segoeuib.ttf", 40)
    f_sub = _font("segoeui.ttf", 19)
    f_sec = _font("segoeuib.ttf", 14)
    f_nt = _font("segoeuib.ttf", 20)
    f_ns = _font("segoeui.ttf", 15)
    f_foot = _font("segoeui.ttf", 14)

    draw.rounded_rectangle((64 * SCALE, 52 * SCALE, 490 * SCALE, 86 * SCALE), radius=17 * SCALE, fill=(32, 24, 58), outline=VIOLET, width=2)
    draw.text((84 * SCALE, 59 * SCALE), "RAG-OVER-DOCS KIT  •  CITATION-FIRST AI", font=f_pill, fill=VIOLET)

    draw.text((64 * SCALE, 108 * SCALE), "RAG Over Your Docs Pipeline", font=f_title, fill=WHITE)
    draw.text((64 * SCALE, 166 * SCALE), "Heading-aware chunking, BM25 retrieval, query-aware re-ranker & golden evals.", font=f_sub, fill=MUTED)

    stages = [
        ("1. CORPUS CHUNKER", "Markdown docs ->\nheadings + source URLs", CYAN),
        ("2. FIRST-PASS BM25", "Fast lexical recall\nover indexed chunks", VIOLET),
        ("3. QUERY RE-RANKER", "Coverage + heading +\nexact phrase boosting", AMBER),
        ("4. CITED ANSWER", "Inline [doc_id] links\nor strict refusal", EMERALD),
    ]
    start_x, fy, bw, bh, gap = 64 * SCALE, 238 * SCALE, 248 * SCALE, 128 * SCALE, 26 * SCALE
    for i, (t, s, c) in enumerate(stages):
        x0 = start_x + i * (bw + gap)
        draw.rounded_rectangle((x0, fy, x0 + bw, fy + bh), radius=14 * SCALE, fill=CARD, outline=BORDER, width=2)
        draw.rectangle((x0 + 2, fy + 16 * SCALE, x0 + 7 * SCALE, fy + bh - 16 * SCALE), fill=c)
        draw.text((x0 + 20 * SCALE, fy + 22 * SCALE), t, font=f_sec, fill=c)
        draw.text((x0 + 20 * SCALE, fy + 56 * SCALE), s, font=f_ns, fill=WHITE)
        if i < len(stages) - 1:
            ax, ay = x0 + bw + 4 * SCALE, fy + bh // 2
            draw.polygon([(ax, ay - 7 * SCALE), (ax + 18 * SCALE, ay), (ax, ay + 7 * SCALE)], fill=MUTED)

    draw.text((64 * SCALE, 412 * SCALE), "QUALITY GATES & RETRIEVAL RELIABILITY", font=f_sec, fill=CYAN)
    cards = [
        ("Citation-First Grounding", "Every answer attaches inline\n[doc_id] markdown links & URLs.\nZero unsupported claims.", EMERALD),
        ("Out-of-Corpus Refusal", "Enforces min rerank score & term\ncoverage; refuses cleanly with\n0 fabricated citations.", ROSE),
        ("CI Golden Eval Gate", "10 eval cases verify top-1 doc,\ncitation URL, exact facts, and\nabstention on every push.", VIOLET),
    ]
    cw, ch, cgap, cy = 340 * SCALE, 178 * SCALE, 26 * SCALE, 448 * SCALE
    for i, (t, s, c) in enumerate(cards):
        x0 = start_x + i * (cw + cgap)
        draw.rounded_rectangle((x0, cy, x0 + cw, cy + ch), radius=14 * SCALE, fill=CARD, outline=BORDER, width=2)
        draw.rectangle((x0 + 20 * SCALE, cy + 20 * SCALE, x0 + 86 * SCALE, cy + 26 * SCALE), fill=c)
        draw.text((x0 + 20 * SCALE, cy + 40 * SCALE), t, font=f_nt, fill=WHITE)
        draw.text((x0 + 20 * SCALE, cy + 78 * SCALE), s, font=f_ns, fill=MUTED)

    my = 678 * SCALE
    draw.rounded_rectangle((64 * SCALE, my, W - 64 * SCALE, my + 90 * SCALE), radius=12 * SCALE, fill=(14, 22, 38), outline=BORDER, width=2)
    metrics = [
        ("9 / 9", "Pytest Tests", EMERALD),
        ("10 / 10", "Golden Eval Cases", VIOLET),
        ("5 Docs", "Bundled Corpus", CYAN),
        ("0 Keys", "Runs Locally", AMBER),
    ]
    mw = (W - 128 * SCALE) // 4
    for i, (v, l, c) in enumerate(metrics):
        mx = 64 * SCALE + i * mw + 28 * SCALE
        draw.text((mx, my + 16 * SCALE), v, font=_font("segoeuib.ttf", 26), fill=c)
        draw.text((mx, my + 52 * SCALE), l, font=f_foot, fill=MUTED)

    draw.line((64 * SCALE, 840 * SCALE, W - 64 * SCALE, 840 * SCALE), fill=BORDER, width=2)
    draw.text((64 * SCALE, 852 * SCALE), "Derek Gallardo  ·  Python · Pydantic v2 · BM25 + Re-Ranker · Golden Evals", font=f_foot, fill=DIM)
    draw.text((W - 330 * SCALE, 852 * SCALE), "Zero Hallucinations  ·  MIT License", font=f_foot, fill=DIM)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.resize((1200, 900), Image.Resampling.LANCZOS).save(OUT_PATH, format="PNG", optimize=True)
    print(f"Generated: {OUT_PATH}")


if __name__ == "__main__":
    main()
