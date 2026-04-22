from PIL import Image, ImageDraw, ImageFont
import os

def make_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Background circle
    draw.ellipse([0, 0, size-1, size-1], fill=(108, 99, 255, 255))
    # Simple "A" letter
    margin = size // 5
    font_size = int(size * 0.55)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), "A", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size - tw) // 2 - bbox[0]
    y = (size - th) // 2 - bbox[1]
    draw.text((x, y), "A", fill=(255, 255, 255, 255), font=font)
    return img

for s in [16, 48, 128]:
    make_icon(s).save(f"icons/icon{s}.png")
    print(f"icon{s}.png created")
