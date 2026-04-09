import pygame
import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import sys

pygame.init()
pygame.mixer.init()

# ── 화면 설정 ──────────────────────────────────────────
W, H = 1280, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🎆 세상 모든 폭죽 제작소")
clock = pygame.time.Clock()

# ── 폰트 ──────────────────────────────────────────────
try:
    FONT_KR = pygame.font.SysFont("malgun gothic", 16)
    FONT_KR_LG = pygame.font.SysFont("malgun gothic", 22)
    FONT_KR_XL = pygame.font.SysFont("malgun gothic", 30)
    FONT_KR_SM = pygame.font.SysFont("malgun gothic", 13)
except:
    FONT_KR = pygame.font.SysFont(None, 16)
    FONT_KR_LG = pygame.font.SysFont(None, 22)
    FONT_KR_XL = pygame.font.SysFont(None, 30)
    FONT_KR_SM = pygame.font.SysFont(None, 13)

# ── 색상 팔레트 ───────────────────────────────────────
BLACK   = (0, 0, 0)
WHITE   = (255, 255, 255)
GRAY    = (80, 80, 100)
LGRAY   = (140, 140, 160)
DGRAY   = (30, 30, 45)
PANEL   = (20, 20, 35)
PANEL2  = (30, 30, 50)
GOLD    = (255, 215, 0)
HIGHLIGHT = (60, 60, 90)

# ── 폭죽 색상 목록 ────────────────────────────────────
COLOR_PRESETS = {
    "빨강":   [(255,60,60),(255,120,80),(255,40,40)],
    "주황":   [(255,140,0),(255,180,60),(255,100,0)],
    "노랑":   [(255,240,0),(255,255,100),(240,200,0)],
    "초록":   [(0,220,80),(80,255,120),(0,180,60)],
    "하늘":   [(0,180,255),(80,220,255),(0,140,220)],
    "파랑":   [(40,80,255),(80,120,255),(20,60,200)],
    "보라":   [(180,0,255),(220,80,255),(140,0,200)],
    "분홍":   [(255,80,180),(255,140,210),(220,40,140)],
    "하양":   [(255,255,255),(220,220,255),(200,200,240)],
    "금빛":   [(255,215,0),(255,245,100),(200,160,0)],
    "은빛":   [(200,200,220),(240,240,255),(160,160,200)],
    "무지개": [(255,60,60),(255,180,0),(255,255,0),(0,220,80),(0,180,255),(180,0,255)],
}

# ── 폭죽 타입 ─────────────────────────────────────────
FIREWORK_TYPES = {
    "표준형":     {"desc": "고르게 퍼지는 기본 폭죽", "icon": "✦"},
    "별똥별":     {"desc": "꼬리를 남기며 떨어지는 별", "icon": "★"},
    "버드나무":   {"desc": "아래로 흘러내리는 우아한 폭죽", "icon": "🌿"},
    "반지형":     {"desc": "완벽한 원을 그리는 폭죽", "icon": "⭕"},
    "하트형":     {"desc": "하트 모양으로 터지는 폭죽", "icon": "♥"},
    "나비형":     {"desc": "나비 날개 모양의 폭죽", "icon": "🦋"},
    "소용돌이":   {"desc": "나선을 그리며 퍼지는 폭죽", "icon": "🌀"},
    "크로스":     {"desc": "십자 방향으로 퍼지는 폭죽", "icon": "✚"},
    "이중폭발":   {"desc": "두 번 연속 터지는 폭죽", "icon": "💥"},
    "별자리":     {"desc": "별자리 모양으로 배열되는 폭죽", "icon": "⭐"},
    "폭포형":     {"desc": "위에서 아래로 쏟아지는 폭죽", "icon": "💧"},
    "크리스마스": {"desc": "빨강+초록 이중 원 폭죽", "icon": "🎄"},
    "피닉스":     {"desc": "불꽃처럼 타오르는 폭죽", "icon": "🔥"},
    "눈꽃":       {"desc": "눈꽃 결정 모양의 폭죽", "icon": "❄"},
    "성운":       {"desc": "안개처럼 퍼지는 성운 폭죽", "icon": "🌌"},
    "토성형":     {"desc": "고리를 가진 행성 폭죽", "icon": "🪐"},
    "팝콘":       {"desc": "불규칙하게 튀는 폭죽", "icon": "🍿"},
    "초신성":     {"desc": "거대하게 폭발하는 폭죽", "icon": "💫"},
}

# ── 효과 목록 ─────────────────────────────────────────
EFFECTS = {
    "반짝임":   {"desc": "입자가 반짝반짝 빛남"},
    "꼬리효과": {"desc": "입자마다 긴 꼬리 생성"},
    "중력강화": {"desc": "빠르게 떨어짐"},
    "무중력":   {"desc": "천천히 사라짐"},
    "연기":     {"desc": "연기 잔상 남김"},
    "분열":     {"desc": "한 번 더 분열됨"},
    "소리":     {"desc": "폭발음 효과"},
    "지연폭발": {"desc": "느리게 퍼짐"},
}

