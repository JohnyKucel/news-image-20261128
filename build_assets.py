#!/usr/bin/env python3
"""
Pre-renders all tiles for the news image broadsheet.
Uses Pillow only. Deterministic: fixed seed for any grain (seed 20261128).
Outputs PNG tiles to assets/
"""

import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Deterministic seed for any randomness
random.seed(20261128)

# Palette
PAPER = (241, 236, 224)
INK = (17, 17, 17)
RED = (176, 30, 30)
TEAL = (46, 125, 107)
NAVY = (31, 78, 121)
GOLD = (183, 121, 31)
GREEN = (46, 125, 60)
PURPLE = (125, 60, 152)
ORANGE = (211, 84, 0)
GOLD_DARK = (196, 154, 20)
GREY = (85, 85, 85)
WHITE = (255, 255, 255)

# Region colors
REGION_COLORS = {
    "ASIA-PACIFIC": TEAL,
    "EUROPE": NAVY,
    "MIDDLE EAST": PURPLE,
    "AMERICAS": RED,
    "AFRICA": GOLD,
    "SOUTH ASIA": ORANGE,
    "CRYPTO": GREEN,
    "MARKETS": GREY,
}

# Badge colors
BADGE_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "REPORTED": GOLD_DARK,
    "CLAIM": RED,
}

# Font paths
FONT_DIR = "/usr/share/fonts/truetype/liberation/"
SERIF_BOLD = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
SERIF_REGULAR = os.path.join(FONT_DIR, "LiberationSerif-Regular.ttf")
SERIF_ITALIC = os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf")
SANS_REGULAR = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")

# Output directory
ASSETS_DIR = Path("/home/hatch/workspace/makefun/news-image-20261128/assets")
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def load_font(path, size):
    """Load a font with fallback."""
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def draw_text_wrapped(draw, text, font, x, y, max_width, fill, line_height=None, align="left"):
    """Draw wrapped text, returns final y position."""
    if line_height is None:
        line_height = font.size * 1.4

    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))

    for i, line in enumerate(lines):
        line_y = y + i * line_height
        if align == "center":
            bbox = draw.textbbox((0, 0), line, font=font)
            line_x = x + (max_width - (bbox[2] - bbox[0])) // 2
        elif align == "right":
            bbox = draw.textbbox((0, 0), line, font=font)
            line_x = x + max_width - (bbox[2] - bbox[0])
        else:
            line_x = x
        draw.text((line_x, line_y), line, font=font, fill=fill)

    return y + len(lines) * line_height


def create_masthead():
    """Masthead tile: 984x100 at (20,10)"""
    img = Image.new("RGBA", (984, 100), PAPER)
    draw = ImageDraw.Draw(img)

    # Nameplate
    font_name = load_font(SERIF_BOLD, 28)
    draw.text((0, 0), "THE WORLD IN ONE DAY", font=font_name, fill=INK)

    # Giant date
    font_date = load_font(SERIF_BOLD, 48)
    draw.text((0, 38), "SATURDAY 28 NOVEMBER 2026", font=font_date, fill=INK)

    # Kicker
    font_kicker = load_font(SANS_REGULAR, 12)
    draw.text((0, 86), "EVERY ONE DATED 28 NOVEMBER 2026", font=font_kicker, fill=INK)

    # Subline
    font_sub = load_font(SANS_REGULAR, 10)
    draw.text((700, 86), "35 STORIES · 8 REGIONS", font=font_sub, fill=INK)

    img.save(ASSETS_DIR / "masthead.png")


def create_regions_bar():
    """Regions bar: 984x22 at (20,112)"""
    img = Image.new("RGBA", (984, 22), PAPER)
    draw = ImageDraw.Draw(img)

    regions = [
        ("AMERICAS", 5),
        ("EUROPE", 6),
        ("MIDDLE EAST", 5),
        ("AFRICA", 2),
        ("ASIA-PACIFIC", 5),
        ("SOUTH ASIA", 2),
        ("CRYPTO", 7),
        ("MARKETS", 3),
    ]

    font = load_font(SANS_BOLD, 10)
    x = 0
    for region, count in regions:
        color = REGION_COLORS[region]
        text = f"{region} {count}"
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0] + 16
        # Background
        draw.rectangle([x, 0, x + w, 22], fill=color)
        # Text
        draw.text((x + 8, 4), text, font=font, fill=WHITE)
        x += w + 4

    img.save(ASSETS_DIR / "regions_bar.png")


def create_utc_strip():
    """UTC strip: 984x20 at (20,134)"""
    img = Image.new("RGBA", (984, 20), PAPER)
    draw = ImageDraw.Draw(img)

    font = load_font(SANS_REGULAR, 9)
    font_bold = load_font(SANS_BOLD, 9)

    # Tick marks and times
    times = ["00", "04", "08", "12", "16", "20", "24"]
    x_positions = [0, 140, 280, 420, 560, 700, 840]

    for i, (t, x) in enumerate(zip(times, x_positions)):
        draw.text((x, 2), t, font=font_bold, fill=INK)
        if i < len(times) - 1:
            draw.text((x + 18, 2), "UTC", font=font, fill=INK)

    # "ALL TIMES UTC"
    draw.text((880, 2), "ALL TIMES UTC", font=font_bold, fill=INK)

    # Timed beats (from research.md only)
    # crypto snapshot 06:50 UTC
    # Macy's parade steps off Saturday morning
    # Taiwan counts complete late evening
    beats_font = load_font(SANS_REGULAR, 8)
    draw.text((100, 10), "• 06:50 crypto snapshot", font=beats_font, fill=INK)
    draw.text((300, 10), "• morning Macy's parade", font=beats_font, fill=INK)
    draw.text((500, 10), "• late evening Taiwan counts", font=beats_font, fill=INK)

    img.save(ASSETS_DIR / "utc_strip.png")


