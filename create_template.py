import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 2400, 1700

BG = "#FAF8F4"
NAVY = "#0F172A"
BLUE = "#1E3A8A"
CYAN = "#0284C7"
GOLD = "#C59B38"
GOLD_LIGHT = "#E6D29E"
TEXT_DARK = "#334155"
TEXT_MUTED = "#64748B"

FONT_PATHS = {
    "serif_bold": [
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
    ],
    "serif": [
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "C:/Windows/Fonts/georgia.ttf",
    ],
    "sans_bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "sans": [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ],
}


def get_font(style, size):
    for path in FONT_PATHS[style]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default(size=size)


def draw_spaced_text(draw, cx, y, text, font, fill, gap=6):
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + gap * max(len(text) - 1, 0)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill, anchor="la")
        x += w + gap


def smooth_curve(points, steps=16):
    # Catmull-Rom interpolation so signatures look smooth instead of jagged lines
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * (
                2 * p1[0]
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                2 * p1[1]
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    out.append(points[-1])
    return out


def draw_seal(draw, cx, cy):
    pts = []
    for i in range(72):
        angle = math.pi * i / 36
        r = 78 if i % 2 == 0 else 70
        pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    draw.polygon(pts, fill=GOLD, outline="#9F7820")
    draw.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=NAVY, outline=GOLD_LIGHT, width=3)
    draw.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], outline=GOLD, width=2)
    draw.text((cx, cy - 8), "TES", font=get_font("sans_bold", 28), fill=GOLD_LIGHT, anchor="mm")
    draw.text((cx, cy + 22), "2026", font=get_font("sans_bold", 16), fill=CYAN, anchor="mm")


def create_template(output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    # faint background grid
    for x in range(140, WIDTH - 140, 80):
        draw.line([(x, 130), (x, HEIGHT - 130)], fill="#F3F0EA", width=1)
    for y in range(130, HEIGHT - 130, 80):
        draw.line([(140, y), (WIDTH - 140, y)], fill="#F3F0EA", width=1)

    # main borders
    draw.rectangle([48, 48, WIDTH - 48, HEIGHT - 48], outline=NAVY, width=18)
    draw.rectangle([80, 80, WIDTH - 80, HEIGHT - 80], outline=GOLD, width=4)
    draw.rectangle([94, 94, WIDTH - 94, HEIGHT - 94], outline=GOLD_LIGHT, width=2)

    # corner brackets
    for (cx, cy), (dx, dy) in [
        ((114, 114), (1, 1)),
        ((WIDTH - 114, 114), (-1, 1)),
        ((114, HEIGHT - 114), (1, -1)),
        ((WIDTH - 114, HEIGHT - 114), (-1, -1)),
    ]:
        draw.line([(cx, cy), (cx + dx * 72, cy)], fill=CYAN, width=4)
        draw.line([(cx, cy), (cx, cy + dy * 72)], fill=CYAN, width=4)
        for px, py in [(cx, cy), (cx + dx * 72, cy), (cx, cy + dy * 72)]:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=GOLD)

    cx = WIDTH // 2

    # top club pill
    draw.rounded_rectangle([cx - 230, 168, cx + 230, 224], radius=28, fill=NAVY, outline=GOLD, width=3)
    draw_spaced_text(draw, cx, 184, "THE ENIGMA SOCIETY", get_font("sans_bold", 22), "#F8FAFC", gap=5)

    # title
    draw_spaced_text(draw, cx, 280, "CERTIFICATE", get_font("serif_bold", 96), NAVY, gap=10)
    draw_spaced_text(draw, cx, 405, "OF PARTICIPATION", get_font("sans_bold", 32), GOLD, gap=12)

    # divider
    draw.line([(cx - 280, 482), (cx - 24, 482)], fill=GOLD, width=3)
    draw.line([(cx + 24, 482), (cx + 280, 482)], fill=GOLD, width=3)
    draw.polygon([(cx, 472), (cx + 10, 482), (cx, 492), (cx - 10, 482)], fill=NAVY, outline=GOLD)

    draw_spaced_text(draw, cx, 555, "THIS CERTIFICATE IS PROUDLY PRESENTED TO", get_font("sans_bold", 24), TEXT_MUTED, gap=5)

    # name underline (generate_certificates.py places names right above y=855)
    draw.line([(360, 855), (WIDTH - 360, 855)], fill=GOLD, width=4)
    draw.ellipse([354, 850, 364, 860], fill=NAVY)
    draw.ellipse([WIDTH - 364, 850, WIDTH - 354, 860], fill=NAVY)

    # event details
    draw.text((cx, 945), "for active participation and dedication in the", font=get_font("serif", 34), fill=TEXT_DARK, anchor="mm")
    draw.text((cx, 1020), "TES Tech Workshop 2026", font=get_font("serif_bold", 46), fill=BLUE, anchor="mm")
    draw.text((cx, 1090), "Organized by the Technical Team  |  December 10, 2026", font=get_font("sans", 26), fill=TEXT_MUTED, anchor="mm")

    # footer signatures + seal
    sig_y = 1385
    left_sig = [(405, sig_y - 16), (432, sig_y - 52), (458, sig_y - 18), (484, sig_y - 38), (510, sig_y - 16), (548, sig_y - 30), (594, sig_y - 22), (638, sig_y - 14)]
    right_sig = [(1770, sig_y - 26), (1804, sig_y - 54), (1838, sig_y - 14), (1876, sig_y - 44), (1914, sig_y - 18), (1956, sig_y - 32), (1992, sig_y - 16)]

    draw.line(smooth_curve(left_sig), fill=NAVY, width=4, joint="curve")
    draw.line([(330, sig_y), (710, sig_y)], fill=NAVY, width=2)
    draw_spaced_text(draw, 520, 1405, "TECHNICAL LEAD", get_font("sans_bold", 22), NAVY, gap=3)
    draw.text((520, 1450), "TES Technical Team", font=get_font("sans", 20), fill=TEXT_MUTED, anchor="mm")

    draw_seal(draw, cx, 1375)
    draw_spaced_text(draw, cx, 1482, "ISSUED DEC 2026", get_font("sans_bold", 18), TEXT_MUTED, gap=4)

    draw.line(smooth_curve(right_sig), fill=NAVY, width=4, joint="curve")
    draw.line([(WIDTH - 710, sig_y), (WIDTH - 330, sig_y)], fill=NAVY, width=2)
    draw_spaced_text(draw, WIDTH - 520, 1405, "FACULTY ADVISOR", get_font("sans_bold", 22), NAVY, gap=3)
    draw.text((WIDTH - 520, 1450), "The Enigma Society", font=get_font("sans", 20), fill=TEXT_MUTED, anchor="mm")

    img.save(output_path, format="PNG", dpi=(300, 300))
    return output_path


if __name__ == "__main__":
    out = create_template(Path(__file__).parent / "template" / "certificate_template.png")
    print("Template saved to:", out)
