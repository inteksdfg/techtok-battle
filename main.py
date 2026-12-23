import pygame, sys, json, os, datetime, random, math

pygame.init()
info = pygame.display.Info()
RW, RH = info.current_w, info.current_h
if RW <= 0 or RH <= 0:
    RW, RH = 1080, 2400
if RW > RH:
    RW, RH = RH, RW

scr = pygame.display.set_mode((RW, RH), pygame.FULLSCREEN)
pygame.display.set_caption("TechTok Battle")
clock = pygame.time.Clock()

BASE_W = 450.0
U = RW / BASE_W
W = 450.0
H = RH / U

def s(x): return max(1, int(round(x * U)))

fonts = {}
def F(sz, b=True):
    px = max(12, int(round(sz * U)))
    k = (px, b)
    if k not in fonts:
        fonts[k] = pygame.font.SysFont("arial", px, bold=b)
    return fonts[k]

tc = {}
def T(text, sz, color=(255,255,255), b=True):
    k = (text, sz, color, b)
    if k not in tc:
        if len(tc) > 700: tc.clear()
        tc[k] = F(sz, b).render(text, True, color)
    return tc[k]

def fit_T_px(text, sz, max_px, color=(255,255,255), b=True):
    cur = sz
    while cur > 8:
        surf = T(text, cur, color, b)
        if surf.get_width() <= max_px:
            return surf
        cur -= 1
    return T(text, 8, color, b)

def fit_T(text, sz, max_logical_w, color=(255,255,255), b=True):
    return fit_T_px(text, sz, s(max_logical_w), color, b)

# ---------- ПАЛИТРА ----------
WH=(240,244,255); SF=(192,202,228); GY=(124,134,164)
DK=(7,9,16)
PN=(20,24,38); PN2=(32,38,58); PN3=(56,64,98)
IN=(104,120,255)
CY=(70,190,255)
MT=(58,236,170)
RD=(255,88,112)
YL=(255,208,104)

# ---------- СИСТЕМЫ: (CPU, CAM, BAT, SCR, RAM, AnTuTu бонус) ----------
SYS = {
    "ColorOS": (-3, 5, 0, 3, 0, -10000),
    "Realme UI": (1, 4, 1, 3, 3, 10000),
    "HyperOS": (5, 3, 2, 3, 3, 25000),
    "MIUI": (3, 3, 3, 3, 3, -15000),
    "OriginOS": (6, 0, -3, 2, 0, 25000),
    "Funtouch OS": (3, 3, 0, 2, 2, -5000),
    "One UI": (0, -3, 6, 2, 0, 0),
    "iOS": (6, 5, 2, 4, 3, 60000),
    "HarmonyOS": (4, 4, 4, 3, 3, 15000),
    "MagicOS": (5, 0, 5, 3, 3, 15000),
    "OxygenOS": (5, 2, 4, 4, 3, 30000),
    "Pixel OS": (4, 6, 3, 4, 3, 35000),
    "Nothing OS": (3, 5, 4, 3, 3, 20000),
    "HiOS": (0, -5, 5, 0, 0, -20000),
    "XOS": (-3, -5, 8, 0, 0, -25000),
    "RedMagic OS": (7, -1, 2, 3, 3, 40000),
    "Flyme": (3, 4, 4, 3, 2, -5000),
}

# ---------- ТЕЛЕФОНЫ: (name, cpu, cam, bat, scr, ram, price, os, cat, base_antutu) ----------
_PH_RAW = [
    ("Redmi A2", 25, 28, 32, 20, 22, 0, "MIUI", "Бюджет", 127000),
    ("Blackview A52", 24, 26, 28, 18, 20, 20, "XOS", "Бюджет", 115000),
    ("Itel A05", 26, 27, 28, 18, 20, 40, "HiOS", "Бюджет", 112000),
    ("Nokia C12", 24, 22, 30, 20, 22, 60, "Pixel OS", "Бюджет", 108000),
    ("ZTE Blade A3", 26, 25, 29, 20, 22, 80, "MIUI", "Бюджет", 120000),
    ("Doogee N20", 25, 26, 30, 20, 22, 100, "MagicOS", "Бюджет", 125000),

    ("Redmi A3", 40, 35, 55, 30, 35, 140, "MIUI", "Бюджет", 180000),
    ("Realme C53", 48, 44, 60, 35, 40, 200, "Realme UI", "Бюджет", 240000),
    ("Samsung A05", 50, 46, 62, 35, 40, 260, "One UI", "Бюджет", 247675),
    ("Tecno Spark 20", 55, 52, 65, 38, 42, 320, "HiOS", "Бюджет", 259900),
    ("Infinix Hot 40", 58, 54, 68, 40, 45, 380, "XOS", "Бюджет", 253433),
    ("Honor X5 Plus", 60, 56, 66, 42, 48, 440, "MagicOS", "Бюджет", 210000),

    ("Vivo Y17s", 65, 60, 72, 45, 50, 320, "Funtouch OS", "Средний", 255000),
    ("Poco M5", 70, 64, 76, 48, 55, 380, "MIUI", "Средний", 360000),
    ("Redmi Note 13", 74, 68, 78, 50, 58, 450, "HyperOS", "Средний", 420000),
    ("Realme 11", 76, 72, 80, 52, 60, 520, "Realme UI", "Средний", 550000),
    ("Samsung A25", 75, 70, 82, 52, 60, 580, "One UI", "Средний", 450000),
    ("Tecno Camon 20", 78, 74, 80, 54, 62, 640, "HiOS", "Средний", 310000),

    ("Poco X6 Pro", 86, 78, 84, 60, 68, 720, "HyperOS", "Субфлагман", 1400000),
    ("Realme 12 Pro+", 84, 88, 82, 62, 68, 800, "Realme UI", "Субфлагман", 650000),
    ("Samsung A55", 84, 80, 88, 62, 68, 880, "One UI", "Субфлагман", 720000),
    ("Honor 90", 86, 86, 84, 64, 70, 950, "MagicOS", "Субфлагман", 670000),
    ("Vivo V30", 85, 88, 85, 64, 70, 1020, "Funtouch OS", "Субфлагман", 790000),
    ("Nothing Phone 2a", 84, 82, 88, 64, 72, 1100, "Nothing OS", "Субфлагман", 740000),

    ("OnePlus 12R", 92, 86, 92, 72, 80, 1250, "OxygenOS", "Флагман", 1600000),
    ("Xiaomi 14", 94, 92, 90, 74, 82, 1400, "HyperOS", "Флагман", 2050000),
    ("Samsung S24", 96, 94, 92, 76, 84, 1600, "One UI", "Флагман", 1750000),
    ("iPhone 15", 98, 96, 94, 78, 86, 1800, "iOS", "Флагман", 1484495),
    ("Google Pixel 8", 94, 100, 92, 76, 82, 1950, "Pixel OS", "Флагман", 1050000),
    ("Vivo X100 Pro", 96, 100, 96, 80, 88, 2100, "OriginOS", "Флагман", 2200000),
]