def create_lead_card(index, place, region, confidence, source, headline, deck, illo_key):
    """Create a lead row card: 324x200"""
    img = Image.new("RGBA", (324, 200), PAPER)
    draw = ImageDraw.Draw(img)

    color = REGION_COLORS[region]

    # Layout constants
    CARD_W, CARD_H = 324, 200
    ILLO_BAND_H = 36
    ILLO_BAND_Y = CARD_H - ILLO_BAND_H - 14  # 14px gap above source line
    TEXT_ZONE_BOTTOM = ILLO_BAND_Y - 4       # 4px gap above illustration band
    SOURCE_Y = CARD_H - 14

    # Region color bar at top
    draw.rectangle([0, 0, CARD_W, 4], fill=color)

    # Badge
    badge_color = BADGE_COLORS[confidence]
    font_badge = load_font(SANS_BOLD, 8)
    badge_text = confidence
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0] + 8
    draw.rectangle([8, 8, 8 + bw, 20], fill=badge_color)
    draw.text((12, 9), badge_text, font=font_badge, fill=WHITE)

    # Place/Region
    font_place = load_font(SANS_REGULAR, 9)
    draw.text((8, 24), f"{place} · {region}", font=font_place, fill=GREY)

    # Headline
    font_headline = load_font(SERIF_BOLD, 16)
    draw_text_wrapped(draw, headline, font_headline, 8, 38, CARD_W - 16, INK, line_height=20)

    # Deck - constrained to text zone above illustration band
    font_deck = load_font(SERIF_REGULAR, 11)
    deck_max_y = TEXT_ZONE_BOTTOM
    draw_text_wrapped(draw, deck, font_deck, 8, 110, CARD_W - 16, INK, line_height=15)

    # Source
    font_source = load_font(SANS_REGULAR, 8)
    draw.text((8, SOURCE_Y), f"Source: {source}", font=font_source, fill=GREY)

    # Illustration band at bottom - full width, fixed height
    illo_x = 0
    illo_y = ILLO_BAND_Y
    illo_w = CARD_W
    illo_h = ILLO_BAND_H
    draw_illustration(draw, illo_key, illo_x, illo_y, illo_w, illo_h, color)

    img.save(ASSETS_DIR / f"lead_{index}.png")


def create_mid_card(index, place, region, confidence, source, headline, deck, illo_key):
    """Create a mid row card: 190x172"""
    img = Image.new("RGBA", (190, 172), PAPER)
    draw = ImageDraw.Draw(img)

    color = REGION_COLORS[region]

    # Layout constants
    CARD_W, CARD_H = 190, 172
    ILLO_BAND_H = 30
    ILLO_BAND_Y = CARD_H - ILLO_BAND_H - 12  # 12px gap above source line
    TEXT_ZONE_BOTTOM = ILLO_BAND_Y - 4       # 4px gap above illustration band
    SOURCE_Y = CARD_H - 12

    # Region color bar at top
    draw.rectangle([0, 0, CARD_W, 3], fill=color)

    # Badge
    badge_color = BADGE_COLORS[confidence]
    font_badge = load_font(SANS_BOLD, 7)
    badge_text = confidence
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0] + 6
    draw.rectangle([6, 6, 6 + bw, 16], fill=badge_color)
    draw.text((9, 7), badge_text, font=font_badge, fill=WHITE)

    # Place/Region
    font_place = load_font(SANS_REGULAR, 8)
    draw.text((6, 20), f"{place} · {region}", font=font_place, fill=GREY)

    # Headline
    font_headline = load_font(SERIF_BOLD, 11)
    draw_text_wrapped(draw, headline, font_headline, 6, 32, CARD_W - 12, INK, line_height=14)

    # Deck - constrained to text zone above illustration band
    font_deck = load_font(SERIF_REGULAR, 9)
    draw_text_wrapped(draw, deck, font_deck, 6, 90, CARD_W - 12, INK, line_height=12)

    # Source
    font_source = load_font(SANS_REGULAR, 7)
    draw.text((6, SOURCE_Y), f"Source: {source}", font=font_source, fill=GREY)

    # Illustration band at bottom - full width, fixed height
    illo_x = 0
    illo_y = ILLO_BAND_Y
    illo_w = CARD_W
    illo_h = ILLO_BAND_H
    draw_illustration(draw, illo_key, illo_x, illo_y, illo_w, illo_h, color)

    img.save(ASSETS_DIR / f"mid_{index}.png")


