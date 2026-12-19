import math
import random

USE_ANSI = True

W, H = 124, 62
CHARS = " .':;-=+*#%@"

RESET = "\033[0m"
SILVER_DIM = "\033[38;5;240m"
SILVER_MID = "\033[38;5;248m"
SILVER_BRIGHT = "\033[38;5;255m"
RED_DEEP = "\033[38;5;52m"
RED_DARK = "\033[38;5;88m"
RED_MID = "\033[38;5;124m"
RED_BRIGHT = "\033[38;5;160m"
RED_GLOW = "\033[38;5;196m"
GOLD = "\033[38;5;214m"


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if ((y0 > y) != (y1 > y)) and (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-9) + x0):
            inside = not inside
    return inside


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def shade_char(intensity, edge=False, slope=0.0):
    if edge:
        if slope > 0.35:
            return "/"
        if slope < -0.35:
            return "\\"
        return "|"
    return CHARS[int(clamp(intensity) * (len(CHARS) - 1))]


def colorize(ch, color):
    if not USE_ANSI or ch == " ":
        return ch
    return f"{color}{ch}{RESET}"


def render():
    random.seed(7)

    # Tall, billowing crimson cape sweeping right and down behind legs
    cape_back = [
        (0.42, 0.24), (0.56, 0.23), (0.72, 0.31), (0.86, 0.50),
        (0.92, 0.72), (0.83, 0.80), (0.71, 0.75), (0.61, 0.86),
        (0.50, 0.78), (0.42, 0.65), (0.31, 0.76), (0.25, 0.68),
        (0.35, 0.44)
    ]

    # Slimmer, taller Valkyrie armor silhouette
    body = [
        (0.44, 0.21), (0.52, 0.21), (0.55, 0.33), (0.52, 0.43),
        (0.56, 0.62), (0.57, 0.90), (0.51, 0.91), (0.48, 0.66),
        (0.45, 0.91), (0.39, 0.90), (0.41, 0.62), (0.44, 0.43),
        (0.41, 0.33)
    ]

    # Shoulder scarf / crimson mantle wrap
    mantle = [
        (0.41, 0.24), (0.55, 0.24), (0.57, 0.31), (0.40, 0.30)
    ]

    # Winged Helm
    helm = [
        (0.45, 0.13), (0.48, 0.09), (0.51, 0.13),
        (0.51, 0.21), (0.48, 0.23), (0.45, 0.21)
    ]
    left_wing = [(0.45, 0.15), (0.38, 0.05), (0.42, 0.09), (0.44, 0.12)]
    right_wing = [(0.51, 0.15), (0.58, 0.05), (0.54, 0.09), (0.52, 0.12)]

    # Floating scarlet hair behind right shoulder
    hair = [
        (0.51, 0.16), (0.61, 0.19), (0.68, 0.29),
        (0.64, 0.35), (0.55, 0.29), (0.50, 0.22)
    ]

    petals = set()
    for _ in range(180):
        px = random.randint(1, W - 2)
        py = random.randint(1, H - 2)
        if random.random() < 0.7 or (px / W > 0.48):
            petals.add((px, py))

    lines = []
    for y in range(H):
        ny = y / float(H - 1)
        row = []
        for x in range(W):
            nx = x / float(W - 1)

            light = 1.0 - clamp(math.hypot((nx - 0.48) * 1.6, (ny - 0.26) * 1.1) * 1.1)
            ch = " "
            col = SILVER_MID

            blade_d = dist_to_segment(nx, ny, 0.41, 0.43, 0.10, 0.94)
            hilt_d = dist_to_segment(nx, ny, 0.45, 0.36, 0.41, 0.43)

            if blade_d < 0.0065:
                edge = 1.0 - blade_d / 0.0065
                ch = "/" if edge < 0.75 else "%"
                col = SILVER_BRIGHT
            elif hilt_d < 0.008:
                ch = "#"
                col = GOLD
            elif point_in_poly(nx, ny, left_wing) or point_in_poly(nx, ny, right_wing):
                feather = 0.5 + 0.5 * math.sin((nx - 0.48) * 110.0 - ny * 45.0)
                ch = shade_char(0.55 + 0.42 * feather)
                col = SILVER_BRIGHT if feather > 0.45 else SILVER_MID
            elif point_in_poly(nx, ny, helm):
                visor = 0.28 if abs(ny - 0.175) < 0.011 else 0.0
                val = 0.58 + 0.38 * light - visor
                ch = shade_char(val)
                col = SILVER_BRIGHT if val > 0.6 else SILVER_MID
            elif point_in_poly(nx, ny, mantle):
                fold = 0.5 + 0.5 * math.sin(nx * 40.0 + ny * 35.0)
                val = 0.40 + 0.52 * fold
                ch = shade_char(val)
                col = RED_GLOW if val > 0.72 else RED_BRIGHT
            elif point_in_poly(nx, ny, body):
                cx_dist = abs(nx - 0.48)
                ridge = clamp(1.0 - cx_dist * 12.0)
                texture = 0.5 + 0.5 * math.sin(nx * 70.0 - ny * 26.0)
                val = 0.24 + 0.45 * light + 0.22 * ridge + 0.12 * texture
                ch = shade_char(val)
                if 0.42 < ny < 0.44:
                    col = GOLD
                elif val > 0.70:
                    col = SILVER_BRIGHT
                elif val > 0.42:
                    col = SILVER_MID
                else:
                    col = SILVER_DIM
            elif point_in_poly(nx, ny, hair):
                strand = 0.5 + 0.5 * math.sin(ny * 85.0 + nx * 24.0)
                val = 0.30 + 0.45 * strand
                ch = shade_char(val)
                col = SILVER_BRIGHT if strand > 0.6 else SILVER_MID
            elif point_in_poly(nx, ny, cape_back):
                fold = 0.5 + 0.5 * math.sin(nx * 26.0 - ny * 18.0 + math.sin(ny * 9.0))
                val = 0.18 + 0.62 * fold * (0.45 + 0.55 * light)
                ch = shade_char(val)
                if val > 0.62:
                    col = RED_GLOW
                elif val > 0.44:
                    col = RED_BRIGHT
                elif val > 0.28:
                    col = RED_MID
                elif val > 0.18:
                    col = RED_DARK
                else:
                    col = RED_DEEP
            elif (x, y) in petals:
                ch = random.choice([".", "*", "`", "'"])
                col = RED_GLOW if random.random() > 0.5 else RED_BRIGHT

            row.append(colorize(ch, col))
        lines.append("".join(row))

    print("\n".join(lines))


if __name__ == "__main__":
    render()