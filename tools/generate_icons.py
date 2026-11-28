#!/usr/bin/env python3
"""Generate SailDice launcher icons in the Sailfish OS visual style.

The icon is a full-bleed teal tile with the characteristic large bottom-right
corner, a flat white isometric die and cut-out pips. Artwork is rendered at
1024 px and downscaled to the hicolor sizes shipped by Sailfish OS.
"""

from math import cos, pi, radians, sin, sqrt
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MASTER = 1024
GLYPH = (250, 249, 243, 255)
SEAM = (7, 45, 54, 255)


def arc(center, radius, start, end, steps=36):
    points = []
    for step in range(steps + 1):
        angle = radians(start + (end - start) * step / steps)
        points.append((center[0] + radius * cos(angle),
                       center[1] + radius * sin(angle)))
    return points


def sailfish_tile():
    """Path of the Sailfish-style tile: rounded square with a large
    bottom-right corner, as used by the stock calendar and notes icons."""
    x0, y0, x1, y1 = 18, 18, 1006, 1006
    corner = 64
    big = 402
    points = [(x0 + corner, y0), (x1 - corner, y0)]
    points += arc((x1 - corner, y0 + corner), corner, -90, 0)
    points += [(x1, y1 - big)]
    points += arc((x1 - big, y1 - big), big, 0, 90)
    points += [(x0 + corner, y1)]
    points += arc((x0 + corner, y1 - corner), corner, 90, 180)
    points += [(x0, y0 + corner)]
    points += arc((x0 + corner, y0 + corner), corner, 180, 270)
    return points


def tile_background():
    image = Image.new("RGBA", (MASTER, MASTER), (0, 0, 0, 0))
    pixels = image.load()
    for y in range(MASTER):
        for x in range(MASTER):
            gx = x / MASTER
            gy = y / MASTER
            strength = min(1.0, max(0.0, (gx + gy) / 2.0))
            red = int(9 + 20 * strength)
            green = int(80 + 96 * strength)
            blue = int(94 + 104 * strength)
            pixels[x, y] = (red, green, blue, 255)

    mask = Image.new("L", (MASTER, MASTER), 0)
    ImageDraw.Draw(mask).polygon(sailfish_tile(), fill=255)
    image.putalpha(mask)
    return image


def project(face, u, v):
    origin, edge_u, edge_v = face
    return (origin[0] + edge_u[0] * u + edge_v[0] * v,
            origin[1] + edge_u[1] * u + edge_v[1] * v)


def unit(vector):
    length = sqrt(vector[0] ** 2 + vector[1] ** 2)
    return (vector[0] / length, vector[1] / length)


def pip(face, center, radius):
    _, edge_u, edge_v = face
    axis_u = (unit(edge_u)[0] * radius, unit(edge_u)[1] * radius)
    axis_v = (unit(edge_v)[0] * radius, unit(edge_v)[1] * radius)
    origin = project(face, center[0], center[1])
    points = []
    for step in range(40):
        angle = 2 * pi * step / 40
        points.append((origin[0] + axis_u[0] * cos(angle) + axis_v[0] * sin(angle),
                       origin[1] + axis_u[1] * cos(angle) + axis_v[1] * sin(angle)))
    return points


def add(origin, vector):
    return (origin[0] + vector[0], origin[1] + vector[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def draw_glyph(image):
    draw = ImageDraw.Draw(image, "RGBA")

    top = (512, 214)
    right = (792, 376)
    center = (512, 538)
    left = (232, 376)
    right_bottom = (792, 682)
    bottom = (512, 844)
    left_bottom = (232, 682)

    top_face = (top, sub(right, top), sub(left, top))
    left_face = (left, sub(center, left), sub(left_bottom, left))
    right_face = (center, sub(right, center), sub(bottom, center))

    # A single flat white solid, exactly like the pictograms in stock icons.
    draw.polygon([top, right, center, left], fill=GLYPH)
    draw.polygon([left, center, bottom, left_bottom], fill=GLYPH)
    draw.polygon([center, right, right_bottom, bottom], fill=GLYPH)

    # The Y-shaped seam makes the cube readable without a second colour.
    seam_width = 22
    for a, b in ((left, center), (center, right), (center, bottom)):
        draw.line([a, b], fill=SEAM, width=seam_width)
        for point in (a, b):
            draw.ellipse((point[0] - seam_width / 2, point[1] - seam_width / 2,
                          point[0] + seam_width / 2, point[1] + seam_width / 2),
                         fill=SEAM)

    draw.polygon(pip(top_face, (0.5, 0.5), 40), fill=SEAM)
    for position in ((0.30, 0.28), (0.70, 0.72)):
        draw.polygon(pip(left_face, position, 36), fill=SEAM)
    for position in ((0.28, 0.25), (0.50, 0.50), (0.72, 0.75)):
        draw.polygon(pip(right_face, position, 33), fill=SEAM)


def main():
    image = tile_background()
    draw_glyph(image)

    icons = ROOT / "icons"
    image.save(icons / "harbour-saildice-master.png")
    for size in (86, 108, 128, 172, 256):
        destination = icons / f"{size}x{size}" / "harbour-saildice.png"
        destination.parent.mkdir(parents=True, exist_ok=True)
        image.resize((size, size), Image.Resampling.LANCZOS).save(destination)
        print(destination)


if __name__ == "__main__":
    main()
