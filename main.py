"""Draw a tiny flour-dusted kitchen robot proudly holding a lopsided loaf.

Pure standard library: renders a 1024x1024 RGB image in memory and writes
it as a PNG, so the entry runs anywhere Python 3 does.
"""

import math
import os
import struct
import zlib

W = H = 1024
pixels = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def blend_px(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for c in range(3):
            pixels[i + c] = int(pixels[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    reach = int(max(rx, ry)) + 2
    for y in range(cy - reach, cy + reach + 1):
        for x in range(cx - reach, cx + reach + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                   (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        circle(cx, cy, r, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               width // 2, color)


def soft_circle(cx, cy, r, color, alpha):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy) / r
            if d <= 1.0:
                blend_px(x, y, color, alpha * (1 - d * d))


# --- kitchen backdrop: warm wall, window light, counter -------------------
for y in range(H):
    t = y / H
    row = (int(252 - 26 * t), int(231 - 34 * t), int(196 - 30 * t))
    rect(0, y, W, y + 1, row)
rounded_rect(90, 90, 430, 470, 26, (255, 248, 224))       # window
rect(244, 90, 266, 470, (214, 164, 110))
rect(90, 266, 430, 288, (214, 164, 110))
circle(350, 170, 42, (255, 205, 92))                        # sun
ellipse(180, 190, 70, 26, (255, 255, 255))
ellipse(230, 175, 52, 22, (255, 255, 255))
rect(0, 800, W, H, (176, 116, 72))                          # counter
rect(0, 800, W, 828, (205, 145, 94))
for x in range(60, W, 190):                                 # counter boards
    rect(x, 828, x + 6, H, (158, 102, 62))
ellipse(512, 905, 330, 52, (146, 92, 56))                   # soft shadow

# hanging utensils, right side
for x, kind in ((800, "spoon"), (880, "whisk"), (950, "spatula")):
    thick_line(x, 110, x, 250, 10, (150, 104, 66))
    if kind == "spoon":
        ellipse(x, 300, 34, 52, (196, 205, 214))
        ellipse(x, 300, 22, 38, (222, 230, 238))
    elif kind == "whisk":
        for dx in (-30, -15, 0, 15, 30):
            thick_line(x, 250, x + dx, 360, 6, (196, 205, 214))
    else:
        rounded_rect(x - 34, 250, x + 34, 350, 14, (226, 120, 92))

# --- robot body ------------------------------------------------------------
steel = (168, 196, 214)
steel_dark = (110, 142, 168)
cream = (250, 246, 236)
rounded_rect(392, 560, 632, 830, 70, steel)                 # torso
rounded_rect(392, 560, 632, 640, 70, (188, 214, 230))
ellipse(512, 725, 86, 66, cream)                            # belly panel
circle(512, 705, 26, (238, 110, 92))                        # heart light
circle(503, 696, 8, (255, 190, 175))
for i, c in enumerate(((245, 183, 84), (120, 196, 150), (110, 170, 230))):
    circle(462 + i * 50, 772, 14, c)                        # buttons
rect(440, 822, 500, 880, steel_dark)                        # legs
rect(524, 822, 584, 880, steel_dark)
ellipse(462, 892, 62, 24, (84, 108, 132))                   # feet
ellipse(562, 892, 62, 24, (84, 108, 132))

# arms reaching up to hold the loaf overhead like a trophy
thick_line(410, 620, 335, 330, 44, steel)
thick_line(614, 620, 695, 315, 44, steel)
circle(330, 318, 40, steel_dark)                            # hands
circle(702, 302, 40, steel_dark)
for dx, dy in ((-26, -22), (0, -34), (26, -22)):            # fingers
    circle(330 + dx, 318 + dy, 15, steel_dark)
    circle(702 + dx, 302 + dy, 15, steel_dark)

# head
rounded_rect(372, 300, 652, 570, 90, steel)
rounded_rect(372, 300, 652, 400, 90, (196, 222, 238))
rect(340, 400, 376, 480, steel_dark)                        # ears
rect(648, 400, 684, 480, steel_dark)
circle(358, 440, 16, (238, 110, 92))
circle(666, 440, 16, (238, 110, 92))
thick_line(512, 300, 512, 238, 12, steel_dark)               # antenna
circle(512, 224, 22, (245, 183, 84))
rounded_rect(412, 360, 612, 520, 70, (38, 52, 72))          # face screen
# proud closed-happy eyes (arcs) and a big grin
for cx in (472, 552):
    for a in range(180, 361, 4):
        rad = math.radians(a)
        circle(int(cx + 30 * math.cos(rad)), int(438 + 26 * math.sin(rad)),
               8, (140, 230, 255))
for a in range(15, 166, 3):                                 # grin
    rad = math.radians(a)
    circle(int(512 + 44 * math.cos(rad)), int(452 + 40 * math.sin(rad)),
           8, (140, 230, 255))
ellipse(430, 472, 26, 15, (246, 150, 140))                   # blush
ellipse(594, 472, 26, 15, (246, 150, 140))

# small tilted chef hat peeking out beside the loaf
circle(392, 300, 46, (255, 255, 255))
circle(440, 282, 52, (255, 255, 255))
ellipse(420, 322, 84, 26, (238, 238, 244), angle=-0.16)

# --- the hilariously lopsided loaf, held high ------------------------------
ellipse(515, 252, 215, 118, (196, 128, 64), angle=-0.20)    # crust shadow
ellipse(512, 230, 215, 118, (224, 160, 88), angle=-0.20)    # crust
ellipse(430, 182, 120, 66, (240, 188, 116), angle=-0.20)    # golden top
ellipse(640, 268, 92, 58, (210, 142, 74), angle=-0.20)      # sagging end
for i in range(4):                                          # score slashes
    cx, cy = 400 + i * 74, 190 + i * 17
    ellipse(cx, cy, 34, 11, (252, 230, 190), angle=0.55)
soft_circle(430, 174, 90, (255, 244, 214), 0.35)            # flour dusting

# flour everywhere: on the robot, in the air, on the counter
for cx, cy, r in ((420, 350, 34), (620, 590, 40), (455, 640, 30),
                  (585, 800, 36), (380, 760, 26), (660, 360, 28)):
    soft_circle(cx, cy, r, (255, 255, 255), 0.55)
for cx, cy, r in ((250, 560, 16), (760, 620, 20), (300, 700, 13),
                  (720, 300, 15), (180, 420, 12), (850, 760, 17),
                  (512, 130, 14), (120, 640, 11), (910, 500, 12)):
    soft_circle(cx, cy, r, (255, 255, 255), 0.8)
ellipse(300, 880, 110, 22, (250, 244, 232))                  # spilled flour
ellipse(740, 895, 90, 18, (250, 244, 232))
# sparkles of pride
for cx, cy in ((250, 300), (790, 210), (700, 700), (215, 780)):
    thick_line(cx - 22, cy, cx + 22, cy, 7, (245, 183, 84))
    thick_line(cx, cy - 22, cx, cy + 22, 7, (245, 183, 84))


def write_png(path):
    raw = b"".join(
        b"\x00" + bytes(pixels[y * W * 3:(y + 1) * W * 3]) for y in range(H)
    )

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    write_png(os.path.join(output_dir, "entry.png"))


if __name__ == "__main__":
    main()
