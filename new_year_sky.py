import pygame, random, math

pygame.init()
W, H = 1280, 720
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Countdown 2027")
clock = pygame.time.Clock()
FINAL_TEXT = "2027"

def hsv(h):
    c = pygame.Color(0)
    c.hsva = (h % 360, 80, 100, 100)
    return (c.r, c.g, c.b)

def text_points(txt, size=400, step=6):
    f = pygame.font.SysFont("arial", size=size, bold=True)
    s = f.render(txt, True, (255, 255, 255), (0, 0, 0))
    w, h = s.get_size()
    pts = []
    for x in range(0, w, step):
        for y in range(0, h, step):
            if s.get_at((x, y))[0] > 128:
                pts.append((x - w / 2, y - h / 2))
    return pts

# ---------- background ----------
def make_background():
    bg = pygame.Surface((W, H))
    for y in range(H):
        k = y / H
        pygame.draw.line(bg, (int(5 + 15 * k), int(5 + 12 * k), int(25 + 40 * k)), (0, y), (W, y))
    for _ in range(200):
        c = random.randint(120, 255)
        bg.set_at((random.randint(0, W - 1), random.randint(0, H - 250)), (c, c, c))
    # forest: several layers, far to near
    layers = [(90, (8, 20, 25), 0.55), (60, (5, 14, 18), 0.75), (30, (2, 8, 10), 1.0)]
    for base_y_off, col, scale in layers:
        x = -40
        while x < W + 40:
            th = random.randint(110, 230) * scale
            tw = th * 0.45
            by = H - base_y_off + random.randint(-10, 20)
            for i in range(4):
                top = by - th + i * th * 0.22
                half = tw * (0.35 + i * 0.22)
                pygame.draw.polygon(bg, col, [(x, top), (x - half, top + th * 0.4), (x + half, top + th * 0.4)])
            pygame.draw.rect(bg, col, (x - 4, by - 10, 8, 40))
            x += random.randint(int(25 * scale), int(55 * scale))
        pygame.draw.rect(bg, col, (0, H - base_y_off + 25, W, base_y_off))
    return bg

bg = make_background()

# ---------- fireworks ----------
particles = []

class P:
    def __init__(self, x, y, vx, vy, color, life, grav=0.05, size=2):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.life, self.max, self.grav, self.size = color, life, life, grav, size
    def update(self):
        self.vx *= 0.985
        self.vy = self.vy * 0.985 + self.grav
        self.x += self.vx; self.y += self.vy
        self.life -= 1
        return self.life > 0
    def draw(self):
        a = max(0, self.life / self.max)
        c = tuple(int(v * a) for v in self.color)
        pygame.draw.circle(screen, c, (int(self.x), int(self.y)), self.size)

class ShapeP:
    def __init__(self, cx, cy, tx, ty, color):
        self.cx, self.cy, self.tx, self.ty, self.color = cx, cy, tx, ty, color
        self.age = 0
        self.form = 50
        self.hold = 110
        self.fall = 70
        self.x, self.y = cx, cy
        self.glow = False
    def update(self):
        self.age += 1
        if self.age <= self.form:
            t = self.age / self.form
            e = 1 - (1 - t) ** 3
            self.x = self.cx + (self.tx - self.cx) * e
            self.y = self.cy + (self.ty - self.cy) * e
        elif self.age > self.form + self.hold:
            self.y += 0.8 + (self.age - self.form - self.hold) * 0.04
        return self.age < self.form + self.hold + self.fall
    def draw(self):
            glow = False
    cache = {}

    def draw(self):
        over = self.age - self.form - self.hold
        a = 1 if over < 0 else max(0, 1 - over / self.fall)
        tw = 0.8 + 0.2 * random.random()
        c = tuple(int(v * a * tw) for v in self.color)

        if self.glow:
            if self.color not in self.cache:
                halo = pygame.Surface((28, 28))
                for r, k in ((13, 0.025), (9, 0.05), (5, 0.10)):
                    pygame.draw.circle(halo, tuple(int(v * k) for v in self.color), (14, 14), r)
                self.cache[self.color] = halo
            screen.blit(self.cache[self.color], (int(self.x) - 14, int(self.y) - 14),
                        special_flags=pygame.BLEND_RGB_ADD)
            # slow pulse
            pulse = 0.85 + 0.15 * math.sin(self.age * 0.08)
            c = tuple(int(v * pulse) for v in self.color)

        pygame.draw.circle(screen, c, (int(self.x), int(self.y)), 3)

def burst(x, y, n=90):
    hue = random.randint(0, 360)
    for _ in range(n):
        ang = random.random() * math.tau
        sp = random.random() * 5 + 1
        col = hsv(hue + random.randint(-30, 30))
        particles.append(P(x, y, math.cos(ang) * sp, math.sin(ang) * sp, col, random.randint(50, 90)))

def shape_burst(x, y, txt, size=400):
    color = random.choice([(255, 215, 90), (255, 120, 120), (120, 220, 255), (170, 255, 150)])
    for ox, oy in text_points(txt, size):
        p = ShapeP(x, y, x + ox, y + oy, color)
        if txt == FINAL_TEXT:
            p.hold = 10**9   # never starts falling
            p.glow = True
        particles.append(p)
    burst(x, y, 60)

class Rocket:
    def __init__(self, x, target_y, txt=None, size=0):
        self.x, self.y = x, H - 120
        self.ty, self.txt, self.size = target_y, txt, size
        self.speed = 11
    def update(self):
        self.y -= self.speed
        self.speed *= 0.985
        particles.append(P(self.x + random.uniform(-1, 1), self.y, random.uniform(-.3, .3),
                           random.uniform(.5, 1.5), (255, 190, 90), 25, 0.02, 2))
        if self.y <= self.ty or self.speed < 2:
            if self.txt:
                shape_burst(self.x, self.y, self.txt, self.size)
            else:
                burst(self.x, self.y)
            return False
        return True
    def draw(self):
        pygame.draw.circle(screen, (255, 240, 200), (int(self.x), int(self.y)), 3)

# ---------- timeline ----------
rockets = []
start = pygame.time.get_ticks()
schedule = [(1.0, "3"), (4.5, "2"), (8.0, "1"), (11.5, FINAL_TEXT)]
next_i = 0
finale_start = None
running = True

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            running = False
    t = (pygame.time.get_ticks() - start) / 1000

    if next_i < len(schedule) and t >= schedule[next_i][0]:
        txt = schedule[next_i][1]
        size = 400 if len(txt) == 1 else 250
        rockets.append(Rocket(W // 2, 260, txt, size))
        if txt == FINAL_TEXT:
            finale_start = t + 3.5
        next_i += 1

    # finale: sky full of fireworks
    if finale_start and t >= finale_start and random.random() < 0.15:
        rockets.append(Rocket(random.randint(100, W - 100), random.randint(80, 350)))

    screen.blit(bg, (0, 0))
    rockets[:] = [r for r in rockets if r.update()]
    particles[:] = [p for p in particles if p.update()]
    for p in particles: p.draw()
    for r in rockets: r.draw()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()