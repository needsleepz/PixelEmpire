"""Convert official Roblox thumbnails / icon into web assets and build the OG image."""
from PIL import Image, ImageDraw, ImageFont

names = ["siege", "train", "glider", "lanterns", "duel"]
for i, n in enumerate(names):
    im = Image.open(f"raw/thumb{i}.png").convert("RGB")
    im.save(f"assets/img/art-{n}.webp", quality=86, method=6)
    im.resize((384, 216), Image.LANCZOS).save(f"assets/img/art-{n}-sm.webp", quality=82, method=6)
icon = Image.open("raw/icon.png").convert("RGBA")
icon.resize((256, 256), Image.LANCZOS).save("assets/img/game-icon.webp", quality=90)
icon.resize((180, 180), Image.LANCZOS).save("assets/img/apple-touch-icon.png")
icon.resize((48, 48), Image.LANCZOS).save("assets/img/favicon-48.png")

# Open Graph card 1200x630: art background, dark band, title
bg = Image.open("raw/thumb0.png").convert("RGB").resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
shade = Image.new("RGBA", (1200, 630), (20, 15, 36, 0))
d = ImageDraw.Draw(shade)
for y in range(630):
    a = int(max(0, (y - 250) / 380) * 235)
    d.line([(0, y), (1200, y)], fill=(20, 15, 36, a))
og = Image.alpha_composite(bg.convert("RGBA"), shade)
d = ImageDraw.Draw(og)
try:
    f1 = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 86)
    f2 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
except OSError:
    f1 = f2 = ImageFont.load_default()
d.text((60, 430), "Pixel Empire Wiki", font=f1, fill=(244, 192, 78), stroke_width=5, stroke_fill=(21, 15, 32))
d.text((64, 540), "Passive tree planner · classes · races · maps · build simulator", font=f2, fill=(239, 232, 255))
og.convert("RGB").save("assets/img/og.jpg", quality=86)
print("images ok")
