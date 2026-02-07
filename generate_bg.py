from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
import random

# Dimensions
WIDTH = 1280
HEIGHT = 763

# Colors
BG_TOP = (5, 10, 20)       # Deep Space Blue
BG_BOTTOM = (10, 20, 40)   # Dark Tech Blue
NEON_CYAN = (0, 240, 255)
NEON_BLUE = (0, 120, 255)
NEON_GREEN = (0, 255, 100)
TEXT_WHITE = (240, 240, 255)
GLASS_BG = (20, 30, 50, 180) # Semi-transparent dark blue
GLASS_BORDER = (100, 200, 255, 100)

# Fonts
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REGULAR = "C:/Windows/Fonts/arial.ttf"
FONT_CODE = "C:/Windows/Fonts/consola.ttf"
FONT_TITLE_SIZE = 64
FONT_SUBTITLE_SIZE = 32
FONT_BODY_SIZE = 20

def create_gradient(width, height, start_color, end_color):
    base = Image.new('RGBA', (width, height), start_color)
    top = Image.new('RGBA', (width, height), end_color)
    mask = Image.new('L', (width, height))
    mask_data = []
    for y in range(height):
        mask_data.extend([int(255 * (y / height) * 0.8)] * width) # 0.8 to keep top darker
    mask.putdata(mask_data)
    base.paste(top, (0, 0), mask)
    return base

def draw_hex_grid(draw, width, height, size=40, color=(0, 255, 255, 10)):
    # Simple honeycomb pattern
    # h = size, w = size * sqrt(3)
    dx = size * 1.5
    dy = size * 1.732 
    for x in range(0, width + int(dx), int(dx)):
        for y in range(0, height + int(dy), int(dy)):
            offset_y = 0 if (x // int(dx)) % 2 == 0 else dy / 2
            # Draw hexagon center roughly
            cx, cy = x, y + offset_y
            # Draw a faint circle/hex point
            r = 1
            draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color)
            
            # Occasionally draw lines between connections
            if random.random() < 0.2:
                 draw.line([(cx, cy), (cx+dx, cy+dy/2+offset_y)], fill=color, width=1)

