import pygame
import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import sys
import copy

pygame.init()
pygame.mixer.init()

# ── 화면 설정 ──────────────────────────────────────────
W, H = 1280, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("🎆 세상 모든 폭죽 제작소")
clock = pygame.time.Clock()

# ── 폰트 ──────────────────────────────────────────────
try:
    FONT_KR    = pygame.font.SysFont("malgun gothic", 16)
    FONT_KR_LG = pygame.font.SysFont("malgun gothic", 22)
    FONT_KR_XL = pygame.font.SysFont("malgun gothic", 30)
    FONT_KR_SM = pygame.font.SysFont("malgun gothic", 13)
except Exception:
    FONT_KR    = pygame.font.SysFont(None, 16)
    FONT_KR_LG = pygame.font.SysFont(None, 22)
    FONT_KR_XL = pygame.font.SysFont(None, 30)
    FONT_KR_SM = pygame.font.SysFont(None, 13)

# ── 색상 상수 ─────────────────────────────────────────
BLACK     = (0,   0,   0)
WHITE     = (255, 255, 255)
GRAY      = (80,  80,  100)
LGRAY     = (140, 140, 160)
DGRAY     = (30,  30,  45)
GOLD      = (255, 215, 0)

# ── 색상 팔레트 ───────────────────────────────────────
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