# ── 입자 크기 ─────────────────────────────────────────
SIZE_OPTIONS = {"소": 1.0, "중": 1.8, "대": 2.8, "초대": 4.0}

# ── 입자 수 ───────────────────────────────────────────
COUNT_OPTIONS = {"적음": 40, "보통": 80, "많음": 140, "폭발": 220}

# ─────────────────────────────────────────────────────
@dataclass
class RecipeSlot:
    fw_type: str = "표준형"
    color_key: str = "빨강"
    size_key: str = "중"
    count_key: str = "보통"
    effects: List[str] = field(default_factory=list)
    name: str = "나의 폭죽"

# ─────────────────────────────────────────────────────
@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: Tuple[int,int,int]
    life: float          # 0~1
    max_life: float
    size: float
    trail: List         = field(default_factory=list)
    sub_exploded: bool  = False
    gravity: float      = 0.08
    twinkle: bool       = False
    twinkle_t: float    = 0.0

    def update(self, dt: float, effects: List[str]):
        self.twinkle_t += dt * 8
        if "중력강화" in effects:
            self.gravity = 0.18
        elif "무중력" in effects:
            self.gravity = 0.01
        if "꼬리효과" in effects:
            self.trail.append((self.x, self.y, self.life))
            if len(self.trail) > 12:
                self.trail.pop(0)
        else:
            self.trail.append((self.x, self.y, self.life))
            if len(self.trail) > 4:
                self.trail.pop(0)
        self.x  += self.vx * dt * 60
        self.y  += self.vy * dt * 60
        self.vy += self.gravity * dt * 60
        self.vx *= (0.985 if "꼬리효과" not in effects else 0.992)
        self.life -= dt / self.max_life
        if "반짝임" in effects:
            self.twinkle = True

    @property
    def alpha(self) -> float:
        return max(0.0, self.life)

    @property
    def alive(self) -> bool:
        return self.life > 0

# ─────────────────────────────────────────────────────
@dataclass
class Rocket:
    x: float
    y: float
    tx: float
    ty: float
    speed: float = 7.0
    trail: List = field(default_factory=list)

    def update(self, dt):
        dx = self.tx - self.x
        dy = self.ty - self.y
        dist = math.hypot(dx, dy)
        self.trail.append((self.x, self.y))
        if len(self.trail) > 20:
            self.trail.pop(0)
        if dist < self.speed * dt * 60:
            return True
        nx = dx / dist
        ny = dy / dist
        self.x += nx * self.speed * dt * 60
        self.y += ny * self.speed * dt * 60
        return False