def glass_panel(img, x, y, w, h, radius=20):
    # Create a separate image for blur effect (simulated by overlay)
    overlay = Image.new('RGBA', img.size, (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    
    # Fill
    d.rounded_rectangle([x, y, x+w, y+h], radius=radius, fill=GLASS_BG, outline=None)
    
    # Gradient Border (Top-heavy for shine)
    # Since PIL doesn't support gradient stroke easily, we draw lines
    d.line([(x+radius, y), (x+w-radius, y)], fill=(255,255,255,150), width=2) # Top Shine
    d.rounded_rectangle([x, y, x+w, y+h], radius=radius, outline=GLASS_BORDER, width=1)
    
    # Composite
    img.alpha_composite(overlay)

# Initialize
img = create_gradient(WIDTH, HEIGHT, BG_TOP, BG_BOTTOM)
draw = ImageDraw.Draw(img, 'RGBA')

# 1. Background Effects
draw_hex_grid(draw, WIDTH, HEIGHT)

# Bokeh/Glows
for _ in range(15):
    cx = random.randint(0, WIDTH)
    cy = random.randint(0, HEIGHT)
    r = random.randint(50, 300)
    color = NEON_BLUE if random.random() > 0.5 else NEON_CYAN
    alpha = random.randint(5, 20)
    
    # Draw circle with radial gradient simulation (multiple circles)
    for i in range(r, 0, -20):
        draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=color + (int(alpha * (i/r)),))

# 2. Frame Container (Left)
# Keep exact spot: 180, 80, 510, 660
frame_x, frame_y = 180, 80
frame_w, frame_h = 330, 580 # 510-180=330, 660-80=580
rect = [frame_x, frame_y, frame_x+frame_w, frame_y+frame_h]

# Tech Corners
c_len = 40
bg_rect_color = (0, 10, 20, 200)
draw.rectangle(rect, fill=bg_rect_color, outline=NEON_BLUE, width=2)

# Glow rect behind
for i in range(15):
    draw.rectangle([frame_x-i, frame_y-i, frame_x+frame_w+i, frame_y+frame_h+i], outline=(0, 200, 255, max(0, 10-i)), width=1)

# Corner Brackets
draw.line([(frame_x-5, frame_y), (frame_x+c_len, frame_y)], fill=NEON_CYAN, width=4)
draw.line([(frame_x, frame_y-5), (frame_x, frame_y+c_len)], fill=NEON_CYAN, width=4)

draw.line([(frame_x+frame_w-c_len, frame_y), (frame_x+frame_w+5, frame_y)], fill=NEON_CYAN, width=4)
draw.line([(frame_x+frame_w, frame_y-5), (frame_x+frame_w, frame_y+c_len)], fill=NEON_CYAN, width=4)

draw.line([(frame_x-5, frame_y+frame_h), (frame_x+c_len, frame_y+frame_h)], fill=NEON_CYAN, width=4)
draw.line([(frame_x, frame_y+frame_h+5), (frame_x, frame_y+frame_h-c_len)], fill=NEON_CYAN, width=4)

draw.line([(frame_x+frame_w-c_len, frame_y+frame_h), (frame_x+frame_w+5, frame_y+frame_h)], fill=NEON_CYAN, width=4)
draw.line([(frame_x+frame_w, frame_y+frame_h+5), (frame_x+frame_w, frame_y+frame_h-c_len)], fill=NEON_CYAN, width=4)


# 3. Right Panel (Glass)
panel_x, panel_y = 600, 80
glass_panel(img, panel_x, panel_y, 600, 580)

# Fonts
try:
    font_title = ImageFont.truetype(FONT_BOLD, FONT_TITLE_SIZE)
    font_sub = ImageFont.truetype(FONT_REGULAR, FONT_SUBTITLE_SIZE)
    font_body = ImageFont.truetype(FONT_REGULAR, FONT_BODY_SIZE)
    font_code = ImageFont.truetype(FONT_CODE, 18)
except Exception as e:
    print(f"Font loading error: {e}")
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()
    font_body = ImageFont.load_default()

# Overlay Draw (created anew after glass panel composite)
draw = ImageDraw.Draw(img, 'RGBA')

# Text Header
draw.text((panel_x + 40, panel_y + 40), "AI ACCESS CONTROL", font=font_sub, fill=NEON_BLUE)
draw.text((panel_x + 40, panel_y + 80), "ATTENDANCE SYSTEM", font=font_title, fill=TEXT_WHITE)

# Decorative Line
draw.line([(panel_x + 40, panel_y + 160), (panel_x + 400, panel_y + 160)], fill=NEON_CYAN, width=2)

# Features
features = [
    "BIOMETRIC IDENTIFICATION",
    "REAL-TIME LOGGING",
    "LIVENESS DETECTION",
    "ENCRYPTED DATABASE"
]

y_pos = panel_y + 200
for feat in features:
    # Checkbox
    draw.rectangle([panel_x + 40, y_pos+5, panel_x + 55, y_pos+20], outline=NEON_GREEN, width=2)
    # Checkmark
    draw.line([(panel_x+42, y_pos+12), (panel_x+47, y_pos+17), (panel_x+53, y_pos+8)], fill=NEON_GREEN, width=2)
    
    draw.text((panel_x + 70, y_pos), feat, font=font_body, fill=TEXT_WHITE)
    y_pos += 50

# Time/Date Box (Placeholder for aesthetics)
draw.rectangle([panel_x + 40, panel_y + 450, panel_x + 240, panel_y + 500], outline=NEON_BLUE, width=1)
draw.text((panel_x + 55, panel_y + 465), "SYSTEM STATUS: ONLINE", font=font_code, fill=NEON_BLUE)
    
# Bottom Status Bar (Active)
draw.rounded_rectangle([panel_x + 300, panel_y + 440, panel_x + 550, panel_y + 510], radius=35, fill=(0, 255, 100, 20), outline=NEON_GREEN, width=2)
draw.text((panel_x + 345, panel_y + 460), "SCANNING ACTIVE", font=font_sub, fill=NEON_GREEN)

# Save
img = img.convert("RGB")
img.save("background_cyber.jpeg", quality=98)
print("Cyber background generated.")
