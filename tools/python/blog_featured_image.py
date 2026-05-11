"""
Blog Featured Image Generator — GTM Signal Studio
Dimensions: 1200x630px (standard OG image / blog thumbnail)
Renders HTML to PNG via Playwright
Usage: python blog_featured_image.py --title "..." --slug "..." --date "..."
"""

import asyncio
import argparse
from pathlib import Path


def build_html(title: str, date: str, tag: str = "AI Presence", theme: str = "dark") -> str:
    if theme == "light":
        bg_color = "#f8f7f4"
        grid_color = "rgba(7,32,43,0.04)"
        brand_color = "#6b6b6b"
        title_color = "#07202b"
        author_name_color = "#07202b"
        author_title_color = "#555555"
        date_color = "#555555"
        tag_border = "rgba(241, 112, 33, 0.5)"
    else:
        bg_color = "#07202b"
        grid_color = "rgba(255,255,255,0.02)"
        brand_color = "#b4c7cf"
        title_color = "#ffffff"
        author_name_color = "#ffffff"
        author_title_color = "#8a8a8a"
        date_color = "#8a8a8a"
        tag_border = "rgba(241, 112, 33, 0.4)"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@300;400;500;600;700&family=Montserrat:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    width: 1200px;
    height: 630px;
    background-color: {bg_color};
    font-family: 'Roboto Mono', monospace;
    overflow: hidden;
    position: relative;
  }}

  /* Subtle grid overlay */
  body::after {{
    content: '';
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient({grid_color} 1px, transparent 1px),
      linear-gradient(90deg, {grid_color} 1px, transparent 1px);
    background-size: 60px 60px;
    pointer-events: none;
  }}

  /* Orange accent bar — left edge */
  .accent-bar {{
    position: absolute;
    left: 0;
    top: 0;
    width: 6px;
    height: 100%;
    background: #f17021;
  }}

  /* Bottom accent bar */
  .accent-bar-bottom {{
    position: absolute;
    left: 0;
    bottom: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(90deg, #f17021 0%, transparent 60%);
  }}

  /* Signal rings — background decoration */
  .signal-rings {{
    position: absolute;
    right: -80px;
    top: 50%;
    transform: translateY(-50%);
    opacity: 0.06;
  }}

  .ring {{
    position: absolute;
    border-radius: 50%;
    border: 1px solid #f17021;
    transform: translate(-50%, -50%);
  }}

  /* Main content */
  .container {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 56px 72px 48px 80px;
  }}

  /* Top — brand */
  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}

  .brand-name {{
    font-family: 'Roboto Mono', monospace;
    font-size: 14px;
    font-weight: 500;
    color: {brand_color};
    letter-spacing: 2px;
    text-transform: uppercase;
  }}

  .brand-dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #f17021;
  }}

  .brand-tag {{
    font-family: 'Roboto Mono', monospace;
    font-size: 12px;
    font-weight: 400;
    color: #f17021;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 4px 12px;
    border: 1px solid {tag_border};
    border-radius: 2px;
  }}

  /* Middle — title */
  .title-block {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    max-width: 820px;
    gap: 24px;
  }}

  .title {{
    font-family: 'Montserrat', sans-serif;
    font-size: 48px;
    font-weight: 700;
    color: {title_color};
    line-height: 1.2;
    letter-spacing: -1px;
  }}

  .title .highlight {{
    color: #f17021;
  }}

  .title-divider {{
    width: 64px;
    height: 3px;
    background: #f17021;
    border-radius: 2px;
  }}

  /* Bottom — author + date */
  .bottom {{
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }}

  .author {{
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}

  .author-name {{
    font-family: 'Montserrat', sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: {author_name_color};
  }}

  .author-title {{
    font-family: 'Roboto Mono', monospace;
    font-size: 12px;
    font-weight: 400;
    color: {author_title_color};
    letter-spacing: 1px;
  }}

  .meta {{
    text-align: right;
  }}

  .date {{
    font-family: 'Roboto Mono', monospace;
    font-size: 13px;
    font-weight: 400;
    color: {date_color};
    letter-spacing: 1px;
  }}

  .url {{
    font-family: 'Roboto Mono', monospace;
    font-size: 13px;
    font-weight: 400;
    color: rgba(241, 112, 33, 0.7);
    letter-spacing: 1px;
    margin-top: 4px;
  }}
</style>
</head>
<body>

  <div class="accent-bar"></div>
  <div class="accent-bar-bottom"></div>

  <!-- Signal rings decoration -->
  <div class="signal-rings">
    <div class="ring" style="width:400px;height:400px;"></div>
    <div class="ring" style="width:600px;height:600px;opacity:0.5;"></div>
    <div class="ring" style="width:800px;height:800px;opacity:0.25;"></div>
  </div>

  <div class="container">

    <!-- Top: Brand -->
    <div class="brand">
      <span class="brand-name">GTM Signal Studio</span>
      <div class="brand-dot"></div>
      <span class="brand-tag">{tag}</span>
    </div>

    <!-- Middle: Title -->
    <div class="title-block">
      <div class="title-divider"></div>
      <div class="title">{title}</div>
    </div>

    <!-- Bottom: Author + Meta -->
    <div class="bottom">
      <div class="author">
        <div class="author-name">Oloye Adeosun</div>
        <div class="author-title">Founder, GTM Signal Studio</div>
      </div>
      <div class="meta">
        <div class="date">{date}</div>
        <div class="url">gtmsignalstudio.com</div>
      </div>
    </div>

  </div>

</body>
</html>"""


async def generate_image(title: str, slug: str, date: str, tag: str = "AI Presence", theme: str = "dark", output_dir_override: str = ""):
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Playwright not installed. Run: pip install playwright && playwright install chromium")
        return

    if output_dir_override:
        output_dir = Path(output_dir_override)
    else:
        output_dir = Path(__file__).parent.parent / "outputs" / "blog-images"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{slug}.png"

    html_content = build_html(title, date, tag, theme)

    html_path = Path(__file__).parent / "_blog_image_temp.html"
    html_path.write_text(html_content, encoding="utf-8")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1200, "height": 630})
        await page.goto(f"file:///{html_path.as_posix()}")
        await page.wait_for_timeout(1500)  # wait for Google Fonts
        await page.screenshot(
            path=str(output_path),
            clip={"x": 0, "y": 0, "width": 1200, "height": 630}
        )
        await browser.close()

    html_path.unlink()
    print(f"Featured image saved: {output_path}")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate blog featured image")
    parser.add_argument("--title", required=True, help="Blog post title")
    parser.add_argument("--slug", required=True, help="URL slug (used as filename)")
    parser.add_argument("--date", required=True, help="Publication date (e.g. March 21, 2026)")
    parser.add_argument("--tag", default="AI Presence", help="Category tag")
    parser.add_argument("--theme", default="dark", choices=["dark", "light"], help="Color theme: dark (navy) or light (cream)")
    parser.add_argument("--output-dir", default="", help="Custom output directory")
    args = parser.parse_args()

    asyncio.run(generate_image(args.title, args.slug, args.date, args.tag, args.theme, args.output_dir))
