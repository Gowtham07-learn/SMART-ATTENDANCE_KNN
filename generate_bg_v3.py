from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import math
import random

# Dimensions
WIDTH = 1280
HEIGHT = 763

# Palette (Cyberpunk High Contrast)
BG_COLOR = (2, 5, 15)
GRID_COLOR = (200, 0, 255, 80) # Magenta Grid
GRID_GLOW = (200, 0, 255, 20)
HUD_CYAN = (0, 255, 255)
HUD_BLUE = (0, 120, 255)
HUD_PINK = (255, 0, 150)
TEXT_WHITE = (240, 255, 255)

# Fonts
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_TECH = "C:/Windows/Fonts/consola.ttf" # Fixed width
FONT_MAIN = "C:/Windows/Fonts/segoeuil.ttf" # Light modern font

def create_perspective_grid(width, height):
    # Create a larger image to draw grid then crop/transform? 
    # Simpler: Draw lines radiating from vanishing point
    base = Image.new('RGBA', (width, height), (0,0,0,0))
    draw = ImageDraw.Draw(base)
    
    vp_x, vp_y = width / 2, height / 2 # Vanishing point
    horizon_y = height * 0.4
    
    # 1. Floor Grid (Verticals)
    # Lines radiating from VP
    for i in range(-width, width*2, 80):
        # We only draw below horizon
        # Lerp from VP to bottom edge
        # Line from (vp_x, horizon_y) to (i, height)
        draw.line([(vp_x, horizon_y), (i, height)], fill=GRID_COLOR, width=2)
        
    # 2. Floor Grid (Horizontals) - purely horizontal, spacing increases exponentially
    y = height
    spacing = 10
    while y > horizon_y:
        draw.line([(0, y), (width, y)], fill=GRID_COLOR, width=1)
        y -= spacing
        spacing *= 0.8 # lines get closer as they go up
        if spacing < 2: break
        
    # Blur for glow
    glow = base.filter(ImageFilter.GaussianBlur(3))
    base = Image.alpha_composite(glow, base)
    return base

def draw_hud_rings(draw, cx, cy, max_radius):
    # Draw various rings/arcs
    for r in range(50, max_radius, 40):
        start_angle = random.randint(0, 360)
        end_angle = start_angle + random.randint(30, 200)
        
        color = HUD_CYAN if random.random() > 0.5 else HUD_BLUE
        if random.random() < 0.2: color = HUD_PINK
        
        width = random.randint(1, 3)
        draw.arc([cx-r, cy-r, cx+r, cy+r], start=start_angle, end=end_angle, fill=color, width=width)
        
        # Decorate arc endpoints with dots
        # (math needed for endpoints, skipping for simplicity/speed)
        
def draw_circuit_lines(draw, x, y, w, h, color):
    # Draw tech-y lines on edges
    draw.line([(x, y), (x+w/4, y)], fill=color, width=2)
    draw.line([(x, y), (x, y+h/4)], fill=color, width=2)
    # Circle at corner
    draw.ellipse([x-3, y-3, x+3, y+3], fill=color)

# Setup
img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)

# 1. Gradient Background (Deep Space)
draw = ImageDraw.Draw(img, 'RGBA')
# Radial gradient center
for r in range(800, 0, -10):
    alpha = int(20 * (r/800))
    draw.ellipse([WIDTH/2-r, HEIGHT/2-r, WIDTH/2+r, HEIGHT/2+r], fill=(0, 20, 60, alpha))

# 2. Perspective Grid (Bottom half)
grid_layer = create_perspective_grid(WIDTH, HEIGHT)
img.paste(grid_layer, (0, 0), grid_layer)

# 3. HUD Rings (Background decoration)
draw_hud_rings(draw, WIDTH*0.8, HEIGHT*0.5, 300)

# 4. Scanlines
scanline_layer = Image.new('RGBA', (WIDTH, HEIGHT), (0,0,0,0))
sl_draw = ImageDraw.Draw(scanline_layer)
for y in range(0, HEIGHT, 4):
    sl_draw.line([(0, y), (WIDTH, y)], fill=(0, 0, 0, 50), width=1)