def create_low_card(index, place, region, confidence, source, headline, deck, illo_key):
    """Create a low row card: 190x172"""
    img = Image.new("RGBA", (190, 172), PAPER)
    draw = ImageDraw.Draw(img)

    color = REGION_COLORS[region]

    # Layout constants
    CARD_W, CARD_H = 190, 172
    ILLO_BAND_H = 30
    ILLO_BAND_Y = CARD_H - ILLO_BAND_H - 12  # 12px gap above source line
    TEXT_ZONE_BOTTOM = ILLO_BAND_Y - 4       # 4px gap above illustration band
    SOURCE_Y = CARD_H - 12

    # Region color bar at top
    draw.rectangle([0, 0, CARD_W, 3], fill=color)

    # Badge
    badge_color = BADGE_COLORS[confidence]
    font_badge = load_font(SANS_BOLD, 7)
    badge_text = confidence
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0] + 6
    draw.rectangle([6, 6, 6 + bw, 16], fill=badge_color)
    draw.text((9, 7), badge_text, font=font_badge, fill=WHITE)

    # Place/Region
    font_place = load_font(SANS_REGULAR, 8)
    draw.text((6, 20), f"{place} · {region}", font=font_place, fill=GREY)

    # Headline
    font_headline = load_font(SERIF_BOLD, 11)
    draw_text_wrapped(draw, headline, font_headline, 6, 32, CARD_W - 12, INK, line_height=14)

    # Deck - constrained to text zone above illustration band
    font_deck = load_font(SERIF_REGULAR, 9)
    draw_text_wrapped(draw, deck, font_deck, 6, 90, CARD_W - 12, INK, line_height=12)

    # Source
    font_source = load_font(SANS_REGULAR, 7)
    draw.text((6, SOURCE_Y), f"Source: {source}", font=font_source, fill=GREY)

    # Illustration band at bottom - full width, fixed height
    illo_x = 0
    illo_y = ILLO_BAND_Y
    illo_w = CARD_W
    illo_h = ILLO_BAND_H
    draw_illustration(draw, illo_key, illo_x, illo_y, illo_w, illo_h, color)

    img.save(ASSETS_DIR / f"low_{index}.png")


def create_also_on_tile():
    """ALSO ON tile: 652x156 at (352,742) - two columns of 11 with inline sources"""
    img = Image.new("RGBA", (652, 156), PAPER)
    draw = ImageDraw.Draw(img)

    items = [
        ("MEXICO CITY", "UN rapporteur Albanese arrives to hero's welcome", "Reuters / AP"),
        ("LIMA", "Peru minister: helicopter rotor may have struck a tree", "AFP"),
        ("IOWA", "EPA water tests show no lead after explosives blast", "Reuters"),
        ("PARIS", "France protests draw 44,500 as turnout falls sharply", "Reuters"),
        ("MADRID", "Spain enters reflection day before Sunday snap vote", "El Constitucional"),
        ("CANARY ISLANDS", "Migrant-boat death toll confirmed at 14", "AFP"),
        ("BRENTFORD", "Brentford thrash Manchester United 4-0", "Reuters"),
        ("TWICKENHAM", "Wales beat Japan 40-10 to finish autumn on a high", "Reuters"),
        ("PARIS", "Eight countries urge Palestinian Authority to vote by early 2027", "Reuters"),
        ("TEHRAN", "Iran urges Iraq to reject US interference in trade", "Reuters"),
        ("JUBA", "South Sudan extends voter registration to 5 December", "Radio Generation Kenya"),
        ("KHARTOUM", "More than 383,000 forced to flee in Sudan's Kordofan", "PANA"),
        ("SEOUL", "Seoul tracks signs Kim Jong Un may travel to China", "Daily Digest"),
        ("BEIJING", "Budget down jackets sell as premium brands struggle", "Reuters"),
        ("NEW DELHI", "India inflation may pick up, government report says", "Reuters"),
        ("SOLANA", "Solana tells all Agave validators to upgrade to v4.4.2", "Blockchainreporter"),
        ("CRYPTO", "Samani-linked wallet unstakes 528,000 SOL, sells $10.3m", "Gate News"),
        ("CRYPTO", "Bitcoin ETF outflows stretch to eight sessions; Nov total $5.78bn", "Coinotag"),  # shortened from "Coinotag / Farside"
        ("CRYPTO", "Crypto ETFs shed $1.94bn in the holiday week", "EthNews"),
        ("CRYPTO", "Fear & Greed 10: Extreme Fear, 16th straight day", "Alternative.me"),
        ("NEW YORK", "US stocks rally; gold jumps, Brent falls", "Horizon"),
        ("TORONTO", "Blue Jays agree record $115m deal with reliever Morejon", "Reuters / ESPN"),
    ]

    font_place = load_font(SANS_BOLD, 8)
    font_headline = load_font(SERIF_REGULAR, 8)
    font_source = load_font(SANS_REGULAR, 7)

    col_width = 320
    row_height = 13
    x_start = [6, 332]
    y_start = 6

    for i, (place, headline, source) in enumerate(items):
        col = i // 11
        row = i % 11
        x = x_start[col]
        y = y_start + row * row_height

        # Place
        draw.text((x, y), place, font=font_place, fill=INK)
        place_w = draw.textbbox((0, 0), place, font=font_place)[2]

        # Headline with inline source - truncate to fit one line
        # Available width = col_width - place_w - 4 (gap) - 4 (margin)
        avail_w = col_width - place_w - 8
        headline_text = "— " + headline + " (" + source + ")"

        # Truncate if needed
        bbox = draw.textbbox((0, 0), headline_text, font=font_headline)
        text_w = bbox[2] - bbox[0]
        if text_w > avail_w:
            # Binary search for max length
            lo, hi = 0, len(headline_text)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                test = headline_text[:mid] + "…"
                bbox = draw.textbbox((0, 0), test, font=font_headline)
                if bbox[2] - bbox[0] <= avail_w:
                    lo = mid
                else:
                    hi = mid - 1
            headline_text = headline_text[:lo] + "…"

        draw.text((x + place_w + 4, y), headline_text, font=font_headline, fill=INK)

    img.save(ASSETS_DIR / "also_on.png")