# ── 폭죽 타입 (23종) ──────────────────────────────────
FIREWORK_TYPES = {
    # ── 기존 18종 ──
    "표준형":     {"desc": "고르게 퍼지는 기본 폭죽",       "icon": "✦"},
    "별똥별":     {"desc": "꼬리를 남기며 떨어지는 별",     "icon": "★"},
    "버드나무":   {"desc": "아래로 흘러내리는 우아한 폭죽", "icon": "🌿"},
    "반지형":     {"desc": "완벽한 원을 그리는 폭죽",       "icon": "⭕"},
    "하트형":     {"desc": "하트 모양으로 터지는 폭죽",     "icon": "♥"},
    "나비형":     {"desc": "나비 날개 모양의 폭죽",         "icon": "🦋"},
    "소용돌이":   {"desc": "나선을 그리며 퍼지는 폭죽",     "icon": "🌀"},
    "크로스":     {"desc": "십자 방향으로 퍼지는 폭죽",     "icon": "✚"},
    "이중폭발":   {"desc": "두 번 연속 터지는 폭죽",        "icon": "💥"},
    "별자리":     {"desc": "별자리 모양으로 배열되는 폭죽", "icon": "⭐"},
    "폭포형":     {"desc": "위에서 아래로 쏟아지는 폭죽",   "icon": "💧"},
    "크리스마스": {"desc": "빨강+초록 이중 원 폭죽",        "icon": "🎄"},
    "피닉스":     {"desc": "불꽃처럼 타오르는 폭죽",        "icon": "🔥"},
    "눈꽃":       {"desc": "눈꽃 결정 모양의 폭죽",         "icon": "❄"},
    "성운":       {"desc": "안개처럼 퍼지는 성운 폭죽",     "icon": "🌌"},
    "토성형":     {"desc": "고리를 가진 행성 폭죽",         "icon": "🪐"},
    "팝콘":       {"desc": "불규칙하게 튀는 폭죽",          "icon": "🍿"},
    "초신성":     {"desc": "거대하게 폭발하는 폭죽",        "icon": "💫"},
    # ── 신규 5종 ──
    "연발폭죽":   {"desc": "5발 연속 자동 발사",            "icon": "🎇"},
    "스트로브":   {"desc": "번쩍이는 섬광 폭죽",            "icon": "⚡"},
    "로켓형":     {"desc": "수평으로 날아가다 폭발",        "icon": "✈"},
    "타상연화":   {"desc": "포탄식 2단 폭발 전문 연화",     "icon": "🎆"},
    "장치연화":   {"desc": "지면 고정형 분수·회전 폭죽",    "icon": "🌋"},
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

SIZE_OPTIONS  = {"소": 1.0, "중": 1.8, "대": 2.8, "초대": 4.0}
COUNT_OPTIONS = {"적음": 40, "보통": 80, "많음": 140, "폭발": 220}

PANEL_X = W - 320
PANEL_W = 320

# ─────────────────────────────────────────────────────
@dataclass
class RecipeSlot:
    fw_type:   str       = "표준형"
    color_key: str       = "빨강"
    size_key:  str       = "중"
    count_key: str       = "보통"
    effects:   List[str] = field(default_factory=list)
    name:      str       = "나의 폭죽"

# ─────────────────────────────────────────────────────
@dataclass
class Particle:
    x: float; y: float
    vx: float; vy: float
    color: Tuple[int,int,int]
    life: float; max_life: float
    size: float
    trail:        List  = field(default_factory=list)
    sub_exploded: bool  = False
    gravity:      float = 0.08
    twinkle:      bool  = False
    twinkle_t:    float = 0.0
    strobe:       bool  = False
    strobe_freq:  float = 10.0

    def update(self, dt: float, effects: List[str]):
        self.twinkle_t += dt * 8
        if "중력강화" in effects:
            self.gravity = 0.18
        elif "무중력" in effects:
            self.gravity = 0.01
        trail_len = 12 if "꼬리효과" in effects else 4
        self.trail.append((self.x, self.y, self.life))
        if len(self.trail) > trail_len:
            self.trail.pop(0)
        self.x  += self.vx * dt * 60
        self.y  += self.vy * dt * 60
        self.vy += self.gravity * dt * 60
        self.vx *= (0.992 if "꼬리효과" in effects else 0.985)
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
    """기본 상승 로켓"""
    x: float; y: float; tx: float; ty: float
    speed: float = 7.0
    trail: List  = field(default_factory=list)

    def update(self, dt) -> bool:
        dx, dy = self.tx - self.x, self.ty - self.y
        dist = math.hypot(dx, dy)
        self.trail.append((self.x, self.y))
        if len(self.trail) > 20:
            self.trail.pop(0)
        if dist < self.speed * dt * 60:
            return True
        nx, ny = dx / dist, dy / dist
        self.x += nx * self.speed * dt * 60
        self.y += ny * self.speed * dt * 60
        return False

@dataclass
class HorizontalRocket:
    """로켓형: 수평으로 날아가다 폭발"""
    x: float; y: float
    vx: float          # 수평 속도
    trail: List        = field(default_factory=list)
    life: float        = 3.0   # 최대 비행 시간
    spark_timer: float = 0.0

    def update(self, dt) -> bool:
        self.spark_timer += dt
        self.life -= dt
        self.trail.append((self.x, self.y))
        if len(self.trail) > 40:
            self.trail.pop(0)
        self.x += self.vx * dt * 60
        # 살짝 아래로 포물선
        self.y += 0.5 * dt * 60
        # 화면 끝이나 수명 소진 시 폭발
        return self.life <= 0 or self.x < 20 or self.x > PANEL_X - 20

# ─────────────────────────────────────────────────────
class GroundDevice:
    """장치연화: 지면 고정형 분수/회전바퀴"""
    SUBTYPES = ["분수", "회전바퀴", "로마캔들"]

    def __init__(self, x: float, recipe: RecipeSlot):
        self.x = x
        self.y = float(H - 14)
        self.recipe = recipe
        self.subtype = random.choice(self.SUBTYPES)
        self.life = 4.0          # 장치 지속 시간
        self.emit_timer = 0.0
        self.angle = 0.0         # 회전바퀴용
        self.particles: List[Particle] = []
        self.roman_timer = 0.0   # 로마캔들 발사 타이머
        self.roman_interval = 0.6

    @property
    def alive(self) -> bool:
        return self.life > 0 or len(self.particles) > 0

    def _colors(self):
        return COLOR_PRESETS[self.recipe.color_key]

    def _emit(self, dt):
        colors = self._colors()
        sz = SIZE_OPTIONS[self.recipe.size_key]

        if self.subtype == "분수":
            # 프레임당 여러 입자 상향 분사
            for _ in range(4):
                a = -math.pi / 2 + random.uniform(-0.4, 0.4)
                s = random.uniform(2.0, 5.0)
                c = random.choice(colors)
                p = Particle(
                    x=self.x, y=self.y,
                    vx=math.cos(a) * s, vy=math.sin(a) * s,
                    color=c,
                    life=random.uniform(0.6, 1.2),
                    max_life=1.0,
                    size=random.uniform(1.5, 2.5) * sz,
                    gravity=0.12,
                )
                self.particles.append(p)

        elif self.subtype == "회전바퀴":
            self.angle += dt * 8
            for arm in range(6):
                arm_angle = self.angle + arm * (math.pi * 2 / 6)
                # 바깥쪽으로 불꽃 방사
                ox = math.cos(arm_angle) * 20
                oy = math.sin(arm_angle) * 20
                # 불꽃은 바퀴 접선 방향으로 나감
                ta = arm_angle + math.pi / 2
                s = random.uniform(1.5, 3.0)
                c = random.choice(colors)
                p = Particle(
                    x=self.x + ox, y=self.y + oy,
                    vx=math.cos(ta) * s, vy=math.sin(ta) * s,
                    color=c,
                    life=random.uniform(0.3, 0.6),
                    max_life=0.5,
                    size=random.uniform(1.0, 2.0) * sz,
                    gravity=0.05,
                )
                self.particles.append(p)

        elif self.subtype == "로마캔들":
            # 일정 간격으로 한 발씩 위로 발사
            self.roman_timer += dt
            if self.roman_timer >= self.roman_interval:
                self.roman_timer = 0.0
                self.roman_interval = random.uniform(0.4, 0.8)
                c = random.choice(colors)
                s = random.uniform(4.5, 7.0)
                a = -math.pi / 2 + random.uniform(-0.15, 0.15)
                p = Particle(
                    x=self.x, y=self.y,
                    vx=math.cos(a) * s, vy=math.sin(a) * s,
                    color=c,
                    life=random.uniform(1.0, 1.8),
                    max_life=1.5,
                    size=random.uniform(3.0, 5.0) * sz,
                    gravity=0.08,
                    twinkle=True,
                )
                self.particles.append(p)
                # 작은 불꽃 주변에도
                for _ in range(6):
                    a2 = random.uniform(0, math.pi * 2)
                    p2 = Particle(
                        x=self.x, y=self.y,
                        vx=math.cos(a2) * random.uniform(0.5, 1.5),
                        vy=math.sin(a2) * random.uniform(0.5, 1.5) - 2,
                        color=c,
                        life=0.4, max_life=0.4,
                        size=1.5 * sz, gravity=0.15,
                    )
                    self.particles.append(p2)

    def update(self, dt):
        if self.life > 0:
            self.life -= dt
            self._emit(dt)
        for p in self.particles:
            p.update(dt, self.recipe.effects)
        self.particles = [p for p in self.particles if p.alive]


# ─────────────────────────────────────────────────────
class FireworkBurst:
    def __init__(self, x, y, recipe: RecipeSlot):
        self.x = x
        self.y = y
        self.recipe = recipe
        self.particles: List[Particle] = []
        self.smoke: List[dict] = []
        self.phase = 1
        self.phase2_timer = 0.5
        self._spawn_phase1()

    def _colors(self):
        return COLOR_PRESETS[self.recipe.color_key]

    def _make_particle(self, angle, speed, color, life_mul=1.0,
                       grav=None, strobe=False) -> Particle:
        sz = SIZE_OPTIONS[self.recipe.size_key]
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        base_life = random.uniform(0.7, 1.2) * life_mul
        if "지연폭발" in self.recipe.effects:
            base_life *= 1.6
        p = Particle(
            x=self.x, y=self.y, vx=vx, vy=vy,
            color=color,
            life=base_life, max_life=base_life,
            size=random.uniform(1.8, 3.2) * sz,
            twinkle="반짝임" in self.recipe.effects,
            strobe=strobe,
            strobe_freq=random.uniform(8, 16),
        )
        if grav is not None:
            p.gravity = grav
        return p

    def _spawn_phase1(self):
        fw = self.recipe.fw_type
        colors = self._colors()
        n = COUNT_OPTIONS[self.recipe.count_key]
        spd = 2.2 + SIZE_OPTIONS[self.recipe.size_key] * 0.5

        if fw == "표준형":
            for _ in range(n):
                a = random.uniform(0, math.pi*2)
                self.particles.append(self._make_particle(a, random.uniform(spd*0.4, spd*1.2), random.choice(colors)))

        elif fw == "별똥별":
            for _ in range(n):
                a = random.uniform(-math.pi*0.8, -math.pi*0.2)
                self.particles.append(self._make_particle(a, random.uniform(spd*0.8, spd*2.0), random.choice(colors), life_mul=1.5))

        elif fw == "버드나무":
            for _ in range(n):
                p = self._make_particle(random.uniform(0, math.pi*2), random.uniform(spd*0.3, spd*1.0), random.choice(colors), life_mul=2.0)
                p.gravity = 0.12
                self.particles.append(p)

        elif fw == "반지형":
            for i in range(n):
                a = (i / n) * math.pi * 2
                self.particles.append(self._make_particle(a, spd*1.1, random.choice(colors)))

        elif fw == "하트형":
            for i in range(n):
                t = (i / n) * math.pi * 2
                hx = 16 * math.sin(t)**3
                hy = -(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))
                a = math.atan2(hy, hx)
                self.particles.append(self._make_particle(a, spd*0.9, random.choice(colors)))

        elif fw == "나비형":
            for i in range(n):
                t = (i / n) * math.pi * 2
                r = math.exp(math.cos(t)) - 2*math.cos(4*t)
                self.particles.append(self._make_particle(t, abs(r)*spd*0.5, random.choice(colors)))

        elif fw == "소용돌이":
            for i in range(n):
                t = (i / n) * math.pi * 4
                r = t / (math.pi*4) * spd * 1.5
                self.particles.append(self._make_particle(t, r, random.choice(colors), life_mul=1.3))

        elif fw == "크로스":
            angles = [0, math.pi/2, math.pi, 3*math.pi/2]
            for _ in range(n):
                a = random.choice(angles) + random.uniform(-0.2, 0.2)
                self.particles.append(self._make_particle(a, random.uniform(spd*0.5, spd*1.8), random.choice(colors)))

        elif fw == "이중폭발":
            self.phase2_timer = 0.5
            for _ in range(n // 2):
                a = random.uniform(0, math.pi*2)
                self.particles.append(self._make_particle(a, random.uniform(spd*0.3, spd*0.8), random.choice(colors)))

        elif fw == "별자리":
            pts = random.randint(5, 8)
            for i in range(n):
                a = (i % pts) * (math.pi*2/pts) + random.uniform(-0.15, 0.15)
                s = spd * random.choice([0.7, 1.2]) + random.uniform(-0.2, 0.2)
                self.particles.append(self._make_particle(a, s, random.choice(colors)))

        elif fw == "폭포형":
            for _ in range(n):
                a = random.uniform(math.pi*0.3, math.pi*0.7)
                p = self._make_particle(a, random.uniform(spd*0.5, spd*1.5), random.choice(colors), life_mul=1.5)
                p.gravity = 0.15
                self.particles.append(p)

        elif fw == "크리스마스":
            cr, cg = COLOR_PRESETS["빨강"], COLOR_PRESETS["초록"]
            for i in range(n):
                a = (i / n) * math.pi * 2
                inner = i % 2 == 0
                self.particles.append(self._make_particle(a, spd*(0.6 if inner else 1.1), random.choice(cr if inner else cg)))

        elif fw == "피닉스":
            for _ in range(n):
                a = random.uniform(-math.pi*0.9, -math.pi*0.1) + random.uniform(-0.3, 0.3)
                r = min(255, 200 + random.randint(0,55))
                g = random.randint(60, 180)
                p = self._make_particle(a, random.uniform(spd*0.6, spd*2.0), (r, g, 0), life_mul=1.2, grav=0.05)
                self.particles.append(p)

        elif fw == "눈꽃":
            arms = 6
            for i in range(n):
                a = (i % arms) * (math.pi*2/arms) + (i // arms % 3) * (math.pi/(arms*2)) * random.choice([-1,1])
                c = random.choice(COLOR_PRESETS["하양"] + COLOR_PRESETS["하늘"])
                self.particles.append(self._make_particle(a, spd*random.uniform(0.5, 1.2), c))

        elif fw == "성운":
            for _ in range(n):
                p = self._make_particle(random.uniform(0, math.pi*2), random.uniform(0.1, spd*0.6), random.choice(colors), life_mul=2.5, grav=0.005)
                self.particles.append(p)

        elif fw == "토성형":
            for i in range(n):
                if i < n * 0.5:
                    a = (i / (n*0.5)) * math.pi * 2
                    self.particles.append(self._make_particle(a, spd*1.0, random.choice(colors)))
                elif i < n * 0.75:
                    a = random.uniform(0.2, 0.8) * math.pi
                    p = self._make_particle(a, spd*1.6, random.choice(COLOR_PRESETS["금빛"]), grav=0.02)
                    self.particles.append(p)
                else:
                    a = random.uniform(0, math.pi*2)
                    self.particles.append(self._make_particle(a, random.uniform(spd*0.1, spd*0.4), random.choice(colors)))

        elif fw == "팝콘":
            for _ in range(n):
                a = random.uniform(0, math.pi*2)
                p = self._make_particle(a, random.uniform(0.3, spd*2.5), random.choice(colors))
                p.vx += random.uniform(-1,1) * spd
                p.vy += random.uniform(-1,1) * spd
                self.particles.append(p)

        elif fw == "초신성":
            for _ in range(n):
                p = self._make_particle(random.uniform(0, math.pi*2), random.uniform(spd*1.5, spd*3.5), random.choice(colors), life_mul=1.8)
                self.particles.append(p)
            for _ in range(30):
                self.particles.append(self._make_particle(random.uniform(0, math.pi*2), 0.2, (255,255,255), life_mul=0.3))

        # ── 신규 5종 ──────────────────────────────────

        elif fw == "연발폭죽":
            # 한 발당 일반 표준형; 연발은 Game.launch()에서 처리
            for _ in range(n):
                a = random.uniform(0, math.pi*2)
                self.particles.append(self._make_particle(a, random.uniform(spd*0.5, spd*1.3), random.choice(colors)))

        elif fw == "스트로브":
            # 강한 섬광 + 입자 번쩍임
            # 1) 중심 섬광
            for _ in range(20):
                a = random.uniform(0, math.pi*2)
                self.particles.append(self._make_particle(a, random.uniform(0.1, 0.5), (255,255,255), life_mul=0.25))
            # 2) 스트로브 입자
            for i in range(n):
                a = (i / n) * math.pi * 2
                c = random.choice(colors)
                p = self._make_particle(a, random.uniform(spd*0.6, spd*1.4), c, life_mul=1.2, strobe=True)
                p.strobe_freq = random.uniform(8, 18)
                self.particles.append(p)
            # 3) 스파크링 외곽
            for _ in range(n // 3):
                a = random.uniform(0, math.pi*2)
                p = self._make_particle(a, spd*1.8, (255,255,180), life_mul=0.6, strobe=True)
                p.strobe_freq = 20.0
                self.particles.append(p)

        elif fw == "타상연화":
            # 1단: 밝은 코어 (국화형 내부)
            for i in range(n // 3):
                a = (i / (n // 3)) * math.pi * 2
                c = (255, 255, 200)
                p = self._make_particle(a, spd*0.5, c, life_mul=0.6, grav=0.02)
                self.particles.append(p)
            # 2단: 별 스타 (sub_exploded=False → update에서 소폭발)
            for i in range(n // 2):
                a = (i / (n // 2)) * math.pi * 2 + random.uniform(-0.05, 0.05)
                c = random.choice(colors)
                p = self._make_particle(a, spd*1.2 + random.uniform(-0.3, 0.3), c, life_mul=1.0, grav=0.04)
                p.sub_exploded = False
                self.particles.append(p)
            # 3단: 외곽 먼지
            for _ in range(n // 4):
                a = random.uniform(0, math.pi*2)
                c = random.choice(COLOR_PRESETS["금빛"])
                p = self._make_particle(a, random.uniform(spd*1.5, spd*2.2), c, life_mul=1.4, grav=0.06)
                self.particles.append(p)

        elif fw == "로켓형":
            # 수평 로켓이 폭발한 위치 → 넓은 수평 부채꼴
            for _ in range(n):
                a = random.uniform(-math.pi*0.7, math.pi*0.7)   # 옆으로 넓게
                s = random.uniform(spd*0.5, spd*2.0)
                c = random.choice(colors)
                p = self._make_particle(a, s, c, life_mul=1.1, grav=0.07)
                self.particles.append(p)
            # 빛나는 섬광
            for _ in range(20):
                a = random.uniform(0, math.pi*2)
                self.particles.append(self._make_particle(a, 0.3, (255,240,150), life_mul=0.2))

        elif fw == "장치연화":
            # 장치연화는 GroundDevice가 처리 → 여기서는 빈 버스트
            pass

    def _spawn_phase2(self):
        """이중폭발 2단"""
        colors = self._colors()
        n = COUNT_OPTIONS[self.recipe.count_key] // 2
        spd = 1.5
        for _ in range(n):
            a = random.uniform(0, math.pi*2)
            p = self._make_particle(a, random.uniform(spd*0.5, spd*1.5), random.choice(colors), life_mul=0.8)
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

        # 타상연화: 별 스타 소폭발
        if self.recipe.fw_type == "타상연화":
            new_ps = []
            colors = self._colors()
            for p in self.particles:
                if p.life < 0.45 and not p.sub_exploded and p.life > 0 and p.size > 2.0:
                    p.sub_exploded = True
                    for _ in range(10):
                        a = random.uniform(0, math.pi*2)
                        c = random.choice(colors)
                        np_ = Particle(
                            x=p.x, y=p.y,
                            vx=p.vx*0.3 + math.cos(a)*1.8,
                            vy=p.vy*0.3 + math.sin(a)*1.8,
                            color=c,
                            life=0.5, max_life=0.5,
                            size=p.size*0.55,
                            gravity=0.1,
                            twinkle=True,
                        )
                        new_ps.append(np_)
            self.particles.extend(new_ps)

        # 일반 분열 효과
        if "분열" in effects and self.recipe.fw_type != "타상연화":
            new_ps = []
            for p in self.particles:
                if p.life < 0.3 and not p.sub_exploded and p.life > 0:
                    p.sub_exploded = True
                    for _ in range(4):
                        a = random.uniform(0, math.pi*2)
                        np_ = Particle(
                            x=p.x, y=p.y,
                            vx=p.vx + math.cos(a)*1.5,
                            vy=p.vy + math.sin(a)*1.5,
                            color=p.color,
                            life=0.4, max_life=0.4,
                            size=p.size*0.6,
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
# 렌더링 함수
# ─────────────────────────────────────────────────────
def draw_text(surf, text, font, color, x, y, center=False):
    img = font.render(text, True, color)
    r = img.get_rect()
    (r.center if center else r.__setattr__("topleft", (x, y))) if center else r.__setattr__("topleft", (x, y))
    r.center = (x, y) if center else r.center
    if not center:
        r.topleft = (x, y)
    surf.blit(img, r)
    return r


def draw_particles(surf, bursts: List[FireworkBurst], t: float):
    for burst in bursts:
        for s in burst.smoke:
            a = int(s["life"] * 60)
            pygame.draw.circle(surf, (a, a, a), (int(s["x"]), int(s["y"])), int(s["size"]))

        for p in burst.particles:
            if not p.alive:
                continue
            # 스트로브: 빠르게 껐다 켰다
            if p.strobe and int(t * p.strobe_freq) % 2 == 0:
                continue
            alpha_val = p.alpha
            # 꼬리
            for j, (tx, ty, _) in enumerate(p.trail[:-1]):
                ta = (j / max(len(p.trail), 1)) * alpha_val * 0.5
                r = max(0, min(255, int(p.color[0] * ta)))
                g = max(0, min(255, int(p.color[1] * ta)))
                b = max(0, min(255, int(p.color[2] * ta)))
                if r + g + b < 5:
                    continue
                pygame.draw.circle(surf, (r, g, b), (int(tx), int(ty)), max(1, int(p.size * 0.5 * ta)))
            # 반짝임
            if p.twinkle:
                alpha_val *= abs(math.sin(p.twinkle_t)) * 0.5 + 0.5
            r = max(0, min(255, int(p.color[0] * alpha_val)))
            g = max(0, min(255, int(p.color[1] * alpha_val)))
            b = max(0, min(255, int(p.color[2] * alpha_val)))
            if r + g + b < 3:
                continue
            sz = max(1, int(p.size))
            if sz >= 2:
                pygame.draw.circle(surf, (r//3, g//3, b//3), (int(p.x), int(p.y)), sz + 2)
            pygame.draw.circle(surf, (r, g, b), (int(p.x), int(p.y)), sz)


def draw_ground_devices(surf, devices: List[GroundDevice]):
    for dev in devices:
        # 장치 본체 표시
        if dev.life > 0:
            # 작은 받침대
            pygame.draw.rect(surf, (80, 80, 100),
                             pygame.Rect(int(dev.x)-6, int(dev.y), 12, 14), border_radius=2)
            # 진행 바
            ratio = max(0.0, dev.life / 4.0)
            bar_w = int(24 * ratio)
            pygame.draw.rect(surf, (60, 60, 80), pygame.Rect(int(dev.x)-12, int(dev.y)+14, 24, 4))
            pygame.draw.rect(surf, (100, 200, 100), pygame.Rect(int(dev.x)-12, int(dev.y)+14, bar_w, 4))
            # 장치 이름
            name_surf = FONT_KR_SM.render(dev.subtype, True, (180, 180, 220))
            surf.blit(name_surf, (int(dev.x) - name_surf.get_width()//2, int(dev.y) - 18))
        # 입자
        for p in dev.particles:
            if not p.alive:
                continue
            alpha_val = p.alpha
            if p.twinkle:
                alpha_val *= abs(math.sin(p.twinkle_t)) * 0.5 + 0.5
            r = max(0, min(255, int(p.color[0] * alpha_val)))
            g = max(0, min(255, int(p.color[1] * alpha_val)))
            b = max(0, min(255, int(p.color[2] * alpha_val)))
            if r + g + b < 3:
                continue
            sz = max(1, int(p.size))
            if sz >= 2:
                pygame.draw.circle(surf, (r//3, g//3, b//3), (int(p.x), int(p.y)), sz+1)
            pygame.draw.circle(surf, (r, g, b), (int(p.x), int(p.y)), sz)


def draw_rocket_obj(surf, rocket):
    for i, (rx, ry) in enumerate(rocket.trail):
        a = i / max(len(rocket.trail), 1)
        c = (int(255*a), int(180*a), int(60*a))
        pygame.draw.circle(surf, c, (int(rx), int(ry)), max(1, int(3*a)))
    pygame.draw.circle(surf, (255, 220, 100), (int(rocket.x), int(rocket.y)), 3)


def draw_hrocket(surf, hrocket: HorizontalRocket):
    for i, (rx, ry) in enumerate(hrocket.trail):
        a = i / max(len(hrocket.trail), 1)
        c_r = int(255 * a)
        c_g = int(140 * a)
        pygame.draw.circle(surf, (c_r, c_g, 30), (int(rx), int(ry)), max(1, int(4*a)))
    # 로켓 헤드
    pygame.draw.circle(surf, (255, 255, 200), (int(hrocket.x), int(hrocket.y)), 4)
    pygame.draw.circle(surf, (255, 180, 60), (int(hrocket.x), int(hrocket.y)), 2)


# ─────────────────────────────────────────────────────
# UI 위젯
# ─────────────────────────────────────────────────────
class Button:
    def __init__(self, x, y, w, h, text, color=GRAY, text_color=WHITE, font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = tuple(min(255, c+40) for c in color)
        self.text_color = text_color
        self.font = font or FONT_KR
        self.active = False
        self.active_color = (80, 160, 255)

    def draw(self, surf, mp):
        col = self.active_color if self.active else (self.hover_color if self.rect.collidepoint(mp) else self.color)
        pygame.draw.rect(surf, col, self.rect, border_radius=6)
        pygame.draw.rect(surf, LGRAY, self.rect, 1, border_radius=6)
        img = self.font.render(self.text, True, self.text_color)
        surf.blit(img, img.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class Selector:
    def __init__(self, x, y, w, options, selected=0, font=None):
        self.options = options
        self.selected = selected
        self.font = font or FONT_KR_SM
        bw = (w - (len(options)-1)*4) // len(options)
        self.buttons = [Button(x + i*(bw+4), y, bw, 26, opt, GRAY, WHITE, self.font) for i, opt in enumerate(options)]

    def draw(self, surf, mp):
        for i, btn in enumerate(self.buttons):
            btn.active = (i == self.selected)
            btn.draw(surf, mp)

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
        self.bursts:  List[FireworkBurst]               = []
        self.rockets: List[Tuple[Rocket, RecipeSlot]]   = []
        self.hrockets: List[Tuple[HorizontalRocket, RecipeSlot]] = []
        self.devices: List[GroundDevice]                = []
        # 연발폭죽 salvo 큐: (delay_left, recipe, tx, ty)
        self.salvo_queue: List[Tuple[float, RecipeSlot, float, float]] = []

        self.recipe = RecipeSlot()
        self.saved_recipes: List[RecipeSlot] = []
        self.selected_saved = -1

        self.auto_mode    = False
        self.auto_timer   = 0.0
        self.auto_interval = 1.2

        self.ui_mode      = "craft"
        self.scroll_offset = 0
        self.show_hint    = True
        self.hint_timer   = 4.0
        self.launch_count = 0
        self.fade_surf    = pygame.Surface((W, H))
        self.fade_surf.fill((0, 0, 10))
        self.stars = [(random.randint(0, W), random.randint(0, H//2), random.uniform(0.3, 1.0)) for _ in range(120)]

        self._build_ui()

    # ── UI 빌드 ─────────────────────────────────────
    def _build_ui(self):
        px = PANEL_X + 10
        pw = PANEL_W - 20

        self.tab_craft = Button(PANEL_X,     10, 155, 34, "✦ 제작", DGRAY)
        self.tab_lib   = Button(PANEL_X+158, 10, 155, 34, "★ 보관함", DGRAY)

        # 타입 버튼 (4열)
        type_names = list(FIREWORK_TYPES.keys())
        cols = 4
        bw = (pw - (cols-1)*4) // cols
        self.type_btns: List[Button] = []
        for i, name in enumerate(type_names):
            r, c = divmod(i, cols)
            btn = Button(px + c*(bw+4), 60 + r*30, bw, 26, name, GRAY, WHITE, FONT_KR_SM)
            self.type_btns.append(btn)

        ty_offset = 60 + math.ceil(len(type_names)/cols)*30 + 28

        # 색상 버튼 (4열)
        color_names = list(COLOR_PRESETS.keys())
        cols_c = 4
        bw_c = (pw - (cols_c-1)*4) // cols_c
        self.color_btns: List[Button] = []
        for i, name in enumerate(color_names):
            r, c = divmod(i, cols_c)
            col = COLOR_PRESETS[name][0]
            btn = Button(px + c*(bw_c+4), ty_offset + r*30, bw_c, 26, name,
                         (col[0]//3, col[1]//3, col[2]//3), col, FONT_KR_SM)
            self.color_btns.append(btn)

        sz_offset = ty_offset + math.ceil(len(color_names)/4)*30 + 28

        self.size_sel  = Selector(px, sz_offset + 14,  pw, list(SIZE_OPTIONS.keys()), 1)
        self.count_sel = Selector(px, sz_offset + 54,  pw, list(COUNT_OPTIONS.keys()), 1)

        eff_offset = sz_offset + 88
        eff_names = list(EFFECTS.keys())
        cols_e = 4
        bw_e = (pw - (cols_e-1)*4) // cols_e
        self.effect_btns: List[Button] = []
        for i, name in enumerate(eff_names):
            r, c = divmod(i, cols_e)
            btn = Button(px + c*(bw_e+4), eff_offset + 14 + r*30, bw_e, 26, name, GRAY, WHITE, FONT_KR_SM)
            self.effect_btns.append(btn)

        eff_rows = math.ceil(len(eff_names)/cols_e)
        bot = eff_offset + 14 + eff_rows*30 + 12

        self.launch_btn = Button(px, bot,      pw,       38, "🚀 발사!", (40,120,40), GOLD, FONT_KR_LG)
        self.auto_btn   = Button(px, bot+44,   pw//2-2,  30, "자동발사 OFF", GRAY, WHITE, FONT_KR_SM)
        self.save_btn   = Button(px+pw//2+2, bot+44, pw//2-2, 30, "💾 저장", GRAY, WHITE, FONT_KR_SM)
        self.clear_btn  = Button(px, bot+80,   pw,       28, "화면 지우기", (80,30,30), (255,120,120), FONT_KR_SM)
        self.bot = bot

        self.lib_launch_btn = Button(px, H-80, pw,       34, "🚀 선택한 폭죽 발사", (40,120,40), GOLD, FONT_KR_SM)
        self.lib_delete_btn = Button(px, H-40, pw//2-2,  28, "🗑 삭제", (100,30,30), (255,120,120), FONT_KR_SM)
        self.lib_load_btn   = Button(px+pw//2+2, H-40, pw//2-2, 28, "편집으로", GRAY, WHITE, FONT_KR_SM)

        # 레이블 y좌표 저장
        self._sz_offset  = sz_offset
        self._eff_offset = eff_offset

    def _sync_ui(self):
        for btn in self.type_btns:
            btn.active = (btn.text == self.recipe.fw_type)
        for btn in self.color_btns:
            btn.active = (btn.text == self.recipe.color_key)
        for btn in self.effect_btns:
            btn.active = (btn.text in self.recipe.effects)
        self.size_sel.selected  = list(SIZE_OPTIONS.keys()).index(self.recipe.size_key)
        self.count_sel.selected = list(COUNT_OPTIONS.keys()).index(self.recipe.count_key)

    # ── 발사 ────────────────────────────────────────
    def launch(self, tx=None, ty=None, recipe=None):
        if recipe is None:
            recipe = self.recipe
        fw = recipe.fw_type

        if tx is None:
            tx = random.randint(W//5, W//5*3)
        if ty is None:
            ty = random.randint(H//5, H//2)

        # ── 장치연화: 지면에 설치 ──
        if fw == "장치연화":
            gx = tx if tx is not None else random.randint(100, PANEL_X - 100)
            dev = GroundDevice(gx, copy.deepcopy(recipe))
            self.devices.append(dev)
            self.launch_count += 1
            return

        # ── 로켓형: 수평 로켓 ──
        if fw == "로켓형":
            left_to_right = random.random() > 0.5
            y_pos = random.randint(int(H*0.15), int(H*0.55))
            hr = HorizontalRocket(
                x=10 if left_to_right else PANEL_X-10,
                y=float(y_pos),
                vx=2.2 if left_to_right else -2.2,
            )
            self.hrockets.append((hr, copy.deepcopy(recipe)))
            self.launch_count += 1
            return

        # ── 연발폭죽: 5연발 큐 ──
        if fw == "연발폭죽":
            for i in range(5):
                delay = i * 0.28
                stx = tx + random.randint(-60, 60)
                sty = ty + random.randint(-40, 40)
                self.salvo_queue.append((delay, copy.deepcopy(recipe), float(stx), float(sty)))
            self.launch_count += 1
            return

        # ── 기본: 상승 로켓 ──
        sx = random.randint(W//5, W//5*3)
        rocket = Rocket(sx, H-10, tx, ty, speed=9.0+random.uniform(-1, 2))
        self.rockets.append((rocket, copy.deepcopy(recipe)))
        self.launch_count += 1

    # ── 업데이트 ────────────────────────────────────
    def update(self, dt):
        # 연발폭죽 큐 처리
        still_waiting = []
        for (delay, recipe, tx, ty) in self.salvo_queue:
            delay -= dt
            if delay <= 0:
                sx = random.randint(W//5, W//5*3)
                rocket = Rocket(sx, H-10, tx, ty, speed=9.5+random.uniform(-1, 2))
                self.rockets.append((rocket, recipe))
            else:
                still_waiting.append((delay, recipe, tx, ty))
        self.salvo_queue = still_waiting

        # 일반 로켓
        done = [item for item in self.rockets if item[0].update(dt)]
        for rocket, recipe in done:
            self.rockets.remove((rocket, recipe))
            self.bursts.append(FireworkBurst(rocket.x, rocket.y, recipe))

        # 수평 로켓
        hdone = [item for item in self.hrockets if item[0].update(dt)]
        for hr, recipe in hdone:
            self.hrockets.remove((hr, recipe))
            self.bursts.append(FireworkBurst(hr.x, hr.y, recipe))

        # 버스트 업데이트
        for b in self.bursts:
            b.update(dt)
        self.bursts = [b for b in self.bursts if b.alive]

        # 장치연화
        for dev in self.devices:
            dev.update(dt)
        self.devices = [d for d in self.devices if d.alive]

        # 자동 발사
        if self.auto_mode:
            self.auto_timer += dt
            if self.auto_timer >= self.auto_interval:
                self.auto_timer = 0
                self.auto_interval = random.uniform(0.8, 2.0)
                self.launch()

        if self.show_hint:
            self.hint_timer -= dt

    # ── 이벤트 ──────────────────────────────────────
    def handle_event(self, event):
        if self.tab_craft.clicked(event):
            self.ui_mode = "craft"
        if self.tab_lib.clicked(event):
            self.ui_mode = "library"

        if self.ui_mode == "craft":
            for btn in self.type_btns:
                if btn.clicked(event):
                    self.recipe.fw_type = btn.text
                    for b in self.type_btns: b.active = False
                    btn.active = True

            for btn in self.color_btns:
                if btn.clicked(event):
                    self.recipe.color_key = btn.text
                    for b in self.color_btns: b.active = False
                    btn.active = True

            if self.size_sel.handle(event):
                self.recipe.size_key = self.size_sel.value
            if self.count_sel.handle(event):
                self.recipe.count_key = self.count_sel.value

            for btn in self.effect_btns:
                if btn.clicked(event):
                    if btn.text in self.recipe.effects:
                        self.recipe.effects.remove(btn.text)
                        btn.active = False
                    else:
                        self.recipe.effects.append(btn.text)
                        btn.active = True

            if self.launch_btn.clicked(event):
                self.launch()
                self.show_hint = False
            if self.auto_btn.clicked(event):
                self.auto_mode = not self.auto_mode
                self.auto_btn.text  = f"자동발사 {'ON' if self.auto_mode else 'OFF'}"
                self.auto_btn.color = (40,100,40) if self.auto_mode else GRAY
            if self.save_btn.clicked(event):
                r = copy.deepcopy(self.recipe)
                r.name = f"{r.fw_type} #{len(self.saved_recipes)+1}"
                self.saved_recipes.append(r)
            if self.clear_btn.clicked(event):
                self.bursts.clear(); self.rockets.clear()
                self.hrockets.clear(); self.devices.clear()
                self.salvo_queue.clear()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and event.pos[0] < PANEL_X:
                self.launch(event.pos[0], event.pos[1])
                self.show_hint = False

        elif self.ui_mode == "library":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(self.saved_recipes):
                    ry = 62 + i*46 - self.scroll_offset
                    if pygame.Rect(PANEL_X+10, ry, PANEL_W-20, 38).collidepoint(event.pos):
                        self.selected_saved = i
                        break
            if event.type == pygame.MOUSEWHEEL:
                self.scroll_offset = max(0, self.scroll_offset - event.y*20)
            if self.lib_launch_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.launch(recipe=self.saved_recipes[self.selected_saved])
            if self.lib_delete_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.saved_recipes.pop(self.selected_saved)
                    self.selected_saved = min(self.selected_saved, len(self.saved_recipes)-1)
            if self.lib_load_btn.clicked(event):
                if 0 <= self.selected_saved < len(self.saved_recipes):
                    self.recipe = copy.deepcopy(self.saved_recipes[self.selected_saved])
                    self._sync_ui()
                    self.ui_mode = "craft"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and event.pos[0] < PANEL_X:
                r = self.saved_recipes[self.selected_saved] if 0 <= self.selected_saved < len(self.saved_recipes) else None
                self.launch(event.pos[0], event.pos[1], recipe=r)

    # ── 렌더링 ──────────────────────────────────────
    def draw(self):
        t = time.time()
        mp = pygame.mouse.get_pos()

        self.fade_surf.set_alpha(18)
        screen.blit(self.fade_surf, (0, 0))

        # 별
        for sx, sy, br in self.stars:
            b = int(br * 180 * (0.7 + 0.3 * math.sin(t * br * 2)))
            pygame.draw.circle(screen, (b, b, b+20), (sx, sy), 1)

        # 지평선
        pygame.draw.line(screen, (30, 30, 50), (0, H-10), (PANEL_X, H-10), 1)

        # 장치연화 (지면)
        draw_ground_devices(screen, self.devices)

        # 일반 로켓
        for rocket, _ in self.rockets:
            draw_rocket_obj(screen, rocket)

        # 수평 로켓
        for hr, _ in self.hrockets:
            draw_hrocket(screen, hr)

        # 폭죽 버스트
        draw_particles(screen, self.bursts, t)

        # ── 패널 ──
        ps = pygame.Surface((PANEL_W, H), pygame.SRCALPHA)
        ps.fill((15, 15, 28, 220))
        screen.blit(ps, (PANEL_X, 0))
        pygame.draw.line(screen, (50, 50, 80), (PANEL_X, 0), (PANEL_X, H), 2)

        self.tab_craft.active = (self.ui_mode == "craft")
        self.tab_lib.active   = (self.ui_mode == "library")
        self.tab_craft.draw(screen, mp)
        self.tab_lib.draw(screen, mp)

        if self.ui_mode == "craft":
            self._draw_craft(mp)
        else:
            self._draw_library(mp)

        # 힌트
        if self.show_hint and self.hint_timer > 0:
            txt = FONT_KR_LG.render("화면을 클릭하거나 [발사] 버튼을 누르세요!", True, (255, 220, 80))
            screen.blit(txt, txt.get_rect(center=(PANEL_X//2, H//2)))

        # 통계
        n_p = sum(len(b.particles) for b in self.bursts) + sum(len(d.particles) for d in self.devices)
        draw_text(screen, f"발사: {self.launch_count}회  |  입자: {n_p}  |  장치: {len(self.devices)}",
                  FONT_KR_SM, LGRAY, 10, H-20)

        pygame.display.flip()

    def _draw_craft(self, mp):
        px = PANEL_X + 10
        so = self._sz_offset
        eo = self._eff_offset

        draw_text(screen, "★ 폭죽 타입", FONT_KR_SM, LGRAY, px, 50)
        for btn in self.type_btns:
            btn.draw(screen, mp)

        # 새 5종 강조 레이블
        type_rows = math.ceil(len(FIREWORK_TYPES)/4)
        ty_label_y = 60 + (type_rows - 2)*30  # 마지막 2행 근처
        draw_text(screen, "── 신규 ──", FONT_KR_SM, (100, 180, 255), px + 200, ty_label_y - 2)

        draw_text(screen, "● 색상", FONT_KR_SM, LGRAY, px, 60 + type_rows*30 + 6)
        for btn in self.color_btns:
            btn.draw(screen, mp)

        draw_text(screen, "◆ 크기", FONT_KR_SM, LGRAY, px, so)
        for btn in self.size_sel.buttons:
            btn.rect.y = so + 14
        self.size_sel.draw(screen, mp)

        draw_text(screen, "✦ 입자수", FONT_KR_SM, LGRAY, px, so + 40)
        for btn in self.count_sel.buttons:
            btn.rect.y = so + 54
        self.count_sel.draw(screen, mp)

        draw_text(screen, "⚡ 효과 (중복 선택)", FONT_KR_SM, LGRAY, px, eo)
        for btn in self.effect_btns:
            btn.draw(screen, mp)

        self.launch_btn.rect.y = self.bot
        self.auto_btn.rect.y   = self.bot + 44
        self.save_btn.rect.y   = self.bot + 44
        self.clear_btn.rect.y  = self.bot + 80

        self.launch_btn.draw(screen, mp)
        self.auto_btn.draw(screen, mp)
        self.save_btn.draw(screen, mp)
        self.clear_btn.draw(screen, mp)

        iy = self.bot + 114
        icon = FIREWORK_TYPES[self.recipe.fw_type]["icon"]
        desc = FIREWORK_TYPES[self.recipe.fw_type]["desc"]
        draw_text(screen, f"{icon} {desc}", FONT_KR_SM, (160, 200, 255), px, iy)
        if self.recipe.effects:
            draw_text(screen, "효과: " + " ".join(self.recipe.effects), FONT_KR_SM, (200, 160, 255), px, iy+16)

    def _draw_library(self, mp):
        px = PANEL_X + 10
        pw = PANEL_W - 20
        draw_text(screen, f"저장된 레시피 ({len(self.saved_recipes)}개)", FONT_KR_SM, LGRAY, px, 50)

        screen.set_clip(pygame.Rect(PANEL_X, 58, PANEL_W, H-130))
        for i, r in enumerate(self.saved_recipes):
            ry = 62 + i*46 - self.scroll_offset
            rect = pygame.Rect(px, ry, pw, 40)
            pygame.draw.rect(screen, (50,80,130) if i == self.selected_saved else DGRAY, rect, border_radius=6)
            pygame.draw.rect(screen, LGRAY, rect, 1, border_radius=6)
            icon = FIREWORK_TYPES[r.fw_type]["icon"]
            col  = COLOR_PRESETS[r.color_key][0]
            draw_text(screen, f"{icon} {r.name}", FONT_KR_SM, col, px+8, ry+6)
            eff_str = " ".join(r.effects) if r.effects else "효과없음"
            draw_text(screen, f"크기:{r.size_key} 개수:{r.count_key} | {eff_str}", FONT_KR_SM, LGRAY, px+8, ry+24)
        screen.set_clip(None)

        if not self.saved_recipes:
            draw_text(screen, "제작 탭에서 저장하세요!", FONT_KR, LGRAY, px, H//2)

        self.lib_launch_btn.draw(screen, mp)
        self.lib_delete_btn.draw(screen, mp)
        self.lib_load_btn.draw(screen, mp)


# ─────────────────────────────────────────────────────
def main():
    game = Game()
    prev = time.time()
    while True:
        now = time.time()
        dt = min(now - prev, 0.05)
        prev = now

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif event.key == pygame.K_SPACE:
                    game.launch()
                elif event.key == pygame.K_c:
                    game.bursts.clear(); game.rockets.clear()
                    game.hrockets.clear(); game.devices.clear()
                    game.salvo_queue.clear()
                elif event.key == pygame.K_a:
                    game.auto_mode = not game.auto_mode
                    game.auto_btn.text  = f"자동발사 {'ON' if game.auto_mode else 'OFF'}"
                    game.auto_btn.color = (40,100,40) if game.auto_mode else GRAY
            game.handle_event(event)

        game.update(dt)
        game.draw()
        clock.tick(60)


if __name__ == "__main__":
    main()