img.paste(scanline_layer, (0,0), scanline_layer)

# 5. UI LAYOUT
# Left Frame (Video)
fx, fy, fw, fh = 180, 80, 330, 580
# Frame Glow
for i in range(10):
    draw.rectangle([fx-i, fy-i, fx+fw+i, fy+fh+i], outline=(0, 255, 255, max(0, 15-i)), width=1)
draw.rectangle([fx, fy, fx+fw, fy+fh], outline=HUD_CYAN, width=2)
# Tech Corners
draw_circuit_lines(draw, fx, fy, fw, fh, HUD_CYAN) # TL
draw_circuit_lines(draw, fx+fw, fy+fh, -fw, -fh, HUD_CYAN) # BR

# Video Label
try:
    font_main = ImageFont.truetype(FONT_MAIN, 20)
    font_title = ImageFont.truetype(FONT_BOLD, 70)
    font_tech = ImageFont.truetype(FONT_TECH, 16)
except:
    font_main = ImageFont.load_default()
    font_title = ImageFont.load_default()
    font_tech = ImageFont.load_default()

draw.rectangle([fx, fy-30, fx+100, fy], fill=HUD_CYAN)
draw.text((fx+5, fy-25), "LIVE FEED", font=font_tech, fill=(0,0,0))

# Right Panel (Glass Content)
px, py = 600, 80
# Glass BG
glass = Image.new('RGBA', (600, 580), (10, 20, 40, 180)) # Darker glass
gdraw = ImageDraw.Draw(glass)
# Glass Shine
gdraw.line([(0, 0), (600, 0)], fill=(255, 255, 255, 100), width=2)
# Border
gdraw.rectangle([0, 0, 599, 579], outline=(0, 100, 200), width=1)

img.paste(glass, (px, py), glass)

# Text Content
draw = ImageDraw.Draw(img, 'RGBA')
draw.text((px+30, py+50), "BIOMETRIC", font=ImageFont.truetype(FONT_BOLD, 30), fill=HUD_BLUE)
draw.text((px+30, py+80), "ATTENDANCE", font=font_title, fill=TEXT_WHITE)

# Divider with glowing ball
draw.line([(px+30, py+170), (px+500, py+170)], fill=HUD_PINK, width=2)
draw.ellipse([px+500-5, py+170-5, px+500+5, py+170+5], fill=HUD_PINK)

# Stats/Data Grid
gx, gy = px+30, py+220
# Fake code streams
code_lines = [
    "INITIALIZING NEURAL NET...",
    "LOADING HAAR CASCADES...",
    "CONNECTING TO SECURE DB...",
    "CAMERA SENSOR: ONLINE",
    "LATENCY: 12ms",
    "ENCRYPTION: AES-256"
]
for i, line in enumerate(code_lines):
    color = (100, 255, 100) if "ONLINE" in line or "AES" in line else (150, 150, 200)
    draw.text((gx, gy + i*30), f">> {line}", font=font_tech, fill=color)

# Large Status Pill
pill_rect = [px+30, py+450, px+300, py+520]
draw.rounded_rectangle(pill_rect, radius=10, fill=(0, 50, 20), outline=HUD_CYAN, width=2)
draw.text((px+50, py+470), "SYSTEM READY", font=ImageFont.truetype(FONT_BOLD, 30), fill=HUD_CYAN)

# Vignette (Darken corners final pass)
vignette = Image.new('RGBA', (WIDTH, HEIGHT), (0,0,0,0))
vdraw = ImageDraw.Draw(vignette)
# Manual varying rects is slow/ugly, let's use radial gradient logic inversely or just simple rects
# Simple bars for cinematic feel
vdraw.rectangle([0, 0, WIDTH, 20], fill=(0,0,0,255))
vdraw.rectangle([0, HEIGHT-20, WIDTH, HEIGHT], fill=(0,0,0,255))
img.paste(vignette, (0,0), vignette)

# Save
img = img.convert("RGB")
img.save("background_v3.jpeg", quality=95)
print("V3 Background Generated.")
