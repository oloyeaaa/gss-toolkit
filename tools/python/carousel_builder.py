"""GSS Carousel Builder.

Render a LinkedIn carousel (1080x1350) from a YAML/Markdown spec.
Each slide gets a Twitter-style header (avatar + name + blue tick + handle).

Usage:
    python carousel_builder.py path/to/spec.yaml
    python carousel_builder.py path/to/spec.md   # YAML front-matter

Output:
    outputs/carousels/<slug>/slide-01.png ... slide-06.png
    outputs/carousels/<slug>/preview.html
    outputs/carousels/<slug>/carousel.pdf
"""
from __future__ import annotations

import argparse, base64, mimetypes, re, sys, tempfile, io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", line_buffering=True)
from datetime import date
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = Path(__file__).parent / "carousel_templates"
DEFAULT_OUT = ROOT / "outputs" / "carousels"

SLIDE_TYPES = {"cover", "stat", "text", "list", "comparison", "cta"}


def load_spec(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n").lstrip("﻿")
    if path.suffix.lower() in {".yaml", ".yml"}:
        return yaml.safe_load(raw)
    # Markdown with YAML front-matter (tolerant: fenced or unfenced)
    if raw.startswith("---\n"):
        body = raw[4:]
        m = re.match(r"(.*?)\n---\s*\n?(.*)$", body, re.DOTALL)
        yaml_text = m.group(1) if m else body
    else:
        yaml_text = raw
    return yaml.safe_load(yaml_text)


def avatar_to_data_uri(path_str: str | None) -> str | None:
    if not path_str:
        return None
    p = Path(path_str)
    if not p.is_absolute():
        p = (ROOT / path_str).resolve()
    if not p.exists():
        print(f"⚠  avatar not found: {p}", file=sys.stderr)
        return None
    mime = mimetypes.guess_type(p)[0] or "image/png"
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def slugify(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", s.lower()).strip()
    return re.sub(r"[-\s]+", "-", s)[:60]


def render_carousel(spec: dict, out_dir: Path) -> list[Path]:
    slides = spec.get("slides") or []
    if not slides:
        raise ValueError("spec.slides is empty")

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    avatar_uri = avatar_to_data_uri(spec.get("avatar"))
    common = {
        "author_name": spec.get("author_name", "Oloye Adeosun"),
        "author_handle": spec.get("author_handle", "@oloye_adeosun"),
        "avatar_data_uri": avatar_uri,
        "header_meta": spec.get("header_meta", date.today().strftime("%b %Y").upper()),
        "total_pages": len(slides),
        "title": spec.get("title", "GSS Carousel"),
        "end_label": spec.get("end_label"),
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    html_paths = []

    for i, slide in enumerate(slides, start=1):
        stype = slide.get("type", "text")
        if stype not in SLIDE_TYPES:
            raise ValueError(f"slide {i}: unknown type '{stype}'. Allowed: {SLIDE_TYPES}")
        tmpl = env.get_template(f"slide-{stype}.html.j2")
        ctx = {**common, **slide, "page_num": i, "last": i == len(slides)}
        html = tmpl.render(**ctx)
        hp = out_dir / f"slide-{i:02d}.html"
        hp.write_text(html, encoding="utf-8")
        html_paths.append(hp)

    return html_paths


def screenshot_slides(html_paths: list[Path], out_dir: Path) -> list[Path]:
    pngs = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        for hp in html_paths:
            page.goto(hp.as_uri())
            page.wait_for_load_state("networkidle")
            png = out_dir / f"{hp.stem}.png"
            page.screenshot(path=str(png), full_page=False, omit_background=False)
            pngs.append(png)
            print(f"  ✓ {png.name}")
        browser.close()
    return pngs


def build_pdf(pngs: list[Path], out: Path) -> Path:
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    imgs[0].save(out, save_all=True, append_images=imgs[1:], resolution=144.0)
    return out


def build_preview(html_paths: list[Path], out_dir: Path) -> Path:
    iframes = "\n".join(
        f'<iframe src="{p.name}" width="540" height="675" style="border:1px solid #333;margin:10px;transform:scale(0.5);transform-origin:top left;"></iframe>'
        for p in html_paths
    )
    preview = out_dir / "preview.html"
    preview.write_text(
        f"<!DOCTYPE html><html><body style='background:#222;margin:0;padding:20px;display:flex;flex-wrap:wrap;'>{iframes}</body></html>",
        encoding="utf-8",
    )
    return preview


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a LinkedIn carousel from a spec.")
    ap.add_argument("spec", type=Path, help="YAML or Markdown spec file")
    ap.add_argument("--out", type=Path, default=None, help="Output directory")
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF assembly")
    args = ap.parse_args()

    spec = load_spec(args.spec)
    slug = spec.get("slug") or slugify(spec.get("title", args.spec.stem))
    out_dir = args.out or (DEFAULT_OUT / f"{date.today().isoformat()}_{slug}")
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"→ Rendering {len(spec.get('slides', []))} slides to {out_dir}")
    html_paths = render_carousel(spec, out_dir)
    pngs = screenshot_slides(html_paths, out_dir)
    build_preview(html_paths, out_dir)

    if not args.no_pdf:
        pdf = build_pdf(pngs, out_dir / "carousel.pdf")
        print(f"  ✓ {pdf.name}")

    print(f"\n✓ Done. Open: {out_dir / 'preview.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
