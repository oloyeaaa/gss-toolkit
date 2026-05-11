"""
LinkedIn Chart Image Generator — GTM Signal Studio
Renders data charts as branded 1200x628 PNGs via Playwright.
Usage: python linkedin_chart_image.py --chart comparison --slug "..." --output-dir "..."
"""

import asyncio
import argparse
from pathlib import Path


def build_comparison_chart_html(theme: str = "dark") -> str:
    """Content Structure vs Citation — UK Law Firms data.
    Shows the disconnect: nearly identical content quality, wildly different citation."""

    if theme == "dark":
        bg = "#07202b"
        grid_color = "rgba(255,255,255,0.015)"
        glow_color = "rgba(241, 112, 33, 0.08)"
        text_primary = "#ffffff"
        text_secondary = "#94a3b8"
        text_muted = "#64748b"
        bar_label_color = "#ffffff"
        card_bg = "rgba(255,255,255,0.03)"
        card_border = "rgba(255,255,255,0.06)"
        brand_color = "#b4c7cf"
    else:
        bg = "#f8f7f4"
        grid_color = "rgba(7,32,43,0.04)"
        glow_color = "rgba(241, 112, 33, 0.06)"
        text_primary = "#07202b"
        text_secondary = "#3d3d3d"
        text_muted = "#6b6b6b"
        bar_label_color = "#07202b"
        card_bg = "rgba(7,32,43,0.03)"
        card_border = "rgba(7,32,43,0.08)"
        brand_color = "#6b6b6b"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@300;400;500;600;700&family=Montserrat:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    width: 1200px;
    height: 628px;
    background-color: {bg};
    font-family: 'Roboto Mono', monospace;
    overflow: hidden;
    position: relative;
  }}

  body::after {{
    content: '';
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient({grid_color} 1px, transparent 1px),
      linear-gradient(90deg, {grid_color} 1px, transparent 1px);
    background-size: 80px 80px;
    pointer-events: none;
  }}

  .accent-left {{
    position: absolute;
    left: 0; top: 0;
    width: 6px; height: 100%;
    background: #f17021;
  }}

  .accent-bottom {{
    position: absolute;
    left: 0; bottom: 0;
    width: 100%; height: 4px;
    background: linear-gradient(90deg, #f17021 0%, transparent 50%);
  }}

  .glow {{
    position: absolute;
    left: 50%; top: 50%;
    transform: translate(-50%, -50%);
    width: 600px; height: 600px;
    border-radius: 50%;
    background: radial-gradient(circle, {glow_color} 0%, transparent 70%);
    pointer-events: none;
  }}

  .brand {{
    position: absolute;
    top: 28px; left: 48px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .brand-name {{
    font-family: 'Roboto Mono', monospace;
    font-size: 12px;
    font-weight: 500;
    color: {brand_color};
    letter-spacing: 2px;
    text-transform: uppercase;
  }}

  .brand-dot {{
    width: 5px; height: 5px;
    border-radius: 50%;
    background: #f17021;
  }}

  .url {{
    position: absolute;
    bottom: 20px; right: 48px;
    font-family: 'Roboto Mono', monospace;
    font-size: 11px;
    color: rgba(241, 112, 33, 0.6);
    letter-spacing: 1px;
  }}

  .source {{
    position: absolute;
    bottom: 20px; left: 48px;
    font-family: 'Roboto Mono', monospace;
    font-size: 11px;
    color: {text_muted};
    letter-spacing: 0.5px;
  }}

  /* Chart layout */
  .chart-container {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    padding: 72px 48px 52px;
    z-index: 1;
  }}

  .chart-title {{
    font-family: 'Montserrat', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: {text_primary};
    margin-bottom: 4px;
    letter-spacing: -0.5px;
  }}

  .chart-subtitle {{
    font-family: 'Roboto Mono', monospace;
    font-size: 13px;
    color: {text_secondary};
    margin-bottom: 32px;
  }}

  .chart-body {{
    flex: 1;
    display: flex;
    gap: 40px;
    align-items: stretch;
  }}

  /* Group cards */
  .group {{
    flex: 1;
    background: {card_bg};
    border: 1px solid {card_border};
    border-radius: 12px;
    padding: 28px 32px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }}

  .group-header {{
    display: flex;
    align-items: baseline;
    gap: 12px;
    margin-bottom: 4px;
  }}

  .group-label {{
    font-family: 'Montserrat', sans-serif;
    font-size: 16px;
    font-weight: 700;
    color: {text_primary};
  }}

  .group-pct {{
    font-family: 'Roboto Mono', monospace;
    font-size: 13px;
    color: {text_muted};
  }}

  /* Bars */
  .bar-row {{
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}

  .bar-meta {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}

  .bar-label {{
    font-family: 'Roboto Mono', monospace;
    font-size: 12px;
    color: {text_secondary};
    letter-spacing: 0.5px;
  }}

  .bar-value {{
    font-family: 'Montserrat', sans-serif;
    font-size: 20px;
    font-weight: 800;
    color: {bar_label_color};
  }}

  .bar-track {{
    width: 100%;
    height: 32px;
    background: rgba(255,255,255,0.04);
    border-radius: 6px;
    overflow: hidden;
    position: relative;
  }}

  .bar-fill {{
    height: 100%;
    border-radius: 6px;
    transition: width 0.3s;
  }}

  .bar-fill.content {{
    background: linear-gradient(90deg, #3b82f6, #60a5fa);
  }}

  .bar-fill.citation {{
    background: linear-gradient(90deg, #f17021, #f59e0b);
  }}

  /* Verdict */
  .verdict {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-top: auto;
    padding-top: 8px;
  }}

  .verdict-line {{
    flex: 1;
    height: 1px;
    background: {card_border};
  }}

  .verdict-text {{
    font-family: 'Montserrat', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #f17021;
    white-space: nowrap;
    letter-spacing: 0.5px;
  }}

  /* Legend */
  .legend {{
    display: flex;
    gap: 24px;
    position: absolute;
    top: 28px;
    right: 48px;
  }}

  .legend-item {{
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  .legend-swatch {{
    width: 14px; height: 14px;
    border-radius: 3px;
  }}

  .legend-swatch.content {{ background: linear-gradient(135deg, #3b82f6, #60a5fa); }}
  .legend-swatch.citation {{ background: linear-gradient(135deg, #f17021, #f59e0b); }}

  .legend-label {{
    font-family: 'Roboto Mono', monospace;
    font-size: 11px;
    color: {text_secondary};
    letter-spacing: 0.5px;
  }}
</style>
</head>
<body>

  <div class="accent-left"></div>
  <div class="accent-bottom"></div>
  <div class="glow"></div>

  <div class="brand">
    <span class="brand-name">GTM Signal Studio</span>
    <div class="brand-dot"></div>
  </div>

  <div class="legend">
    <div class="legend-item">
      <div class="legend-swatch content"></div>
      <span class="legend-label">Content Structure</span>
    </div>
    <div class="legend-item">
      <div class="legend-swatch citation"></div>
      <span class="legend-label">Citation Presence</span>
    </div>
  </div>

  <div class="chart-container">
    <div class="chart-title">Better Websites. Worse AI Visibility.</div>
    <div class="chart-subtitle">Content Structure vs Citation Presence — 50 UK Law Firms</div>

    <div class="chart-body">

      <!-- Uncited group -->
      <div class="group">
        <div class="group-header">
          <span class="group-label">Uncited Firms</span>
          <span class="group-pct">52% of firms</span>
        </div>

        <div class="bar-row">
          <div class="bar-meta">
            <span class="bar-label">Content Structure</span>
            <span class="bar-value">22.9<span style="font-size:13px;font-weight:400;color:{text_muted}"> /25</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill content" style="width: 91.6%"></div>
          </div>
        </div>

        <div class="bar-row">
          <div class="bar-meta">
            <span class="bar-label">Citation Presence</span>
            <span class="bar-value">2.0<span style="font-size:13px;font-weight:400;color:{text_muted}"> /25</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill citation" style="width: 8%"></div>
          </div>
        </div>
      </div>

      <!-- Cited group -->
      <div class="group">
        <div class="group-header">
          <span class="group-label">Cited Firms</span>
          <span class="group-pct">48% of firms</span>
        </div>

        <div class="bar-row">
          <div class="bar-meta">
            <span class="bar-label">Content Structure</span>
            <span class="bar-value">21.6<span style="font-size:13px;font-weight:400;color:{text_muted}"> /25</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill content" style="width: 86.4%"></div>
          </div>
        </div>

        <div class="bar-row">
          <div class="bar-meta">
            <span class="bar-label">Citation Presence</span>
            <span class="bar-value">22.0<span style="font-size:13px;font-weight:400;color:{text_muted}">+ /25</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill citation" style="width: 88%"></div>
          </div>
        </div>
      </div>

    </div>

    <div class="verdict">
      <div class="verdict-line"></div>
      <span class="verdict-text">Content quality is nearly identical. Citation is not. This is a positioning problem.</span>
      <div class="verdict-line"></div>
    </div>
  </div>

  <div class="source">N=50 UK law firms — AI Visibility Benchmark 2026</div>
  <div class="url">gtmsignalstudio.com/research</div>

</body>
</html>"""


async def render_chart(slug: str, theme: str = "dark", output_dir: str = ""):
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Playwright not installed. Run: pip install playwright && playwright install chromium")
        return

    if output_dir:
        out = Path(output_dir)
    else:
        out = Path(__file__).parent.parent / "outputs" / "linkedin" / "images"
    out.mkdir(parents=True, exist_ok=True)
    output_path = out / f"{slug}.png"

    html_content = build_comparison_chart_html(theme)

    html_path = Path(__file__).parent / "_chart_temp.html"
    html_path.write_text(html_content, encoding="utf-8")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1200, "height": 628})
        await page.goto(f"file:///{html_path.as_posix()}")
        await page.wait_for_timeout(1500)
        await page.screenshot(
            path=str(output_path),
            clip={"x": 0, "y": 0, "width": 1200, "height": 628}
        )
        await browser.close()

    html_path.unlink()
    print(f"Chart image saved: {output_path}")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate LinkedIn chart image")
    parser.add_argument("--chart", default="comparison", help="Chart type")
    parser.add_argument("--slug", required=True, help="Filename slug")
    parser.add_argument("--theme", default="dark", choices=["dark", "light"])
    parser.add_argument("--output-dir", default="", help="Custom output directory")
    args = parser.parse_args()

    asyncio.run(render_chart(args.slug, args.theme, args.output_dir))
