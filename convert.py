import pytesseract
from PIL import Image, ImageDraw
import svgwrite
import os
import base64
from io import BytesIO

INPUT_DIR = "input"
SVG_DIR = "svg"
EDITABLE_SVG_DIR = "editable_svg"

os.makedirs(SVG_DIR, exist_ok=True)
os.makedirs(EDITABLE_SVG_DIR, exist_ok=True)

def pil_image_to_base64_png(img):
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

def sample_background_color(img, bbox, margin=3):
    img_width, img_height = img.size
    left, top, width, height = bbox

    regions = []

    # Top
    top_start = max(top - margin, 0)
    if top > top_start:
        regions.append((left, top_start, left + width, top))

    # Bottom
    bottom_end = min(top + height + margin, img_height)
    if bottom_end > top + height:
        regions.append((left, top + height, left + width, bottom_end))

    # Left
    left_start = max(left - margin, 0)
    if left > left_start:
        regions.append((left_start, top, left, top + height))

    # Right
    right_end = min(left + width + margin, img_width)
    if right_end > left + width:
        regions.append((left + width, top, right_end, top + height))

    pixels = []
    for box in regions:
        crop = img.crop(box)
        pixels.extend(crop.getdata())

    if not pixels:
        return (255, 255, 255, 255)

    r_total = g_total = b_total = a_total = 0
    for p in pixels:
        if len(p) == 4:
            r, g, b, a = p
        else:
            r, g, b = p
            a = 255
        r_total += r
        g_total += g
        b_total += b
        a_total += a

    count = len(pixels)
    return (r_total // count, g_total // count, b_total // count, a_total // count)

def erase_text_boxes(img, data):
    draw = ImageDraw.Draw(img, 'RGBA')
    for i in range(len(data['level'])):
        if int(data['conf'][i]) > 0 and data['text'][i].strip() != '':
            left = data['left'][i]
            top = data['top'][i]
            width = data['width'][i]
            height = data['height'][i]
            bg = sample_background_color(img, (left, top, width, height))
            draw.rectangle([left, top, left + width, top + height], fill=bg)
    return img

def sample_average_color(img, bbox):
    left, top, width, height = bbox
    cropped = img.crop((left, top, left + width, top + height))
    pixels = cropped.getdata()

    r_total = g_total = b_total = count = 0
    for pixel in pixels:
        if len(pixel) == 4 and pixel[3] < 50:
            continue
        r, g, b = pixel[:3]
        r_total += r
        g_total += g
        b_total += b
        count += 1

    if count == 0:
        return "#000000"
    return f"rgb({r_total // count},{g_total // count},{b_total // count})"

def save_exact_svg(image_path, output_svg_path):
    img = Image.open(image_path).convert("RGBA")
    width, height = img.size
    dwg = svgwrite.Drawing(output_svg_path, size=(width, height))
    image_b64 = pil_image_to_base64_png(img)
    href = f"data:image/png;base64,{image_b64}"
    dwg.add(dwg.image(href=href, insert=(0, 0), size=(width, height)))
    dwg.save()

def save_editable_svg(image_path, output_svg_path, font_family="Arial, sans-serif"):
    img = Image.open(image_path).convert("RGBA")
    width, height = img.size
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

    img_no_text = erase_text_boxes(img.copy(), data)
    dwg = svgwrite.Drawing(output_svg_path, size=(width, height))

    bg_group = dwg.g(id='background')
    img_b64 = pil_image_to_base64_png(img_no_text)
    bg_group.add(dwg.image(href=f"data:image/png;base64,{img_b64}", insert=(0, 0), size=(width, height)))
    dwg.add(bg_group)

    text_group = dwg.g(id='editable-text')
    for i in range(len(data['level'])):
        if int(data['conf'][i]) > 0 and data['text'][i].strip() != '':
            text = data['text'][i].strip()
            left = data['left'][i]
            top = data['top'][i]
            width_box = data['width'][i]
            height_box = data['height'][i]

            font_size = height_box
            fill_color = sample_average_color(img, (left, top, width_box, height_box))
            x = left
            y = top + int(font_size * 0.85)

            text_elem = dwg.text(text,
                                 insert=(x, y),
                                 fill=fill_color,
                                 font_size=font_size,
                                 font_family=font_family)
            text_group.add(text_elem)

    dwg.add(text_group)
    dwg.save()

def process_all_images():
    for filename in os.listdir(INPUT_DIR):
        if filename.lower().endswith('.png'):
            base_name = os.path.splitext(filename)[0]
            input_path = os.path.join(INPUT_DIR, filename)
            exact_svg_path = os.path.join(SVG_DIR, base_name + '.svg')
            editable_svg_path = os.path.join(EDITABLE_SVG_DIR, base_name + '.svg')

            print(f"Processing: {filename}")
            save_exact_svg(input_path, exact_svg_path)
            save_editable_svg(input_path, editable_svg_path)

if __name__ == "__main__":
    process_all_images()
