"""Draw pixel-perfect 9-slice frames that copy Pixel Empire's window style
(colours sampled from captured windows). Each PNG is drawn in 1x game pixels;
CSS scales them with border-image + image-rendering: pixelated.

frame-window.png  22x22, slice 10 : dark outline, gold band, cream highlight, gem corners
frame-card.png    12x12, slice 5  : gold card border with inner shadow (list rows, cards)
frame-tooltip.png 10x10, slice 4  : lilac tooltip border (like in-game tooltips)
frame-button.png  12x12, slice 5  : gold button with bevel
"""
from PIL import Image

D = (21, 15, 32, 255)        # outline
G = (184, 137, 63, 255)      # gold
GL = (247, 227, 166, 255)    # cream highlight
GD = (122, 86, 40, 255)      # gold shadow
R = (163, 40, 63, 255)       # gem red
RP = (255, 180, 160, 255)    # gem shine
L = (160, 140, 210, 255)     # tooltip lilac
LD = (88, 72, 130, 255)
T = (0, 0, 0, 0)


def canvas(n):
    return Image.new("RGBA", (n, n), T)


def put(im, x, y, c):
    im.putpixel((x, y), c)


def rect(im, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            put(im, x, y, c)


def mirror4(im, n):
    """Copy the top-left quadrant to the other three corners."""
    h = n // 2
    q = im.crop((0, 0, h, h))
    im.paste(q.transpose(Image.FLIP_LEFT_RIGHT), (n - h, 0))
    im.paste(q.transpose(Image.FLIP_TOP_BOTTOM), (0, n - h))
    im.paste(q.transpose(Image.ROTATE_180), (n - h, n - h))


# window: 22px, corner 10
n = 22
w = canvas(n)
rect(w, 0, 0, n - 1, n - 1, T)
# edges (top-left quadrant then mirrored)
for i in range(n):
    put(w, i, 0, D); put(w, 0, i, D)
    put(w, i, 1, G); put(w, 1, i, G)
    put(w, i, 2, GL); put(w, 2, i, GL)
    put(w, i, 3, G); put(w, 3, i, G)
    put(w, i, 4, D); put(w, 4, i, D)
# corner block 9x9 gold with gem
rect(w, 0, 0, 9, 9, G)
for i in range(10):
    put(w, i, 0, D); put(w, 0, i, D)
rect(w, 1, 1, 8, 1, GL); rect(w, 1, 1, 1, 8, GL)
rect(w, 9, 0, 9, 9, GD); rect(w, 0, 9, 9, 9, GD)
rect(w, 3, 3, 7, 6, R); put(w, 3, 3, G); put(w, 7, 3, G); put(w, 3, 6, G); put(w, 7, 6, G)
rect(w, 4, 4, 5, 4, RP)
mirror4(w, n)
w.save("assets/ui/frame-window.png")

# card: 12px, corner 5
n = 12
c = canvas(n)
for i in range(n):
    put(c, i, 0, D); put(c, 0, i, D)
    put(c, i, 1, G); put(c, 1, i, G)
    put(c, i, 2, GL); put(c, 2, i, GL)
    put(c, i, 3, D); put(c, 3, i, D)
put(c, 0, 0, T)
mirror4(c, n)
c.save("assets/ui/frame-card.png")

# tooltip: 10px, corner 4
n = 10
t = canvas(n)
for i in range(n):
    put(t, i, 0, D); put(t, 0, i, D)
    put(t, i, 1, L); put(t, 1, i, L)
    put(t, i, 2, LD); put(t, 2, i, LD)
mirror4(t, n)
t.save("assets/ui/frame-tooltip.png")

# button: 12px, corner 5
n = 12
b = canvas(n)
for i in range(n):
    put(b, i, 0, D); put(b, 0, i, D)
    put(b, i, 1, GL); put(b, 1, i, GL)
    put(b, i, 2, G); put(b, 2, i, G)
put(b, 0, 0, T)
mirror4(b, n)
# bevel: bottom/right darker
for i in range(1, 11):
    put(b, i, 10, GD); put(b, 10, i, GD)
b.save("assets/ui/frame-button.png")
print("frames ok")
