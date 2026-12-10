import csv
import io
import re
from pathlib import Path
from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from create_template import create_template, get_font

BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "registrations.csv"
TEMPLATE_FILE = BASE_DIR / "template" / "certificate_template.png"
OUT_DIR = BASE_DIR / "output" / "certificates"
PDF_FILE = BASE_DIR / "output" / "TES_All_Certificates.pdf"

NAME_COLOR = "#0F172A"
NAME_LINE_Y = 855
MAX_NAME_WIDTH = 1560


def clean_text(s):
    return " ".join((s or "").split())


def read_unique_names(csv_path):
    seen_emails = set()
    people = []
    blanks = 0
    dups = 0

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = clean_text(row.get("name"))
            email = clean_text(row.get("email")).lower()

            # skip blank rows or rows missing name/email
            if not name or not email:
                blanks += 1
                continue

            # normalize email so "ONE@example.test " matches "one@example.test"
            if email in seen_emails:
                dups += 1
                print(f"Skipped duplicate: {name} ({email})")
                continue

            seen_emails.add(email)
            people.append(name)

    print(f"Skipped {blanks} blank rows and {dups} duplicate emails.")
    return people


def split_in_two(name):
    words = name.split()
    if len(words) <= 1:
        return [name]
    best = min(
        range(1, len(words)),
        key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))),
    )
    return [" ".join(words[:best]), " ".join(words[best:])]


def draw_name_centered(img, name):
    draw = ImageDraw.Draw(img)
    cx = img.width / 2

    # try shrinking font size first so most long names stay on one line
    chosen_lines = None
    chosen_font = None
    chosen_size = 48

    for size in range(114, 46, -2):
        font = get_font("serif_bold", size)
        box = draw.textbbox((0, 0), name, font=font)
        if box[2] - box[0] <= MAX_NAME_WIDTH:
            chosen_lines = [name]
            chosen_font = font
            chosen_size = size
            break

    # fallback to 2 lines if a name is still wider than the underline
    if chosen_lines is None:
        chosen_lines = split_in_two(name)
        for size in range(74, 34, -2):
            font = get_font("serif_bold", size)
            max_w = max(
                draw.textbbox((0, 0), line, font=font)[2]
                - draw.textbbox((0, 0), line, font=font)[0]
                for line in chosen_lines
            )
            if max_w <= MAX_NAME_WIDTH:
                chosen_font = font
                chosen_size = size
                break
        if chosen_font is None:
            chosen_font = get_font("serif_bold", 34)
            chosen_size = 34

    # use textbbox offsets so wide letters / descenders stay centered above the line
    if len(chosen_lines) == 1:
        box = draw.textbbox((0, 0), chosen_lines[0], font=chosen_font)
        text_h = box[3] - box[1]
        cy = NAME_LINE_Y - 38 - text_h / 2
        x = cx - (box[0] + box[2]) / 2
        y = cy - (box[1] + box[3]) / 2
        draw.text((x, y), chosen_lines[0], font=chosen_font, fill=NAME_COLOR)
    else:
        gap = int(chosen_size * 0.28)
        boxes = [draw.textbbox((0, 0), line, font=chosen_font) for line in chosen_lines]
        heights = [b[3] - b[1] for b in boxes]
        y = NAME_LINE_Y - 30 - (sum(heights) + gap)
        for line, box, h in zip(chosen_lines, boxes, heights):
            x = cx - (box[0] + box[2]) / 2
            draw.text((x, y - box[1]), line, font=chosen_font, fill=NAME_COLOR)
            y += h + gap

    return chosen_size


def make_combined_pdf(png_paths, pdf_path):
    with Image.open(png_paths[0]) as first:
        w, h = first.size
    page_w, page_h = w * 0.35, h * 0.35

    pdf = canvas.Canvas(str(pdf_path), pagesize=(page_w, page_h))
    for path in png_paths:
        with Image.open(path) as im:
            buf = io.BytesIO()
            im.convert("RGB").save(buf, format="JPEG", quality=90, optimize=True)
            buf.seek(0)
            pdf.drawImage(ImageReader(buf), 0, 0, width=page_w, height=page_h)
            pdf.showPage()
    pdf.save()


def main():
    if not TEMPLATE_FILE.exists():
        create_template(TEMPLATE_FILE)

    names = read_unique_names(CSV_FILE)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.png"):
        old.unlink()

    template = Image.open(TEMPLATE_FILE).convert("RGB")
    saved = []

    for i, name in enumerate(names, start=1):
        cert = template.copy()
        size = draw_name_centered(cert, name)
        safe_name = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
        out_path = OUT_DIR / f"{i:02d}_{safe_name}.png"
        cert.save(out_path, format="PNG", dpi=(300, 300))
        saved.append(out_path)
        print(f"[{i:02d}/{len(names)}] {name} ({size}pt)")

    make_combined_pdf(saved, PDF_FILE)
    mb = PDF_FILE.stat().st_size / (1024 * 1024)
    print(f"\nDone: {len(saved)} certificates + combined PDF ({mb:.2f} MB)")


if __name__ == "__main__":
    main()