def create_map_tile():
    """Map tile: 320x156 at (20,742) - world map with plain colored pins and continents"""
    img = Image.new("RGBA", (320, 156), PAPER)
    draw = ImageDraw.Draw(img)

    # Layout: map area (top 122px) + legend reserve (bottom 34px)
    MAP_H = 122
    LEGEND_Y = MAP_H + 4  # 126
    LEGEND_H = 34

    # Draw simple continent polygons (filled, darker than paper)
    # Coordinates approximate a Robinson-like projection within 300x122
    CONTINENT_FILL = (180, 170, 150, 255)  # Visible but subtle

    # North America
    draw.polygon([
        (20, 15), (55, 10), (65, 25), (60, 45), (40, 50), (25, 35), (15, 25)
    ], fill=CONTINENT_FILL, outline=INK)

    # South America
    draw.polygon([
        (40, 50), (55, 50), (60, 70), (50, 95), (40, 100), (35, 80)
    ], fill=CONTINENT_FILL, outline=INK)

    # Europe
    draw.polygon([
        (130, 10), (160, 10), (170, 25), (165, 35), (145, 35), (130, 25)
    ], fill=CONTINENT_FILL, outline=INK)

    # Africa
    draw.polygon([
        (145, 35), (165, 35), (170, 60), (165, 85), (150, 100), (135, 80), (130, 55), (135, 40)
    ], fill=CONTINENT_FILL, outline=INK)

    # Asia (simplified - large)
    draw.polygon([
        (170, 10), (260, 10), (270, 25), (275, 40), (270, 55), (250, 65),
        (230, 60), (200, 55), (185, 45), (170, 35)
    ], fill=CONTINENT_FILL, outline=INK)

    # Australia
    draw.polygon([
        (230, 85), (255, 85), (260, 100), (250, 110), (235, 105), (225, 95)
    ], fill=CONTINENT_FILL, outline=INK)

    # Pins: colored dots by region (on top of continents)
    # Approximate positions for each region's stories
    pins = [
        # Americas stories (5) - red
        (40, 35), (50, 45), (45, 30), (55, 55), (60, 65),
        # Europe stories (6) - navy
        (140, 20), (150, 22), (160, 18), (145, 28), (155, 24), (135, 26),
        # Middle East (5) - purple
        (190, 35), (200, 32), (195, 38), (205, 35), (185, 36),
        # Africa (2) - gold
        (150, 65), (160, 70),
        # Asia-Pacific (5) - teal
        (260, 25), (270, 32), (280, 28), (265, 38), (275, 22),
        # South Asia (2) - orange
        (220, 38), (230, 35),
        # Crypto (7) - green (distributed)
        (80, 15), (100, 18), (120, 15), (90, 22), (110, 25), (130, 18), (100, 12),
        # Markets (3) - grey
        (60, 15), (70, 12), (55, 18),
    ]

    for (x, y), color in zip(pins,
        [RED]*5 + [NAVY]*6 + [PURPLE]*5 + [GOLD]*2 + [TEAL]*5 + [ORANGE]*2 + [GREEN]*7 + [GREY]*3):
        draw.ellipse([x-3, y-3, x+3, y+3], fill=color, outline=(255,255,255,200))

    # Map frame
    draw.rectangle([10, 10, 310, MAP_H], outline=INK, width=1)

    # HOW SURE legend at bottom - 2 lines wrapped to fit 34px
    font_legend = load_font(SANS_REGULAR, 7.5)
    font_legend_bold = load_font(SANS_BOLD, 7.5)

    draw.text((10, LEGEND_Y), "HOW SURE:", font=font_legend_bold, fill=INK)
    # Line 1: CONFIRMED + OFFICIAL
    draw.text((10, LEGEND_Y + 11), "CONFIRMED — two or more sources · OFFICIAL — named authority", font=font_legend, fill=INK)
    # Line 2: REPORTED + CLAIM
    draw.text((10, LEGEND_Y + 20), "REPORTED — attributed, single source · CLAIM — unverified claim", font=font_legend, fill=INK)

    img.save(ASSETS_DIR / "map.png")