PH = [list(p) for p in _PH_RAW]
CATS = ["Бюджет", "Средний", "Субфлагман", "Флагман"]
NUM_STATS = 5
ANTUTU_IDX = 9

ACH = [
    ("Первый шаг", "Победить в первой битве", 50),
    ("Мастер прошивки", "Перепрошить телефон 3 раза", 75),
    ("Апгрейдер", "Прокачать характеристики 5 раз", 100),
    ("Шопоголик", "Купить 3 новых телефона", 100),
    ("Середнячок", "Купить телефон категории Средний", 150),
    ("Субфлагман", "Купить телефон категории Субфлагман", 200),
    ("Властелин флагманов", "Купить любой Флагман", 300),
    ("Боец", "Выиграть 5 битв", 150),
    ("Тяжеловес", "Достичь AnTuTu 300 000+", 200),
    ("Апсет", "Победить соперника сильнее по AnTuTu", 250),
]

def stats(p):
    st = SYS.get(p[7], (0, 0, 0, 0, 0, 0))
    return (p[1]+st[0], p[2]+st[1], p[3]+st[2], p[4]+st[3], p[5]+st[4])

def antutu(p):
    st = SYS.get(p[7], (0, 0, 0, 0, 0, 0))
    return max(10000, p[ANTUTU_IDX] + st[5])

def total(p):
    return antutu(p)

# ---------- СОСТОЯНИЕ ----------
money = 50
player = list(PH[0])
enemy = None
state = "menu"
pg = 0; PS = 3; cat = 0
wins = 0; losses = 0

level = 1
xp = 0
def xp_need(lv): return lv * 100

bonus_date = ""
free_ts = 0; FREE_CD = 180
reflash_start = 0; reflash_sys = ""; reflash_free = False

reflashes_count = 0
upgrades_count = 0
buys_count = 0
unlocked_ach = []

ach_queue = []
ach_pop_idx = None; ach_pop_t = 0
ACH_POP_DUR = 2600; ACH_IN_DUR = 360; ACH_OUT_DUR = 320

battle_t = 0
battle_res = ""; res_t = 0
battle_start_t = 0
STAGE_MS = 800

msg = ""; msg_t = 0
btns = []

SAVE = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.dirname(os.path.abspath(__file__))), "save.json")

def save():
    try:
        with open(SAVE, "w") as f:
            json.dump({
                "v": 6,
                "m":money,"p":list(player),"w":wins,"l":losses,
                "lv":level,"xp":xp,
                "b":bonus_date,"f":free_ts,"c":cat,
                "rf":reflashes_count,"up":upgrades_count,"by":buys_count,
                "ach":unlocked_ach
            }, f)
    except: pass

def load():
    global money, player, wins, losses, level, xp, bonus_date, free_ts, cat
    global reflashes_count, upgrades_count, buys_count, unlocked_ach
    if not os.path.exists(SAVE): return
    try:
        with open(SAVE) as f: d = json.load(f)
        money = d.get("m", 50)
        wins = d.get("w", 0); losses = d.get("l", 0)
        level = d.get("lv", 1); xp = d.get("xp", 0)
        bonus_date = d.get("b", ""); free_ts = d.get("f", 0); cat = d.get("c", 0)
        reflashes_count = d.get("rf", 0)
        upgrades_count = d.get("up", 0)
        buys_count = d.get("by", 0)
        unlocked_ach = list(d.get("ach", []))
        sp = d.get("p")
        if sp:
            if len(sp) >= 10:
                player = list(sp)
            else:
                found = False
                for p in PH:
                    if p[0] == sp[0]:
                        player = list(p)
                        if len(sp) > 7 and sp[7] in SYS:
                            player[7] = sp[7]
                        found = True
                        break
                if not found:
                    player = list(PH[0])
    except: pass

load()

def show_msg(t):
    global msg, msg_t
    msg = t; msg_t = 130

def add_xp(n):
    global xp, level, money
    xp += n
    while xp >= xp_need(level):
        xp -= xp_need(level)
        level += 1
        money += 100
        show_msg(f"УРОВЕНЬ {level}! +100 RUB")
    save()