# ─────────────────────────────────────────────────────
class FireworkBurst:
    def __init__(self, x, y, recipe: RecipeSlot):
        self.x = x
        self.y = y
        self.recipe = recipe
        self.particles: List[Particle] = []
        self.smoke: List[dict] = []
        self.phase = 1
        self.phase2_timer = 0.4
        self._spawn_phase1()

    def _colors(self):
        key = self.recipe.color_key
        cols = COLOR_PRESETS[key]
        if key == "무지개":
            return cols
        return cols

    def _make_particle(self, angle, speed, color, life_mul=1.0) -> Particle:
        size_mul = SIZE_OPTIONS[self.recipe.size_key]
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        base_life = random.uniform(0.7, 1.2) * life_mul
        if "지연폭발" in self.recipe.effects:
            base_life *= 1.6
        return Particle(
            x=self.x, y=self.y,
            vx=vx, vy=vy,
            color=color,
            life=base_life, max_life=base_life,
            size=random.uniform(1.8, 3.2) * size_mul,
            twinkle="반짝임" in self.recipe.effects,
        )

    def _spawn_phase1(self):
        fw = self.recipe.fw_type
        colors = self._colors()
        n = COUNT_OPTIONS[self.recipe.count_key]
        speed_base = 2.2 + SIZE_OPTIONS[self.recipe.size_key] * 0.5

        if fw == "표준형":
            for i in range(n):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(speed_base * 0.4, speed_base * 1.2)
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "별똥별":
            for i in range(n):
                a = random.uniform(-math.pi * 0.8, -math.pi * 0.2)
                s = random.uniform(speed_base * 0.8, speed_base * 2.0)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=1.5)
                self.particles.append(p)

        elif fw == "버드나무":
            for i in range(n):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(speed_base * 0.3, speed_base * 1.0)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=2.0)
                p.gravity = 0.12
                self.particles.append(p)

        elif fw == "반지형":
            for i in range(n):
                a = (i / n) * math.pi * 2
                s = speed_base * 1.1
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "하트형":
            for i in range(n):
                t = (i / n) * math.pi * 2
                hx = 16 * math.sin(t) ** 3
                hy = -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t))
                mag = math.hypot(hx, hy)
                a = math.atan2(hy, hx)
                s = speed_base * 0.9
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "나비형":
            for i in range(n):
                t = (i / n) * math.pi * 2
                r = math.exp(math.cos(t)) - 2*math.cos(4*t)
                a = t
                s = abs(r) * speed_base * 0.5
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "소용돌이":
            for i in range(n):
                t = (i / n) * math.pi * 4
                r = t / (math.pi * 4) * speed_base * 1.5
                a = t
                c = random.choice(colors)
                p = self._make_particle(a, r, c, life_mul=1.3)
                self.particles.append(p)

        elif fw == "크로스":
            for i in range(n):
                angles = [0, math.pi/2, math.pi, 3*math.pi/2]
                a = random.choice(angles) + random.uniform(-0.2, 0.2)
                s = random.uniform(speed_base * 0.5, speed_base * 1.8)
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "이중폭발":
            self.phase2_timer = 0.5
            for i in range(n // 2):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(speed_base * 0.3, speed_base * 0.8)
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "별자리":
            points = random.randint(5, 8)
            for i in range(n):
                angle_step = math.pi * 2 / points
                p_idx = i % points
                a = p_idx * angle_step + random.uniform(-0.15, 0.15)
                s = speed_base * random.choice([0.7, 1.2]) + random.uniform(-0.2, 0.2)
                c = random.choice(colors)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "폭포형":
            for i in range(n):
                a = random.uniform(math.pi * 0.3, math.pi * 0.7)
                s = random.uniform(speed_base * 0.5, speed_base * 1.5)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=1.5)
                p.gravity = 0.15
                self.particles.append(p)

        elif fw == "크리스마스":
            colors_r = COLOR_PRESETS["빨강"]
            colors_g = COLOR_PRESETS["초록"]
            for i in range(n):
                a = (i / n) * math.pi * 2
                inner = i % 2 == 0
                s = speed_base * (0.6 if inner else 1.1)
                c = random.choice(colors_r if inner else colors_g)
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "피닉스":
            for i in range(n):
                a = random.uniform(-math.pi * 0.9, -math.pi * 0.1) + random.uniform(-0.3, 0.3)
                s = random.uniform(speed_base * 0.6, speed_base * 2.0)
                r = min(255, int(200 + random.randint(0,55)))
                g = random.randint(60, 180)
                c = (r, g, 0)
                p = self._make_particle(a, s, c, life_mul=1.2)
                p.gravity = 0.05
                self.particles.append(p)

        elif fw == "눈꽃":
            arms = 6
            for i in range(n):
                arm = i % arms
                a = arm * (math.pi * 2 / arms)
                branch = (i // arms) % 3
                a += branch * (math.pi / (arms * 2)) * random.choice([-1, 1])
                s = speed_base * random.uniform(0.5, 1.2)
                c = random.choice(COLOR_PRESETS["하양"] + COLOR_PRESETS["하늘"])
                self.particles.append(self._make_particle(a, s, c))

        elif fw == "성운":
            for i in range(n):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(0.1, speed_base * 0.6)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=2.5)
                p.gravity = 0.005
                self.particles.append(p)

        elif fw == "토성형":
            for i in range(n):
                if i < n * 0.5:
                    a = (i / (n * 0.5)) * math.pi * 2
                    s = speed_base * 1.0
                    c = random.choice(colors)
                    self.particles.append(self._make_particle(a, s, c))
                elif i < n * 0.75:
                    a = random.uniform(0.2, 0.8) * math.pi
                    s = speed_base * 1.6
                    c = random.choice(COLOR_PRESETS["금빛"])
                    p = self._make_particle(a, s, c)
                    p.gravity = 0.02
                    self.particles.append(p)
                else:
                    a = random.uniform(0, math.pi * 2)
                    s = random.uniform(speed_base * 0.1, speed_base * 0.4)
                    c = random.choice(colors)
                    self.particles.append(self._make_particle(a, s, c))

        elif fw == "팝콘":
            for i in range(n):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(0.3, speed_base * 2.5)
                c = random.choice(colors)
                p = self._make_particle(a, s, c)
                p.vx += random.uniform(-1, 1) * speed_base
                p.vy += random.uniform(-1, 1) * speed_base
                self.particles.append(p)

        elif fw == "초신성":
            for i in range(n):
                a = random.uniform(0, math.pi * 2)
                s = random.uniform(speed_base * 1.5, speed_base * 3.5)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=1.8)
                self.particles.append(p)
            # 중심 섬광
            for i in range(30):
                a = random.uniform(0, math.pi * 2)
                self.particles.append(self._make_particle(a, 0.2, (255,255,255), life_mul=0.3))

    def _spawn_phase2(self):
        colors = self._colors()
        n = COUNT_OPTIONS[self.recipe.count_key] // 2
        speed_base = 1.5
        for i in range(n):
            a = random.uniform(0, math.pi * 2)
            s = random.uniform(speed_base * 0.5, speed_base * 1.5)
            c = random.choice(colors)
            p = self._make_particle(a, s, c, life_mul=0.8)
            self.particles.append(p)

    def update(self, dt):
        if self.recipe.fw_type == "이중폭발" and self.phase == 1:
            self.phase2_timer -= dt
            if self.phase2_timer <= 0:
                self.phase = 2
                self._spawn_phase2()

        effects = self.recipe.effects
        for p in self.particles:
            p.update(dt, effects)

        # 분열 효과
        if "분열" in effects:
            new_ps = []
            for p in self.particles:
                if p.life < 0.3 and not p.sub_exploded and p.life > 0:
                    p.sub_exploded = True
                    for _ in range(4):
                        a = random.uniform(0, math.pi * 2)
                        np_ = Particle(
                            x=p.x, y=p.y,
                            vx=p.vx + math.cos(a) * 1.5,
                            vy=p.vy + math.sin(a) * 1.5,
                            color=p.color,
                            life=0.4, max_life=0.4,
                            size=p.size * 0.6,
                        )
                        new_ps.append(np_)
            self.particles.extend(new_ps)

        # 연기
        if "연기" in effects:
            for p in self.particles[:5]:
                self.smoke.append({
                    "x": p.x, "y": p.y,
                    "vx": random.uniform(-0.3, 0.3),
                    "vy": random.uniform(-0.5, -0.1),
                    "life": random.uniform(0.5, 1.0),
                    "size": random.uniform(4, 10),
                })
        for s in self.smoke:
            s["x"] += s["vx"]
            s["y"] += s["vy"]
            s["life"] -= dt * 0.5
        self.smoke = [s for s in self.smoke if s["life"] > 0]
        self.particles = [p for p in self.particles if p.alive]

    @property
    def alive(self):
        return len(self.particles) > 0 or len(self.smoke) > 0