def create_numbers_strip():
    """Numbers strip: 984x38 at (20,700)"""
    img = Image.new("RGBA", (984, 38), PAPER)
    draw = ImageDraw.Draw(img)

    font_label = load_font(SANS_BOLD, 9)
    font_numbers = load_font(SERIF_BOLD, 13)
    font_desc = load_font(SANS_REGULAR, 8)

    draw.text((0, 0), "THE DAY IN NUMBERS", font=font_label, fill=INK)

    numbers = [
        ("$13.1bn", "record Black Friday online spending"),
        ("1,246", "drones Russia claims downed"),
        ("-50%", "WLFI overnight crash"),
        ("$5.78bn", "November Bitcoin ETF outflows"),
        ("10", "Fear & Greed, Extreme Fear"),
        ("383,000+", "forced to flee in Kordofan"),
        ("7,434,677", "Taiwan nuclear yes votes"),
        ("49", "Victoria seats won by coalition"),
    ]

    # First pass: measure all items
    items = []
    for num, desc in numbers:
        num_w = draw.textbbox((0, 0), num, font=font_numbers)[2]
        desc_text = "— " + desc
        desc_w = draw.textbbox((0, 0), desc_text, font=font_desc)[2]
        items.append((num, desc, num_w, desc_w))

    # Calculate total width needed and available space after label
    label_w = draw.textbbox((0, 0), "THE DAY IN NUMBERS", font=font_label)[2]
    x_start = label_w + 16  # Start after label + gap
    available = 984 - x_start - 8  # Leave 8px margin at right (end at x <= 978)

    # If too wide, reduce fonts and gap iteratively
    gap = 8
    while True:
        items = []
        for num, desc in numbers:
            num_w = draw.textbbox((0, 0), num, font=font_numbers)[2]
            desc_text = "— " + desc
            desc_w = draw.textbbox((0, 0), desc_text, font=font_desc)[2]
            items.append((num, desc, num_w, desc_w))

        total_needed = sum(item[2] + item[3] for item in items) + (len(items) - 1) * gap
        if total_needed <= available or (font_numbers.size <= 8 and font_desc.size <= 5 and gap <= 4):
            break
        # Reduce fonts and gap
        if font_numbers.size > 8:
            font_numbers = load_font(SERIF_BOLD, font_numbers.size - 1)
        if font_desc.size > 5:
            font_desc = load_font(SANS_REGULAR, font_desc.size - 1)
        if gap > 4:
            gap -= 1

    # Draw label
    draw.text((0, 0), "THE DAY IN NUMBERS", font=font_label, fill=INK)

    # Draw items
    x = x_start
    for i, (num, desc, num_w, desc_w) in enumerate(items):
        draw.text((x, 19), num, font=font_numbers, fill=RED)
        x += num_w + 4
        draw.text((x, 21), "— " + desc, font=font_desc, fill=INK)
        x += desc_w
        if i < len(items) - 1:
            x += gap

    # Assert final position doesn't exceed 978 (right edge of tile content)
    assert x <= 978, f"Numbers strip overflows: ends at x={x}"

    img.save(ASSETS_DIR / "numbers_strip.png")


def create_crypto_band():
    """Crypto band: 984x28 at (20,902)"""
    img = Image.new("RGBA", (984, 28), PAPER)
    draw = ImageDraw.Draw(img)

    font = load_font(SANS_BOLD, 10)
    font_small = load_font(SANS_REGULAR, 9)

    draw.text((0, 4), "CRYPTO NEWS", font=font, fill=GREEN)
    draw.text((120, 4), "| BTC about $59,750 -3.3% · ETH about $1,657 -4.7% · SOL about $71.30 -2.6% · XRP about $0.945 · Fear & Greed 10 — Extreme Fear · November worst month since June 2022", font=font_small, fill=INK)

    img.save(ASSETS_DIR / "crypto_band.png")