def reset_game():
    global money, player, wins, losses, level, xp, bonus_date, free_ts, cat
    global reflashes_count, upgrades_count, buys_count, unlocked_ach
    global ach_queue, ach_pop_idx, ach_pop_t, state, pg
    money = 50; player = list(PH[0])
    wins = 0; losses = 0; level = 1; xp = 0
    bonus_date = ""; free_ts = 0; cat = 0
    reflashes_count = 0; upgrades_count = 0; buys_count = 0
    unlocked_ach = []; ach_queue = []
    ach_pop_idx = None; ach_pop_t = 0; pg = 0; state = "menu"
    save(); show_msg("ПРОГРЕСС СБРОШЕН!")

def unlock_ach(idx):
    global money
    if idx in unlocked_ach: return
    unlocked_ach.append(idx)
    name, desc, rew = ACH[idx]
    money += rew
    ach_queue.append(idx)
    save()

def check_ach():
    if wins >= 1: unlock_ach(0)
    if reflashes_count >= 3: unlock_ach(1)
    if upgrades_count >= 5: unlock_ach(2)
    if buys_count >= 3: unlock_ach(3)
    if wins >= 5: unlock_ach(7)
    if antutu(player) >= 300000: unlock_ach(8)

# ---------- ФОН ----------
bg_surf = pygame.Surface((RW, RH))
for y in range(RH):
    t = y / RH
    c = (int(9 + 6*t), int(11 + 8*t), int(20 + 14*t))
    pygame.draw.line(bg_surf, c, (0, y), (RW, y))

blob = pygame.Surface((RW, RH), pygame.SRCALPHA)
for cx, cy, r, col, a in [
    (RW*0.12, RH*0.10, RW*0.60, (80, 95, 255), 22),
    (RW*0.92, RH*0.32, RW*0.62, (40, 170, 255), 16),
    (RW*0.38, RH*0.88, RW*0.75, (120, 60, 220), 14),
]:
    for k in range(6):
        rr = int(r * (1 - k / 7))
        pygame.draw.circle(blob, (*col, a), (int(cx), int(cy)), rr)
bg_surf.blit(blob, (0, 0))

flash_overlay = pygame.Surface((RW, RH))

def R(x, y, w, h):
    return pygame.Rect(s(x), s(y), s(w), s(h))

def dt(text, x, y, sz, color=WH, b=True):
    scr.blit(T(text, sz, color, b), (s(x), s(y)))

