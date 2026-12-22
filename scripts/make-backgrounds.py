"""Make the recolored backgrounds and tinted bubbles that build-theme.py embeds.

What it does
    - Recolors the Homebrew Channel water (assets/source/background_wide.png)
      for each entry in VARIATIONS and saves it as AVIF in assets/generated/.
    - Tints the three bubble images (assets/source/bubbles/bubble1..3.png)
      for each entry in BUBBLE_TINTS and saves them as
      assets/generated/bubbles/<theme>-<n>.webp.
    - Makes the Pirate theme's skull bubbles from assets/source/pirate/skull.png.
    The source art comes from The Homebrew Channel (fail0verflow/hbc,
    GPL-2.0-or-later), except the skull, which comes from The Pirate Channel,
    a fan-made forwarder. Never edit assets/source/; change the settings here.

When to run it
    Only when the source art, VARIATIONS or BUBBLE_TINTS change. Its output
    is committed, so a normal theme build does not need it. Run
    build-theme.py afterwards so the themes pick up the new images.

    pip install "pillow>=11.3"   (the first version that writes AVIF)
    python scripts/make-backgrounds.py

Quality settings
    Backgrounds are AVIF at QUALITY (85). WebP showed its 4-pixel blocks on the
    water's soft gradients at every quality that fits in a theme. Bubbles are
    WebP at BUBBLE_QUALITY (90): lower values band around the bubble edges.
    Keep bubbles as WebP, not PNG, for the performance reason given above
    BUBBLE_TINTS.
"""

from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SOURCE = ASSETS / "source" / "background_wide.png"
OUTPUT_DIR = ASSETS / "generated"
QUALITY = 85

# The source water is hue 199 degrees. Each variation shifts the hue and can
# scale saturation and brightness.
VARIATIONS = {
    "background_wide.avif": {"hue": 199, "saturation": 1.0, "value": 1.0},
    "background_wide_pink.avif": {"hue": 330, "saturation": 0.55, "value": 1.0},
    "background_wide_red.avif": {"hue": 356, "saturation": 1.0, "value": 0.8},
    # Yellow and green are bright hues, so they are darkened for readable text.
    "background_wide_yellow.avif": {"hue": 66, "saturation": 1.0, "value": 0.85},
    "background_wide_green.avif": {"hue": 120, "saturation": 1.0, "value": 0.75},
    "background_wide_purple.avif": {"hue": 260, "saturation": 1.0, "value": 1.0},
    "background_wide_orange.avif": {"hue": 27, "saturation": 1.0, "value": 0.85},
    # Grey is darkened to charcoal, like the black HBC banner, in the theme's CSS
    # and not here. Compression drops detail in dark images, so one darkened first
    # looks blocky. Pirate uses the same image, and Midnight does this with the
    # main theme's. See dimmed_water() in build-theme.py.
    "background_wide_grey.avif": {"hue": 199, "saturation": 0.0, "value": 1.0},
    "background_wide_teal.avif": {"hue": 172, "saturation": 1.0, "value": 0.85},
    "background_wide_gold.avif": {"hue": 45, "saturation": 1.0, "value": 0.75},
    "background_wide_magenta.avif": {"hue": 300, "saturation": 1.0, "value": 0.9},
    "background_wide_indigo.avif": {"hue": 235, "saturation": 1.0, "value": 1.0},
}
SOURCE_HUE = 199


def recolor(image: Image.Image, hue: float, saturation: float, value: float) -> Image.Image:
    shift = round((hue - SOURCE_HUE) % 360 * 255 / 360)
    h, s, v = image.convert("HSV").split()
    h = h.point(lambda x: (x + shift) % 256)
    s = s.point(lambda x: min(255, round(x * saturation)))
    v = v.point(lambda x: min(255, round(x * value)))
    return Image.merge("HSV", (h, s, v)).convert("RGB")


# The bubble art (hue 201, close to the water) is tinted per color variation
# here, so themes need no per-frame CSS filter on the four full-screen bubble
# layers. Keys are theme ids without the "homebrew-channel-" prefix;
# "default" is the untinted art for the main and No Background themes.
#
# The bubbles are saved as WebP, about a third the size of the PNGs. T3 Code
# restyles the four bubble layers on every frame it draws, and each restyle
# copies every var(--bubble-n) image into the layer, so the cost grows with
# the image size. Measured in Edge: 5.3 ms per restyle with PNGs, 2.4 ms with
# WebP at quality 90, which looks the same.
BUBBLE_SOURCE = ASSETS / "source" / "bubbles"
BUBBLE_OUTPUT = OUTPUT_DIR / "bubbles"
BUBBLE_QUALITY = 90
BUBBLE_TINTS = {
    "default": None,
    "pink": (330, 0.8), "red": (356, 1.0), "yellow": (64, 1.0), "green": (120, 1.0),
    "purple": (260, 1.0), "orange": (27, 1.0), "grey": (199, 0.0), "teal": (172, 1.0),
    "gold": (45, 1.0), "magenta": (300, 1.0), "indigo": (235, 1.0),
}


def tint_bubble(image: Image.Image, hue: float, saturation: float) -> Image.Image:
    """Recolor RGBA bubble art, keeping its alpha."""
    tinted = recolor(image.convert("RGB"), hue, saturation, 1.0).convert("RGBA")
    tinted.putalpha(image.getchannel("A"))
    return tinted


# The Pirate theme swaps most bubbles for the skulls of The Pirate Channel, a
# fan-made Homebrew Channel forwarder.
SKULL_SOURCE = ASSETS / "source" / "pirate" / "skull.png"

# The skull's lines are pure white, much brighter than a bubble. These are the
# opacities of bubble 1 and bubble 2; bubble 3 is a plain grey bubble.
SKULL_OPACITY = (0.34, 0.18)


def pirate_bubbles() -> list[Image.Image]:
    skull = Image.open(SKULL_SOURCE).convert("RGBA").getchannel("A")
    bubbles = []
    for opacity in SKULL_OPACITY:
        bubble = Image.new("RGBA", skull.size, "white")
        bubble.putalpha(skull.point(lambda a: round(a * opacity)))
        bubbles.append(bubble)
    plain = Image.open(BUBBLE_SOURCE / "bubble2.png").convert("RGBA")
    return [*bubbles, tint_bubble(plain, *BUBBLE_TINTS["grey"])]


def main() -> None:
    source = Image.open(SOURCE).convert("RGB")
    for name, settings in VARIATIONS.items():
        output = OUTPUT_DIR / name
        recolor(source, **settings).save(output, "AVIF", quality=QUALITY, subsampling="4:4:4", speed=0)
        print(f"Wrote {output.name}: {output.stat().st_size} bytes.")
    BUBBLE_OUTPUT.mkdir(exist_ok=True)
    for theme, tint in BUBBLE_TINTS.items():
        for n in (1, 2, 3):
            source = Image.open(BUBBLE_SOURCE / f"bubble{n}.png").convert("RGBA")
            bubble = tint_bubble(source, *tint) if tint else source
            output = BUBBLE_OUTPUT / f"{theme}-{n}.webp"
            bubble.save(output, "WEBP", quality=BUBBLE_QUALITY, method=6)
        print(f"Wrote bubbles/{theme}-1..3.webp.")
    for n, bubble in enumerate(pirate_bubbles(), 1):
        bubble.save(BUBBLE_OUTPUT / f"pirate-{n}.webp", "WEBP", quality=BUBBLE_QUALITY, method=6)
    print("Wrote bubbles/pirate-1..3.webp.")


if __name__ == "__main__":
    main()