# ─────────────────────────────────────────────────────
def draw_text(surf, text, font, color, x, y, center=False):
    img = font.render(text, True, color)
    r = img.get_rect()
    if center:
        r.center = (x, y)
    else:
        r.topleft = (x, y)
    surf.blit(img, r)
    return r


def draw_particles(surf, bursts: List[FireworkBurst]):
    for burst in bursts:
        # 연기
        for s in burst.smoke:
            a = int(s["life"] * 60)
            col = (a, a, a)
            pygame.draw.circle(surf, col, (int(s["x"]), int(s["y"])), int(s["size"]))

        for p in burst.particles:
            if not p.alive:
                continue
            alpha_val = p.alpha
            # 꼬리
            for j, (tx, ty, tlife) in enumerate(p.trail[:-1]):
                t_alpha = (j / max(len(p.trail), 1)) * alpha_val * 0.5
                r = max(0, min(255, int(p.color[0] * t_alpha)))
                g = max(0, min(255, int(p.color[1] * t_alpha)))
                b = max(0, min(255, int(p.color[2] * t_alpha)))
                if r + g + b < 5:
                    continue
                pygame.draw.circle(surf, (r, g, b), (int(tx), int(ty)), max(1, int(p.size * 0.5 * t_alpha)))

            # 반짝임 처리
            if p.twinkle:
                twinkle_mul = abs(math.sin(p.twinkle_t)) * 0.5 + 0.5
                alpha_val *= twinkle_mul

            r = max(0, min(255, int(p.color[0] * alpha_val)))
            g = max(0, min(255, int(p.color[1] * alpha_val)))
            b = max(0, min(255, int(p.color[2] * alpha_val)))
            if r + g + b < 3:
                continue
            sz = max(1, int(p.size))
            # 광원 효과 (글로우)
            if sz >= 2:
                glow_r = max(0, min(255, r // 3))
                glow_g = max(0, min(255, g // 3))
                glow_b = max(0, min(255, b // 3))
                pygame.draw.circle(surf, (glow_r, glow_g, glow_b),
                                   (int(p.x), int(p.y)), sz + 2)
            pygame.draw.circle(surf, (r, g, b), (int(p.x), int(p.y)), sz)


def draw_rocket(surf, rocket: Rocket):
    for i, (rx, ry) in enumerate(rocket.trail):
        a = i / len(rocket.trail)
        c = (int(255 * a), int(180 * a), int(60 * a))
        pygame.draw.circle(surf, c, (int(rx), int(ry)), max(1, int(3 * a)))
    pygame.draw.circle(surf, (255, 220, 100), (int(rocket.x), int(rocket.y)), 3)


# ─────────────────────────────────────────────────────
# UI 패널 구성요소
# ─────────────────────────────────────────────────────
PANEL_X = W - 320
PANEL_W = 320

class Button:
    def __init__(self, x, y, w, h, text, color=GRAY, text_color=WHITE, font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = tuple(min(255, c + 40) for c in color)
        self.text_color = text_color
        self.font = font or FONT_KR
        self.active = False
        self.active_color = (80, 160, 255)

    def draw(self, surf, mouse_pos):
        hov = self.rect.collidepoint(mouse_pos)
        if self.active:
            col = self.active_color
        elif hov:
            col = self.hover_color
        else:
            col = self.color
        pygame.draw.rect(surf, col, self.rect, border_radius=6)
        pygame.draw.rect(surf, LGRAY, self.rect, 1, border_radius=6)
        img = self.font.render(self.text, True, self.text_color)
        r = img.get_rect(center=self.rect.center)
        surf.blit(img, r)

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class Selector:
    """옵션 중 하나를 선택하는 버튼 그룹"""
    def __init__(self, x, y, w, options: list, selected_idx: int = 0, font=None):
        self.x = x
        self.y = y
        self.w = w
        self.options = options
        self.selected = selected_idx
        self.font = font or FONT_KR_SM
        bw = (w - (len(options) - 1) * 4) // len(options)
        self.buttons = []
        for i, opt in enumerate(options):
            bx = x + i * (bw + 4)
            btn = Button(bx, y, bw, 26, opt, GRAY, WHITE, self.font)
            self.buttons.append(btn)

    def draw(self, surf, mouse_pos):
        for i, btn in enumerate(self.buttons):
            btn.active = (i == self.selected)
            btn.draw(surf, mouse_pos)

    def handle(self, event) -> bool:
        for i, btn in enumerate(self.buttons):
            if btn.clicked(event):
                self.selected = i
                return True
        return False

    @property
    def value(self):
        return self.options[self.selected]


# ─────────────────────────────────────────────────────
class Game:
    def __init__(self):
        self.bursts: List[FireworkBurst] = []
        self.rockets: List[Tuple[Rocket, RecipeSlot]] = []
        self.recipe = RecipeSlot()
        self.bg_surface = pygame.Surface((W, H))
        self.bg_surface.fill(BLACK)
        self.particle_surface = pygame.Surface((W, H), pygame.SRCALPHA)
        self.fade_surface = pygame.Surface((W, H))
        self.fade_surface.fill((0, 0, 10))

        # 저장된 레시피 목록
        self.saved_recipes: List[RecipeSlot] = []
        self.selected_saved = -1

        # 자동 발사 모드
        self.auto_mode = False
        self.auto_timer = 0.0
        self.auto_interval = 1.2

        # UI 상태
        self.ui_mode = "craft"  # craft / library
        self.scroll_offset = 0
        self.show_hint = True
        self.hint_timer = 4.0
        self.launch_count = 0
        self.stars = [(random.randint(0, W), random.randint(0, H//2),
                       random.uniform(0.3, 1.0)) for _ in range(120)]

        self._build_ui()

    def _build_ui(self):
        px = PANEL_X + 10
        pw = PANEL_W - 20

        # 탭 버튼
        self.tab_craft = Button(PANEL_X, 10, 155, 34, "✦ 제작", DGRAY)
        self.tab_lib   = Button(PANEL_X + 158, 10, 155, 34, "★ 보관함", DGRAY)

        # ── 폭죽 타입 선택 ──
        type_names = list(FIREWORK_TYPES.keys())
        self.type_btns: List[Button] = []
        cols = 3
        bw = (pw - (cols - 1) * 4) // cols
        for i, name in enumerate(type_names):
            row = i // cols
            col = i % cols
            bx = px + col * (bw + 4)
            by = 60 + row * 30
            btn = Button(bx, by, bw, 26, name, GRAY, WHITE, FONT_KR_SM)
            self.type_btns.append(btn)

        # ── 색상 선택 ──
        color_names = list(COLOR_PRESETS.keys())
        cols_c = 4
        bw_c = (pw - (cols_c - 1) * 4) // cols_c
        self.color_btns: List[Button] = []
        ty_offset = 60 + math.ceil(len(type_names) / 3) * 30 + 30
        for i, name in enumerate(color_names):
            row = i // cols_c
            col = i % cols_c
            bx = px + col * (bw_c + 4)
            by = ty_offset + row * 30
            c = COLOR_PRESETS[name][0]
            btn = Button(bx, by, bw_c, 26, name, (c[0]//3, c[1]//3, c[2]//3), c, FONT_KR_SM)
            self.color_btns.append(btn)

        # ── 크기 선택 ──
        size_offset = ty_offset + math.ceil(len(color_names) / 4) * 30 + 30
        self.size_sel = Selector(px, size_offset, pw, list(SIZE_OPTIONS.keys()), 1)

        # ── 개수 선택 ──
        count_offset = size_offset + 36
        self.count_sel = Selector(px, count_offset, pw, list(COUNT_OPTIONS.keys()), 1)

        # ── 효과 선택 ──
        effect_offset = count_offset + 36
        eff_names = list(EFFECTS.keys())
        cols_e = 4
        bw_e = (pw - (cols_e - 1) * 4) // cols_e
        self.effect_btns: List[Button] = []
        for i, name in enumerate(eff_names):
            row = i // cols_e
            col = i % cols_e
            bx = px + col * (bw_e + 4)
            by = effect_offset + row * 30
            btn = Button(bx, by, bw_e, 26, name, GRAY, WHITE, FONT_KR_SM)
            self.effect_btns.append(btn)

        eff_rows = math.ceil(len(eff_names) / cols_e)
        bottom_y = effect_offset + eff_rows * 30 + 14

        # ── 발사 버튼 ──
        self.launch_btn = Button(px, bottom_y, pw, 38, "🚀 발사!", (40, 120, 40), GOLD, FONT_KR_LG)
        self.auto_btn   = Button(px, bottom_y + 44, pw // 2 - 2, 30, "자동발사 OFF", GRAY, WHITE, FONT_KR_SM)
        self.save_btn   = Button(px + pw // 2 + 2, bottom_y + 44, pw // 2 - 2, 30, "💾 저장", GRAY, WHITE, FONT_KR_SM)
        self.clear_btn  = Button(px, bottom_y + 80, pw, 28, "화면 지우기", (80, 30, 30), (255, 120, 120), FONT_KR_SM)

        # 발사 안내 텍스트 위치
        self.bottom_y = bottom_y

        # 라이브러리 탭 버튼
        self.lib_launch_btn = Button(px, H - 80, pw, 34, "🚀 선택한 폭죽 발사", (40,120,40), GOLD, FONT_KR_SM)
        self.lib_delete_btn = Button(px, H - 40, pw // 2 - 2, 28, "🗑 삭제", (100,30,30), (255,120,120), FONT_KR_SM)
        self.lib_load_btn   = Button(px + pw // 2 + 2, H - 40, pw // 2 - 2, 28, "편집으로", GRAY, WHITE, FONT_KR_SM)

    def _sync_ui(self):
        """레시피 → UI 동기화"""
        for i, btn in enumerate(self.type_btns):
            btn.active = (btn.text == self.recipe.fw_type)
        for i, btn in enumerate(self.color_btns):
            btn.active = (btn.text == self.recipe.color_key)
        for i, btn in enumerate(self.effect_btns):
            btn.active = (btn.text in self.recipe.effects)
        size_keys = list(SIZE_OPTIONS.keys())
        self.size_sel.selected = size_keys.index(self.recipe.size_key)
        count_keys = list(COUNT_OPTIONS.keys())
        self.count_sel.selected = count_keys.index(self.recipe.count_key)

    def launch(self, tx=None, ty=None, recipe=None):
        if recipe is None:
            recipe = self.recipe
        if tx is None:
            tx = random.randint(W // 5, W // 5 * 3)
        if ty is None:
            ty = random.randint(H // 5, H // 2)
        sx = random.randint(W // 5, W // 5 * 3)
        rocket = Rocket(sx, H - 10, tx, ty, speed=9.0 + random.uniform(-1, 2))
        self.rockets.append((rocket, recipe))
        self.launch_count += 1

    def handle_event(self, event):
        mouse = pygame.mouse.get_pos()

        # 탭 전환
        if self.tab_craft.clicked(event):
            self.ui_mode = "craft"
        if self.tab_lib.clicked(event):
            self.ui_mode = "library"

        if self.ui_mode == "craft":
            # 폭죽 타입
            for btn in self.type_btns:
                if btn.clicked(event):
                    self.recipe.fw_type = btn.text
                    for b in self.type_btns:
                        b.active = False
                    btn.active = True

            # 색상
            for btn in self.color_btns:
                if btn.clicked(event):
                    self.recipe.color_key = btn.text
                    for b in self.color_btns:
                        b.active = False
                    btn.active = True

            # 크기
            if self.size_sel.handle(event):
                self.recipe.size_key = self.size_sel.value

            # 개수
            if self.count_sel.handle(event):
                self.recipe.count_key = self.count_sel.value

            # 효과 토글
            for btn in self.effect_btns:
                if btn.clicked(event):
                    if btn.text in self.recipe.effects:
                        self.recipe.effects.remove(btn.text)
                        btn.active = False
                    else:
                        self.recipe.effects.append(btn.text)
                        btn.active = True

            # 발사
            if self.launch_btn.clicked(event):
                self.launch()
                self.show_hint = False

            # 자동 발사 토글
            if self.auto_btn.clicked(event):
                self.auto_mode = not self.auto_mode
                self.auto_btn.text = f"자동발사 {'ON' if self.auto_mode else 'OFF'}"
                self.auto_btn.color = (40, 100, 40) if self.auto_mode else GRAY

            # 저장
            if self.save_btn.clicked(event):
                import copy
                r = copy.deepcopy(self.recipe)
                r.name = f"{r.fw_type} #{len(self.saved_recipes)+1}"
                self.saved_recipes.append(r)

            # 화면 지우기
            if self.clear_btn.clicked(event):
                self.bursts.clear()
                self.rockets.clear()
                self.bg_surface.fill(BLACK)

            # 화면 클릭 → 해당 위치에 발사
            if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and event.pos[0] < PANEL_X):
                self.launch(event.pos[0], event.pos[1])
                self.show_hint = False

        elif self.ui_mode == "library":
            # 라이브러리 목록 클릭
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(self.saved_recipes):
                    ry = 60 + i * 44 - self.scroll_offset
                    rect = pygame.Rect(PANEL_X + 10, ry, PANEL_W - 20, 38)
                    if rect.collidepoint(event.pos):
                        self.selected_saved = i
                        break
            if event.type == pygame.MOUSEWHEEL:
                self.scroll_offset = max(0, self.scroll_offset - event.y * 20)

            if self.lib_launch_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.launch(recipe=self.saved_recipes[self.selected_saved])
            if self.lib_delete_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.saved_recipes.pop(self.selected_saved)
                    self.selected_saved = min(self.selected_saved, len(self.saved_recipes) - 1)
            if self.lib_load_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    import copy
                    self.recipe = copy.deepcopy(self.saved_recipes[self.selected_saved])
                    self._sync_ui()
                    self.ui_mode = "craft"

            # 화면 클릭 → 발사
            if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and event.pos[0] < PANEL_X):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.launch(event.pos[0], event.pos[1],
                                recipe=self.saved_recipes[self.selected_saved])
                else:
                    self.launch(event.pos[0], event.pos[1])

    def update(self, dt):
        # 로켓 업데이트
        done = []
        for rocket, recipe in self.rockets:
            if rocket.update(dt):
                done.append((rocket, recipe))
        for rocket, recipe in done:
            self.rockets.remove((rocket, recipe))
            self.bursts.append(FireworkBurst(rocket.x, rocket.y, recipe))
        self.bursts = [b for b in self.bursts if b.alive]
        for b in self.bursts:
            b.update(dt)

        # 자동 발사
        if self.auto_mode:
            self.auto_timer += dt
            if self.auto_timer >= self.auto_interval:
                self.auto_timer = 0
                self.auto_interval = random.uniform(0.8, 2.0)
                self.launch()

        # 힌트 타이머
        if self.show_hint:
            self.hint_timer -= dt

    def draw(self):
        mouse = pygame.mouse.get_pos()

        # 배경 페이드 (잔상)
        self.fade_surface.set_alpha(18)
        screen.blit(self.fade_surface, (0, 0))

        # 별
        for sx, sy, bright in self.stars:
            b = int(bright * 180 * (0.7 + 0.3 * math.sin(time.time() * bright * 2)))
            pygame.draw.circle(screen, (b, b, b + 20), (sx, sy), 1)

        # 지평선
        pygame.draw.line(screen, (30, 30, 50), (0, H - 10), (PANEL_X, H - 10), 1)

        # 로켓
        for rocket, _ in self.rockets:
            draw_rocket(screen, rocket)

        # 폭죽 입자
        draw_particles(screen, self.bursts)

        # ── UI 패널 ──────────────────────────────────
        panel_rect = pygame.Rect(PANEL_X, 0, PANEL_W, H)
        panel_surf = pygame.Surface((PANEL_W, H), pygame.SRCALPHA)
        panel_surf.fill((15, 15, 28, 220))
        screen.blit(panel_surf, (PANEL_X, 0))

        # 패널 경계선
        pygame.draw.line(screen, (50, 50, 80), (PANEL_X, 0), (PANEL_X, H), 2)

        # 탭 버튼
        self.tab_craft.active = (self.ui_mode == "craft")
        self.tab_lib.active   = (self.ui_mode == "library")
        self.tab_craft.draw(screen, mouse)
        self.tab_lib.draw(screen, mouse)

        if self.ui_mode == "craft":
            self._draw_craft_panel(mouse)
        else:
            self._draw_library_panel(mouse)

        # 힌트
        if self.show_hint and self.hint_timer > 0:
            alpha = min(255, int(self.hint_timer * 80))
            hint_surf = pygame.Surface((PANEL_X, 40), pygame.SRCALPHA)
            hint_surf.fill((0, 0, 0, 0))
            txt = FONT_KR_LG.render("화면을 클릭하거나 [발사] 버튼을 누르세요!", True, (255, 220, 80, alpha))
            hint_surf.blit(txt, txt.get_rect(center=(PANEL_X // 2, 20)))
            screen.blit(hint_surf, (0, H // 2 - 20))

        # 통계
        draw_text(screen, f"발사: {self.launch_count}회  |  활성입자: {sum(len(b.particles) for b in self.bursts)}",
                  FONT_KR_SM, LGRAY, 10, H - 20)

        pygame.display.flip()

    def _draw_craft_panel(self, mouse):
        px = PANEL_X + 10

        draw_text(screen, "★ 폭죽 타입", FONT_KR_SM, LGRAY, px, 50)
        for btn in self.type_btns:
            btn.draw(screen, mouse)

        type_rows = math.ceil(len(FIREWORK_TYPES) / 3)
        ty_offset = 60 + type_rows * 30

        draw_text(screen, "● 색상", FONT_KR_SM, LGRAY, px, ty_offset + 2)
        for btn in self.color_btns:
            btn.draw(screen, mouse)

        color_rows = math.ceil(len(COLOR_PRESETS) / 4)
        sz_offset = ty_offset + 14 + color_rows * 30

        draw_text(screen, "◆ 크기", FONT_KR_SM, LGRAY, px, sz_offset)
        self.size_sel.y = sz_offset + 14
        for btn in self.size_sel.buttons:
            btn.rect.y = sz_offset + 14
        self.size_sel.draw(screen, mouse)

        draw_text(screen, "✦ 입자수", FONT_KR_SM, LGRAY, px, sz_offset + 44)
        for btn in self.count_sel.buttons:
            btn.rect.y = sz_offset + 58
        self.count_sel.draw(screen, mouse)

        eff_offset = sz_offset + 88
        draw_text(screen, "⚡ 효과 (중복 선택 가능)", FONT_KR_SM, LGRAY, px, eff_offset)
        for btn in self.effect_btns:
            btn.draw(screen, mouse)

        eff_rows = math.ceil(len(EFFECTS) / 4)
        bottom = eff_offset + 14 + eff_rows * 30
        self.launch_btn.rect.y = bottom
        self.auto_btn.rect.y   = bottom + 44
        self.save_btn.rect.y   = bottom + 44
        self.clear_btn.rect.y  = bottom + 80

        self.launch_btn.draw(screen, mouse)
        self.auto_btn.draw(screen, mouse)
        self.save_btn.draw(screen, mouse)
        self.clear_btn.draw(screen, mouse)

        # 현재 선택 표시
        info_y = bottom + 114
        icon = FIREWORK_TYPES[self.recipe.fw_type]["icon"]
        desc = FIREWORK_TYPES[self.recipe.fw_type]["desc"]
        draw_text(screen, f"{icon} {desc}", FONT_KR_SM, (160, 200, 255), px, info_y)
        if self.recipe.effects:
            draw_text(screen, "효과: " + " ".join(self.recipe.effects), FONT_KR_SM, (200, 160, 255), px, info_y + 18)

    def _draw_library_panel(self, mouse):
        px = PANEL_X + 10
        pw = PANEL_W - 20

        draw_text(screen, f"저장된 레시피 ({len(self.saved_recipes)}개)", FONT_KR_SM, LGRAY, px, 50)

        clip_rect = pygame.Rect(PANEL_X, 58, PANEL_W, H - 130)
        screen.set_clip(clip_rect)

        for i, r in enumerate(self.saved_recipes):
            ry = 62 + i * 46 - self.scroll_offset
            rect = pygame.Rect(px, ry, pw, 40)
            if i == self.selected_saved:
                pygame.draw.rect(screen, (50, 80, 130), rect, border_radius=6)
            else:
                pygame.draw.rect(screen, DGRAY, rect, border_radius=6)
            pygame.draw.rect(screen, LGRAY, rect, 1, border_radius=6)

            icon = FIREWORK_TYPES[r.fw_type]["icon"]
            col  = COLOR_PRESETS[r.color_key][0]
            draw_text(screen, f"{icon} {r.name}", FONT_KR_SM, col, px + 8, ry + 6)
            eff_str = " ".join(r.effects) if r.effects else "효과없음"
            draw_text(screen, f"크기:{r.size_key} 개수:{r.count_key} | {eff_str}", FONT_KR_SM, LGRAY, px + 8, ry + 24)

        screen.set_clip(None)

        if not self.saved_recipes:
            draw_text(screen, "제작 탭에서 폭죽을 저장하세요!", FONT_KR, LGRAY, px, H // 2, center=False)

        self.lib_launch_btn.draw(screen, mouse)
        self.lib_delete_btn.draw(screen, mouse)
        self.lib_load_btn.draw(screen, mouse)


# ─────────────────────────────────────────────────────
def main():
    game = Game()
    prev_time = time.time()

    while True:
        now = time.time()
        dt = min(now - prev_time, 0.05)
        prev_time = now

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    game.launch()
                if event.key == pygame.K_c:
                    game.bursts.clear()
                    game.rockets.clear()
                if event.key == pygame.K_a:
                    game.auto_mode = not game.auto_mode
                    game.auto_btn.text = f"자동발사 {'ON' if game.auto_mode else 'OFF'}"
                    game.auto_btn.color = (40, 100, 40) if game.auto_mode else GRAY
            game.handle_event(event)

        game.update(dt)
        game.draw()
        clock.tick(60)


if __name__ == "__main__":
    main()
