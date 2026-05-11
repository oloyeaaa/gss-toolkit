"""
Tool: overlay_logo
Purpose: Composite GSS logo onto a generated infographic image
Inputs: base_image_path (str), logo_path (str), output_path (str)
Outputs: PNG file with logo composited at top-left corner
Dependencies: Pillow (pip install Pillow)
API Keys: None
"""

from PIL import Image
import sys
import json


def overlay_logo(
    base_image_path: str,
    logo_path: str,
    output_path: str,
    logo_size: int = 80,
    padding_top: int = 40,
    padding_left: int = 40
) -> dict:
    """
    Overlay the GSS logo onto a base image.

    Args:
        base_image_path: Path to the generated infographic
        logo_path: Path to the GSS logo file
        output_path: Where to save the composited image
        logo_size: Diameter of the logo in pixels (default: 80)
        padding_top: Pixels from top edge (default: 40)
        padding_left: Pixels from left edge (default: 40)

    Returns:
        dict: success (bool), data (output path or None), error (str or None)
    """
    try:
        # -- Validate inputs ----------------------------------
        if not base_image_path:
            return {"success": False, "data": None, "error": "Missing base_image_path"}
        if not logo_path:
            return {"success": False, "data": None, "error": "Missing logo_path"}
        if not output_path:
            return {"success": False, "data": None, "error": "Missing output_path"}

        # -- Open images --------------------------------------
        base = Image.open(base_image_path).convert("RGBA")
        logo = Image.open(logo_path).convert("RGBA")

        print(f"[TOOL: overlay_logo] Base image: {base.size}")
        print(f"[TOOL: overlay_logo] Logo original: {logo.size}")

        # -- Resize logo --------------------------------------
        logo = logo.resize((logo_size, logo_size), Image.LANCZOS)
        print(f"[TOOL: overlay_logo] Logo resized to: {logo.size}")

        # -- Validate position --------------------------------
        if padding_left + logo_size > base.size[0]:
            return {
                "success": False,
                "data": None,
                "error": f"Logo placement exceeds image width ({base.size[0]}px)"
            }
        if padding_top + logo_size > base.size[1]:
            return {
                "success": False,
                "data": None,
                "error": f"Logo placement exceeds image height ({base.size[1]}px)"
            }

        # -- Composite ----------------------------------------
        position = (padding_left, padding_top)
        base.paste(logo, position, logo)  # Third arg = alpha mask

        # -- Save ---------------------------------------------
        base.save(output_path, "PNG")

        print(f"[TOOL: overlay_logo] Success. Saved to {output_path}")
        return {"success": True, "data": output_path, "error": None}

    except FileNotFoundError as e:
        print(f"[TOOL: overlay_logo] File not found: {str(e)}")
        return {"success": False, "data": None, "error": f"File not found: {str(e)}"}

    except Exception as e:
        print(f"[TOOL: overlay_logo] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}


# -- Direct execution for testing -----------------------------
if __name__ == "__main__":
    if len(sys.argv) >= 4:
        result = overlay_logo(sys.argv[1], sys.argv[2], sys.argv[3])
        print(json.dumps(result, indent=2))
    elif len(sys.argv) == 2 and sys.argv[1] == "--test":
        print("[TOOL: overlay_logo] Test mode")
        print("Usage: python overlay_logo.py <base_image> <logo> <output>")
        print("Example: python overlay_logo.py infographic.png gss-logo.png output.png")
        result = {"success": True, "data": "test_mode", "error": None}
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python overlay_logo.py <base_image> <logo> <output>")
        print("  or:  python overlay_logo.py --test")