def create_date_check_box():
    """DATE CHECK box: 984x58 at (20,934) - red background"""
    img = Image.new("RGBA", (984, 58), RED)
    draw = ImageDraw.Draw(img)

    font = load_font(SANS_REGULAR, 8)
    font_bold = load_font(SANS_BOLD, 12)  # Larger header

    # Header
    draw.text((8, 2), "DATE CHECK — LEFT OUT ON PURPOSE:", font=font_bold, fill=WHITE)

    items = [
        "China stocks surge — 27 Nov, led yesterday's paper",
        "Germany passes €556bn budget — 27 Nov",
        "OpenAI countersues Apple — 27 Nov",
        "Zelensky BBC interview — 27 Nov",
        "Kenya cult verdict — 27 Nov",
        "US Air Force Cloud One hack — 27 Nov",
        "Costa Rica bars Albanese — 27 Nov, only the Mexico arrival is today",
        "Macy's parade CANCELLED — wrong, postponed to today",
        "Kuwait drone attack — 26 Nov",
        "COP31 collapse — 22 Nov",
        "Hong Kong fire — Nov 2025, not new",
        "BTC $93k — stale page; real price about $59,750",
    ]

    # Layout: 3 columns x 4 rows = 12 items
    # Header at y=2 (height ~14), then 4 rows with leading 11 = 44, total ~58
    # Measure each column's widest line and place so 3rd column ends at x <= 978
    font = load_font(SANS_REGULAR, 8)
    font_bold = load_font(SANS_BOLD, 12)

    # Header
    draw.text((8, 2), "DATE CHECK — LEFT OUT ON PURPOSE:", font=font_bold, fill=WHITE)

    items = [
        "China stocks surge — 27 Nov, led yesterday's paper",
        "Germany passes €556bn budget — 27 Nov",
        "OpenAI countersues Apple — 27 Nov",
        "Zelensky BBC interview — 27 Nov",
        "Kenya cult verdict — 27 Nov",
        "US Air Force Cloud One hack — 27 Nov",
        "Costa Rica bars Albanese — 27 Nov, only the Mexico arrival is today",
        "Macy's parade CANCELLED — wrong, postponed to today",
        "Kuwait drone attack — 26 Nov",
        "COP31 collapse — 22 Nov",
        "Hong Kong fire — Nov 2025, not new",
        "BTC $93k — stale page; real price about $59,750",
    ]

    # Calculate column widths based on longest item in each column
    col_items = [[items[i] for i in range(len(items)) if i // 4 == c] for c in range(3)]
    col_widths = []
    for c in range(3):
        max_w = 0
        for item in col_items[c]:
            w = draw.textbbox((0, 0), item, font=font)[2]
            max_w = max(max_w, w)
        col_widths.append(max_w + 8)  # add padding

    # Position columns so 3rd column ends at x <= 978
    total_cols_w = sum(col_widths)
    x_start = 8
    available = 978 - x_start
    if total_cols_w > available:
        # Scale down proportionally
        scale = available / total_cols_w
        col_widths = [int(w * scale) for w in col_widths]

    y_start = 16
    row_height = 11
    x_positions = [x_start]
    for i in range(1, 3):
        x_positions.append(x_positions[-1] + col_widths[i-1])

    for i, item in enumerate(items):
        col = i // 4
        row = i % 4
        x = x_positions[col]
        y = y_start + row * row_height
        draw.text((x, y), item, font=font, fill=WHITE)

    # Verify 3rd column ends within bounds
    last_col_end = x_positions[2] + col_widths[2]
    assert last_col_end <= 978, f"Date check 3rd column overflows: ends at x={last_col_end}"

    img.save(ASSETS_DIR / "date_check.png")


def create_footer():
    """Footer: 984x14 at (20,996)"""
    img = Image.new("RGBA", (984, 14), PAPER)
    draw = ImageDraw.Draw(img)

    font = load_font(SANS_REGULAR, 8)

    draw.text((0, 1), "THE WORLD IN ONE DAY · SATURDAY 28 NOVEMBER 2026 · SOURCES: REUTERS · AP · AFP • FOCUS TAIWAN • ABC • MSF • COINGECKO • FINNHUB", font=font, fill=INK)

    img.save(ASSETS_DIR / "footer.png")


def draw_illustration(draw, illo_key, x, y, w, h, color):
    """Draw flat-geometric illustration based on key, scaled to fit the band.

    The illustration band is now full width (w = card width) and small height (h = 30 or 36).
    All illustrations are scaled to fit within this horizontal band.
    """
    import math

    # Center the illustration in the band
    cx = x + w // 2
    cy = y + h // 2

    # Scale factor - use the smaller of width/height to fit
    scale = min(w / 100, h / 30)  # Base reference size

    def sx(v): return int(v * scale)
    def sy(v): return int(v * scale)

    # All illustrations are flat geometric, no human figures, no faces
    if illo_key == "ballot-box":
        # Taiwan ballot box - horizontal layout
        box_w, box_h = sx(40), sy(24)
        draw.rectangle([cx - box_w//2, cy - box_h//2, cx + box_w//2, cy + box_h//2], outline=color, width=2)
        # Slot on top
        draw.rectangle([cx - 3, cy - box_h//2 - sy(6), cx + 3, cy - box_h//2], fill=color)
        # Checkmark inside
        draw.rectangle([cx - sx(6), cy - 2, cx + sx(6), cy + 2], fill=color)
    elif illo_key == "crash-chart":
        # Crash chart - horizontal downward trend with bars
        points = [
            (cx - sx(40), cy - sy(8)),
            (cx - sx(15), cy - sy(2)),
            (cx + sx(10), cy + sy(4)),
            (cx + sx(40), cy + sy(12))
        ]
        for i in range(len(points)-1):
            draw.line([points[i], points[i+1]], fill=RED, width=2)
        # Small bars at bottom
        for i in range(4):
            bx = cx - sx(35) + i * sx(20)
            bh = [sy(4), sy(6), sy(10), sy(14)][i]
            draw.rectangle([bx, cy + sy(12) - bh, bx + sx(12), cy + sy(12)], fill=RED)
    elif illo_key == "parliament-seats":
        # Parliament seats - horizontal colored blocks
        block_w = sx(10)
        for i in range(8):
            bx = cx - sx(40) + i * (block_w + sx(2))
            draw.rectangle([bx, cy - sy(6), bx + block_w, cy + sy(6)], fill=TEAL if i < 5 else NAVY)
    elif illo_key == "shopping-bag":
        # Shopping bag - horizontal
        bag_w, bag_h = sx(36), sy(20)
        draw.rectangle([cx - bag_w//2, cy - bag_h//2, cx + bag_w//2, cy + bag_h//2], outline=color, width=2)
        # Handles
        draw.line([cx - bag_w//2, cy - bag_h//2, cx - sx(6), cy - bag_h//2 - sy(6)], fill=color, width=2)
        draw.line([cx + bag_w//2, cy - bag_h//2, cx + sx(6), cy - bag_h//2 - sy(6)], fill=color, width=2)
    elif illo_key == "drones-radar":
        # Radar - simplified horizontal
        # Concentric arcs
        for r in [sx(6), sx(12), sx(18)]:
            draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=1)
        # 4 dots (simplified)
        for angle in [45, 135, 225, 315]:
            rad = math.radians(angle)
            dx = int(sx(15) * math.cos(rad))
            dy = int(sx(15) * math.sin(rad))
            draw.ellipse([cx+dx-2, cy+dy-2, cx+dx+2, cy+dy+2], fill=RED)
    elif illo_key == "clinic-cross":
        # Medical cross - centered
        arm = sx(10)
        thick = sx(3)
        draw.rectangle([cx - thick//2, cy - arm, cx + thick//2, cy + arm], fill=RED)
        draw.rectangle([cx - arm, cy - thick//2, cx + arm, cy + thick//2], fill=RED)
    elif illo_key == "shield-missile":
        # Shield - simplified horizontal
        shield_pts = [
            (cx, cy - sy(10)),
            (cx + sx(15), cy - sy(4)),
            (cx + sx(15), cy + sy(4)),
            (cx, cy + sy(10)),
            (cx - sx(15), cy + sy(4)),
            (cx - sx(15), cy - sy(4))
        ]
        draw.polygon(shield_pts, outline=color, width=2)
        # Missile line
        draw.line([cx, cy, cx + sx(15), cy - sy(8)], fill=RED, width=2)
    elif illo_key == "schoolhouse":
        # School building - horizontal
        draw.rectangle([cx - sx(20), cy - sy(4), cx + sx(20), cy + sy(10)], outline=color, width=2)
        draw.polygon([(cx - sx(20), cy - sy(4)), (cx, cy - sy(12)), (cx + sx(20), cy - sy(4))], outline=color, width=2)
        # Windows
        for i in range(3):
            wx = cx - sx(16) + i * sx(12)
            draw.rectangle([wx, cy - sy(2), wx + sx(8), cy + sy(6)], fill=color)
    elif illo_key == "scales":
        # Scales of justice - horizontal
        draw.line([cx - sx(18), cy, cx + sx(18), cy], fill=color, width=2)
        draw.line([cx, cy - sy(10), cx, cy], fill=color, width=2)
        draw.polygon([(cx - sx(12), cy - sy(10)), (cx + sx(12), cy - sy(10)), (cx, cy - sy(16))], fill=color)
        draw.polygon([(cx - sx(12), cy), (cx + sx(12), cy), (cx, cy + sy(6))], fill=color)
    elif illo_key == "two-pillars":
        # Two pillars
        p_w, p_h = sx(14), sy(18)
        # Left pillar
        draw.rectangle([cx - sx(30) - p_w//2, cy - p_h//2, cx - sx(30) + p_w//2, cy + p_h//2], fill=color)
        draw.rectangle([cx - sx(30) - sx(8), cy - p_h//2 - sy(6), cx - sx(30) + sx(8), cy - p_h//2], fill=color)
        # Right pillar
        draw.rectangle([cx + sx(30) - p_w//2, cy - p_h//2, cx + sx(30) + p_w//2, cy + p_h//2], fill=color)
        draw.rectangle([cx + sx(30) - sx(8), cy - p_h//2 - sy(6), cx + sx(30) + sx(8), cy - p_h//2], fill=color)
    elif illo_key == "mountains-village":
        # Mountains - horizontal row
        for i in range(3):
            mx = cx - sx(30) + i * sx(20)
            draw.polygon([(mx, cy + sy(8)), (mx + sx(6), cy - sy(12)), (mx + sx(12), cy + sy(8))], outline=color, width=2)
    elif illo_key == "bitcoin":
        # Bitcoin symbol - centered
        r = min(sx(12), sy(12))
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=ORANGE, width=2)
        draw.text((cx - sx(4), cy - sy(8)), "₿", font=load_font(SANS_BOLD, max(12, int(20 * scale))), fill=ORANGE)
    elif illo_key == "balloons":
        # Parade balloons - horizontal row
        for i in range(4):
            bx = cx - sx(30) + i * sx(20)
            by = cy - sy(4)
            draw.ellipse([bx - sx(8), by, bx + sx(8), by + sy(16)], fill=[RED, TEAL, GOLD, PURPLE][i])
            draw.line([bx, by + sy(16), bx, cy + sy(10)], fill=INK, width=1)
    else:
        # Default geometric
        draw.rectangle([cx - sx(20), cy - sy(10), cx + sx(20), cy + sy(10)], outline=color, width=2)
        draw.line([cx - sx(20), cy - sy(10), cx + sx(20), cy + sy(10)], fill=color, width=1)
        draw.line([cx + sx(20), cy - sy(10), cx - sx(20), cy + sy(10)], fill=color, width=1)


def main():
    print("Building assets...")

    # Masthead
    create_masthead()
    print("  masthead.png")

    # Regions bar
    create_regions_bar()
    print("  regions_bar.png")

    # UTC strip
    create_utc_strip()
    print("  utc_strip.png")

    # Lead cards (3)
    leads = [
        (1, "TAIPEI", "ASIA-PACIFIC", "CONFIRMED", "Focus Taiwan / CEC",
         "Taiwan votes: DPP gains six, KMT holds Taipei, nuclear vote passes",
         "KMT 11 seats, DPP 10, independent 1. Referendum: 7,434,677 yes, 4,557,768 no. China sent 33 warplanes, 8 warships.",
         "ballot-box"),
        (2, "CRYPTO", "CRYPTO", "CONFIRMED", "Reuters / CoinDesk",
         "Trump-backed WLFI crashes about 50% overnight to record low",
         "From about $0.039 to near $0.016, down about 95% from its $0.33 peak, after a $20m ETH sale to shore up a loan.",
         "crash-chart"),
        (3, "MELBOURNE", "ASIA-PACIFIC", "CONFIRMED", "Reuters / ABC",
         "Australia's conservatives win Victoria landslide, ending 12 years of Labor",
         "Coalition takes at least 49 of 88 seats; Labor falls to five. Jess Wilson, 36, set to be Victoria's youngest premier.",
         "parliament-seats"),
    ]
    for idx, place, region, conf, source, headline, deck, illo in leads:
        create_lead_card(idx, place, region, conf, source, headline, deck, illo)
        print(f"  lead_{idx}.png")

    # Mid cards (5)
    mids = [
        (1, "NEW YORK", "AMERICAS", "CONFIRMED", "Reuters / Adobe Analytics",
         "Black Friday online spending hits record $13.1 billion",
         "Up 11.1% on a year ago, beating Adobe's $12.9bn forecast. Peak: about $14m a minute.",
         "shopping-bag"),
        (2, "MOSCOW", "EUROPE", "REPORTED", "Reuters / AP",
         "Russia says it downed 1,246 Ukrainian drones overnight",
         "One of the highest tallies of the war; 460+ headed for Moscow. Kyiv says 10 civilians killed.",
         "drones-radar"),
        (3, "GAZA CITY", "MIDDLE EAST", "CONFIRMED", "MSF / Reuters",
         "MSF condemns drone strike that killed two staff at Gaza clinic",
         "Two unarmed watchmen killed at its Gaza City clinic; MSF suspends work there. WHO chief calls it outrageous.",
         "clinic-cross"),
        (4, "RIYADH", "MIDDLE EAST", "CONFIRMED", "Reuters / SPA",
         "Saudi Arabia intercepts Houthi cruise missile aimed at Riyadh",
         "Third weapon type fired at the kingdom in 72 hours. Coalition struck Houthi sites in reply.",
         "shield-missile"),
        (5, "ASADABAD", "SOUTH ASIA", "CONFIRMED", "AP / Reuters",
         "Explosion at Afghan school kills 10, wounds 110, most of them children",
         "Blast in a mining-explosives depot beside the school in Kunar; officials blame negligence.",
         "schoolhouse"),
    ]
    for idx, place, region, conf, source, headline, deck, illo in mids:
        create_mid_card(idx, place, region, conf, source, headline, deck, illo)
        print(f"  mid_{idx}.png")

    # Low cards (5)
    lows = [
        (1, "LONDON", "EUROPE", "CONFIRMED", "Reuters / UN News",
         "Court rejects Argentina's bid to halt Falklands oil drilling",
         "Tribunal rules 18-3 the case turns on sovereignty. The $2.2bn Sea Lion project can proceed.",
         "scales"),
        (2, "JERUSALEM", "MIDDLE EAST", "CONFIRMED", "Reuters",
         "Netanyahu offers rival Eisenkot first turn as PM in unity bid",
         "Would serve second in a rotation as Eisenkot nears a coalition to oust him. Deadline: 6 December.",
         "two-pillars"),
        (3, "MYANMAR", "ASIA-PACIFIC", "REPORTED", "BBC / Reuters",
         "Myanmar airstrikes kill dozens at wedding venue and school",
         "At least 21 dead at a Shan wedding; about nine more in Rakhine. A school strike on Thursday killed at least 30.",
         "mountains-village"),
        (4, "CRYPTO", "CRYPTO", "CONFIRMED", "CoinGecko / Finnhub",
         "Bitcoin back below $60,000 as November rout deepens",
         "BTC about $59,750, down 3.3% in a day; ETH about $1,657; SOL about $71.30. Worst month since June 2022.",
         "bitcoin"),
        (5, "NEW YORK", "AMERICAS", "CONFIRMED", "AP / WSJ",
         "Macy's 100th parade marches, two days late",
         "First postponement in 100 years after a nor'easter; 2.5-mile route, 1,000 clowns, LL Cool J joins.",
         "balloons"),
    ]
    for idx, place, region, conf, source, headline, deck, illo in lows:
        create_low_card(idx, place, region, conf, source, headline, deck, illo)
        print(f"  low_{idx}.png")

    # Also On tile
    create_also_on_tile()
    print("  also_on.png")

    # Map tile
    create_map_tile()
    print("  map.png")

    # Numbers strip
    create_numbers_strip()
    print("  numbers_strip.png")

    # Crypto band
    create_crypto_band()
    print("  crypto_band.png")

    # Date check box
    create_date_check_box()
    print("  date_check.png")

    # Footer
    create_footer()
    print("  footer.png")

    print("All assets built successfully!")


if __name__ == "__main__":
    main()