# -*- coding: utf-8 -*-
import sys
import os
from PIL import Image, ImageDraw, ImageFont, ImageColor

# Color palette
BG_COLOR = "#F7F1E3"
INK_COLOR = "#14213D"
RED_COLOR = "#C1272D"
NAVY_COLOR = "#1B2A4A"
TEAL_COLOR = "#0E7C7B"
GOLD_COLOR = "#D9A441"
WHITE = "#FFFFFF"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, int(size))

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        y += h + leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 8
    pad_y = 4
    rect = [
        int(x),
        int(y),
        int(x + tw + pad_x * 2),
        int(y + th + pad_y * 2)
    ]
    draw.rounded_rectangle(rect, radius=4, fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y)), text, font=font, fill=WHITE)
    return rect[2] - rect[0]

# Geometric scene helpers (all PIL primitives, integer coords)

def sky_gradient(img, y0, y1, top, bottom, x0=0, x1=1024):
    # Simple vertical linear gradient simulation
    draw = ImageDraw.Draw(img)
    y0, y1 = int(y0), int(y1)
    x0, x1 = int(x0), int(x1)
    r1, g1, b1 = ImageColor.getcolor(top, "RGB") if isinstance(top, str) else top[:3]
    r2, g2, b2 = ImageColor.getcolor(bottom, "RGB") if isinstance(bottom, str) else bottom[:3]
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        ratio = (y - y0) / float(h)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(x0, y), (x1, y)], fill=(r, g, b))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x, y_top, y_bot, w = int(x), int(y_top), int(y_bot), int(w)
    steps = 8
    h_step = (y_bot - y_top) / steps
    for i in range(steps):
        cy = y_bot - i * h_step
        cw = w * (0.2 + 0.8 * (i / steps))
        cx = x + (i * 2)
        draw.ellipse([int(cx - cw/2), int(cy - h_step), int(cx + cw/2), int(cy)], fill=fill)

def flames(draw, x0, y_base, w):
    x0, y_base, w = int(x0), int(y_base), int(w)
    draw.polygon([
        (x0, y_base),
        (x0 + int(w*0.3), y_base - int(w*0.8)),
        (x0 + int(w*0.5), y_base - int(w*1.2)),
        (x0 + int(w*0.7), y_base - int(w*0.9)),
        (x0 + w, y_base)
    ], fill=RED_COLOR)
    draw.polygon([
        (x0 + int(w*0.2), y_base),
        (x0 + int(w*0.4), y_base - int(w*0.5)),
        (x0 + int(w*0.6), y_base)
    ], fill=GOLD_COLOR)

def building_row(draw, x0, base_y, widths, heights, fill, win=None):
    x = int(x0)
    base_y = int(base_y)
    for w, h in zip(widths, heights):
        w, h = int(w), int(h)
        top_y = base_y - h
        draw.rectangle([x, top_y, x + w, base_y], fill=fill)
        if win:
            wy = top_y + 10
            while wy < base_y - 10:
                draw.rectangle([x + 6, wy, x + 12, wy + 12], fill=win)
                draw.rectangle([x + w - 14, wy, x + w - 8, wy + 12], fill=win)
                wy += 20
        x += w

def chart_down(draw, x, y_base, w, n, fill):
    x, y_base, w, n = int(x), int(y_base), int(w), int(n)
    dx = w / max(1, n - 1)
    points = []
    for i in range(n):
        px = x + i * dx
        py = y_base - int((i * i * 4) % (w * 0.6)) - (i * 10)
        points.append((int(px), int(py)))
    for i in range(len(points) - 1):
        draw.line([points[i], points[i+1]], fill=fill, width=4)
    for pt in points:
        draw.ellipse([pt[0]-4, pt[1]-4, pt[0]+4, pt[1]+4], fill=WHITE)

