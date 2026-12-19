"""Animated RGB ASCII city. Run: python3 winter_city.py"""
from pathlib import Path
import math
import random
import pygame
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
IMAGE = ROOT / 'winter_city.png'
FPS = 30
GLYPHS = ' .,:;irsx253hMH#%@'

pygame.init()
font = pygame.font.SysFont('menlo,monospace', 8)
CW, CH = font.size('M')[0], font.get_linesize()
source = Image.open(IMAGE).convert('RGB')
info = pygame.display.Info()
W = min(1440, int(info.current_w * .92))
H = min(int(W * source.height / source.width), int(info.current_h * .82))
W = min(W, int(H * source.width / source.height))
COLS, ROWS = W // CW, H // CH
W, H = COLS * CW, ROWS * CH
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption('Winter City | RGB ASCII | Esc to exit')
clock = pygame.time.Clock()
rng = random.Random(12)

# Sample the source into one RGB value per character cell.
rgb = np.asarray(source.resize((COLS, ROWS), Image.Resampling.LANCZOS), dtype=np.float32)
luma = rgb @ np.array([.2126, .7152, .0722])
indices = np.clip((np.sqrt(luma / 255) * (len(GLYPHS)-1)).astype(int), 0, len(GLYPHS)-1)
base = pygame.Surface((W,H)).convert()
base.fill((3,5,12))
cache = {}
beacons = []

def glyph(ch, color):
    key = (ch, tuple(color))
    if key not in cache:
        cache[key] = font.render(ch, True, key[1]).convert_alpha()
    return cache[key]

# Cache the static architecture; never randomize it per frame.
for y in range(ROWS):
    for x in range(COLS):
        c = rgb[y,x]
        pos = (x*CW,y*CH)
        bg = tuple(np.clip(c*.42,0,255).astype(int))
        base.fill(bg, (*pos,CW,CH))
        ch = GLYPHS[indices[y,x]]
        color = tuple(np.clip(c*1.85+7,0,255).astype(int))
        base.blit(glyph(ch,color),pos)
        if c[0] > 65 and c[0] > c[2]*1.6 and c[0] > c[1]*1.8:
            beacons.append((pos,ch,color,bg))

# Each particle has its own depth, speed, and wind drift.
flakes=[]
for _ in range(230):
    depth=rng.random()
    flakes.append([rng.uniform(0,W),rng.uniform(0,H),depth,rng.uniform(0,math.tau)])
snow_sprites=[]
for ch,c in [('.',(70,88,120)),('+',(125,151,190)),('*',(205,220,242))]:
    snow_sprites.append(glyph(ch,c))

running=True
paused=False
t=0.0
while running:
    dt=min(clock.tick(FPS)/1000,.05)
    for event in pygame.event.get():
        if event.type==pygame.QUIT: running=False
        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_ESCAPE: running=False
            elif event.key==pygame.K_SPACE: paused=not paused
    if not paused: t+=dt
    screen.blit(base,(0,0))
    # Modulate existing red pixels, retaining their original positions.
    pulse=.72+.28*math.sin(t*2.1)
    for pos,ch,c,bg in beacons:
        screen.fill(bg,(*pos,CW,CH))
        color=tuple(int(v*pulse) for v in c)
        screen.blit(font.render(ch,True,color),pos)
    for f in flakes:
        x,y,d,phase=f
        if not paused:
            x=(x+dt*(5+12*math.sin(t*.6+phase)))%W
            y+=dt*(12+65*d)
            if y>=H: y=0; x=rng.uniform(0,W)
            f[0],f[1]=x,y
        screen.blit(snow_sprites[min(2,int(d*3))],(int(x//CW)*CW,int(y//CH)*CH))
    pygame.display.flip()
pygame.quit()