def dctr(text, y, sz, color=WH, b=True):
    t = T(text, sz, color, b)
    scr.blit(t, (RW//2 - t.get_width()//2, s(y)))

def fit_ctr(text, y, sz, max_w, color=WH, b=True):
    t = fit_T(text, sz, max_w, color, b)
    scr.blit(t, (RW//2 - t.get_width()//2, s(y)))

# ---------- КНОПКИ ----------
STYLES = {
    "dark":    ((40, 46, 72), (26, 30, 50), WH, (72, 80, 120)),
    "primary": ((104, 120, 255), (118, 76, 245), WH, (170, 185, 255)),
    "success": ((58, 225, 155), (20, 165, 120), DK, (170, 255, 220)),
    "danger":  ((255, 88, 112), (190, 36, 66), WH, (255, 170, 190)),
    "gold":    ((255, 208, 108), (235, 145, 60), DK, (255, 240, 195)),
    "cyan":    ((70, 190, 255), (86, 110, 255), WH, (190, 230, 255)),
}
btn_cache = {}

def make_btn_surf(text, w, h, style):
    key = (text, w, h, style)
    if key in btn_cache: return btn_cache[key]
    c1, c2, tcol, border = STYLES[style]
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for x in range(w):
        k = x / max(1, w - 1)
        col = (int(c1[0] + (c2[0] - c1[0]) * k),
               int(c1[1] + (c2[1] - c1[1]) * k),
               int(c1[2] + (c2[2] - c1[2]) * k))
        pygame.draw.line(surf, col, (x, 0), (x, h))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    rad = s(14)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=rad)
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(surf, border, (0, 0, w, h), width=max(1, s(2)), border_radius=rad)
    pygame.draw.line(surf, (255, 255, 255, 60), (s(12), s(3)), (w - s(12), s(3)), 1)
    t = fit_T_px(text, 16, w - s(12), tcol, True)
    surf.blit(t, (w//2 - t.get_width()//2, h//2 - t.get_height()//2))
    btn_cache[key] = surf
    return surf

def btn(rect, text, style="dark", action=None):
    scr.blit(make_btn_surf(text, rect.w, rect.h, style), rect.topleft)
    if action: btns.append((rect, action))

# ---------- КАРТОЧКИ ----------
cc = {}
def get_card(name, os_name, stats_txt, antutu_txt, price_txt, act_txt, act_style):
    key = (name, os_name, stats_txt, antutu_txt, price_txt, act_txt, act_style)
    if key in cc: return cc[key]
    cw, ch = s(W - 16), s(108)
    bw, bh = s(104), s(40)
    tw_log = (W - 16) - 104 - 26
    tw_px = s(tw_log)
    surf = pygame.Surface((cw, ch), pygame.SRCALPHA)
    pygame.draw.rect(surf, (20, 24, 38), (0, 0, cw, ch), border_radius=s(14))
    pygame.draw.rect(surf, (60, 68, 100), (0, 0, cw, ch), width=max(1, s(2)), border_radius=s(14))
    pygame.draw.rect(surf, (86, 110, 255), (s(6), s(12), s(4), ch - s(24)), border_radius=s(2))

    surf.blit(fit_T_px(name, 16, tw_px, WH, True), (s(16), s(6)))
    line2 = f"{os_name} | AnTuTu: {antutu_txt}" if os_name else f"AnTuTu: {antutu_txt}"
    surf.blit(fit_T_px(line2, 12, tw_px, CY if os_name else MT, False), (s(16), s(28)))
    surf.blit(fit_T_px(stats_txt, 11, tw_px, SF, False), (s(16), s(48)))
    if price_txt:
        surf.blit(fit_T_px(price_txt, 12, tw_px, YL, False), (s(16), s(70)))
    else:
        surf.blit(fit_T_px(f"Бонусы статов: {antutu_txt}", 12, tw_px, MT, False), (s(16), s(70)))

    bsurf = make_btn_surf(act_txt, bw, bh, act_style)
    bx, by = cw - bw - s(10), (ch - bh) // 2
    surf.blit(bsurf, (bx, by))
    cc[key] = surf
    return surf

# ---------- БАННЕР ДОСТИЖЕНИЯ ----------
ach_banner_cache = {}
def get_ach_banner(idx):
    if idx in ach_banner_cache: return ach_banner_cache[idx]
    name, desc, rew = ACH[idx]
    bw_log = W - 20; bh_log = 96
    cw, ch = s(bw_log), s(bh_log)
    surf = pygame.Surface((cw, ch), pygame.SRCALPHA)
    pygame.draw.rect(surf, (24, 22, 36), (0, 0, cw, ch), border_radius=s(16))
    pygame.draw.rect(surf, (255, 200, 80), (0, 0, cw, ch), width=max(2, s(2)), border_radius=s(16))
    pygame.draw.rect(surf, (255, 200, 80), (0, s(12), s(4), ch - s(24)), border_radius=s(2))

    cx, cy = s(40), ch // 2
    pygame.draw.circle(surf, (255, 205, 60), (cx, cy), s(25))
    pygame.draw.circle(surf, (255, 240, 150), (cx, cy), s(20))
    pts = []
    for k in range(10):
        ang = -math.pi/2 + k * math.pi / 5
        rad = s(12) if k % 2 == 0 else s(5.5)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    pygame.draw.polygon(surf, (150, 90, 0), pts)

    tx = s(78); tw = cw - tx - s(14)
    surf.blit(fit_T_px("ДОСТИЖЕНИЕ ПОЛУЧЕНО", 12, tw, YL, True), (tx, s(10)))
    surf.blit(fit_T_px(name, 16, tw, WH, True), (tx, s(30)))
    surf.blit(fit_T_px(desc, 12, tw, SF, False), (tx, s(52)))
    surf.blit(fit_T_px(f"Награда: +{rew} RUB", 13, tw, MT, True), (tx, s(72)))
    ach_banner_cache[idx] = surf
    return surf

def set_state(st):
    global state, pg
    state = st; pg = 0

def change_pg(d):
    global pg
    pg += d

def set_cat(i):
    global cat, pg
    cat = i; pg = 0

def buy(p):
    global money, player, buys_count
    cost = p[6] - player[6] // 2
    if money >= cost:
        money -= cost; player = list(p); buys_count += 1
        show_msg(f"КУПЛЕН: {p[0]}")
        if p[8] == "Средний": unlock_ach(4)
        elif p[8] == "Субфлагман": unlock_ach(5)
        elif p[8] == "Флагман": unlock_ach(6)
        check_ach(); save()
    else: show_msg("НЕДОСТАТОЧНО СРЕДСТВ")

def set_reflash(sn, free=False):
    global reflash_start, reflash_sys, reflash_free, money, state, free_ts
    if free:
        if pygame.time.get_ticks()//1000 - free_ts < FREE_CD:
            show_msg("КУЛДАУН"); return
        reflash_free = True
    else:
        if money < 25: show_msg("НЕТ ДЕНЕГ"); return
        money -= 25; reflash_free = False
    if player[7] == sn: show_msg("УЖЕ СТОИТ"); return
    reflash_sys = sn; reflash_start = pygame.time.get_ticks(); state = "reflash_anim"

def end_reflash():
    global player, free_ts, state, reflashes_count
    player[7] = reflash_sys
    reflashes_count += 1
    if reflash_free: free_ts = pygame.time.get_ticks()//1000
    show_msg(f"ПРОШИТО: {reflash_sys}")
    check_ach(); save(); state = "reflash"

def upgrade(i):
    global money, upgrades_count
    if money < 40: show_msg("НЕТ ДЕНЕГ"); return
    money -= 40
    player[i] += 5
    if i in (1, 5):
        player[ANTUTU_IDX] += 10000
    upgrades_count += 1
    show_msg("+5" + ("  +10k AnTuTu" if i in (1, 5) else ""))
    check_ach(); save()

def claim_bonus():
    global money, bonus_date
    today = datetime.date.today().isoformat()
    if bonus_date != today:
        money += 150; bonus_date = today; show_msg("БОНУС +150 RUB"); save()
    else: show_msg("БОНУС УЖЕ ПОЛУЧЕН")

def start_battle(p):
    global enemy, state, battle_t, battle_start_t
    enemy = p
    battle_t = 0
    battle_start_t = pygame.time.get_ticks()
    state = "battle_anim"

def flist():
    return [p for p in PH if p[8] == CATS[cat] and p[0] != player[0]]

# ---------- ВЕРХНЯЯ ПАНЕЛЬ ----------
def draw_top():
    th = 96
    pygame.draw.rect(scr, (16, 19, 32), (0, 0, RW, s(th)))
    scr.blit(top_line, (0, s(th) - s(2)))

    pygame.draw.rect(scr, (10, 12, 22), R(8, 6, 118, 28), border_radius=s(8))
    pygame.draw.rect(scr, IN, R(8, 6, 118, 28), width=1, border_radius=s(8))
    dt(f"{money} RUB", 14, 9, 18, YL)

    wl_txt = f"W:{wins}  L:{losses}"
    w_surf = T(wl_txt, 12, SF, False)
    scr.blit(w_surf, (RW - s(8) - w_surf.get_width(), s(12)))

    os_surf = T(player[7], 12, CY, False)
    scr.blit(os_surf, (RW - s(8) - os_surf.get_width(), s(40)))
    os_log_w = os_surf.get_width() / U
    scr.blit(fit_T(player[0], 14, W - os_log_w - 24, WH, True), (s(8), s(38)))

    os_bonus = SYS.get(player[7], (0,0,0,0,0,0))[5]
    sign = "+" if os_bonus > 0 else ""
    dt(f"AnTuTu: {antutu(player):,}".replace(",", " ") +
       (f" ({sign}{os_bonus//1000}k)" if os_bonus != 0 else ""), 8, 62, 12, MT, False)

    lv_txt = f"УР. {level}"
    lv_surf = T(lv_txt, 13, DK, True)
    bw_lv = lv_surf.get_width() + s(18)
    bx_lv = RW - s(8) - bw_lv
    pygame.draw.rect(scr, CY, (bx_lv, s(58), bw_lv, s(22)), border_radius=s(7))
    scr.blit(lv_surf, (bx_lv + s(9), s(60)))

    bw_bar = RW
    by_bar = s(th) - s(7)
    need = xp_need(level)
    fill_w = int(bw_bar * min(1.0, xp / need))
    pygame.draw.rect(scr, (26, 30, 48), (0, by_bar, bw_bar, s(7)))
    if fill_w > 0:
        pygame.draw.rect(scr, IN, (0, by_bar, fill_w, s(7)))
        pygame.draw.rect(scr, CY, (max(0, fill_w - s(6)), by_bar, s(6), s(7)))
    dt(f"{xp}/{need}", 8, 84, 10, GY, False)

top_line = pygame.Surface((RW, s(3)), pygame.SRCALPHA)
for x in range(RW):
    k = x / max(1, RW - 1)
    col = (int(108 - 40 * k), int(120 + 60 * k), int(255))
    pygame.draw.line(top_line, col, (x, 0), (x, s(3)))

def draw_tabs():
    tw = (W - 16) // 4
    for i, c in enumerate(CATS):
        r = R(8 + i*tw, 134, tw - 4, 36)
        active = (i == cat)
        btn(r, c, "primary" if active else "dark", lambda i=i: set_cat(i))

def draw_pager(tp):
    by = H - 105
    if pg > 0: btn(R(8, by, 120, 48), "< НАЗАД", "dark", lambda: change_pg(-1))
    else: pygame.draw.rect(scr, PN, R(8, by, 120, 48), border_radius=s(10))
    if pg < tp - 1: btn(R(W - 128, by, 120, 48), "ВПЕРЕД >", "dark", lambda: change_pg(1))
    else: pygame.draw.rect(scr, PN, R(W - 128, by, 120, 48), border_radius=s(10))
    dctr(f"{pg+1}/{tp}", by + 14, 15, GY)

def draw_list(mode):
    global pg
    fl = flist()
    tp = max(1, (len(fl) + PS - 1) // PS)
    pg = max(0, min(pg, tp - 1))
    y = 178
    for i in range(pg * PS, min(pg * PS + PS, len(fl))):
        p = fl[i]
        stxt = f"CPU:{p[1]} CAM:{p[2]} BAT:{p[3]} SCR:{p[4]} RAM:{p[5]}"
        atxt = f"{antutu(p):,}".replace(",", " ")
        if mode == "shop":
            cost = p[6] - player[6] // 2
            can = money >= cost
            card = get_card(p[0], p[7], stxt, atxt,
                            f"Цена: {p[6]} RUB (доплата {max(0, cost)})",
                            "КУПИТЬ", "success" if can else "dark")
            scr.blit(card, (s(8), s(y)))
            if can:
                btns.append((R(W - 122, y + 34, 104, 40), lambda p=p: buy(p)))
        else:
            card = get_card(p[0], p[7], stxt, atxt, "", "БИТВА", "primary")
            scr.blit(card, (s(8), s(y)))
            btns.append((R(W - 122, y + 34, 104, 40), lambda p=p: start_battle(p)))
        y += 116
    draw_pager(tp)

def draw_ach():
    global pg
    ps_ach = 5
    tp = max(1, (len(ACH) + ps_ach - 1) // ps_ach)
    pg = max(0, min(pg, tp - 1))
    y = 144
    for idx in range(pg * ps_ach, min(pg * ps_ach + ps_ach, len(ACH))):
        name, desc, rew = ACH[idx]
        done = idx in unlocked_ach
        ch = 78
        pygame.draw.rect(scr, (22, 26, 42), R(8, y, W - 16, ch), border_radius=s(12))
        col_b = MT if done else PN3
        pygame.draw.rect(scr, col_b, R(8, y, W - 16, ch), width=max(1, s(2)), border_radius=s(12))
        pygame.draw.rect(scr, col_b, R(8, y + 10, 4, ch - 20), border_radius=s(2))
        scr.blit(fit_T(name, 15, W - 130, MT if done else WH, True), (s(18), s(y + 8)))
        scr.blit(fit_T(desc, 12, W - 130, SF if done else GY, False), (s(18), s(y + 32)))
        status = f"ВЫПОЛНЕНО (+{rew} RUB)" if done else f"НАГРАДА: +{rew} RUB"
        dt(status, 18, y + 54, 11, MT if done else YL, False)
        if done:
            mark = T("OK", 14, MT, True)
            scr.blit(mark, (RW - s(16) - mark.get_width(), s(y + 26)))
        y += 86
    draw_pager(tp)

code_surf = pygame.Surface((s(130), s(240)), pygame.SRCALPHA)
for i in range(24):
    ln = "".join(random.choice("01#{}[]();=+-*/<>abcdef") for _ in range(16))
    code_surf.blit(F(11, False).render(ln, True, MT), (s(4), s(i * 10)))

# ---------- ОСНОВНОЙ ЦИКЛ ----------
running = True
while running:
    now = pygame.time.get_ticks()
    scr.blit(bg_surf, (0, 0))

    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: running = False
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for r, a in btns:
                if r.collidepoint(e.pos):
                    a(); break

    btns = []
    draw_top()

    if state == "menu":
        sh = fit_T("TECTOK BATTLE", 30, W - 40, (0, 0, 0))
        scr.blit(sh, (RW//2 - sh.get_width()//2 + s(2), s(118) + s(3)))
        tt = fit_T("TECTOK BATTLE", 30, W - 40, WH)
        scr.blit(tt, (RW//2 - tt.get_width()//2, s(118)))

        btn(R(W//2 - 128, 170, 256, 50), "МАГАЗИН", "primary", lambda: set_state("shop"))
        btn(R(W//2 - 128, 226, 256, 50), "ПЕРЕПРОШИТЬ", "cyan", lambda: set_state("reflash"))
        btn(R(W//2 - 128, 282, 256, 50), "БИТВА", "gold", lambda: set_state("battle"))
        btn(R(W//2 - 128, 338, 256, 50), "ПРОКАЧАТЬ", "cyan", lambda: set_state("upgrade"))
        btn(R(W//2 - 128, 394, 256, 50), f"ДОСТИЖЕНИЯ ({len(unlocked_ach)}/10)", "primary", lambda: set_state("ach"))
        btn(R(W//2 - 128, 450, 256, 50), "БОНУС +150", "success", claim_bonus)
        btn(R(W//2 - 128, 520, 256, 44), "СБРОС ПРОГРЕССА", "danger", lambda: set_state("confirm_reset"))

    elif state == "confirm_reset":
        fit_ctr("СБРОСИТЬ ВЕСЬ ПРОГРЕСС?", 250, 24, W - 30, WH)
        fit_ctr("Деньги, телефоны, уровень и достижения обнулятся.", 300, 13, W - 30, SF, False)
        btn(R(W//2 - 130, 360, 260, 54), "ДА, СБРОСИТЬ", "danger", reset_game)
        btn(R(W//2 - 130, 430, 260, 54), "ОТМЕНА", "dark", lambda: set_state("menu"))

    elif state == "shop":
        dt("МАГАЗИН", 8, 102, 22, WH)
        btn(R(W - 128, 100, 120, 32), "НАЗАД", "dark", lambda: set_state("menu"))
        draw_tabs(); draw_list("shop")

    elif state == "reflash":
        dt("ПЕРЕПРОШИВКА 25 RUB", 8, 102, 20, WH)
        btn(R(W - 128, 100, 120, 32), "НАЗАД", "dark", lambda: set_state("menu"))
        now_s = now // 1000
        if now_s - free_ts >= FREE_CD:
            btn(R(8, 136, 175, 32), "БЕСПЛАТНО", "success",
                lambda: set_reflash(random.choice([k for k in SYS if k != player[7]]), free=True))
        items = list(SYS.items())
        tp = max(1, (len(items) + PS - 1) // PS)
        pg = max(0, min(pg, tp - 1))
        y = 178
        for i in range(pg * PS, min(pg * PS + PS, len(items))):
            sn, eff = items[i]
            antu_delta = eff[5]
            antu_str = f"{antu_delta//1000:+d}k" if antu_delta != 0 else "0"
            stxt = f"CPU:{eff[0]:+d} CAM:{eff[1]:+d} BAT:{eff[2]:+d} SCR:{eff[3]:+d} RAM:{eff[4]:+d} ANTU:{antu_str}"
            can = money >= 25 and player[7] != sn
            card = get_card(sn, "", stxt, f"{sum(eff[:5]):+d}", "", "ПРОШИТЬ", "success" if can else "dark")
            scr.blit(card, (s(8), s(y)))
            if can:
                btns.append((R(W - 122, y + 34, 104, 40), lambda sn=sn: set_reflash(sn)))
            y += 116
        draw_pager(tp)

    elif state == "battle":
        dt("ВЫБЕРИ СОПЕРНИКА", 8, 102, 20, WH)
        btn(R(W - 128, 100, 120, 32), "НАЗАД", "dark", lambda: set_state("menu"))
        draw_tabs(); draw_list("battle")

    elif state == "upgrade":
        dt("ПРОКАЧКА 40 RUB = +5", 8, 102, 20, WH)
        btn(R(W - 128, 100, 120, 32), "НАЗАД", "dark", lambda: set_state("menu"))
        scr.blit(fit_T(f"{player[0]} ({player[7]})", 14, W - 20, SF, False), (s(8), s(142)))
        y = 168
        labels = ["ПРОЦЕССОР", "КАМЕРА", "БАТАРЕЯ", "ЭКРАН", "ПАМЯТЬ"]
        for i, lbl in enumerate(labels, start=1):
            pygame.draw.rect(scr, (22, 26, 42), R(8, y, W - 16, 66), border_radius=s(12))
            pygame.draw.rect(scr, PN3, R(8, y, W - 16, 66), width=max(1, s(1)), border_radius=s(12))
            pygame.draw.rect(scr, CY, R(8, y + 10, 4, 46), border_radius=s(2))
            dt(f"{lbl}: {player[i]}", 20, y + 12, 15, WH)
            if i in (1, 5):
                dt("+10k AnTuTu", 20, y + 34, 11, MT, False)
            btn(R(W - 122, y + 12, 104, 42), "+5", "success" if money >= 40 else "dark",
                lambda i=i: upgrade(i))
            y += 74

    elif state == "ach":
        dt(f"ДОСТИЖЕНИЯ {len(unlocked_ach)}/10", 8, 102, 20, WH)
        btn(R(W - 128, 100, 120, 32), "НАЗАД", "dark", lambda: set_state("menu"))
        draw_ach()

    # ---------- БИТВА (только по AnTuTu) ----------
    elif state == "battle_anim":
        intro = min(1.0, (now - battle_start_t) / 320.0)
        off = 140 * (1.0 - intro)

        cw = 176
        lx = 8 - off
        pygame.draw.rect(scr, (18, 22, 40), R(lx, 102, cw, 54), border_radius=s(10))
        pygame.draw.rect(scr, IN, R(lx, 102, cw, 54), width=max(1, s(2)), border_radius=s(10))
        scr.blit(fit_T(player[0], 14, cw - 12, WH, True), (s(lx + 6), s(108)))
        scr.blit(fit_T(player[7], 11, cw - 12, GY, False), (s(lx + 6), s(132)))

        rx = W - cw - 8 + off
        pygame.draw.rect(scr, (30, 20, 36), R(rx, 102, cw, 54), border_radius=s(10))
        pygame.draw.rect(scr, RD, R(rx, 102, cw, 54), width=max(1, s(2)), border_radius=s(10))
        scr.blit(fit_T(enemy[0], 14, cw - 12, WH, True), (s(rx + 6), s(108)))
        scr.blit(fit_T(enemy[7], 11, cw - 12, GY, False), (s(rx + 6), s(132)))

        cx, cy = RW // 2, s(129)
        vs_pulse = abs(math.sin(now / 180.0))
        pygame.draw.circle(scr, RD, (cx, cy), s(int(16 + vs_pulse * 10)), max(2, s(2)))
        pygame.draw.circle(scr, CY, (cx, cy), s(int(10 + vs_pulse * 5)), max(1, s(1)))
        dctr("VS", 116, 20, WH)

        pa, ea = antutu(player), antutu(enemy)
        if battle_t == 0: battle_t = now
        el = now - battle_t
        ANIM_MS = 1500
        prog = min(1.0, el / float(ANIM_MS))

        dt("AnTuTu", 8, 172, 18, WH, True)
        dt(f"{pa:,}".replace(",", " "), 8, 198, 22, MT, True)
        esurf = T(f"{ea:,}".replace(",", " "), 22, RD, True)
        scr.blit(esurf, (RW - s(8) - esurf.get_width(), s(198)))

        mx = max(pa, ea, 1)
        bw = W - 36
        x1 = 8
        y_bar = 232
        pygame.draw.rect(scr, (18, 22, 40), R(x1, y_bar, bw, 26), border_radius=s(8))
        pygame.draw.rect(scr, (18, 22, 40), R(x1, y_bar + 34, bw, 26), border_radius=s(8))
        p_w = max(1, int(bw * (pa / mx) * prog))
        e_w = max(1, int(bw * (ea / mx) * prog))
        pygame.draw.rect(scr, MT if pa >= ea else RD, R(x1, y_bar, p_w, 26), border_radius=s(8))
        pygame.draw.rect(scr, RD if pa < ea else MT, R(x1, y_bar + 34, e_w, 26), border_radius=s(8))
        dt("ТЫ", x1 + 10, y_bar + 4, 14, DK if pa >= ea else WH, True)
        et_surf = T("СОПЕРНИК", 14, DK if ea > pa else WH, True)
        scr.blit(et_surf, (s(x1 + 10), s(y_bar + 38)))

        ps = stats(player); es = stats(enemy)
        keys = [("CPU", 0), ("CAM", 1), ("BAT", 2), ("SCR", 3), ("RAM", 4)]
        y = 316
        dt("Характеристики (инфо):", 8, y - 22, 12, GY, False)
        for i, (lbl, idx) in enumerate(keys):
            dt(lbl, 8, y, 12, SF, False)
            pv, ev = ps[idx], es[idx]
            m = max(pv, ev, 1)
            mini_w = (W - 120) // 2
            pygame.draw.rect(scr, (18, 22, 40), R(52, y + 2, mini_w, 12), border_radius=s(4))
            pygame.draw.rect(scr, (18, 22, 40), R(W - 52 - mini_w, y + 2, mini_w, 12), border_radius=s(4))
            pw_l = int(mini_w * pv / m * prog)
            ew_l = int(mini_w * ev / m * prog)
            pygame.draw.rect(scr, MT if pv >= ev else RD, R(52, y + 2, max(1, pw_l), 12), border_radius=s(4))
            pygame.draw.rect(scr, RD if ev > pv else MT, R(W - 52 - max(1, ew_l), y + 2, max(1, ew_l), 12), border_radius=s(4))
            dt(str(pv), 52 + mini_w + 6, y - 1, 11, SF, False)
            scr.blit(T(str(ev), 11, SF, False), (s(W - 52 - mini_w - 30), s(y - 1)))
            y += 34

        if el >= ANIM_MS:
            if pa >= ea:
                reward = enemy[6] // 2 + 30
                money += reward; wins += 1
                battle_res = f"ПОБЕДА! +{reward} RUB  +50 ОПЫТА"
                add_xp(50)
                check_ach()
            else:
                losses += 1
                battle_res = "ПОРАЖЕНИЕ  +15 ОПЫТА"
                add_xp(15)
            save()
            state = "result"; res_t = now

    elif state == "result":
        el = now - res_t
        if el < 220:
            alpha = int(80 * (1.0 - el / 220.0))
            flash_overlay.fill(MT if "ПОБ" in battle_res else RD)
            flash_overlay.set_alpha(max(0, alpha))
            scr.blit(flash_overlay, (0, 0))
        bounce = 12 * abs(math.sin(min(1.0, el / 300.0) * math.pi))
        fit_ctr(battle_res, 230 - bounce, 24, W - 16, MT if "ПОБ" in battle_res else RD)
        left = max(0, 5 - el // 1000)
        fit_ctr(f"Возврат в меню через {left}с...", H - 130, 14, W - 20, GY, False)
        btn(R(W//2 - 110, 330, 220, 54), "В МЕНЮ", "primary", lambda: set_state("menu"))
        if el > 5000: set_state("menu")

    elif state == "reflash_anim":
        el = now - reflash_start
        prog = min(1.0, el / 2000)
        scr.blit(bg_surf, (0, 0))
        pw, ph = 140, 260
        px = W // 2 - pw // 2; py = 130
        pygame.draw.rect(scr, (10, 34, 26), R(px - 4, py - 4, pw + 8, ph + 8), border_radius=s(20))
        pygame.draw.rect(scr, (6, 14, 12), R(px, py, pw, ph), border_radius=s(18))
        pygame.draw.rect(scr, MT, R(px, py, pw, ph), width=max(3, s(3)), border_radius=s(18))
        scr_rect = R(px + 8, py + 20, pw - 16, ph - 40)
        pygame.draw.rect(scr, (0, 18, 12), scr_rect, border_radius=s(6))
        old_clip = scr.get_clip()
        scr.set_clip(scr_rect)
        sc_y = -(int(el * 0.08 * U) % code_surf.get_height())
        scr.blit(code_surf, (scr_rect.x, scr_rect.y + sc_y))
        scr.blit(code_surf, (scr_rect.x, scr_rect.y + sc_y + code_surf.get_height()))
        scr.set_clip(old_clip)
        pygame.draw.line(scr, (190, 205, 225), (RW // 2, s(55)), (RW // 2, s(py + 8)), max(4, s(5)))
        pygame.draw.rect(scr, (215, 220, 240), R(W // 2 - 10, 40, 20, 18), border_radius=s(4))
        bw = W - 40; bx = 20; by = H - 160
        pygame.draw.rect(scr, (0, 45, 26), R(bx, by, bw, 28), border_radius=s(8))
        if prog > 0:
            pygame.draw.rect(scr, MT, R(bx, by, bw * prog, 28), border_radius=s(8))
        dctr(f"{int(prog * 100)}%", by + 2, 15, WH)
        fit_ctr("ПРОШИВКА...", 80, 22, W - 30, MT)
        fit_ctr(f"Система: {reflash_sys}", by - 32, 14, W - 30, SF, False)
        if el > 2000: end_reflash()

    # ---------- АНИМАЦИЯ ДОСТИЖЕНИЙ ----------
    if ach_pop_idx is None and ach_queue:
        ach_pop_idx = ach_queue.pop(0)
        ach_pop_t = now

    if ach_pop_idx is not None:
        el = now - ach_pop_t
        if el >= ACH_POP_DUR:
            ach_pop_idx = None
        else:
            banner = get_ach_banner(ach_pop_idx)
            bw_px, bh_px = banner.get_size()
            if el < ACH_IN_DUR:
                t = el / ACH_IN_DUR
                ease = 1.0 - (1.0 - t) ** 3
                y_off = -(bh_px + s(20)) * (1.0 - ease)
            elif el > ACH_POP_DUR - ACH_OUT_DUR:
                t = (el - (ACH_POP_DUR - ACH_OUT_DUR)) / ACH_OUT_DUR
                ease = t * t
                y_off = -(bh_px + s(20)) * ease
            else:
                y_off = 0

            bx_px = (RW - bw_px) // 2
            by_px = s(104) + int(y_off)

            pulse = 0.5 + 0.5 * math.sin(now / 110.0)
            glow_rect = pygame.Rect(bx_px - s(3), by_px - s(3), bw_px + s(6), bh_px + s(6))
            glow_col = (int(255 * (0.7 + 0.3 * pulse)), int(200 + 40 * pulse), int(70 + 60 * pulse))
            pygame.draw.rect(scr, glow_col, glow_rect, width=max(2, s(2)), border_radius=s(18))
            scr.blit(banner, (bx_px, by_px))

            shine_x = bx_px + int(((el * 0.45) % (bw_px + s(120))) - s(120))
            shine_w = s(46)
            shine_rect = pygame.Rect(max(bx_px, shine_x), by_px + s(2),
                                     min(shine_w, bx_px + bw_px - shine_x), bh_px - s(4))
            if shine_rect.w > 4:
                shine_surf = pygame.Surface((shine_rect.w, shine_rect.h), pygame.SRCALPHA)
                pygame.draw.rect(shine_surf, (255, 255, 255, 34), (0, 0, shine_rect.w, shine_rect.h))
                scr.blit(shine_surf, (shine_rect.x, shine_rect.y))

            rem = max(0.0, 1.0 - el / ACH_POP_DUR)
            bar_w = int((bw_px - s(20)) * rem)
            if bar_w > 0:
                pygame.draw.rect(scr, (40, 70, 60), (bx_px + s(10), by_px + bh_px - s(6), bw_px - s(20), s(3)), border_radius=s(2))
                pygame.draw.rect(scr, YL, (bx_px + s(10), by_px + bh_px - s(6), bar_w, s(3)), border_radius=s(2))

    if msg and msg_t > 0:
        msg_t -= 1
        fit_ctr(msg, H - 42, 14, W - 20, YL)

    pygame.display.flip()
    clock.tick(60)

save()
pygame.quit()
sys.exit()