def satellite(draw, cx, cy, s):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.ellipse([cx - s, cy - s//2, cx + s, cy + s//2], outline=NAVY_COLOR, width=3)
    draw.rectangle([cx - s*2, cy - s//4, cx - s, cy + s//4], fill=TEAL_COLOR)
    draw.rectangle([cx + s, cy - s//4, cx + s*2, cy + s//4], fill=TEAL_COLOR)
    draw.line([cx, cy + s//2, cx, cy + s*1.5], fill=NAVY_COLOR, width=2)

def jet(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s*2, cy),
        (cx + s*2, cy - s//2),
        (cx + s, cy),
        (cx + s*2, cy + s//2)
    ], fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    draw.polygon([
        (x0, y1),
        (x0 + int((x1-x0)*0.15), y0),
        (x0 + int((x1-x0)*0.85), y0),
        (x1, y1)
    ], fill=fill)
    draw.rectangle([x0 + int((x1-x0)*0.3), y0 - 20, x0 + int((x1-x0)*0.6), y0], fill=NAVY_COLOR)

def capitol_dome(draw, cx, base_y, s, fill):
    cx, base_y, s = int(cx), int(base_y), int(s)
    draw.rectangle([cx - s, base_y - s, cx + s, base_y], fill=fill)
    draw.arc([cx - s, base_y - s*2, cx + s, base_y], 180, 360, fill=fill, width=int(s*0.3))
    draw.line([cx, base_y - s*2 - int(s*0.5), cx, base_y - s*2], fill=fill, width=3)

def book_phone(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.rectangle([cx - s, cy - int(s*0.7), cx + s, cy + int(s*0.7)], fill=fill)
    draw.line([cx, cy - int(s*0.7), cx, cy + int(s*0.7)], fill=WHITE, width=3)

def chess_board(draw, x, y, s):
    x, y, s = int(x), int(y), int(s)
    size = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x + c*size, y + r*size, x + (c+1)*size, y + (r+1)*size], fill=NAVY_COLOR)

def quake_crack(draw, x, y, w, h):
    x, y, w, h = int(x), int(y), int(w), int(h)
    pts = [(x, y), (x + int(w*0.3), y + int(h*0.4)), (x + int(w*0.1), y + int(h*0.6)), (x + w, y + h)]
    for i in range(len(pts)-1):
        draw.line([pts[i], pts[i+1]], fill=RED_COLOR, width=4)

def coin_circle(draw, cx, cy, r, fill, label):
    cx, cy, r = int(cx), int(cy), int(r)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    font = get_font(int(r * 0.8), bold=True)
    bbox = draw.textbbox((0, 0), label, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w//2, cy - h//2 - 2), label, font=font, fill=WHITE)

def crown(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s, cy + s//2),
        (cx + s, cy + s//2),
        (cx + s//2, cy - s//2),
        (cx, cy),
        (cx - s//2, cy - s//2)
    ], fill=fill)

# -*- coding: utf-8 -*-
import sys
import os
from PIL import Image, ImageDraw, ImageFont

# Color palette
BG_COLOR = "#F7F1E3"
INK_COLOR = "#14213D"
RED_COLOR = "#C1272D"
NAVY_COLOR = "#1B2A4A"
TEAL_COLOR = "#0E7C7B"
GOLD_COLOR = "#D9A441"
WHITE = "#FFFFFF"
PAPER_COLOR = "#FDFBF7"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, int(size))

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        y += h + leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 8
    pad_y = 4
    rect = [
        int(x),
        int(y),
        int(x + tw + pad_x * 2),
        int(y + th + pad_y * 2)
    ]
    draw.rounded_rectangle(rect, radius=4, fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y)), text, font=font, fill=WHITE)
    return rect[2] - rect[0]

# Geometric scene helpers (all PIL primitives, integer coords)

def sky_gradient(img, y0, y1, top, bottom, x0=0, x1=1024):
    draw = ImageDraw.Draw(img)
    y0, y1 = int(y0), int(y1)
    x0, x1 = int(x0), int(x1)
    r1, g1, b1 = ImageColor.getcolor(top, "RGB") if isinstance(top, str) else top[:3]
    r2, g2, b2 = ImageColor.getcolor(bottom, "RGB") if isinstance(bottom, str) else bottom[:3]
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        ratio = (y - y0) / float(h)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(x0, y), (x1, y)], fill=(r, g, b))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x, y_top, y_bot, w = int(x), int(y_top), int(y_bot), int(w)
    steps = 8
    h_step = (y_bot - y_top) / steps
    for i in range(steps):
        cy = y_bot - i * h_step
        cw = w * (0.2 + 0.8 * (i / steps))
        cx = x + (i * 2)
        draw.ellipse([int(cx - cw/2), int(cy - h_step), int(cx + cw/2), int(cy)], fill=fill)

def flames(draw, x0, y_base, w):
    x0, y_base, w = int(x0), int(y_base), int(w)
    draw.polygon([
        (x0, y_base),
        (x0 + int(w*0.3), y_base - int(w*0.8)),
        (x0 + int(w*0.5), y_base - int(w*1.2)),
        (x0 + int(w*0.7), y_base - int(w*0.9)),
        (x0 + w, y_base)
    ], fill=RED_COLOR)
    draw.polygon([
        (x0 + int(w*0.2), y_base),
        (x0 + int(w*0.4), y_base - int(w*0.5)),
        (x0 + int(w*0.6), y_base)
    ], fill=GOLD_COLOR)

def building_row(draw, x0, base_y, widths, heights, fill, win=None):
    x = int(x0)
    base_y = int(base_y)
    for w, h in zip(widths, heights):
        w, h = int(w), int(h)
        top_y = base_y - h
        draw.rectangle([x, top_y, x + w, base_y], fill=fill)
        if win:
            wy = top_y + 10
            while wy < base_y - 10:
                draw.rectangle([x + 6, wy, x + 12, wy + 12], fill=win)
                draw.rectangle([x + w - 14, wy, x + w - 8, wy + 12], fill=win)
                wy += 20
        x += w

def chart_down(draw, x, y_base, w, n, fill):
    x, y_base, w, n = int(x), int(y_base), int(w), int(n)
    dx = w / max(1, n - 1)
    points = []
    for i in range(n):
        px = x + i * dx
        py = y_base - int((i * i * 4) % (w * 0.6)) - (i * 10)
        points.append((int(px), int(py)))
    for i in range(len(points) - 1):
        draw.line([points[i], points[i+1]], fill=fill, width=4)
    for pt in points:
        draw.ellipse([pt[0]-4, pt[1]-4, pt[0]+4, pt[1]+4], fill=WHITE)

def satellite(draw, cx, cy, s):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.ellipse([cx - s, cy - s//2, cx + s, cy + s//2], outline=NAVY_COLOR, width=3)
    draw.rectangle([cx - s*2, cy - s//4, cx - s, cy + s//4], fill=TEAL_COLOR)
    draw.rectangle([cx + s, cy - s//4, cx + s*2, cy + s//4], fill=TEAL_COLOR)
    draw.line([cx, cy + s//2, cx, cy + s*1.5], fill=NAVY_COLOR, width=2)

def jet(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s*2, cy),
        (cx + s*2, cy - s//2),
        (cx + s, cy),
        (cx + s*2, cy + s//2)
    ], fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    draw.polygon([
        (x0, y1),
        (x0 + int((x1-x0)*0.15), y0),
        (x0 + int((x1-x0)*0.85), y0),
        (x1, y1)
    ], fill=fill)
    draw.rectangle([x0 + int((x1-x0)*0.3), y0 - 20, x0 + int((x1-x0)*0.6), y0], fill=NAVY_COLOR)

def capitol_dome(draw, cx, base_y, s, fill):
    cx, base_y, s = int(cx), int(base_y), int(s)
    draw.rectangle([cx - s, base_y - s, cx + s, base_y], fill=fill)
    draw.arc([cx - s, base_y - s*2, cx + s, base_y], 180, 360, fill=fill, width=int(s*0.3))
    draw.line([cx, base_y - s*2 - int(s*0.5), cx, base_y - s*2], fill=fill, width=3)

def book_phone(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.rectangle([cx - s, cy - int(s*0.7), cx + s, cy + int(s*0.7)], fill=fill)
    draw.line([cx, cy - int(s*0.7), cx, cy + int(s*0.7)], fill=WHITE, width=3)

def chess_board(draw, x, y, s):
    x, y, s = int(x), int(y), int(s)
    size = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x + c*size, y + r*size, x + (c+1)*size, y + (r+1)*size], fill=NAVY_COLOR)

def quake_crack(draw, x, y, w, h):
    x, y, w, h = int(x), int(y), int(w), int(h)
    pts = [(x, y), (x + int(w*0.3), y + int(h*0.4)), (x + int(w*0.1), y + int(h*0.6)), (x + w, y + h)]
    for i in range(len(pts)-1):
        draw.line([pts[i], pts[i+1]], fill=RED_COLOR, width=4)

def coin_circle(draw, cx, cy, r, fill, label):
    cx, cy, r = int(cx), int(cy), int(r)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    font = get_font(int(r * 0.8), bold=True)
    bbox = draw.textbbox((0, 0), label, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w//2, cy - h//2 - 2), label, font=font, fill=WHITE)

def crown(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s, cy + s//2),
        (cx + s, cy + s//2),
        (cx + s//2, cy - s//2),
        (cx, cy),
        (cx - s//2, cy - s//2)
    ], fill=fill)


# -*- coding: utf-8 -*-
import sys
import os
from PIL import Image, ImageDraw, ImageFont

# Color palette
BG_COLOR = "#F7F1E3"
INK_COLOR = "#14213D"
RED_COLOR = "#C1272D"
NAVY_COLOR = "#1B2A4A"
TEAL_COLOR = "#0E7C7B"
GOLD_COLOR = "#D9A441"
WHITE = "#FFFFFF"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, int(size))

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        y += h + leading

def draw_chip(draw, x, y, text, fill):
    font = get_font(12, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x = 8
    pad_y = 4
    rect = [
        int(x),
        int(y),
        int(x + tw + pad_x * 2),
        int(y + th + pad_y * 2)
    ]
    draw.rounded_rectangle(rect, radius=4, fill=fill)
    draw.text((int(x + pad_x), int(y + pad_y)), text, font=font, fill=WHITE)
    return rect[2] - rect[0]

# Geometric scene helpers (all PIL primitives, integer coords)

def sky_gradient(img, y0, y1, top, bottom, x0=0, x1=1024):
    # Simple vertical linear gradient simulation
    draw = ImageDraw.Draw(img)
    y0, y1 = int(y0), int(y1)
    x0, x1 = int(x0), int(x1)
    r1, g1, b1 = ImageColor.getcolor(top, "RGB") if isinstance(top, str) else top[:3]
    r2, g2, b2 = ImageColor.getcolor(bottom, "RGB") if isinstance(bottom, str) else bottom[:3]
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        ratio = (y - y0) / float(h)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(x0, y), (x1, y)], fill=(r, g, b))

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x, y_top, y_bot, w = int(x), int(y_top), int(y_bot), int(w)
    steps = 8
    h_step = (y_bot - y_top) / steps
    for i in range(steps):
        cy = y_bot - i * h_step
        cw = w * (0.2 + 0.8 * (i / steps))
        cx = x + (i * 2)
        draw.ellipse([int(cx - cw/2), int(cy - h_step), int(cx + cw/2), int(cy)], fill=fill)

def flames(draw, x0, y_base, w):
    x0, y_base, w = int(x0), int(y_base), int(w)
    draw.polygon([
        (x0, y_base),
        (x0 + int(w*0.3), y_base - int(w*0.8)),
        (x0 + int(w*0.5), y_base - int(w*1.2)),
        (x0 + int(w*0.7), y_base - int(w*0.9)),
        (x0 + w, y_base)
    ], fill=RED_COLOR)
    draw.polygon([
        (x0 + int(w*0.2), y_base),
        (x0 + int(w*0.4), y_base - int(w*0.5)),
        (x0 + int(w*0.6), y_base)
    ], fill=GOLD_COLOR)

def building_row(draw, x0, base_y, widths, heights, fill, win=None):
    x = int(x0)
    base_y = int(base_y)
    for w, h in zip(widths, heights):
        w, h = int(w), int(h)
        top_y = base_y - h
        draw.rectangle([x, top_y, x + w, base_y], fill=fill)
        if win:
            wy = top_y + 10
            while wy < base_y - 10:
                draw.rectangle([x + 6, wy, x + 12, wy + 12], fill=win)
                draw.rectangle([x + w - 14, wy, x + w - 8, wy + 12], fill=win)
                wy += 20
        x += w

def chart_down(draw, x, y_base, w, n, fill):
    x, y_base, w, n = int(x), int(y_base), int(w), int(n)
    dx = w / max(1, n - 1)
    points = []
    for i in range(n):
        px = x + i * dx
        py = y_base - int((i * i * 4) % (w * 0.6)) - (i * 10)
        points.append((int(px), int(py)))
    for i in range(len(points) - 1):
        draw.line([points[i], points[i+1]], fill=fill, width=4)
    for pt in points:
        draw.ellipse([pt[0]-4, pt[1]-4, pt[0]+4, pt[1]+4], fill=WHITE)

def satellite(draw, cx, cy, s):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.ellipse([cx - s, cy - s//2, cx + s, cy + s//2], outline=NAVY_COLOR, width=3)
    draw.rectangle([cx - s*2, cy - s//4, cx - s, cy + s//4], fill=TEAL_COLOR)
    draw.rectangle([cx + s, cy - s//4, cx + s*2, cy + s//4], fill=TEAL_COLOR)
    draw.line([cx, cy + s//2, cx, cy + s*1.5], fill=NAVY_COLOR, width=2)

def jet(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s*2, cy),
        (cx + s*2, cy - s//2),
        (cx + s, cy),
        (cx + s*2, cy + s//2)
    ], fill=fill)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    draw.polygon([
        (x0, y1),
        (x0 + int((x1-x0)*0.15), y0),
        (x0 + int((x1-x0)*0.85), y0),
        (x1, y1)
    ], fill=fill)
    draw.rectangle([x0 + int((x1-x0)*0.3), y0 - 20, x0 + int((x1-x0)*0.6), y0], fill=NAVY_COLOR)

def capitol_dome(draw, cx, base_y, s, fill):
    cx, base_y, s = int(cx), int(base_y), int(s)
    draw.rectangle([cx - s, base_y - s, cx + s, base_y], fill=fill)
    draw.arc([cx - s, base_y - s*2, cx + s, base_y], 180, 360, fill=fill, width=int(s*0.3))
    draw.line([cx, base_y - s*2 - int(s*0.5), cx, base_y - s*2], fill=fill, width=3)

def book_phone(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.rectangle([cx - s, cy - int(s*0.7), cx + s, cy + int(s*0.7)], fill=fill)
    draw.line([cx, cy - int(s*0.7), cx, cy + int(s*0.7)], fill=WHITE, width=3)

def chess_board(draw, x, y, s):
    x, y, s = int(x), int(y), int(s)
    size = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x + c*size, y + r*size, x + (c+1)*size, y + (r+1)*size], fill=NAVY_COLOR)

def quake_crack(draw, x, y, w, h):
    x, y, w, h = int(x), int(y), int(w), int(h)
    pts = [(x, y), (x + int(w*0.3), y + int(h*0.4)), (x + int(w*0.1), y + int(h*0.6)), (x + w, y + h)]
    for i in range(len(pts)-1):
        draw.line([pts[i], pts[i+1]], fill=RED_COLOR, width=4)

def coin_circle(draw, cx, cy, r, fill, label):
    cx, cy, r = int(cx), int(cy), int(r)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    font = get_font(int(r * 0.8), bold=True)
    bbox = draw.textbbox((0, 0), label, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w//2, cy - h//2 - 2), label, font=font, fill=WHITE)

def crown(draw, cx, cy, s, fill):
    cx, cy, s = int(cx), int(cy), int(s)
    draw.polygon([
        (cx - s, cy + s//2),
        (cx + s, cy + s//2),
        (cx + s//2, cy - s//2),
        (cx, cy),
        (cx - s//2, cy - s//2)
    ], fill=fill)

def draw_variant1():
    img = Image.new("RGB", (1024, 1024), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    # (1) Masthead y 0-64 NAVY
    draw.rectangle([0, 0, 1024, 64], fill=NAVY_COLOR)
    font_mast = get_font(32, bold=True)
    text_mast = "SATURDAY 5 DECEMBER 2026"
    bbox = draw.textbbox((0, 0), text_mast, font=font_mast)
    tw = bbox[2] - bbox[0]
    draw.text(((1024 - tw)//2, 8), text_mast, font=font_mast, fill=GOLD_COLOR)

    font_sub = get_font(14, bold=False)
    text_sub = "40 STORIES  |  20 REGIONS"
    bbox_sub = draw.textbbox((0, 0), text_sub, font=font_sub)
    tw_sub = bbox_sub[2] - bbox_sub[0]
    draw.text(((1024 - tw_sub)//2, 44), text_sub, font=font_sub, fill=WHITE)

    # (2) Hero y 64-280, story 1
    sky_gradient(img, 64, 232, NAVY_COLOR, INK_COLOR)
    building_row(draw, 100, 210, [80, 100, 70, 90, 110], [100, 140, 90, 120, 150], "#0d1b2a", win=GOLD_COLOR)
    smoke_plume(draw, 350, 100, 180, 60, "#888888")
    flames(draw, 330, 210, 50)
    chart_down(draw, 650, 180, 250, 6, RED_COLOR)

    draw.rectangle([0, 232, 1024, 280], fill=NAVY_COLOR)
    font_h1 = get_font(24, bold=True)
    font_sub1 = get_font(14, bold=False)
    h1_lines = wrap_text(draw, "Bitcoin crashes below $50,000", font_h1, 980)
    draw_wrapped(draw, (512 - 200, 236), h1_lines[:1], font_h1, WHITE, leading=2)
    draw.text((512 - 180, 260), "Crypto slides on US encryption-security warning; fear at record low.", font=font_sub1, fill=GOLD_COLOR)

    # (3) Twelve scene cards y 280-848, 4 columns x 3 rows, stories 2-13
    stories_cards = [
        ("Ukraine", "Russian missiles hit Kyiv again", "Friday-evening ballistic attack; German embassy damaged, Berlin summons envoy.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, RED_COLOR, x, x+card_w), building_row(d, x+20, y+90, [30, 40, 30], [50, 70, 40], INK_COLOR), smoke_plume(d, x+80, y+30, y+90, 30, "#aaaaaa"))),
        ("Lebanon", "Grenade attack wounds 3 Lebanese soldiers", "Blast amid Hezbollah protests in Beirut.", lambda d, x, y: (sky_gradient(img, y, y+100, "#333333", NAVY_COLOR, x, x+card_w), quake_crack(d, x+20, y+20, 210, 60))),
        ("Russia", "Fire kills 5 at Russia's Sarov nuclear centre", "Blaze at main nuclear research site; no radiation risk reported.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, "#660000", x, x+card_w), flames(d, x+100, y+90, 40))),
        ("Europe", "Norway ousts Nobel Peace Prize chair", "Frydnes not reappointed, a first in the prize's 125-year history.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, TEAL_COLOR, x, x+card_w), crown(d, x+125, y+50, 30, GOLD_COLOR))),
        ("Sport", "Chess: Gukesh draws Game 9", "Sindarov holds two-point lead in World Championship in Geneva.", lambda d, x, y: (sky_gradient(img, y, y+100, "#eeeeee", "#cccccc", x, x+card_w), chess_board(d, x+85, y+20, 60))),
        ("India", "RBI hikes repo rate to 6%", "Reserve Bank lifts rate 50bp to tame inflation.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, GOLD_COLOR, x, x+card_w), chart_down(d, x+20, y+80, 210, 5, WHITE))),
        ("India", "India passes women's quota bills", "Parliament clears 33% women's reservation and delimitation.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, TEAL_COLOR, x, x+card_w), capitol_dome(d, x+125, y+90, 35, WHITE))),
        ("Asia", "Kim Jong Un ends China state visit", "North Korean leader wraps talks with Xi Jinping.", lambda d, x, y: (sky_gradient(img, y, y+100, "#880000", NAVY_COLOR, x, x+card_w), jet(d, x+125, y+50, 25, GOLD_COLOR))),
        ("World", "UN appeals for $2.8bn for Horn of Africa", "Hunger and famine risk drive emergency aid call.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, TEAL_COLOR, x, x+card_w), coin_circle(d, x+125, y+50, 30, GOLD_COLOR, "$"))),
        ("Mideast", "Winter rains flood Gaza camps", "Displaced families hit by torrential rain and flooding.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, "#336699", x, x+card_w), building_row(d, x+30, y+90, [40, 50, 40], [30, 50, 30], INK_COLOR))),
        ("US/Mideast", "Vance meets Qatar, UAE on Iran outreach", "Vice president coordinates diplomacy with Gulf officials.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, GOLD_COLOR, x, x+card_w), satellite(d, x+125, y+50, 20))),
        ("US/Tech", "Trump defends Nvidia chief Huang", "President backs CEO a day after Senate grilling on China chips.", lambda d, x, y: (sky_gradient(img, y, y+100, NAVY_COLOR, INK_COLOR, x, x+card_w), book_phone(d, x+125, y+50, 25, TEAL_COLOR)))
    ]

    card_w = 250
    card_h = 189
    gap = 8
    side_m = 8
    rows_y = [280, 469, 658]

    for idx, (chip_text, headline, summary, drawer) in enumerate(stories_cards):
        c = idx % 4
        r = idx // 4
        x = side_m + c * (card_w + gap)
        y = rows_y[r]

        # Outline card
        draw.rectangle([x, y, x + card_w, y + card_h], outline="#D0C9B9", width=1)
        draw.rectangle([x+1, y+1, x + card_w - 1, y + card_h - 1], fill=WHITE)

        # Scene top part y..y+100
        drawer(draw, x, y)

        # Text band y+100..y+189
        draw.line([x, y+100, x+card_w, y+100], fill="#D0C9B9", width=1)
        draw_chip(draw, x + 10, y + 106, chip_text, NAVY_COLOR)

        font_head = get_font(14, bold=True)
        h_lines = wrap_text(draw, headline, font_head, card_w - 20)
        draw_wrapped(draw, (x + 10, y + 134), h_lines[:2], font_head, INK_COLOR, leading=2)

        font_sum = get_font(11, bold=False)
        max_sum_w = card_w - 20
        words = summary.split()
        fit_summary = ""
        for word in words:
            test_str = (fit_summary + " " + word).strip()
            if draw.textlength(test_str, font=font_sum) <= max_sum_w:
                fit_summary = test_str
            else:
                break
        if fit_summary:
            draw.text((x + 10, y + 170), fit_summary, font=font_sum, fill="#555555")

    # (4) Briefs strip y 848-1024 NAVY
    draw.rectangle([0, 848, 1024, 1024], fill=NAVY_COLOR)
    font_bhead = get_font(14, bold=True)
    draw.text((12, 854), "MORE FROM 5 DECEMBER", font=font_bhead, fill=GOLD_COLOR)

    briefs = [
        "Fort Hood shooter faces firing squad today",
        "Ex-Trump adviser Bolton jailed 6 months",
        "Trump loses bid to sell seized oil tanker",
        "Hong Kong convicts Abby Choi killers",
        "Gonzalez returns to Venezuela",
        "US arrests Russian state TV reporter",
        "Estonia shuts border with Russia",
        "Israel backs foreign peacekeepers for Gaza",
        "Duterte ICC trial opens",
        "Hasina plans return to Bangladesh",
        "Syria won't pay Assad-era debts",
        "Joshua Wong appeals 10-year term",
        "WMO warns El Nino may run into 2027",
        "Macron: hire the young despite AI",
        "ADB gives Bangladesh $350m for schools",
        "Botswana cheetah has 4 cubs at Kuno",
        "Gagan Narang to lead Indian Olympic body",
        "Andhra, Baroda reach SMAT final",
        "World Soil Day and Volunteer Day",
        "Amarinder Singh rejoins Congress",
        "Mamata apologises to Bengal voters",
        "Rain, snow end Kashmir dry spell",
        "UK confirms 1.2bn miners' pension move",
        "UFC TONIGHT: Adesanya vs Magomedov",
        "Boxing TONIGHT: Benavidez vs Cieslak",
        "Abu Dhabi GP qualifying TODAY",
        "College title games TODAY"
    ]

    col_x = [12, 348, 684]
    max_w = 324
    font_brief = get_font(12, bold=False)

    for idx, text in enumerate(briefs):
        col = idx // 9
        row = idx % 9
        if col >= 3:
            break
        x = col_x[col]
        y = 874 + row * 14

        display_text = text
        while draw.textlength(display_text, font=font_brief) > max_w and len(display_text) > 3:
            display_text = display_text[:-4] + "..."

        draw.text((x, y), display_text, font=font_brief, fill=WHITE)

    font_footer = get_font(12, bold=False)
    footer_text = "All stories first reported 5 December 2026"
    ft_w = draw.textlength(footer_text, font=font_footer)
    draw.text(((1024 - ft_w)//2, 1006), footer_text, font=font_footer, fill=GOLD_COLOR)

    os.makedirs("output", exist_ok=True)
    img.save("output/generated_image.png")

def draw_variant2():
    img = Image.new("RGB", (1024, 1024), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Top banner y 0-64
    draw.rectangle([0, 0, 1024, 64], fill=NAVY_COLOR)
    font_mast = get_font(32, bold=True)
    text_mast = "SATURDAY 5 DECEMBER 2026"
    bbox = draw.textbbox((0, 0), text_mast, font=font_mast)
    tw = bbox[2] - bbox[0]
    draw.text(((1024 - tw)//2, 14), text_mast, font=font_mast, fill=GOLD_COLOR)

    # 2x3 grid for stories 1-6
    stories = [
        ("Markets", "Bitcoin crashes below $50,000", "Crypto slides on US encryption-security warning; fear at record low.", lambda d, x, y: (sky_gradient(img, y, y+70, NAVY_COLOR, INK_COLOR), chart_down(d, x+20, y+60, 250, 5, RED_COLOR))),
        ("Ukraine", "Russian missiles hit Kyiv again", "Friday-evening ballistic attack; German embassy damaged, Berlin summons envoy.", lambda d, x, y: (sky_gradient(img, y, y+70, NAVY_COLOR, RED_COLOR), building_row(d, x+20, y+65, [30, 40, 30], [30, 50, 35], INK_COLOR))),
        ("Lebanon", "Grenade attack wounds 3 Lebanese soldiers", "Blast amid Hezbollah protests in Beirut.", lambda d, x, y: (sky_gradient(img, y, y+70, "#333333", NAVY_COLOR), quake_crack(d, x+20, y+10, 250, 50))),
        ("Russia", "Fire kills 5 at Russia's Sarov nuclear centre", "Blaze at main nuclear research site; no radiation risk reported.", lambda d, x, y: (sky_gradient(img, y, y+70, NAVY_COLOR, "#660000"), flames(d, x+120, y+60, 40))),
        ("Europe", "Norway ousts Nobel Peace Prize chair", "Frydnes not reappointed, a first in the prize's 125-year history.", lambda d, x, y: (sky_gradient(img, y, y+70, NAVY_COLOR, TEAL_COLOR), crown(d, x+145, y+35, 25, GOLD_COLOR))),
        ("Sport", "Chess: Gukesh draws Game 9", "Sindarov holds two-point lead in World Championship in Geneva.", lambda d, x, y: (sky_gradient(img, y, y+70, "#eeeeee", "#cccccc"), chess_board(d, x+105, y+10, 50)))
    ]

    cols = 3
    rows = 2
    margin = 16
    avail_w = 1024 - (margin * (cols + 1))
    panel_w = avail_w // cols
    avail_h = 1024 - 64 - (margin * (rows + 1))
    panel_h = avail_h // rows

    for idx, (chip, head, summ, drawer) in enumerate(stories):
        c = idx % cols
        r = idx // cols
        x = margin + c * (panel_w + margin)
        y = 64 + margin + r * (panel_h + margin)

        draw.rectangle([x, y, x + panel_w, y + panel_h], outline="#D0C9B9", width=2)
        draw.rectangle([x+2, y+2, x + panel_w - 2, y + panel_h - 2], fill=WHITE)

        # Draw mini scene inside top of panel
        drawer(draw, x, y)
        draw.line([x, y+70, x + panel_w, y+70], fill="#D0C9B9", width=1)

        # Content
        draw_chip(draw, x + 12, y + 78, chip, NAVY_COLOR)
        font_head = get_font(15, bold=True)
        h_lines = wrap_text(draw, head, font_head, panel_w - 24)
        draw_wrapped(draw, (x + 12, y + 114), h_lines[:2], font_head, INK_COLOR, leading=2)

        font_sum = get_font(12, bold=False)
        sum_lines = wrap_text(draw, summ, font_sum, panel_w - 24)
        if sum_lines:
            draw.text((x + 12, y + 165), sum_lines[0], font=font_sum, fill="#555555")

    os.makedirs("output", exist_ok=True)
    img.save("output/generated_image.png")

def draw_variant3():
    img = Image.new("RGB", (1024, 1024), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Top banner y 0-64
    draw.rectangle([0, 0, 1024, 64], fill=NAVY_COLOR)
    font_mast = get_font(32, bold=True)
    text_mast = "SATURDAY 5 DECEMBER 2026"
    bbox = draw.textbbox((0, 0), text_mast, font=font_mast)
    tw = bbox[2] - bbox[0]
    draw.text(((1024 - tw)//2, 14), text_mast, font=font_mast, fill=GOLD_COLOR)

    # Story 1 Huge Headline Area y 74-280
    draw_chip(draw, 32, 80, "Markets", NAVY_COLOR)
    font_huge = get_font(28, bold=True)
    hlines = wrap_text(draw, "Bitcoin crashes below $50,000", font_huge, 960)
    draw_wrapped(draw, (32, 120), hlines[:2], font_huge, INK_COLOR, leading=4)
    font_sub = get_font(16, bold=False)
    draw.text((32, 195), "Crypto slides on US encryption-security warning; fear at record low.", font=font_sub, fill="#444444")

    # Red rule separator
    draw.rectangle([32, 230, 992, 236], fill=RED_COLOR)

    # Five horizontal brief rows for stories 2-6 (y 250 to 800)
    briefs = [
        ("Ukraine", "Russian missiles hit Kyiv again", "Friday-evening ballistic attack; German embassy damaged, Berlin summons envoy."),
        ("Lebanon", "Grenade attack wounds 3 Lebanese soldiers", "Blast amid Hezbollah protests in Beirut."),
        ("Russia", "Fire kills 5 at Russia's Sarov nuclear centre", "Blaze at main nuclear research site; no radiation risk reported."),
        ("Europe", "Norway ousts Nobel Peace Prize chair", "Frydnes not reappointed, a first in the prize's 125-year history."),
        ("Sport", "Chess: Gukesh draws Game 9", "Sindarov holds two-point lead in World Championship in Geneva.")
    ]

    row_y = 250
    for chip, head, summ in briefs:
        draw.rectangle([32, row_y, 992, row_y + 95], outline="#D0C9B9", width=1)
        draw.rectangle([33, row_y+1, 991, row_y + 94], fill=WHITE)
        draw_chip(draw, 48, row_y + 12, chip, TEAL_COLOR)
        
        font_bh = get_font(16, bold=True)
        draw.text((150, row_y + 12), head, font=font_bh, fill=INK_COLOR)
        
        font_bs = get_font(14, bold=False)
        s_lines = wrap_text(draw, summ, font_bs, 800)
        if s_lines:
            draw.text((48, row_y + 50), s_lines[0], font=font_bs, fill="#555555")
        row_y += 110

    # Bottom strip for ticker items (remaining stories)
    draw.rectangle([0, 840, 1024, 1024], fill=NAVY_COLOR)
    font_thead = get_font(14, bold=True)
    draw.text((32, 855), "MORE BREAKING NEWS TICKER:", font=font_thead, fill=GOLD_COLOR)

    ticker_items = [
        "• RBI hikes repo rate to 6%: Reserve Bank lifts rate 50bp to tame inflation.",
        "• India passes women's quota bills: Parliament clears 33% women's reservation."
    ]
    font_tick = get_font(14, bold=False)
    ty = 890
    for item in ticker_items:
        draw.text((32, ty), item, font=font_tick, fill=WHITE)
        ty += 30

    os.makedirs("output", exist_ok=True)
    img.save("output/generated_image.png")

if __name__ == "__main__":
    import shutil
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    fn = globals().get("draw_variant" + variant)
    if fn:
        fn()
        shutil.copyfile("output/generated_image.png", "variant_%s.png" % variant)
        print("wrote variant_%s.png" % variant)
    else:
        print(f"Variant {variant} not found")

if __name__ == "__main__":
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    fn = globals().get("draw_variant" + variant)
    if fn:
        fn()
    else:
        print(f"Variant {variant} not found")
