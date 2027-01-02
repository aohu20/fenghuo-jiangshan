# -*- coding: utf-8 -*-
"""烽火江山 — 大战略 · 现代战场指挥（Python / tkinter 单文件版）"""
import math
import random
import time
import os
import json
import hmac
import hashlib
import functools
import threading
import queue
import urllib.request
import subprocess
import sys
import tempfile
import wave
import struct
import colorsys
import tkinter as tk
import tkinter.font as tkfont
try:
    import winsound
except Exception:
    winsound = None

# ================= 常量与数据 =================
MW, MH = 2400, 1900
VW, VH = 1000, 680
BW, BH = 1200, 680
RIVER_Y0, RIVER_Y1 = 292, 388
RIVER_BX0, RIVER_BX1 = 560, 730

LEGION_CAP = 200
VER = '4.02'
UPDATE_TOPIC = 'fhjs-update-k9m2x7'
UPDATE_MANIFEST_URL = 'https://ntfy.sh/' + UPDATE_TOPIC + '/json?poll=1&since=all'
UPDATE_SOURCES = [
    'https://cdn.jsdelivr.net/gh/aohu20/fenghuo-jiangshan@4.02/update.json',
    'https://raw.githubusercontent.com/aohu20/fenghuo-jiangshan/main/update.json',
    'https://ghproxy.net/https://raw.githubusercontent.com/aohu20/fenghuo-jiangshan/main/update.json',
    'https://gh-proxy.com/https://raw.githubusercontent.com/aohu20/fenghuo-jiangshan/main/update.json',
    'https://github.com/aohu20/fenghuo-jiangshan/releases/latest/download/update.json',
    'https://cdn.jsdelivr.net/gh/aohu20/fenghuo-jiangshan@main/update.json',
    UPDATE_MANIFEST_URL,
]
_upd_busy = [False]
_upd_phase = [0]
_upd_q = queue.Queue()
_upd_poll_job = [None]
TAU = math.pi * 2
SOLDIER_HP = 10.0

F_S = ('Microsoft YaHei', 9)
F_SB = ('Microsoft YaHei', 9, 'bold')
F_M = ('Microsoft YaHei', 10, 'bold')
F_B = ('Microsoft YaHei', 10, 'bold')
F_BIG = ('Microsoft YaHei', 16, 'bold')

TYPES = {
    'rifle':  {'name': '步枪班', 'short': '步', 'speed': 52, 'melee': 0.06, 'ranged': 0.16, 'rcd': 1.1, 'range': 260, 'radius': 24, 'soldiers': 36, 'gold': 60,  'mp': 20, 'dotr': 2.4, 'desc': '中距离主力，火力稳定'},
    'smg':    {'name': '冲锋枪班', 'short': '冲', 'speed': 58, 'melee': 0.07, 'ranged': 0.20, 'rcd': 0.8, 'range': 150, 'radius': 24, 'soldiers': 34, 'gold': 65,  'mp': 20, 'dotr': 2.4, 'desc': '近距火力凶猛，射程短'},
    'mg':     {'name': '机枪组', 'short': '机', 'speed': 34, 'melee': 0.05, 'ranged': 0.13, 'rcd': 0.9, 'range': 330, 'radius': 23, 'soldiers': 24, 'gold': 90,  'mp': 24, 'dotr': 2.8, 'desc': '远程持续压制，打散敌军火力'},
    'sniper': {'name': '狙击组', 'short': '狙', 'speed': 42, 'melee': 0.03, 'ranged': 0.55, 'rcd': 3.2, 'range': 430, 'radius': 21, 'soldiers': 12, 'gold': 90,  'mp': 16, 'dotr': 2.2, 'desc': '超远程精确点杀，射速慢'},
    'mortar': {'name': '炮组', 'short': '炮', 'speed': 28, 'melee': 0.02, 'ranged': 0.75, 'rcd': 3.8, 'range': 470, 'minr': 120, 'splash': 48, 'radius': 23, 'soldiers': 14, 'gold': 120, 'mp': 24, 'dotr': 2.9, 'desc': '曲射炮火，范围杀伤，近身脆弱'},
    'dao':    {'name': '大刀队', 'short': '刀', 'speed': 66, 'melee': 0.30, 'ranged': 0,    'rcd': 1.0, 'range': 0,   'radius': 24, 'soldiers': 40, 'gold': 55,  'mp': 20, 'dotr': 2.9, 'desc': '近战猛冲，贴身砍杀火器部队'},
    'rocket': {'name': '火箭炮班', 'short': '箭', 'speed': 30, 'melee': 0.02, 'ranged': 0.85, 'rcd': 5.0, 'range': 500, 'minr': 150, 'splash': 32, 'radius': 23, 'soldiers': 10, 'gold': 140, 'mp': 28, 'dotr': 2.6, 'desc': '远程三连装火箭齐射，覆盖落点周边（橙红弹道）'},
    'boat':   {'name': '水师炮艇', 'short': '舰', 'speed': 30, 'melee': 0.03, 'ranged': 0.80, 'rcd': 3.4, 'range': 520, 'minr': 140, 'splash': 56, 'radius': 26, 'soldiers': 18, 'gold': 130, 'mp': 26, 'dotr': 3.0, 'desc': '水师重炮，超远曲射；须先组建独立水师军团方可征募'},
    'warship': {'name': '铁甲战舰', 'short': '甲', 'speed': 26, 'melee': 0.04, 'ranged': 1.05, 'rcd': 3.8, 'range': 580, 'minr': 150, 'splash': 74, 'radius': 30, 'soldiers': 26, 'gold': 220, 'mp': 38, 'dotr': 3.4, 'desc': '海军主力铁甲舰：超远重炮、范围更大，血厚甲坚；须独立水师军团'},
}
TYPE_ORDER = ['rifle', 'smg', 'mg', 'sniper', 'mortar', 'dao', 'rocket']

EFF = {
    'rocket': {'rifle': 0.75, 'smg': 0.75, 'mg': 0.75, 'sniper': 0.85, 'mortar': 0.85, 'dao': 0.55, 'boat': 0.85, 'warship': 0.95, 'rocket': 0.9},
    'rifle':  {'rifle': 1.0, 'smg': 1.0, 'mg': 1.0, 'sniper': 1.2, 'mortar': 1.3, 'dao': 0.7, 'boat': 1.3, 'rocket': 1.3},
    'smg':    {'rifle': 1.0, 'smg': 1.0, 'mg': 1.0, 'sniper': 1.2, 'mortar': 1.3, 'dao': 0.85, 'boat': 1.3, 'rocket': 1.3},
    'mg':     {'rifle': 0.9, 'smg': 0.9, 'mg': 1.0, 'sniper': 1.1, 'mortar': 1.2, 'dao': 0.65, 'boat': 1.2, 'rocket': 1.2},
    'sniper': {'rifle': 0.8, 'smg': 0.8, 'mg': 0.8, 'sniper': 1.0, 'mortar': 1.1, 'dao': 0.6, 'boat': 1.1, 'rocket': 1.1},
    'mortar': {'rifle': 0.7, 'smg': 0.7, 'mg': 0.7, 'sniper': 0.8, 'mortar': 0.8, 'dao': 0.5, 'boat': 0.8, 'rocket': 0.8},
    'dao':    {'rifle': 1.4, 'smg': 1.4, 'mg': 1.5, 'sniper': 1.7, 'mortar': 1.7, 'dao': 1.0, 'boat': 1.5, 'rocket': 1.5},
    'boat':   {'rifle': 0.7, 'smg': 0.7, 'mg': 0.7, 'sniper': 0.8, 'mortar': 0.8, 'dao': 0.5, 'boat': 0.8, 'warship': 0.9, 'rocket': 0.8},
    'warship': {'rifle': 0.8, 'smg': 0.8, 'mg': 0.8, 'sniper': 0.9, 'mortar': 0.9, 'dao': 0.6, 'boat': 0.9, 'warship': 1.0, 'rocket': 0.9},
}
SHAPES = {
    'rifle':  [(-4.5, -2.8), (-2.0, -3.4), (0.5, -2.0), (11.0, -0.2), (11.0, 0.6), (0.5, 2.4), (-2.0, 3.4), (-4.5, 2.4)],
    'smg':    [(-4.2, -2.6), (-1.8, -3.4), (0.6, -2.2), (6.5, -1.2), (6.5, 1.4), (0.8, 2.2), (-1.8, 3.4), (-4.2, 2.6)],
    'mg':     [(-8.0, -2.4), (-5.0, -3.2), (1.0, -2.6), (2.0, -0.8), (12.0, -0.6), (12.0, 1.2), (2.0, 1.4), (0.0, 3.2), (-5.0, 3.0), (-8.0, 1.8)],
    'sniper': [(-6.0, -2.2), (-3.0, -2.8), (0.0, -1.6), (17.0, -0.9), (17.0, 0.6), (0.0, 0.8), (0.5, 2.2), (-3.0, 2.8), (-6.0, 1.8)],
    'mortar': [(-4.0, -2.8), (-1.5, -3.4), (1.5, -1.0), (8.5, -6.5), (10.5, -4.5), (4.5, 1.6), (2.5, 3.4), (-1.5, 3.2), (-4.0, 2.6)],
    'dao':    [(-4.5, -3.0), (-2.0, -3.4), (1.0, -1.8), (9.5, -7.5), (11.5, -5.5), (4.5, 0.6), (2.5, 3.0), (-2.0, 3.4), (-4.5, 2.8)],
    'boat':   [(-10.0, -2.5), (-7.0, -4.5), (5.0, -4.5), (10.0, -1.0), (11.0, 1.8), (-8.0, 1.8), (-11.0, -0.8)],
    'warship': [(-13.0, -3.2), (-9.0, -5.2), (7.0, -5.0), (13.0, -1.5), (14.0, 2.0), (-10.0, 2.4), (-14.0, -1.0)],
    'rocket': [(-8.5, -2.2), (-5.0, -3.2), (0.5, -3.2), (1.5, -6.4), (4.0, -6.4), (4.0, -3.0), (10.5, -2.2), (11.5, 0.0), (10.5, 2.2), (4.0, 2.8), (0.5, 2.8), (-5.0, 2.4), (-8.5, 1.6)],
}
RANGED_EFF = {'rifle': 1.0, 'smg': 1.0, 'mg': 1.0, 'sniper': 1.15, 'mortar': 1.0, 'dao': 0.85, 'boat': 1.0, 'warship': 1.1, 'rocket': 1.05}

TERRAIN = {
    'plain':  {'name': '平原', 'speed': 1,    'melee': 1,    'rngAdd': 0,  'rngDmg': 1,    'cavCharge': 1,    'desc': '一马平川，无特殊加成'},
    'forest': {'name': '密林', 'speed': 0.88, 'melee': 1,    'rngAdd': 40, 'rngDmg': 1.15, 'cavCharge': 0.75, 'desc': '行军减速；火器射程与威力提升；近战冲锋减弱'},
    'hill':   {'name': '丘陵', 'speed': 0.92, 'melee': 1.08, 'rngAdd': 0,  'rngDmg': 1,    'cavCharge': 1,    'desc': '行军略缓；全军近战伤害 +8%'},
    'river':  {'name': '渡口', 'speed': 1,    'melee': 1,    'rngAdd': 30, 'rngDmg': 1,    'cavCharge': 1,    'desc': '渡口：河面只能水师航行，陆军不可下水（可走石桥）；火器射程 +30'},
    'desert': {'name': '沙漠', 'speed': 0.90, 'melee': 1,    'rngAdd': 25, 'rngDmg': 1.05, 'cavCharge': 1,    'desc': '行军缓慢；风沙开阔，火器射程与威力略增'},
    'swamp':  {'name': '沼泽', 'speed': 0.78, 'melee': 0.92, 'rngAdd': 0,  'rngDmg': 1,    'cavCharge': 0.6,  'desc': '泥泞难行、近战与冲锋大幅削弱'},
    'snow':   {'name': '雪原', 'speed': 0.82, 'melee': 1,    'rngAdd': 0,  'rngDmg': 0.95, 'cavCharge': 0.9,  'desc': '行军缓慢；严寒降低火器威力'},
    'mountain': {'name': '山地', 'speed': 0.80, 'melee': 1.05, 'rngAdd': 25, 'rngDmg': 1.10, 'cavCharge': 0.7, 'desc': '居高临下：火器射程威力提升、近战略增，行军缓慢'},
    'sea':    {'name': '大海', 'speed': 1,    'melee': 1,    'rngAdd': 30, 'rngDmg': 1,    'cavCharge': 1,    'desc': '海战：双方均乘舰船作战；水师不可上岸'},
}
WEATHERS = {
    'sun':  {'key': 'sun',  'name': '晴', 'speed': 1,    'rngMul': 1,    'rngDmg': 1},
    'rain': {'key': 'rain', 'name': '雨', 'speed': 0.94, 'rngMul': 1,    'rngDmg': 0.78},
    'fog':  {'key': 'fog',  'name': '雾', 'speed': 0.96, 'rngMul': 0.68, 'rngDmg': 1},
    'snowf': {'key': 'snowf', 'name': '雪', 'speed': 0.86, 'rngMul': 0.88, 'rngDmg': 0.9},
    'storm': {'key': 'storm', 'name': '雷雨', 'speed': 0.90, 'rngMul': 0.9, 'rngDmg': 0.85},
    'wind':  {'key': 'wind',  'name': '大风', 'speed': 1.0,  'rngMul': 0.85, 'rngDmg': 0.9},
    'sand':  {'key': 'sand',  'name': '沙尘', 'speed': 0.92, 'rngMul': 0.62, 'rngDmg': 0.95},
    'night': {'key': 'night', 'name': '夜战', 'speed': 0.95, 'rngMul': 0.74, 'rngDmg': 0.92},
}
WEATHER_KEYS = ['sun', 'sun', 'sun', 'sun', 'sun', 'sun', 'rain', 'rain', 'fog', 'fog', 'snowf', 'snowf', 'storm', 'wind', 'sand', 'night', 'night']



def rebuild_random_map(seed):
    global CAP_P, CAP_E
    rnd = random.Random(int(seed))
    if N_CITY <= 10:
        cols, rows = 5, 2
    elif N_CITY <= 30:
        cols, rows = 5, 4
    else:
        cols, rows = 30, 24
    g1 = [[rnd.random() for _ in range(cols // 3 + 3)] for _ in range(rows // 3 + 3)]
    g2 = [[rnd.random() for _ in range(cols // 6 + 3)] for _ in range(rows // 6 + 3)]

    def nv(g, c, r, sc):
        fx = c / float(sc)
        fy = r / float(sc)
        x0 = max(0, min(len(g[0]) - 2, int(fx)))
        y0 = max(0, min(len(g) - 2, int(fy)))
        tx = fx - int(fx)
        ty = fy - int(fy)
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        a = g[y0][x0]
        b2 = g[y0][x0 + 1]
        c2 = g[y0 + 1][x0]
        d2 = g[y0 + 1][x0 + 1]
        return (a + (b2 - a) * tx) * (1 - ty) + (c2 + (d2 - c2) * tx) * ty

    score = {}
    for r in range(rows):
        for c in range(cols):
            score[(r, c)] = nv(g1, c, r, 3.0) * 0.6 + nv(g2, c, r, 6.0) * 0.4
    carve = set()
    nr = 0 if N_CITY <= 30 else rnd.randint(2, 4)
    for _k in range(nr):
        if rnd.random() < 0.5:
            x = rnd.uniform(0, cols - 1)
            y = 0.0
            dx = rnd.uniform(-0.9, 0.9)
            dy = 1.0
        else:
            x = 0.0
            y = rnd.uniform(0, rows - 1)
            dx = 1.0
            dy = rnd.uniform(-0.9, 0.9)
        wob = rnd.uniform(0.25, 0.7)
        for _st in range(cols + rows + 8):
            cc = int(round(x))
            rr = int(round(y))
            if 0 <= cc < cols and 0 <= rr < rows:
                if rnd.random() < 0.45:
                    carve.add((rr, cc))
            dx += rnd.uniform(-wob, wob) * 0.45
            dy += rnd.uniform(-wob, wob) * 0.45
            x += dx
            y += dy
            if x < -2 or x > cols + 1 or y < -2 or y > rows + 1:
                break
    import heapq
    start = None
    for rc in sorted(score.keys(), key=lambda q: score[q]):
        if rc not in carve:
            start = rc
            break
    land = set([start])
    hp = []
    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb = (start[0] + dr, start[1] + dc)
        if 0 <= nb[0] < rows and 0 <= nb[1] < cols and nb not in carve:
            heapq.heappush(hp, (score[nb] + rnd.uniform(0, 0.05), nb))
    while hp and len(land) < N_CITY:
        _sc, rc = heapq.heappop(hp)
        if rc in land:
            continue
        land.add(rc)
        for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb = (rc[0] + dr, rc[1] + dc)
            if 0 <= nb[0] < rows and 0 <= nb[1] < cols and nb not in land and nb not in carve:
                heapq.heappush(hp, (score[nb] + rnd.uniform(0, 0.05), nb))
    if len(land) < N_CITY:
        for rc in sorted(score.keys(), key=lambda q: score[q]):
            if len(land) >= N_CITY:
                break
            land.add(rc)
    slot2id = {}
    id2slot = []
    for r in range(rows):
        for c in range(cols):
            if (r, c) in land:
                slot2id[(r, c)] = len(id2slot)
                id2slot.append((r, c))
    xr = random.Random(int(seed) * 7 + 3)
    newc = []
    for i, (r, c) in enumerate(id2slot):
        x = 110.0 + (c + 0.5) * (MW - 220.0) / cols + xr.uniform(-34, 34)
        y = 96.0 + (r + 0.5) * (MH - 192.0) / rows + xr.uniform(-34, 34)
        newc.append({'id': i, 'name': CITY_NAMES[i], 'x': round(x, 1), 'y': round(y, 1), 'owner': 'N',
                     'terrain': 'plain', 'island': -1, 'yield': xr.choice([1, 2, 2, 2, 3, 3, 4])})
    LAND_EDGES[:] = []
    SEA_EDGES[:] = []
    EDGE_SEA.clear()
    EDGES[:] = []
    seen = set()

    def add(a, b2):
        if a == b2 or a is None or b2 is None or a < 0 or b2 < 0:
            return
        k = (min(a, b2), max(a, b2))
        if k in seen:
            return
        seen.add(k)
        LAND_EDGES.append(k)

    for (r, c), a in slot2id.items():
        for dr, dc in ((0, 1), (1, 0)):
            bb = slot2id.get((r + dr, c + dc))
            if bb is not None:
                add(a, bb)
    for (r, c), a in slot2id.items():
        for dr, dc in ((1, 1), (1, -1)):
            bb = slot2id.get((r + dr, c + dc))
            if bb is not None and xr.random() < 0.42:
                add(a, bb)
        bb = slot2id.get((r, c + 2))
        if bb is not None and xr.random() < 0.12:
            add(a, bb)
        bb = slot2id.get((r + 2, c))
        if bb is not None and xr.random() < 0.12:
            add(a, bb)
    waters = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in land]
    coastal = []
    for (r, c), a in slot2id.items():
        hit = False
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if (r + dr, c + dc) in waters or r + dr < 0 or r + dr >= rows or c + dc < 0 or c + dc >= cols:
                    hit = True
        if hit:
            coastal.append((r, c, a))
    pairs = []
    for i in range(len(coastal)):
        r1, c1, a = coastal[i]
        for j in range(i + 1, len(coastal)):
            r2, c2, b2 = coastal[j]
            d = max(abs(r1 - r2), abs(c1 - c2))
            _md = (6 if G.get('mode') == 'sea' else 4)
            if 2 <= d <= _md and (min(a, b2), max(a, b2)) not in seen:
                pairs.append((d, a, b2))
    pairs.sort(key=lambda q: q[0])
    used = set()
    _lim = (72 if G.get('mode') == 'sea' else 36)
    for d, a, b2 in pairs:
        if len(SEA_EDGES) >= _lim:
            break
        if a in used and b2 in used:
            continue
        k = (min(a, b2), max(a, b2))
        if k in seen:
            continue
        seen.add(k)
        SEA_EDGES.append(k)
        EDGE_SEA.add(k)
        used.add(a)
        used.add(b2)
    if len(SEA_EDGES) < 4:
        for i in range(min(6, len(coastal) - 1)):
            a = coastal[i][2]
            b2 = coastal[-1 - i][2]
            if a != b2 and (min(a, b2), max(a, b2)) not in seen:
                k = (min(a, b2), max(a, b2))
                seen.add(k)
                SEA_EDGES.append(k)
                EDGE_SEA.add(k)
    EDGES[:] = LAND_EDGES + SEA_EDGES
    ADJ[:] = [[] for _ in range(N_CITY)]
    for a, b2 in EDGES:
        ADJ[a].append(b2)
        ADJ[b2].append(a)
    PORT_CITIES.clear()
    for a, b2 in SEA_EDGES:
        PORT_CITIES.add(a)
        PORT_CITIES.add(b2)
    CITIES[:] = newc
    for c in CITIES:
        c['port'] = c['id'] in PORT_CITIES
    ISLAND_CELLS[:] = []
    ISLAND_OF.clear()
    TERRITORY[:] = _build_territory()
    return slot2id, land

GENERALS = {
    'peng': {'name': '彭勇', 'title': '猛将', 'skill': 'charge',  'skName': '冲锋号',   'skDesc': '8秒内全军近战 +35%、移速 +15%', 'cd': 22},
    'shi':  {'name': '石坚', 'title': '守将', 'skill': 'hold',    'skName': '固守令',   'skDesc': '8秒内全军受伤 -40%、士气持续回升', 'cd': 22},
    'chen': {'name': '陈策', 'title': '参谋', 'skill': 'barrage', 'skName': '炮火覆盖', 'skDesc': '指定大范围随机落下超小炮弹（至少30发，每发20%伤害）', 'cd': 26},
    'lin':   {'name': '林岚', 'title': '游猎', 'skill': 'snipe',   'skName': '斩首令',   'skDesc': '8秒内全军火器射程 +25%、火器伤害 +25%', 'cd': 24},
    'shen':  {'name': '沈墨', 'title': '军医', 'skill': 'heal',    'skName': '战地急救', 'skDesc': '8秒内全军持续恢复伤兵（每秒回血 1 点/人，不能复活阵亡士兵）', 'cd': 24},
}
GENERAL_IDS = ['peng', 'shi', 'chen', 'lin', 'shen']

POLICIES = [
    {'id': 'tuntian',  'name': '补给令', 'desc': '每回合兵源 +5',           'apply': lambda b: b.update(mpTurn=b['mpTurn'] + 5)},
    {'id': 'zhubi',    'name': '军费令', 'desc': '各城金币收入 +20%',       'apply': lambda b: b.update(goldPct=b['goldPct'] + 0.2)},
    {'id': 'qiangjun', 'name': '强军令', 'desc': '我军近战伤害 +12%',       'apply': lambda b: b.update(atk=b['atk'] + 0.12)},
    {'id': 'tiebi',    'name': '工事令', 'desc': '我军所受伤害 -12%',       'apply': lambda b: b.update(def_=b['def_'] + 0.12)},
    {'id': 'gongshu',  'name': '兵工令', 'desc': '火器射程 +35、伤害 +15%', 'apply': lambda b: b.update(rangedRange=b['rangedRange'] + 35, rangedDmg=b['rangedDmg'] + 0.15)},
    {'id': 'jifeng',   'name': '疾风令', 'desc': '我军移动速度 +10%',       'apply': lambda b: b.update(speed=b['speed'] + 0.1)},
    {'id': 'guhuo',    'name': '宣传令', 'desc': '击鼓激励次数 +2',         'apply': lambda b: b.update(drum=b['drum'] + 2)},
    {'id': 'junjun',   'name': '统筹令', 'desc': '每回合金币 +20，兵源 +4', 'apply': lambda b: b.update(goldTurn=b['goldTurn'] + 20, mpTurn=b['mpTurn'] + 4)},
    {'id': 'yeban',    'name': '夜战令', 'desc': '我军火器射程 +25、所受伤害 -8%', 'apply': lambda b: b.update(rangedRange=b['rangedRange'] + 25, def_=b['def_'] + 0.08)},
    {'id': 'juntun',   'name': '军屯令', 'desc': '每回合金币 +15、兵源 +8', 'apply': lambda b: b.update(goldTurn=b['goldTurn'] + 15, mpTurn=b['mpTurn'] + 8)},
    {'id': 'jungong',  'name': '军工令', 'desc': '我军火器伤害 +8%，每回合金币 +12', 'apply': lambda b: b.update(rangedDmg=b['rangedDmg'] + 0.08, goldTurn=b['goldTurn'] + 12)},
    {'id': 'qixi',     'name': '奇袭令', 'desc': '我军近战伤害 +8%、移动速度 +6%', 'apply': lambda b: b.update(atk=b['atk'] + 0.08, speed=b['speed'] + 0.06)},
    {'id': 'kongfang', 'name': '防空令', 'desc': '我军火器射程 +18、所受伤害 -6%', 'apply': lambda b: b.update(rangedRange=b['rangedRange'] + 18, def_=b['def_'] + 0.06)},
]

GRID_C = 25
GRID_R = 21
SEA_ROWS = (10, 11)
ISLAND_CELLS = [
    [(10, 2), (10, 3), (10, 4), (10, 5), (11, 2), (11, 3), (11, 4)],
    [(10, 8), (10, 9), (10, 10), (11, 8), (11, 9), (11, 10)],
    [(10, 14), (10, 15), (10, 16), (11, 14), (11, 15), (11, 16)],
    [(10, 20), (10, 21), (10, 22), (11, 20), (11, 21), (11, 22)],
]
ISLAND_NAMES = ['东洲', '瀛洲', '蓬莱', '方丈']
ISLAND_OF = {}
for _ii, _cs in enumerate(ISLAND_CELLS):
    for _rc in _cs:
        ISLAND_OF[_rc] = _ii
SEA_CELLS = set((_r, _c) for _r in SEA_ROWS for _c in range(GRID_C) if (_r, _c) not in ISLAND_OF)
COL_STEP = 188.0
ROW_STEP = 188.0
SEA_Y0 = 100 + SEA_ROWS[0] * ROW_STEP - 92
SEA_Y1 = 100 + SEA_ROWS[1] * ROW_STEP + 92
SLOT2ID = {}
ID2SLOT = []
for _r in range(GRID_R):
    for _c in range(GRID_C):
        if (_r, _c) in SEA_CELLS:
            continue
        SLOT2ID[(_r, _c)] = len(ID2SLOT)
        ID2SLOT.append((_r, _c))
N_CITY = len(ID2SLOT)


def _landmass(rc):
    if rc in ISLAND_OF:
        return 'I%d' % ISLAND_OF[rc]
    return 'S' if rc[0] > SEA_ROWS[1] else 'N'


_CN_A = ['长', '平', '安', '定', '宁', '兴', '武', '文', '永', '康', '泰', '昌', '盛', '隆', '清', '河',
         '山', '江', '石', '金', '玉', '龙', '虎', '凤', '云', '风', '雷', '星', '月', '阳', '青', '白',
         '赤', '玄', '苍', '松', '柳', '梅', '兰', '竹', '菊', '桐', '枫', '沙', '海', '临', '高', '广',
         '大', '东', '西', '南', '北', '中', '新', '古', '明', '华', '京', '洛', '汴', '淮', '汉', '湘',
         '楚', '吴', '越', '齐', '鲁', '赵', '魏', '韩', '秦', '燕', '蜀']
_CN_B = ['州', '城', '关', '堡', '镇', '寨', '渡', '口', '原', '岭', '川', '安', '宁', '平', '阳', '陵',
         '津', '台', '屯', '营', '庄', '店', '坳', '坪', '洲']
CITY_NAMES = []
_seen_nm = set()
for _a in _CN_A:
    for _b in _CN_B:
        _n = _a + _b
        if _n not in _seen_nm:
            _seen_nm.add(_n)
            CITY_NAMES.append(_n)
        if len(CITY_NAMES) >= N_CITY:
            break
    if len(CITY_NAMES) >= N_CITY:
        break
CAP_RC = {'P': (13, 2), 'E': (2, 22), 'A': (2, 2), 'B': (2, 12), 'C': (17, 22), 'D': (17, 7), 'F': (10, 15)}
CAP_P = SLOT2ID[CAP_RC['P']]
CAP_E = SLOT2ID[CAP_RC['E']]
CITY_NAMES[CAP_P] = '上党'
CITY_NAMES[CAP_E] = '临淄'

FACTION_ORDER = ['E', 'A', 'B', 'C', 'D', 'F']
FACTIONS = {
    'P': {'name': '我军',   'fill': '#20497f', 'line': '#4a86e8', 'node': '#5b9bff', 'dark': '#2c5aa8'},
    'E': {'name': '赤旗军', 'fill': '#7a2620', 'line': '#e0574a', 'node': '#ff6a5a', 'dark': '#8f2a1f'},
    'A': {'name': '苍狼部', 'fill': '#6e5318', 'line': '#e0b23c', 'node': '#f0c050', 'dark': '#7a5a18'},
    'B': {'name': '青锋盟', 'fill': '#164f46', 'line': '#36c0a6', 'node': '#4fd8be', 'dark': '#1a5f54'},
    'C': {'name': '紫云会', 'fill': '#43286e', 'line': '#a877e8', 'node': '#b98cf0', 'dark': '#52328a'},
    'D': {'name': '白羽军', 'fill': '#5c2a4e', 'line': '#e26aa8', 'node': '#f07ab8', 'dark': '#70345e'},
    'F': {'name': '褐衣军', 'fill': '#553420', 'line': '#d08a4e', 'node': '#e09a5e', 'dark': '#6a4228'},
    'N': {'name': '中立',   'fill': '#35463a', 'line': '#4a5a4e', 'node': '#aab2bd', 'dark': '#4b5563'},
}
AI_CAPS = {}
for _fid in FACTION_ORDER:
    AI_CAPS[_fid] = SLOT2ID[CAP_RC[_fid]]


_CITY_GAP = 86.0
_WARP_PULL = []
_wr = random.Random(77)
for _k in range(12):
    _wcx = _wr.uniform(260, MW - 260)
    _wcy = _wr.choice([_wr.uniform(260, 1400), _wr.uniform(2720, 3820)])
    _WARP_PULL.append((_wcx, _wcy, _wr.uniform(230, 400), _wr.uniform(0.46, 0.72)))
for _k in range(6):
    _wcx = _wr.uniform(300, MW - 300)
    _wcy = _wr.choice([_wr.uniform(300, 1350), _wr.uniform(2780, 3780)])
    _WARP_PULL.append((_wcx, _wcy, _wr.uniform(320, 520), -_wr.uniform(0.42, 0.62)))


def _uneven_xy(rc, x0, y0):
    rnd = random.Random(1000 + rc[0] * 31 + rc[1] * 7)
    w = 0.16 if rc in ISLAND_OF else 1.0
    dx = 62.0 * math.sin(y0 / 250.0 + rc[0] * 0.43) + 44.0 * math.sin((x0 + y0) / 180.0 + rc[1] * 0.31)
    dy = 54.0 * math.sin(x0 / 290.0 + rc[1] * 0.39) + 38.0 * math.sin((x0 - y0) / 205.0 + rc[0] * 0.27)
    x = x0 + (dx + rnd.uniform(-16, 16)) * w
    y = y0 + (dy + rnd.uniform(-14, 14)) * w
    for cx, cy, rad, stg in _WARP_PULL:
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        ww = stg * math.exp(-d2 / (2.0 * rad * rad)) * w
        x += (cx - x) * ww
        y += (cy - y) * ww
    return x, y


def _fix_city_xy(c):
    if c.get('island', -1) >= 0:
        c['x'] = max(40, min(MW - 40, c['x']))
        c['y'] = max(SEA_Y0 + 26, min(SEA_Y1 - 26, c['y']))
    else:
        c['x'] = max(72, min(MW - 72, c['x']))
        if c['y'] < MH / 2.0:
            c['y'] = max(64, min(SEA_Y0 - 34, c['y']))
        else:
            c['y'] = max(SEA_Y1 + 34, min(MH - 64, c['y']))


def _relax_cities(cities):
    n = len(cities)
    gap = _CITY_GAP
    cs2 = gap * gap
    for _it in range(40):
        bk = {}
        for i in range(n):
            c = cities[i]
            k = (int(c['x'] // gap), int(c['y'] // gap))
            if k in bk:
                bk[k].append(i)
            else:
                bk[k] = [i]
        moved = 0
        for i in range(n):
            a = cities[i]
            ax = a['x']
            ay = a['y']
            gx = int(ax // gap)
            gy = int(ay // gap)
            ox = 0.0
            oy = 0.0
            for ix in (gx - 1, gx, gx + 1):
                for iy in (gy - 1, gy, gy + 1):
                    for j in bk.get((ix, iy), ()):
                        if j == i:
                            continue
                        b = cities[j]
                        dx = ax - b['x']
                        dy = ay - b['y']
                        d2 = dx * dx + dy * dy
                        if d2 < cs2:
                            d = math.sqrt(d2) if d2 > 0.0001 else 0.01
                            push = (gap - d) * 0.3
                            ox += dx / d * push
                            oy += dy / d * push
            if abs(ox) > 0.08 or abs(oy) > 0.08:
                a['x'] = ax + ox
                a['y'] = ay + oy
                _fix_city_xy(a)
                moved += 1
        if not moved:
            break

def _build_world():
    rnd = random.Random(11)
    cities = []
    for i, rc in enumerate(ID2SLOT):
        r, c = rc
        bob = 46 if (r % 2) else 0
        ux, uy = _uneven_xy(rc, 120 + bob + c * COL_STEP, 100 + r * ROW_STEP)
        cities.append({'id': i, 'name': CITY_NAMES[i],
                       'x': round(ux + rnd.uniform(-5, 5), 1),
                       'y': round(uy + rnd.uniform(-5, 5), 1),
                       'owner': 'N',
                       'terrain': 'plain',
                       'island': ISLAND_OF.get(rc, -1),
                       'yield': rnd.choice([1, 2, 2, 2, 3, 3, 4])})
    for _c in cities:
        _fix_city_xy(_c)
    _relax_cities(cities)
    for _c in cities:
        _fix_city_xy(_c)
        _c['x'] = round(_c['x'], 1)
        _c['y'] = round(_c['y'], 1)
    cities[CAP_P]['owner'] = 'P'
    cities[CAP_P]['capital'] = 'P'
    cities[CAP_P]['yield'] = 3
    cities[CAP_P]['terrain'] = 'plain'
    for fid in FACTION_ORDER:
        cap = AI_CAPS[fid]
        cities[cap]['owner'] = fid
        cities[cap]['capital'] = fid
        cities[cap]['yield'] = 4
        cities[cap]['terrain'] = 'plain'
        cap_rc = ID2SLOT[cap]
        got = 0
        for dr, dc in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 2), (2, 0)):
            rc2 = (cap_rc[0] + dr, cap_rc[1] + dc)
            if rc2 in SLOT2ID and _landmass(rc2) == _landmass(cap_rc):
                j = SLOT2ID[rc2]
                if cities[j]['owner'] == 'N':
                    cities[j]['owner'] = fid
                    cities[j]['yield'] = max(2, cities[j]['yield'])
                    got += 1
                    if got >= 2:
                        break
    return cities


CITIES = _build_world()


def _build_edges():
    land = []
    seen = set()

    def add(a, b):
        if a == b or a < 0 or b < 0 or a >= N_CITY or b >= N_CITY:
            return
        k = (min(a, b), max(a, b))
        if k in seen:
            return
        seen.add(k)
        land.append(k)

    def try_add(s1, s2):
        a = SLOT2ID.get(s1)
        b = SLOT2ID.get(s2)
        if a is None or b is None or a == b:
            return
        if _landmass(s1) != _landmass(s2):
            return
        add(a, b)

    for r in range(GRID_R):
        for c in range(GRID_C):
            if (r, c) not in SLOT2ID:
                continue
            if c < GRID_C - 1:
                try_add((r, c), (r, c + 1))
            if r < GRID_R - 1:
                try_add((r, c), (r + 1, c))
    xr = random.Random(23)
    for r in range(GRID_R - 1):
        for c in range(GRID_C - 1):
            if xr.random() < 0.46:
                try_add((r, c), (r + 1, c + 1))
            if xr.random() < 0.40:
                try_add((r, c + 1), (r + 1, c))
    for r in range(GRID_R - 1):
        for c in range(GRID_C):
            if c < GRID_C - 2 and xr.random() < 0.10:
                try_add((r, c), (r, c + 2))
    for r in range(GRID_R - 2):
        for c in range(GRID_C):
            if xr.random() < 0.12:
                try_add((r, c), (r + 2, c))
            if c < GRID_C - 1 and xr.random() < 0.08:
                try_add((r, c), (r + 2, c + 1))
            if c > 0 and xr.random() < 0.07:
                try_add((r, c), (r + 2, c - 1))
    sea = []
    sseen = set()

    def add_sea(s1, s2):
        a = SLOT2ID.get(s1)
        b = SLOT2ID.get(s2)
        if a is None or b is None or a == b:
            return
        k = (min(a, b), max(a, b))
        if k in seen or k in sseen:
            return
        sseen.add(k)
        sea.append(k)

    for rc in sorted(ISLAND_OF):
        r, c = rc
        if r == SEA_ROWS[0]:
            add_sea(rc, (r - 1, c))
        else:
            add_sea(rc, (r + 1, c))
    for c in (0, 6, 12, 18, 24):
        add_sea((SEA_ROWS[0] - 1, c), (SEA_ROWS[1] + 1, c))
    return land, sea


LAND_EDGES, SEA_EDGES = _build_edges()
EDGES = LAND_EDGES + SEA_EDGES
EDGE_SEA = set(SEA_EDGES)
ADJ = [[] for _ in range(N_CITY)]
for _e in EDGES:
    ADJ[_e[0]].append(_e[1])
    ADJ[_e[1]].append(_e[0])
PORT_CITIES = set()
for _e in SEA_EDGES:
    PORT_CITIES.add(_e[0])
    PORT_CITIES.add(_e[1])
for _c in CITIES:
    _c['port'] = _c['id'] in PORT_CITIES
    if _c['island'] >= 0:
        _c['terrain'] = 'plain'


N_CITY = 20


def is_sea_edge(a, b):
    if a > b:
        a, b = b, a
    return (a, b) in EDGE_SEA


def can_cross(a, b, leg):
    if leg and leg.get('navy'):
        return is_sea_edge(a, b)
    return not is_sea_edge(a, b)


def _geo_clear(x, y):
    return min(math.hypot(c['x'] - x, c['y'] - y) for c in CITIES)


def _blob(cx, cy, rx, ry, n, rnd, jit=0.24):
    pts = []
    a0 = rnd.uniform(0, 6.28)
    for k in range(n):
        a = a0 + 6.2831853 * k / n
        m = 1.0 + rnd.uniform(-jit, jit)
        pts.append((cx + math.cos(a) * rx * m, cy + math.sin(a) * ry * m))
    return pts


def _build_geo(seed=31):
    rnd = random.Random(seed)
    _ng = [[rnd.random() for _ in range(24)] for _ in range(24)]

    def _nv(x, y, size):
        fx = x / float(size)
        fy = y / float(size)
        x0 = max(0, min(21, int(fx)))
        y0 = max(0, min(21, int(fy)))
        tx = fx - int(fx)
        ty = fy - int(fy)
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        a = _ng[y0][x0]
        b2 = _ng[y0][x0 + 1]
        c2 = _ng[y0 + 1][x0]
        d2 = _ng[y0 + 1][x0 + 1]
        return (a + (b2 - a) * tx) * (1 - ty) + (c2 + (d2 - c2) * tx) * ty
    geo = {'land': [], 'lakes': [], 'forests': [], 'hills': [], 'deserts': [], 'mounts': [], 'rivers': [], 'islands': []}
    nx, ny = 20, 12
    top = [(70 + k * (MW - 140.0) / nx, 40 + rnd.uniform(-16, 14)) for k in range(nx + 1)]
    right = [(MW - 44 + rnd.uniform(-10, 12), 54 + k * (MH - 108.0) / ny) for k in range(ny + 1)]
    bottom = [(MW - 70 - k * (MW - 140.0) / nx, MH - 46 + rnd.uniform(-12, 16)) for k in range(nx + 1)]
    left = [(40 + rnd.uniform(-12, 16), MH - 54 - k * (MH - 108.0) / ny) for k in range(ny + 1)]
    geo['land'] = [(MW - 52, 16), (MW - 46, 34)] + right + [(MW - 50, MH - 14), (MW - 66, MH - 6)] + bottom + \
        [(30, MH - 10), (14, MH - 30)] + left + [(14, 34), (24, 16)] + top
    for ix, iy, ir in ((30, 52, 14), (MW - 32, MH - 44, 11), (MW - 30, 46, 9), (26, MH - 38, 8)):
        geo['islands'].append(_blob(ix, iy, ir * 1.6, ir, 7, rnd, 0.3))
    cells = []
    for r in range(1, GRID_R):
        for c in range(1, GRID_C):
            x = 120 + 23 + (c - 0.5) * COL_STEP
            y = 100 + (r - 0.5) * ROW_STEP
            if SEA_Y0 - 50 < y < SEA_Y1 + 50:
                continue
            cells.append((x, y, _geo_clear(x, y)))
    rnd.shuffle(cells)
    for x, y, cl in cells:
        nz = _nv(x, y, 1900.0) * 0.6 + _nv(x, y, 640.0) * 0.4
        t = (nz + rnd.uniform(-0.22, 0.22)) % 1.0
        if t < 0.14 and cl > 78 and len(geo['deserts']) < 16:
            geo['deserts'].append({'pts': _blob(x, y, rnd.uniform(62, 104), rnd.uniform(46, 78), 10, rnd, 0.22), 'x': x, 'y': y})
        elif t < 0.34 and cl > 74 and len(geo['lakes']) < 34:
            geo['lakes'].append({'pts': _blob(x, y, rnd.uniform(42, 72), rnd.uniform(32, 54), 9, rnd, 0.2), 'x': x, 'y': y})
        elif t < 0.56 and cl > 58 and len(geo['mounts']) < 30:
            peaks = []
            n = rnd.randint(3, 5)
            for k in range(n):
                px = x + (k - (n - 1) / 2.0) * rnd.uniform(30, 38)
                py = y + rnd.choice([-14, 0, 14, 0])
                pk = rnd.uniform(26, 40)
                peaks.append((px, py, pk))
            geo['mounts'].append({'peaks': peaks, 'x': x, 'y': y})
        elif t < 0.76 and cl > 46 and len(geo['hills']) < 50:
            geo['hills'].append({'pts': _blob(x, y, rnd.uniform(50, 74), rnd.uniform(30, 44), 8, rnd, 0.2), 'x': x, 'y': y})
        elif cl > 40 and len(geo['forests']) < 84:
            blobs = []
            for k in range(rnd.randint(5, 9)):
                bx = x + rnd.uniform(-54, 54)
                by = y + rnd.uniform(-38, 38)
                blobs.append((bx, by, rnd.uniform(14, 28)))
            geo['forests'].append({'blobs': blobs, 'x': x, 'y': y})
    for k in range(14):
        pts = []
        x = rnd.uniform(260, MW - 260)
        y = rnd.uniform(110, 240)
        for s in range(90):
            pts.append((x + rnd.uniform(-26, 26), y))
            x += rnd.uniform(-58, 58)
            y += rnd.uniform(56, 78)
            if y > MH - 110:
                break
        geo['rivers'].append(pts)
    for c in CITIES:
        if c.get('capital'):
            continue
        near = False
        for f in geo['forests']:
            for bx, by, br in f['blobs']:
                if math.hypot(c['x'] - bx, c['y'] - by) < br + 14:
                    c['terrain'] = 'forest'
                    near = True
                    break
            if near:
                break
        if near:
            continue
        for h in geo['hills']:
            if math.hypot(c['x'] - h['x'], c['y'] - h['y']) < 52:
                c['terrain'] = 'hill'
                near = True
                break
        if near:
            continue
        for lk in geo['lakes']:
            if math.hypot(c['x'] - lk['x'], c['y'] - lk['y']) < 78:
                c['terrain'] = 'river'
                near = True
                break
        if near:
            continue
        for rv in geo['rivers']:
            for px, py in rv:
                if math.hypot(c['x'] - px, c['y'] - py) < 52:
                    c['terrain'] = 'river'
                    near = True
                    break
            if near:
                break
    return geo


GEO = _build_geo()


def _clip_poly(poly, ax, ay, nx, ny):
    out = []
    m = len(poly)
    for i in range(m):
        p = poly[i]
        q = poly[(i + 1) % m]
        dp = (p[0] - ax) * nx + (p[1] - ay) * ny
        dq = (q[0] - ax) * nx + (q[1] - ay) * ny
        if dp <= 0:
            out.append(p)
        if (dp < 0 and dq > 0) or (dp > 0 and dq < 0):
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _build_territory():
    bx0, by0, bx1, by1 = 84.0, 76.0, MW - 84.0, MH - 78.0
    rad = 700.0
    cells = []
    for c in CITIES:
        cx, cy = c['x'], c['y']
        poly = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
        for d in CITIES:
            if d['id'] == c['id']:
                continue
            dx = d['x'] - cx
            if dx > rad or dx < -rad:
                continue
            dy = d['y'] - cy
            if dy > rad or dy < -rad:
                continue
            poly = _clip_poly(poly, (cx + d['x']) / 2.0, (cy + d['y']) / 2.0, dx, dy)
        cells.append(poly)
    return cells


TERRITORY = _build_territory()


def owners_of(fid):
    return [c for c in G['cities'] if c['owner'] == fid]


def ai_cities():
    n = 0
    for fid in FACTION_ORDER:
        n += count_owner(fid)
    return n

ZERO_BONUS = {'mpTurn': 0, 'goldPct': 0, 'atk': 0, 'def_': 0, 'rangedDmg': 0, 'rangedRange': 0, 'speed': 0, 'drum': 0, 'goldTurn': 0}

# ================= 运行时状态 =================
G = {
    'phase': 'map', 'turn': 1, 'gold': 0, 'mp': 0, 'cities': [],
    'player': {'armies': []}, 'sel_legion': 0, 'legion_seq': 1, 'info_city': CAP_P,
    'ai_left': [],
    'factions': {},
    'bonus': dict(ZERO_BONUS), 'policies': [], 'up': {}, 'general': 'peng',
    'pending_end': False, 'log': [], 'over': None, 'battle': None, 'events': [],
    'auto_battle': False, 'auto_map': False, 'season': 'S3 二十战区争霸',
}
UI = {}
_battle_seq = [0]
_modal_cb = [None]


# ================= 基础工具 =================
def clamp(v, a, b):
    return a if v < a else (b if v > b else v)


def ang_norm(a):
    while a > math.pi:
        a -= TAU
    while a < -math.pi:
        a += TAU
    return a


def mk_unit(t, n):
    return {'type': t, 'n': n, 'max': n}


def make_squad(t):
    return mk_unit(t, TYPES[t]['soldiers'])


def add_log(msg):
    G['log'].append(msg)
    if len(G['log']) > 5:
        G['log'].pop(0)


def count_owner(o):
    return sum(1 for c in G['cities'] if c['owner'] == o)


def adj(a, b):
    return any((e[0] == a and e[1] == b) or (e[1] == a and e[0] == b) for e in EDGES)


def default_garrison(owner, city):
    if owner == 'N':
        g = [mk_unit('rifle', 24), mk_unit('dao', 26)]
        if city and city['yield'] >= 4:
            g.append(mk_unit('mg', 18))
        return g
    g = [mk_unit('rifle', 30), mk_unit('mg', 16)]
    if city and city.get('capital') == owner:
        g.append(mk_unit('dao', 30))
    uu = G['up'].get(city['id'], {}) if city else {}
    w = uu.get('wall', 0)
    if w >= 1:
        g.append(mk_unit('dao', 26))
    if w >= 2:
        g.append(mk_unit('mortar', 12))
    bk = uu.get('barracks', 0)
    if bk >= 1:
        g.append(mk_unit('rifle', 20))
    if bk >= 2:
        g.append(mk_unit('smg', 18))
    if owner != 'P':
        k = DIFFS.get(G.get('diff', 'normal'), DIFFS['normal'])['gar']
        if abs(k - 1.0) > 0.01:
            for q in g:
                q['n'] = max(1, int(round(q['n'] * k)))
    return g


GAR_CAP = 150


def gar_people(c):
    return sum(int(q['n']) for q in c['garrison'])


def gar_target_map(c, owner=None):
    o = owner or c['owner']
    agg = {}
    for q in default_garrison(o, c):
        agg[q['type']] = agg.get(q['type'], 0) + int(q['n'])
    return agg


def gar_missing(c):
    o = c['owner']
    if o == 'N':
        return {}
    tgt = gar_target_map(c, o)
    cur = {}
    for q in c['garrison']:
        cur[q['type']] = cur.get(q['type'], 0) + int(q['n'])
    remain = max(0, GAR_CAP - gar_people(c))
    out = {}
    for tt in tgt:
        miss = min(tgt[tt] - cur.get(tt, 0), remain)
        if miss > 0:
            out[tt] = miss
            remain -= miss
    return out


def gar_need_cost(c):
    g = 0
    m = 0
    for tt, miss in gar_missing(c).items():
        T = TYPES[tt]
        g += int(round(T['gold'] * miss / float(T['soldiers']) * 0.9))
        m += int(round(T['mp'] * miss / float(T['soldiers'])))
    return g, m


def gar_add_people(c, tt, n):
    for q in c['garrison']:
        if q['type'] == tt and q['n'] > 0:
            q['n'] += n
            q['max'] = max(q.get('max', q['n']), q['n'])
            return
    c['garrison'].append(mk_unit(tt, n))


def gar_resupply(c, free=False, budget=None, max_add=None):
    if c['owner'] == 'N':
        return 0
    miss = gar_missing(c)
    added = 0
    for tt in sorted(miss.keys(), key=lambda t: -TYPES[t]['range']):
        n = miss[tt]
        if max_add is not None:
            n = min(n, max_add - added)
        if n <= 0:
            break
        if not free:
            T = TYPES[tt]
            ug = T['gold'] / float(T['soldiers']) * 0.9
            um = T['mp'] / float(T['soldiers'])
            can_g = int(G['gold'] // ug) if ug > 0 else n
            can_m = int(G['mp'] // um) if um > 0 else n
            n = min(n, can_g, can_m, int(budget) if budget is not None else n)
            if n <= 0:
                continue
            G['gold'] -= int(round(ug * n))
            G['mp'] -= int(round(um * n))
        gar_add_people(c, tt, n)
        added += n
    return added


def resupply_city_btn(cid):
    c = G['cities'][cid]
    if c['owner'] != 'P' or G['over']:
        return
    n = gar_resupply(c, free=False)
    if n > 0:
        add_log(c['name'] + '补充守军 %d 人（守军共%d/%d人）。' % (n, gar_people(c), GAR_CAP))
        play_snd('click')
    else:
        add_log(c['name'] + '守军已满编或资源不足。')
    refresh_ui()


def city_gold(c):
    m = G['up'][c['id']]['market']
    dp = G['up'][c['id']].get('depot', 0)
    dv = G['up'][c['id']].get('dev', 0)
    return int(round((c['yield'] * 10 + dv * 8) * (1 + 0.5 * m) * (1 + 0.15 * dp)))


TAX_CFG = {'low': {'name': '轻税', 'gold': 0.85, 'mp': 1.25},
           'normal': {'name': '常税', 'gold': 1.0, 'mp': 1.0},
           'high': {'name': '重税', 'gold': 1.25, 'mp': 0.8}}
TAX_KEYS = ['low', 'normal', 'high']


def cycle_tax():
    if G.get('phase') != 'map':
        return
    i = TAX_KEYS.index(G.get('tax', 'normal'))
    G['tax'] = TAX_KEYS[(i + 1) % 3]
    add_log('税率调整为「%s」：金币×%.2f，兵源增长×%.2f。' % (TAX_CFG[G['tax']]['name'], TAX_CFG[G['tax']]['gold'], TAX_CFG[G['tax']]['mp']))
    refresh_ui()


def upgrade_dev(cid):
    if G['phase'] != 'map' or G['over']:
        return
    c = G['cities'][cid]
    if c['owner'] != 'P':
        return
    u = G['up'][cid]
    lv = u.get('dev', 0)
    if lv >= 3:
        add_log(c['name'] + '开发已满。')
        refresh_ui()
        return
    cost = 80 + lv * 70
    if G['gold'] < cost:
        add_log('开发需 %d 金。' % cost)
        refresh_ui()
        return
    G['gold'] -= cost
    u['dev'] = lv + 1
    add_log(c['name'] + '开发 Lv%d：本城收入 +8金。' % u['dev'])
    refresh_ui()


def toggle_music():
    SND['music'] = not SND.get('music', False)
    if SND['music']:
        try:
            if not SND.get('files'):
                _snd_build()
            if winsound is not None and SND['files'].get('bgm'):
                winsound.PlaySound(SND['files']['bgm'], winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
        except Exception:
            pass
    else:
        try:
            if winsound is not None:
                winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass
    add_log('背景音乐：' + ('开' if SND['music'] else '关'))
    refresh_ui()


def menu_slot_click(sl):
    info = peek_save(sl)
    if not info:
        UI['menu_msg'].config(text='存档位%d为空' % sl)
        return

    def body(parent):
        tk.Label(parent, text=_slot_label(sl), bg='#16212e', fg='#d8d2c0', font=F_S, wraplength=420, justify='left').pack(pady=4)

    def do_load():
        _modal_cb[0] = None
        close_modal()
        if load_game(sl):
            add_log('读档成功（存档位%d），继续征战。' % sl)
            show_view('map')
            map_center_on(cur_army()['city'] if cur_army() else -1)
            refresh_ui()
        else:
            UI['menu_msg'].config(text='读档失败：存档已损坏')

    open_modal('读取存档位 %d' % sl, body, '读取此存档', do_load)



def wall_cost(lv):
    return 120 + lv * 140


def market_cost(lv):
    return 100 + lv * 100


def barracks_cost(lv):
    return 150 + lv * 130


def range_cost(lv):
    return 140 + lv * 120


def bunker_cost(lv):
    return 180 + lv * 160


def hospital_cost(lv):
    return 150 + lv * 130


def armory_cost(lv):
    return 160 + lv * 140


def depot_cost(lv):
    return 120 + lv * 110


def up_cost(kind, lv):
    if kind == 'wall':
        return wall_cost(lv)
    if kind == 'market':
        return market_cost(lv)
    if kind == 'barracks':
        return barracks_cost(lv)
    if kind == 'range':
        return range_cost(lv)
    if kind == 'hospital':
        return hospital_cost(lv)
    if kind == 'armory':
        return armory_cost(lv)
    if kind == 'depot':
        return depot_cost(lv)
    return bunker_cost(lv)


def _noise_grid(seed):
    rnd = random.Random(seed)
    return [[rnd.random() for _ in range(20)] for _ in range(20)]


def _noise_at(grid, x, y, size):
    fx = x / float(size)
    fy = y / float(size)
    x0 = int(fx)
    y0 = int(fy)
    tx = fx - x0
    ty = fy - y0
    tx = tx * tx * (3.0 - 2.0 * tx)
    ty = ty * ty * (3.0 - 2.0 * ty)
    n = len(grid) - 2
    x0 = max(0, min(n, x0))
    y0 = max(0, min(n, y0))
    a = grid[y0][x0]
    b2 = grid[y0][x0 + 1]
    c2 = grid[y0 + 1][x0]
    d2 = grid[y0 + 1][x0 + 1]
    return (a + (b2 - a) * tx) * (1.0 - ty) + (c2 + (d2 - c2) * tx) * ty


def gen_random_terrain(seed):
    g1 = _noise_grid(seed)
    g2 = _noise_grid(seed * 7 + 13)
    g3 = _noise_grid(seed * 13 + 29)
    vals = []
    for c in CITIES:
        n = _noise_at(g1, c['x'], c['y'], 1700.0) * 0.55 + _noise_at(g2, c['x'], c['y'], 620.0) * 0.30 + _noise_at(g3, c['x'], c['y'], 260.0) * 0.15
        vals.append((n, c))
    vals.sort(key=lambda q: q[0])
    tot = len(vals)
    cuts = [(0.09, 'river'), (0.16, 'swamp'), (0.23, 'desert'), (0.40, 'forest'), (0.48, 'snow'),
            (0.60, 'hill'), (0.70, 'mountain')]
    th = [(vals[int(tot * r)][0], t) for r, t in cuts]
    out = {}
    for n, c in vals:
        t = 'plain'
        if c.get('island', -1) < 0:
            for cv, tv in th:
                if n <= cv:
                    t = tv
                    break
        out[c['id']] = t
    return out


def apply_map_seed(seed):
    G['mapseed'] = int(seed)
    GEO.clear()
    GEO.update(_build_geo(int(seed)))
    try:
        MAP_DIRTY[0] = True
    except Exception:
        pass


def gen_random_caps():
    ids = list(range(len(CITIES)))
    random.shuffle(ids)
    need = 1 + len(FACTION_ORDER)
    chosen = [ids[0]]
    if G.get('mode') == 'sea':
        _ports = [cid for cid in ids if CITIES[cid].get('port')]
        if _ports:
            chosen = [_ports[0]]
    while len(chosen) < need:
        best = None
        bd = -1.0
        for cid in ids:
            if cid in chosen:
                continue
            cc = CITIES[cid]
            md = min(math.hypot(cc['x'] - CITIES[q]['x'], cc['y'] - CITIES[q]['y']) for q in chosen)
            if md > bd:
                bd = md
                best = cid
        if best is None:
            break
        chosen.append(best)
    caps = {'P': chosen[0]}
    for i, fid in enumerate(FACTION_ORDER):
        caps[fid] = chosen[1 + i]
    return caps


DIFFS = {'easy': {'name': '简单', 'gold': 420, 'mp': 150, 'gar': 0.75},
         'normal': {'name': '普通', 'gold': 260, 'mp': 90, 'gar': 1.0},
         'hard': {'name': '困难', 'gold': 140, 'mp': 60, 'gar': 1.35}}
MODES = {'std': {'name': '标准争霸', 'zones': 20, 'gold': 0, 'mp': 0},
         'blitz': {'name': '闪电战', 'zones': 10, 'gold': 150, 'mp': 40},
         'sea': {'name': '大海战', 'zones': 20, 'gold': 100, 'mp': 20}}
MENU_CFG = {'diff': 'normal', 'mode': 'std'}


def cycle_menu_cfg(key):
    keys = list(DIFFS.keys()) if key == 'diff' else list(MODES.keys())
    i = keys.index(MENU_CFG[key])
    MENU_CFG[key] = keys[(i + 1) % len(keys)]
    refresh_menu()


def init_game():
    global N_CITY
    _mode = MENU_CFG.get('mode', 'std')
    _diff = MENU_CFG.get('diff', 'normal')
    N_CITY = MODES[_mode]['zones']
    G['phase'] = 'map'
    G['diff'] = _diff
    G['mode'] = _mode
    G['turn'] = 1
    G['gold'] = DIFFS[_diff]['gold'] + MODES[_mode]['gold']
    G['mp'] = DIFFS[_diff]['mp'] + MODES[_mode]['mp']
    G['over'] = None
    G['pending_end'] = False
    G['ach'] = []
    G['tax'] = 'normal'
    G['diplo'] = {fid: {'rel': 30, 'truce': 0, 'ally': False} for fid in FACTION_ORDER}
    G['report'] = {'gold': 0, 'cap': 0, 'lost': 0, 'mp': 0}
    G['tut'] = 0
    G['log'] = []
    G['battle'] = None
    G['events'] = []
    G['auto_map'] = False
    G['auto_battle'] = False
    G['bonus'] = dict(ZERO_BONUS)
    G['policies'] = []
    G['up'] = {c['id']: {'wall': 0, 'market': 0, 'barracks': 0, 'range': 0, 'bunker': 0, 'hospital': 0, 'armory': 0, 'depot': 0, 'dev': 0} for c in CITIES}
    G['cities'] = []
    mseed = random.randrange(1, 10 ** 9)
    rebuild_random_map(mseed)
    apply_map_seed(mseed)
    terrs = gen_random_terrain(mseed)
    caps = gen_random_caps()
    G['caps'] = caps
    G['randmap'] = True
    G['info_city'] = caps['P']
    owner_ids = tuple(FACTION_ORDER)
    for c in CITIES:
        o = dict(c)
        o['owner'] = 'N'
        o['capital'] = None
        o['terrain'] = terrs.get(c['id'], 'plain')
        G['cities'].append(o)
    cap_by_id = {cid: fid for fid, cid in caps.items()}
    for cid, fid in cap_by_id.items():
        cc = G['cities'][cid]
        cc['owner'] = fid
        cc['capital'] = fid
        cc['yield'] = 3 if fid == 'P' else 4
        cc['terrain'] = 'plain'
    if not any(c['terrain'] == 'river' for c in G['cities']):
        for c in G['cities']:
            if c['capital'] is None:
                c['terrain'] = 'river'
                break
    cap_list = [(fid, G['cities'][cid]) for fid, cid in caps.items()]
    for c in G['cities']:
        if c['capital'] is not None:
            continue
        best_o = 'N'
        bd = 1e18
        for fid, cc in cap_list:
            d = (c['x'] - cc['x']) ** 2 + (c['y'] - cc['y']) ** 2
            if d < bd:
                bd = d
                best_o = fid
        c['owner'] = best_o
    for c in G['cities']:
        c['garrison'] = default_garrison(c['owner'], c)
    G['legion_seq'] = 1
    G['sel_legion'] = 0
    pcid = caps['P']
    G['info_city'] = pcid
    G['player'] = {'armies': [{'id': 1, 'name': '第一军团', 'city': pcid,
                               'squads': [make_squad(t) for t in ['rifle', 'rifle', 'smg', 'mg', 'dao']], 'moved': False, 'navy': False}]}
    G['factions'] = {}
    G['ai_left'] = []
    for fid in FACTION_ORDER:
        G['factions'][fid] = {'army': {'city': caps[fid], 'squads': [make_squad(t) for t in ['rifle', 'smg', 'mg', 'dao', 'sniper']]},
                              'regrow': 0}
    if _mode == 'sea':
        G['legion_seq'] = 2
        G['player']['armies'].append({'id': 2, 'name': '水师第一军', 'city': pcid,
                                      'squads': [make_squad('boat'), make_squad('warship')], 'moved': False, 'navy': True})
        G['cities'][pcid]['port'] = True
    G['td_level'] = {k: (1 if (k not in TD_ORIG_SET or k in ('mg', 'wall', 'trap', 'onegun', 'depot')) else 0) for k in TD_CARDS}
    G['td_unlock_v2'] = 1
    G['td_shards_by'] = {k: 0 for k in TD_CARDS}
    G['td_shards'] = 0
    G['td_prog'] = 1
    G['td_world'] = 0
    G['td_world_prog'] = [0] * TD_WORLDS
    G['td_world_rewards'] = [0] * TD_WORLDS
    G['td_world_prog_hard'] = [0] * TD_WORLDS
    G['td_world_rewards_hard'] = [0] * TD_WORLDS
    G['td_world_prog_expert'] = [0] * TD_WORLDS
    G['td_world_rewards_expert'] = [0] * TD_WORLDS
    G['td_diff'] = 0
    G['td_dung_prog'] = [0] * len(TD_DUNGEONS)
    G['td_sfx'] = 1
    G['td_dmgnum'] = 1
    G['td_lite'] = 0
    G['td_expert_medals'] = [0] * TD_WORLDS
    G['td_endless_best'] = 0
    G['td_deck'] = [k for k in TD_CARDS_ORDER if k in ('mg', 'wall', 'trap', 'onegun', 'depot')][:TD_DECK_BASE]
    G['td_deck_lv'] = 0
    G['td_energy_lv'] = 0
    G['td_start_lv'] = 0
    G['td_carts'] = 0
    G['td_funds'] = 200
    G['td_skins_by'] = {k: 0 for k in TD_CARDS}
    G['td_skin_worn'] = {k: 0 for k in TD_CARDS}
    map_event_spawn(1)
    add_log('乱世将启（%s·%s），群雄并起，我军自' % (MODES[_mode]['name'], DIFFS[_diff]['name']) + G['cities'][pcid]['name'] + '起兵。')


def cur_army():
    ls = G['player']['armies']
    if not ls:
        return None
    i = G['sel_legion']
    if i < 0 or i >= len(ls):
        i = 0
        G['sel_legion'] = 0
    return ls[i]


def select_legion(i):
    ls = G['player']['armies']
    if 0 <= i < len(ls):
        G['sel_legion'] = i
        if ls[i]['city'] >= 0:
            G['info_city'] = ls[i]['city']
            map_mark_dirty()
            map_center_on(G['info_city'])
        refresh_ui()


def new_legion():
    if G['phase'] != 'map' or G['over']:
        return
    ls = G['player']['armies']
    if len(ls) >= 5:
        add_log('军团已达上限（5支）。')
        refresh_ui()
        return
    if G['gold'] < 120:
        add_log('组建军团需 120 金。')
        refresh_ui()
        return
    cap = next((c for c in G['cities'] if c.get('capital') == 'P'), None)
    if cap is None or cap['owner'] != 'P':
        cap = next((c for c in G['cities'] if c['owner'] == 'P'), None)
    if cap is None:
        return
    G['gold'] -= 120
    G['legion_seq'] += 1
    names = ['第一军团', '第二军团', '第三军团', '第四军团', '第五军团']
    L = {'id': G['legion_seq'], 'name': names[min(4, len(ls))], 'city': cap['id'], 'squads': [], 'moved': False, 'navy': False}
    ls.append(L)
    G['sel_legion'] = len(ls) - 1
    G['info_city'] = cap['id']
    map_mark_dirty()
    add_log('组建' + L['name'] + '，驻' + cap['name'] + '。')
    refresh_ui()


# ================= 声音 =================
SND = {'on': True, 'music': False, 'dir': None, 'files': {}, 'last': {}}


def _snd_build():
    d = tempfile.mkdtemp(prefix='fhjs_snd_')
    sr = 22050
    rnd = random.Random(7)

    def write(name, samples):
        pth = os.path.join(d, name + '.wav')
        w = wave.open(pth, 'wb')
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b''.join(struct.pack('<h', max(-32000, min(32000, int(v * 32000)))) for v in samples))
        w.close()
        SND['files'][name] = pth

    n = int(sr * 0.09)
    write('shot', [(rnd.uniform(-1, 1) * (1 - i / n) ** 2 * 0.7 + math.sin(i * 0.9) * 0.12 * (1 - i / n)) for i in range(n)])
    n = int(sr * 0.55)
    prev = 0.0
    out = []
    for i in range(n):
        v = rnd.uniform(-1, 1)
        prev = prev * 0.86 + v * 0.14
        out.append(prev * 3.2 * (1 - i / n) ** 1.6)
    write('boom', out)
    n = int(sr * 0.3)
    write('drum', [math.sin(i * 2 * math.pi * 150 / sr) * (1 - i / n) ** 1.3 * 0.8 + rnd.uniform(-1, 1) * 0.15 * (1 - i / n) ** 3 for i in range(n)])
    n = int(sr * 0.05)
    write('click', [math.sin(i * 2 * math.pi * 880 / sr) * (1 - i / n) * 0.4 for i in range(n)])
    n = int(sr * 0.7)
    seq = [523, 659, 784, 1046]
    write('win', [math.sin(i * 2 * math.pi * seq[min(3, i * 4 // n)] / sr) * 0.35 * (1 - (i % (n // 4)) / (n // 4)) for i in range(n)])
    seq2 = [440, 349, 294, 220]
    write('lose', [math.sin(i * 2 * math.pi * seq2[min(3, i * 4 // n)] / sr) * 0.35 * (1 - (i % (n // 4)) / (n // 4)) for i in range(n)])
    bn = int(sr * 6.0)
    chord = [220.0, 261.63, 293.66, 329.63, 392.0, 329.63, 293.66, 261.63]
    bg = []
    for i in range(bn):
        tsec = i / float(sr)
        f0 = chord[int((tsec * 2.0) % len(chord))]
        v = math.sin(i * 2 * math.pi * f0 / sr) * 0.14 + math.sin(i * 2 * math.pi * (f0 * 0.5) / sr) * 0.10 + math.sin(i * 2 * math.pi * (f0 * 1.5) / sr) * 0.05
        bg.append(v * (0.6 + 0.4 * math.sin(i * 2 * math.pi * 0.25 / sr)))
    write('bgm', bg)
    SND['dir'] = d


def play_snd(name, gap=0.0):
    if not SND['on']:
        return
    now = time.time()
    if now - SND['last'].get(name, -9) < gap:
        return
    SND['last'][name] = now
    if not SND['files']:
        try:
            _snd_build()
        except Exception:
            SND['on'] = False
            return
    pth = SND['files'].get(name)
    if not pth:
        return
    try:
        if winsound is not None:
            winsound.PlaySound(pth, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        else:
            subprocess.Popen(['aplay', '-q', pth], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def toggle_sound():
    SND['on'] = not SND['on']
    if SND['on']:
        play_snd('click')
    add_log('声音：' + ('开' if SND['on'] else '关') + '（M 键切换）')
    try:
        bar = UI.get('bar')
        if bar and bar.get('snd'):
            bar['snd'].config(text='声音：开 (M)' if SND['on'] else '声音：关 (M)')
    except Exception:
        pass
    try:
        refresh_ui()
    except Exception:
        pass


def legion_people(leg):
    return sum(q['n'] for q in leg['squads']) if leg else 0


# ================= 云端更新 =================
def _http_get(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/8.0', 'Accept': '*/*', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _cache_bust(u):
    if 'ntfy.sh' in u:
        return u
    return u + ('&' if '?' in u else '?') + 't=%d' % (int(time.time()) // 60)


def _parse_manifest(raw):
    txt = raw.decode('utf-8', 'replace') if isinstance(raw, bytes) else str(raw or '')
    txt = txt.strip()
    if not txt:
        return None
    cands = []

    def take(obj):
        if isinstance(obj, dict):
            if obj.get('event') == 'message':
                msg = obj.get('message')
                if isinstance(msg, str):
                    try:
                        take(json.loads(msg))
                    except Exception:
                        pass
                elif isinstance(msg, dict):
                    take(msg)
            elif obj.get('game') == 'fhjs' and obj.get('ver'):
                cands.append(obj)
        elif isinstance(obj, list):
            for it in obj:
                take(it)

    try:
        take(json.loads(txt))
    except Exception:
        for ln in txt.splitlines():
            ln = ln.strip()
            if not ln:
                continue
            try:
                take(json.loads(ln))
            except Exception:
                pass
    if not cands:
        return None
    best = None
    for mf in cands:
        if best is None or _ver_num(mf.get('ver')) >= _ver_num(best.get('ver')):
            best = mf
    return best


def fetch_manifest(timeout=5):
    srcs = list(UPDATE_SOURCES)
    if not srcs:
        return None
    out = queue.Queue()

    def one(u):
        try:
            raw = _http_get(_cache_bust(u), timeout)
        except Exception:
            out.put((False, None))
            return
        try:
            mf = _parse_manifest(raw)
        except Exception:
            mf = None
        out.put((bool(mf), mf))

    for u in srcs:
        threading.Thread(target=one, args=(u,), daemon=True).start()
    best = None
    done = 0
    deadline = time.time() + timeout + 0.5
    while done < len(srcs):
        left = deadline - time.time()
        if left <= 0:
            break
        try:
            ok, mf = out.get(timeout=left)
        except queue.Empty:
            break
        done += 1
        if ok and mf:
            if best is None or _ver_num(mf.get('ver')) > _ver_num(best.get('ver')):
                best = mf
    return best


def _ver_num(v):
    try:
        return float(str(v).lstrip('vV'))
    except Exception:
        return 0.0


def self_path():
    try:
        return os.path.abspath(__file__)
    except NameError:
        return None


def _download_verified(urls, want, timeout=18):
    urls = [u for u in urls if u]
    if not urls:
        return None, '清单缺少下载地址。'
    out = queue.Queue()

    def one(u):
        try:
            d = _http_get(_cache_bust(u), timeout)
        except Exception:
            out.put((0, u, 'net'))
            return
        if len(d) > 12 * 1024 * 1024:
            out.put((0, u, 'size'))
            return
        if want and hashlib.sha256(d).hexdigest().lower() != want:
            out.put((0, u, 'sha'))
            return
        if b'import tkinter' not in d[:800]:
            out.put((0, u, 'fmt'))
            return
        out.put((1, u, d))

    for u in urls:
        threading.Thread(target=one, args=(u,), daemon=True).start()
    done = 0
    reasons = []
    deadline = time.time() + timeout + 1.0
    while done < len(urls):
        left = deadline - time.time()
        if left <= 0:
            break
        try:
            ok, u, val = out.get(timeout=left)
        except queue.Empty:
            break
        done += 1
        if ok:
            return val, ''
        reasons.append(val)
    if reasons and all(r in ('sha', 'fmt') for r in reasons):
        return None, '下载内容校验失败，已丢弃。'
    return None, '下载失败，请检查网络后重试。'


def apply_update(mf):
    url = mf.get('url')
    urls = []
    for u in [url] + list(mf.get('mirrors') or []):
        if u and u not in urls:
            urls.append(u)
    want = (mf.get('sha256') or '').lower()
    dst = self_path()
    if not urls:
        return False, '清单缺少下载地址。'
    if getattr(sys, 'frozen', False):
        return False, '当前为打包版本，请手动下载新版：%s' % urls[0]
    if not dst:
        return False, '无法定位本机源文件，请手动下载：%s' % urls[0]
    data, err = _download_verified(urls, want, 18)
    if data is None:
        return False, err
    try:
        if os.path.exists(dst):
            with open(dst, 'rb') as f:
                if f.read() == data:
                    return True, '已更新到 V%s，重新启动游戏生效。' % mf.get('ver')
    except Exception:
        pass
    tmp = dst + '.new'
    try:
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, dst)
    except Exception as e:
        try:
            os.remove(tmp)
        except Exception:
            pass
        return False, '写入失败：%s' % e
    return True, '已更新到 V%s，重新启动游戏生效。' % mf.get('ver')


def _relaunch_new():
    dst = self_path()
    if not dst or not os.path.exists(dst):
        return False
    try:
        kw = {}
        if os.name == 'nt':
            kw['creationflags'] = 0x00000008
        exe = sys.executable
        if not exe:
            return False
        subprocess.Popen([exe, dst], cwd=os.path.dirname(dst), close_fds=True, **kw)
        root = UI.get('root')
        if root is not None:
            root.after(150, root.destroy)
        return True
    except Exception:
        return False


def _upd_post(fn):
    _upd_q.put(fn)


def _upd_poll():
    _upd_poll_job[0] = None
    while True:
        try:
            fn = _upd_q.get_nowait()
        except queue.Empty:
            break
        try:
            fn()
        except Exception:
            pass
    root = UI.get('root')
    if root is not None:
        try:
            _upd_poll_job[0] = root.after(80, _upd_poll)
        except Exception:
            _upd_poll_job[0] = None


def _upd_start_poll():
    root = UI.get('root')
    if root is None:
        return
    if _upd_poll_job[0] is not None:
        try:
            root.after_cancel(_upd_poll_job[0])
        except Exception:
            pass
    try:
        _upd_poll_job[0] = root.after(80, _upd_poll)
    except Exception:
        _upd_poll_job[0] = None


def _upd_sync_btn(text=None):
    b = UI.get('menu_upd')
    if b is not None:
        try:
            if _upd_phase[0] == 1:
                b.config(text='正在检查更新…', state='disabled')
            elif _upd_phase[0] == 2:
                b.config(text='正在下载更新…', state='disabled')
            else:
                b.config(text='检查云端更新 V' + VER, state='normal')
        except Exception:
            pass
    if text and UI.get('menu_msg') is not None:
        try:
            UI['menu_msg'].config(text=text)
        except Exception:
            pass


def _upd_msg(text, color=None):
    if UI.get('menu_msg') is not None:
        try:
            if color:
                UI['menu_msg'].config(text=text, fg=color)
            else:
                UI['menu_msg'].config(text=text)
        except Exception:
            pass


def _upd_alert(title, msg):
    if UI.get('modal') is None or UI.get('root') is None:
        return

    def body(fr):
        tk.Label(fr, text=msg, bg='#16212e', fg='#d8d2c0', font=F_S,
                 wraplength=420, justify='left').pack(pady=6)

    try:
        open_modal(title, body, '关闭', None)
    except Exception:
        pass


def _upd_done(ok, msg, relaunch=False, alert=False, title='检查更新', menu_text=None):
    _upd_busy[0] = False
    _upd_phase[0] = 0
    _upd_sync_btn(menu_text or msg[:34])
    if UI.get('menu_msg') is not None:
        try:
            UI['menu_msg'].config(fg=('#ffd27a' if ok else '#ff9b8a'))
        except Exception:
            pass
    add_log(msg)
    try:
        if G.get('phase') == 'menu':
            refresh_menu()
        else:
            refresh_ui()
    except Exception:
        pass
    if ok and relaunch:
        if _relaunch_new():
            return
        _upd_alert('更新完成', msg)
        return
    if alert or not ok:
        _upd_alert(title, msg)


def check_update_btn():
    if _upd_busy[0]:
        _upd_msg('正在检查更新，请稍候…', '#ffd27a')
        return
    _upd_busy[0] = True
    _upd_phase[0] = 1
    _upd_sync_btn('正在检查云端更新（当前 V%s）…' % VER)
    try:
        UI['menu_msg'].config(fg='#ffd27a')
    except Exception:
        pass
    add_log('正在检查云端更新（当前 V%s）…' % VER)

    def work():
        try:
            mf = fetch_manifest(4)
        except Exception:
            mf = None
        if mf is None:
            _upd_post(lambda: _upd_done(False, '无法获取云端更新清单：可能网络不通或更新源暂无清单，请稍后重试。',
                                        title='检查更新失败', menu_text='检查更新失败，请稍后重试'))
            return
        if _ver_num(mf.get('ver')) <= _ver_num(VER):
            _upd_post(lambda: _upd_done(True, '当前已是最新版本 V%s，无需更新。' % VER, alert=True,
                                        title='已是最新版本', menu_text='当前已是最新版本 V%s' % VER))
            return

        def ask():
            _upd_busy[0] = False
            _upd_phase[0] = 0
            notes = mf.get('notes') or ''
            _upd_sync_btn('发现新版 V%s，点击立即更新' % mf.get('ver'))
            try:
                UI['menu_msg'].config(fg='#ffd27a')
            except Exception:
                pass
            add_log('发现新版 V%s：%s' % (mf.get('ver'), notes))

            def body(fr):
                tk.Label(fr, text='云端 V%s 可用（本机 V%s）' % (mf.get('ver'), VER),
                         bg='#16212e', fg='#ffe2a0', font=F_M).pack(pady=(4, 2))
                if notes:
                    tk.Label(fr, text=notes, bg='#16212e', fg='#c8d4e2', font=F_S,
                             wraplength=420, justify='left').pack(pady=(0, 4))

            def do_upd():
                close_modal()
                start_update(mf)

            open_modal('发现新版本 V%s' % mf.get('ver'), body, '立即更新', do_upd)

        _upd_post(ask)

    threading.Thread(target=work, daemon=True).start()


def start_update(mf):
    if _upd_busy[0]:
        return
    _upd_busy[0] = True
    _upd_phase[0] = 2
    _upd_sync_btn('正在下载 V%s 并校验…' % mf.get('ver'))
    try:
        UI['menu_msg'].config(fg='#ffd27a')
    except Exception:
        pass
    add_log('正在下载 V%s 并校验…' % mf.get('ver'))

    def work():
        ok, msg = apply_update(mf)
        _upd_post(lambda: _upd_done(ok, msg, relaunch=ok, alert=True,
                                    title=('更新完成' if ok else '更新失败'), menu_text=msg[:34]))

    threading.Thread(target=work, daemon=True).start()


# ================= 加密存档（独立文档） =================
SAVE_MAGIC = b'FHSG4'
SAVE_NAME = '烽火江山存档.dat'
SAVE_PASS = b'FenghuoJiangshan@2026:save-v4'


def save_dir():
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base = os.getcwd()
    if not os.access(base, os.W_OK):
        base = os.path.expanduser('~')
    return base


def save_path(slot=1):
    if int(slot) <= 1:
        return os.path.join(save_dir(), SAVE_NAME)
    return os.path.join(save_dir(), SAVE_NAME.replace('.dat', '_slot%d.dat' % int(slot)))


def save_search_dirs():
    out = []
    try:
        out.append(os.path.dirname(os.path.abspath(__file__)))
    except Exception:
        pass
    home = os.path.expanduser('~')
    for d in (os.getcwd(), save_dir(), home, os.path.join(home, 'Downloads'), os.path.join(home, '下载'),
              os.path.join(home, 'Desktop'), os.path.join(home, '桌面'), os.path.join(home, 'Documents'),
              os.path.join(home, 'OneDrive', 'Desktop'), os.path.join(home, 'OneDrive', 'Documents'),
              os.path.join(home, 'OneDrive', '桌面')):
        try:
            if d and os.path.isdir(d) and d not in out:
                out.append(d)
        except Exception:
            pass
    return out


def find_save_file(name):
    for d in save_search_dirs():
        fp = os.path.join(d, name)
        try:
            if os.path.isfile(fp) and os.path.getsize(fp) > 0:
                return fp
        except Exception:
            continue
    return None


def write_save_blob(fp, blob):
    try:
        try:
            if os.path.isfile(fp) and os.path.getsize(fp) > 0:
                with open(fp, 'rb') as _bf:
                    _old = _bf.read()
                _bp = fp + '.bak'
                _bt = _bp + '.tmp'
                with open(_bt, 'wb') as _bw:
                    _bw.write(_old)
                try:
                    os.replace(_bt, _bp)
                except Exception:
                    pass
        except Exception:
            pass
        tmp = fp + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(blob)
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass
        try:
            os.replace(tmp, fp)
        except Exception:
            with open(fp, 'wb') as f:
                f.write(blob)
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        return True
    except Exception:
        return False


def _xor_stream(data, key, salt):
    out = bytearray()
    i = 0
    need = len(data)
    while len(out) < need:
        ks = hmac.new(key, salt + i.to_bytes(4, 'big'), hashlib.sha256).digest()
        out.extend(ks)
        i += 1
    return bytes(a ^ b for a, b in zip(data, out))


def encrypt_save(raw):
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac('sha256', SAVE_PASS, salt, 40000)
    ct = _xor_stream(raw, key, salt)
    blob = SAVE_MAGIC + salt + ct
    mac = hmac.new(key, blob, hashlib.sha256).digest()
    return blob + mac


def decrypt_save(blob):
    if len(blob) < len(SAVE_MAGIC) + 16 + 32 or blob[:len(SAVE_MAGIC)] != SAVE_MAGIC:
        return None
    salt = blob[len(SAVE_MAGIC):len(SAVE_MAGIC) + 16]
    ct = blob[len(SAVE_MAGIC) + 16:-32]
    mac = blob[-32:]
    key = hashlib.pbkdf2_hmac('sha256', SAVE_PASS, salt, 40000)
    if not hmac.compare_digest(hmac.new(key, blob[:-32], hashlib.sha256).digest(), mac):
        return None
    return _xor_stream(ct, key, salt)


def snapshot_state():
    return {
        'turn': G['turn'], 'gold': G['gold'], 'mp': G['mp'],
        'cities': [{'id': c['id'], 'owner': c['owner'], 'garrison': c['garrison'], 'yield': c.get('yield', 3)} for c in G['cities']],
        'armies': G['player']['armies'], 'sel_legion': G['sel_legion'], 'legion_seq': G['legion_seq'],
        'info_city': G['info_city'], 'factions': G['factions'], 'bonus': G['bonus'], 'policies': G['policies'],
        'diff': G.get('diff', 'normal'), 'mode': G.get('mode', 'std'), 'ach': G.get('ach', []),
        'tax': G.get('tax', 'normal'), 'diplo': G.get('diplo', {}), 'report': G.get('report', {}),
        'up': G['up'], 'general': G['general'], 'log': G['log'], 'over': G['over'],
        'events': G['events'],
        'caps': G.get('caps', {}),
        'mapseed': G.get('mapseed', 31),
        'terrains': {c['id']: c['terrain'] for c in G['cities']},
        'td_level': G.get('td_level', {}), 'td_shards': G.get('td_shards', 0), 'td_prog': G.get('td_prog', 1),
        'td_world': int(G.get('td_world', 0) or 0),
        'td_world_prog': list(G.get('td_world_prog') or [0] * TD_WORLDS),
        'td_world_rewards': list(G.get('td_world_rewards') or [0] * TD_WORLDS),
        'td_world_prog_hard': list(G.get('td_world_prog_hard') or [0] * TD_WORLDS),
        'td_world_rewards_hard': list(G.get('td_world_rewards_hard') or [0] * TD_WORLDS),
        'td_world_prog_expert': list(G.get('td_world_prog_expert') or [0] * TD_WORLDS),
        'td_world_rewards_expert': list(G.get('td_world_rewards_expert') or [0] * TD_WORLDS),
        'td_diff': int(G.get('td_diff', 0) or 0),
        'td_dung_prog': list(G.get('td_dung_prog') or [0] * len(TD_DUNGEONS)),
        'td_shards_by': {k: int(G.get('td_shards_by', {}).get(k, 0)) for k in TD_CARDS},
        'td_unlock_v2': int(G.get('td_unlock_v2', 0)),
        'td_fac_rev': int(G.get('td_fac_rev', 0) or 0),
        'td_sfx': int(G.get('td_sfx', 1)),
        'td_dmgnum': int(G.get('td_dmgnum', 1)),
        'td_lite': int(G.get('td_lite', 0)),
        'td_expert_medals': list(G.get('td_expert_medals') or [0] * TD_WORLDS),
        'td_endless_best': int(G.get('td_endless_best', 0) or 0),
        'td_deck': list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE]),
        'td_deck_lv': int(G.get('td_deck_lv', 0)), 'td_energy_lv': int(G.get('td_energy_lv', 0)), 'td_carts': int(G.get('td_carts', 0)),
        'td_start_lv': int(G.get('td_start_lv', 0)),
        'td_funds': int(G.get('td_funds', 0)),
        'td_skins_by': {k: int((G.get('td_skins_by') or {}).get(k, 0)) for k in TD_CARDS},
        'td_skin_worn': {k: int((G.get('td_skin_worn') or {}).get(k, 0)) for k in TD_CARDS},
    }


def apply_state(st):
    if 'armies' not in st or len(st.get('cities', [])) != len(CITIES) or 'factions' not in st:
        return False
    if not all(fid in st['factions'] for fid in FACTION_ORDER):
        return False
    MENU_CFG['mode'] = st.get('mode', 'std')
    MENU_CFG['diff'] = st.get('diff', 'normal')
    init_game()
    if st.get('mapseed') is not None:
        rebuild_random_map(st.get('mapseed'))
        apply_map_seed(st.get('mapseed'))
        G['mapseed'] = int(st.get('mapseed'))
    G['turn'] = int(st['turn'])
    G['gold'] = int(st['gold'])
    G['mp'] = int(st['mp'])
    byid = {c['id']: c for c in st['cities']}
    for c in G['cities']:
        s = byid.get(c['id'])
        if s:
            c['owner'] = s['owner']
            c['garrison'] = s['garrison']
            if 'yield' in s:
                try:
                    c['yield'] = max(1, min(9, int(s['yield'])))
                except Exception:
                    pass
    if st.get('mapseed') is not None:
        apply_map_seed(st.get('mapseed'))
    if st.get('terrains'):
        for c in G['cities']:
            t = st['terrains'].get(str(c['id']), st['terrains'].get(c['id']))
            if t in TERRAIN:
                c['terrain'] = t
    if st.get('caps'):
        for c in G['cities']:
            c['capital'] = None
        cc = {}
        for fid, cid in st['caps'].items():
            if fid != 'P' and fid not in FACTIONS:
                continue
            try:
                cid = int(cid)
            except Exception:
                continue
            if not (0 <= cid < len(G['cities'])) or G['cities'][cid]['owner'] != fid:
                cid = next((c['id'] for c in G['cities'] if c['owner'] == fid), -1)
            if cid < 0 or cid in cc.values():
                continue
            G['cities'][cid]['capital'] = fid
            cc[fid] = cid
        G['caps'] = cc
    for c in G['cities']:
        c['garrison'] = [q for q in c.get('garrison', []) if q['n'] > 0]
        if not c['garrison'] and c['owner'] != 'N':
            c['garrison'] = default_garrison(c['owner'], c)
    G['player'] = {'armies': st['armies']}
    G['sel_legion'] = int(st.get('sel_legion', 0))
    G['legion_seq'] = int(st.get('legion_seq', len(st['armies'])))
    G['ach'] = st.get('ach', [])
    if st.get('tax'):
        G['tax'] = st['tax']
    if st.get('diplo'):
        for _fid, _dd in st['diplo'].items():
            if _fid in G['diplo']:
                G['diplo'][_fid].update(_dd)
    if st.get('report'):
        G['report'] = st['report']
    G['info_city'] = int(st.get('info_city', G['caps']['P']))
    if G['info_city'] < 0 or G['info_city'] >= len(CITIES):
        G['info_city'] = G['caps']['P']
    G['factions'] = {}
    for fid in FACTION_ORDER:
        G['factions'][fid] = st['factions'][fid]
    G['ai_left'] = []
    G['bonus'] = dict(ZERO_BONUS)
    G['bonus'].update(st.get('bonus', {}))
    G['policies'] = list(st.get('policies', []))
    G['up'] = {}
    for cid, u in st.get('up', {}).items():
        G['up'][int(cid)] = {'wall': int(u.get('wall', 0)), 'market': int(u.get('market', 0)),
                             'barracks': int(u.get('barracks', 0)), 'range': int(u.get('range', 0)),
                             'bunker': int(u.get('bunker', 0)), 'hospital': int(u.get('hospital', 0)),
                             'armory': int(u.get('armory', 0)), 'depot': int(u.get('depot', 0)),
                             'dev': max(0, min(3, int(u.get('dev', 0) or 0)))}
    for c in G['cities']:
        if c['id'] not in G['up']:
            G['up'][c['id']] = {'wall': 0, 'market': 0, 'barracks': 0, 'range': 0, 'bunker': 0, 'hospital': 0, 'armory': 0, 'depot': 0, 'dev': 0}
    G['general'] = st.get('general', 'peng')
    if st.get('td_level'):
        G['td_level'] = dict(st['td_level'])
    G['td_unlock_v2'] = int(st.get('td_unlock_v2', 0))
    G['td_fac_rev'] = int(st.get('td_fac_rev', 0) or 0)
    if isinstance(st.get('td_shards_by'), dict):
        G['td_shards_by'] = {k: max(0, int(st['td_shards_by'].get(k, 0))) for k in TD_CARDS}
        G['td_shards'] = sum(G['td_shards_by'].values())
    else:
        G.pop('td_shards_by', None)
        G['td_shards'] = int(st.get('td_shards', 0))
        td_ensure_prog()
    G['td_prog'] = int(st.get('td_prog', 1))
    G['td_world'] = int(st.get('td_world', 0) or 0)
    if isinstance(st.get('td_world_prog'), list):
        G['td_world_prog'] = list(st['td_world_prog'])
    else:
        _oldp = max(1, int(st.get('td_prog', 1) or 1))
        _wpm = [0] * TD_WORLDS
        _wpm[0] = max(0, min(TD_WORLD_LEVELS, _oldp - 1))
        G['td_world_prog'] = _wpm
    if isinstance(st.get('td_world_rewards'), list):
        G['td_world_rewards'] = list(st['td_world_rewards'])
    else:
        G['td_world_rewards'] = [0] * TD_WORLDS
    if isinstance(st.get('td_world_prog_hard'), list):
        G['td_world_prog_hard'] = list(st['td_world_prog_hard'])
    else:
        G['td_world_prog_hard'] = [0] * TD_WORLDS
    if isinstance(st.get('td_world_rewards_hard'), list):
        G['td_world_rewards_hard'] = list(st['td_world_rewards_hard'])
    else:
        G['td_world_rewards_hard'] = [0] * TD_WORLDS
    if isinstance(st.get('td_world_prog_expert'), list):
        G['td_world_prog_expert'] = list(st['td_world_prog_expert'])
    else:
        G['td_world_prog_expert'] = [0] * TD_WORLDS
    if isinstance(st.get('td_world_rewards_expert'), list):
        G['td_world_rewards_expert'] = list(st['td_world_rewards_expert'])
    else:
        G['td_world_rewards_expert'] = [0] * TD_WORLDS
    try:
        G['td_diff'] = max(0, min(2, int(st.get('td_diff', 0) or 0)))
    except Exception:
        G['td_diff'] = 0
    if isinstance(st.get('td_dung_prog'), list):
        G['td_dung_prog'] = list(st['td_dung_prog'])
    else:
        G['td_dung_prog'] = [0] * len(TD_DUNGEONS)
    td_ensure_prog()
    G['td_sfx'] = 1 if int(st.get('td_sfx', 1)) else 0
    G['td_dmgnum'] = 1 if int(st.get('td_dmgnum', 1)) else 0
    G['td_lite'] = 1 if int(st.get('td_lite', 0) or 0) else 0
    G['td_expert_medals'] = [1 if (isinstance(st.get('td_expert_medals'), list) and _mi < len(st.get('td_expert_medals')) and int(st['td_expert_medals'][_mi] or 0)) else 0 for _mi in range(TD_WORLDS)]
    G['td_endless_best'] = max(0, int(st.get('td_endless_best', 0) or 0))
    G['td_deck_lv'] = max(0, min(TD_DECK_CAP - TD_DECK_BASE, int(st.get('td_deck_lv', 0) or 0)))
    G['td_energy_lv'] = max(0, min(TD_ENERGY_CAP - TD_ENERGY_BASE, int(st.get('td_energy_lv', 0) or 0)))
    G['td_carts'] = max(0, min(TD_CART_CAP, int(st.get('td_carts', 0) or 0)))
    G['td_start_lv'] = max(0, min(len(TD_START_GOLD_TIERS) - 1, int(st.get('td_start_lv', 0) or 0)))
    _dmx = td_deck_max()
    _dk = st.get('td_deck')
    if not isinstance(_dk, list):
        _dk = TD_CARDS[:TD_DECK_BASE]
    _nd = []
    for _k in _dk:
        if _k in TD_CARDS and _k not in _nd and len(_nd) < _dmx:
            _nd.append(_k)
    G['td_deck'] = _nd or TD_CARDS[:TD_DECK_BASE]
    G['td_funds'] = max(0, int(st.get('td_funds', 200)))
    _sk = st.get('td_skins_by') if isinstance(st.get('td_skins_by'), dict) else {}
    _sw = st.get('td_skin_worn') if isinstance(st.get('td_skin_worn'), dict) else {}
    G['td_skins_by'] = {k: max(0, min(7, int(_sk.get(k, 0) or 0))) for k in TD_CARDS}
    G['td_skin_worn'] = {k: (int(_sw.get(k, 0) or 0) if (1 <= int(_sw.get(k, 0) or 0) <= TD_SKIN_COUNT and (int(_sk.get(k, 0) or 0) & (1 << (int(_sw.get(k, 0) or 0) - 1)))) else 0) for k in TD_CARDS}
    G['log'] = list(st.get('log', []))
    G['over'] = st.get('over')
    G['events'] = []
    for ev in st.get('events', []):
        try:
            cid = int(ev.get('city', -1))
            if 0 <= cid < len(CITIES) and ev.get('kind') in EVENT_KINDS:
                G['events'].append({'city': cid, 'kind': ev['kind'], 'life': max(1, int(ev.get('life', 3)))})
        except Exception:
            pass
    G['phase'] = 'map'
    G['pending_end'] = False
    G['battle'] = None
    fix_armies()
    return True


def save_game(slot=1):
    if G['phase'] != 'map' or G['battle'] is not None:
        return False
    try:
        raw = json.dumps(snapshot_state(), ensure_ascii=False).encode('utf-8')
        blob = encrypt_save(raw)
        fp = save_path(slot)
        if write_save_blob(fp, blob):
            return True
        fp2 = os.path.join(os.path.expanduser('~'), os.path.basename(fp))
        return bool(write_save_blob(fp2, blob))
    except Exception:
        return False


def load_game(slot=1):
    name = SAVE_NAME if int(slot) <= 1 else SAVE_NAME.replace('.dat', '_slot%d.dat' % int(slot))
    cfgs = [save_path(slot), save_path(slot) + '.bak']
    found = find_save_file(name)
    if found and found not in cfgs:
        cfgs.append(found)
        cfgs.append(found + '.bak')
    for p in cfgs:
        if not os.path.exists(p):
            continue
        try:
            with open(p, 'rb') as f:
                blob = f.read()
            raw = decrypt_save(blob)
            if raw is None:
                continue
            st = json.loads(raw.decode('utf-8'))
            if apply_state(st):
                try:
                    if os.path.abspath(p) != os.path.abspath(save_path(slot)):
                        try:
                            if os.path.isfile(save_path(slot)):
                                os.remove(save_path(slot))
                        except Exception:
                            pass
                    write_save_blob(save_path(slot), blob)
                except Exception:
                    pass
                return True
        except Exception:
            continue
    return False


def _slot_label(sl):
    info = peek_save(sl)
    if not info:
        return '存档位 %d：空' % sl
    gname = GENERALS.get(info['general'], {}).get('name', '彭勇')
    return '存档位 %d：第%d回合 · 金%d · 城池%d/20 · %s · %s·%s · %s' % (
        sl, info['turn'], info['gold'], info['owned'], gname,
        DIFFS.get(info['diff'], DIFFS['normal'])['name'], MODES.get(info['mode'], MODES['std'])['name'], info['mtime'])


def save_to_slot(sl):
    _modal_cb[0] = None
    close_modal()
    if save_game(sl):
        add_log('已加密存档到存档位%d。' % sl)
    else:
        add_log('存档失败，请检查写权限。')
    refresh_ui()


def save_game_btn():
    if G['over']:
        add_log('本局已结束，无需存档。')
        refresh_ui()
        return
    if G['phase'] != 'map' or G['battle'] is not None:
        add_log('战斗中无法存档。')
        return

    def body(parent):
        for sl in (1, 2, 3):
            tk.Button(parent, text=_slot_label(sl), command=functools.partial(save_to_slot, sl), bg='#243447', fg='#f0e6c8',
                      activebackground='#3a5270', activeforeground='#ffe2a0', relief='flat', font=F_S,
                      anchor='w', padx=12, pady=7, cursor='hand2', takefocus=0).pack(fill='x', pady=3)

    open_modal('选择存档位', body, '', None)


def load_from_slot(sl):
    if G['phase'] != 'map':
        add_log('战斗中无法读档。')
        return
    _modal_cb[0] = None
    close_modal()
    if load_game(sl):
        add_log('读档成功（存档位%d），欢迎回来。' % sl)
        show_view('map')
        map_center_on(cur_army()['city'] if cur_army() else -1)
        refresh_ui()
    else:
        add_log('读档失败：该存档位为空或存档已损坏。')
        refresh_ui()


def load_game_btn():
    if G['phase'] != 'map':
        add_log('战斗中无法读档。')
        return

    def body(parent):
        for sl in (1, 2, 3):
            has = peek_save(sl) is not None
            tk.Button(parent, text=_slot_label(sl), command=functools.partial(load_from_slot, sl), bg='#243447' if has else '#1a2430',
                      fg='#f0e6c8' if has else '#66758a', activebackground='#3a5270', activeforeground='#ffe2a0',
                      disabledforeground='#66758a', state=('normal' if has else 'disabled'), relief='flat', font=F_S,
                      anchor='w', padx=12, pady=7, cursor='hand2', takefocus=0).pack(fill='x', pady=3)

    open_modal('选择读档位', body, '', None)


DIPLO_ACTS = {'gift': 60, 'truce': 100, 'ally': 200, 'incite': 120}


def diplo_status(fid):
    dd = G.get('diplo', {}).get(fid, {})
    if dd.get('ally'):
        return '同盟'
    if dd.get('truce', 0) > 0:
        return '停战(%d回合)' % int(dd['truce'])
    return '敌对'


def diplo_action(fid, act):
    if G.get('phase') != 'map' or G.get('over'):
        return
    dd = G.setdefault('diplo', {}).setdefault(fid, {'rel': 30, 'truce': 0, 'ally': False})
    fname = FACTIONS[fid]['name']
    cost = DIPLO_ACTS[act]
    if G['gold'] < cost:
        add_log('外交需 %d 金，金币不足。' % cost)
        open_diplo_modal()
        return
    if act == 'gift':
        G['gold'] -= cost
        dd['rel'] = min(100, int(dd.get('rel', 0)) + 22)
        add_log('向' + fname + '赠送厚礼，关系 +22（现 %d）。' % dd['rel'])
    elif act == 'truce':
        if dd.get('rel', 0) < 40:
            add_log(fname + '关系不足40，拒绝停战。')
        else:
            G['gold'] -= cost
            dd['truce'] = 5
            dd['rel'] = min(100, int(dd['rel']) + 5)
            add_log('与' + fname + '签订停战协定（5 回合）。')
    elif act == 'ally':
        if dd.get('rel', 0) < 70:
            add_log(fname + '关系不足70，拒绝结盟。')
        else:
            G['gold'] -= cost
            dd['ally'] = True
            dd['rel'] = 100
            dd['truce'] = 99
            add_log('与' + fname + '结为同盟！每回合获同盟贡金 +10。')
    elif act == 'incite':
        G['gold'] -= cost
        fa = G['factions'].get(fid)
        if fa and fa['army']['squads']:
            for q in fa['army']['squads']:
                q['n'] = max(0, int(q['n'] * 0.75))
            fa['army']['squads'] = [q for q in fa['army']['squads'] if q['n'] > 0]
        dd['rel'] = max(0, int(dd.get('rel', 0)) - 15)
        add_log('挑拨离间：' + fname + '军心涣散，兵力 -25%，关系 -15。')
    refresh_ui()
    open_diplo_modal()


def open_diplo_modal():
    if G.get('phase') != 'map':
        return

    def body(parent):
        tk.Label(parent, text='国库 %d 金 · 送礼+22关系 · 停战需关系40(5回合) · 结盟需关系70 · 挑拨削弱敌军25%%' % G['gold'],
                 bg='#16212e', fg='#8fa0b3', font=('Microsoft YaHei', 8), wraplength=430, justify='left').pack(pady=(0, 4))
        for fid in FACTION_ORDER:
            dd = G['diplo'].get(fid, {'rel': 0, 'truce': 0, 'ally': False})
            row = tk.Frame(parent, bg='#16212e')
            row.pack(fill='x', pady=2)
            tk.Label(row, text='%s  %s 关系%d' % (FACTIONS[fid]['name'], diplo_status(fid), dd.get('rel', 0)),
                     bg='#16212e', fg=('#8fe3b4' if dd.get('ally') else '#f0e6c8'), font=('Microsoft YaHei', 9, 'bold'), width=17, anchor='w').pack(side='left')
            for act, lbl in (('gift', '礼60'), ('truce', '停100'), ('ally', '盟200'), ('incite', '拨120')):
                tk.Button(row, text=lbl, command=functools.partial(diplo_action, fid, act), bg='#243447', fg='#f0e6c8',
                          activebackground='#3a5270', relief='flat', font=('Microsoft YaHei', 8), padx=4, pady=2,
                          cursor='hand2', takefocus=0).pack(side='left', padx=1)

    open_modal('外 交', body, '关闭', None)


TUT_SHOWN = [False]


def show_tutorial(then=None):
    tips = ['1、主界面：选择难度与模式（标准20战区 / 闪电战10战区 / 大海战20战区），点击"开始征战"择将。',
            '2、大地图：左键城池行军，击破守军即占领；金色连线仅显示选中战区相连通路，滚轮缩放、拖动平移。',
            '3、经营：城池面板修墙/扩市/兵营/靶场/堡垒/医院/军械/粮仓，还可以"开发"提高收入；侧栏"税率"可调轻税/常税/重税。',
            '4、外交：侧栏"外交"可送礼、停战、结盟、挑拨六国；结盟每回合获贡金，停战/同盟期间 AI 不会进攻你。',
            '5、战场：开局可先布阵，空格开战；上方指令栏可切换战术（自由/突击/固守/集火）或撤退；B 开启 AI 托管，F 集火，E 主将技；鼠标靠近战场建筑可查看光环范围，残兵会自动撤往己方野战医院疗伤。',
            '6、每场战斗结束弹出【战报】评级；侧栏"战报"可看上一回合收入、占城、损失汇总；三个存档位可随时保存/读取。']

    def body(parent):
        for t in tips:
            tk.Label(parent, text=t, bg='#16212e', fg='#cfdae8', font=('Microsoft YaHei', 8), wraplength=440, justify='left', anchor='w').pack(fill='x', pady=2)

    def done():
        _modal_cb[0] = None
        close_modal()
        if then:
            then()

    open_modal('新手引导', body, '知道了', done)


def show_turn_report():
    if G.get('phase') != 'map':
        return
    rp = G.get('report', {})
    tx = TAX_CFG.get(G.get('tax', 'normal'), TAX_CFG['normal'])

    def body(parent):
        if rp and rp.get('turn'):
            txt = '第 %d 回合战报\n收入 +%d 金 · 兵源 +%d · 占领城池 %d 座\n歼敌 %d 人 · 我军损失 %d 人\n当前税率：%s（金×%.2f 兵×%.2f）' % (
                rp['turn'], rp.get('gold', 0), rp.get('mp', 0), G.get('_bcap', rp.get('cap', 0)),
                G.get('_bkills', rp.get('kills', 0)), G.get('_blost', rp.get('lost', 0)),
                tx['name'], tx['gold'], tx['mp'])
        else:
            txt = '尚无战报：完成一个回合后这里会显示收入、占城与伤亡汇总。'
        tk.Label(parent, text=txt, bg='#16212e', fg='#d8d2c0', font=F_S, justify='left', wraplength=420).pack(pady=4, anchor='w')
        tk.Label(parent, text='最近战况：', bg='#16212e', fg='#ffe2a0', font=('Microsoft YaHei', 9, 'bold')).pack(anchor='w', pady=(4, 1))
        tk.Label(parent, text='\n'.join(G['log'][-6:]) or '（暂无）', bg='#16212e', fg='#9fb0c4', font=('Microsoft YaHei', 8), justify='left', wraplength=430).pack(anchor='w')

    open_modal('战 报', body, '关闭', None)


def show_main_menu():
    _modal_cb[0] = None
    close_modal()
    G['phase'] = 'menu'
    G['battle'] = None
    show_view('menu')
    if UI.get('menu_msg') is not None:
        UI['menu_msg'].config(text='', fg='#c9a25a')
    refresh_menu()


def build_menu():
    mf = tk.Frame(UI['root'], bg='#0e141c')
    mf.grid(row=0, column=0, sticky='nsew')
    UI['menu_frame'] = mf
    cv = tk.Canvas(mf, width=1300, height=716, bg='#0e141c', highlightthickness=0)
    cv.pack(fill='both', expand=True)
    UI['menu_canvas'] = cv
    bands = ['#0c1219', '#0e151e', '#101823', '#121b28', '#131d2b', '#151f2e', '#162232', '#182535', '#1a2839', '#1c2b3d', '#1e2e41', '#203245']
    for i, col in enumerate(bands):
        y0 = i * 60
        cv.create_rectangle(0, y0, 1300, y0 + 61, fill=col, outline='')
    rnd = random.Random(5)
    for _ in range(150):
        x = rnd.uniform(0, 1300)
        y = rnd.uniform(0, 400)
        r = rnd.uniform(1, 2.4)
        cv.create_oval(x - r, y - r, x + r, y + r, fill='#3a4d63', outline='')
    cv.create_oval(650 - 104, 118 - 104, 650 + 104, 118 + 104, fill='#3a2c1a', outline='')
    cv.create_oval(650 - 86, 118 - 86, 650 + 86, 118 + 86, fill='#c98a2e', outline='')
    pts = [(0, 716), (0, 520), (140, 430), (300, 540), (460, 450), (650, 560), (820, 440), (1000, 550), (1160, 450), (1300, 540), (1300, 716)]
    cv.create_polygon(*[v for p in pts for v in p], fill='#0b1118', outline='')
    pts2 = [(0, 716), (0, 600), (200, 520), (380, 620), (560, 540), (760, 640), (940, 540), (1120, 630), (1300, 570), (1300, 716)]
    cv.create_polygon(*[v for p in pts2 for v in p], fill='#080d13', outline='')
    cv.create_text(650, 268, text='烽 火 江 山', fill='#ffe2a0', font=('Microsoft YaHei', 54, 'bold'))
    cv.create_text(650, 334, text='大 战 略   ·   现 代 战 场 指 挥', fill='#9fb0c4', font=('Microsoft YaHei', 14, 'bold'))
    cv.create_line(420, 358, 880, 358, fill='#5a4a2a')
    cv.create_line(420, 362, 880, 362, fill='#1c2a3a')

    def mbtn(text, cmd, y, w=320, h=46, x=650):
        b = tk.Button(cv, text=text, command=cmd, bg='#1c2a3a', fg='#ffe2a0',
                      activebackground='#2e4763', activeforeground='#fff3d6', disabledforeground='#5a6672',
                      relief='flat', font=('Microsoft YaHei', 13, 'bold'), cursor='hand2', takefocus=0)
        cv.create_window(x, y, window=b, width=w, height=h)
        return b

    UI['menu_new'] = mbtn('开始征战', menu_new_game, 380, h=40)
    UI['menu_cont'] = mbtn('继续征战', menu_continue, 424, h=40)
    UI['menu_diff'] = mbtn('难度：普通', lambda: cycle_menu_cfg('diff'), 468, w=158, h=36, x=650 - 82)
    UI['menu_mode'] = mbtn('模式：标准争霸', lambda: cycle_menu_cfg('mode'), 468, w=158, h=36, x=650 + 82)
    UI['menu_help'] = mbtn('玩法说明', menu_help, 510, w=158, h=38, x=650 - 82)
    UI['menu_tut'] = mbtn('新手引导', lambda: show_tutorial(), 510, w=158, h=38, x=650 + 82)
    UI['menu_td'] = mbtn('塔 防 防 线（PVZ式 · 升阶）', td_open, 550, h=38)
    UI['menu_upd'] = mbtn('检查云端更新 V' + VER, check_update_btn, 590, h=32)
    UI['menu_quit'] = mbtn('退出游戏', menu_quit, 626, h=32)
    UI['menu_slots'] = []
    for _sl in (1, 2, 3):
        _b = mbtn('存档位%d' % _sl, functools.partial(menu_slot_click, _sl), 660, w=104, h=28, x=650 + (_sl - 2) * 110)
        _b.config(font=('Microsoft YaHei', 8, 'bold'))
        UI['menu_slots'].append(_b)
    UI['menu_msg'] = tk.Label(cv, text='', bg='#080d13', fg='#c9a25a', font=F_S)
    cv.create_window(650, 684, window=UI['menu_msg'])
    cv.create_text(650, 702, text='V' + VER + ' · 单兵散兵线 · 障碍掩体 · 战术应变 · 加密存档 · 云端更新', fill='#5e7085', font=F_S)


def peek_save(slot=1):
    name = SAVE_NAME if int(slot) <= 1 else SAVE_NAME.replace('.dat', '_slot%d.dat' % int(slot))
    cands = [save_path(slot), save_path(slot) + '.bak']
    found = find_save_file(name)
    if found:
        cands += [found, found + '.bak']
    raw = None
    p = ''
    for _cp in cands:
        if not _cp or not os.path.exists(_cp):
            continue
        try:
            with open(_cp, 'rb') as f:
                raw = decrypt_save(f.read())
            if raw is not None:
                p = _cp
                break
        except Exception:
            raw = None
    if raw is None:
        return None
    try:
        st = json.loads(raw.decode('utf-8'))
        owned = sum(1 for c in st.get('cities', []) if c.get('owner') == 'P')
        return {'turn': int(st.get('turn', 1)), 'gold': int(st.get('gold', 0)), 'general': st.get('general', 'peng'),
                'diff': st.get('diff', 'normal'), 'mode': st.get('mode', 'std'), 'owned': owned,
                'mtime': time.strftime('%m-%d %H:%M', time.localtime(os.path.getmtime(p)))}
    except Exception:
        return None


def refresh_menu():
    if UI.get('menu_cont') is None:
        return
    s = peek_save(latest_slot() or 1)
    if s:
        UI['menu_cont'].config(text='继续征战（第 %d 回合）' % s['turn'], state='normal')
    else:
        UI['menu_cont'].config(text='继续征战（暂无存档）', state='disabled')
    if UI.get('menu_diff') is not None:
        UI['menu_diff'].config(text='难度：' + DIFFS[MENU_CFG['diff']]['name'])
        UI['menu_mode'].config(text='模式：' + MODES[MENU_CFG['mode']]['name'])
    for i in (1, 2, 3):
        pb = UI.get('menu_slots', [None, None, None])[i - 1]
        if pb is not None:
            info = peek_save(i)
            if info:
                pb.config(text='位%d 第%d回合\n城%d/20 %s' % (i, info['turn'], info['owned'], DIFFS.get(info['diff'], DIFFS['normal'])['name']),
                          state='normal', bg='#1c2a3a')
            else:
                pb.config(text='位%d 空存档' % i, state='disabled', bg='#141d29')
    _upd_sync_btn()


def menu_new_game():
    init_game()
    G['general'] = 'peng'
    G['phase'] = 'map'
    show_view('map')
    map_center_on(G['cities'][G.get('caps', {}).get('P', CAP_P)]['id'])
    refresh_ui()
    if not TUT_SHOWN[0]:
        TUT_SHOWN[0] = True
        show_tutorial(show_general_select)
    else:
        show_general_select()


def latest_slot():
    best = 0
    best_t = -1
    for sl in (1, 2, 3):
        info = peek_save(sl)
        if info and info['turn'] >= best_t:
            best = sl
            best_t = info['turn']
    return best


def menu_continue():
    _modal_cb[0] = None
    close_modal()
    _order = []
    for _sl in (latest_slot(), 1, 2, 3):
        if _sl and _sl not in _order and peek_save(_sl) is not None:
            _order.append(_sl)
    _ok = False
    for _sl in _order:
        if load_game(_sl):
            _ok = True
            break
    if _ok:
        add_log('读档成功，继续征战。')
        show_view('map')
        map_center_on(cur_army()['city'] if cur_army() else -1)
        refresh_ui()
    else:
        refresh_menu()
        UI['menu_msg'].config(text='读档失败：未找到可读取的存档')


def menu_quit():
    UI['root'].destroy()


def menu_help():
    lines = [
        '【大地图】全图 20 大战区（5×4，每局随机重构），山脉、密林、湖泊、河流、沙漠、丘陵纵横交错；蓝色区域是我方领土，其余颜色各属一方；滚轮或 +/- 缩放，按住左键/右键拖动平移，右下角有 ＋ － 全图 按钮；点击相邻战区行军，击破守军即占领。',
        '【阵营】共 7 个阵营：我军（蓝）与 6 个 AI 诸侯国——赤旗军（红）、苍狼部（黄）、青锋盟（青）、紫云会（紫）、白羽军（粉）、褐衣军（褐），各据都城互相攻伐、扩张地盘。',
        '【军团】可拥有 5 支军团：侧栏点击切换当前军团，可花 120 金组建新军团（在首都）。',
        '每个军团独立行军（每回合一动）、独立征兵（驻己方城池，每团上限10队）；城破时驻扎该城的军团会被歼灭。',
        '敌国攻城时，城内守军与驻扎此城的全部我方军团共同防守（由你亲自指挥守城战）。',
        '回合结束：己方城池产金、兵源增长，6 个 AI 阵营依次行动；每5回合颁国策，另有随机事件。',
        '【S3赛季·二十战区争霸】赛季成就：开疆拓土（占领首个战区）、一统天下（占领全部20战区）。',
        '【守军与托管】每座城都配有守军（上限%d人），点城池可“补守军”，每回合自动补员；AI 一键托管会自动征兵、行军、攻城占地、补充各城守军并自动结束回合。' % GAR_CAP,
        '【火箭炮班】征兵新增兵种：140金28兵源、10人炮班，射程500，每隔5秒三连装火箭齐射（橙红粗弹道），三发分别落在目标周围、每发范围杀伤，适合覆盖集群与拆建筑。',
        '【海军·渡海】地图中央是横贯东西的大海，海中有东洲/瀛洲/蓬莱/方丈四座孤岛，褐衣军盘踞蓬莱岛。陆军军团不能渡海；驻扎我方标“港”的海港城可花80金组建独立的水师军团（占用一个军团名额），水师军团只能沿蓝色虚线“海路”航行，不可经陆路上岸；只会与沿海港口打海战，不能攻打内陆/陆地战役，其中可征募“水师炮艇”。',
        '点击任意城池可查看归属/守军/区防，并在侧栏为其修墙（加守军、加固城防）或扩市（加金币）。',
        '【地图随机事件】每回合会在城池旁刷出带字圆标（商·金/民·兵源/械·免费一队兵/寇·削守军/粮·产量+1/武·整训补员/坊·永久攻击防御/投·补满军团/演·每战击鼓激励+1），3回合内点击该城即可触发领取。',
        '胜利：6 个 AI 阵营的城池全部清零；失败：己方城池清零。',
        '【战场】左键选/框选小队，右键地面移动，右键敌军进攻。',
        'F 一键集火 · B AI托管 · C 冲锋 · G 固守 · X 匍匐 · Q 击鼓 · T 烟幕 · E 主将技 · 空格 暂停 · 1-9 选队',
        '城墙、沙袋、岩石、木箱阻挡移动与枪线，贴近掩体减伤45%；单兵独立寻路可穿窄缺口。',
        '【战场建筑】瞭望塔：范围内友军射程+22%；弹药库：伤害+20%；野战医院：缓慢治疗；通讯站：攻速+12%、移速+8%；掩体：所受伤害-15%；榴弹炮台：每5秒向范围内敌军曲射榴弹；无人机巢：每7秒放飞电子战无人机，范围干扰敌军（射程-25%、射速-30%、移速-12%，持续4秒）；喷火碉堡：每0.5秒向150范围内敌群喷射火焰锥并点燃（持续3秒灼烧），近距压制极强；前线机场：每18秒呼叫轰炸机向620范围内最密集敌群投下三枚航弹（每枚范围48），可覆盖集群并重创建筑；炮火可摧毁建筑，大刀队贴近可拆毁敌建筑，鼠标悬停可查看说明。',
        '机枪打散火力并压制，炮组范围杀伤，烟幕遮断射击，侧后包抄与冲锋有额外伤害。',
        '士气归零会溃逃；主将技与击鼓激励可扭转战局（主将沈墨“战地急救”可让伤兵在8秒内持续回血）。',
        '【存档】共三个存档位，每回合结束自动加密保存到存档位1，也可手动选择存档位存/读；主界面“继续征战”自动读取最新存档位。',
        '【难度与模式】三种难度：简单（起始资源多、敌军守军较弱）、普通、困难（起始资源少、敌军守军更强）。三种模式：标准争霸（20战区）、闪电战（10战区、起始资源更多）、大海战（20战区、初始水师战船、临海港口与海上航线更多）。',
    ]

    def body(parent):
        for ln in lines:
            tk.Label(parent, text=ln, bg='#16212e', fg='#d8d2c0', font=F_S, anchor='w', justify='left',
                     wraplength=430).pack(fill='x', pady=1)

    open_modal('玩法说明', body, '知道了', None)


# ================= 大地图逻辑 =================
def on_map_click(x, y):
    if G['phase'] != 'map' or G['over']:
        return
    hit = _find_city(x, y)
    if hit is None:
        return
    G['info_city'] = hit['id']
    map_mark_dirty()
    ev = event_at(hit['id'])
    if ev is not None:
        trigger_event(ev)
        return
    leg = cur_army()
    if leg is None or leg['city'] < 0:
        refresh_ui()
        return
    if hit['id'] == leg['city']:
        refresh_ui()
        return
    if not adj(leg['city'], hit['id']):
        add_log(hit['name'] + ' 与' + leg['name'] + '驻地不相邻。')
        refresh_ui()
        return
    if is_sea_edge(leg['city'], hit['id']) and not leg.get('navy'):
        add_log('隔海相望！' + leg['name'] + '须在海港城组建独立的水师军团方可渡海。')
        refresh_ui()
        return
    if leg['moved']:
        add_log('本回合' + leg['name'] + '已行军，结束回合后再行动。')
        refresh_ui()
        return
    move_player_army(hit['id'], leg)


def _find_city(x, y):
    rad = max(20.0, 16.0 / MAP_ZOOM['z'])
    best = 1e9
    hit = None
    for c in G['cities']:
        dd = math.hypot(x - c['x'], y - c['y'])
        if dd < rad and dd < best:
            best = dd
            hit = c
    return hit


def ai_armies_at(cid):
    out = []
    for fid in FACTION_ORDER:
        fa = G['factions'].get(fid)
        if fa and fa['army']['city'] == cid and len(fa['army']['squads']) > 0:
            out.append(fid)
    return out


def move_player_army(dest, leg=None):
    if leg is None:
        leg = cur_army()
    if leg is None:
        return
    if leg.get('navy') and leg['city'] >= 0 and not is_sea_edge(leg['city'], dest):
        add_log(leg['name'] + '是水师，不可上岸，只能沿蓝色海路航行与海战。')
        refresh_ui()
        return
    if leg['city'] >= 0 and not can_cross(leg['city'], dest, leg):
        add_log(leg['name'] + '是陆军军团，无法渡海！须先组建独立的水师军团。')
        refresh_ui()
        return
    c = G['cities'][dest]
    here_ids = ai_armies_at(dest)
    enemy_here = len(here_ids) > 0
    has_def = c['owner'] != 'P' and (len(c['garrison']) > 0 or enemy_here)
    if not has_def:
        leg['moved'] = True
        leg['city'] = dest
        G['info_city'] = dest
        old_owner = c['owner']
        if old_owner != 'P':
            _oldcap = c.get('capital')
            c['owner'] = 'P'
            c['garrison'] = default_garrison('P', c)
            if _oldcap and _oldcap != 'P':
                reassign_capital(_oldcap)
            if old_owner == 'N':
                add_log(leg['name'] + '兵不血刃进驻' + c['name'] + '！')
            else:
                add_log(leg['name'] + '兵不血刃夺取' + c['name'] + '（' + FACTIONS[old_owner]['name'] + '）！')
        else:
            add_log(leg['name'] + '进驻' + c['name'] + '。')
        land_check_navy(leg)
        refresh_ui()
        map_center_on(dest)
        return
    attackers = [s for s in leg['squads'] if s['n'] > 0]
    if not attackers:
        add_log(leg['name'] + '无兵，无法出战。')
        refresh_ui()
        return
    leg['moved'] = True
    defenders = list(c['garrison'])
    for fid in here_ids:
        defenders += [s for s in G['factions'][fid]['army']['squads'] if s['n'] > 0]
    start_battle({'city': dest, 'attackers': attackers, 'defenders': defenders, 'attacker': 'P',
                  'legion': leg['id'], 'from': leg['city'], 'pDefIds': [], 'fid': here_ids[0] if here_ids else c['owner']})


def recruit(t):
    if G['phase'] != 'map' or G['over']:
        return
    leg = cur_army()
    if leg is None or leg['city'] < 0:
        return
    c = G['cities'][leg['city']]
    if c['owner'] != 'P':
        add_log('军团须驻扎己方城池方可征兵。')
        refresh_ui()
        return
    if t == 'boat' and not leg.get('navy'):
        add_log('水师炮艇须在独立的水师军团中征募（海港组建）。')
        refresh_ui()
        return
    if leg.get('navy') and t not in ('boat', 'warship'):
        add_log('水师军团只能征募水师舰艇，不能带陆军上船。')
        refresh_ui()
        return
    T = TYPES[t]
    if G['gold'] < T['gold'] or G['mp'] < T['mp']:
        return
    if len(leg['squads']) >= 10:
        add_log(leg['name'] + '已达规模上限（10队）。')
        refresh_ui()
        return
    cur = legion_people(leg)
    if cur >= LEGION_CAP:
        add_log(leg['name'] + '已达兵力上限（200人）。')
        refresh_ui()
        return
    G['gold'] -= T['gold']
    G['mp'] -= T['mp']
    sq = make_squad(t)
    bk_lv = G['up'].get(leg['city'], {}).get('barracks', 0) if c['owner'] == 'P' else 0
    if bk_lv > 0 and T['soldiers'] > 0:
        sq['n'] = int(round(sq['n'] * (1.0 + 0.15 * bk_lv)))
        sq['max'] = sq['n']
    if cur + sq['n'] > LEGION_CAP:
        sq['n'] = LEGION_CAP - cur
        sq['max'] = sq['n']
        add_log('在' + c['name'] + '为' + leg['name'] + '补充' + T['name'] + str(sq['n']) + '人，兵力补满至200人。')
    else:
        add_log('在' + c['name'] + '为' + leg['name'] + '征募' + T['name'] + '一队。')
    leg['squads'].append(sq)
    play_snd('click')
    refresh_ui()


def upgrade_city(cid, kind):
    if G['phase'] != 'map' or G['over']:
        return
    c = G['cities'][cid]
    if c['owner'] != 'P':
        return
    u = G['up'][cid]
    lv = u.get(kind, 0)
    if lv >= 2:
        return
    cost = up_cost(kind, lv)
    if G['gold'] < cost:
        return
    G['gold'] -= cost
    u[kind] = lv + 1
    if kind == 'wall':
        c['garrison'] = default_garrison('P', c)
        add_log(c['name'] + '城墙加固，守军增至' + str(len(c['garrison'])) + '队。')
    elif kind == 'market':
        add_log(c['name'] + '市集扩建，收入提升。')
    elif kind == 'barracks':
        c['garrison'] = default_garrison('P', c)
        add_log(c['name'] + '兵营落成 Lv%d：守军增至%d队，征兵规模+%d%%。' % (u[kind], len(c['garrison']), u[kind] * 15))
    elif kind == 'range':
        add_log(c['name'] + '靶场落成 Lv%d：本城作战火器伤害+%d%%。' % (u[kind], u[kind] * 15))
    elif kind == 'hospital':
        add_log(c['name'] + '医院落成 Lv%d：守军每回合额外恢复%d人。' % (u[kind], u[kind] * 10))
    elif kind == 'armory':
        add_log(c['name'] + '军械库落成 Lv%d：本城作战我军伤害+%d%%。' % (u[kind], u[kind] * 8))
    elif kind == 'depot':
        add_log(c['name'] + '粮仓落成 Lv%d：本城产金+%d%%。' % (u[kind], u[kind] * 15))
    else:
        add_log(c['name'] + '堡垒落成 Lv%d：本城防御多%d座机枪碉堡，耐久+%d%%。' % (u[kind], u[kind], u[kind] * 40))
    refresh_ui()


def dismiss_soldiers(men=0):
    if G['phase'] != 'map' or G['over']:
        return 0
    leg = cur_army()
    if leg is None or not leg.get('squads'):
        return 0
    sq = leg['squads'][-1]
    T = TYPES[sq['type']]
    k = int(sq['n']) if men <= 0 else min(int(men), int(sq['n']))
    if k <= 0:
        return 0
    sq['n'] = int(sq['n']) - k
    sq['max'] = max(1, int(sq['n']))
    if sq['n'] <= 0:
        leg['squads'].pop()
    rg = int(round(T['gold'] * k / max(1, T['soldiers']) * 0.5))
    rm = int(round(T['mp'] * k / max(1, T['soldiers']) * 0.5))
    G['gold'] += rg
    G['mp'] += rm
    add_log(leg['name'] + '遣退' + T['name'] + str(k) + '人，返还%d金%d兵源。' % (rg, rm))
    refresh_ui()
    return k


# ================= 海军（水师） =================
NAVY_COST = 80


def land_check_navy(leg):
    return


def toggle_navy():
    if G['phase'] != 'map' or G['over']:
        return
    leg = cur_army()
    if leg is None or leg['city'] < 0:
        return
    ls = G['player']['armies']
    if leg.get('navy'):
        ls.remove(leg)
        G['sel_legion'] = max(0, min(G['sel_legion'], len(ls) - 1))
        add_log(leg['name'] + '解散，舰艇一并退役。')
        refresh_ui()
        return
    c = G['cities'][leg['city']]
    if c['owner'] != 'P' or not c.get('port'):
        add_log('须驻扎我方海港城池（标“港”）才能组建水师军团。')
        refresh_ui()
        return
    if len(ls) >= 5:
        add_log('军团已达上限（5支），无法再组建水师军团。')
        refresh_ui()
        return
    if G['gold'] < NAVY_COST:
        add_log('组建水师军团需 %d 金。' % NAVY_COST)
        refresh_ui()
        return
    G['gold'] -= NAVY_COST
    G['legion_seq'] += 1
    nn = sum(1 for L in ls if L.get('navy'))
    names = ['水师第一军', '水师第二军', '水师第三军', '水师第四军']
    L = {'id': G['legion_seq'], 'name': names[min(3, nn)], 'city': c['id'], 'squads': [], 'moved': False, 'navy': True}
    ls.append(L)
    G['sel_legion'] = len(ls) - 1
    G['info_city'] = c['id']
    map_mark_dirty()
    add_log('在' + c['name'] + '组建' + L['name'] + '（独立军团）！可征水师炮艇、沿蓝色海路渡海征战。')
    refresh_ui()


# ================= 地图随机事件 =================
EVENT_KINDS = {
    'gold':  {'name': '商旅车队', 'glyph': '商', 'color': '#c9932e'},
    'mp':    {'name': '流民来投', 'glyph': '民', 'color': '#3f8fd0'},
    'arms':  {'name': '军械秘库', 'glyph': '械', 'color': '#8e58b5'},
    'rebel': {'name': '流寇巢穴', 'glyph': '寇', 'color': '#b8402f'},
    'grain': {'name': '丰年粮仓', 'glyph': '粮', 'color': '#2e9b5c'},
    'drill': {'name': '演武场', 'glyph': '武', 'color': '#d98a3a'},
    'forge': {'name': '军械工坊', 'glyph': '坊', 'color': '#a05fd0'},
    'airdrop': {'name': '空投补给', 'glyph': '投', 'color': '#4fa3d8'},
    'rally': {'name': '劳军演出', 'glyph': '演', 'color': '#d8a03a'},
}


def event_at(cid):
    for e in G.get('events', []):
        if e['city'] == cid:
            return e
    return None


def map_event_spawn(n=1):
    if 'events' not in G:
        G['events'] = []
    busy = set(e['city'] for e in G['events'])
    pool = [c['id'] for c in G['cities'] if c['id'] not in busy]
    if not pool:
        return
    near = set()
    for L in G['player']['armies']:
        if L['city'] >= 0:
            near.add(L['city'])
            for v in ADJ[L['city']]:
                near.add(v)
    near_pool = [cid for cid in pool if cid in near]
    kinds = ['gold', 'mp', 'arms', 'rebel', 'grain', 'drill', 'forge', 'airdrop', 'rally', 'gold', 'mp', 'airdrop']
    for _ in range(n):
        if near_pool and random.random() < 0.62:
            cid = random.choice(near_pool)
        elif pool:
            cid = random.choice(pool)
        else:
            break
        if cid in near_pool:
            near_pool.remove(cid)
        if cid in pool:
            pool.remove(cid)
        k = random.choice(kinds)
        if k == 'rebel' and G['cities'][cid]['owner'] == 'P':
            k = 'gold'
        G['events'].append({'city': cid, 'kind': k, 'life': 3})


def map_event_tick():
    evs = []
    for e in G.get('events', []):
        e['life'] = e.get('life', 1) - 1
        if e['life'] > 0:
            evs.append(e)
    G['events'] = evs


def trigger_event(ev):
    if ev in G['events']:
        G['events'].remove(ev)
    k = ev['kind']
    c = G['cities'][ev['city']]
    leg = cur_army()
    if k == 'gold':
        G['gold'] += 90
        add_log('【' + c['name'] + '·商旅车队】金 +90。')
    elif k == 'mp':
        G['mp'] += 24
        add_log('【' + c['name'] + '·流民来投】兵源 +24。')
    elif k == 'arms':
        _room = LEGION_CAP - legion_people(leg) if leg is not None else 0
        _opts = [t for t in ('rifle', 'smg', 'mg', 'sniper', 'dao') if TYPES[t]['soldiers'] <= _room]
        if leg is not None and not leg.get('navy') and len(leg['squads']) < 10 and _opts:
            tt = random.choice(_opts)
            leg['squads'].append(make_squad(tt))
            add_log('【' + c['name'] + '·军械秘库】' + leg['name'] + '免费获得' + TYPES[tt]['name'] + '一队！')
        else:
            G['gold'] += 60
            add_log('【' + c['name'] + '·军械秘库】军团无法再编入陆战小队，拆解换取金 +60。')
    elif k == 'rebel':
        if len(c['garrison']) > 0:
            c['garrison'].pop()
        G['gold'] += 40
        add_log('【' + c['name'] + '·流寇巢穴】剿灭流寇：该城守军 -1 队，金 +40。')
    elif k == 'grain':
        if c['owner'] == 'P':
            c['yield'] = min(6, c['yield'] + 1)
            add_log('【' + c['name'] + '·丰年粮仓】该城产量 +1。')
        else:
            G['gold'] += 50
            add_log('【' + c['name'] + '·丰年粮仓】购粮转售，金 +50。')
    elif k == 'drill':
        fixed = 0
        if leg is not None:
            for q in leg['squads']:
                if q['n'] < q['max']:
                    fixed += q['max'] - q['n']
                    q['n'] = q['max']
        if fixed:
            add_log('【' + c['name'] + '·演武场】' + leg['name'] + '整训补员 ' + str(fixed) + ' 人。')
        else:
            G['mp'] += 12
            add_log('【' + c['name'] + '·演武场】兵源 +12。')
    elif k == 'forge':
        if G['bonus']['atk'] >= 0.24:
            G['gold'] += 60
            add_log('【' + c['name'] + '·军械工坊】军工产能已满，折现金 +60。')
        else:
            G['bonus']['atk'] = round(G['bonus']['atk'] + 0.04, 4)
            G['bonus']['def_'] = round(G['bonus']['def_'] + 0.04, 4)
            add_log('【' + c['name'] + '·军械工坊】全军攻击、防御永久 +4%（当前 +' + str(int(round(G['bonus']['atk'] * 100))) + '%）。')
    elif k == 'airdrop':
        fixed = 0
        if leg is not None and not leg.get('navy'):
            for q in leg['squads']:
                if q['n'] < q['max']:
                    fixed += q['max'] - q['n']
                    q['n'] = q['max']
        if fixed:
            G['gold'] += 40
            add_log('【' + c['name'] + '·空投补给】' + leg['name'] + '补满兵员 ' + str(fixed) + ' 人，金 +40。')
        else:
            G['gold'] += 60
            add_log('【' + c['name'] + '·空投补给】缴获空投补给箱，金 +60。')
    elif k == 'rally':
        if G['bonus'].get('drum', 0) < 3:
            G['bonus']['drum'] = G['bonus'].get('drum', 0) + 1
            add_log('【' + c['name'] + '·劳军演出】士气大振：每战击鼓激励次数 +1（当前 +%d）。' % G['bonus']['drum'])
        else:
            G['gold'] += 70
            add_log('【' + c['name'] + '·劳军演出】将士士气已满，乡绅犒军折金 +70。')
    refresh_ui()


def end_turn():
    if G['phase'] != 'map' or G['over']:
        return
    G['pending_end'] = True
    ai_turn()
    if G['phase'] == 'battle':
        return
    finish_turn()


def finish_turn():
    gold = 0
    cnt = 0
    for c in G['cities']:
        if c['owner'] == 'P':
            gold += city_gold(c)
            cnt += 1
    _tx = TAX_CFG.get(G.get('tax', 'normal'), TAX_CFG['normal'])
    gold = int(round(gold * (1 + G['bonus']['goldPct']) * _tx['gold']))
    _ally_gold = 0
    for _fid, _dd in G.get('diplo', {}).items():
        if _dd.get('ally'):
            _ally_gold += 10
        if _dd.get('truce', 0) > 0:
            _dd['truce'] = int(_dd['truce']) - 1
            if _dd['truce'] == 0:
                add_log(FACTIONS[_fid]['name'] + '的停战协定到期，重新对我军虎视眈眈。')
        elif not _dd.get('ally') and _dd.get('rel', 0) > 0 and G['turn'] % 3 == 0:
            _dd['rel'] = max(0, int(_dd['rel']) - 2)
    _mp_gain = int(round((cnt * 6 + G['bonus']['mpTurn']) * _tx['mp']))
    G['gold'] += gold + G['bonus']['goldTurn'] + _ally_gold
    G['mp'] += _mp_gain
    _rp = G.get('report', {})
    G['report'] = {'turn': G['turn'], 'gold': gold + G['bonus']['goldTurn'] + _ally_gold, 'mp': _mp_gain,
                   'cap': _rp.get('cap', 0), 'lost': _rp.get('lost', 0), 'kills': _rp.get('kills', 0), 'tax': G.get('tax', 'normal')}
    for c in G['cities']:
        c['garrison'] = [q for q in c['garrison'] if q['n'] > 0]
        if not c['garrison'] and c['owner'] != 'N':
            c['garrison'] = default_garrison(c['owner'], c)
        gar_resupply(c, free=True, max_add=10 + 10 * int(G['up'].get(c['id'], {}).get('hospital', 0)))
    G['turn'] += 1
    for L in G['player']['armies']:
        L['moved'] = False
    G['pending_end'] = False
    G['_bcap'] = 0
    G['_blost'] = 0
    G['_bkills'] = 0
    random_event()
    map_event_tick()
    if random.random() < 0.8:
        map_event_spawn(1 if random.random() < 0.65 else 2)
    check_game_over()
    refresh_ui()
    if not G['over'] and G['turn'] % 5 == 0:
        offer_policy()
    if not G['over']:
        save_game()


def random_event():
    if random.random() > 0.33:
        return
    k = random.randrange(8)
    if k == 6:
        G['gold'] += 35
        G['mp'] += 10
        add_log('军械补给：兵工厂连夜赶工，金 +35、兵源 +10。')
    elif k == 7:
        G['mp'] += 12
        G['gold'] += 20
        add_log('夜袭敌营：我军小胜，金 +20、兵源 +12。')
    elif k == 0:
        G['mp'] += 18
        add_log('流民来投：兵源 +18。')
    elif k == 1:
        G['gold'] += 45
        add_log('商旅过境纳税：金 +45。')
    elif k == 2:
        G['gold'] = max(0, G['gold'] - 35)
        add_log('蝗灾过境：金 -35。')
    elif k == 3:
        if G['gold'] >= 20:
            G['gold'] -= 20
            G['mp'] += 14
            add_log('壮丁应募：金 -20，兵源 +14。')
    elif k == 4:
        G['gold'] += 30
        add_log('边市大开：金 +30。')
    else:
        G['mp'] = max(0, G['mp'] - 10)
        add_log('疫病流行：兵源 -10。')


def offer_policy():
    pool = [p for p in POLICIES if p['id'] not in G['policies']]
    if not pool:
        return
    random.shuffle(pool)
    opts = pool[:3]
    if G.get('auto_map'):
        pick_policy(opts[0])
        return

    def body(parent):
        tk.Label(parent, text='择一颁行，国策永久生效：', bg='#16212e', fg='#8fa0b3', font=F_S).pack(pady=(0, 6))
        for p in opts:
            btn = tk.Button(parent, text=p['name'] + '  —  ' + p['desc'], command=functools.partial(pick_policy, p),
                            bg='#243447', fg='#f0e6c8', activebackground='#3a5270', activeforeground='#ffe2a0',
                            relief='flat', font=F_M, anchor='w', padx=12, pady=7, cursor='hand2', takefocus=0,
                            wraplength=380, justify='left')
            btn.pack(fill='x', pady=3)

    open_modal('国策', body, '', None)


def pick_policy(p):
    p['apply'](G['bonus'])
    G['policies'].append(p['id'])
    close_modal()
    add_log('颁布国策「' + p['name'] + '」。')
    refresh_ui()


# ================= 敌方 AI（战略） =================
def bfs_next(start, is_goal):
    n = len(CITIES)
    prev = [-2] * n
    prev[start] = -1
    q = [start]
    head = 0
    while head < len(q):
        u = q[head]
        head += 1
        if u != start and is_goal(u):
            cur = u
            while prev[cur] != start and prev[cur] != -1:
                cur = prev[cur]
            if prev[cur] == -1:
                return None
            return cur
        for v in ADJ[u]:
            if prev[v] == -2:
                prev[v] = u
                q.append(v)
    return None


def ai_regrow(fid, fa):
    cap = next((c for c in G['cities'] if c.get('capital') == fid and c['owner'] == fid), None)
    if cap is None:
        cap = next((c for c in G['cities'] if c['owner'] == fid), None)
    if cap is None:
        return False
    fa['regrow'] += 1
    if fa['regrow'] >= 2:
        num = min(8, 4 + G['turn'] // 6 + (1 if G.get('diff') == 'hard' else 0))
        pool = ['rifle', 'smg', 'mg', 'dao', 'sniper', 'rocket', 'mortar', 'dao']
        _prk = 0
        for _L in G['player']['armies']:
            for _q in _L.get('squads', ()):
                if _q.get('type') in ('rocket', 'mortar'):
                    _prk += int(_q.get('n', 0))
        if _prk >= 18:
            pool = ['rifle', 'rocket', 'smg', 'mg', 'dao', 'rocket', 'sniper', 'mortar']
        sqs = [make_squad(t) for t in pool[:num]]
        tot = 0
        for q in sqs:
            if tot + q['n'] > LEGION_CAP:
                q['n'] = max(0, LEGION_CAP - tot)
            tot += q['n']
        fa['army'] = {'city': cap['id'], 'squads': [q for q in sqs if q['n'] > 0]}
        fa['regrow'] = 0
        add_log('斥候来报：' + FACTIONS[fid]['name'] + '在' + cap['name'] + '重整旗鼓！')
        return True
    return False


def ai_bfs_dist(start):
    dist = {start: 0}
    q = [start]
    while q:
        u = q.pop(0)
        for v in ADJ[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def ai_pick_step(fid, start, my_pow=None):
    dist = ai_bfs_dist(start)
    diplo = G['diplo'].get(fid, {})
    can_hit_p = (diplo.get('truce', 0) <= 0 and not diplo.get('ally'))
    diff = G.get('diff', 'normal')
    best = None
    bs = 1e18
    _pa = {}
    for _L in G['player']['armies']:
        _lc = _L.get('city')
        if _lc is not None and _lc >= 0:
            _pa[_lc] = _pa.get(_lc, 0.0) + legion_people(_L)
    for cid, d in dist.items():
        if cid == start or d <= 0:
            continue
        c = G['cities'][cid]
        ow = c['owner']
        if ow == 'P':
            if not can_hit_p:
                continue
            strg = gar_people(c) + _pa.get(cid, 0.0)
            _uu = G.get('up', {}).get(cid, {})
            strg += _uu.get('bunker', 0) * 16 + _uu.get('wall', 0) * 8 + _uu.get('range', 0) * 8 + _uu.get('armory', 0) * 8 + _uu.get('hospital', 0) * 6
            if _pa:
                for _v in ADJ[cid]:
                    if _v != cid and G['cities'][_v]['owner'] == 'P':
                        strg += _pa.get(_v, 0.0) * 0.5
            k = 0.03 if diff == 'hard' else (0.06 if diff == 'normal' else 0.25)
            sc = d * 10.0 + strg * k
            if diff == 'hard' and c.get('capital') == 'P':
                sc -= 10.0
            if diff == 'easy':
                sc += 14.0
            if my_pow and strg > my_pow * 1.35:
                sc += 60.0
            elif diff != 'hard' and my_pow and strg > my_pow * 1.2:
                sc += 45.0
        elif ow == 'N':
            sc = d * 10.0 + (2.0 if diff == 'hard' else 6.0) - (max(0, int(c.get('yield', 3)) - 2) * 0.6 if d > 1 else 0.0)
            if my_pow and gar_people(c) > my_pow * 0.95:
                sc += 55.0
        elif ow == fid:
            continue
        elif ow in FACTIONS:
            _gp = gar_people(c)
            if diff == 'hard':
                sc = d * 10.0 + 8.0 + _gp * 0.10
            elif diff == 'normal':
                sc = d * 10.0 + 14.0 + _gp * 0.14
            else:
                sc = d * 10.0 + 24.0 + _gp * 0.22
        else:
            continue
        if sc < bs:
            bs = sc
            best = cid
    if best is None:
        return None
    if best in ADJ[start]:
        return best
    return bfs_next(start, lambda cid: cid == best)


def ai_act_faction(fid):
    fa = G['factions'].get(fid)
    if fa is None:
        return
    diplo = G['diplo'].get(fid, {})
    diff = G.get('diff', 'normal')
    if diff == 'easy' and random.random() < 0.35:
        return
    acts = 2 if diff == 'hard' else 1
    for _ in range(acts):
        if G['phase'] == 'battle' or G['over']:
            return
        ea = fa['army']
        if (not ea['squads']) or ea['city'] < 0 or G['cities'][ea['city']]['owner'] != fid:
            ai_regrow(fid, fa)
            return
        _my_pow = sum(q.get('n', 0) for q in ea['squads'] if q.get('n', 0) > 0)
        step = ai_pick_step(fid, ea['city'], _my_pow)
        if step is None:
            return
        c = G['cities'][step]
        if c['owner'] == 'P':
            if diplo.get('truce', 0) > 0 or diplo.get('ally'):
                return
            defs = list(c['garrison'])
            pids = []
            for L in G['player']['armies']:
                if L['city'] == c['id']:
                    sqs = [s for s in L['squads'] if s['n'] > 0]
                    if sqs:
                        defs += sqs
                        pids.append(L['id'])
            start_battle({'city': c['id'], 'attackers': [s for s in ea['squads'] if s['n'] > 0], 'defenders': defs,
                          'attacker': 'E', 'legion': 0, 'from': ea['city'], 'pDefIds': pids, 'fid': fid})
            return
        elif c['owner'] == 'N':
            c['owner'] = fid
            c['garrison'] = default_garrison(fid, c)
            ea['city'] = c['id']
            add_log(FACTIONS[fid]['name'] + '攻占了' + c['name'] + '。')
        else:
            ow = c['owner']
            if ow not in FACTIONS:
                return
            d_army = None
            for _ofid in FACTION_ORDER:
                if _ofid == fid:
                    continue
                _ofa = G['factions'].get(_ofid)
                if _ofa and _ofa['army']['city'] == c['id'] and any(q.get('n', 0) > 0 for q in _ofa['army']['squads']):
                    d_army = _ofa['army']
                    break
            defs = list(c['garrison'])
            if d_army is not None:
                defs += [q for q in d_army['squads'] if q.get('n', 0) > 0]
            atk = sum(q.get('n', 0) for q in ea['squads'] if q.get('n', 0) > 0)
            dp = sum(q.get('n', 0) for q in defs if q.get('n', 0) > 0)
            if atk <= 0:
                return
            need = 0.80 if diff == 'hard' else (0.95 if diff == 'normal' else 1.15)
            if dp <= 0 or atk >= dp * need:
                cas = min(0.40, 0.10 + 0.16 * min(1.0, dp / float(max(1, atk))))
                for q in ea['squads']:
                    if q.get('n', 0) > 0:
                        q['n'] = max(1, int(round(q['n'] * (1.0 - cas))))
                old_cap = c.get('capital')
                c['owner'] = fid
                c['garrison'] = default_garrison(fid, c)
                ea['city'] = c['id']
                if d_army is not None:
                    for q in d_army['squads']:
                        if q.get('n', 0) > 0:
                            q['n'] = int(round(q['n'] * 0.45))
                    d_army['squads'] = [q for q in d_army['squads'] if q.get('n', 0) > 0]
                    _rem = [x for x in G['cities'] if x['owner'] == ow]
                    if _rem:
                        _ncap = next((x for x in _rem if x.get('capital') == ow), _rem[0])
                        _ncap['capital'] = ow
                        if isinstance(G.get('caps'), dict):
                            G['caps'][ow] = _ncap['id']
                        d_army['city'] = _ncap['id']
                    else:
                        d_army['city'] = -1
                if old_cap:
                    reassign_capital(old_cap)
                add_log(FACTIONS[fid]['name'] + '击溃' + FACTIONS[ow]['name'] + '守军，攻占了' + c['name'] + '。')
                if diff == 'hard':
                    continue
                return
            cas = 0.28 if diff == 'hard' else (0.22 if diff == 'normal' else 0.14)
            for q in ea['squads']:
                if q.get('n', 0) > 0:
                    q['n'] = max(1, int(round(q['n'] * (1.0 - cas))))
            if d_army is not None:
                for q in d_army['squads']:
                    if q.get('n', 0) > 0:
                        q['n'] = max(1, int(round(q['n'] * 0.92)))
            add_log(FACTIONS[fid]['name'] + '进攻' + c['name'] + '受挫，被' + FACTIONS[ow]['name'] + '守军击退。')
        return


def ai_turn():
    G['ai_left'] = list(FACTION_ORDER)
    ai_continue()


def ai_continue():
    while G['ai_left']:
        if G['phase'] == 'battle' or G['over']:
            return
        fid = G['ai_left'].pop(0)
        ai_act_faction(fid)


def reassign_capital(old_owner):
    if old_owner != 'P' and old_owner not in FACTIONS:
        return None
    rem = [c for c in G['cities'] if c['owner'] == old_owner]
    for c in G['cities']:
        if c.get('capital') == old_owner:
            c['capital'] = None
    caps = G.get('caps')
    if not rem:
        if isinstance(caps, dict):
            caps.pop(old_owner, None)
        return None
    want = caps.get(old_owner) if isinstance(caps, dict) else None
    nc = next((c for c in rem if c['id'] == want), rem[0])
    nc['capital'] = old_owner
    if isinstance(caps, dict):
        caps[old_owner] = nc['id']
    return nc['id']


def fix_armies():
    pc = [c for c in G['cities'] if c['owner'] == 'P']
    cap = next((c for c in pc if c.get('capital') == 'P'), pc[0] if pc else None)
    for L in G['player']['armies']:
        L.setdefault('navy', False)
        if L['city'] < 0 or G['cities'][L['city']]['owner'] != 'P':
            if L.get('navy'):
                port = next((c for c in pc if c.get('port')), None)
                L['city'] = port['id'] if port else -1
            else:
                L['city'] = cap['id'] if cap else -1
    for fid in FACTION_ORDER:
        fa = G['factions'].get(fid)
        if fa is None:
            continue
        ea = fa['army']
        ok = ea['city'] >= 0 and G['cities'][ea['city']]['owner'] == fid
        if not ok:
            fc = [c for c in G['cities'] if c['owner'] == fid]
            fc_cap = next((c for c in fc if c.get('capital') == fid), fc[0] if fc else None)
            ea['city'] = fc_cap['id'] if fc_cap else -1
            if fc_cap is None:
                ea['squads'] = []
    if G['sel_legion'] >= len(G['player']['armies']):
        G['sel_legion'] = max(0, len(G['player']['armies']) - 1)


def check_game_over():
    if G['over']:
        return
    p = count_owner('P')
    e = ai_cities()
    if e == 0:
        G['over'] = 'win'
    elif p == 0:
        G['over'] = 'lose'
    if G['over']:
        show_end_modal()


# ================= 弹窗 =================
def build_modal():
    m = tk.Frame(UI['root'], bg='#16212e', highlightbackground='#ffe2a0', highlightthickness=1)
    UI['modal'] = m
    UI['modal_title'] = tk.Label(m, text='', bg='#16212e', fg='#ffe2a0', font=('Microsoft YaHei', 17, 'bold'))
    UI['modal_title'].pack(pady=(16, 6))
    UI['modal_content'] = tk.Frame(m, bg='#16212e')
    UI['modal_content'].pack(padx=22, pady=4, fill='both')
    UI['modal_btn'] = tk.Button(m, text='确定', command=on_modal_btn, bg='#d9a441', fg='#1d1405',
                                activebackground='#e8b855', activeforeground='#1d1405', relief='flat',
                                font=('Microsoft YaHei', 12, 'bold'), padx=26, pady=5, cursor='hand2', takefocus=0)
    UI['modal_btn'].pack(pady=(8, 16))


def open_modal(title, body_fn, btn_text, cb):
    _modal_cb[0] = cb
    UI['modal_title'].config(text=title)
    for w in UI['modal_content'].winfo_children():
        w.destroy()
    body_fn(UI['modal_content'])
    if btn_text:
        UI['modal_btn'].config(text=btn_text)
        UI['modal_btn'].pack(pady=(8, 16))
    else:
        UI['modal_btn'].pack_forget()
    UI['modal'].place(relx=0.5, rely=0.5, anchor='center', width=480)
    UI['modal'].lift()


def close_modal():
    UI['modal'].place_forget()


def on_modal_btn():
    cb = _modal_cb[0]
    _modal_cb[0] = None
    close_modal()
    if cb:
        cb()


def show_end_modal():
    win = G['over'] == 'win'
    if win:
        lines = ['群雄授首，天下归心！', '历时 %d 回合，你统一了全部%d座城池。' % (G['turn'], len(CITIES))]
    else:
        lines = ['城池尽失，霸业成空……', '共历 %d 回合。重整旗鼓，再战一局？' % G['turn']]

    def body(parent):
        tk.Label(parent, text=lines[0], bg='#16212e', fg='#d8d2c0', font=('Microsoft YaHei', 12), wraplength=400).pack(pady=4)
        tk.Label(parent, text=lines[1], bg='#16212e', fg='#8fa0b3', font=F_S, wraplength=400).pack(pady=2)

    def again():
        init_game()
        show_view('map')
        refresh_ui()
        show_general_select()

    open_modal('一统山河' if win else '山河沦陷', body, '再战一局', again)


def show_general_select():
    def body(parent):
        tk.Label(parent, text='乱世将起，择一主将，共图大业：', bg='#16212e', fg='#8fa0b3', font=F_S).pack(pady=(0, 6))
        for gid in GENERAL_IDS:
            g = GENERALS[gid]
            txt = '%s · %s\n%s：%s（冷却%d秒）' % (g['name'], g['title'], g['skName'], g['skDesc'], g['cd'])
            tk.Button(parent, text=txt, command=functools.partial(pick_general, gid), bg='#243447', fg='#f0e6c8',
                      activebackground='#3a5270', activeforeground='#ffe2a0', relief='flat', font=F_M,
                      anchor='w', padx=12, pady=6, cursor='hand2', takefocus=0, justify='left', wraplength=400).pack(fill='x', pady=3)

    open_modal('择将', body, '', None)


def pick_general(gid):
    G['general'] = gid
    close_modal()
    add_log('拜' + GENERALS[gid]['name'] + '为将，誓师出征！')
    refresh_ui()


# ================= 战场：障碍物与几何 =================
def seg_rect(ax, ay, bx, by, rx0, ry0, rx1, ry1):
    dx = bx - ax
    dy = by - ay
    t0 = 0.0
    t1 = 1.0
    for p, q in ((-dx, ax - rx0), (dx, rx1 - ax), (-dy, ay - ry0), (dy, ry1 - ay)):
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return t0 <= t1


def seg_point_dist(ax, ay, bx, by, px, py):
    dx = bx - ax
    dy = by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-9:
        return math.hypot(px - ax, py - ay)
    t = clamp(((px - ax) * dx + (py - ay) * dy) / l2, 0.0, 1.0)
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def los_clear(b, x0, y0, x1, y1):
    _mnx = x0 if x0 < x1 else x1
    _mxx = x1 if x0 < x1 else x0
    _mny = y0 if y0 < y1 else y1
    _mxy = y1 if y0 < y1 else y0
    for ox_, oy_, ow_, oh_ in _obs_rects(b):
        if ow_ < _mnx or ox_ > _mxx or oh_ < _mny or oy_ > _mxy:
            continue
        if seg_rect(x0, y0, x1, y1, ox_, oy_, ow_, oh_):
            return False
    for sm in b['smokes']:
        if seg_point_dist(x0, y0, x1, y1, sm['x'], sm['y']) < sm['r'] * 0.8:
            return False
    return True


def water_rule(b, stype, nx, ny):
    if b.get('terrain') == 'river':
        if stype == 'boat':
            ny = clamp(ny, RIVER_Y0 + 12.0, RIVER_Y1 - 12.0)
        elif stype:
            if (RIVER_Y0 - 2.0) < ny < (RIVER_Y1 + 2.0) and not (RIVER_BX0 - 8.0 <= nx <= RIVER_BX1 + 8.0):
                if ny < (RIVER_Y0 + RIVER_Y1) / 2.0:
                    ny = RIVER_Y0 - 3.0
                else:
                    ny = RIVER_Y1 + 3.0
    return nx, ny


def river_route(b, s, tx, ty):
    if b.get('terrain') != 'river' or s['type'] == 'boat':
        return tx, ty
    y = s['y']
    if y <= RIVER_Y0:
        side = 0
    elif y >= RIVER_Y1:
        side = 1
    else:
        return tx, ty
    if ty <= RIVER_Y0:
        tside = 0
    elif ty >= RIVER_Y1:
        tside = 1
    else:
        tside = -1
    in_corr = (RIVER_BX0 + 16.0 <= tx <= RIVER_BX1 - 16.0)
    if in_corr and tside == -1:
        if not (RIVER_BX0 + 16.0 <= s['x'] <= RIVER_BX1 - 16.0):
            return clamp(s['x'], RIVER_BX0 + 18.0, RIVER_BX1 - 18.0), (RIVER_Y0 - 26.0 if side == 0 else RIVER_Y1 + 26.0)
        return tx, ty
    if tside == side:
        return tx, ty
    bx = clamp(s['x'], RIVER_BX0 + 18.0, RIVER_BX1 - 18.0)
    if not (RIVER_BX0 + 16.0 <= s['x'] <= RIVER_BX1 - 16.0):
        return bx, (RIVER_Y0 - 26.0 if side == 0 else RIVER_Y1 + 26.0)
    if side == 0:
        if y > RIVER_Y0 - 6.0:
            return bx, RIVER_Y1 + 26.0
        return bx, RIVER_Y0 - 18.0
    if y < RIVER_Y1 + 6.0:
        return bx, RIVER_Y0 - 26.0
    return bx, RIVER_Y1 + 18.0


def _obs_rects(b):
    obb = b.get('_obb')
    n = len(b['obstacles'])
    if obb is None or b.get('_obbn') != n:
        obb = b['_obb'] = [(o['x'], o['y'], o['x'] + o['w'], o['y'] + o['h']) for o in b['obstacles']]
        b['_obbn'] = n
    return obb


OBS_ROWS = 12


def _obs_rows(b):
    n = len(b['obstacles'])
    rb = b.get('_obsrb')
    if rb is not None and b.get('_obsrb_n') == n:
        return rb
    obb = _obs_rects(b)
    hh = BH / float(OBS_ROWS)
    rb = [[] for _ in range(OBS_ROWS)]
    for x0, y0, x1, y1 in obb:
        r0 = int(max(0.0, y0 - 24.0) // hh)
        r1 = int(min(BH - 0.01, y1 + 24.0) // hh)
        if r0 < 0:
            r0 = 0
        if r1 >= OBS_ROWS:
            r1 = OBS_ROWS - 1
        for rr in range(r0, r1 + 1):
            rb[rr].append((x0, y0, x1, y1))
    b['_obsrb'] = rb
    b['_obsrb_n'] = n
    return rb


def resolve_pos(b, nx, ny, r, stype=None):
    nx = clamp(nx, 24, BW - 24)
    ny = clamp(ny, 30, BH - 30)
    rb = b.get('_obsrb')
    if rb is None or b.get('_obsrb_n') != len(b['obstacles']):
        rb = _obs_rows(b)
    _ri = int(ny // (BH / float(OBS_ROWS)))
    if _ri < 0:
        _ri = 0
    if _ri >= OBS_ROWS:
        _ri = OBS_ROWS - 1
    for ox_, oy_, ow_, oh_ in rb[_ri]:
        x0 = ox_ - r
        y0 = oy_ - r
        x1 = ow_ + r
        y1 = oh_ + r
        if x0 < nx < x1 and y0 < ny < y1:
            dl = nx - x0
            dr = x1 - nx
            dt = ny - y0
            db = y1 - ny
            m = min(dl, dr, dt, db)
            if m == dl:
                nx = x0
            elif m == dr:
                nx = x1
            elif m == dt:
                ny = y0
            else:
                ny = y1
    nx, ny = water_rule(b, stype, nx, ny)
    return nx, ny


def has_cover(b, tx, ty, sx, sy):
    d = math.hypot(sx - tx, sy - ty)
    if d < 1e-6:
        return False
    ux = (sx - tx) / d
    uy = (sy - ty) / d
    px = tx + ux * 28
    py = ty + uy * 28
    rb = b.get('_obsrb')
    if rb is None or b.get('_obsrb_n') != len(b['obstacles']):
        rb = _obs_rows(b)
    _ri = int(py // (BH / float(OBS_ROWS)))
    if _ri < 0:
        _ri = 0
    if _ri >= OBS_ROWS:
        _ri = OBS_ROWS - 1
    for ox_, oy_, ow_, oh_ in rb[_ri]:
        if ox_ - 8 < px < ow_ + 8 and oy_ - 8 < py < oh_ + 8:
            return True
    return False


def gen_obstacles(terrain, defender_side):
    obs = []
    if terrain == 'sea':
        return obs
    wx = 262 if defender_side == 'P' else 938
    obs.append({'x': wx - 7, 'y': 34, 'w': 14, 'h': 104, 'kind': 'wall'})
    obs.append({'x': wx - 7, 'y': 542, 'w': 14, 'h': 104, 'kind': 'wall'})

    def overlap(x, y, w, h, pad):
        for o in obs:
            if x < o['x'] + o['w'] + pad and x + w + pad > o['x'] and y < o['y'] + o['h'] + pad and y + h + pad > o['y']:
                return True
        return False

    def add(kind, count, w, h):
        tries = 0
        while count > 0 and tries < count * 60:
            tries += 1
            x = random.uniform(330, 870 - w)
            y = random.uniform(70, 610 - h)
            if overlap(x, y, w, h, 52):
                continue
            obs.append({'x': round(x), 'y': round(y), 'w': w, 'h': h, 'kind': kind})
            count -= 1

    add('lowwall', 2, 14, 112)
    add('sandbag', 4, 48, 14)
    add('sandbag', 2, 14, 48)
    add('rock', 4, 34, 26)
    add('crate', 4, 24, 24)
    if terrain == 'forest':
        add('rock', 3, 36, 30)
    if terrain == 'river':
        add('sandbag', 2, 48, 14)
    if terrain == 'mountain':
        add('rock', 5, 38, 32)
    if terrain == 'swamp':
        add('rock', 1, 34, 26)
    if terrain == 'snow':
        add('crate', 2, 24, 24)
    if terrain == 'desert':
        add('sandbag', 2, 48, 14)
    return obs


# ================= 战场：创建 =================
def find_squad(b, sid):
    bi = b.get('by_id')
    if bi is not None:
        return bi.get(sid)
    for s in b['squads']:
        if s['id'] == sid:
            return s
    return None


def grid_near(b, x, y, r):
    g = b.get('grid')
    if not g:
        return [t for t in b['squads'] if t['alive'] > 0 and t['state'] != 'rout' and not t['gone']]
    c = 96
    x0 = int((x - r) // c)
    x1 = int((x + r) // c)
    y0 = int((y - r) // c)
    y1 = int((y + r) // c)
    if (x1 - x0 + 1) * (y1 - y0 + 1) > 24:
        out = []
        for (cx, cy), cell in g.items():
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                out.extend(cell)
        return out
    out = []
    for cx in range(x0, x1 + 1):
        for cy in range(y0, y1 + 1):
            cell = g.get((cx, cy))
            if cell:
                out.extend(cell)
    return out


def active_count(b, side):
    _n = 0
    for s in b['squads']:
        if s['side'] == side and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']:
            _n += 1
    return _n


def melee_reach(a, c):
    return TYPES[a['type']]['radius'] + TYPES[c['type']]['radius'] + 12


def enemy_atk_scale():
    return 1 + min(0.45, ((G['turn'] - 1) // 3) * 0.06)


def pick_weather():
    k = random.choice(WEATHER_KEYS)
    return WEATHERS[k]


def unit_disk(n):
    ga = 2.399963229728653
    pts = []
    rot = random.uniform(0.0, TAU)
    for k in range(n):
        rr = math.sqrt((k + 0.62) / max(1, n))
        rr = min(1.0, rr * random.uniform(0.78, 1.06))
        a = k * ga + rot + random.uniform(-0.24, 0.24)
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    return pts


def create_battle(cfg):
    city_obj = G['cities'][cfg['city']]
    bterr = city_obj['terrain']
    if cfg.get('attacker') == 'P' and cfg.get('legion'):
        for _L in G['player']['armies']:
            if _L['id'] == cfg['legion'] and _L.get('navy'):
                if city_obj.get('port'):
                    bterr = 'sea'
                break
    terr = TERRAIN[bterr]
    wth = pick_weather()
    defender_side = 'E' if cfg['attacker'] == 'P' else 'P'
    b = {
        'city': cfg['city'], 'attacker': cfg['attacker'], 'from': cfg.get('from', -1),
        'legion': cfg.get('legion', 0), 'pDefIds': list(cfg.get('pDefIds', [])), 'fid': cfg.get('fid', 'E'),
        'time': 0.0, 'paused': True, 'started': False, 'speed': 1, 'over': None, 'overT': 0.0,
        'shown': False, 'applied': False, 'drum': 3 + G['bonus']['drum'],
        'squads': [], 'projs': [], 'fx': [], 'sel': set(), 'drag': None,
        'aiT': 0.0, 'lastCombat': 0.0, 'mouse': (-1.0, -1.0), 'aimMode': None, 'buff': None,
        'eRally': False, 'skillCd': 0.0, 'skillMax': GENERALS[G['general']]['cd'],
        'stat': {'pLost': 0, 'eLost': 0}, 'terrain': bterr, 'weather': wth,
        'lastT': time.time(), 'canvas_ready': False,
        'obstacles': gen_obstacles(bterr, defender_side), 'buildings': [],
        'smokes': [], 'smokeLeft': 3, 'barrage': [], 'drones': [], 'airRuns': [],
        'aiStance': 'assault', 'aiStanceT': 10.0, 'pauto': False, 'stance': 'auto',
        'mods': {
            'speed': terr['speed'] * wth['speed'], 'melee': terr['melee'], 'rngAdd': terr['rngAdd'],
            'rngMul': wth['rngMul'], 'rngDmg': terr['rngDmg'] * wth['rngDmg'], 'cavCharge': terr['cavCharge'],
        },
    }
    _arm_lv = 0
    if cfg['attacker'] == 'P':
        fcid = cfg.get('from', -1)
        if 0 <= fcid < len(G['cities']) and G['cities'][fcid]['owner'] == 'P':
            _arm_lv = int(G['up'].get(fcid, {}).get('armory', 0))
        if city_obj['owner'] == 'P':
            _arm_lv = max(_arm_lv, int(G['up'].get(city_obj['id'], {}).get('armory', 0)))
    else:
        if city_obj['owner'] == 'P':
            _arm_lv = int(G['up'].get(city_obj['id'], {}).get('armory', 0))
    b['armLv'] = _arm_lv
    b['armMul'] = 1.0 + 0.08 * _arm_lv
    e_atk = enemy_atk_scale()

    def place(side, lst):
        total = len(lst)
        spacing = min(84, 520.0 / (total - 1)) if total > 1 else 0
        for i, q in enumerate(lst):
            is_p = side == 'P'
            bw = G['bonus'] if is_p else ZERO_BONUS
            qtype = 'boat' if (b['terrain'] == 'sea' and q['type'] != 'boat') else q['type']
            depth = 1 if qtype in ('mg', 'sniper', 'mortar', 'boat', 'rocket') else 0
            px = 210 - depth * 80 if is_p else BW - 210 + depth * 80
            py = BH / 2.0 + (i - (total - 1) / 2.0) * spacing
            if qtype == 'dao':
                py = clamp(py + (-30 if is_p else 30), 90, BH - 90)
            if b['terrain'] == 'river':
                if qtype == 'boat':
                    py = clamp(py, RIVER_Y0 + 50, RIVER_Y1 - 50)
                elif RIVER_Y0 - 12 <= py <= RIVER_Y1 + 12:
                    py = py + (-88 if py <= 340 else 88)
            if b['terrain'] == 'river' and qtype != 'boat':
                py = clamp(py, 60, BH - 60)
            n = max(0, int(q['n']))
            fry0 = 24.0 if total <= 1 else min(24.0, max(16.0, spacing * 0.29))
            disk = unit_disk(max(1, n))
            for k in range(n):
                _battle_seq[0] += 1
                sx = clamp(px + disk[k][0] * 58.0 + random.uniform(-3.0, 3.0), 20, BW - 20)
                sy = clamp(py + disk[k][1] * fry0 + random.uniform(-3.0, 3.0), 24, BH - 24)
                sq = {
                    'id': _battle_seq[0], 'side': side, 'type': qtype, 'max': 1, 'alive': 1,
                    'x': sx, 'y': sy, 'facing': 0.0 if is_p else math.pi,
                    'state': 'idle', 'order': None, 'hold': False, 'charge_ready': False, 'prone': False, 'suppress': 0.0, 'emp': 0.0, 'burn': 0.0, 'focus': 0,
                    'cd': 0.5 + random.random() * 0.8, 'rcd': 0.9 + random.random() * 0.9, 'stuckT': 0.0,
                    'dmg_acc': 0.0, 'last_hit': -99.0, 'in_melee': False, 'hit_flash': 0.0, 'inspired': 0.0,
                    'gone': False, 'morale': 100.0,
                    'b_atk': ((1 + bw['atk']) * b['armMul']) if is_p else (1 + (e_atk - 1)),
                    'b_def': (1 - bw['def_']) if is_p else 1.0,
                    'b_spd': (1 + bw['speed']) if is_p else 1.0,
                    'b_rng': ((1 + bw['rangedDmg']) * b['armMul']) if is_p else 1.0,
                    'b_range': bw['rangedRange'] if is_p else 0,
                    'frx': 7.0, 'fry': 5.0, 'slots': [(0.0, 0.0)],
                    'scatter': [(random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0))],
                    'wob': [random.uniform(0.0, TAU)],
                    'ox': [0.0], 'oy': [0.0],
                    'ux': [sx], 'uy': [sy],
                    'mhp': SOLDIER_HP,
                    'shp': [SOLDIER_HP],
                    'live': [0],
                    'live_ver': 0,
                    'troops': 1.0,
                    'mtgt': 0, 'maq': random.random() * 0.12,
                    'ftgt': 0, 'faq': random.random() * 0.3,
                    'grp': i, 'nest': 0,
                }
                b['squads'].append(sq)

    if cfg['attacker'] == 'P':
        place('P', cfg['attackers'])
        place('E', cfg['defenders'])
    else:
        place('P', cfg['defenders'])
        place('E', cfg['attackers'])
    p_own_city = (city_obj['owner'] == 'P' and bterr != 'sea')
    p_up = G['up'].get(city_obj['id'], {}) if p_own_city else {}
    nest_cnt = 3 + int(p_up.get('bunker', 0))
    nest_hp = MG_HP * (1.0 + 0.4 * int(p_up.get('bunker', 0)))
    rng_lv = int(p_up.get('range', 0))
    if rng_lv > 0:
        b['mods']['rngDmg'] *= (1.0 + 0.15 * rng_lv)
    b['nests'] = []
    nid = 0
    cands = [(600, 170), (600, 510), (450, 340), (750, 340), (600, 340),
             (380, 170), (820, 170), (380, 510), (820, 510), (300, 340), (900, 340),
             (600, 90), (600, 590), (500, 250), (700, 250), (500, 430), (700, 430)]
    free = []
    if b['terrain'] == 'sea':
        cands = []
    for cx, cy in cands:
        ok = True
        if b['terrain'] == 'river' and RIVER_Y0 - 26 < cy < RIVER_Y1 + 26:
            ok = False
        for ob in b['obstacles']:
            if ob['x'] - 28 < cx < ob['x'] + ob['w'] + 28 and ob['y'] - 28 < cy < ob['y'] + ob['h'] + 28:
                ok = False
                break
        if ok:
            free.append((cx, cy))
    for cx, cy in free:
        if len(b['nests']) >= nest_cnt:
            break
        nid += 1
        b['nests'].append({'id': nid, 'x': float(cx), 'y': float(cy), 'side': None, 'gunner': 0,
                           'tgt': 0, 'aq': 0.0, 'cd': 0.12, 'angle': (0.0 if cfg['attacker'] == 'P' else math.pi),
                           'hit_flash': 0.0, 'shots': 0, 'hp': nest_hp, 'maxhp': nest_hp, 'dead': False})
    if b['terrain'] != 'sea':
        bdef = 'E' if cfg['attacker'] == 'P' else 'P'
        bcands = [('tower', 330, 150), ('armory', 870, 150), ('hospital', 330, 530), ('tower', 870, 530), ('radio', 600, 340), ('radio', 600, 150), ('radio', 600, 530), ('shelter', 450, 230), ('shelter', 750, 450), ('howitzer', 600, 440), ('drone', 450, 530), ('flamer', 750, 230), ('airstrip', 900, 340)]
        for bt, cx0, cy0 in bcands:
            picked = None
            for _yo in (0, 60, -60, 120, -120):
                for off in (0, 40, -40, 80, -80, 120, -120, 160, -160, 200, -200):
                    cx = clamp(cx0 + off, 90, BW - 90)
                    cy = clamp(cy0 + _yo, 72, BH - 72)
                    if b['terrain'] == 'river' and RIVER_Y0 - 34 < cy < RIVER_Y1 + 34:
                        cy = 96.0 if cy < 340 else BH - 96.0
                    ok = True
                    for ob in b['obstacles']:
                        if ob['x'] - 34 < cx < ob['x'] + ob['w'] + 34 and ob['y'] - 34 < cy < ob['y'] + ob['h'] + 34:
                            ok = False
                            break
                    if ok:
                        for nn in b['nests']:
                            if math.hypot(nn['x'] - cx, nn['y'] - cy) < 62:
                                ok = False
                                break
                    if ok:
                        for eb in b['buildings']:
                            if math.hypot(eb['x'] - cx, eb['y'] - cy) < 90:
                                ok = False
                                break
                    if ok:
                        picked = (cx, cy)
                        break
                if picked is not None:
                    break
            if picked is None:
                continue
            cx, cy = picked
            bhp = 400.0
            if bt == 'radio' and any(eb['type'] == 'radio' for eb in b['buildings']):
                continue
            b['buildings'].append({'id': len(b['buildings']) + 1, 'type': bt, 'x': float(cx), 'y': float(cy),
                                   'side': bdef, 'hp': bhp, 'maxhp': bhp, 'dead': False, 'cd': 0.0,
                                   'hit_flash': 0.0, 'flameT': 0.0, 'fa': 0.0, 'fx': 0.0, 'fy': 0.0, 'aura': {'tower': 160.0, 'armory': 150.0, 'hospital': 140.0, 'radio': 150.0, 'shelter': 170.0, 'howitzer': 430.0, 'drone': 460.0, 'flamer': 150.0, 'airstrip': 620.0}.get(bt, 140.0)})
    return b


def start_battle(cfg):
    G['phase'] = 'battle'
    G['battle'] = create_battle(cfg)
    show_view('battle')
    setup_battle_canvas(G['battle'])
    UI['root'].after(16, battle_tick)


# ================= 战场：数值 =================
def _sq_rcd(b, s, T):
    r = T['rcd']
    if building_aura(b, s, 'radio') is not None:
        r *= 0.88
    if s.get('emp', 0.0) > 0:
        r *= 1.3
    return r


def sq_speed(b, s):
    _n = b.get('_aurN')
    _rk = (1 if s['prone'] else 0) | (2 if s['inspired'] > 0 else 0) | (4 if s['suppress'] > 0 else 0) | (8 if (s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'rage') else 0) | (16 if s.get('emp', 0.0) > 0 else 0)
    if s.get('_spdN') == _n and s.get('_spd') is not None and abs(s['x'] - s.get('_spdX', 9999.0)) < 6.0 and abs(s['y'] - s.get('_spdY', 9999.0)) < 6.0 and s.get('_spdK') == _rk:
        return s['_spd']
    sp = TYPES[s['type']]['speed'] * s['b_spd'] * b['mods']['speed']
    if s['inspired'] > 0:
        sp *= 1.12
    if s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'rage':
        sp *= 1.15
    if s['prone']:
        sp *= 0.55
    if s['suppress'] > 0:
        sp *= 0.88
    if s.get('emp', 0.0) > 0:
        sp *= 0.88
    if building_aura(b, s, 'radio') is not None:
        sp *= 1.08
    if b['terrain'] == 'river' and s['type'] != 'boat' and RIVER_Y0 < s['y'] < RIVER_Y1:
        if not (RIVER_BX0 - 10 <= s['x'] <= RIVER_BX1 + 10):
            sp *= 0.62
    s['_spd'] = sp
    s['_spdN'] = _n
    s['_spdX'] = s['x']
    s['_spdY'] = s['y']
    s['_spdK'] = _rk
    return sp


def squad_refresh(t):
    shp = t['shp']
    live = [i for i in t['live'] if shp[i] > 0]
    if len(live) != len(t['live']):
        t['live'] = live
        t['live_ver'] += 1
    t['alive'] = len(live)
    t['troops'] = sum(shp[i] for i in live) / t['mhp']
    return live


def note_deaths(b, t, dead):
    if dead <= 0:
        return
    if t['side'] == 'P':
        b['stat']['pLost'] += dead
    else:
        b['stat']['eLost'] += dead
    b['lastCombat'] = b['time']


def apply_damage(b, t, dmg, fx=None, fy=None):
    if dmg <= 0 or not t['live']:
        return 0
    if t.get('nest'):
        return 0
    hp = dmg * t['mhp']
    shp = t['shp']
    live = t['live']
    if fx is not None:
        live = sorted(live, key=lambda i: (t['ux'][i] - fx) ** 2 + (t['uy'][i] - fy) ** 2)
    else:
        live = sorted(live, key=lambda i: shp[i])
    dead = 0
    for i in live:
        if hp <= 0:
            break
        h = shp[i]
        if hp >= h:
            hp -= h
            shp[i] = 0.0
            dead += 1
        else:
            shp[i] = h - hp
            hp = 0.0
    squad_refresh(t)
    if dead > 0:
        note_deaths(b, t, dead)
    return dead


apply_kills = apply_damage


def _bt_index(b):
    d = {}
    for bd in b.get('buildings', ()):
        if bd.get('dead'):
            continue
        d.setdefault(bd['type'], []).append((bd['x'], bd['y'], float(bd.get('aura', 140.0)), bd.get('side')))
    b['_bt'] = d
    return d


def building_aura(b, s, bt):
    n = b.get('_aurN')
    c = s.get('_aur')
    if s.get('_aurN') != n or c is None:
        s['_aurN'] = n
        c = s['_aur'] = {}
        s['_aurX'] = s['x']
        s['_aurY'] = s['y']
    elif abs(s['x'] - s['_aurX']) > 6.0 or abs(s['y'] - s['_aurY']) > 6.0:
        c = s['_aur'] = {}
        s['_aurX'] = s['x']
        s['_aurY'] = s['y']
    if bt in c:
        return c[bt]
    v = _building_aura_raw(b, s, bt)
    c[bt] = v
    return v


def _building_aura_raw(b, s, bt):
    d = b.get('_bt')
    if d is None:
        d = _bt_index(b)
    lst = d.get(bt)
    if not lst:
        return None
    sd = s.get('side')
    sx = s['x']
    sy = s['y']
    for x, y, r, side in lst:
        if side != sd:
            continue
        dx = x - sx
        dy = y - sy
        rr = r + 24.0
        if dx * dx + dy * dy <= rr * rr:
            return True
    return None


def _heal_spot(b, side, s):
    d = b.get('_bt')
    if d is None:
        d = _bt_index(b)
    best = None
    bd_ = 1e18
    for x, y, r, sd in d.get('hospital', ()):
        if sd != side:
            continue
        dd = (x - s['x']) ** 2 + (y - s['y']) ** 2
        if best is None or dd < bd_:
            bd_ = dd
            best = (x, y)
    return best


def building_dmg_mul(b, s):
    return 1.2 if building_aura(b, s, 'armory') is not None else 1.0


def building_def_mul(b, s):
    return 0.85 if building_aura(b, s, 'shelter') is not None else 1.0


def damage_building(b, bd, dmg):
    if bd.get('dead'):
        return
    bd['hp'] -= dmg
    bd['hit_flash'] = 0.18
    if bd['hp'] <= 0:
        bd['hp'] = 0.0
        bd['dead'] = True
        b['_bt'] = None
        b['_aurN'] = b.get('_aurN', 0) + 1
        b['fx'].append({'type': 'boom', 'x': bd['x'], 'y': bd['y'], 'r': 46, 't': 0.0, 'dur': 0.5})
        b['fx'].append({'type': 'text', 'txt': BUILDINGS[bd['type']]['name'] + '被毁', 'x': bd['x'], 'y': bd['y'] - 30, 't': 0.0, 'dur': 1.1})


BUILDINGS = {
    'tower': {'name': '瞭望塔', 'desc': '范围内友军射程+22%', 'color': '#8fd0ff'},
    'armory': {'name': '弹药库', 'desc': '范围内友军伤害+20%', 'color': '#f4c64e'},
    'hospital': {'name': '野战医院', 'desc': '缓慢治疗范围内友军', 'color': '#8fe3b4'},
    'radio': {'name': '通讯站', 'desc': '范围内友军攻速 +12%、移速 +8%', 'color': '#ff9fd0'},
    'shelter': {'name': '掩体', 'desc': '范围内友军所受伤害 -15%', 'color': '#c9a2ff'},
    'howitzer': {'name': '榴弹炮台', 'desc': '每 5 秒向范围内敌军曲射一发榴弹（范围伤害）', 'color': '#ff9a5c'},
    'drone': {'name': '无人机巢', 'desc': '每 7 秒放飞电子战无人机，干扰范围内敌军：射程 -25%、射速 -30%、移速 -12%，持续 4 秒', 'color': '#7fe3d4'},
    'flamer': {'name': '喷火碉堡', 'desc': '每 0.5 秒向 150 范围内敌群喷射火焰锥，灼烧锥内敌军并点燃（每秒 0.25 伤害，持续 3 秒），近距压制极强', 'color': '#d94b2b'},
    'airstrip': {'name': '前线机场', 'desc': '每 18 秒呼叫轰炸机，向 620 范围内最密集敌群投下三枚航弹（每枚范围 48），可覆盖集群并重创建筑', 'color': '#e0c341'},
}
FLAME_LAYERS = ((1.0, 16.0), (0.8, 10.5), (0.52, 5.5))
AIR_PTS = ((-22.0, -9.0), (4.0, -8.0), (20.0, 0.0), (4.0, 8.0), (-22.0, 9.0), (-11.0, 0.0))
AIR_BOMB_R = 48.0
AIR_BOMB_DMG = 1.6
AIR_RUN_DUR = 1.8


def squad_range(b, s):
    T = TYPES[s['type']]
    if not T['ranged']:
        return 0
    _rk = (1 if s.get('emp', 0.0) > 0 else 0) | (2 if (s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'snipe') else 0)
    if s.get('_rngK') == _rk and s.get('_rngN') == b.get('_aurN') and abs(s['x'] - s.get('_rngX', 9999.0)) < 6.0 and abs(s['y'] - s.get('_rngY', 9999.0)) < 6.0 and s.get('_rng') is not None:
        return s['_rng']
    r = T['range'] * b['mods']['rngMul'] + b['mods']['rngAdd'] + s['b_range']
    if s.get('emp', 0.0) > 0:
        r *= 0.75
    if building_aura(b, s, 'tower') is not None:
        r *= 1.22
    if s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'snipe':
        r *= 1.25
    s['_rng'] = r
    s['_rngK'] = _rk
    s['_rngN'] = b.get('_aurN')
    s['_rngX'] = s['x']
    s['_rngY'] = s['y']
    return r


def melee_hit(b, s, t):
    TS = TYPES[s['type']]
    mod = EFF[s['type']][t['type']]
    flank = 0.0
    diff = abs(ang_norm(math.atan2(s['y'] - t['y'], s['x'] - t['x']) - t['facing']))
    if diff > 2.15:
        mod *= 1.7
        flank = 1.0
    elif diff > 0.9:
        mod *= 1.2
        flank = 0.5
    if t['hold']:
        mod *= 0.8
    charge = 1.0
    if s['charge_ready']:
        charge = 1.9 * b['mods']['cavCharge'] if s['type'] == 'dao' else 1.45
        s['charge_ready'] = False
    dmg = s['troops'] * TS['melee'] * mod * charge * (0.85 + random.random() * 0.3)
    dmg *= s['b_atk'] * b['mods']['melee']
    if s['inspired'] > 0:
        dmg *= 1.15
    if s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'rage':
        dmg *= 1.35
    dmg *= t['b_def']
    dmg *= building_def_mul(b, t)
    if t['side'] == 'P' and b['buff'] and b['buff']['type'] == 'wall':
        dmg *= 0.6
    play_snd('shot', 0.15)
    t['dmg_acc'] += dmg
    kills = apply_damage(b, t, t['dmg_acc'], s['x'], s['y'])
    t['dmg_acc'] = 0.0
    if kills > 0:
        t['morale'] -= kills * 58.0 / t['max'] + (6.0 * flank if flank else 0) + (4 if charge > 1 else 0)
        t['hit_flash'] = 0.12
    else:
        t['morale'] -= 0.5 if flank else 0.15
    t['last_hit'] = b['time']
    if charge > 1:
        b['fx'].append({'type': 'text', 'txt': '冲锋！', 'x': t['x'], 'y': t['y'] - 30, 't': 0.0, 'dur': 0.9})


def fire_line(b, s):
    if s['suppress'] > 0:
        return 0.65
    return 1.0


def ranged_hit(b, s, t):
    T = TYPES[s['type']]
    cover = has_cover(b, t['x'], t['y'], s['x'], s['y'])
    dmg = s['troops'] * T['ranged'] * RANGED_EFF[t['type']] * (0.85 + random.random() * 0.3) * s['b_rng'] * b['mods']['rngDmg'] * fire_line(b, s) * building_dmg_mul(b, s)
    if s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'snipe':
        dmg *= 1.25
    if s['prone']:
        dmg *= 0.85
    if t['prone']:
        dmg *= 0.55
    if cover:
        dmg *= 0.55
    dmg *= t['b_def']
    dmg *= building_def_mul(b, t)
    if t['side'] == 'P' and b['buff'] and b['buff']['type'] == 'wall':
        dmg *= 0.6
    play_snd('shot', 0.12)
    t['dmg_acc'] += dmg
    kills = apply_damage(b, t, t['dmg_acc'], s['x'], s['y'])
    t['dmg_acc'] = 0.0
    if kills > 0:
        t['morale'] -= kills * 55.0 / t['max']
        t['hit_flash'] = 0.1
    t['last_hit'] = b['time']
    if t.get('nest'):
        damage_nest(b, t['nest'], dmg)
    t['suppress'] = max(t['suppress'], 3.0 if s['type'] == 'mg' else 1.6)
    if s['type'] == 'mg':
        t['morale'] -= 0.05 if s['max'] == 1 else 1.2
    n_arrows = 2 if s['type'] in ('mortar', 'boat') else (6 if s['type'] == 'mg' else 3)
    if s['max'] == 1:
        n_arrows = 2 if s['type'] == 'mg' else 1
    spawn_arrows(b, s, t, n_arrows, T['range'] > 350)


def mortar_fire(b, s, t):
    play_snd('shot', 0.2)
    T = TYPES[s['type']]
    _d = math.hypot(t['x'] - s['x'], t['y'] - s['y'])
    b['projs'].append({'x0': s['x'], 'y0': s['y'] - 12, 'x1': t['x'], 'y1': t['y'], 't': 0.0, 'dur': 0.85, 'arc': clamp(_d * 0.42, 80.0, 180.0)})
    dmg = s['troops'] * T['ranged'] * s['b_rng'] * b['mods']['rngDmg'] * fire_line(b, s) * building_dmg_mul(b, s)
    if s['prone']:
        dmg *= 0.85
    b['barrage'].append({'x': t['x'], 'y': t['y'], 't': 0.85, 'r': T['splash'] * (0.5 if s['max'] == 1 else 1.0), 'dmg': dmg, 'side': s['side'], 'big': False, 'missile': False})


def rocket_fire(b, s, t):
    play_snd('shot', 0.22)
    T = TYPES[s['type']]
    _d = math.hypot(t['x'] - s['x'], t['y'] - s['y'])
    dmg = s['troops'] * T['ranged'] * s['b_rng'] * b['mods']['rngDmg'] * fire_line(b, s) * building_dmg_mul(b, s)
    if s['prone']:
        dmg *= 0.85
    offs = ((0.0, -26.0), (-25.0, 20.0), (25.0, 20.0))
    for k, (ox, oy) in enumerate(offs):
        tx = clamp(t['x'] + ox, 30.0, BW - 30.0)
        ty = clamp(t['y'] + oy, 36.0, BH - 36.0)
        _du = 0.80 + k * 0.10
        b['projs'].append({'x0': s['x'] + (k - 1) * 5.0, 'y0': s['y'] - 12, 'x1': tx, 'y1': ty, 't': 0.0,
                           'dur': _du, 'arc': clamp(_d * 0.36, 75.0, 170.0), 'rocket': True})
        b['barrage'].append({'x': tx, 'y': ty, 't': _du, 'r': T['splash'], 'dmg': dmg * 0.45, 'side': s['side'], 'big': False, 'missile': False})


def apply_blast(b, x, y, r, dmg, side, big=False):
    play_snd('boom', 0.25)
    hp_dmg = dmg * SOLDIER_HP
    for t in b['squads']:
        if t['side'] == side or t['alive'] <= 0 or t['state'] == 'rout' or t['gone'] or t.get('nest'):
            continue
        if math.hypot(t['x'] - x, t['y'] - y) > r + 36:
            continue
        m = 1.0
        if t['prone']:
            m *= 0.75
        if t['side'] == 'P' and b['buff'] and b['buff']['type'] == 'wall':
            m *= 0.7
        m *= t['b_def']
        m *= building_def_mul(b, t)
        shp = t['shp']
        ux = t['ux']
        uy = t['uy']
        dead = 0
        near = False
        for i in t['live']:
            d = math.hypot(ux[i] - x, uy[i] - y)
            if d > r:
                continue
            near = True
            fall = 1.0 - 0.5 * (d / r)
            shp[i] -= hp_dmg * fall * m
            if shp[i] <= 0:
                shp[i] = 0.0
                dead += 1
        if not near:
            continue
        squad_refresh(t)
        if dead > 0:
            note_deaths(b, t, dead)
        t['morale'] -= dead * 70.0 / t['max'] + (8 if big else 5) * (0.35 if t['max'] == 1 else 1.0)
        t['hit_flash'] = 0.2
        t['last_hit'] = b['time']
        t['suppress'] = 3.0
    for n in b.get('nests', []):
        if n.get('dead'):
            continue
        if math.hypot(n['x'] - x, n['y'] - y) <= r + 12:
            damage_nest(b, n['id'], dmg * 0.8)
    for bd in b.get('buildings', ()):
        if bd.get('dead'):
            continue
        if bd.get('side') == side:
            continue
        if math.hypot(bd['x'] - x, bd['y'] - y) <= r + 18:
            damage_building(b, bd, dmg * SOLDIER_HP * 0.5)
    b['fx'].append({'type': 'boom', 'x': x, 'y': y, 'r': r, 't': 0.0, 'dur': 0.55})


def spawn_arrows(b, src, dst, n, long_shot):
    for _ in range(n):
        x0 = src['x'] + (random.random() - 0.5) * 26
        y0 = src['y'] + (random.random() - 0.5) * 26
        x1 = dst['x'] + (random.random() - 0.5) * 22
        y1 = dst['y'] + (random.random() - 0.5) * 22
        if src['type'] in ('mortar', 'boat'):
            d = math.hypot(x1 - x0, y1 - y0)
            b['projs'].append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 't': 0.0,
                               'dur': 0.75 + random.random() * 0.15, 'arc': clamp(d * 0.38, 70.0, 170.0)})
        else:
            d = math.hypot(x1 - x0, y1 - y0)
            b['projs'].append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 't': 0.0,
                               'dur': clamp(d / 620.0, 0.20, 0.70), 'arc': 0.0})


def rout_squad(b, s):
    if s['state'] == 'rout':
        return
    s['state'] = 'rout'
    s['order'] = None
    s['hold'] = False
    s['prone'] = False
    s['charge_ready'] = False
    b['fx'].append({'type': 'text', 'txt': '溃逃！', 'x': s['x'], 'y': s['y'] - 34, 't': 0.0, 'dur': 1.1})
    for q in b['squads']:
        if q['side'] == s['side'] and q is not s and q['alive'] > 0 and q['state'] != 'rout' and math.hypot(q['x'] - s['x'], q['y'] - s['y']) < 250:
            q['morale'] -= 1.2 if s['max'] == 1 else 12


def find_shot_pos(b, s, t, rng):
    d = max(60.0, min(rng * 0.78, math.hypot(s['x'] - t['x'], s['y'] - t['y'])))
    base = math.atan2(s['y'] - t['y'], s['x'] - t['x'])
    for off in (0.0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.5, -1.5):
        a = base + off
        px = clamp(t['x'] + math.cos(a) * d, 40, BW - 40)
        py = clamp(t['y'] + math.sin(a) * d, 50, BH - 50)
        blocked = False
        for ob in b['obstacles']:
            if ob['x'] - 16 < px < ob['x'] + ob['w'] + 16 and ob['y'] - 16 < py < ob['y'] + ob['h'] + 16:
                blocked = True
                break
        if blocked:
            continue
        if los_clear(b, px, py, t['x'], t['y']):
            return (px, py)
    return None


def nearest_enemy(b, s, side, need=None, fallback=None):
    best = None
    bd = 1e18
    sx = s['x']
    sy = s['y']
    for rad in (620, 1200):
        for t in grid_near(b, sx, sy, rad):
            if t['side'] != side or t['alive'] <= 0 or t['gone'] or t['state'] == 'rout':
                continue
            if need is not None and not TYPES[t['type']]['ranged']:
                continue
            dx = t['x'] - sx
            dy = t['y'] - sy
            d = dx * dx + dy * dy
            if d < bd:
                bd = d
                best = t
        if best is not None:
            return best
    lst = fallback if fallback is not None else b['squads']
    for t in lst:
        if t['side'] != side or t['alive'] <= 0 or t['gone'] or t['state'] == 'rout':
            continue
        if need is not None and not TYPES[t['type']]['ranged']:
            continue
        dx = t['x'] - sx
        dy = t['y'] - sy
        d = dx * dx + dy * dy
        if d < bd:
            bd = d
            best = t
    return best


def _bai_score(b, s, cand, claims=None, threat=None):
    best = None
    bs = 1e18
    sx = s['x']
    sy = s['y']
    _T = TYPES
    _h = math.hypot
    _cg = claims.get if claims else None
    _th = threat
    for t in cand:
        sc = _h(t['x'] - sx, t['y'] - sy)
        tt = t['type']
        TT = _T[tt]
        if TT['ranged']:
            sc -= 110.0
            if TT['range'] >= 300:
                sc -= 40.0
        if tt == 'medic':
            sc -= 70.0
        if tt == 'rocket':
            sc -= 50.0
        if t['morale'] < 35.0:
            sc -= 75.0
        if t['troops'] < 0.55:
            sc -= 55.0
        if _th and t['id'] in _th:
            sc -= 80.0
        if _cg is not None:
            c = _cg(t['id'])
            if c:
                sc += 45.0 * c
        if sc < bs:
            bs = sc
            best = t
    return best, bs

def _battle_ai_pick(b, s, ps, pids=None, claims=None, threat=None):
    gn = grid_near(b, s['x'], s['y'], 620)
    if pids is None:
        cand = [t for t in gn if t['side'] == 'P']
    else:
        cand = [t for t in gn if t['id'] in pids]
    if not cand:
        cand = ps
    best, bs = _bai_score(b, s, cand, claims, threat)
    if bs > 320 and cand is not ps and len(cand) < len(ps):
        best, bs = _bai_score(b, s, ps, claims, threat)
    return best


def _ai_heal_step(b, s, side):
    if s['type'] in ('boat', 'warship'):
        return False
    hb = _heal_spot(b, side, s)
    if s.get('healing'):
        if s['troops'] >= s['max'] * 0.8 or hb is None:
            s['healing'] = False
            return False
    elif s['troops'] >= s['max'] * 0.4 or hb is None:
        return False
    else:
        s['healing'] = True
    s['hold'] = False
    s['prone'] = False
    if math.hypot(hb[0] - s['x'], hb[1] - s['y']) > 30:
        if not (s['order'] and s['order'].get('heal')):
            s['order'] = {'type': 'move', 'x': clamp(hb[0] + ((s['id'] * 37) % 9 - 4) * 12, 40, BW - 40),
                          'y': clamp(hb[1] + ((s['id'] * 53) % 9 - 4) * 12, 50, BH - 50), 'heal': True}
    else:
        s['order'] = None
    return True


def _bai_pack(ps, threat=None):
    out = []
    for t in ps:
        TT = TYPES[t['type']]
        base = 0.0
        if TT['ranged']:
            base -= 110.0
            if TT['range'] >= 300:
                base -= 40.0
        if t['type'] == 'medic':
            base -= 70.0
        if t['type'] == 'rocket':
            base -= 50.0
        if t['morale'] < 35.0:
            base -= 75.0
        if t['troops'] < 0.55:
            base -= 55.0
        if threat and t['id'] in threat:
            base -= 80.0
        out.append((t, t['x'], t['y'], base, t['id']))
    return out


def _bai_pick_pack(b, s, pack, claims):
    sx = s['x']
    sy = s['y']
    lx0 = int((sx - 620.0) // 96.0) * 96.0
    lx1 = (int((sx + 620.0) // 96.0) + 1) * 96.0
    ly0 = int((sy - 620.0) // 96.0) * 96.0
    ly1 = (int((sy + 620.0) // 96.0) + 1) * 96.0
    _sqrt = math.sqrt
    _cg = claims.get
    best = None
    bs = 1e18
    cn = 0
    for t, tx, ty, base, tid in pack:
        if lx0 <= tx < lx1 and ly0 <= ty < ly1:
            cn += 1
            dx = tx - sx
            dy = ty - sy
            sc = base + _sqrt(dx * dx + dy * dy)
            c = _cg(tid)
            if c:
                sc += 45.0 * c
            if sc < bs:
                bs = sc
                best = t
    if cn == 0 or (bs > 320.0 and cn < len(pack)):
        for t, tx, ty, base, tid in pack:
            dx = tx - sx
            dy = ty - sy
            sc = base + _sqrt(dx * dx + dy * dy)
            c = _cg(tid)
            if c:
                sc += 45.0 * c
            if sc < bs:
                bs = sc
                best = t
    return best


def battle_ai(b):
    sq = b['squads']
    ps = [s for s in sq if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    if not ps:
        return
    b['aiStanceT'] -= 0.6
    if b['aiStanceT'] <= 0:
        _df = G.get('diff', 'normal')
        b['aiStanceT'] = random.uniform(7, 13) if _df == 'hard' else random.uniform(9, 16)
        _em = sum(t['troops'] for t in sq if t['side'] == 'E' and t['alive'] > 0 and t['state'] != 'rout' and not t['gone'])
        _pm = sum(t['troops'] for t in ps)
        _pr = sum(1 for t in ps if TYPES[t['type']]['ranged'])
        opts = ['assault', 'hold', 'flank']
        if active_count(b, 'E') <= 2:
            opts = ['assault', 'assault', 'hold']
        if active_count(b, 'P') <= 2:
            opts = ['assault', 'assault', 'flank']
        if _em > _pm * 1.25:
            opts = ['assault', 'flank', 'flank']
        elif _em < _pm * 0.65:
            opts = ['hold', 'flank', 'hold']
        if _pr >= 3:
            opts = ['flank', 'flank', 'assault']
        if sum(1 for t in ps if t['type'] == 'rocket') >= 2:
            opts = ['flank', 'flank', 'assault']
        _pst = b.get('stance', 'auto') if b.get('pauto') else 'auto'
        _pmel = sum(1 for t in ps if not TYPES[t['type']]['ranged'])
        if _pst == 'hold' and _pr >= 2:
            opts = ['flank', 'flank', 'assault']
        elif _pst == 'assault' and _pmel >= 2 and _em <= _pm * 1.1:
            opts = ['hold', 'hold', 'flank']
        elif _pst == 'focus':
            opts = ['flank', 'flank', 'hold']
        if any(bd.get('type') == 'airstrip' and bd.get('side') == 'P' and not bd.get('dead') for bd in b.get('buildings', ())):
            opts = [o for o in opts if o != 'hold'] or ['flank']
        if _df == 'hard':
            opts = [o for o in opts if o != 'hold'] or ['assault']
            opts.append('assault')
        elif _df == 'easy' and 'hold' not in opts:
            opts.append('hold')
        new = random.choice(opts)
        if new != b['aiStance']:
            b['aiStance'] = new
            b['fx'].append({'type': 'text', 'txt': {'assault': '敌军全线突击！', 'hold': '敌军固守待援！', 'flank': '敌军两翼包抄！'}[new],
                            'x': BW / 2, 'y': 190, 't': 0.0, 'dur': 1.5})
    stance = b['aiStance']
    pids = set(t['id'] for t in ps)
    _claims = {}
    _threat = None
    if stance != 'hold':
        _threat = set()
        for _bd in b.get('buildings', ()):
            if _bd.get('dead') or _bd.get('side') != 'E':
                continue
            for _t in grid_near(b, _bd['x'], _bd['y'], 150):
                if _t['side'] == 'P':
                    _threat.add(_t['id'])
        for _nn in b.get('nests', ()):
            if _nn.get('dead') or _nn.get('side') != 'E':
                continue
            for _t in grid_near(b, _nn['x'], _nn['y'], 150):
                if _t['side'] == 'P':
                    _threat.add(_t['id'])
    _pack = _bai_pack(ps, _threat)
    _par = b.get('_aiPar', 0)
    b['_aiPar'] = 1 - _par
    _ki = 0
    for s in sq:
        if s['side'] != 'E' or s['alive'] <= 0 or s['state'] == 'rout' or s['gone']:
            continue
        _ki += 1
        T = TYPES[s['type']]
        if s['order'] and s['order']['type'] == 'attack':
            cur = find_squad(b, s['order']['target'])
            if cur and cur['alive'] > 0 and cur['state'] != 'rout' and not cur['gone']:
                continue
            s['order'] = None
        if s['morale'] < 32:
            if not (s['order'] and s['order'].get('retreat')):
                s['order'] = {'type': 'move', 'x': clamp(s['x'] + 150, 40, BW - 40),
                              'y': clamp(s['y'] + random.uniform(-60, 60), 50, BH - 50), 'retreat': True}
                s['hold'] = False
            continue
        if _ai_heal_step(b, s, 'E'):
            continue
        if s['type'] == 'dao':
            nt = nearest_enemy(b, s, 'P', need=True, fallback=ps) or nearest_enemy(b, s, 'P', fallback=ps)
            if stance == 'flank':
                ny = clamp(nt['y'] + (210 if s['y'] > BH / 2 else -210), 60, BH - 60)
                if not (s['order'] and s['order']['type'] == 'charge' and s['order'].get('target') == nt['id']):
                    s['order'] = {'type': 'charge', 'x': clamp(nt['x'] - 70, 60, BW - 60), 'y': ny, 'target': nt['id']}
                    s['hold'] = False
                    s['charge_ready'] = True
            elif not (s['order'] and s['order']['type'] == 'attack' and s['order']['target'] == nt['id']):
                s['order'] = {'type': 'attack', 'target': nt['id']}
                s['charge_ready'] = True
                s['hold'] = False
            continue
        if T['ranged'] and stance != 'hold':
            _kd = None
            for _t in grid_near(b, s['x'], s['y'], 84):
                if _t['side'] == 'P' and _t['alive'] > 0 and _t['state'] != 'rout' and not _t['gone'] and not TYPES[_t['type']]['ranged']:
                    _kd = _t
                    break
            if _kd is not None:
                if not (s['order'] and s['order'].get('kite')):
                    _ax = s['x'] - _kd['x']
                    _ay = s['y'] - _kd['y']
                    _ad = math.hypot(_ax, _ay)
                    if _ad < 1e-6:
                        _ax, _ay, _ad = (-1.0 if s['x'] > BW / 2 else 1.0), 0.0, 1.0
                    s['order'] = {'type': 'move', 'x': clamp(s['x'] + _ax / _ad * 150.0, 40, BW - 40),
                                  'y': clamp(s['y'] + _ay / _ad * 150.0, 50, BH - 50), 'kite': True}
                    s['hold'] = False
                continue
        if (_ki + _par) & 1:
            continue
        nt = _bai_pick_pack(b, s, _pack, _claims)
        if nt is None:
            nt = nearest_enemy(b, s, 'P', fallback=ps)
        if nt is None:
            continue
        nd = math.hypot(nt['x'] - s['x'], nt['y'] - s['y'])
        rng = squad_range(b, s)
        minr = T.get('minr', 0)
        if stance == 'hold':
            if s['order'] and s['order']['type'] == 'move':
                s['order'] = None
            s['hold'] = True
            if nd < minr + 30:
                s['hold'] = False
                s['order'] = {'type': 'move', 'x': clamp(s['x'] + 120, 40, BW - 40), 'y': clamp(s['y'] + random.uniform(-70, 70), 50, BH - 50)}
            continue
        s['hold'] = False
        if s['order'] and s['order']['type'] == 'move' and not s['order'].get('retreat'):
            continue
        _claims[nt['id']] = _claims.get(nt['id'], 0) + 1
        los = los_clear(b, s['x'], s['y'], nt['x'], nt['y'])
        if nd < minr + 20:
            ang = math.atan2(s['y'] - nt['y'], s['x'] - nt['x'])
            s['order'] = {'type': 'move', 'x': clamp(s['x'] + math.cos(ang) * 150, 40, BW - 40),
                          'y': clamp(s['y'] + math.sin(ang) * 150, 50, BH - 50)}
        elif (not los) or nd > rng * 0.9:
            p = find_shot_pos(b, s, nt, rng)
            if p:
                s['order'] = {'type': 'move', 'x': p[0], 'y': p[1]}
            else:
                s['order'] = {'type': 'move', 'x': clamp(nt['x'] + 90, 60, BW - 60),
                              'y': clamp(nt['y'] + (120 if s['y'] > nt['y'] else -120), 50, BH - 50)}
        else:
            s['order'] = None


def cycle_battle_stance():
    b = G.get('battle')
    if not b or b['over']:
        return
    keys = ['auto', 'assault', 'hold', 'focus']
    i = keys.index(b.get('stance', 'auto'))
    b['stance'] = keys[(i + 1) % len(keys)]
    nm = {'auto': '自由作战', 'assault': '全线突击', 'hold': '固守阵地', 'focus': '集中集火'}[b['stance']]
    b['fx'].append({'type': 'text', 'txt': '军令：' + nm + '！', 'x': BW / 2, 'y': 160, 't': 0.0, 'dur': 1.3})
    update_battle_bar()


def battle_retreat():
    b = G.get('battle')
    if not b or b['over']:
        return
    if b.get('started'):
        b['over'] = 'E'
        b['overT'] = 0.0
        b['fx'].append({'type': 'text', 'txt': '我军撤退！', 'x': BW / 2, 'y': 170, 't': 0.0, 'dur': 1.4})
        add_log('我军主动撤退。')


def player_auto(b):
    es = [s for s in b['squads'] if s['side'] == 'E' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    if not es:
        return
    stance = b.get('stance', 'auto')
    ftgt = None
    if stance == 'focus':
        ftgt = max(es, key=lambda t: t['troops'] * (1.0 + TYPES[t['type']]['ranged'] * 2.0))
    for s in b['squads']:
        if s['side'] != 'P' or s['alive'] <= 0 or s['state'] == 'rout' or s['gone']:
            continue
        T = TYPES[s['type']]
        nt = nearest_enemy(b, s, 'E', fallback=es)
        if stance == 'hold':
            if nt is not None and math.hypot(nt['x'] - s['x'], nt['y'] - s['y']) <= squad_range(b, s) * 0.95:
                s['hold'] = True
                s['prone'] = bool(T['ranged'])
                if s['order'] and s['order']['type'] == 'move' and not s['order'].get('retreat'):
                    s['order'] = None
            continue
        if stance in ('assault', 'focus'):
            if s['in_melee']:
                continue
            tgt = ftgt if stance == 'focus' and ftgt is not None else nt
            if tgt is None:
                continue
            s['focus'] = tgt['id']
            s['hold'] = False
            s['prone'] = False
            if not T['ranged'] or stance == 'assault':
                if not (s['order'] and s['order']['type'] == 'attack' and s['order'].get('target') == tgt['id']):
                    s['order'] = {'type': 'attack', 'target': tgt['id']}
                    s['charge_ready'] = True
                continue
            if not s['order'] or s['order']['type'] == 'move':
                d0 = math.hypot(tgt['x'] - s['x'], tgt['y'] - s['y'])
                if d0 > squad_range(b, s) * 0.9 or not los_clear(b, s['x'], s['y'], tgt['x'], tgt['y']):
                    p = find_shot_pos(b, s, tgt, squad_range(b, s))
                    if p:
                        s['order'] = {'type': 'move', 'x': p[0], 'y': p[1]}
            continue
        if s['order'] or s['hold'] or s['in_melee'] or s['prone']:
            continue
        if not T['ranged']:
            continue
        if nt is None:
            continue
        nd = math.hypot(nt['x'] - s['x'], nt['y'] - s['y'])
        rng = squad_range(b, s)
        minr = T.get('minr', 0)
        los = los_clear(b, s['x'], s['y'], nt['x'], nt['y'])
        if nd < minr + 20:
            ang = math.atan2(s['y'] - nt['y'], s['x'] - nt['x'])
            s['order'] = {'type': 'move', 'x': clamp(s['x'] + math.cos(ang) * 130, 40, BW - 40),
                          'y': clamp(s['y'] + math.sin(ang) * 130, 50, BH - 50)}
        elif nd > rng * 0.92 or (not los):
            p = find_shot_pos(b, s, nt, rng)
            if p:
                s['order'] = {'type': 'move', 'x': p[0], 'y': p[1]}


def player_tactics(b):
    es = [s for s in b['squads'] if s['side'] == 'E' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    ps = [s for s in b['squads'] if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    if not es or not ps:
        return
    stance = b.get('stance', 'auto')
    _T = TYPES
    epow = sum(s['troops'] * (1.0 + _T[s['type']]['ranged'] * 3.0) for s in es)
    ppow = sum(s['troops'] * (1.0 + _T[s['type']]['ranged'] * 3.0) for s in ps)
    ratio = ppow / max(1.0, epow)
    if b['drum'] > 0 and (any(s['morale'] < 48 for s in ps) or (ratio < 0.8 and any(s['morale'] < 70 for s in ps))):
        use_drum()
    g = GENERALS[G['general']]
    if b['skillCd'] <= 0 and not b['buff']:
        if g['skill'] == 'barrage':
            best = None
            bs = 0
            for t in es:
                c = sum(1 for o in grid_near(b, t['x'], t['y'], 95) if o['side'] == 'E' and math.hypot(o['x'] - t['x'], o['y'] - t['y']) < 95)
                if c > bs:
                    bs = c
                    best = t
            if best is not None and (bs >= 2 or (ratio < 0.85 and bs >= 1)):
                b['skillCd'] = b['skillMax']
                spawn_barrage(b, best['x'], best['y'], 'P', 42.0)
                b['fx'].append({'type': 'text', 'txt': g['skName'] + '！', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.2})
        elif g['skill'] == 'charge' and ratio > 0.82:
            if sum(1 for s in ps if not _T[s['type']]['ranged']) >= 2:
                use_general_skill()
        elif g['skill'] == 'hold' and ratio < 1.15:
            use_general_skill()
        elif g['skill'] == 'snipe' and 0.85 < ratio < 1.3 and sum(1 for s in ps if _T[s['type']]['ranged']) >= 3:
            use_general_skill()
        elif g['skill'] == 'heal':
            _wnd = sum(s['max'] - s['troops'] for s in ps)
            _tot = sum(s['max'] for s in ps)
            if _tot > 0 and _wnd > _tot * 0.2:
                use_general_skill()
    if b['smokeLeft'] > 0 and b['time'] > 4 and not b['smokes']:
        heavy = [t for t in es if t['type'] in ('mortar', 'sniper', 'mg')]
        if not heavy and (ratio < 0.9 or len(es) >= len(ps) + 2):
            heavy = sorted(es, key=lambda t: t['troops'], reverse=True)[:1]
        if heavy:
            tg = min(heavy, key=lambda t: min(math.hypot(t['x'] - s['x'], t['y'] - s['y']) for s in ps))
            if min(math.hypot(tg['x'] - s['x'], tg['y'] - s['y']) for s in ps) < 500:
                b['smokeLeft'] -= 1
                spawn_smoke(b, tg['x'], tg['y'])
                b['fx'].append({'type': 'text', 'txt': '烟幕遮蔽！', 'x': tg['x'], 'y': tg['y'] - 20, 't': 0.0, 'dur': 1.0})
    ftgt = None
    if stance == 'focus':
        ftgt = max(es, key=lambda t: t['troops'] * (1.0 + _T[t['type']]['ranged'] * 2.0))
    ne = len(es)
    ex = [t['x'] for t in es]
    ey = [t['y'] for t in es]
    hvi = [k for k in range(ne) if es[k]['type'] in ('sniper', 'mortar', 'mg', 'rocket')]
    _sap_near = {}
    for k in range(ne):
        if es[k]['type'] != 'sapper':
            continue
        tx = ex[k]
        ty = ey[k]
        _sn = False
        for q in ps:
            dxq = q['x'] - tx
            dyq = q['y'] - ty
            if dxq * dxq + dyq * dyq < 22500.0:
                _sn = True
                break
        _sap_near[es[k]['id']] = _sn
    _focus_claims = {}
    _emap = {}
    _own_fl = [(bd['x'], bd['y']) for bd in b.get('buildings', ()) if bd['type'] == 'flamer' and not bd.get('dead') and bd['side'] == 'P']
    _own_ab = [(bd['x'], bd['y']) for bd in b.get('buildings', ()) if bd['type'] == 'airstrip' and not bd.get('dead') and bd['side'] == 'P']
    for t in es:
        _emap[t['id']] = t
    for s in ps:
        T = _T[s['type']]
        if s['morale'] < 32:
            if not (s['order'] and s['order'].get('retreat')):
                s['order'] = {'type': 'move', 'x': 70.0, 'y': clamp(s['y'] + random.uniform(-110, 110), 50, BH - 50), 'retreat': True}
                s['hold'] = True
                s['prone'] = False
            continue
        if _ai_heal_step(b, s, 'P'):
            continue
        if b.get('barrage'):
            _dg = None
            for _sh in b['barrage']:
                if _sh.get('side') != 'P':
                    _dxb = s['x'] - _sh['x']
                    _dyb = s['y'] - _sh['y']
                    _rb = _sh.get('r', 48.0) + 14.0
                    if _dxb * _dxb + _dyb * _dyb < _rb * _rb:
                        _dg = _sh
                        break
            if _dg is not None:
                _axb = s['x'] - _dg['x']
                _ayb = s['y'] - _dg['y']
                _adb = math.hypot(_axb, _ayb)
                if _adb < 1e-6:
                    _axb, _ayb, _adb = (1.0 if s['x'] < BW / 2 else -1.0), 0.0, 1.0
                s['order'] = {'type': 'move', 'x': clamp(s['x'] + _axb / _adb * 120.0, 40, BW - 40),
                              'y': clamp(s['y'] + _ayb / _adb * 120.0, 50, BH - 50), 'dodge': True}
                s['hold'] = False
                s['prone'] = False
                continue
        sx = s['x']
        sy = s['y']
        if stance == 'hold':
            if s['order'] and not s['order'].get('retreat'):
                s['order'] = None
            if T['ranged']:
                rng_h = squad_range(b, s)
                bd2 = 1e18
                for k in range(ne):
                    dx = ex[k] - sx
                    dy = ey[k] - sy
                    d2 = dx * dx + dy * dy
                    if d2 < bd2:
                        bd2 = d2
                if bd2 <= (rng_h * 0.95) ** 2:
                    s['hold'] = True
                    s['prone'] = True
            else:
                s['hold'] = True
                s['prone'] = False
            continue
        if T['ranged']:
            if stance == 'assault':
                tgt = ftgt
                if tgt is None:
                    bd2 = 1e18
                    for k in range(ne):
                        dx = ex[k] - sx
                        dy = ey[k] - sy
                        d2 = dx * dx + dy * dy
                        if d2 < bd2:
                            bd2 = d2
                            tgt = es[k]
                if tgt is not None:
                    s['focus'] = tgt['id']
                    if not (s['order'] and s['order']['type'] == 'attack' and s['order'].get('target') == tgt['id']):
                        s['order'] = {'type': 'attack', 'target': tgt['id']}
                        s['charge_ready'] = True
                    s['hold'] = False
                    s['prone'] = False
                continue
            _kd = None
            for _t in grid_near(b, sx, sy, 76):
                if _t['side'] == 'E' and _t['alive'] > 0 and _t['state'] != 'rout' and not _t['gone'] and not _T[_t['type']]['ranged']:
                    _kd = _t
                    break
            if _kd is not None:
                _ax = sx - _kd['x']
                _ay = sy - _kd['y']
                _ad = math.hypot(_ax, _ay)
                if _ad < 1e-6:
                    _ax, _ay, _ad = 1.0, 0.0, 1.0
                s['order'] = {'type': 'move', 'x': clamp(sx + _ax / _ad * 150.0, 40, BW - 40),
                              'y': clamp(sy + _ay / _ad * 150.0, 50, BH - 50), 'kite': True}
                s['hold'] = False
                s['prone'] = False
                continue
            _od = s['order']
            if _od and _od['type'] == 'move' and not _od.get('retreat') and not _od.get('kite'):
                continue
            rng = squad_range(b, s)
            minr = T.get('minr', 0)
            if ftgt is not None:
                best = ftgt
            else:
                top = []
                for k in range(ne):
                    dx = ex[k] - sx
                    dy = ey[k] - sy
                    d2 = dx * dx + dy * dy
                    if len(top) < 10:
                        top.append((d2, k))
                        if len(top) == 10:
                            top.sort()
                    elif d2 < top[-1][0]:
                        top[-1] = (d2, k)
                        top.sort()
                hvtop = []
                for k in hvi:
                    dx = ex[k] - sx
                    dy = ey[k] - sy
                    d2 = dx * dx + dy * dy
                    if len(hvtop) < 3:
                        hvtop.append((d2, k))
                        if len(hvtop) == 3:
                            hvtop.sort()
                    elif d2 < hvtop[-1][0]:
                        hvtop[-1] = (d2, k)
                        hvtop.sort()
                best = None
                bs = 1e18
                seen = set()
                for _, k in top + hvtop:
                    if k in seen:
                        continue
                    seen.add(k)
                    t = es[k]
                    dx = ex[k] - sx
                    dy = ey[k] - sy
                    d = math.sqrt(dx * dx + dy * dy)
                    sc = d - (90.0 if los_clear(b, sx, sy, ex[k], ey[k]) else 0.0) - (120.0 if d <= rng else 0.0)
                    tt = t['type']
                    if tt in ('sniper', 'mortar', 'mg', 'rocket'):
                        sc -= 70.0
                    if s['type'] == 'rocket':
                        _cl = 0
                        _tx = t['x']
                        _ty = t['y']
                        for _ok in range(ne):
                            if _ok != k and abs(ex[_ok] - _tx) < 48.0 and abs(ey[_ok] - _ty) < 48.0:
                                _cl += 1
                        sc -= 28.0 * min(3, _cl)
                    if _own_fl and any(abs(ex[k] - _fx) < 150.0 and abs(ey[k] - _fy) < 150.0 for _fx, _fy in _own_fl):
                        sc -= 45.0
                    if _own_ab and any(abs(ex[k] - _ax0) < 620.0 and abs(ey[k] - _ay0) < 620.0 for _ax0, _ay0 in _own_ab):
                        _abcl = 0
                        for _ok in range(ne):
                            if _ok != k and abs(ex[_ok] - ex[k]) < 48.0 and abs(ey[_ok] - ey[k]) < 48.0:
                                _abcl += 1
                        if _abcl > 0:
                            sc -= 32.0 * min(3, _abcl)
                    if tt == 'medic':
                        sc -= 55.0
                    elif tt == 'sapper' and _sap_near.get(t['id']):
                        sc -= 85.0
                    sc += (t['troops'] / float(t['max'])) * 130.0
                    fc = _focus_claims.get(t['id'])
                    if fc:
                        sc += 48.0 * fc
                    if sc < bs:
                        bs = sc
                        best = t
            if best is None:
                continue
            _focus_claims[best['id']] = _focus_claims.get(best['id'], 0) + 1
            s['focus'] = best['id']
            d = math.hypot(best['x'] - sx, best['y'] - sy)
            if d < minr + 22:
                ang = math.atan2(sy - best['y'], sx - best['x'])
                s['order'] = {'type': 'move', 'x': clamp(sx + math.cos(ang) * 140.0, 40, BW - 40),
                              'y': clamp(sy + math.sin(ang) * 140.0, 50, BH - 50)}
                s['hold'] = False
                s['prone'] = False
            elif d <= rng * 0.92 and los_clear(b, sx, sy, best['x'], best['y']):
                s['order'] = None
                s['hold'] = ratio < 0.85
                s['prone'] = ratio < 0.85 and d < rng * 0.55
            else:
                p = find_shot_pos(b, s, best, rng)
                s['hold'] = False
                s['prone'] = False
                if p:
                    s['order'] = {'type': 'move', 'x': p[0], 'y': p[1]}
                else:
                    s['order'] = {'type': 'attack', 'target': best['id']}
        else:
            if ratio < 0.62:
                _trapped = [q for q in ps if q is not s and _T[q['type']]['ranged'] and q.get('in_melee') and q['morale'] >= 32]
                if _trapped:
                    _rcands = [t for t in es if math.hypot(t['x'] - sx, t['y'] - sy) < 260.0 and any(math.hypot(t['x'] - q['x'], t['y'] - q['y']) < 85.0 for q in _trapped)]
                    if _rcands:
                        _rtg = min(_rcands, key=lambda t: math.hypot(t['x'] - sx, t['y'] - sy))
                        s['focus'] = _rtg['id']
                        s['order'] = {'type': 'attack', 'target': _rtg['id']}
                        s['hold'] = False
                        s['prone'] = False
                        s['charge_ready'] = True
                        continue
                s['hold'] = True
                s['prone'] = False
                if s['order'] and s['order']['type'] == 'move' and not s['order'].get('retreat'):
                    s['order'] = None
                continue
            _od = s['order']
            if _od and _od['type'] == 'attack':
                _ot = _emap.get(_od.get('target'))
                if _ot is not None and abs(_ot['x'] - sx) < 420.0 and abs(_ot['y'] - sy) < 420.0:
                    _focus_claims[_ot['id']] = _focus_claims.get(_ot['id'], 0) + 1
                    continue
            if ftgt is not None:
                best = ftgt
            else:
                best = None
                bs = 1e18
                for k in range(ne):
                    t = es[k]
                    dx = ex[k] - sx
                    dy = ey[k] - sy
                    d = math.hypot(dx, dy)
                    tt = t['type']
                    sc = d - (260.0 if _T[tt]['ranged'] else 0.0)
                    if tt == 'medic':
                        sc -= 85.0
                    if tt == 'rocket':
                        sc -= 80.0
                    if tt == 'sapper' and any(math.hypot(t['x'] - q['x'], t['y'] - q['y']) < 150.0 for q in ps if q is not s):
                        sc -= 75.0
                    sc += (t['troops'] / float(t['max'])) * 90.0
                    fc = _focus_claims.get(t['id'])
                    if fc:
                        sc += 60.0 * fc
                    if sc < bs:
                        bs = sc
                        best = t
            if best is None:
                continue
            _focus_claims[best['id']] = _focus_claims.get(best['id'], 0) + 1
            s['focus'] = best['id']
            if s['order'] and s['order']['type'] == 'attack' and s['order'].get('target') == best['id']:
                continue
            s['order'] = {'type': 'attack', 'target': best['id']}
            s['hold'] = False
            s['prone'] = False
            s['charge_ready'] = True

def stalemate_check(b):
    if b['time'] < 22 or b['time'] - b['lastCombat'] < 14:
        return
    b['lastCombat'] = b['time'] - 8
    for s in b['squads']:
        if s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s['order']:
            continue
        es = [t for t in b['squads'] if t['side'] != s['side'] and t['alive'] > 0 and t['state'] != 'rout' and not t['gone']]
        if not es:
            continue
        nt = min(es, key=lambda q: math.hypot(q['x'] - s['x'], q['y'] - s['y']))
        s['order'] = {'type': 'attack', 'target': nt['id']}
        s['charge_ready'] = True
        s['hold'] = False
        s['prone'] = False


def update_battle(b, dt):
    b['time'] += dt
    if b.get('started') and not b.get('_airTip'):
        b['_airTip'] = True
        if any(bd.get('type') == 'airstrip' and bd.get('side') != 'P' and not bd.get('dead') for bd in b.get('buildings', ())):
            b['fx'].append({'type': 'text', 'txt': '敌军前线机场：小心空袭，散开队形！', 'x': BW / 2, 'y': 200, 't': 0.0, 'dur': 2.2})
    g = b.get('grid')
    if g is None:
        g = {}
    else:
        g.clear()
    bi = b.get('by_id')
    if bi is None:
        bi = {}
    else:
        bi.clear()
    for u in b['squads']:
        bi[u['id']] = u
        if u['alive'] > 0 and u['state'] != 'rout' and not u['gone']:
            g.setdefault((int(u['x'] // 96), int(u['y'] // 96)), []).append(u)
    b['grid'] = g
    b['by_id'] = bi
    if b.get('_bt') is None:
        _bt_index(b)
    if b['skillCd'] > 0:
        b['skillCd'] = max(0.0, b['skillCd'] - dt)
    if b['buff']:
        b['buff']['t'] -= dt
        if b['buff']['t'] <= 0:
            b['buff'] = None
    if b['barrage']:
        rest = []
        for sh in b['barrage']:
            sh['t'] -= dt
            if sh['t'] <= 0:
                if sh.get('_mi'):
                    for _it in sh['_mi']:
                        battle_canvas_delete(_it)
                    sh['_mi'] = None
                apply_blast(b, sh['x'], sh['y'], sh['r'], sh['dmg'], sh['side'], sh.get('big', False))
            else:
                rest.append(sh)
        b['barrage'] = rest
    if b.get('drones'):
        rest = []
        for d in b['drones']:
            d['t'] += dt
            if d['t'] < d['dur']:
                rest.append(d)
                continue
            _ex = d['x1']
            _ey = d['y1']
            _hits = 0
            for s in grid_near(b, _ex, _ey, 95.0):
                if s['side'] == d['side'] or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                    continue
                if math.hypot(s['x'] - _ex, s['y'] - _ey) <= 95.0:
                    s['emp'] = max(s.get('emp', 0.0), 4.0)
                    _hits += 1
            b['fx'].append({'type': 'ring', 'x': _ex, 'y': _ey, 't': 0.0, 'dur': 0.65, 'rmax': 95.0, 'color': '#67f0ff'})
            b['fx'].append({'type': 'text', 'txt': '电子干扰！' if _hits else '无人机侦察！', 'x': _ex, 'y': _ey - 28, 't': 0.0, 'dur': 1.0})
        b['drones'] = rest
    if b['smokes']:
        kept = []
        for sm in b['smokes']:
            sm['t'] += dt
            if sm['t'] < sm['dur']:
                kept.append(sm)
            elif sm.get('items') and b.get('canvas_ready'):
                for it in sm['items']:
                    battle_canvas_delete(it)
        b['smokes'] = kept
    b['aiT'] -= dt
    if b['aiT'] <= 0:
        b['aiT'] = 0.6
        battle_ai(b)
        if b.get('pauto') and not b['over']:
            player_tactics(b)
        else:
            player_auto(b)
        stalemate_check(b)
    if not b['eRally'] and b['time'] > 6:
        e_now = active_count(b, 'E')
        if 0 < e_now <= 2:
            b['eRally'] = True
            for es in b['squads']:
                if es['side'] == 'E' and es['alive'] > 0 and es['state'] != 'rout':
                    es['morale'] = min(100.0, es['morale'] + 28)
                    es['inspired'] = 6
            b['fx'].append({'type': 'text', 'txt': '敌将督战！', 'x': BW / 2, 'y': 150, 't': 0.0, 'dur': 1.3})
    sq = b['squads']
    _blds_alive = [bd for bd in b.get('buildings', ()) if not bd.get('dead')]
    for s in sq:
        if s['alive'] <= 0:
            s['gone'] = True
            if s['state'] != 'rout':
                s['state'] = 'dead'
            continue
        if s['gone']:
            continue
        T = TYPES[s['type']]
        if s['hit_flash'] > 0:
            s['hit_flash'] -= dt
        if s['inspired'] > 0:
            s['inspired'] = max(0.0, s['inspired'] - dt)
        if s['suppress'] > 0:
            s['suppress'] = max(0.0, s['suppress'] - dt)
        if s.get('emp', 0.0) > 0:
            s['emp'] = max(0.0, s['emp'] - dt)
        if s.get('burn', 0.0) > 0:
            s['burn'] = max(0.0, s['burn'] - dt)
            if s['state'] != 'rout' and not s.get('nest'):
                apply_damage(b, s, 0.25 * dt)
                if s['alive'] <= 0:
                    s['gone'] = True
                    s['state'] = 'dead'
                    continue
        if s.get('nest'):
            s['order'] = None
            s['state'] = 'fight'
            s['in_melee'] = False
            continue
        if s['state'] == 'rout':
            d = -1 if s['side'] == 'P' else 1
            rsp = T['speed'] * 1.5 * b['mods']['speed']
            s['x'] += d * rsp * dt
            s['y'] += (-0.35 if s['y'] < BH / 2 else 0.35) * T['speed'] * dt
            s['x'], s['y'] = water_rule(b, s['type'], s['x'], s['y'])
            s['facing'] = 0.0 if d > 0 else math.pi
            if s['x'] < -80 or s['x'] > BW + 80:
                s['gone'] = True
            continue
        melee_t = find_squad(b, s.get('mtgt', 0)) if s.get('mtgt') else None
        if melee_t and (melee_t['side'] == s['side'] or melee_t['alive'] <= 0 or melee_t['state'] == 'rout' or melee_t['gone']
                        or math.hypot(melee_t['x'] - s['x'], melee_t['y'] - s['y']) >= melee_reach(s, melee_t)):
            melee_t = None
            s['mtgt'] = 0
        s['maq'] = s.get('maq', 0.0) - dt
        if melee_t is None and s['maq'] <= 0:
            s['maq'] = 0.12 + random.random() * 0.1
            md = 1e9
            for t in grid_near(b, s['x'], s['y'], 72):
                if t['side'] == s['side']:
                    continue
                d = math.hypot(t['x'] - s['x'], t['y'] - s['y'])
                if d < melee_reach(s, t) and d < md:
                    md = d
                    melee_t = t
            s['mtgt'] = melee_t['id'] if melee_t else 0
        s['in_melee'] = melee_t is not None
        o = s['order']
        if o:
            if o['type'] in ('move', 'charge'):
                _wx, _wy = river_route(b, s, o['x'], o['y'])
                dxm = _wx - s['x']
                dym = _wy - s['y']
                dm = math.hypot(dxm, dym)
                stop = 0 if o['type'] == 'charge' else 6
                if dm > stop:
                    sp = sq_speed(b, s) * (1.28 if o['type'] == 'charge' else 1)
                    st = min(dm - stop, sp * dt)
                    nx, ny = resolve_pos(b, s['x'] + dxm / dm * st, s['y'] + dym / dm * st, 10, s['type'])
                    moved = math.hypot(nx - s['x'], ny - s['y'])
                    if st > 0.4 and moved < st * 0.3:
                        s['stuckT'] += dt
                    else:
                        s['stuckT'] = 0.0
                    s['x'], s['y'] = nx, ny
                    s['facing'] = math.atan2(dym, dxm)
                    s['state'] = 'move'
                    if s['stuckT'] > 0.55 and o['type'] == 'move' and not o.get('retreat'):
                        s['order'] = None
                        s['stuckT'] = 0.0
                else:
                    s['order'] = None
                    s['state'] = 'idle'
            elif o['type'] == 'attack':
                tg = find_squad(b, o['target'])
                if (not tg) or tg['alive'] <= 0 or tg['state'] == 'rout' or tg['gone']:
                    s['order'] = None
                else:
                    dxa = tg['x'] - s['x']
                    dya = tg['y'] - s['y']
                    da = math.hypot(dxa, dya)
                    _wx, _wy = river_route(b, s, tg['x'], tg['y'])
                    _rx = _wx - s['x']
                    _ry = _wy - s['y']
                    _rd = math.hypot(_rx, _ry)
                    if _rd > 1e-6:
                        s['facing'] = math.atan2(_ry, _rx)
                    reach = melee_reach(s, tg)
                    if da > reach - 10:
                        sp2 = sq_speed(b, s) * (1.3 if s['charge_ready'] else 1.06)
                        st2 = min(max(0.0, _rd - 4.0), sp2 * dt)
                        if st2 > 0 and _rd > 0:
                            nx, ny = resolve_pos(b, s['x'] + _rx / _rd * st2, s['y'] + _ry / _rd * st2, 10, s['type'])
                            moved = math.hypot(nx - s['x'], ny - s['y'])
                            if st2 > 0.4 and moved < st2 * 0.3:
                                s['stuckT'] += dt
                            else:
                                s['stuckT'] = 0.0
                            s['x'], s['y'] = nx, ny
                        s['state'] = 'move'
                        if s['stuckT'] > 1.0:
                            s['order'] = None
                            s['stuckT'] = 0.0
                    else:
                        s['state'] = 'fight' if melee_t else 'idle'
        if melee_t is not None:
            s['facing'] = math.atan2(melee_t['y'] - s['y'], melee_t['x'] - s['x'])
            s['state'] = 'fight'
            s['cd'] -= dt
            if s['cd'] <= 0:
                s['cd'] = _sq_rcd(b, s, T)
                melee_hit(b, s, melee_t)
        elif s['state'] == 'fight':
            s['state'] = 'idle'
        if melee_t is None and (not T['ranged']) and s['type'] != 'boat':
            bd_t = None
            _sside = s['side']
            _sx = s['x']
            _sy = s['y']
            for _bd in _blds_alive:
                if _bd['side'] == _sside:
                    continue
                _bdx = _bd['x'] - _sx
                _bdy = _bd['y'] - _sy
                if _bdx * _bdx + _bdy * _bdy < 1600.0:
                    bd_t = _bd
                    break
            if bd_t is not None:
                s['facing'] = math.atan2(bd_t['y'] - s['y'], bd_t['x'] - s['x'])
                s['state'] = 'fight'
                s['cd'] -= dt
                if s['cd'] <= 0:
                    s['cd'] = T['rcd']
                    damage_building(b, bd_t, s['troops'] * T['melee'] * 30.0 * s['b_atk'])
        if T['ranged'] and melee_t is None:
            rng = squad_range(b, s)
            minr = T.get('minr', 0)
            rt = find_squad(b, s.get('ftgt', 0)) if s.get('ftgt') else None
            if rt and (rt['side'] == s['side'] or rt['alive'] <= 0 or rt['state'] == 'rout' or rt['gone']):
                rt = None
            if rt:
                dd = math.hypot(rt['x'] - s['x'], rt['y'] - s['y'])
                if not (minr <= dd < rng):
                    rt = None
            fid = s.get('focus', 0)
            if fid:
                ft = find_squad(b, fid)
                if ft and ft['alive'] > 0 and ft['state'] != 'rout' and not ft['gone']:
                    dd = math.hypot(ft['x'] - s['x'], ft['y'] - s['y'])
                    if minr <= dd < rng:
                        rt = ft
            s['faq'] = s.get('faq', 0.0) - dt
            if rt is None and s['faq'] <= 0:
                s['faq'] = 0.25 + random.random() * 0.2
                cands = []
                for et in grid_near(b, s['x'], s['y'], rng):
                    if et['side'] == s['side']:
                        continue
                    dd = math.hypot(et['x'] - s['x'], et['y'] - s['y'])
                    if minr <= dd < rng:
                        cands.append((dd, et))
                cands.sort(key=lambda z: z[0])
                for dd, et in cands[:8]:
                    if los_clear(b, s['x'], s['y'], et['x'], et['y']):
                        rt = et
                        break
            s['ftgt'] = rt['id'] if rt else 0
            if rt is not None:
                if not s['order']:
                    s['facing'] = math.atan2(rt['y'] - s['y'], rt['x'] - s['x'])
                s['rcd'] -= dt
                if s['rcd'] <= 0:
                    s['rcd'] = _sq_rcd(b, s, T)
                    if los_clear(b, s['x'], s['y'], rt['x'], rt['y']):
                        if s['type'] in ('mortar', 'boat'):
                            mortar_fire(b, s, rt)
                        elif s['type'] == 'rocket':
                            rocket_fire(b, s, rt)
                        else:
                            ranged_hit(b, s, rt)
                    else:
                        s['ftgt'] = 0
                        s['faq'] = 0.0
        mm = s['morale']
        if b['time'] - s['last_hit'] > 2 and melee_t is None and s['troops'] > s['max'] * 0.35:
            mm += 5 * dt
        if s['side'] == 'P' and b['buff'] and b['buff']['type'] == 'wall':
            mm += 6 * dt
        if s['troops'] < s['max'] * 0.3:
            mm -= (2.5 if s['max'] == 1 else 7) * dt
        s['morale'] = min(100.0, mm)
        if s['morale'] <= 0:
            rout_squad(b, s)
    mg_nests(b, dt)
    for bd in b.get('buildings', ()):
        if bd.get('dead') or bd['type'] != 'howitzer':
            continue
        bd['cd'] = bd.get('cd', 0.0) - dt
        if bd['cd'] > 0:
            continue
        bd['cd'] = 0.8
        _hs = bd['side']
        _hx = bd['x']
        _hy = bd['y']
        _best = None
        _bc = 0
        for s in grid_near(b, _hx, _hy, 430.0):
            if s['side'] == _hs or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                continue
            if math.hypot(s['x'] - _hx, s['y'] - _hy) > 430.0:
                continue
            _c = 0
            for o in grid_near(b, s['x'], s['y'], 52.0):
                if o['side'] != _hs and o['alive'] > 0 and o['state'] != 'rout' and not o['gone'] and not o.get('nest'):
                    _c += 1
            if _c > _bc:
                _bc = _c
                _best = s
        if _best is None:
            continue
        bd['cd'] = 4.1
        b['barrage'].append({'x': _best['x'], 'y': _best['y'], 't': 0.9, 'r': 46.0, 'dmg': 1.7, 'side': _hs, 'big': False,
                             'missile': True, 'mf': 0.5, 'sx': _hx, 'sy': _hy - 14.0})
    for bd in b.get('buildings', ()):
        if bd.get('dead') or bd['type'] != 'drone':
            continue
        bd['cd'] = bd.get('cd', 0.0) - dt
        if bd['cd'] > 0:
            continue
        bd['cd'] = 0.8
        _ds = bd['side']
        _dx = bd['x']
        _dy = bd['y']
        _best = None
        _bc = 0
        for s in grid_near(b, _dx, _dy, 460.0):
            if s['side'] == _ds or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                continue
            if math.hypot(s['x'] - _dx, s['y'] - _dy) > 460.0:
                continue
            _c = 0
            for o in grid_near(b, s['x'], s['y'], 80.0):
                if o['side'] != _ds and o['alive'] > 0 and o['state'] != 'rout' and not o['gone'] and not o.get('nest') and math.hypot(o['x'] - s['x'], o['y'] - s['y']) <= 80.0:
                    _c += 1
            if _c > _bc:
                _bc = _c
                _best = s
        if _best is None:
            continue
        bd['cd'] = 7.0
        b['drones'].append({'x0': _dx, 'y0': _dy - 16.0, 'x1': _best['x'], 'y1': _best['y'], 't': 0.0, 'dur': 1.25, 'arc': 95.0, 'side': _ds})
    for bd in b.get('buildings', ()):
        if bd.get('flameT', 0.0) > 0:
            bd['flameT'] = max(0.0, bd['flameT'] - dt)
        if bd.get('dead') or bd['type'] != 'flamer':
            continue
        bd['cd'] = bd.get('cd', 0.0) - dt
        if bd['cd'] > 0:
            continue
        bd['cd'] = 0.12
        _fs = bd['side']
        _fx = bd['x']
        _fy = bd['y']
        _best = None
        _bs = -1e9
        for s in grid_near(b, _fx, _fy, 150.0):
            if s['side'] == _fs or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                continue
            _d = math.hypot(s['x'] - _fx, s['y'] - _fy)
            if _d > 150.0 or not los_clear(b, _fx, _fy, s['x'], s['y']):
                continue
            _c = 0
            for o in grid_near(b, s['x'], s['y'], 56.0):
                if o['side'] != _fs and o['alive'] > 0 and o['state'] != 'rout' and not o['gone'] and not o.get('nest') and math.hypot(o['x'] - s['x'], o['y'] - s['y']) <= 56.0:
                    _c += 1
            _sc = _c * 30.0 - _d
            if _sc > _bs:
                _bs = _sc
                _best = s
        if _best is None:
            continue
        bd['cd'] = 0.5
        _ang = math.atan2(_best['y'] - _fy, _best['x'] - _fx)
        bd['fa'] = _ang
        bd['fx'] = _best['x']
        bd['fy'] = _best['y']
        bd['flameT'] = 0.42
        _hits = 0
        for s in grid_near(b, _fx, _fy, 150.0):
            if s['side'] == _fs or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                continue
            if math.hypot(s['x'] - _fx, s['y'] - _fy) > 150.0:
                continue
            if abs(ang_norm(math.atan2(s['y'] - _fy, s['x'] - _fx) - _ang)) > 0.55:
                continue
            if not los_clear(b, _fx, _fy, s['x'], s['y']):
                continue
            apply_damage(b, s, 0.22, s['x'], s['y'])
            if s['alive'] > 0:
                s['burn'] = max(s.get('burn', 0.0), 3.0)
            _hits += 1
        if _hits:
            b['lastCombat'] = b['time']
    if b.get('airRuns'):
        _ar_keep = []
        for _run in b['airRuns']:
            _run['t'] += dt
            for _bm in _run['bombs']:
                if not _bm[3] and _run['t'] >= _bm[2]:
                    _bm[3] = True
                    b['barrage'].append({'x': _bm[0], 'y': _bm[1], 't': 0.10, 'r': AIR_BOMB_R, 'dmg': AIR_BOMB_DMG, 'side': _run['side'], 'big': False, 'missile': False, 'bomb': True})
            if _run['t'] < _run['dur']:
                _ar_keep.append(_run)
        b['airRuns'] = _ar_keep
    for bd in b.get('buildings', ()):
        if bd.get('dead') or bd['type'] != 'airstrip':
            continue
        bd['cd'] = bd.get('cd', 0.0) - dt
        if bd['cd'] > 0:
            continue
        bd['cd'] = 0.8
        _as = bd['side']
        _ax = bd['x']
        _ay = bd['y']
        _best = None
        _bs = -1e9
        for s in grid_near(b, _ax, _ay, 620.0):
            if s['side'] == _as or s['alive'] <= 0 or s['state'] == 'rout' or s['gone'] or s.get('nest'):
                continue
            _d = math.hypot(s['x'] - _ax, s['y'] - _ay)
            if _d > 620.0:
                continue
            _c = 0
            for o in grid_near(b, s['x'], s['y'], AIR_BOMB_R):
                if o['side'] != _as and o['alive'] > 0 and o['state'] != 'rout' and not o['gone'] and not o.get('nest') and math.hypot(o['x'] - s['x'], o['y'] - s['y']) <= AIR_BOMB_R:
                    _c += 1
            _sc = _c * 30.0 - _d * 0.04
            if _sc > _bs:
                _bs = _sc
                _best = s
        if _best is None:
            continue
        bd['cd'] = 18.0
        _tx = clamp(_best['x'], 70.0, BW - 70.0)
        _ty = clamp(_best['y'], 60.0, BH - 60.0)
        if _as == 'P':
            _sx0, _ex0 = -60.0, BW + 60.0
            _sy0, _ey0 = _ty - 22.0, _ty + 22.0
        else:
            _sx0, _ex0 = BW + 60.0, -60.0
            _sy0, _ey0 = _ty + 22.0, _ty - 22.0
        _bombs = []
        for _ox, _oy in ((-42.0, -4.0), (0.0, 0.0), (42.0, 4.0)):
            _bx = clamp(_tx + _ox, 30.0, BW - 30.0)
            _by = clamp(_ty + _oy, 34.0, BH - 34.0)
            _fr = (_bx - _sx0) / (_ex0 - _sx0)
            _tdrop = clamp(_fr * AIR_RUN_DUR, 0.12, AIR_RUN_DUR - 0.2)
            _bombs.append([_bx, _by, _tdrop, False])
        b['airRuns'].append({'x0': _sx0, 'y0': _sy0, 'x1': _ex0, 'y1': _ey0, 't': 0.0, 'dur': AIR_RUN_DUR, 'side': _as, 'bombs': _bombs})
        b['fx'].append({'type': 'text', 'txt': '空军轰炸！', 'x': _tx, 'y': _ty - 36, 't': 0.0, 'dur': 1.2})
    if b['buff'] and b['buff']['type'] == 'heal':
        for s in b['squads']:
            if s['side'] != 'P' or s['alive'] <= 0 or s['gone'] or s['state'] == 'rout' or s.get('nest'):
                continue
            _shp = s['shp']
            _ch = False
            for i in s['live']:
                if _shp[i] < s['mhp']:
                    _shp[i] = min(s['mhp'], _shp[i] + 1.0 * dt)
                    _ch = True
            if _ch:
                s['troops'] = sum(_shp[i] for i in s['live']) / s['mhp']
    for bd in b.get('buildings', ()):
        if bd.get('dead') or bd['type'] != 'hospital':
            continue
        for s in grid_near(b, bd['x'], bd['y'], bd['aura'] + 24.0):
            if s['side'] != bd['side'] or s['alive'] <= 0 or s.get('gone') or s.get('nest'):
                continue
            if math.hypot(s['x'] - bd['x'], s['y'] - bd['y']) > bd['aura'] + 24.0:
                continue
            shp = s['shp']
            ch = False
            for i in s['live']:
                if shp[i] < s['mhp'] - 0.01:
                    shp[i] = min(s['mhp'], shp[i] + 1.0 * dt)
                    ch = True
            if ch:
                s['troops'] = sum(shp[i] for i in s['live']) / s['mhp']
    if len(b['squads']) <= 300 or (b.get('_fc', 0) % 2 == 0):
        update_scatter(b, dt)
    update_soldiers(b, dt)
    drown_check(b)
    if not b['over']:
        p_a = active_count(b, 'P')
        e_a = active_count(b, 'E')
        if e_a == 0 and p_a > 0:
            b['over'] = 'P'
            b['overT'] = 0.0
        elif p_a == 0:
            b['over'] = 'E'
            b['overT'] = 0.0


def drown_check(b):
    tr = b['terrain']
    if tr != 'river':
        return
    for s in b['squads']:
        if s['alive'] <= 0 or s['gone'] or s['state'] == 'rout':
            continue
        ox, oy = s['x'], s['y']
        nx, ny = water_rule(b, s['type'], ox, oy)
        if abs(nx - ox) > 1e-6 or abs(ny - oy) > 1e-6:
            dy = ny - oy
            s['x'], s['y'] = nx, ny
            for i in s['live']:
                s['uy'][i] += dy


def update_scatter(b, dt):
    tt = b['time']
    _s23 = math.sin(tt * 2.3)
    _c23 = math.cos(tt * 2.3)
    _s19 = math.sin(tt * 1.9)
    _c19 = math.cos(tt * 1.9)
    for s in b['squads']:
        live = s['live']
        if not live or s['gone'] or s['state'] == 'rout':
            continue
        st = s['state']
        if st == 'fight':
            amp = 5.2
        elif st == 'move':
            amp = 1.8
        else:
            amp = 3.2
        slots = s['slots']
        frx = s['frx']
        fry = s['fry']
        ox = s['ox']
        oy = s['oy']
        sc = s['scatter']
        wb = s['wob']
        wbc = s.get('wbc')
        if wbc is None:
            wbc = s['wbc'] = [math.cos(w) for w in wb]
            wbs = s['wbs'] = [math.sin(w) for w in wb]
            wb2 = [w * 1.7 for w in wb]
            wbc2 = s['wbc2'] = [math.cos(w) for w in wb2]
            wbs2 = s['wbs2'] = [math.sin(w) for w in wb2]
        else:
            wbs = s['wbs']
            wbc2 = s['wbc2']
            wbs2 = s['wbs2']
        amp6 = amp * 0.6
        amp8 = amp * 0.8
        k = min(1.0, dt * 4.5)
        for i in live:
            tx = slots[i][0] * frx + sc[i][0] * amp + (_s23 * wbc[i] + _c23 * wbs[i]) * amp6
            ty = slots[i][1] * fry + sc[i][1] * amp8 + (_c19 * wbc2[i] - _s19 * wbs2[i]) * amp6
            ox[i] += (tx - ox[i]) * k
            oy[i] += (ty - oy[i]) * k


SOLDIER_OFFS = (0.0, 0.45, -0.45, 0.9, -0.9, 1.4, -1.4, 2.0, -2.0)
SOLDIER_CS = tuple((o, math.cos(o), math.sin(o)) for o in SOLDIER_OFFS)


def update_soldiers(b, dt):
    _hypot = math.hypot
    _atan2 = math.atan2
    _cos = math.cos
    _sin = math.sin
    _rp = resolve_pos
    _offs = SOLDIER_CS
    _riv = b.get('terrain') == 'river'
    _rb = b.get('_obsrb')
    if _rb is None or b.get('_obsrb_n') != len(b['obstacles']):
        _rb = _obs_rows(b)
    _rh = BH / float(OBS_ROWS)
    _nro = OBS_ROWS - 1

    def _rp2(nx, ny):
        if nx < 24.0:
            nx = 24.0
        elif nx > BW - 24.0:
            nx = BW - 24.0
        if ny < 30.0:
            ny = 30.0
        elif ny > BH - 30.0:
            ny = BH - 30.0
        _ri = int(ny / _rh)
        if _ri > _nro:
            _ri = _nro
        for x0, y0, x1, y1 in _rb[_ri]:
            x0 -= 5.0
            y0 -= 5.0
            x1 += 5.0
            y1 += 5.0
            if x0 < nx < x1 and y0 < ny < y1:
                dl = nx - x0
                dr = x1 - nx
                dt_ = ny - y0
                db = y1 - ny
                m = dl
                if dr < m:
                    m = dr
                if dt_ < m:
                    m = dt_
                if db < m:
                    m = db
                if m == dl:
                    nx = x0
                elif m == dr:
                    nx = x1
                elif m == dt_:
                    ny = y0
                else:
                    ny = y1
        return nx, ny

    for s in b['squads']:
        live = s['live']
        if not live or s['gone']:
            continue
        fx = s['facing']
        cf = _cos(fx)
        sf = _sin(fx)
        ox = s['ox']
        oy = s['oy']
        ux = s['ux']
        uy = s['uy']
        sx = s['x']
        sy = s['y']
        stp = s['type']
        sp = None
        for i in live:
            lx = ox[i]
            ly = oy[i]
            cx0 = ux[i]
            cy0 = uy[i]
            dx = sx + lx * cf - ly * sf - cx0
            dy = sy + lx * sf + ly * cf - cy0
            dist = _hypot(dx, dy)
            if dist < 0.6:
                continue
            if sp is None:
                sp = sq_speed(b, s) * 1.25
            step = min(dist, (sp * 1.35 + dist * 1.8) * dt)
            base = _atan2(dy, dx)
            if _riv:
                for off, co, so in _offs:
                    a = base + off
                    nx, ny = _rp(b, cx0 + _cos(a) * step, cy0 + _sin(a) * step, 5, stp)
                    if _hypot(nx - cx0, ny - cy0) >= step * 0.5:
                        ux[i] = nx
                        uy[i] = ny
                        break
                continue
            cb = _cos(base)
            sb = _sin(base)
            for off, co, so in _offs:
                if off == 0.0:
                    ca = cb
                    sa = sb
                else:
                    ca = cb * co - sb * so
                    sa = sb * co + cb * so
                nx, ny = _rp2(cx0 + ca * step, cy0 + sa * step)
                if _hypot(nx - cx0, ny - cy0) >= step * 0.5:
                    ux[i] = nx
                    uy[i] = ny
                    break


MG_RATE = 50.0
MG_DMG = 0.25
MG_RANGE = 330.0


MG_HP = 400.0


def damage_nest(b, nid, dmg):
    n = None
    for nn in b.get('nests', []):
        if nn['id'] == nid:
            n = nn
            break
    if n is None or n.get('dead'):
        return
    n['hp'] = n.get('hp', MG_HP) - dmg * 22.0
    n['hit_flash'] = 0.05
    if n['hp'] <= 0:
        n['hp'] = 0.0
        n['dead'] = True
        g = find_squad(b, n['gunner']) if n['gunner'] else None
        if g is not None and g.get('nest') == nid:
            g['nest'] = 0
        n['gunner'] = 0
        n['side'] = None
        n['tgt'] = 0
        b['fx'].append({'type': 'text', 'txt': '机枪被毁', 'x': n['x'], 'y': n['y'] - 28, 't': 0.0, 'dur': 1.2})
        b['fx'].append({'type': 'boom', 'x': n['x'], 'y': n['y'], 't': 0.0, 'dur': 0.5, 'r': 48})


def mg_nests(b, dt):
    nests = b.get('nests')
    if not nests:
        return
    for n in nests:
        if n.get('dead'):
            continue
        if n.get('hit_flash', 0.0) > 0:
            n['hit_flash'] = max(0.0, n['hit_flash'] - dt)
        g = find_squad(b, n['gunner']) if n['gunner'] else None
        if g and (g['alive'] <= 0 or g['state'] == 'rout' or g['gone'] or not g.get('nest')
                  or g['nest'] != n['id'] or math.hypot(g['x'] - n['x'], g['y'] - n['y']) > 40):
            g['nest'] = 0
            g = None
            n['gunner'] = 0
            n['side'] = None
            n['tgt'] = 0
        if g is None:
            best = None
            bd = 26.0
            for u in grid_near(b, n['x'], n['y'], 26.0):
                if u['alive'] <= 0 or u['state'] == 'rout' or u['gone'] or u.get('nest'):
                    continue
                d = math.hypot(u['x'] - n['x'], u['y'] - n['y'])
                if d < bd:
                    bd = d
                    best = u
            if best is None:
                n['side'] = None
                n['tgt'] = 0
                continue
            best['nest'] = n['id']
            best['order'] = None
            n['gunner'] = best['id']
            n['side'] = best['side']
            n['cd'] = 0.1
            n['aq'] = 0.0
            g = best
        g['x'] = n['x']
        g['y'] = n['y']
        g['state'] = 'fight'
        g['order'] = None
        g['in_melee'] = False
        tg = find_squad(b, n['tgt']) if n['tgt'] else None
        if tg and (tg['side'] == g['side'] or tg['alive'] <= 0 or tg['state'] == 'rout' or tg['gone']
                   or math.hypot(tg['x'] - n['x'], tg['y'] - n['y']) > MG_RANGE):
            tg = None
        n['aq'] -= dt
        if tg is None and n['aq'] <= 0:
            n['aq'] = 0.2
            bd = 1e9
            for t in grid_near(b, n['x'], n['y'], MG_RANGE):
                if t['side'] == g['side'] or t['alive'] <= 0 or t['state'] == 'rout' or t['gone']:
                    continue
                d = math.hypot(t['x'] - n['x'], t['y'] - n['y'])
                if d < bd and los_clear(b, n['x'], n['y'], t['x'], t['y']):
                    bd = d
                    tg = t
        n['tgt'] = tg['id'] if tg else 0
        n['shots'] = 0
        if tg is None:
            continue
        n['angle'] = math.atan2(tg['y'] - n['y'], tg['x'] - n['x'])
        g['facing'] = n['angle']
        n['cd'] -= dt
        guard = 0
        while n['cd'] <= 0.0001 and guard < 16:
            n['cd'] += 1.0 / MG_RATE
            guard += 1
            if not los_clear(b, n['x'], n['y'], tg['x'], tg['y']):
                n['tgt'] = 0
                break
            apply_damage(b, tg, MG_DMG * random.uniform(0.8, 1.2) * building_def_mul(b, tg), n['x'], n['y'])
            if tg.get('nest'):
                damage_nest(b, tg['nest'], MG_DMG * 0.5)
            n['shots'] += 1
            n['hit_flash'] = 0.05
            b['projs'].append({'x0': n['x'] + math.cos(n['angle']) * 12, 'y0': n['y'] + math.sin(n['angle']) * 12,
                               'x1': tg['x'], 'y1': tg['y'], 't': 0.0, 'dur': 0.24, 'arc': 0.0})


def sep_units(b):
    cells = {}
    us = []
    for u in b['squads']:
        if u['alive'] <= 0 or u['state'] == 'rout' or u['gone'] or u.get('nest'):
            continue
        us.append(u)
        cells.setdefault((int(u['x'] // 9), int(u['y'] // 9)), []).append(u)
    if len(us) < 2:
        return
    for u in us:
        cx = int(u['x'] // 9)
        cy = int(u['y'] // 9)
        for ox_ in (-1, 0, 1):
            for oy_ in (-1, 0, 1):
                cel = cells.get((cx + ox_, cy + oy_))
                if not cel:
                    continue
                for o in cel:
                    if o['id'] <= u['id'] or o['side'] != u['side']:
                        continue
                    dx = u['x'] - o['x']
                    dy = u['y'] - o['y']
                    if dx > 9.0 or dx < -9.0 or dy > 9.0 or dy < -9.0:
                        continue
                    d2 = dx * dx + dy * dy
                    if d2 < 81.0:
                        d = math.sqrt(d2) if d2 > 0.0025 else 0.05
                        if d2 <= 0.0025:
                            dx, dy, d = random.uniform(-1, 1), random.uniform(-1, 1), 1.0
                        push = (9.0 - d) * 0.5
                        nx = dx / d * push
                        ny = dy / d * push
                        u['x'] = clamp(u['x'] + nx, 14, BW - 14)
                        u['y'] = clamp(u['y'] + ny, 18, BH - 18)
                        o['x'] = clamp(o['x'] - nx, 14, BW - 14)
                        o['y'] = clamp(o['y'] - ny, 18, BH - 18)


def update_projs(b, dt):
    if dt <= 0:
        return
    for p in b['projs']:
        p['t'] += dt
    b['projs'] = [p for p in b['projs'] if p['t'] < p['dur']]
    keep = []
    for f in b['fx']:
        f['t'] += dt
        if f['t'] < f['dur']:
            keep.append(f)
        elif 'item' in f and b.get('canvas_ready'):
            battle_canvas_delete(f['item'])
    b['fx'] = keep


# ================= 战场：指令 =================
def pick_squad(b, px, py, side):
    best = None
    bd = 1e9
    for s in b['squads']:
        if s['side'] != side or s['alive'] <= 0 or s['gone'] or s['state'] == 'rout':
            continue
        d = math.hypot((s['x'] - px) / (s['frx'] + 10.0), (s['y'] - py) / (s['fry'] + 16.0))
        if d <= 1.0 and d < bd:
            bd = d
            best = s
    return best


def order_move_sel(b, tx, ty, as_charge):
    lst = [find_squad(b, sid) for sid in b['sel']]
    lst = [s for s in lst if s and s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout']
    if not lst:
        return
    n = len(lst)
    rad = max(24.0, math.sqrt(n) * 9.0) * (0.8 if as_charge else 1.0)
    disk = unit_disk(n)
    for i, s in enumerate(lst):
        s['order'] = {
            'type': 'charge' if as_charge else 'move',
            'x': clamp(tx + disk[i][0] * rad, 30, BW - 30),
            'y': clamp(ty + disk[i][1] * rad * 0.72, 40, BH - 40),
        }
        s['hold'] = False
        s['prone'] = False
        s['charge_ready'] = False
        s['focus'] = 0
    b['fx'].append({'type': 'ring', 'x': tx, 'y': ty, 't': 0.0, 'dur': 0.5})


def auto_target(b):
    es = [t for t in b['squads'] if t['side'] == 'E' and t['alive'] > 0 and t['state'] != 'rout' and not t['gone']]
    if not es:
        return False
    lst = [find_squad(b, sid) for sid in b['sel']]
    lst = [s for s in lst if s and s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    if not lst:
        lst = [s for s in b['squads'] if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']]
    if not lst:
        return False
    for s in lst:
        T = TYPES[s['type']]
        rng = squad_range(b, s)
        best = None
        bs = 1e18
        for t in es:
            d = math.hypot(t['x'] - s['x'], t['y'] - s['y'])
            score = d
            if s['type'] == 'dao':
                if TYPES[t['type']]['ranged']:
                    score -= 260
            else:
                los = los_clear(b, s['x'], s['y'], t['x'], t['y'])
                if los:
                    score -= 90
                    if d <= rng:
                        score -= 120
                if t['type'] in ('sniper', 'mortar', 'mg'):
                    score -= 70
            score += (t['troops'] / float(t['max'])) * 130
            if score < bs:
                bs = score
                best = t
        if best is None:
            continue
        s['focus'] = best['id']
        s['prone'] = False
        s['hold'] = False
        if T['ranged']:
            d = math.hypot(best['x'] - s['x'], best['y'] - s['y'])
            minr = T.get('minr', 0)
            if d <= rng * 0.92 and d >= minr and los_clear(b, s['x'], s['y'], best['x'], best['y']):
                s['order'] = None
            else:
                p = find_shot_pos(b, s, best, rng)
                if p:
                    s['order'] = {'type': 'move', 'x': p[0], 'y': p[1]}
                else:
                    s['order'] = {'type': 'attack', 'target': best['id']}
        else:
            s['order'] = {'type': 'attack', 'target': best['id']}
            s['charge_ready'] = True
        b['fx'].append({'type': 'ring', 'x': best['x'], 'y': best['y'], 't': 0.0, 'dur': 0.45})
    b['fx'].append({'type': 'text', 'txt': '锁定目标，集火！', 'x': BW / 2, 'y': 165, 't': 0.0, 'dur': 1.1})
    return True


def use_auto_target():
    b = G['battle']
    if (not b) or b['over']:
        return
    auto_target(b)


def charge_sel(b):
    any_ok = False
    for sid in list(b['sel']):
        s = find_squad(b, sid)
        if (not s) or s['alive'] <= 0 or s['state'] == 'rout':
            continue
        es = [t for t in b['squads'] if t['side'] != s['side'] and t['alive'] > 0 and t['state'] != 'rout' and not t['gone']]
        if not es:
            continue
        nt = min(es, key=lambda q: math.hypot(q['x'] - s['x'], q['y'] - s['y']))
        s['order'] = {'type': 'attack', 'target': nt['id']}
        s['hold'] = False
        s['prone'] = False
        s['charge_ready'] = True
        s['focus'] = nt['id']
        any_ok = True
        b['fx'].append({'type': 'ring', 'x': nt['x'], 'y': nt['y'], 't': 0.0, 'dur': 0.45})
    return any_ok


def hold_sel(b):
    for sid in list(b['sel']):
        s = find_squad(b, sid)
        if s and s['alive'] > 0 and s['state'] != 'rout':
            s['order'] = None
            s['hold'] = True
            s['charge_ready'] = False


def prone_sel(b):
    for sid in list(b['sel']):
        s = find_squad(b, sid)
        if s and s['alive'] > 0 and s['state'] != 'rout':
            s['prone'] = not s['prone']
            s['order'] = None
            s['hold'] = False


def use_drum():
    b = G['battle']
    if (not b) or b['over'] or b['drum'] <= 0:
        return
    b['drum'] -= 1
    for s in b['squads']:
        if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout':
            s['morale'] = min(100.0, s['morale'] + 30)
            s['inspired'] = 6
    play_snd('drum')
    b['fx'].append({'type': 'text', 'txt': '击鼓进军！', 'x': BW / 2, 'y': 160, 't': 0.0, 'dur': 1.2})


def spawn_smoke(b, x, y):
    dur = random.uniform(12.0, 45.0)
    blobs = []
    nb = random.randint(4, 7)
    for _ in range(nb):
        ang = random.uniform(0.0, TAU)
        dd = random.uniform(0.0, 0.66)
        ox = math.cos(ang) * dd * 96.0
        oy = math.sin(ang) * dd * 72.0
        br = random.uniform(30.0, 62.0)
        blobs.append([ox, oy, br, random.uniform(0.0, TAU), random.uniform(0.5, 1.4)])
    sm = {'x': x, 'y': y, 'r': 95.0, 't': 0.0, 'dur': dur, 'blobs': blobs}
    b['smokes'].append(sm)
    return sm


def spawn_barrage(b, cx, cy, side, base_dmg):
    cnt = random.randint(32, 40)
    for _ in range(cnt):
        ang = random.uniform(0.0, TAU)
        rr = math.sqrt(random.random()) * 88.0
        x = clamp(cx + math.cos(ang) * rr * 1.15, 28, BW - 28)
        y = clamp(cy + math.sin(ang) * rr * 0.85, 36, BH - 36)
        r = random.uniform(14.0, 22.0)
        b['barrage'].append({'x': x, 'y': y, 't': random.uniform(1.0, 5.0),
                             'r': r, 'dmg': base_dmg * 0.2, 'side': side, 'big': False,
                             'sx': x + random.uniform(-260.0, 260.0), 'sy': random.uniform(-120.0, -20.0),
                             'mf': random.uniform(0.50, 0.66), 'missile': True})
    return cnt


def start_smoke_aim():
    b = G['battle']
    if (not b) or b['over'] or b['smokeLeft'] <= 0:
        return
    if b['aimMode'] == 'smoke':
        b['aimMode'] = None
        return
    b['aimMode'] = 'smoke'
    b['fx'].append({'type': 'text', 'txt': '选择烟幕落点（左键施放 / Esc 取消）', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.6})


def use_general_skill():
    b = G['battle']
    if (not b) or b['over'] or b['skillCd'] > 0:
        return
    g = GENERALS[G['general']]
    if g['skill'] == 'barrage':
        if b.get('aimMode') == 'barrage':
            b['aimMode'] = None
            return
        b['aimMode'] = 'barrage'
        b['fx'].append({'type': 'text', 'txt': '选择炮火覆盖区域（左键确认 / Esc 取消）', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.6})
        return
    b['skillCd'] = g['cd']
    if g['skill'] == 'charge':
        b['buff'] = {'type': 'rage', 't': 8.0}
        b['fx'].append({'type': 'text', 'txt': '冲锋号！全军突击！', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.3})
    elif g['skill'] == 'hold':
        b['buff'] = {'type': 'wall', 't': 8.0}
        b['fx'].append({'type': 'text', 'txt': '固守令！全军死守！', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.3})
    elif g['skill'] == 'snipe':
        b['buff'] = {'type': 'snipe', 't': 8.0}
        b['fx'].append({'type': 'text', 'txt': '斩首令！全军瞄准！', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.3})
    elif g['skill'] == 'heal':
        b['buff'] = {'type': 'heal', 't': 8.0}
        b['fx'].append({'type': 'text', 'txt': '战地急救！全军自救！', 'x': BW / 2, 'y': 130, 't': 0.0, 'dur': 1.3})


def toggle_pause():
    b = G['battle']
    if (not b) or b['over']:
        return
    b['started'] = True
    b['paused'] = not b['paused']


def enable_battle_auto(on):
    b = G['battle']
    if (not b) or b['over']:
        return
    on = bool(on)
    G['auto_battle'] = on
    b['pauto'] = on
    if on:
        b['aimMode'] = None
        b['started'] = True
        b['paused'] = False
        for s in b['squads']:
            if s['side'] == 'P':
                s['order'] = None
    else:
        b['stance'] = 'auto'
        for s in b['squads']:
            if s['side'] == 'P':
                s['hold'] = False
                s['prone'] = False
                s['order'] = None
                s['charge_ready'] = False
                s['focus'] = 0
        G['auto_battle'] = False
        if G.get('auto_map'):
            G['auto_map'] = False
            G['auto_seq'] = G.get('auto_seq', 0) + 1
            add_log('AI 托管已全部关闭（地图与战斗）。')
    b['fx'].append({'type': 'text', 'txt': ('战斗托管：开（AI 接管我军）' if on else '战斗托管：关（恢复手动指挥）'),
                    'x': BW / 2, 'y': 150, 't': 0.0, 'dur': 1.4})


def toggle_battle_auto():
    b = G['battle']
    if (not b) or b['over']:
        return
    enable_battle_auto(not b.get('pauto'))


# ================= 战场：结算 =================
def finish_battle(b):
    if b['applied']:
        return
    b['applied'] = True
    winner = b['over']

    def surv(side):
        agg = {}
        for s in b['squads']:
            if s['side'] == side and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']:
                agg[s['type']] = agg.get(s['type'], 0) + s['alive']
        out = []
        total = 0
        for t, n in agg.items():
            cap = TYPES[t]['soldiers']
            while n > 0 and total < LEGION_CAP:
                k = min(cap, n, LEGION_CAP - total)
                out.append({'type': t, 'n': k, 'max': cap})
                n -= k
                total += k
        return out

    c = G['cities'][b['city']]
    p_s = surv('P')
    e_s = surv('E')
    armies = G['player']['armies']
    if b['attacker'] == 'P':
        leg = next((L for L in armies if L['id'] == b['legion']), None)
        if winner == 'P':
            if leg:
                leg['city'] = b['city']
                leg['squads'] = p_s
            _oldcap = c.get('capital')
            c['owner'] = 'P'
            c['garrison'] = default_garrison('P', c)
            if _oldcap and _oldcap != 'P':
                reassign_capital(_oldcap)
            for fid in FACTION_ORDER:
                fa = G['factions'].get(fid)
                if fa and fa['army']['city'] == b['city']:
                    fa['army'] = {'city': -1, 'squads': []}
            gain = 50 + c['yield'] * 10
            G['gold'] += gain
            G['mp'] += 15
            G['_bcap'] = G.get('_bcap', 0) + 1
            add_log('我军攻克' + c['name'] + '！缴获金%d、兵源15。' % gain)
            _ach = G.setdefault('ach', [])
            if '开疆拓土' not in _ach:
                _ach.append('开疆拓土')
                add_log('赛季成就达成：开疆拓土（占领首个战区）！')
            if all(x['owner'] == 'P' for x in G['cities']) and '一统天下' not in _ach:
                _ach.append('一统天下')
                add_log('赛季成就达成：一统天下（占领全部20战区）！')
        else:
            if leg:
                leg['city'] = b['from']
                leg['squads'] = p_s
            if c['owner'] != 'P':
                c['garrison'] = default_garrison(c['owner'], c)
            add_log('我军兵败' + c['name'] + '，残部退回。' if p_s else '我军兵败' + c['name'] + '，全军覆没。')
    else:
        fid = b.get('fid')
        if fid not in G['factions']:
            fid = 'E'
        fname = FACTIONS[fid]['name']
        if winner == 'E':
            _oldcap = c.get('capital')
            c['owner'] = fid
            c['garrison'] = default_garrison(fid, c)
            if _oldcap == 'P':
                reassign_capital('P')
            G['factions'][fid]['army'] = {'city': b['city'], 'squads': e_s}
            for L in armies:
                if L['city'] == b['city']:
                    L['squads'] = []
                    L['city'] = -1
            add_log(fname + '攻陷' + c['name'] + '！')
        else:
            G['factions'][fid]['army'] = {'city': b['from'], 'squads': e_s}
            ids = b.get('pDefIds', [])
            if ids:
                first = next((L for L in armies if L['id'] == ids[0]), None)
                if first:
                    first['city'] = b['city']
                    first['squads'] = p_s
                for L in armies:
                    if L['id'] in ids[1:]:
                        L['squads'] = []
                        L['city'] = b['city']
            c['garrison'] = default_garrison('P', c)
            add_log('我军守住了' + c['name'] + '！')
    fix_armies()
    for L in armies:
        land_check_navy(L)
    check_game_over()


def show_battle_result(b):
    if b['shown']:
        return
    b['shown'] = True
    finish_battle(b)
    G['battle'] = None
    if G['over']:
        show_end_modal()
        return
    win = b['over'] == 'P'
    play_snd('win' if win else 'lose')
    cname = G['cities'][b['city']]['name']
    fname = FACTIONS[b['fid']]['name'] if b.get('fid') in FACTIONS else '敌军'
    if win:
        msg = ('我军击溃' + fname + '，攻克' + cname + '！') if b['attacker'] == 'P' else (fname + '攻城受挫，' + cname + ' 守住了！')
    else:
        msg = '我军攻城失利，残部退出战场。' if b['attacker'] == 'P' else (fname + '攻陷' + cname + '，我军被迫撤退。')
    p_alive = sum(s['alive'] for s in b['squads'] if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone'])
    e_alive = sum(s['alive'] for s in b['squads'] if s['side'] == 'E' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone'])
    G['_blost'] = G.get('_blost', 0) + int(b['stat']['pLost'])
    G['_bkills'] = G.get('_bkills', 0) + int(b['stat']['eLost'])
    _ratio = (b['stat']['eLost'] + 1.0) / (b['stat']['pLost'] + 1.0)
    _grade = 'S' if _ratio >= 4 else ('A' if _ratio >= 2 else ('B' if _ratio >= 1 else 'C'))
    lines = [
        msg,
        '战报评级 %s · 歼敌 %d 人 · 我军损失 %d 人 · 激战 %d 秒' % (_grade, b['stat']['eLost'], b['stat']['pLost'], int(b['time'])),
        '我军残存 %d 人 · 敌军残存 %d 人' % (p_alive, e_alive),
    ]
    for e in G['events']:
        if e.get('kind') == 'evac':
            pass

    def body(parent):
        tk.Label(parent, text='【战 报】', bg='#16212e', fg='#ffe2a0', font=('Microsoft YaHei', 12, 'bold')).pack(pady=(4, 2))
        tk.Label(parent, text=lines[0], bg='#16212e', fg='#d8d2c0', font=('Microsoft YaHei', 12), wraplength=400).pack(pady=4)
        tk.Label(parent, text=lines[1], bg='#16212e', fg='#8fa0b3', font=F_S).pack(pady=1)
        tk.Label(parent, text=lines[2], bg='#16212e', fg='#8fa0b3', font=F_S).pack(pady=1)

    def back():
        G['phase'] = 'map'
        show_view('map')
        ca = cur_army()
        if ca is not None and ca['city'] >= 0:
            map_center_on(ca['city'])
        if G['pending_end']:
            if G.get('ai_left'):
                ai_continue()
                if G['phase'] == 'battle':
                    return
            finish_turn()
        else:
            refresh_ui()
            if not G['over']:
                save_game()
        if G.get('auto_map') and not G['over']:
            ai_auto_resume()

    if G.get('auto_map'):
        back()
        return
    open_modal('大捷' if win else '败北', body, '返回大地图', back)


# ================= 渲染：大地图 =================
MAP_BANDS = ['#243447', '#222f41', '#202c3c', '#1d2837', '#1b2532', '#18212d', '#161e28', '#131a23']


MAP_ZOOM = {'z': 0.8, 'lo': 0.2, 'hi': 2.5}
MAP_DIRTY = [True]
MAP_LABEL_Z = 0.52
MAP_SCROLL_CACHE = [None]


def map_mark_dirty():
    MAP_DIRTY[0] = True


def draw_map():
    cv = UI.get('map_canvas')
    if cv is None:
        return
    z = MAP_ZOOM['z']
    sw = MW * z
    sh = MH * z
    _sc = (id(cv), sw, sh)
    if MAP_SCROLL_CACHE[0] != _sc:
        MAP_SCROLL_CACHE[0] = _sc
        cv.configure(scrollregion=(0, 0, sw, sh))
    if MAP_DIRTY[0]:
        MAP_DIRTY[0] = False
        cv.delete('all')
        _draw_map_base(cv, z, sw, sh)
    else:
        cv.delete('dyn')
    _draw_map_dyn(cv, z)


def _draw_map_base(cv, z, sw, sh):
    def S(v):
        return v * z

    def P2(pts):
        return [v * z for p in pts for v in p]

    cv.create_rectangle(0, 0, sw, sh, fill='#11223a', outline='')
    for gx in range(0, MW + 1, 200):
        cv.create_line(gx * z, 0, gx * z, sh, fill='#172d47')
    for gy in range(0, MH + 1, 200):
        cv.create_line(0, gy * z, sw, gy * z, fill='#172d47')
    _rm = G.get('randmap')
    if not _rm:
        for isl in GEO['islands']:
            cv.create_polygon(P2(isl), fill='#33483a', outline='#c9b783', smooth=True)
        lw = max(2, int(round(3 * z)))
        cv.create_polygon(P2(GEO['land']), fill='#2f4434', outline='#c9b783', width=lw, smooth=True)
    else:
        for gx in range(0, MW + 1, 260):
            cv.create_arc(S(gx), S(MH * 0.2), S(gx + 90), S(MH * 0.35), start=200, extent=140, style='arc', outline='#245078', width=1)
        _lr = random.Random(int(G.get('mapseed', 1)) + 5)
        _lr2 = 128.0
        for c in G['cities']:
            cv.create_oval(S(c['x'] - _lr2), S(c['y'] - _lr2 * 0.86), S(c['x'] + _lr2), S(c['y'] + _lr2 * 0.86),
                           fill='#2f4434', outline='#c9b783', width=max(2, int(round(2.5 * z))))
    tw = max(1, int(round(2 * z)))
    if _rm:
        for c in G['cities']:
            cv.create_oval(S(c['x'] - 82), S(c['y'] - 70), S(c['x'] + 82), S(c['y'] + 70), fill='#2f4434', outline='')
    # 占领区域不再填充阵营颜色，领土归属仅以城池节点颜色表示
    rnd = random.Random(7)
    for _ in range(520):
        fx = rnd.uniform(90, MW - 90)
        fy = rnd.uniform(84, MH - 84)
        if (not _rm) and SEA_Y0 - 10 < fy < SEA_Y1 + 10:
            continue
        fr = rnd.uniform(1.5, 3.2)
        cv.create_oval(S(fx - fr), S(fy - fr), S(fx + fr), S(fy + fr), fill='#38533d', outline='')
    for d in GEO['deserts']:
        cv.create_polygon(P2(d['pts']), fill='#63563a', outline='#7d6d49', width=max(1, int(z)), smooth=True)
        for k in range(3):
            ax = d['x'] - 30 + k * 22
            ay = d['y'] - 8 + k * 12
            cv.create_arc(S(ax - 15), S(ay - 8), S(ax + 15), S(ay + 8), start=200, extent=120, style='arc', outline='#84734d')
    for h in GEO['hills']:
        cv.create_polygon(P2(h['pts']), fill='#3b4a37', outline='#586a4c', width=max(1, int(2 * z)), smooth=True)
    for f in GEO['forests']:
        for bx, by, br in f['blobs']:
            cv.create_oval(S(bx - br), S(by - br), S(bx + br), S(by + br), fill='#22402c', outline='#19301f',
                           width=max(1, int(z)))
        for bx, by, br in f['blobs']:
            cv.create_oval(S(bx - br * 0.5), S(by - br * 0.55), S(bx + br * 0.25), S(by + br * 0.2), fill='#2d5539', outline='')
    for lk in GEO['lakes']:
        cv.create_polygon(P2(lk['pts']), fill='#1d4870', outline='#4a8db3', width=max(1, int(2 * z)), smooth=True)
        cv.create_oval(S(lk['x'] - 14), S(lk['y'] - 7), S(lk['x'] + 6), S(lk['y'] + 3), fill='#2a5f8f', outline='')
    for rv in GEO['rivers']:
        cv.create_line(P2(rv), fill='#2b6894', width=max(1, int(round(4 * z))), smooth=True)
    for m in GEO['mounts']:
        for px, py, pk in m['peaks']:
            hw = pk * 0.8
            cv.create_polygon(S(px - hw), S(py), S(px), S(py - pk), S(px + hw), S(py), fill='#5b636d',
                              outline='#3a4149', width=max(1, int(z)))
            cv.create_polygon(S(px), S(py - pk), S(px + hw), S(py), S(px + hw * 0.22), S(py), fill='#474f59', outline='')
            cv.create_polygon(S(px - pk * 0.26), S(py - pk * 0.62), S(px), S(py - pk), S(px + pk * 0.26), S(py - pk * 0.62),
                              fill='#dfe7ee', outline='')
    # ---- 大海与外海岛屿 ----
    rnd2 = random.Random(int(G.get('mapseed', 53)) * 3 + 17)
    if not _rm:
        top = [(k * MW / 24.0, SEA_Y0 + rnd2.uniform(-46, 54) + (rnd2.uniform(-26, 26) if k % 3 == 0 else 0)) for k in range(25)]
        bot = [(MW - k * MW / 24.0, SEA_Y1 + rnd2.uniform(-54, 46) + (rnd2.uniform(-26, 26) if k % 3 == 0 else 0)) for k in range(25)]
        cv.create_polygon(P2(top + bot), fill='#173a5e', outline='#3f7fae', width=max(2, int(round(3 * z))), smooth=True)
        for _k in range(46):
            wx = rnd2.uniform(60, MW - 60)
            wy = rnd2.uniform(SEA_Y0 + 26, SEA_Y1 - 26)
            wr = rnd2.uniform(18, 46)
            cv.create_arc(S(wx - wr), S(wy - wr * 0.35), S(wx + wr), S(wy + wr * 0.35), start=200, extent=140,
                          style='arc', outline='#2f6694', width=max(1, int(round(2 * z))))
    for ii, cells in enumerate(ISLAND_CELLS):
        xs = [G['cities'][SLOT2ID[rc]]['x'] for rc in cells]
        ys = [G['cities'][SLOT2ID[rc]]['y'] for rc in cells]
        cx = (min(xs) + max(xs)) / 2.0
        cy = (min(ys) + max(ys)) / 2.0
        rx = (max(xs) - min(xs)) / 2.0 + 120
        ry = (max(ys) - min(ys)) / 2.0 + 108
        cv.create_polygon(P2(_blob(cx, cy, rx, ry, 16, rnd2, 0.14)), fill='#3d5a3a', outline='#e0c98a',
                          width=max(2, int(round(3 * z))), smooth=True)
        cv.create_text(S(min(xs) - 36), S(min(ys) - 80), text=ISLAND_NAMES[ii], anchor='w', fill='#ffe9b0',
                       font=('Microsoft YaHei', max(8, int(round(13 * z))), 'bold'))
        for rc in cells:
            cc = G['cities'][SLOT2ID[rc]]
            fd = FACTIONS.get(cc['owner'], FACTIONS['N'])
            cv.create_polygon(P2(_blob(cc['x'], cc['y'] + 4, 64, 60, 9, rnd2, 0.10)), fill=fd['fill'], outline=fd['line'],
                              width=max(1, int(round(2 * z))), smooth=True)
    # ---- 陆路 ----
    rw = max(1, int(round(2 * z)))
    _sel = G.get('info_city', -1)
    for e in LAND_EDGES:
        if _sel >= 0 and e[0] != _sel and e[1] != _sel:
            continue
        a = G['cities'][e[0]]
        b2 = G['cities'][e[1]]
        if abs(a['x'] - b2['x']) > COL_STEP * 1.5 or abs(a['y'] - b2['y']) > ROW_STEP * 1.5:
            cv.create_line(S(a['x']), S(a['y']), S(b2['x']), S(b2['y']), fill='#5f7059', width=rw, dash=(4, 4))
        else:
            cv.create_line(S(a['x']), S(a['y']), S(b2['x']), S(b2['y']), fill='#7d6e4c', width=rw)
    # ---- 海路（仅水师可渡）----
    sw2 = max(1, int(round(2 * z)))
    for e in SEA_EDGES:
        if _sel >= 0 and e[0] != _sel and e[1] != _sel:
            continue
        a = G['cities'][e[0]]
        b2 = G['cities'][e[1]]
        cv.create_line(S(a['x']), S(a['y']), S(b2['x']), S(b2['y']), fill='#5fc3f2', width=sw2, dash=(7, 5))
        if z >= 0.42:
            cv.create_text(S((a['x'] + b2['x']) / 2.0), S((a['y'] + b2['y']) / 2.0) - 10, text='海路', fill='#a8e0ff',
                           font=('Microsoft YaHei', max(6, int(round(8 * z)))))
    mk = 0.72 + 0.28 * z
    cr = 13 * mk
    fs = max(7, int(round(9 * (0.72 + 0.28 * z))))
    show_names = z >= MAP_LABEL_Z
    for c in G['cities']:
        fd = FACTIONS.get(c['owner'], FACTIONS['N'])
        if c.get('capital'):
            cv.create_oval(S(c['x'] - cr - 4), S(c['y'] - cr - 4), S(c['x'] + cr + 4), S(c['y'] + cr + 4),
                           outline='#ffe08a', width=1, dash=(3, 3))
        cv.create_oval(S(c['x'] - cr), S(c['y'] - cr), S(c['x'] + cr), S(c['y'] + cr), fill=fd['dark'], outline=fd['node'],
                       width=max(1, int(round(2 * z))))
        _tk = {'plain': '平', 'forest': '林', 'hill': '丘', 'river': '渡', 'desert': '沙', 'swamp': '泽', 'snow': '雪', 'mountain': '山'}.get(c.get('terrain'), '平')
        _tcol = {'平': '#d9d2b8', '林': '#8fe08f', '丘': '#e2cf8a', '渡': '#8fd8ff', '沙': '#f0c27a', '泽': '#9ec48a', '雪': '#e8f4ff', '山': '#d8c3a5'}.get(_tk, '#cfe3c2')
        if c.get('port'):
            cv.create_text(S(c['x'] - cr - 11), S(c['y'] - cr - 5), text='港', fill='#7fd8ff',
                           font=('Microsoft YaHei', max(6, int(round(8 * mk))), 'bold'))
        if c.get('capital'):
            cv.create_text(S(c['x']), S(c['y']), text='★', fill='#ffe08a',
                           font=('Microsoft YaHei', max(7, int(round(10 * mk))), 'bold'))
        if show_names or c.get('capital'):
            cv.create_text(S(c['x']), S(c['y'] + cr + 11), text=c['name'], fill='#f3ead2',
                           font=('Microsoft YaHei', fs, 'bold'))
            cv.create_text(S(c['x']), S(c['y'] + cr + 11) - fs - 9, text=_tk, fill=_tcol,
                           font=('Microsoft YaHei', max(6, fs - 1), 'bold'))


def _draw_map_dyn(cv, z):
    def S(v):
        return v * z

    t = time.time()
    pulse = 0.5 + 0.5 * math.sin(t * 3.2)
    mk = 0.72 + 0.28 * z
    cr = 13 * mk
    leg = cur_army()
    ac = G['cities'][leg['city']] if (leg and leg['city'] >= 0) else None
    can_move = ac is not None and (not leg['moved']) and (not G['over']) and G['phase'] == 'map'
    if can_move:
        for v in ADJ[ac['id']]:
            cc = G['cities'][v]
            if leg.get('navy') and not is_sea_edge(ac['id'], v):
                continue
            if is_sea_edge(ac['id'], v) and not leg.get('navy'):
                cv.create_line(S(ac['x']), S(ac['y']), S(cc['x']), S(cc['y']), fill='#8a3a33',
                               width=max(2, int(round(2 * z))), dash=(4, 4), tags='dyn')
                cv.create_text(S((ac['x'] + cc['x']) / 2.0), S((ac['y'] + cc['y']) / 2.0) - 10, text='需水师',
                               fill='#e08a7a', font=('Microsoft YaHei', max(7, int(round(9 * z))), 'bold'), tags='dyn')
                continue
            colr = '#ffe08a' if pulse > 0.5 else '#9a8642'
            cv.create_line(S(ac['x']), S(ac['y']), S(cc['x']), S(cc['y']), fill=colr, width=max(2, int(round(3 * z))), tags='dyn')
            rr = (16 + pulse * 3) * z
            cv.create_oval(S(cc['x']) - rr, S(cc['y']) - rr, S(cc['x']) + rr, S(cc['y']) + rr, outline=colr,
                           width=max(2, int(round(2 * z))), tags='dyn')
    info_id = G.get('info_city', -1)
    if 0 <= info_id < len(G['cities']):
        c = G['cities'][info_id]
        cv.create_oval(S(c['x'] - 18 * mk), S(c['y'] - 18 * mk), S(c['x'] + 18 * mk), S(c['y'] + 18 * mk),
                       outline='#ffe282', width=2, tags='dyn')
    if ac is not None:
        rr = 21 * mk
        cv.create_oval(S(ac['x']) - rr, S(ac['y']) - rr, S(ac['x']) + rr, S(ac['y']) + rr, outline='#ffd35a',
                       width=max(2, int(round(2 * z))), tags='dyn')
    for k, L in enumerate(G['player']['armies']):
        if L['city'] < 0:
            continue
        cc = G['cities'][L['city']]
        tx = cc['x'] - 20 + (k % 3) * 15
        ty = cc['y'] + 40 + (k // 3) * 15
        act = L is leg
        tr = 8 * mk
        cv.create_oval(S(tx) - tr, S(ty) - tr, S(tx) + tr, S(ty) + tr, fill=('#3d7de0' if L['squads'] else '#2a3d55'),
                       outline=('#ffe08a' if act else '#9fb6d4'), width=(2 if act else 1), tags='dyn')
        cv.create_text(S(tx), S(ty), text=str(k + 1), fill='#ffffff',
                       font=('Microsoft YaHei', max(6, int(round(7 * mk))), 'bold'), tags='dyn')
        if L.get('navy'):
            cv.create_oval(S(tx) - tr - 4, S(ty) - tr - 4, S(tx) + tr + 4, S(ty) + tr + 4, outline='#59d0ff', width=2, tags='dyn')
    for idx, fid in enumerate(FACTION_ORDER):
        fa = G['factions'].get(fid)
        if not fa:
            continue
        ea = fa['army']
        if ea['city'] < 0 or not ea['squads']:
            continue
        cc = G['cities'][ea['city']]
        tx = cc['x'] + 17 + (idx % 3) * 13
        ty = cc['y'] - 15 + (idx // 3) * 13
        tr = 8 * mk
        fd = FACTIONS[fid]
        cv.create_oval(S(tx) - tr, S(ty) - tr, S(tx) + tr, S(ty) + tr, fill=fd['line'], outline='#fff3d6', width=1, tags='dyn')
        cv.create_text(S(tx), S(ty), text=fd['name'][0], fill='#1b1b1b',
                       font=('Microsoft YaHei', max(6, int(round(7 * mk))), 'bold'), tags='dyn')
    for e in G.get('events', []):
        cc = G['cities'][e['city']]
        ek = EVENT_KINDS.get(e['kind'])
        if ek is None:
            continue
        rr = (15 + pulse * 4) * mk
        ex = cc['x'] + 40
        ey = cc['y'] - 32
        cv.create_oval(S(ex) - rr, S(ey) - rr, S(ex) + rr, S(ey) + rr, fill=ek['color'], outline='#fff2a0',
                       width=2, tags='dyn')
        cv.create_text(S(ex), S(ey), text=ek['glyph'], fill='#ffffff',
                       font=('Microsoft YaHei', max(7, int(round(9 * mk))), 'bold'), tags='dyn')
        if z >= 0.40:
            cv.create_text(S(cc['x']), S(cc['y'] - 60), text=ek['name'] + '·余%d回合' % e['life'], fill='#ffe9a8',
                           font=('Microsoft YaHei', max(7, int(round(9 * mk))), 'bold'), tags='dyn')


# ================= 渲染：战场 =================
BATTLE_MISC = {}
DRONE_PTS = ((-1.5, -4.0), (-4.0, -1.5), (-8.5, -4.0), (-9.5, -2.5), (-5.5, 0.0), (-9.5, 2.5), (-8.5, 4.0), (-4.0, 1.5), (-1.5, 4.0), (1.5, 4.0), (4.0, 1.5), (8.5, 4.0), (9.5, 2.5), (5.5, 0.0), (9.5, -2.5), (8.5, -4.0), (4.0, -1.5), (1.5, -4.0))


def battle_canvas_delete(item):
    cv = UI.get('battle_canvas')
    if cv is None:
        return
    try:
        cv.delete(item)
    except tk.TclError:
        pass


def init_squad_canvas(b, s):
    cv = UI['battle_canvas']
    side = s['side']
    col = '#69a6ff' if side == 'P' else '#ff7261'
    out = '#1d4176' if side == 'P' else '#7a2418'
    side = s['side']
    col = '#69a6ff' if side == 'P' else '#ff7261'
    out = '#1d4176' if side == 'P' else '#7a2418'
    s['shape'] = SHAPES.get(s['type'], SHAPES['rifle'])
    s['shp78'] = [(p[0], p[1] * 0.78) for p in s['shape']]
    s['ks'] = TYPES[s['type']]['dotr'] / 2.5 * (1.2 if s['type'] == 'boat' else 0.95)
    s['items'] = [cv.create_polygon(0, 0, 1, 0, 1, 1, fill=col, outline=out, width=1, state='hidden') for _ in range(s['max'])]
    s['bar_bg'] = [cv.create_line(0, 0, 0, 0, fill='#0b0f12', width=2, state='hidden') for _ in range(s['max'])]
    s['bar_fg'] = [cv.create_line(0, 0, 0, 0, fill='#5fe07a', width=2, state='hidden') for _ in range(s['max'])]
    s['bar_col'] = [''] * s['max']
    s['dot_on'] = [False] * s['max']
    s['bar_bg_on'] = [False] * s['max']
    s['rd_x'] = [1e9] * s['max']
    s['rd_y'] = [1e9] * s['max']
    s['rd_f'] = [1e9] * s['max']
    s['rd_h'] = [-1.0] * s['max']
    s['sel_item'] = cv.create_rectangle(0, 0, 0, 0, outline='#ffe282', width=2, state='hidden')
    s['hp_bg'] = cv.create_rectangle(0, 0, 0, 0, fill='#000000', outline='', state='hidden')
    s['hp_fg'] = cv.create_rectangle(0, 0, 0, 0, fill='#7fc0ff' if side == 'P' else '#ff8f7f', outline='', state='hidden')
    s['mo_bg'] = cv.create_rectangle(0, 0, 0, 0, fill='#000000', outline='', state='hidden')
    s['mo_fg'] = cv.create_rectangle(0, 0, 0, 0, fill='#f4c64e', outline='', state='hidden')
    s['lbl'] = cv.create_text(0, 0, text='', fill='#cfe4ff' if side == 'P' else '#ffd6cf', font=('Microsoft YaHei', 9, 'bold'), state='hidden')
    s['shown'] = False
    s['all_hidden'] = False
    s['last_fill'] = None
    s['shown_n'] = 0


def setup_battle_canvas(b):
    cv = UI['battle_canvas']
    cv.delete('all')
    BATTLE_MISC.clear()
    rnd = random.Random(21)
    if b['terrain'] == 'sea':
        for i in range(10):
            cv.create_rectangle(0, i * BH / 10.0, BW, (i + 1) * BH / 10.0 + 1, fill=('#1a4a73' if i % 2 == 0 else '#1e5280'), outline='')
        for i in range(14):
            wy = 18 + i * 46
            pts = []
            for wx in range(-20, BW + 41, 60):
                pts.extend([wx, wy + math.sin(wx * 0.015 + i * 1.3) * 5])
            cv.create_line(*pts, fill='#3d7cad', width=2, dash=(14, 10))
        cv.create_rectangle(0, 0, BW, BH, outline='#0e2a42', width=6)
    else:
        rnd = random.Random(21)
        _tr = b['terrain']
        _PAL = {
            'plain':   (['#3c6239', '#40683c', '#446d3e', '#467040', '#456f3f', '#416b3c', '#3d6538', '#395f35', '#355a32', '#32522f'], '#3d6539', '#4a7444', '#55663f', '#1d3a1f', '#2b522c', '#6f7470'),
            'forest':  (['#2a4d2c', '#2d522f', '#305832', '#335d34', '#325b33', '#2f5630', '#2b502d', '#284a2a', '#254727', '#214223'], '#26482a', '#2e5531', '#3b5434', '#122a16', '#1e4020', '#5f665f'),
            'hill':    (['#4d6a3f', '#526f43', '#577446', '#597847', '#587646', '#547143', '#4f6c40', '#4a663c', '#456139', '#415c36'], '#4a683c', '#587848', '#626a45', '#1d3a1f', '#2b522c', '#7a7d72'),
            'river':   (['#3c6239', '#40683c', '#446d3e', '#467040', '#456f3f', '#416b3c', '#3d6538', '#395f35', '#355a32', '#32522f'], '#3d6539', '#4a7444', '#55663f', '#1d3a1f', '#2b522c', '#6f7470'),
            'desert':  (['#b9986a', '#bf9e6f', '#c4a374', '#c8a879', '#c7a778', '#c3a274', '#bd9c6e', '#b79567', '#b08e61', '#a8865a'], '#c2a070', '#d0b07e', '#d8ba86', '#8a6c46', '#a07f52', '#9c8a6e'),
            'snow':    (['#c9d5df', '#cfdae4', '#d5dfe8', '#dae4ec', '#d9e3eb', '#d3dee7', '#ccd8e2', '#c5d1dc', '#becad6', '#b6c3cf'], '#cfdae4', '#e4edf4', '#e8eff5', '#8fa3b5', '#afc0cf', '#8d9aa6'),
            'swamp':   (['#33402f', '#364431', '#394733', '#3b4a35', '#3a4834', '#374532', '#333f2e', '#303c2b', '#2c3828', '#293425'], '#344330', '#3d4c36', '#3f4a36', '#20301f', '#2c3f2a', '#56604f'),
            'mountain': (['#5b5f63', '#60646a', '#656a70', '#696e74', '#676c72', '#62676d', '#5c6167', '#565b61', '#50555b', '#4a4f55'], '#5e6368', '#6f7479', '#77705f', '#3d4246', '#4c5258', '#8a8f94'),
        }
        bands, c1, c2, midc, t1, t2, rockc = _PAL.get(_tr, _PAL['plain'])
        for i, col in enumerate(bands):
            cv.create_rectangle(0, i * BH / float(len(bands)), BW, (i + 1) * BH / float(len(bands)) + 1, fill=col, outline='')
        for _ in range(80):
            px = rnd.uniform(0, BW)
            py = rnd.uniform(0, BH)
            rx = rnd.uniform(20, 70)
            ry = rx * 0.45
            cv.create_oval(px - rx, py - ry, px + rx, py + ry, fill=(c1 if rnd.random() < 0.5 else c2), outline='')
        cv.create_polygon(0, 330, 300, 300, 500, 368, 1200, 332, 1200, 398, 700, 438, 350, 362, 0, 390,
                          smooth=True, fill=midc, outline='')
        if _tr == 'desert':
            for _ in range(18):
                dx = rnd.uniform(-40, BW)
                dy = rnd.uniform(40, BH - 40)
                cv.create_arc(dx, dy, dx + rnd.uniform(120, 220), dy + rnd.uniform(30, 55), start=200, extent=140,
                              style='arc', outline='#a5834f', width=2)
            for _ in range(10):
                cx0 = rnd.uniform(60, BW - 60)
                cy0 = rnd.uniform(90, BH - 90)
                if 280 < cy0 < 430:
                    continue
                cv.create_polygon(cx0, cy0, cx0 + 7, cy0 - 20, cx0 + 14, cy0 - 5, cx0 + 22, cy0 - 24, cx0 + 30, cy0,
                                  fill='#4c7a45', outline='#2e4a2b')
        elif _tr == 'snow':
            for _ in range(26):
                dx = rnd.uniform(0, BW)
                dy = rnd.uniform(40, BH - 30)
                cv.create_oval(dx - rnd.uniform(30, 80), dy - rnd.uniform(8, 16), dx + rnd.uniform(30, 80), dy + rnd.uniform(8, 16),
                               fill='#eef4fa', outline='#c4d0dc')
            for _ in range(9):
                tx = rnd.uniform(0, BW)
                top = rnd.random() < 0.5
                ty = rnd.uniform(8, 54) if top else rnd.uniform(628, 672)
                tr = rnd.uniform(10, 18)
                cv.create_polygon(tx, ty - tr * 1.5, tx - tr, ty + tr * 0.6, tx + tr, ty + tr * 0.6, fill='#2f4a3a', outline='#1d2f26')
                cv.create_polygon(tx, ty - tr * 1.5, tx - tr * 0.55, ty - tr * 0.3, tx + tr * 0.55, ty - tr * 0.3, fill='#f2f7fb', outline='')
        elif _tr == 'mountain':
            for _ in range(16):
                rx = rnd.uniform(0, BW)
                ry = rnd.uniform(40, BH - 40)
                if 290 < ry < 420:
                    continue
                rw = rnd.uniform(18, 46)
                rh = rnd.uniform(12, 30)
                cv.create_polygon(rx - rw, ry, rx - rw * 0.2, ry - rh, rx + rw * 0.35, ry - rh * 0.55, rx + rw, ry,
                                  fill='#6e747a', outline='#3c4247', width=2)
            for _ in range(14):
                rx = rnd.uniform(0, BW)
                ry = rnd.uniform(60, 620)
                if 290 < ry < 420:
                    continue
                rr = rnd.uniform(5, 11)
                cv.create_oval(rx - rr, ry - rr * 0.7, rx + rr, ry + rr * 0.7, fill=rockc, outline='#41474c')
        elif _tr == 'swamp':
            for _ in range(14):
                px = rnd.uniform(20, BW - 80)
                py = rnd.uniform(40, BH - 50)
                if 290 < py < 420:
                    continue
                pw = rnd.uniform(40, 110)
                ph = rnd.uniform(14, 30)
                cv.create_oval(px, py, px + pw, py + ph, fill='#2f4a44', outline='#4d6a5e')
                cv.create_arc(px + 8, py + 4, px + pw - 8, py + ph - 4, start=200, extent=120, style='arc', outline='#5d8073')
            for _ in range(22):
                rx = rnd.uniform(0, BW)
                ry = rnd.uniform(60, 620)
                if 290 < ry < 420:
                    continue
                cv.create_line(rx, ry, rx + rnd.uniform(-4, 4), ry - rnd.uniform(16, 30), fill='#7a8a55', width=2)
                cv.create_oval(rx - 3, ry - rnd.uniform(24, 34), rx + 3, ry - rnd.uniform(14, 22), fill='#6b5a38', outline='')
        else:
            for _ in range(26):
                tx = rnd.uniform(0, BW)
                top = rnd.random() < 0.5
                ty = rnd.uniform(8, 54) if top else rnd.uniform(628, 672)
                tr = rnd.uniform(10, 20)
                cv.create_oval(tx - tr, ty - tr, tx + tr, ty + tr, fill=t1, outline='')
                cv.create_oval(tx - tr * 0.7, ty - tr * 0.9, tx + tr * 0.25, ty + tr * 0.1, fill=t2, outline='')
            for _ in range(24):
                rx = rnd.uniform(0, BW)
                ry = rnd.uniform(60, 620)
                if 290 < ry < 420:
                    continue
                rr = rnd.uniform(4, 9)
                cv.create_oval(rx - rr, ry - rr * 0.7, rx + rr, ry + rr * 0.7, fill=rockc, outline='')
    if b['terrain'] == 'river':
        cv.create_rectangle(0, RIVER_Y0, BW, RIVER_Y1, fill='#3a678f', outline='')
        cv.create_rectangle(0, RIVER_Y0 + 14, BW, RIVER_Y1 - 14, fill='#477aa6', outline='')
        for i in range(7):
            wy = RIVER_Y0 + 16 + i * 11
            pts = []
            for wx in range(0, BW + 1, 40):
                pts.extend([wx, wy + math.sin(wx * 0.02 + i) * 3])
            cv.create_line(*pts, fill='#6fa3cf', width=1)
        bx0, bx1 = RIVER_BX0, RIVER_BX1
        cv.create_rectangle(bx0 - 10, RIVER_Y0 - 14, bx1 + 10, RIVER_Y1 + 14, fill='#6b5033', outline='#3d2c1a', width=3)
        cv.create_rectangle(bx0, RIVER_Y0 - 10, bx1, RIVER_Y1 + 10, fill='#a3814e', outline='#4a3520', width=2)
        yy = RIVER_Y0 - 4
        while yy < RIVER_Y1 + 10:
            cv.create_line(bx0 + 2, yy, bx1 - 2, yy, fill='#7a5c36', width=2)
            yy += 11
        cv.create_line(bx0, RIVER_Y0 - 14, bx0, RIVER_Y1 + 14, fill='#d9c08a', width=3)
        cv.create_line(bx1, RIVER_Y0 - 14, bx1, RIVER_Y1 + 14, fill='#d9c08a', width=3)
        cv.create_text((bx0 + bx1) / 2.0, RIVER_Y0 - 22, text='石桥', fill='#ffe9b0', font=('Microsoft YaHei', 10, 'bold'))
    for ob in b['obstacles']:
        k = ob['kind']
        x0, y0, x1, y1 = ob['x'], ob['y'], ob['x'] + ob['w'], ob['y'] + ob['h']
        if k == 'wall':
            cv.create_rectangle(x0, y0, x1, y1, fill='#8d939b', outline='#3f444b', width=2)
            yy = y0 + 16
            while yy < y1 - 4:
                cv.create_line(x0 + 2, yy, x1 - 2, yy, fill='#6d737b')
                yy += 16
            cv.create_line((x0 + x1) / 2.0, y0 + 2, (x0 + x1) / 2.0, y1 - 2, fill='#6d737b')
        elif k == 'lowwall':
            cv.create_rectangle(x0, y0, x1, y1, fill='#7c8289', outline='#3a3f45', width=2)
            yy = y0 + 16
            while yy < y1 - 4:
                cv.create_line(x0 + 2, yy, x1 - 2, yy, fill='#5e646b')
                yy += 16
        elif k == 'sandbag':
            cv.create_rectangle(x0, y0, x1, y1, fill='#a08b5e', outline='#6b5a38', width=2)
            if ob['w'] >= ob['h']:
                cv.create_line((x0 + x1) / 2.0, y0 + 1, (x0 + x1) / 2.0, y1 - 1, fill='#6b5a38')
            else:
                cv.create_line(x0 + 1, (y0 + y1) / 2.0, x1 - 1, (y0 + y1) / 2.0, fill='#6b5a38')
        elif k == 'rock':
            cv.create_oval(x0, y0, x1, y1, fill='#767b78', outline='#4a4f4c', width=2)
        else:
            cv.create_rectangle(x0, y0, x1, y1, fill='#8a6a3a', outline='#5a4220', width=2)
            cv.create_line(x0, y0, x1, y1, fill='#5a4220')
            cv.create_line(x1, y0, x0, y1, fill='#5a4220')
    BATTLE_MISC['rain'] = []
    BATTLE_MISC['flake'] = []
    wk = b['weather']['key']
    if wk in ('rain', 'storm'):
        for _ in range(90 if wk == 'storm' else 70):
            BATTLE_MISC['rain'].append(cv.create_line(0, 0, 0, 0, fill=('#7f9cc4' if wk == 'storm' else '#9ab8da'), width=1))
        if wk == 'storm':
            cv.create_rectangle(0, 0, BW, BH, fill='#101826', outline='', stipple='gray12')
    elif wk == 'fog':
        for i in range(4):
            x0 = 40 + i * 310
            y0 = 20 + (i * 97) % 260
            cv.create_oval(x0, y0, x0 + 520, y0 + 320, fill='#d7dee4', outline='', stipple='gray12')
    elif wk == 'snowf':
        for _ in range(80):
            BATTLE_MISC['flake'].append(cv.create_oval(0, 0, 0, 0, fill='#eef4ff', outline=''))
    elif wk == 'sand':
        cv.create_rectangle(0, 0, BW, BH, fill='#a8834a', outline='', stipple='gray25')
        for _ in range(40):
            BATTLE_MISC['flake'].append(cv.create_line(0, 0, 0, 0, fill='#d8b77a', width=2))
    elif wk == 'wind':
        for _ in range(24):
            BATTLE_MISC['flake'].append(cv.create_line(0, 0, 0, 0, fill='#cfe0d6', width=1))
    for s in b['squads']:
        init_squad_canvas(b, s)
    for n in b.get('nests', []):
        nx, ny = n['x'], n['y']
        n['base'] = cv.create_oval(nx - 12, ny - 12, nx + 12, ny + 12, fill='#3f464b', outline='#1b2024', width=2)
        n['ring'] = cv.create_oval(nx - 15, ny - 15, nx + 15, ny + 15, outline='#9aa4ab', width=2)
        n['gun'] = cv.create_line(nx, ny, nx + 22, ny, fill='#8e989f', width=4)
        n['flash'] = cv.create_oval(nx - 4, ny - 4, nx + 4, ny + 4, fill='#ffe6a0', outline='', state='hidden')
        n['txt'] = cv.create_text(nx, ny + 22, text='机枪', fill='#d8dee3', font=('Microsoft YaHei', 8))
        n['hpb'] = cv.create_rectangle(nx - 14, ny - 22, nx + 14, ny - 18, fill='#1b1f22', outline='', state='hidden')
        n['hpf'] = cv.create_rectangle(nx - 14, ny - 22, nx + 14, ny - 18, fill='#7bd66b', outline='', state='hidden')
        n['lastc'] = None
        n['_fl'] = False
    for bd in b.get('buildings', ()):
        bx, by = bd['x'], bd['y']
        col = BUILDINGS[bd['type']]['color']
        if bd['type'] == 'tower':
            pts = [bx, by - 19, bx - 15, by + 12, bx + 15, by + 12]
            bd['shape'] = cv.create_polygon(pts, fill='#2f3b45', outline=col, width=2)
            bd['inner'] = cv.create_polygon(bx, by - 8, bx - 8, by + 8, bx + 8, by + 8, fill=col, outline='', stipple='gray50')
        elif bd['type'] == 'armory':
            bd['shape'] = cv.create_rectangle(bx - 17, by - 13, bx + 17, by + 13, fill='#3b3a2b', outline=col, width=2)
            bd['inner'] = cv.create_rectangle(bx - 11, by - 8, bx + 11, by + 8, fill=col, outline='', stipple='gray50')
        elif bd['type'] == 'radio':
            bd['shape'] = cv.create_polygon(bx, by - 22, bx - 5, by + 14, bx + 5, by + 14, fill='#2b3542', outline=col, width=2)
            bd['inner'] = cv.create_arc(bx - 15, by - 36, bx + 15, by - 6, start=200, extent=140, fill='', outline=col, width=3)
        elif bd['type'] == 'shelter':
            bd['shape'] = cv.create_polygon(bx - 19, by + 13, bx - 14, by - 6, bx, by - 15, bx + 14, by - 6, bx + 19, by + 13, fill='#3a3148', outline=col, width=2)
            bd['inner'] = cv.create_rectangle(bx - 9, by - 2, bx + 9, by + 5, fill=col, outline='', stipple='gray50')
        elif bd['type'] == 'howitzer':
            bd['shape'] = cv.create_oval(bx - 18, by - 10, bx + 18, by + 14, fill='#3d2a20', outline=col, width=2)
            bd['inner'] = cv.create_polygon(bx - 7, by + 3, bx + 19, by - 20, bx + 25, by - 13, bx - 1, by + 10, fill=col, outline='')
        elif bd['type'] == 'drone':
            bd['shape'] = cv.create_polygon(bx - 19, by - 2, bx - 10, by - 16, bx + 10, by - 16, bx + 19, by - 2, bx + 10, by + 14, bx - 10, by + 14, fill='#203a3b', outline=col, width=2)
            bd['inner'] = cv.create_polygon(bx - 8, by - 1, bx - 4, by - 8, bx + 4, by - 8, bx + 8, by - 1, bx + 4, by + 6, bx - 4, by + 6, fill=col, outline='', stipple='gray50')
        elif bd['type'] == 'flamer':
            bd['shape'] = cv.create_polygon(bx - 20, by + 13, bx - 12, by - 11, bx + 12, by - 11, bx + 20, by + 13, fill='#3d1f1b', outline=col, width=2)
            bd['inner'] = cv.create_polygon(bx - 5, by + 6, bx, by - 7, bx + 5, by + 6, fill=col, outline='', stipple='gray50')
        elif bd['type'] == 'airstrip':
            bd['shape'] = cv.create_polygon(bx - 24, by + 12, bx - 10, by - 12, bx + 24, by - 12, bx + 10, by + 12, fill='#34321f', outline=col, width=2)
            bd['inner'] = cv.create_polygon(bx + 15, by, bx - 3, by - 8, bx - 17, by, bx - 3, by + 8, fill=col, outline='', stipple='gray50')
        else:
            bd['shape'] = cv.create_rectangle(bx - 17, by - 15, bx + 17, by + 15, fill='#263b30', outline=col, width=2)
            bd['inner'] = cv.create_line(bx - 9, by, bx + 9, by, bx, by - 9, bx, by + 9, fill=col, width=4)
        bd['ring'] = cv.create_oval(bx - 22, by - 22, bx + 22, by + 22, outline='', width=1, dash=(3, 4))
        bd['txt'] = cv.create_text(bx, by + 30, text=BUILDINGS[bd['type']]['name'], fill=col, font=('Microsoft YaHei', 8, 'bold'))
        bd['hpb'] = cv.create_rectangle(bx - 18, by - 25, bx + 18, by - 21, fill='#1b1f22', outline='', state='hidden')
        bd['hpf'] = cv.create_rectangle(bx - 18, by - 25, bx + 18, by - 21, fill=col, outline='', state='hidden')
        bd['lastc'] = None
    BATTLE_MISC['proj_items'] = [cv.create_line(0, 0, 0, 0, fill='#fff5d2', width=2, state='hidden') for _ in range(192)]
    BATTLE_MISC['drone_items'] = [cv.create_polygon(0, 0, 1, 0, 1, 1, fill='#bfeaff', outline='#3c8fb5', width=1, state='hidden') for _ in range(8)]
    BATTLE_MISC['flame_items'] = [cv.create_polygon(0, 0, 1, 0, 2, 0, fill=fc, outline='', state='hidden') for fc in ('#ff4d1a', '#ff9a1f', '#fff0a0')]
    BATTLE_MISC['flame_vis'] = False
    BATTLE_MISC['air_items'] = [cv.create_polygon(0, 0, 1, 0, 1, 1, fill='#e0c341', outline='#5a4a12', width=1, state='hidden') for _ in range(3)]
    BATTLE_MISC['air_vis'] = False
    BATTLE_MISC['bomb_items'] = [cv.create_oval(0, 0, 0, 0, fill='#2a2a22', outline='#ffcf4a', width=1, state='hidden') for _ in range(6)]
    BATTLE_MISC['bomb_vis'] = False
    BATTLE_MISC['drag'] = cv.create_rectangle(0, 0, 0, 0, outline='#ffe282', dash=(4, 4), state='hidden')
    BATTLE_MISC['aim'] = cv.create_oval(0, 0, 0, 0, outline='#ff963c', width=2, dash=(6, 5), state='hidden')
    BATTLE_MISC['banner_bg'] = cv.create_rectangle(BW / 2 - 240, 94, BW / 2 + 240, 142, fill='#0a1016', outline='', stipple='gray25', state='hidden')
    BATTLE_MISC['banner'] = cv.create_text(BW / 2, 118, text='', fill='#ffe6a8', font=('Microsoft YaHei', 14, 'bold'), state='hidden')
    BATTLE_MISC['buff'] = cv.create_text(14, BH - 46, text='', anchor='w', fill='#ffb37a', font=F_M, state='hidden')
    BATTLE_MISC['btip_bg'] = cv.create_rectangle(0, 0, 0, 0, fill='#0b1117', outline='#8fa4b8', state='hidden')
    BATTLE_MISC['btip'] = cv.create_text(0, 0, text='', anchor='nw', fill='#ffe9c2', font=F_S, state='hidden')
    BATTLE_MISC['btip_vis'] = False
    BATTLE_MISC['_btip_key'] = None
    cv.create_text(16, BH - 18, text='地形：%s · 天气：%s' % (TERRAIN[b['terrain']]['name'], b['weather']['name']),
                   anchor='w', fill='#e9e2cd', font=F_S)
    cv.create_text(BW - 16, BH - 18, text='FPS --', anchor='e', fill='#9fe3a8', font=F_S, tags='fps')
    b['canvas_ready'] = True


def render_buildings(b):
    cv = UI['battle_canvas']
    _dt = max(0.0, float(b.get('_renderDt', 0.016)))
    for bd in b.get('buildings', ()):
        if bd.get('shape') is None:
            continue
        if bd.get('dead'):
            if not bd.get('_dead_ui'):
                bd['_dead_ui'] = True
                bd['_hpshow'] = False
                cv.itemconfigure(bd['shape'], fill='#2a2d2f', outline='#4a4f53')
                if cv.type(bd['inner']) == 'line':
                    cv.itemconfigure(bd['inner'], fill='#3a3d3f')
                else:
                    cv.itemconfigure(bd['inner'], fill='#3a3d3f', outline='')
                cv.itemconfigure(bd['ring'], outline='', dash=())
                cv.itemconfigure(bd['txt'], text='残骸', fill='#72787c')
                cv.itemconfigure(bd['hpb'], state='hidden')
                cv.itemconfigure(bd['hpf'], state='hidden')
            continue
        col = BUILDINGS[bd['type']]['color']
        if bd['hit_flash'] > 0:
            bd['hit_flash'] = max(0.0, bd['hit_flash'] - _dt)
            bd['_fl'] = True
            cv.itemconfigure(bd['shape'], outline='#ffffff')
        elif bd.get('_fl'):
            bd['_fl'] = False
            cv.itemconfigure(bd['shape'], outline=col)
        _mx, _my = b.get('mouse', (-1.0, -1.0))
        _hv = abs(_mx - bd['x']) < 70 and abs(_my - bd['y']) < 70
        if _hv != bd.get('_hv'):
            bd['_hv'] = _hv
            if _hv:
                _ar = bd['aura']
                cv.coords(bd['ring'], bd['x'] - _ar, bd['y'] - _ar, bd['x'] + _ar, bd['y'] + _ar)
                cv.itemconfigure(bd['ring'], outline=col, dash=(4, 6))
            else:
                cv.itemconfigure(bd['ring'], outline='')
        hp = bd['hp'] / bd['maxhp']
        if hp < 0.999:
            _hpk = (int(hp * 4000.0), bd['x'], bd['y'])
            if bd.get('_hpk') != _hpk:
                bd['_hpk'] = _hpk
                bx, by = bd['x'], bd['y']
                cv.coords(bd['hpb'], bx - 18, by - 25, bx + 18, by - 21)
                cv.coords(bd['hpf'], bx - 18, by - 25, bx - 18 + 36 * max(0.0, hp), by - 21)
            if not bd.get('_hpshow'):
                bd['_hpshow'] = True
                cv.itemconfigure(bd['hpb'], state='normal')
                cv.itemconfigure(bd['hpf'], state='normal')
        elif bd.get('_hpshow'):
            bd['_hpshow'] = False
            bd['_hpk'] = None
            cv.itemconfigure(bd['hpb'], state='hidden')
            cv.itemconfigure(bd['hpf'], state='hidden')
    _flp = BATTLE_MISC.get('flame_items') or []
    _fshow = False
    for bd in b.get('buildings', ()):
        if bd.get('type') != 'flamer' or bd.get('dead') or bd.get('shape') is None or bd.get('flameT', 0.0) <= 0:
            continue
        _fshow = True
        _fa = bd.get('fa', 0.0)
        _cfa = math.cos(_fa)
        _sfa = math.sin(_fa)
        _fx0 = bd['x'] + _cfa * 12.0
        _fy0 = bd['y'] + _sfa * 12.0
        _fl = min(135.0, math.hypot(bd.get('fx', _fx0) - _fx0, bd.get('fy', _fy0) - _fy0) + 6.0)
        _wob = math.sin(b['time'] * 26.0) * 3.0
        for _it, (_mul, _wd) in zip(_flp, FLAME_LAYERS):
            _l2 = _fl * _mul
            _mx = _fx0 + _cfa * _l2 * 0.5 - _sfa * _wob * _mul
            _my = _fy0 + _sfa * _l2 * 0.5 + _cfa * _wob * _mul
            _tx = _fx0 + _cfa * _l2
            _ty = _fy0 + _sfa * _l2
            _wx = -_sfa * _wd
            _wy = _cfa * _wd
            cv.coords(_it, _fx0 + _sfa * 2.0, _fy0 - _cfa * 2.0, _mx - _wx, _my - _wy, _tx, _ty, _mx + _wx, _my + _wy, _fx0 - _sfa * 2.0, _fy0 + _cfa * 2.0)
        break
    if _flp and BATTLE_MISC.get('flame_vis') != _fshow:
        BATTLE_MISC['flame_vis'] = _fshow
        for _it in _flp:
            cv.itemconfigure(_it, state=('normal' if _fshow else 'hidden'))
    _tb = BATTLE_MISC.get('btip_bg')
    _ti = BATTLE_MISC.get('btip')
    if _tb is None or _ti is None:
        return
    _tip = None
    for bd in b.get('buildings', ()):
        if bd.get('_hv') and not bd.get('dead'):
            _tip = bd
            break
    if _tip is None:
        if BATTLE_MISC.get('btip_vis'):
            BATTLE_MISC['btip_vis'] = False
            BATTLE_MISC['_btip_key'] = None
            cv.itemconfigure(_tb, state='hidden')
            cv.itemconfigure(_ti, state='hidden')
        return
    _key = (_tip['id'], _tip['type'])
    if BATTLE_MISC.get('btip_vis') and BATTLE_MISC.get('_btip_key') == _key:
        return
    BATTLE_MISC['_btip_key'] = _key
    _bi = BUILDINGS[_tip['type']]
    _txt = _bi['name'] + ' · ' + _bi['desc']
    cv.itemconfigure(_ti, text=_txt, state='normal')
    _bx = cv.bbox(_ti)
    if _bx:
        _tw = _bx[2] - _bx[0]
        _th = _bx[3] - _bx[1]
    else:
        _tw = 180
        _th = 16
    _tx = clamp(_tip['x'] - _tw / 2.0 - 8.0, 4, max(4, BW - _tw - 20))
    _ty = _tip['y'] - 48 - _th
    if _ty < 4:
        _ty = _tip['y'] + 36
    cv.coords(_ti, _tx + 8, _ty + 4)
    cv.coords(_tb, _tx, _ty, _tx + _tw + 16, _ty + _th + 8)
    cv.itemconfigure(_tb, state='normal')
    cv.tag_raise(_tb)
    cv.tag_raise(_ti)
    BATTLE_MISC['btip_vis'] = True


def render_battle(b):
    render_buildings(b)
    cv = UI['battle_canvas']
    _coords = cv.coords
    _icfg = cv.itemconfigure
    for n in b.get('nests', []):
        if n.get('gun') is None:
            continue
        nx, ny = n['x'], n['y']
        if n.get('dead'):
            if not n.get('_dead_ui'):
                n['_dead_ui'] = True
                _icfg(n['gun'], state='hidden')
                _icfg(n['flash'], state='hidden')
                _icfg(n['hpb'], state='hidden')
                _icfg(n['hpf'], state='hidden')
                _icfg(n['ring'], outline='#2a2e31')
                _icfg(n['base'], fill='#2b2f33')
                _icfg(n['txt'], text='残骸', fill='#7a8187')
            continue
        a = n.get('angle', 0.0)
        cg = math.cos(a)
        sg = math.sin(a)
        hp = n.get('hp', MG_HP)
        mh = n.get('maxhp', MG_HP)
        if hp < mh - 0.01:
            r = max(0.02, hp / mh)
            _coords(n['hpb'], nx - 14, ny - 22, nx + 14, ny - 18)
            _coords(n['hpf'], nx - 14, ny - 22, nx - 14 + 28 * r, ny - 18)
            if not n.get('_hpshow'):
                n['_hpshow'] = True
                _icfg(n['hpb'], state='normal')
                _icfg(n['hpf'], state='normal')
            _icfg(n['hpf'], fill=('#7bd66b' if r > 0.5 else ('#ffd166' if r > 0.25 else '#ff6b5a')))
        elif n.get('_hpshow'):
            n['_hpshow'] = False
            _icfg(n['hpb'], state='hidden')
            _icfg(n['hpf'], state='hidden')
        if n.get('_rgx') != nx or n.get('_rgy') != ny or n.get('_rga') != a:
            _coords(n['gun'], nx, ny, nx + cg * 22, ny + sg * 22)
            n['_rgx'] = nx
            n['_rgy'] = ny
            n['_rga'] = a
        col = '#69a6ff' if n.get('side') == 'P' else ('#ff7261' if n.get('side') == 'E' else '#8e989f')
        if n.get('lastc') != col:
            _icfg(n['gun'], fill=col)
            _icfg(n['ring'], outline=col)
            n['lastc'] = col
        fl = n.get('hit_flash', 0.0) > 0
        if fl != n.get('_fl'):
            n['_fl'] = fl
            _icfg(n['flash'], state=('normal' if fl else 'hidden'))
        if fl:
            _coords(n['flash'], nx + cg * 24 - 4, ny + sg * 24 - 4, nx + cg * 24 + 4, ny + sg * 24 + 4)
    _skip_sp = b.get('_skipSprites', False)
    for s in b['squads']:
        if _skip_sp:
            continue
        live = s['live'] if ((not s['gone']) and s['alive'] > 0) else []
        if not live:
            if not s['all_hidden']:
                for i in range(s['max']):
                    if s['dot_on'][i]:
                        _icfg(s['items'][i], state='hidden')
                        _icfg(s['bar_bg'][i], state='hidden')
                        _icfg(s['bar_fg'][i], state='hidden')
                        s['dot_on'][i] = False
                        s['bar_bg_on'][i] = False
                for k in ('sel_item', 'hp_bg', 'hp_fg', 'mo_bg', 'mo_fg', 'lbl'):
                    _icfg(s[k], state='hidden')
                s['all_hidden'] = True
            continue
        s['all_hidden'] = False
        T = TYPES[s['type']]
        r0 = T['dotr']
        if s['hit_flash'] > 0:
            fill = '#fff3c4'
        elif s['state'] == 'rout':
            fill = '#8c8f92'
        else:
            fill = '#69a6ff' if s['side'] == 'P' else '#ff7261'
        if s['last_fill'] != fill:
            for i in live:
                _icfg(s['items'][i], fill=fill)
            s['last_fill'] = fill
        rout = s['state'] == 'rout'
        if s.get('_bar_rout') != rout:
            for i in range(s['max']):
                if s['dot_on'][i]:
                    _icfg(s['bar_fg'][i], state=('hidden' if rout else 'normal'))
                    if rout:
                        _icfg(s['bar_bg'][i], state='hidden')
                    elif s['bar_bg_on'][i]:
                        _icfg(s['bar_bg'][i], state='normal')
            s['_bar_rout'] = rout
        ux = s['ux']
        uy = s['uy']
        fxs = s['facing']
        cfs = None
        sfs = None
        shp_pts = s.get('shp78') or s['shape']
        ks = s['ks']
        shp = s['shp']
        mhp = s['mhp']
        dot_on = s['dot_on']
        bars_bg = s['bar_bg']
        bars_fg = s['bar_fg']
        bar_col = s['bar_col']
        rd_x = s.get('rd_x')
        if rd_x is None:
            rd_x = s['rd_x'] = [1e9] * s['max']
            s['rd_y'] = [1e9] * s['max']
            s['rd_f'] = [1e9] * s['max']
            s['rd_h'] = [-1.0] * s['max']
        rd_y = s['rd_y']
        rd_f = s['rd_f']
        rd_h = s['rd_h']
        if s.get('_lver') != s['live_ver']:
            s['_lset'] = set(live)
            s['_lver'] = s['live_ver']
        lset = s['_lset']
        for i in range(s['max']):
            on = i in lset
            if on != dot_on[i]:
                _icfg(s['items'][i], state=('normal' if on else 'hidden'))
                _icfg(bars_fg[i], state=('normal' if (on and not rout) else 'hidden'))
                if (not on) or rout:
                    if s['bar_bg_on'][i]:
                        _icfg(bars_bg[i], state='hidden')
                        s['bar_bg_on'][i] = False
                elif s['bar_bg_on'][i]:
                    _icfg(bars_bg[i], state='normal')
                dot_on[i] = on
                if on:
                    rd_x[i] = 1e9
            if not on:
                continue
            x = ux[i]
            y = uy[i]
            moved_px = abs(x - rd_x[i]) >= 0.12 or abs(y - rd_y[i]) >= 0.12 or abs(fxs - rd_f[i]) >= 0.01
            if moved_px:
                if cfs is None:
                    cfs = math.cos(fxs)
                    sfs = math.sin(fxs)
                pts = []
                _ap = pts.append
                for _px, _py in shp_pts:
                    _ap(x + (_px * cfs - _py * sfs) * ks)
                    _ap(y + (_px * sfs + _py * cfs) * ks)
                _coords(s['items'][i], *pts)
                rd_x[i] = x
                rd_y[i] = y
                rd_f[i] = fxs
            if rout:
                continue
            frac = shp[i] / mhp
            if (not moved_px) and abs(frac - rd_h[i]) < 0.003:
                continue
            rd_h[i] = frac
            bx0 = x - 5.5
            byy = y - r0 - 4.5
            if frac < 0.999:
                if not s['bar_bg_on'][i]:
                    s['bar_bg_on'][i] = True
                    _icfg(bars_bg[i], state='normal')
                _coords(bars_bg[i], bx0, byy, bx0 + 11.0, byy)
            elif s['bar_bg_on'][i]:
                s['bar_bg_on'][i] = False
                _icfg(bars_bg[i], state='hidden')
            _coords(bars_fg[i], bx0, byy, bx0 + 11.0 * frac, byy)
            col = '#5fe07a' if frac > 0.6 else ('#f4c64e' if frac > 0.3 else '#ff6a55')
            if bar_col[i] != col:
                _icfg(bars_fg[i], fill=col)
                bar_col[i] = col
        if not s['shown']:
            _icfg(s['lbl'], state='hidden')
            s['shown'] = True
            s['shown_rout'] = False
        elif s['shown_rout'] != rout:
            _icfg(s['lbl'], state='hidden')
            s['shown_rout'] = rout
        sel = s['id'] in b['sel']
        _sv = s.get('_sel_vis', False)
        if sel:
            _sk = (s['x'], s['y'], s['frx'], s['fry'])
            if s.get('_selk') != _sk:
                s['_selk'] = _sk
                _coords(s['sel_item'], s['x'] - s['frx'] - 9, s['y'] - s['fry'] - 14, s['x'] + s['frx'] + 9, s['y'] + s['fry'] + 9)
            if not _sv:
                s['_sel_vis'] = True
                _icfg(s['sel_item'], state='normal')
            _icfg(s['lbl'], state='hidden' if rout else 'normal')
        elif _sv:
            s['_sel_vis'] = False
            s['_selk'] = None
            s['_lblk'] = None
            _icfg(s['sel_item'], state='hidden')
            _icfg(s['lbl'], state='hidden')
        if not rout and sel:
            mark = ''
            if s['prone']:
                mark = ' 伏'
            elif s['suppress'] > 0:
                mark = ' 压'
            elif s.get('burn', 0.0) > 0:
                mark = ' 燃'
            elif s.get('emp', 0.0) > 0:
                mark = ' 扰'
            _ltxt = '%s%s' % (T['short'], mark)
            _lk = (s['x'], s['y'], s['fry'], _ltxt)
            if s.get('_lblk') != _lk:
                s['_lblk'] = _lk
                _coords(s['lbl'], s['x'], s['y'] - s['fry'] - 11)
                _icfg(s['lbl'], text=_ltxt)
    pool = BATTLE_MISC['proj_items']
    _np = len(b['projs'])
    for i in range(_np):
        it = pool[i]
        p = b['projs'][i]
        pr = p['t'] / p['dur']
        px = p['x0'] + (p['x1'] - p['x0']) * pr
        py = p['y0'] + (p['y1'] - p['y0']) * pr - math.sin(pr * math.pi) * p['arc']
        flat = p.get('arc', 0.0) <= 0.01
        q = max(0.0, pr - (0.2 if flat else 0.06))
        px2 = p['x0'] + (p['x1'] - p['x0']) * q
        py2 = p['y0'] + (p['y1'] - p['y0']) * q - math.sin(q * math.pi) * p['arc']
        _coords(it, px2, py2, px, py)
        _cfg = ('r' if p.get('rocket') else ('n' if flat else 'a'))
        if p.get('_cfg') != _cfg:
            p['_cfg'] = _cfg
            if _cfg == 'r':
                _icfg(it, state='normal', width=4, fill='#ff7a36')
            else:
                _icfg(it, state='normal', width=(2 if flat else 3), fill=('#fff5d2' if flat else '#ffcf7a'))
    _old = b.get('_projVis', 0)
    if _old > _np:
        for i in range(_np, _old):
            _icfg(pool[i], state='hidden')
    b['_projVis'] = _np
    _dpool = BATTLE_MISC.get('drone_items') or []
    _nd = len(b.get('drones', ()))
    for i in range(_nd):
        d = b['drones'][i]
        it = _dpool[i]
        pr = min(1.0, d['t'] / d['dur'])
        px = d['x0'] + (d['x1'] - d['x0']) * pr
        py = d['y0'] + (d['y1'] - d['y0']) * pr - math.sin(pr * math.pi) * d['arc']
        ang = d['t'] * 5.0
        ca = math.cos(ang)
        sa = math.sin(ang)
        pts = []
        _ap = pts.append
        for qx, qy in DRONE_PTS:
            _ap(px + (qx * ca - qy * sa) * 1.15)
            _ap(py + (qx * sa + qy * ca) * 1.15)
        _coords(it, *pts)
        dcol = '#bfeaff' if d['side'] == 'P' else '#ffc9a6'
        if d.get('_dc') != dcol:
            d['_dc'] = dcol
            _icfg(it, state='normal', fill=dcol)
    _dold = b.get('_droneVis', 0)
    if _dold > _nd:
        for i in range(_nd, _dold):
            _icfg(_dpool[i], state='hidden')
    b['_droneVis'] = _nd
    _apool = BATTLE_MISC.get('air_items') or []
    _aruns = b.get('airRuns') or []
    _na = min(len(_apool), len(_aruns))
    for i in range(_na):
        d = _aruns[i]
        it = _apool[i]
        pr = min(1.0, d['t'] / max(0.05, d['dur']))
        px = d['x0'] + (d['x1'] - d['x0']) * pr
        py = d['y0'] + (d['y1'] - d['y0']) * pr
        ang = math.atan2(d['y1'] - d['y0'], d['x1'] - d['x0'])
        ca = math.cos(ang)
        sa = math.sin(ang)
        pts = []
        _ap = pts.append
        for qx, qy in AIR_PTS:
            _ap(px + qx * ca - qy * sa)
            _ap(py + qx * sa + qy * ca)
        _coords(it, *pts)
        if d.get('_cfg') is None:
            d['_cfg'] = True
            _icfg(it, state='normal')
    if len(_apool) > _na and b.get('_airVis', 0) > _na:
        for i in range(_na, b.get('_airVis', 0)):
            _icfg(_apool[i], state='hidden')
    b['_airVis'] = _na
    _bpool = BATTLE_MISC.get('bomb_items') or []
    _nbm = 0
    _bprev = b.get('_bombVis', 0)
    for d in _aruns:
        for bm in d['bombs']:
            if bm[3] or bm[2] - d['t'] > 0.26 or _nbm >= len(_bpool):
                continue
            it = _bpool[_nbm]
            _nbm += 1
            f = clamp((d['t'] - (bm[2] - 0.26)) / 0.26, 0.0, 1.0)
            _fx0 = d['x0'] + (d['x1'] - d['x0']) * clamp(bm[2] / max(0.05, d['dur']), 0.0, 1.0)
            _fy0 = d['y0'] + (d['y1'] - d['y0']) * clamp(bm[2] / max(0.05, d['dur']), 0.0, 1.0)
            bx = _fx0 + (bm[0] - _fx0) * f
            by = _fy0 + (bm[1] - _fy0) * f
            _coords(it, bx - 4.0, by - 3.0, bx + 4.0, by + 3.0)
            if _nbm - 1 >= _bprev:
                _icfg(it, state='normal')
    if len(_bpool) > _nbm and b.get('_bombVis', 0) > _nbm:
        for i in range(_nbm, b.get('_bombVis', 0)):
            _icfg(_bpool[i], state='hidden')
    b['_bombVis'] = _nbm
    for sh in b['barrage']:
        if not sh.get('missile'):
            continue
        mf = sh.get('mf', 0.55)
        tt = sh['t']
        if tt > mf or tt < 0:
            mi = sh.get('_mi')
            if mi:
                sh['_mon'] = False
                for _it in mi:
                    _icfg(_it, state='hidden')
            continue
        if not sh.get('_mi'):
            sh['_mi'] = [cv.create_line(0, 0, 0, 0, fill='#ff8a3c', width=9, capstyle='round'),
                         cv.create_line(0, 0, 0, 0, fill='#ffe2a0', width=4, capstyle='round'),
                         cv.create_line(0, 0, 0, 0, fill='#fff8e6', width=2, capstyle='round'),
                         cv.create_oval(0, 0, 0, 0, fill='#e9f2ff', outline='#ff9a3c', width=2)]
        mi = sh['_mi']
        if not sh.get('_mon'):
            sh['_mon'] = True
            for _it in mi:
                _icfg(_it, state='normal')
        pr = 1.0 - max(0.0, tt) / mf
        pr = pr * pr * (3.0 - 2.0 * pr) * 0.55 + pr * 0.45
        x0 = sh.get('sx', sh['x'] - 160.0)
        y0 = sh.get('sy', -60.0)
        hx = x0 + (sh['x'] - x0) * pr
        hy = y0 + (sh['y'] - y0) * pr
        dx = sh['x'] - x0
        dy = sh['y'] - y0
        dd = max(1.0, math.hypot(dx, dy))
        ux = dx / dd
        uy = dy / dd
        tl = 70.0 + 105.0 * pr
        _coords(mi[0], hx - ux * tl, hy - uy * tl, hx, hy)
        _coords(mi[1], hx - ux * tl * 0.92, hy - uy * tl * 0.92, hx, hy)
        _coords(mi[2], hx - ux * (tl * 0.55), hy - uy * (tl * 0.55), hx + ux * 5, hy + uy * 5)
        _coords(mi[3], hx - 4, hy - 4, hx + 5, hy + 5)
    for sm in b['smokes']:
        blobs = sm.get('blobs', [])
        if 'items' not in sm:
            sm['items'] = []
            for _ in blobs:
                sm['items'].append(cv.create_oval(0, 0, 0, 0, fill='#d5dade', outline='', stipple='gray50'))
            sm['_st'] = [None] * len(sm['items'])
        grow = min(1.0, sm['t'] / 0.9)
        life = sm['t'] / max(0.1, sm['dur'])
        fade = 1.0 if life <= 0.4 else max(0.0, 1.0 - (life - 0.4) / 0.6)
        st = 'gray75' if fade > 0.82 else ('gray50' if fade > 0.58 else ('gray25' if fade > 0.32 else 'gray12'))
        tt = sm['t']
        for k, it in enumerate(sm['items']):
            ox, oy, br, ph, sp = blobs[k]
            dx = ox + math.sin(tt * 0.25 * sp + ph) * 10.0 + ox * life * 0.25
            dy = oy + math.cos(tt * 0.21 * sp + ph) * 8.0 - (1.0 - fade) * 12.0
            rr = br * (0.45 + 0.55 * grow) * (0.35 + 0.65 * fade)
            cx = sm['x'] + dx
            cy = sm['y'] + dy
            _coords(it, cx - rr, cy - rr * 0.86, cx + rr, cy + rr * 0.86)
            if sm['_st'][k] != st:
                sm['_st'][k] = st
                _icfg(it, stipple=st)
    for f in b['fx']:
        if 'item' not in f:
            if f['type'] == 'text':
                f['item'] = cv.create_text(f['x'], f['y'], text=f['txt'], fill='#ffe9b0', font=('Microsoft YaHei', 11, 'bold'))
            elif f['type'] == 'ring':
                f['item'] = cv.create_oval(f['x'] - 8, f['y'] - 8, f['x'] + 8, f['y'] + 8, outline=f.get('color', '#ffe08a'), width=2)
            elif f['type'] in ('boom', 'fire'):
                rr0 = f.get('r', 125) * 1.1
                f['item'] = cv.create_oval(f['x'] - rr0, f['y'] - rr0, f['x'] + rr0, f['y'] + rr0, fill='#ffd26a', outline='', stipple='gray50')
        fp = min(1.0, f['t'] / f['dur'])
        if f['type'] == 'text':
            _coords(f['item'], f['x'], f['y'] - fp * 24)
        elif f['type'] == 'ring':
            rr = 8 + fp * f.get('rmax', 22)
            _coords(f['item'], f['x'] - rr, f['y'] - rr, f['x'] + rr, f['y'] + rr)
        elif f['type'] in ('boom', 'fire'):
            base_r = f.get('r', 125)
            rr = base_r * (0.45 + 0.75 * fp)
            _coords(f['item'], f['x'] - rr, f['y'] - rr, f['x'] + rr, f['y'] + rr)
            _fc = ('#ffe08a' if fp < 0.25 else ('#ff8a3c' if fp < 0.6 else '#c0501e'))
            if f.get('_fc') != _fc:
                f['_fc'] = _fc
                _icfg(f['item'], fill=_fc)
    b['_wfx'] = b.get('_wfx', 0) + 1
    if BATTLE_MISC['rain'] and b['_wfx'] % 3 == 0:
        for it in BATTLE_MISC['rain']:
            rx = random.uniform(-50, BW + 50)
            ry = random.uniform(0, BH)
            _coords(it, rx, ry, rx - 7, ry + 18)
    if BATTLE_MISC['flake'] and b['_wfx'] % 3 == 0:
        wk = b['weather']['key']
        for it in BATTLE_MISC['flake']:
            rx = random.uniform(-30, BW + 30)
            ry = random.uniform(0, BH)
            if wk == 'snowf':
                _coords(it, rx - 2.5, ry - 2.5, rx + 2.5, ry + 2.5)
            elif wk == 'sand':
                _coords(it, rx, ry, rx + 26, ry + 3)
            else:
                _coords(it, rx, ry, rx + 34, ry + 4)
    _uc = b.setdefault('_uiCache', {})
    dr = b['drag']
    _don = bool(dr)
    if _don:
        _coords(BATTLE_MISC['drag'], min(dr['x0'], dr['x1']), min(dr['y0'], dr['y1']), max(dr['x0'], dr['x1']), max(dr['y0'], dr['y1']))
    if _uc.get('drag') != _don:
        _uc['drag'] = _don
        _icfg(BATTLE_MISC['drag'], state=('normal' if _don else 'hidden'))
    mx, my = b['mouse']
    _aon = bool(b['aimMode'] and mx >= 0)
    if _aon:
        rr = 95
        _coords(BATTLE_MISC['aim'], mx - rr, my - rr, mx + rr, my + rr)
    if _uc.get('aim') != _aon:
        _uc['aim'] = _aon
        _icfg(BATTLE_MISC['aim'], state=('normal' if _aon else 'hidden'))
    if b['buff']:
        _btp = b['buff']['type']
        _btxt = {'rage': '冲锋号 +35%近战 ', 'wall': '固守令 -40%受伤 ', 'heal': '战地急救 持续回血 '}.get(_btp, '斩首令 +25%火器 ') + ('%.1fs' % b['buff']['t'])
        _bcol = {'rage': '#ffb37a', 'wall': '#8fe3b4', 'heal': '#a8f08a'}.get(_btp, '#8fd0ff')
        _bk = ('on', _btxt, _bcol)
    else:
        _bk = ('off',)
    if _uc.get('buff') != _bk:
        _uc['buff'] = _bk
        if _bk[0] == 'off':
            _icfg(BATTLE_MISC['buff'], state='hidden')
        else:
            _icfg(BATTLE_MISC['buff'], state='normal', text=_btxt, fill=_bcol)
    if not b['started']:
        _bm = ('start', '两军对垒 — 可先布阵下令，按 空格 开战')
    elif b.get('reinfT', 0) > 0 and not b['over']:
        _bm = ('reinf', '守军助阵！%s 守军 %d 人加入战场' % (b.get('reinfCity', ''), b.get('reinfN', 0)))
    elif b['paused'] and not b['over']:
        _bm = ('pause', '已暂停（空格继续）')
    else:
        _bm = ('hide', '')
    if _uc.get('banner') != _bm:
        _uc['banner'] = _bm
        if _bm[0] == 'hide':
            _icfg(BATTLE_MISC['banner'], state='hidden')
            _icfg(BATTLE_MISC['banner_bg'], state='hidden')
        else:
            _icfg(BATTLE_MISC['banner'], state='normal', text=_bm[1])
            _icfg(BATTLE_MISC['banner_bg'], state='normal')


def update_battle_bar():
    b = G['battle']
    if not b or not UI.get('bar'):
        return
    bar = UI['bar']
    if UI.get('_bar_cache_id') != id(bar):
        UI['_bar_cache_id'] = id(bar)
        UI['_bar_cache'] = {}
    _bc = UI['_bar_cache']
    p_a = active_count(b, 'P')
    e_a = active_count(b, 'E')
    stance_name = {'assault': '突击', 'hold': '固守', 'flank': '包抄'}[b['aiStance']]
    info = '我军 %d 人 · 敌军 %d 人(战术:%s) · %d 秒 · 速度×%d' % (p_a, e_a, stance_name, int(b['time']), b['speed'])
    if UI.get('info_txt') != info:
        UI['info_txt'] = info
        bar['info'].config(text=info)
    txt = '开战 (空格)' if b['paused'] else '暂停 (空格)'
    if bar['pause']['text'] != txt:
        bar['pause'].config(text=txt)
    sp = '速度 ×%d' % b['speed']
    if bar['speed']['text'] != sp:
        bar['speed'].config(text=sp)
    dr = '击鼓激励 ×%d' % b['drum']
    if bar['drum']['text'] != dr:
        bar['drum'].config(text=dr)
    _dst = 'disabled' if (b['drum'] <= 0 or b['over']) else 'normal'
    if _bc.get('drum_st') != _dst:
        _bc['drum_st'] = _dst
        bar['drum'].config(state=_dst)
    smk = '烟幕 ×%d' % b['smokeLeft']
    if bar['smoke']['text'] != smk:
        bar['smoke'].config(text=smk)
    _sst = 'disabled' if (b['smokeLeft'] <= 0 or b['over']) else 'normal'
    if _bc.get('smoke_st') != _sst:
        _bc['smoke_st'] = _sst
        bar['smoke'].config(state=_sst)
    g = GENERALS[G['general']]
    if b['aimMode'] == 'barrage':
        sk = g['skName'] + '：选落点'
    elif b['aimMode'] == 'smoke':
        sk = '%s %.0fs' % (g['skName'], b['skillCd']) if b['skillCd'] > 0 else (g['skName'] + ' (E)')
    elif b['skillCd'] > 0:
        sk = '%s %.0fs' % (g['skName'], b['skillCd'])
    else:
        sk = g['skName'] + ' (E)'
    if bar['skill']['text'] != sk:
        bar['skill'].config(text=sk)
    at = 'AI 托管：开 (B)' if b.get('pauto') else 'AI 托管：关 (B)'
    if bar['auto']['text'] != at:
        bar['auto'].config(text=at)
    _abg = '#2e6b5a' if b.get('pauto') else '#243447'
    if _bc.get('auto_bg') != _abg:
        _bc['auto_bg'] = _abg
        bar['auto'].config(bg=_abg)
    if bar.get('stance') is not None:
        _sn = {'auto': '自由', 'assault': '突击', 'hold': '固守', 'focus': '集火'}[b.get('stance', 'auto')]
        _stx = '战术：' + _sn
        if bar['stance']['text'] != _stx:
            bar['stance'].config(text=_stx)
        _sbg = '#3a5a7a' if b.get('stance', 'auto') != 'auto' else '#243447'
        if _bc.get('stance_bg') != _sbg:
            _bc['stance_bg'] = _sbg
            bar['stance'].config(bg=_sbg)
    st = '声音：开 (M)' if SND['on'] else '声音：关 (M)'
    if bar['snd']['text'] != st:
        bar['snd'].config(text=st)
    _skst = 'disabled' if ((b['skillCd'] > 0 and b['aimMode'] != 'barrage') or b['over']) else 'normal'
    if _bc.get('skill_st') != _skst:
        _bc['skill_st'] = _skst
        bar['skill'].config(state=_skst)


# ================= 计时循环 =================
def try_garrison_reinforce(b):
    if b.get('reinf') or b['over'] or not b.get('started', True):
        return False
    if b['attacker'] != 'P' or b['terrain'] == 'sea':
        return False
    if b['time'] - b.get('_reinT', -5.0) < 0.5:
        return False
    b['_reinT'] = b['time']
    p_alive = 0
    for s in b['squads']:
        if s['side'] == 'P' and s['alive'] > 0 and s['state'] != 'rout' and not s['gone']:
            p_alive += s['alive']
    if p_alive <= 0 or p_alive > 50:
        return False
    cid = b.get('from', -1)
    c = None
    if 0 <= cid < len(G['cities']) and G['cities'][cid]['owner'] == 'P':
        c = G['cities'][cid]
    if c is None:
        best = None
        for cc in G['cities']:
            if cc['owner'] == 'P' and cc.get('garrison'):
                d = abs(cc['x'] - G['cities'][b['city']]['x']) + abs(cc['y'] - G['cities'][b['city']]['y'])
                if best is None or d < best[0]:
                    best = (d, cc)
        if best:
            c = best[1]
    if c is None:
        b['reinf'] = True
        return False
    gar = [q for q in c.get('garrison', []) if q.get('n', 0) > 0 and q['type'] != 'boat']
    if not gar:
        b['reinf'] = True
        return False
    c['garrison'] = [q for q in c.get('garrison', []) if q not in gar]
    total = len(gar)
    bw = G['bonus']
    e_atk = enemy_atk_scale()
    spacing = min(70, 420.0 / max(1, total - 1)) if total > 1 else 0.0
    added = 0
    for i, q in enumerate(gar):
        qtype = q['type']
        n = max(0, int(q['n']))
        px = 120.0
        py = BH / 2.0 + (i - (total - 1) / 2.0) * spacing
        if b['terrain'] == 'river' and qtype != 'boat':
            if RIVER_Y0 - 16 <= py <= RIVER_Y1 + 16:
                py = 210.0 if i % 2 == 0 else BH - 210.0
        py = clamp(py, 70, BH - 70)
        fry0 = 24.0 if total <= 1 else min(24.0, max(14.0, spacing * 0.29))
        disk = unit_disk(max(1, n))
        for k in range(n):
            _battle_seq[0] += 1
            sx = clamp(px + disk[k][0] * 58.0 + random.uniform(-3.0, 3.0), 20, BW - 20)
            sy = clamp(py + disk[k][1] * fry0 + random.uniform(-3.0, 3.0), 24, BH - 24)
            sq = {
                'id': _battle_seq[0], 'side': 'P', 'type': qtype, 'max': 1, 'alive': 1,
                'x': sx, 'y': sy, 'facing': 0.0,
                'state': 'idle', 'order': None, 'hold': False, 'charge_ready': False, 'prone': False, 'suppress': 0.0, 'emp': 0.0, 'burn': 0.0, 'focus': 0,
                'cd': 0.5 + random.random() * 0.8, 'rcd': 0.9 + random.random() * 0.9, 'stuckT': 0.0,
                'dmg_acc': 0.0, 'last_hit': -99.0, 'in_melee': False, 'hit_flash': 0.0, 'inspired': 0.0,
                'gone': False, 'morale': 100.0,
                'b_atk': (1 + bw['atk']) * b.get('armMul', 1.0), 'b_def': 1 - bw['def_'], 'b_spd': 1 + bw['speed'],
                'b_rng': (1 + bw['rangedDmg']) * b.get('armMul', 1.0), 'b_range': bw['rangedRange'],
                'frx': 7.0, 'fry': 5.0, 'slots': [(0.0, 0.0)],
                'scatter': [(random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0))],
                'wob': [random.uniform(0.0, TAU)],
                'ox': [0.0], 'oy': [0.0],
                'ux': [sx], 'uy': [sy],
                'mhp': SOLDIER_HP, 'shp': [SOLDIER_HP], 'live': [0], 'live_ver': 0,
                'troops': 1.0, 'mtgt': 0, 'maq': random.random() * 0.12,
                'ftgt': 0, 'faq': random.random() * 0.3, 'grp': i, 'nest': 0,
            }
            b['squads'].append(sq)
            if b.get('canvas_ready'):
                try:
                    init_squad_canvas(b, sq)
                except Exception:
                    pass
            added += 1
    if b.get('grid') is not None:
        try:
            b['grid'] = None
        except Exception:
            pass
    b['reinf'] = True
    b['reinfN'] = added
    b['reinfT'] = 2.4
    b['reinfCity'] = c['name']
    try:
        add_log('%s 守军前来助阵（%d 人）！' % (c['name'], added))
    except Exception:
        pass
    return added > 0


def _battle_tick_impl():
    if G['phase'] != 'battle':
        return
    b = G['battle']
    if not b:
        return
    now = time.time()
    _ft = b.get('_fpsT', 0.0)
    if not _ft:
        b['_fpsT'] = now
        b['_fpsN'] = 0
    b['_fpsN'] = b.get('_fpsN', 0) + 1
    if now - _ft >= 0.5:
        b['fps'] = b['_fpsN'] / (now - _ft)
        b['_fpsN'] = 0
        b['_fpsT'] = now
    dt_real = min(0.06, now - b['lastT'])
    b['lastT'] = now
    fdt = 0.0 if b['paused'] else dt_real * b['speed']
    if (not b['over']) and fdt > 0:
        update_battle(b, fdt)
        try_garrison_reinforce(b)
    if b.get('reinfT', 0) > 0:
        b['reinfT'] -= dt_real
    update_projs(b, fdt)
    if b['over']:
        b['overT'] += dt_real
        if b['overT'] > 1.1 and not b['shown']:
            show_battle_result(b)
    update_battle_bar()
    if G['battle'] is b:
        _alv = 0
        for s in b['squads']:
            if s['alive'] > 0 and not s['gone'] and s['state'] != 'rout':
                _alv += s['alive']
        b['_fc'] = b.get('_fc', 0) + 1
        if _alv > 1400:
            b['_skipSprites'] = (b['_fc'] % 4 != 1)
        elif _alv > 300:
            b['_skipSprites'] = (b['_fc'] % 2 == 0)
        else:
            b['_skipSprites'] = False
        b['_renderDt'] = 0.0 if (b['paused'] or b['over']) else fdt
        render_battle(b)
        if b.get('canvas_ready') and now - b.get('_fpsUi', 0.0) > 0.25:
            b['_fpsUi'] = now
            try:
                UI['battle_canvas'].itemconfigure('fps', text='FPS %.0f' % b.get('fps', 0.0))
            except Exception:
                pass
    _cost = time.time() - now
    _delay = int((0.0110 - _cost) * 1000)
    if _delay < 1:
        _delay = 1
    if _delay > 15:
        _delay = 15
    UI['root'].after(_delay, battle_tick)


def battle_tick():
    try:
        _battle_tick_impl()
    except Exception:
        try:
            if G.get('phase') == 'battle':
                UI['root'].after(15, battle_tick)
        except Exception:
            pass


def map_tick():
    if G['phase'] == 'map' and UI.get('map_canvas') is not None:
        try:
            draw_map()
        except tk.TclError:
            return
    UI['root'].after(110, map_tick)


# ================= 界面：构建与刷新 =================
def mk_btn(parent, text, cmd, size=9, padx=6, pady=2, **kw):
    return tk.Button(parent, text=text, command=cmd, bg='#243447', fg='#f0e6c8',
                     activebackground='#3a5270', activeforeground='#ffe2a0', disabledforeground='#5a6672',
                     relief='flat', font=('Microsoft YaHei', size), padx=padx, pady=pady,
                     cursor='hand2', takefocus=0, **kw)



_SLIDE_W = []
_SLIDE_JOB = [None]


def _slide_tick():
    _SLIDE_JOB[0] = None
    keep = []
    for w in _SLIDE_W:
        try:
            if w.winfo_exists():
                w._tick()
                keep.append(w)
        except tk.TclError:
            pass
    _SLIDE_W[:] = keep
    if keep and UI.get('root') is not None:
        try:
            _SLIDE_JOB[0] = UI['root'].after(45, _slide_tick)
        except Exception:
            _SLIDE_JOB[0] = None


class SlideText(tk.Canvas):
    def __init__(self, parent, text='', bg='#121a25', fg='#d8d2c0', font=F_S, height=20, padx=6,
                 align='left', command=None, state='normal', disabled_fg=None, border=None, **kw):
        _w0 = kw.pop('width', 10)
        tk.Canvas.__init__(self, parent, height=height, bg=bg, highlightthickness=0, bd=0,
                           width=_w0, cursor=('hand2' if command else ''), takefocus=0, **kw)
        self._txt = text or ''
        self._bg = bg
        self._fg = fg
        self._dis = disabled_fg or '#5a6672'
        self._font = tkfont.Font(root=self, font=font)
        self._padx = padx
        self._hh = height
        self._align = align
        self._command = command
        self._state = state
        self._off = 0.0
        self._wait = 35
        self._tw = 0
        self._gap = 48
        self._cw = _w0
        self._job = None
        self._item = self.create_text(padx, height // 2, text='', anchor='w', fill=fg, font=font)
        if border:
            self._rect = self.create_rectangle(1, 1, 9, height - 1, outline=border, width=1)
        else:
            self._rect = None
        if command:
            self.bind('<Button-1>', self._click)
            self.bind('<Enter>', self._enter)
            self.bind('<Leave>', self._leave)
        self.bind('<Configure>', self._on_cfg)
        self._render()

    def _flat(self):
        return self._txt.replace('\n', ' ｜ ')

    def _on_cfg(self, e=None):
        self._cw = max(10, self.winfo_width())
        self._off = 0.0
        self._wait = 35
        self._render()
        self._schedule()

    def _click(self, e=None):
        if self._state != 'disabled' and self._command is not None:
            self._command()

    def _enter(self, e=None):
        if self._state != 'disabled' and self._rect is not None:
            tk.Canvas.itemconfigure(self, self._rect, outline='#ffe2a0')

    def _leave(self, e=None):
        if self._rect is not None:
            tk.Canvas.itemconfigure(self, self._rect, outline='#3a5270')

    def _render(self):
        try:
            x0, y0, x1, y1 = tk.Canvas.coords(self, self._item)
            cx = (x0 + x1) / 2.0
            cy = (y0 + y1) / 2.0
        except Exception:
            cx, cy = self._padx, self._hh // 2
        if self._rect is not None:
            tk.Canvas.coords(self, self._rect, 1, 1, max(9, self._cw - 1), self._hh - 1)
        t = self._flat()
        self._tw = self._font.measure(t)
        avail = max(10, self._cw - 2 * self._padx)
        col = (self._fg if self._state != 'disabled' else self._dis)
        if self._tw <= avail + 2:
            self._off = 0.0
            if self._align == 'center':
                x = (self._cw - self._tw) / 2.0
            elif self._align == 'right':
                x = self._cw - self._padx - self._tw
            else:
                x = self._padx
            tk.Canvas.coords(self, self._item, x, self._hh / 2)
        else:
            tk.Canvas.coords(self, self._item, self._padx - self._off, self._hh / 2)
        tk.Canvas.itemconfigure(self, self._item, text=t, fill=col)

    def _schedule(self):
        if self not in _SLIDE_W:
            _SLIDE_W.append(self)
        if _SLIDE_JOB[0] is None and UI.get('root') is not None:
            try:
                _SLIDE_JOB[0] = UI['root'].after(45, _slide_tick)
            except Exception:
                _SLIDE_JOB[0] = None

    def _tick(self):
        try:
            if not self.winfo_ismapped():
                return
            avail = max(10, self._cw - 2 * self._padx)
            if self._tw <= avail + 2:
                return
            if self._wait > 0:
                self._wait -= 1
                return
            self._off += 1.0
            if self._off >= self._tw + self._gap:
                self._off = 0.0
                self._wait = 40
                tk.Canvas.coords(self, self._item, self._padx, self._hh / 2)
                return
            tk.Canvas.coords(self, self._item, self._padx - self._off, self._hh / 2)
        except tk.TclError:
            pass

    def configure(self, **kw):
        redraw = False
        if 'text' in kw:
            t = kw.pop('text')
            t = '' if t is None else str(t)
            if t != self._txt:
                self._txt = t
                self._off = 0.0
                self._wait = 35
                redraw = True
        if 'state' in kw:
            st = kw.pop('state')
            if st != self._state:
                self._state = st
                redraw = True
        if 'command' in kw:
            self._command = kw.pop('command')
        if 'bg' in kw:
            self._bg = kw.pop('bg')
            tk.Canvas.configure(self, bg=self._bg)
        if 'fg' in kw:
            self._fg = kw.pop('fg')
            redraw = True
        if kw:
            tk.Canvas.configure(self, **kw)
        if redraw:
            self._render()
        if self.winfo_ismapped():
            self._schedule()

    config = configure


class SlideBlock(tk.Frame):
    def __init__(self, parent, bg='#1b2735', fg='#dfe8f2', font=('Microsoft YaHei', 8), height=15, padx=0, lines=3):
        tk.Frame.__init__(self, parent, bg=bg)
        self.rows = []
        for _i in range(lines):
            r = SlideText(self, text='', bg=bg, fg=fg, font=font, height=height, padx=padx)
            r.pack(fill='x')
            self.rows.append(r)

    def configure(self, **kw):
        if 'text' in kw:
            t = kw.pop('text')
            t = '' if t is None else str(t)
            ls = t.split('\n')
            for i, r in enumerate(self.rows):
                r.configure(text=(ls[i] if i < len(ls) else ''))
        if 'fg' in kw:
            c = kw.pop('fg')
            for r in self.rows:
                r.configure(fg=c)
        if kw:
            tk.Frame.configure(self, **kw)

    config = configure


def mk_slide_btn(parent, text, cmd, size=8, height=21, bg='#243447', fg='#f0e6c8', padx=5, align='center', bold=False, disabled_fg=None, border=None):
    fnt = ('Microsoft YaHei', size, 'bold') if bold else ('Microsoft YaHei', size)
    return SlideText(parent, text=text, bg=bg, fg=fg, font=fnt, height=height, padx=padx, align=align,
                     command=cmd, disabled_fg=disabled_fg, border=(border or '#3a5270'))


def build_ui():
    root = tk.Tk()
    root.title('烽火江山 · 现代战争 V' + VER)
    root.geometry('1300x716')
    root.resizable(False, False)
    root.configure(bg='#0e141c')
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)
    UI['root'] = root

    mf = tk.Frame(root, bg='#0e141c')
    mf.grid(row=0, column=0, sticky='nsew')
    UI['map_frame'] = mf
    mc = tk.Canvas(mf, width=VW, height=VH, bg='#162230', highlightthickness=0, cursor='hand2',
                   scrollregion=(0, 0, MW, MH))
    mc.pack(side='left')
    UI['map_canvas'] = mc
    UI['map_drag'] = None
    hint = tk.Label(mf, text='左键点城池行军 · 按住左键/右键拖动地图 · 滚轮或 +/- 缩放', bg='#0b1219', fg='#cfd8c8',
                    font=('Microsoft YaHei', 8), padx=8, pady=2)
    hint.place(x=10, y=VH - 8, anchor='sw')
    zb = tk.Frame(mf, bg='#0b1219')
    zb.place(x=VW - 10, y=VH - 6, anchor='se')
    for txt, cmd in (('＋', lambda: map_zoom_step(1.25)), ('－', lambda: map_zoom_step(0.8)), ('全图', map_fit)):
        b = tk.Button(zb, text=txt, command=cmd, bg='#1e2d3f', fg='#ffe2a0', activebackground='#2f4560',
                      activeforeground='#fff2cc', relief='flat', font=('Microsoft YaHei', 9, 'bold'),
                      padx=7, pady=1, cursor='hand2', takefocus=0, width=(4 if txt == '全图' else 2))
        b.pack(side='left', padx=2, pady=2)

    side = tk.Frame(mf, width=300, height=680, bg='#121a25')
    side.pack(side='left', fill='y')
    side.pack_propagate(False)
    inner = tk.Frame(side, bg='#121a25')
    inner.pack(fill='both', expand=True, padx=10, pady=6)

    hd = tk.Frame(inner, bg='#121a25')
    hd.pack(fill='x')
    tk.Label(hd, text='烽火江山', bg='#121a25', fg='#ffe2a0', font=('Microsoft YaHei', 16, 'bold')).pack(side='left')
    tk.Label(hd, text='大战略 · 现代战争', bg='#121a25', fg='#8b97a8', font=('Microsoft YaHei', 8)).pack(side='right', pady=(6, 0))

    st = tk.Frame(inner, bg='#121a25')
    st.pack(fill='x', pady=(2, 2))
    UI['gold'] = tk.Label(st, text='金 0', bg='#1b2735', fg='#ffe2a0', font=F_M, padx=8, pady=2)
    UI['gold'].grid(row=0, column=0, sticky='we', padx=(0, 3), pady=1)
    UI['mp'] = tk.Label(st, text='兵源 0', bg='#1b2735', fg='#ffe2a0', font=F_M, padx=8, pady=2)
    UI['mp'].grid(row=0, column=1, sticky='we', padx=(3, 0), pady=1)
    UI['turn_l'] = tk.Label(st, text='回合 1', bg='#1b2735', fg='#ffe2a0', font=F_M, padx=8, pady=2)
    UI['turn_l'].grid(row=1, column=0, sticky='we', padx=(0, 3), pady=1)
    UI['city'] = tk.Label(st, text='城池 1/20', bg='#1b2735', fg='#ffe2a0', font=F_M, padx=8, pady=2)
    UI['city'].grid(row=1, column=1, sticky='we', padx=(3, 0), pady=1)
    st.grid_columnconfigure(0, weight=1)
    st.grid_columnconfigure(1, weight=1)

    UI['end_btn'] = tk.Button(inner, text='结 束 回 合', command=end_turn, bg='#d9a441', fg='#1d1405',
                              activebackground='#e8b855', activeforeground='#1d1405', disabledforeground='#7a6a4a',
                              relief='flat', font=('Microsoft YaHei', 11, 'bold'), cursor='hand2', takefocus=0)
    UI['end_btn'].pack(fill='x', pady=(2, 1))
    UI['ai_btn'] = mk_slide_btn(inner, 'AI 一键托管（自动征兵+移动+占领）', ai_auto_toggle, size=9, height=23, bg='#2e6b5a', fg='#eafff6', padx=4, bold=True, disabled_fg='#6f8f86')
    UI['ai_btn'].pack(fill='x', pady=(0, 2))

    srow = tk.Frame(inner, bg='#121a25')
    srow.pack(fill='x', pady=(0, 3))
    UI['save_btn'] = mk_btn(srow, '存 档', save_game_btn, size=8, pady=2)
    UI['save_btn'].pack(side='left', fill='x', expand=True, padx=(0, 2))
    UI['load_btn'] = mk_btn(srow, '读 档', load_game_btn, size=8, pady=2)
    UI['load_btn'].pack(side='left', fill='x', expand=True, padx=(0, 2))
    UI['menu_btn'] = mk_btn(srow, '主界面', show_main_menu, size=8, pady=2)
    UI['menu_btn'].pack(side='left', fill='x', expand=True, padx=(2, 0))
    urow = tk.Frame(inner, bg='#121a25')
    urow.pack(fill='x', pady=(0, 2))
    UI['diplo_btn'] = mk_btn(urow, '外 交', open_diplo_modal, size=7, padx=2, pady=2)
    UI['diplo_btn'].pack(side='left', fill='x', expand=True, padx=(0, 1))
    UI['tax_btn'] = mk_btn(urow, '税率:正常', cycle_tax, size=7, padx=2, pady=2)
    UI['tax_btn'].pack(side='left', fill='x', expand=True, padx=(1, 1))
    UI['music_btn'] = mk_btn(urow, '音乐:关', toggle_music, size=7, padx=2, pady=2)
    UI['music_btn'].pack(side='left', fill='x', expand=True, padx=(1, 1))
    UI['report_btn'] = mk_btn(urow, '战 报', show_turn_report, size=7, padx=2, pady=2)
    UI['report_btn'].pack(side='left', fill='x', expand=True, padx=(1, 0))

    UI['gen'] = SlideText(inner, text='', bg='#1b2735', fg='#9fb0c4', font=('Microsoft YaHei', 8), height=17, padx=6)
    UI['gen'].pack(fill='x', pady=(0, 3))

    hdr = tk.Frame(inner, bg='#121a25')
    hdr.pack(fill='x')
    tk.Label(hdr, text='军 团', bg='#121a25', fg='#c9b98a', font=F_SB).pack(side='left')
    UI['legion_cnt'] = tk.Label(hdr, text='1/5', bg='#121a25', fg='#7f93aa', font=('Microsoft YaHei', 8))
    UI['legion_cnt'].pack(side='left', padx=6)
    UI['new_legion_btn'] = mk_btn(hdr, '组建军团 120金', new_legion, size=7, padx=4, pady=0)
    UI['new_legion_btn'].pack(side='right')
    UI['legion_frame'] = tk.Frame(inner, bg='#121a25')
    UI['legion_frame'].pack(fill='x', pady=(2, 1))
    sqrow = tk.Frame(inner, bg='#121a25')
    sqrow.pack(fill='x', pady=(0, 2))
    UI['dismiss10_btn'] = mk_btn(sqrow, '遣10', functools.partial(dismiss_soldiers, 10), size=7, padx=3, pady=0)
    UI['dismiss10_btn'].pack(side='right', padx=(2, 0))
    UI['dismiss_btn'] = mk_btn(sqrow, '遣队', functools.partial(dismiss_soldiers, 0), size=7, padx=3, pady=0)
    UI['dismiss_btn'].pack(side='right', padx=(1, 0))
    UI['squads_lbl'] = SlideText(sqrow, text='', bg='#121a25', fg='#9fc3f0', font=('Microsoft YaHei', 8), height=16, padx=2)
    UI['squads_lbl'].pack(side='left', fill='x', expand=True)

    UI['rec_btns'] = {}
    nrow = tk.Frame(inner, bg='#121a25')
    nrow.pack(fill='x', pady=(0, 3))
    UI['navy_btn'] = mk_slide_btn(nrow, '水师80金', toggle_navy, size=7, height=21, bg='#1f4e63', fg='#d8f2ff', padx=3, bold=True, disabled_fg='#5f7f8c')
    UI['navy_btn'].pack(side='left', fill='x', expand=True, padx=(0, 2))
    UI['rec_btns']['boat'] = mk_btn(nrow, '炮艇130', functools.partial(recruit, 'boat'), size=7, padx=2, pady=2)
    UI['rec_btns']['boat'].pack(side='left', fill='x', expand=True, padx=(1, 0))
    UI['rec_btns']['warship'] = mk_btn(nrow, '铁甲舰220', functools.partial(recruit, 'warship'), size=7, padx=2, pady=2)
    UI['rec_btns']['warship'].pack(side='left', fill='x', expand=True, padx=(2, 0))

    hdr2 = tk.Frame(inner, bg='#121a25')
    hdr2.pack(fill='x')
    tk.Label(hdr2, text='征 兵', bg='#121a25', fg='#c9b98a', font=F_SB).pack(side='left')
    SlideText(hdr2, text='当前军团 · 驻己城 · 上限10队', bg='#121a25', fg='#7f93aa', font=('Microsoft YaHei', 8), height=15, padx=1, align='right').pack(side='left', fill='x', expand=True)
    rec = tk.Frame(inner, bg='#121a25')
    rec.pack(fill='x', pady=(2, 3))
    for i, t in enumerate(TYPE_ORDER):
        T = TYPES[t]
        btn = mk_btn(rec, '%s  %d金%d兵' % (T['name'], T['gold'], T['mp']), functools.partial(recruit, t), size=8, pady=2)
        btn.grid(row=i // 2, column=i % 2, sticky='we', padx=2, pady=1)
        UI['rec_btns'][t] = btn
    rec.grid_columnconfigure(0, weight=1)
    rec.grid_columnconfigure(1, weight=1)

    hdr3 = tk.Frame(inner, bg='#121a25')
    hdr3.pack(fill='x')
    tk.Label(hdr3, text='城 池', bg='#121a25', fg='#c9b98a', font=F_SB).pack(side='left')
    SlideText(hdr3, text='点击地图城池查看 · 修墙/扩市/兵营/靶场/堡垒', bg='#121a25', fg='#7f93aa', font=('Microsoft YaHei', 8), height=15, padx=1, align='right').pack(side='left', fill='x', expand=True)
    UI['city_box'] = tk.Frame(inner, bg='#1b2735', padx=6, pady=3)
    UI['city_box'].pack(fill='x', pady=(2, 3))
    UI['city_info'] = SlideBlock(UI['city_box'], bg='#1b2735', fg='#dfe8f2', font=('Microsoft YaHei', 8), height=15, padx=0, lines=3)
    UI['city_info'].pack(fill='x')
    uprow = tk.Frame(UI['city_box'], bg='#1b2735')
    uprow.pack(fill='x', pady=(1, 0))
    for _k, _t in (('wall', '修墙'), ('market', '扩市'), ('barracks', '兵营'), ('range', '靶场')):
        UI['up_' + _k] = mk_slide_btn(uprow, _t, (lambda k=_k: upgrade_city(G['info_city'], k)), size=7, height=20, padx=2)
        UI['up_' + _k].pack(side='left', fill='x', expand=True, padx=1)
    uprow2 = tk.Frame(UI['city_box'], bg='#1b2735')
    uprow2.pack(fill='x', pady=(1, 0))
    for _k, _t in (('bunker', '堡垒'), ('hospital', '医院'), ('armory', '军械'), ('depot', '粮仓')):
        UI['up_' + _k] = mk_slide_btn(uprow2, _t, (lambda k=_k: upgrade_city(G['info_city'], k)), size=7, height=20, padx=2)
        UI['up_' + _k].pack(side='left', fill='x', expand=True, padx=1)
    uprow3 = tk.Frame(UI['city_box'], bg='#1b2735')
    uprow3.pack(fill='x', pady=(1, 0))
    UI['up_gar'] = mk_slide_btn(uprow3, '补守军', lambda: resupply_city_btn(G['info_city']), size=7, height=20, padx=3)
    UI['up_gar'].pack(side='left', fill='x', expand=True, padx=(0, 1))
    UI['up_dev'] = mk_slide_btn(uprow3, '开发', lambda: upgrade_dev(G['info_city']), size=7, height=20, padx=3)
    UI['up_dev'].pack(side='left', fill='x', expand=True, padx=(1, 0))

    UI['pols'] = SlideText(inner, text='国策：尚未颁布', bg='#121a25', fg='#ffe2a0', font=('Microsoft YaHei', 8), height=16, padx=1)
    UI['pols'].pack(fill='x', pady=(0, 2))

    UI['log'] = SlideText(inner, text='', bg='#121a25', fg='#a9b6c4', font=('Microsoft YaHei', 8), height=16, padx=1)
    UI['log'].pack(fill='x')

    bf = tk.Frame(root, bg='#0c120c')
    bf.grid(row=0, column=0, sticky='nsew')
    UI['battle_frame'] = bf
    bc = tk.Canvas(bf, width=1200, height=680, bg='#32522f', highlightthickness=0, cursor='crosshair')
    bc.pack(expand=True, pady=16)
    UI['battle_canvas'] = bc

    bar = {}
    bar_frame = tk.Frame(bc, bg='#0a1016', highlightbackground='#ffe2a0', highlightthickness=1)
    bar_frame.place(relx=0.5, y=8, anchor='n')
    UI['bar_frame'] = bar_frame
    UI['bar'] = bar
    bar_r1 = tk.Frame(bar_frame, bg='#0a1016')
    bar_r1.pack()
    bar_r2 = tk.Frame(bar_frame, bg='#0a1016')
    bar_r2.pack()
    bar['pause'] = mk_btn(bar_r1, '开战 (空格)', toggle_pause, size=9, padx=10, pady=3)
    bar['pause'].pack(side='left', padx=4, pady=3)
    bar['speed'] = mk_btn(bar_r1, '速度 ×1', on_speed_btn, size=9, padx=10, pady=3)
    bar['speed'].pack(side='left', padx=4, pady=3)
    bar['drum'] = mk_btn(bar_r1, '击鼓激励 ×3', use_drum, size=9, padx=10, pady=3)
    bar['drum'].pack(side='left', padx=4, pady=3)
    bar['smoke'] = mk_btn(bar_r1, '烟幕 ×3', start_smoke_aim, size=9, padx=10, pady=3)
    bar['smoke'].pack(side='left', padx=4, pady=3)
    bar['skill'] = mk_btn(bar_r1, '主将技', use_general_skill, size=9, padx=10, pady=3)
    bar['skill'].pack(side='left', padx=4, pady=3)
    bar['stance'] = mk_btn(bar_r2, '战术：自由', cycle_battle_stance, size=9, padx=10, pady=3)
    bar['stance'].pack(side='left', padx=4, pady=3)
    bar['retreat'] = mk_btn(bar_r2, '撤退', battle_retreat, size=9, padx=10, pady=3)
    bar['retreat'].pack(side='left', padx=4, pady=3)
    bar['focus'] = mk_btn(bar_r2, '一键集火 (F)', use_auto_target, size=9, padx=10, pady=3)
    bar['focus'].pack(side='left', padx=4, pady=3)
    bar['auto'] = mk_btn(bar_r2, 'AI 托管：关 (B)', toggle_battle_auto, size=9, padx=10, pady=3)
    bar['auto'].pack(side='left', padx=4, pady=3)
    bar['snd'] = mk_btn(bar_r2, '声音：开 (M)', toggle_sound, size=9, padx=10, pady=3)
    bar['snd'].pack(side='left', padx=4, pady=3)
    bar['info'] = SlideText(bar_frame, text='', bg='#0a1016', fg='#b9c6d6', font=F_S, height=18, padx=6, align='center', width=760)
    bar['info'].pack(pady=(0, 3))

    hint = SlideText(bc, text='左键 选择/框选 · 右键 移动/进攻 · F 一键集火 · B AI托管 · C 冲锋 · G 固守 · X 匍匐 · Q 击鼓 · T 烟幕 · E 主将技 · 空格 暂停 · 1-9 选队',
                     bg='#0a100c', fg='#cfd8c8', font=F_S, height=22, padx=12, align='center', width=820)
    hint.place(relx=0.5, y=664, anchor='s')
    UI['hint'] = hint

    build_modal()
    build_menu()
    show_view('map')
    root.bind('<Key>', on_key)
    root.bind('<Escape>', on_esc)
    _upd_start_poll()


def on_speed_btn():
    b = G['battle']
    if not b:
        return
    b['speed'] = 2 if b['speed'] == 1 else 1


def show_view(v):
    if v == 'menu':
        UI['map_frame'].grid_remove()
        UI['battle_frame'].grid_remove()
        UI['menu_frame'].grid()
    elif v == 'map':
        UI['menu_frame'].grid_remove()
        UI['battle_frame'].grid_remove()
        UI['map_frame'].grid()
    else:
        UI['menu_frame'].grid_remove()
        UI['map_frame'].grid_remove()
        UI['battle_frame'].grid()


def refresh_ui():
    if UI.get('map_canvas') is None or G['phase'] != 'map':
        return
    map_mark_dirty()
    UI['gold'].config(text='金 %d' % G['gold'])
    UI['mp'].config(text='兵源 %d' % G['mp'])
    UI['turn_l'].config(text='回合 %d' % G['turn'])
    UI['city'].config(text='城池 %d/%d · 敌 %d' % (count_owner('P'), len(CITIES), ai_cities()))
    g = GENERALS[G['general']]
    UI['gen'].config(text='主将：%s·%s ｜ 技「%s」%s（冷却%d秒）' % (g['name'], g['title'], g['skName'], g['skDesc'], g['cd']))
    armies = G['player']['armies']
    leg = cur_army()
    lf = UI['legion_frame']
    for w in lf.winfo_children():
        w.destroy()
    for i, L in enumerate(armies):
        sel = (i == G['sel_legion'])
        loc = G['cities'][L['city']]['name'] if L['city'] >= 0 else '—'
        ppl = sum(s['n'] for s in L['squads'])
        mv = (' 已动' if L['moved'] else '') + (' ⚓水师' if L.get('navy') else '')
        btn = mk_slide_btn(lf, '%d. %s 驻%s %d队/%d人%s' % (i + 1, L['name'], loc, len(L['squads']), ppl, mv),
                           functools.partial(select_legion, i), size=8, height=20, padx=6, align='left',
                           bg=('#2e4763' if sel else '#1b2735'), fg=('#ffe2a0' if sel else '#dfe8f2'))
        btn.pack(fill='x', pady=1)
    UI['legion_cnt'].config(text='%d/5' % len(armies))
    UI['new_legion_btn'].config(state=('normal' if (len(armies) < 5 and G['gold'] >= 120 and not G['over']) else 'disabled'))
    if leg and leg['squads']:
        parts = []
        for sq in leg['squads']:
            parts.append('%s%d' % (TYPES[sq['type']]['short'], sq['n']))
        tot = sum(s['n'] for s in leg['squads'])
        UI['squads_lbl'].config(text='%s兵力(%d/200人)：%s' % (leg['name'], tot, ' '.join(parts)))
    else:
        UI['squads_lbl'].config(text='（当前军团无兵，可征兵）' if leg else '')
    if UI.get('dismiss_btn') is not None:
        _can_d = bool(leg and leg.get('squads') and G['phase'] == 'map' and not G['over'])
        UI['dismiss_btn'].config(state=('normal' if _can_d else 'disabled'))
        UI['dismiss10_btn'].config(state=('normal' if _can_d else 'disabled'))
    lc = G['cities'][leg['city']] if (leg and leg['city'] >= 0) else None
    can = lc is not None and lc['owner'] == 'P'
    navy_on = bool(leg and leg.get('navy'))
    _lg_ok = bool(can and leg and len(leg['squads']) < 10 and legion_people(leg) < LEGION_CAP and not G['over'])
    for t in TYPE_ORDER:
        T = TYPES[t]
        UI['rec_btns'][t].config(state=('normal' if (_lg_ok and not navy_on and G['gold'] >= T['gold'] and G['mp'] >= T['mp']) else 'disabled'))
    BT = TYPES['boat']
    boat_ok = (_lg_ok and navy_on and G['gold'] >= BT['gold'] and G['mp'] >= BT['mp'])
    UI['rec_btns']['boat'].config(state=('normal' if boat_ok else 'disabled'))
    BW_ = TYPES['warship']
    war_ok = (_lg_ok and navy_on and G['gold'] >= BW_['gold'] and G['mp'] >= BW_['mp'])
    UI['rec_btns']['warship'].config(state=('normal' if war_ok else 'disabled'))
    if navy_on:
        UI['navy_btn'].config(text='⚓ 水师军团（点击解散）', state=('disabled' if G['over'] else 'normal'))
    else:
        navy_ok = bool(can and lc.get('port') and G['gold'] >= NAVY_COST and len(armies) < 5 and not G['over'])
        UI['navy_btn'].config(text=('组建水师军团 %d金（海港）' % NAVY_COST if (lc and lc.get('port')) else '组建水师军团（需驻海港）'),
                              state=('normal' if navy_ok else 'disabled'))
    UI['end_btn'].config(state=('disabled' if G['over'] else 'normal'))
    UI['ai_btn'].config(state=('disabled' if G['over'] else 'normal'), text=('AI 一键托管：开（自动移动+占领）' if G.get('auto_map') else 'AI 一键托管（自动征兵+移动+占领）'), bg=('#3f8f78' if G.get('auto_map') else '#2e6b5a'))
    # 城池信息（点击地图任意城池查看，可在此升级）
    ic = G['info_city']
    if ic < 0 or ic >= len(G['cities']):
        ic = G['info_city'] if 0 <= G.get('info_city', -1) < len(G['cities']) else G['caps']['P']
        G['info_city'] = ic
    c = G['cities'][ic]
    u = G['up'][ic]
    own = FACTIONS[c['owner']]['name'] if c['owner'] != 'P' else '我方'
    hid = ai_armies_at(ic)
    en_here = (' · ' + FACTIONS[hid[0]]['name'] + '军团驻此') if hid else ''
    leg_here = sum(1 for L in armies if L['city'] == ic and L['squads'])
    ln = (' · 我军团%d支' % leg_here) if leg_here else ''
    extra = (' · ' + ISLAND_NAMES[c['island']] + '孤岛') if c.get('island', -1) >= 0 else ''
    if c.get('port'):
        extra += ' · 海港'
    ev = event_at(ic)
    if ev is not None and ev.get('kind') in EVENT_KINDS:
        extra += ' · 事件:' + EVENT_KINDS[ev['kind']]['name']
    _comp = {}
    for _q in c['garrison']:
        _comp[_q['type']] = _comp.get(_q['type'], 0) + int(_q['n'])
    _comp_txt = ' '.join('%s%d' % (TYPES[_t]['short'], _n) for _t, _n in _comp.items()) or '无'
    _adj_p = sum(1 for _v in ADJ[ic] if G['cities'][_v]['owner'] == 'P')
    _adj_t = len(ADJ[ic])
    _sup = '补给良好(相邻己方%d/%d)' % (_adj_p, _adj_t) if _adj_p >= 2 else ('补给一般(相邻己方%d/%d)' % (_adj_p, _adj_t) if _adj_p == 1 else '孤城(相邻己方0/%d)' % _adj_t)
    UI['city_info'].config(text='%s（%s%s） 产%d金 · %s\n守军%d队(%d/%d人)：%s\n墙Lv%d 市Lv%d 兵Lv%d 靶Lv%d 堡Lv%d 医Lv%d 械Lv%d 粮Lv%d 开Lv%d%s%s' % (
        c['name'], own, extra, city_gold(c), _sup, len(c['garrison']), gar_people(c), GAR_CAP, _comp_txt,
        u.get('wall', 0), u.get('market', 0), u.get('barracks', 0), u.get('range', 0), u.get('bunker', 0),
        u.get('hospital', 0), u.get('armory', 0), u.get('depot', 0), u.get('dev', 0), en_here, ln))
    wc = wall_cost(u['wall'])
    mc2 = market_cost(u['market'])
    can_up = c['owner'] == 'P' and not G['over']
    _dlv = u.get('dev', 0)
    _dcost = 80 + _dlv * 70
    UI['up_dev'].config(text=('开发Lv3满' if _dlv >= 3 else '开发Lv%d→%d %d金' % (_dlv, _dlv + 1, _dcost)),
                        state=('normal' if (can_up and _dlv < 3 and G['gold'] >= _dcost) else 'disabled'))
    UI['up_wall'].config(text=('墙%d已满' % u['wall'] if u['wall'] >= 2 else '墙%d→%d %d金' % (u['wall'], u['wall'] + 1, wc)),
                         state=('normal' if (can_up and u['wall'] < 2 and G['gold'] >= wc) else 'disabled'))
    UI['up_market'].config(text=('市%d已满' % u['market'] if u['market'] >= 2 else '市%d→%d %d金' % (u['market'], u['market'] + 1, mc2)),
                           state=('normal' if (can_up and u['market'] < 2 and G['gold'] >= mc2) else 'disabled'))
    gg, gm = gar_need_cost(c)
    _gmiss = gar_missing(c)
    if c['owner'] != 'P':
        UI['up_gar'].config(text='守军 %d/%d人' % (gar_people(c), GAR_CAP), state='disabled')
    elif not _gmiss:
        UI['up_gar'].config(text='守军已满编 %d/%d人' % (gar_people(c), GAR_CAP), state='disabled')
    else:
        UI['up_gar'].config(text='补守%d金%d兵(+%d)' % (gg, gm, sum(_gmiss.values())),
                            state=('normal' if (can_up and G['gold'] >= gg and G['mp'] >= gm) else 'disabled'))
    for _key, _lbl, _short in (('barracks', '兵营', '兵'), ('range', '靶场', '靶'), ('bunker', '堡垒', '堡'), ('hospital', '医院', '医'), ('armory', '军械', '械'), ('depot', '粮仓', '粮')):
        _lv = u.get(_key, 0)
        _cost = up_cost(_key, _lv)
        UI['up_' + _key].config(text=('%s%d满' % (_short, _lv) if _lv >= 2 else '%s%d→%d %d金' % (_short, _lv, _lv + 1, _cost)),
                                state=('normal' if (can_up and _lv < 2 and G['gold'] >= _cost) else 'disabled'))
    if G['policies']:
        names = [next((p['name'] for p in POLICIES if p['id'] == pid), pid) for pid in G['policies']]
        UI['pols'].config(text='国策：' + ' · '.join(names))
    else:
        UI['pols'].config(text='国策：尚未颁布（每5回合可颁一项）')
    if UI.get('tax_btn') is not None:
        UI['tax_btn'].config(text='税率:' + TAX_CFG.get(G.get('tax', 'normal'), TAX_CFG['normal'])['name'])
    if UI.get('music_btn') is not None:
        UI['music_btn'].config(text='音乐:' + ('开' if SND.get('music') else '关'))
    UI['log'].config(text=(G['log'][-1] if G['log'] else ''))


def ai_auto_toggle():
    if G['phase'] != 'map' or G['over']:
        return
    G['auto_seq'] = G.get('auto_seq', 0) + 1
    G['auto_map'] = not G.get('auto_map', False)
    if G['auto_map']:
        add_log('AI 一键托管：开启（自动征兵/移动/攻城占地/结束回合）。')
    else:
        G['auto_battle'] = False
        if G.get('battle'):
            G['battle']['pauto'] = False
        add_log('AI 一键托管：已关闭。')
    refresh_ui()
    if G['auto_map']:
        ai_auto_turn(True, G['auto_seq'])


def ai_auto_resume():
    if G.get('auto_map') and G['phase'] == 'map' and not G['over']:
        try:
            G['auto_seq'] = G.get('auto_seq', 0) + 1
            _seq = G['auto_seq']
            UI['root'].after(200, lambda: ai_auto_turn(True, _seq))
        except Exception:
            pass


def _auto_targets(L, my_pow):
    start = L['city']
    own_path = {start: [start]}
    queue = [start]
    head = 0
    best = None
    best_sc = 1e18
    while head < len(queue):
        cur = queue[head]
        head += 1
        path = own_path[cur]
        if len(path) >= 10:
            continue
        for v in ADJ[cur]:
            if not can_cross(cur, v, L):
                continue
            t = G['cities'][v]
            if t['owner'] == 'P':
                if v not in own_path:
                    own_path[v] = path + [v]
                    queue.append(v)
                continue
            gpow = sum(q['n'] for q in t['garrison'])
            for fid in ai_armies_at(v):
                gpow += sum(q['n'] for q in G['factions'][fid]['army']['squads'])
            if gpow < my_pow * 0.80:
                _val = float(t.get('yield', 0) or 0) * 12.0 + (40.0 if t.get('capital') else 0.0) + (20.0 if t.get('port') else 0.0)
                sc = len(path) * 92.0 + gpow * 0.12 - _val
                if sc < best_sc:
                    best_sc = sc
                    best = path + [v]
    return best


def _auto_march_step(L):
    start = L['city']
    own_path = {start: [start]}
    queue = [start]
    head = 0
    frontier = None
    bd = 99
    while head < len(queue):
        cur = queue[head]
        head += 1
        path = own_path[cur]
        if len(path) >= 10:
            continue
        for v in ADJ[cur]:
            if not can_cross(cur, v, L):
                continue
            t = G['cities'][v]
            if t['owner'] == 'P':
                if v not in own_path:
                    own_path[v] = path + [v]
                    queue.append(v)
            elif len(path) < bd:
                bd = len(path)
                frontier = path
    if frontier and len(frontier) >= 2:
        return frontier[1]
    return None


def ai_auto_turn(sched=False, seq=None):
    if sched and (not G.get('auto_map') or (seq is not None and seq != G.get('auto_seq', 0))):
        return
    if G['phase'] != 'map' or G['over']:
        return
    acts = 0
    if G.get('events'):
        for _ev in list(G['events']):
            if _ev in G['events']:
                trigger_event(_ev)
                acts += 1
    for L in G['player']['armies']:
        if L['moved'] or L['city'] < 0:
            continue
        c = G['cities'][L['city']]
        if c['owner'] != 'P':
            continue
        while G['gold'] >= 60 and G['mp'] >= 20 and len(L['squads']) < 10 and legion_people(L) < LEGION_CAP:
            pick = None
            if L.get('navy'):
                for tt in ('boat', 'warship'):
                    if G['gold'] >= TYPES[tt]['gold'] and G['mp'] >= TYPES[tt]['mp']:
                        pick = tt
                        break
                if pick is None:
                    break
                _nsq = make_squad(pick)
                _curp = legion_people(L)
                if _curp + _nsq['n'] > LEGION_CAP:
                    _nsq['n'] = LEGION_CAP - _curp
                    _nsq['max'] = _nsq['n']
                if _nsq['n'] <= 0:
                    break
                G['gold'] -= TYPES[pick]['gold']
                G['mp'] -= TYPES[pick]['mp']
                L['squads'].append(_nsq)
                acts += 1
                continue
            _pool = ('rifle', 'smg', 'rifle', 'mg', 'dao')
            if G['gold'] >= 260 and G['mp'] >= 80:
                _pool = ('rifle', 'smg', 'rocket', 'mortar', 'mg', 'sniper', 'dao', 'rifle')
            _st = len(L['squads']) % len(_pool)
            for _k in range(len(_pool)):
                tt = _pool[(_st + _k) % len(_pool)]
                if G['gold'] >= TYPES[tt]['gold'] and G['mp'] >= TYPES[tt]['mp']:
                    pick = tt
                    break
            if pick is None:
                break
            _nsq = make_squad(pick)
            _curp = legion_people(L)
            if _curp + _nsq['n'] > LEGION_CAP:
                _nsq['n'] = LEGION_CAP - _curp
                _nsq['max'] = _nsq['n']
            if _nsq['n'] <= 0:
                break
            G['gold'] -= TYPES[pick]['gold']
            G['mp'] -= TYPES[pick]['mp']
            L['squads'].append(_nsq)
            acts += 1
        my_pow = sum(q['n'] for q in L['squads'])
        if my_pow <= 0:
            continue
        path = _auto_targets(L, my_pow)
        nxt = None
        if path is not None and len(path) >= 2:
            nxt = path[1]
        else:
            nxt = _auto_march_step(L)
        if nxt is not None and nxt != L['city']:
            move_player_army(nxt, L)
            acts += 1
            if G['phase'] == 'battle':
                enable_battle_auto(True)
                add_log('AI 一键：遭遇战斗，已开启战斗托管自动指挥。')
                return
        L['moved'] = True
    pc = [c for c in G['cities'] if c['owner'] == 'P']
    pc.sort(key=lambda c: 0 if any(G['cities'][v]['owner'] != 'P' for v in ADJ[c['id']]) else 1)
    for c in pc:
        if G['gold'] < 60 or G['mp'] < 8:
            break
        if not gar_missing(c):
            continue
        n = gar_resupply(c, free=False)
        if n > 0:
            acts += 1
    # AI 管理内政：优先前线城池，顺序加固城墙/兵营/医院/军械/堡垒/靶场/市集/粮仓
    _up_n = 0
    _kinds = ('wall', 'barracks', 'hospital', 'armory', 'bunker', 'range', 'market', 'depot')
    for c in pc:
        if _up_n >= 3 or G['gold'] < 120:
            break
        u = G['up'][c['id']]
        for kind in _kinds:
            lv = int(u.get(kind, 0))
            if lv >= 2:
                continue
            cost = up_cost(kind, lv)
            if G['gold'] - cost < 100:
                continue
            before = G['gold']
            upgrade_city(c['id'], kind)
            if G['gold'] < before:
                acts += 1
                _up_n += 1
            break
    # AI 管理开发：剩余预算优先投向产出收益稳定的城市开发
    for c in pc:
        if _up_n >= 4 or G['gold'] < 160:
            break
        _dv = int(G['up'][c['id']].get('dev', 0) or 0)
        if _dv >= 3:
            continue
        _dc = 80 + _dv * 70
        if G['gold'] - _dc < 100:
            continue
        _bg = G['gold']
        upgrade_dev(c['id'])
        if G['gold'] < _bg:
            acts += 1
            _up_n += 1
    # AI 管理水师：有海港且隔海有敌城时自动组建水师军团（空编水师可重建）
    _navy_active = [L for L in G['player']['armies'] if L.get('navy') and any(q.get('n', 0) > 0 for q in L.get('squads', [])) and L.get('city') >= 0 and G['cities'][L['city']]['owner'] == 'P']
    _navy_dead = next((L for L in G['player']['armies'] if L.get('navy') and not any(q.get('n', 0) > 0 for q in L.get('squads', []))), None)
    if (not _navy_active) and G['gold'] >= NAVY_COST + 120 and (len(G['player']['armies']) < 5 or _navy_dead is not None):
        for c in pc:
            if not c.get('port'):
                continue
            if not any(is_sea_edge(c['id'], v) and G['cities'][v]['owner'] != 'P' for v in ADJ[c['id']]):
                continue
            G['gold'] -= NAVY_COST
            if _navy_dead is not None:
                _L = _navy_dead
                _L['city'] = c['id']
                _L['squads'] = []
                _L['moved'] = False
                _L['navy'] = True
            else:
                G['legion_seq'] += 1
                _nn = sum(1 for L in G['player']['armies'] if L.get('navy'))
                _nm = ['水师第一军', '水师第二军', '水师第三军', '水师第四军']
                _L = {'id': G['legion_seq'], 'name': _nm[min(3, _nn)], 'city': c['id'], 'squads': [], 'moved': False, 'navy': True}
                G['player']['armies'].append(_L)
            for _tt in ('boat', 'boat', 'warship'):
                if G['gold'] >= TYPES[_tt]['gold'] and G['mp'] >= TYPES[_tt]['mp']:
                    G['gold'] -= TYPES[_tt]['gold']
                    G['mp'] -= TYPES[_tt]['mp']
                    _L['squads'].append(make_squad(_tt))
            acts += 1
            add_log('AI 一键：在' + c['name'] + '组建水师军团并征募舰艇。')
            break
    add_log('AI 一键：自动完成 %d 项行动。' % acts if acts else 'AI 一键：本回合行动完毕，结束回合。')
    refresh_ui()
    if sched and G.get('auto_map') and G['phase'] == 'map' and not G['over']:
        end_turn()
        if G['phase'] == 'battle':
            enable_battle_auto(True)
            return
        ai_auto_resume()


# ================= 事件处理 =================
def map_world_xy(px, py):
    cv = UI.get('map_canvas')
    z = MAP_ZOOM['z']
    if cv is None:
        return px, py
    return cv.canvasx(px) / z, cv.canvasy(py) / z


def map_view_to(cx, cy):
    cv = UI.get('map_canvas')
    if cv is None:
        return
    z = MAP_ZOOM['z']
    cx = clamp(cx, 0, max(0, MW * z - VW))
    cy = clamp(cy, 0, max(0, MH * z - VH))
    cv.xview_moveto(cx / float(MW * z))
    cv.yview_moveto(cy / float(MH * z))


def map_pan_by(dx, dy):
    cv = UI.get('map_canvas')
    if cv is None:
        return
    map_view_to(cv.canvasx(0) - dx, cv.canvasy(0) - dy)


def map_set_zoom(nz, ax=None, ay=None):
    cv = UI.get('map_canvas')
    old = MAP_ZOOM['z']
    nz = clamp(nz, MAP_ZOOM['lo'], MAP_ZOOM['hi'])
    if cv is None or abs(nz - old) < 1e-6:
        return
    if ax is None:
        ax, ay = VW / 2.0, VH / 2.0
    wx = cv.canvasx(ax) / old
    wy = cv.canvasy(ay) / old
    MAP_ZOOM['z'] = nz
    cv.configure(scrollregion=(0, 0, MW * nz, MH * nz))
    cx = clamp(wx * nz - ax, 0, max(0, MW * nz - VW))
    cy = clamp(wy * nz - ay, 0, max(0, MH * nz - VH))
    cv.xview_moveto(cx / float(MW * nz))
    cv.yview_moveto(cy / float(MH * nz))
    map_mark_dirty()
    draw_map()


def map_zoom_step(f, ax=None, ay=None):
    map_set_zoom(MAP_ZOOM['z'] * f, ax, ay)


def map_fit():
    cv = UI.get('map_canvas')
    MAP_ZOOM['z'] = MAP_ZOOM['lo']
    if cv is not None:
        cv.configure(scrollregion=(0, 0, MW * MAP_ZOOM['lo'], MH * MAP_ZOOM['lo']))
        cv.xview_moveto(0)
        cv.yview_moveto(0)
    map_mark_dirty()
    draw_map()


def on_map_wheel(e):
    delta = getattr(e, 'delta', 0)
    num = getattr(e, 'num', 0)
    if num == 4:
        delta = 120
    elif num == 5:
        delta = -120
    if not delta:
        return
    f = 1.15 ** (clamp(delta, -360, 360) / 120.0)
    map_zoom_step(f, getattr(e, 'x', None), getattr(e, 'y', None))


def on_wheel_global(e):
    if G['phase'] != 'map' or G['over']:
        return
    cv = UI.get('map_canvas')
    if cv is None:
        return
    delta = getattr(e, 'delta', 0)
    num = getattr(e, 'num', 0)
    if num == 4:
        delta = 120
    elif num == 5:
        delta = -120
    if not delta:
        return
    xr = getattr(e, 'x_root', 0)
    yr = getattr(e, 'y_root', 0)
    try:
        w = UI['root'].winfo_containing(xr, yr)
    except Exception:
        w = None
    if w is not cv:
        return
    ax = xr - cv.winfo_rootx()
    ay = yr - cv.winfo_rooty()
    if ax < 0 or ay < 0 or ax > cv.winfo_width() or ay > cv.winfo_height():
        return
    f = 1.15 ** (clamp(delta, -360, 360) / 120.0)
    map_zoom_step(f, ax, ay)


def map_center_on(cid):
    z = MAP_ZOOM['z']
    if cid is None or cid < 0 or cid >= len(G['cities']):
        return
    c = G['cities'][cid]
    map_view_to(c['x'] * z - VW / 2.0, c['y'] * z - VH / 2.0)


def on_map_down(e):
    cv = UI.get('map_canvas')
    UI['map_drag'] = {'x': e.x, 'y': e.y, 'sx': e.x, 'sy': e.y, 'moved': False, 'num': e.num}
    if cv is not None and e.num != 1:
        cv.config(cursor='fleur')


def on_map_motion(e):
    d = UI.get('map_drag')
    if not d:
        return
    if (not d['moved']) and (abs(e.x - d['sx']) + abs(e.y - d['sy']) < 5):
        return
    d['moved'] = True
    map_pan_by(e.x - d['x'], e.y - d['y'])
    d['x'] = e.x
    d['y'] = e.y


def on_map_up(e):
    d = UI.get('map_drag')
    UI['map_drag'] = None
    cv = UI.get('map_canvas')
    if cv is not None:
        cv.config(cursor='hand2')
    if (not d) or d['moved'] or e.num != 1:
        return
    if G['phase'] != 'map' or G['over']:
        return
    wx, wy = map_world_xy(e.x, e.y)
    on_map_click(wx, wy)


def on_map_click_ev(e):
    if G['phase'] != 'map' or G['over']:
        return
    wx, wy = map_world_xy(e.x, e.y)
    on_map_click(wx, wy)


def on_battle_down(e):
    b = G['battle']
    if (not b) or b['over']:
        return
    if e.num == 1:
        if b['aimMode']:
            mode = b['aimMode']
            b['aimMode'] = None
            if mode == 'smoke' and b['smokeLeft'] > 0:
                b['smokeLeft'] -= 1
                spawn_smoke(b, e.x, e.y)
                b['fx'].append({'type': 'text', 'txt': '烟幕弹！', 'x': e.x, 'y': e.y - 20, 't': 0.0, 'dur': 1.0})
            elif mode == 'barrage':
                b['skillCd'] = b['skillMax']
                spawn_barrage(b, e.x, e.y, 'P', 42.0)
            return
        hit = pick_squad(b, e.x, e.y, 'P')
        if hit:
            if e.state & 0x0001:
                if hit['id'] in b['sel']:
                    b['sel'].discard(hit['id'])
                else:
                    b['sel'].add(hit['id'])
            else:
                b['sel'].clear()
                b['sel'].add(hit['id'])
            b['drag'] = None
        else:
            b['drag'] = {'x0': e.x, 'y0': e.y, 'x1': e.x, 'y1': e.y, 'shift': bool(e.state & 0x0001)}
    elif e.num == 3:
        if not b['sel']:
            return
        en = pick_squad(b, e.x, e.y, 'E')
        if en:
            for sid in list(b['sel']):
                s = find_squad(b, sid)
                if s and s['alive'] > 0 and s['state'] != 'rout':
                    s['order'] = {'type': 'attack', 'target': en['id']}
                    s['hold'] = False
                    s['prone'] = False
                    s['charge_ready'] = False
                    s['focus'] = en['id']
            b['fx'].append({'type': 'ring', 'x': en['x'], 'y': en['y'], 't': 0.0, 'dur': 0.45})
        else:
            order_move_sel(b, e.x, e.y, False)


def on_battle_motion(e):
    b = G['battle']
    if not b:
        return
    b['mouse'] = (e.x, e.y)
    if b['drag']:
        b['drag']['x1'] = e.x
        b['drag']['y1'] = e.y


def on_battle_up(e):
    b = G['battle']
    if (not b) or (not b['drag']):
        return
    if e.num != 1:
        return
    d = b['drag']
    b['drag'] = None
    x0 = min(d['x0'], d['x1'])
    x1 = max(d['x0'], d['x1'])
    y0 = min(d['y0'], d['y1'])
    y1 = max(d['y0'], d['y1'])
    if x1 - x0 < 8 and y1 - y0 < 8:
        if not d['shift']:
            b['sel'].clear()
        return
    if not d['shift']:
        b['sel'].clear()
    for s in b['squads']:
        if s['side'] != 'P' or s['alive'] <= 0 or s['state'] == 'rout' or s['gone']:
            continue
        if x0 <= s['x'] <= x1 and y0 <= s['y'] <= y1:
            b['sel'].add(s['id'])


def on_key(e):
    if e.keysym.lower() == 'm':
        toggle_sound()
        return 'break'
    if G['phase'] != 'battle' or not G['battle']:
        return
    b = G['battle']
    ks = e.keysym.lower()
    if ks == 'space':
        if not b['over']:
            toggle_pause()
        return 'break'
    if b['over']:
        return
    if ks == 'escape':
        b['aimMode'] = None
        b['sel'].clear()
        return
    if ks == 'c':
        charge_sel(b)
    elif ks == 'f':
        auto_target(b)
    elif ks == 'b':
        toggle_battle_auto()
    elif ks == 'g':
        hold_sel(b)
    elif ks == 'x':
        prone_sel(b)
    elif ks == 'q':
        use_drum()
    elif ks == 't':
        start_smoke_aim()
    elif ks == 'e':
        use_general_skill()
    elif len(ks) == 1 and '1' <= ks <= '9':
        ps = [s for s in b['squads'] if s['side'] == 'P']
        idx = int(ks) - 1
        if 0 <= idx < len(ps):
            s2 = ps[idx]
            if s2['alive'] > 0 and s2['state'] != 'rout':
                b['sel'].clear()
                b['sel'].add(s2['id'])


def on_esc(e):
    b = G['battle']
    if b and b['aimMode']:
        b['aimMode'] = None


def bind_global_wheel():
    UI['root'].bind_all('<MouseWheel>', on_wheel_global)
    UI['root'].bind_all('<Button-4>', on_wheel_global)
    UI['root'].bind_all('<Button-5>', on_wheel_global)


# ================= 塔防防线（PVZ式升阶） =================
TD_W, TD_H = 1240, 780
TD_FY0, TD_LH = 142, 122
TD_CARD_CD = {'mg': 1.5, 'mortar': 4.0, 'wall': 3.0, 'barracks': 5.0, 'watch': 4.0, 'hospital': 5.0, 'missile': 8.0,
              'flamer': 1.8, 'laser': 2.2, 'tesla': 2.2, 'sniper': 3.5, 'icetower': 2.2, 'cannon': 3.0,
              'minigun': 2.0, 'bunker': 2.5, 'minefield': 3.0, 'signal': 3.0, 'artillery': 4.5, 'drone': 3.2, 'trap': 5.0, 'onegun': 10.0,
              'depot': 4.0, 'oilfield': 5.0, 'factory': 5.0, 'exchange': 5.0, 'armory': 5.0, 'treasury': 6.0}
TD_GX0, TD_GW = 100, 120
TD_COLS, TD_ROWS = 9, 5
TD_MAXSTAR = 5
TD_WORLD_LEVELS = 25
TD_LEVELS = TD_WORLD_LEVELS
TD_WORLDS = 10
TD_WORLD_REWARD_LEVEL = 12
TD_WORLD_DEFS = [
    {'name': '黎明纪元', 'sub': '黄沙前哨', 'desc': '新兵初阵 · 在黄沙前哨站稳脚跟', 'hdr': '#16324a', 'hill': '#0f2233', 'lawn': ('#245a34', '#2d6a3c', '#28603a', '#317242'), 'reward': 'sniper'},
    {'name': '寒霜纪元', 'sub': '极地冰原', 'desc': '风雪冻土 · 敌军的铁蹄踏冰而来', 'hdr': '#17384a', 'hill': '#102635', 'lawn': ('#2b5b58', '#356b66', '#2f625e', '#3a7470'), 'reward': 'icetower'},
    {'name': '赤焰纪元', 'sub': '熔岩焦土', 'desc': '火线焦土 · 熔岩裂谷中的炽热攻防', 'hdr': '#3d1f24', 'hill': '#281418', 'lawn': ('#4a2f28', '#563a2f', '#4f332b', '#5c3f34'), 'reward': 'flamer'},
    {'name': '雷霆纪元', 'sub': '雷暴高原', 'desc': '电闪雷鸣 · 高地上的钢铁洪流', 'hdr': '#222a56', 'hill': '#151a3a', 'lawn': ('#2c3d5c', '#364868', '#304263', '#3b4f70'), 'reward': 'tesla'},
    {'name': '钢铁纪元', 'sub': '废弃工厂', 'desc': '机械轰鸣 · 钢铁与火力的正面碰撞', 'hdr': '#24303c', 'hill': '#161f28', 'lawn': ('#3a4a4f', '#46585d', '#3f5055', '#4c5f64'), 'reward': 'laser'},
    {'name': '长空纪元', 'sub': '云端机场', 'desc': '制空争夺 · 防空火网封锁天际', 'hdr': '#15364f', 'hill': '#0d2336', 'lawn': ('#2a5a7a', '#33688b', '#2e6080', '#387394'), 'reward': 'missile'},
    {'name': '荒原纪元', 'sub': '废土公路', 'desc': '废土远征 · 补给线就是生命线', 'hdr': '#3a3320', 'hill': '#262217', 'lawn': ('#4d4a2c', '#5a5634', '#524f31', '#605d3a'), 'reward': 'mortar'},
    {'name': '工业纪元', 'sub': '战时兵工', 'desc': '兵工重镇 · 用产能压垮来犯之敌', 'hdr': '#40291a', 'hill': '#2a1b11', 'lawn': ('#4e3a2a', '#5b4532', '#533e2d', '#614b37'), 'reward': 'factory'},
    {'name': '星火纪元', 'sub': '火箭阵地', 'desc': '万箭齐发 · 远程火力覆盖全场', 'hdr': '#321f4a', 'hill': '#201430', 'lawn': ('#40305a', '#4c3a68', '#45345f', '#524070'), 'reward': 'artillery'},
    {'name': '终焉纪元', 'sub': '终焉要塞', 'desc': '最终防线 · 赌上一切的终焉决战', 'hdr': '#371c2a', 'hill': '#24111c', 'lawn': ('#4a2838', '#583043', '#4f2c3d', '#5d374b'), 'reward': 'treasury'},
]
TD_WORLD_RULES = [
    {'kind': 'gold', 'name': '黎明补给', 'desc': '开局军费 +40'},
    {'kind': 'slow', 'name': '极地寒流', 'desc': '敌军移速 -12%'},
    {'kind': 'blast', 'name': '熔炉余烬', 'desc': '陷阱/炮楼伤害 +20%'},
    {'kind': 'speed', 'name': '电网过载', 'desc': '攻击设施射速 +10%'},
    {'kind': 'cost', 'name': '钢铁产能', 'desc': '设施建造费用 -10%'},
    {'kind': 'energy', 'name': '空中支援', 'desc': '开局能量石 +1'},
    {'kind': 'weaken', 'name': '废土疲敌', 'desc': '敌军血量 -8%'},
    {'kind': 'prod', 'name': '战时经济', 'desc': '设施产出军费 +15%'},
    {'kind': 'kill', 'name': '星火燎原', 'desc': '每击杀 +3 经费'},
    {'kind': 'wave', 'name': '背水一战', 'desc': '每波击退军费 +30'},
]
TD_DIFFS = [
    {'key': 'easy', 'name': '简单', 'short': '简单', 'tier_text': '1阶', 'desc': '敌军仅 1 阶'},
    {'key': 'hard', 'name': '困难', 'short': '困难', 'tier_text': '2-4阶', 'desc': '敌军 2-4 阶大幅加强'},
    {'key': 'expert', 'name': '专家', 'short': '专家', 'tier_text': '6-8阶', 'levels': 12, 'desc': '仅 12 关 · 敌军 6-8 阶 · 数量大幅提升'},
]
TD_DUNGEONS = [
    {'id': 'toxin', 'name': '毒雾试验场', 'short': '毒雾', 'sub': '生化废区', 'desc': '毒雾中敌军轻装疾进，考验减速与范围火力。',
     'rule_name': '毒雾疾行', 'rule_desc': '敌军移速 +20%', 'rule_kind': 'spd', 'rule_val': 0.20,
     'world': 0, 'tiers': [3, 5, 7], 'funds': [120, 180, 260], 'shards': [12, 18, 26]},
    {'id': 'steel', 'name': '钢铁熔炉', 'short': '熔炉', 'sub': '重装车间', 'desc': '重装敌军不断涌出，血厚且医疗协同。',
     'rule_name': '钢铁装甲', 'rule_desc': '敌军血量 +25%', 'rule_kind': 'hp', 'rule_val': 0.25,
     'world': 4, 'tiers': [4, 6, 8], 'funds': [160, 240, 340], 'shards': [16, 22, 30]},
    {'id': 'night', 'name': '极夜哨站', 'short': '极夜', 'sub': '寒冷前线', 'desc': '极夜远程火力压制，敌军枪炮伤害提高。',
     'rule_name': '极夜火网', 'rule_desc': '敌军远程/爆破伤害 +25%', 'rule_kind': 'ranged', 'rule_val': 0.25,
     'world': 5, 'tiers': [5, 7, 9], 'funds': [200, 300, 420], 'shards': [20, 28, 36]},
    {'id': 'final', 'name': '终焉回廊', 'short': '回廊', 'sub': '最终试炼', 'desc': '终焉深处的高阶军团，全面强化，挑战极限。',
     'rule_name': '终焉狂潮', 'rule_desc': '敌军血量 +30%、移速 +15%', 'rule_kind': 'both', 'rule_val': 0.30, 'rule_val2': 0.15,
     'world': 9, 'tiers': [6, 8, 10], 'funds': [260, 380, 520], 'shards': [24, 34, 44]},
]
TD_DUNG_STAGES = 3
TD_TIER_HP = 0.25
TD_TIER_DPS = 0.12
TD_TIER_SPEC = 0.14
TD_TIER_RWD = 4
TD_DUNG_NAMES = ('初探', '深入', '核心')
TD_CARDS = ['mg', 'mortar', 'wall', 'barracks', 'watch', 'hospital', 'missile',
            'flamer', 'laser', 'tesla', 'sniper', 'icetower', 'cannon', 'minigun', 'bunker', 'minefield', 'signal', 'artillery', 'drone', 'trap', 'onegun',
            'depot', 'oilfield', 'factory', 'exchange', 'armory', 'treasury']
TD_PRODUCERS = ('depot', 'oilfield', 'factory', 'exchange', 'armory', 'treasury')
TD_PROD_SPECIAL = {'depot': ('空投补给', 12.0, 4.0), 'oilfield': ('油井喷发', 12.0, 4.0),
                   'exchange': ('军需行情', 12.0, 4.0), 'armory': ('战时总动员', 10.0, 4.0), 'treasury': ('战争红利', 12.0, 5.0)}
TD_DEFS = {
    'mg': {'name': '机枪堡', 'cost': 100, 'hp': 240, 'dmg': 9.0, 'cd': 0.28, 'range': 400, 'splash': 0, 'desc': '同排速射'},
    'mortar': {'name': '迫击炮', 'cost': 175, 'hp': 210, 'dmg': 30.0, 'cd': 1.7, 'range': 440, 'splash': 62, 'desc': '范围炮击'},
    'wall': {'name': '沙袋路障', 'cost': 50, 'hp': 260, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '阻挡敌人'},
    'barracks': {'name': '兵营', 'cost': 125, 'hp': 280, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '派驻步兵'},
    'watch': {'name': '瞭望塔', 'cost': 75, 'hp': 200, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '相邻增伤20%'},
    'hospital': {'name': '野战医院', 'cost': 100, 'hp': 220, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '修理周围防御'},
    'missile': {'name': '导弹井', 'cost': 225, 'hp': 300, 'dmg': 72.0, 'cd': 3.1, 'range': 999, 'splash': 95, 'desc': '全图导弹轰炸'},
    'flamer': {'name': '喷火堡', 'cost': 150, 'hp': 250, 'dmg': 5.0, 'cd': 0.16, 'range': 210, 'splash': 0, 'desc': '近程灼烧同排', 'map': '火攻营'},
    'laser': {'name': '激光塔', 'cost': 190, 'hp': 220, 'dmg': 26.0, 'cd': 1.1, 'range': 380, 'splash': 0, 'desc': '直线光束穿透', 'map': '光棱台'},
    'tesla': {'name': '电磁塔', 'cost': 200, 'hp': 230, 'dmg': 18.0, 'cd': 1.0, 'range': 360, 'splash': 0, 'desc': '连锁闪电', 'map': '雷霆台'},
    'sniper': {'name': '狙击哨', 'cost': 170, 'hp': 200, 'dmg': 58.0, 'cd': 1.8, 'range': 999, 'splash': 0, 'desc': '全图点杀', 'map': '箭楼'},
    'icetower': {'name': '寒冰塔', 'cost': 160, 'hp': 230, 'dmg': 10.0, 'cd': 0.9, 'range': 360, 'splash': 0, 'desc': '减速控场', 'map': '玄冰台'},
    'cannon': {'name': '榴弹炮', 'cost': 195, 'hp': 260, 'dmg': 38.0, 'cd': 1.5, 'range': 420, 'splash': 78, 'desc': '重型爆破', 'map': '炮台'},
    'minigun': {'name': '加特林阵', 'cost': 210, 'hp': 260, 'dmg': 6.0, 'cd': 0.14, 'range': 380, 'splash': 0, 'desc': '越打越快', 'map': '连弩台'},
    'bunker': {'name': '碉堡', 'cost': 140, 'hp': 520, 'dmg': 8.0, 'cd': 0.5, 'range': 300, 'splash': 0, 'desc': '厚甲射击', 'map': '城防碉堡'},
    'minefield': {'name': '地雷阵', 'cost': 130, 'hp': 240, 'dmg': 22.0, 'cd': 1.9, 'range': 400, 'splash': 70, 'desc': '布雷爆破', 'map': '陷阵营'},
    'signal': {'name': '雷达站', 'cost': 145, 'hp': 220, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '相邻攻速+25%', 'map': '烽火台'},
    'artillery': {'name': '火箭炮', 'cost': 230, 'hp': 280, 'dmg': 52.0, 'cd': 2.6, 'range': 999, 'splash': 72, 'desc': '远程火箭齐射', 'map': '火箭营'},
    'drone': {'name': '无人机巢', 'cost': 215, 'hp': 240, 'dmg': 16.0, 'cd': 1.3, 'range': 999, 'splash': 0, 'desc': '全图无人机袭扰', 'map': '飞鸢坊'},
    'trap': {'name': '一次性陷阱', 'cost': 90, 'hp': 160, 'dmg': 95.0, 'cd': 0.0, 'range': 0, 'splash': 96, 'desc': '踩中引爆·一次消失', 'map': '陷坑爆破'},
    'onegun': {'name': '一次性炮楼', 'cost': 130, 'hp': 180, 'dmg': 150.0, 'cd': 0.0, 'range': 999, 'splash': 118, 'desc': '自动重炮一击后自毁', 'map': '爆破楼'},
    'depot': {'name': '补给站', 'cost': 70, 'hp': 210, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '每2秒产出军费', 'map': '军需站', 'prod': {'gold': 12.0, 'cd': 2.0}},
    'oilfield': {'name': '油田', 'cost': 110, 'hp': 240, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '每4秒产出大量军费', 'map': '油田', 'prod': {'gold': 34.0, 'cd': 4.0}},
    'factory': {'name': '军工厂', 'cost': 160, 'hp': 250, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '产军费·相邻产出+20%', 'map': '兵工厂', 'prod': {'gold': 24.0, 'cd': 3.0}},
    'exchange': {'name': '军需交易所', 'cost': 150, 'hp': 230, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '产出随波次提升', 'map': '军贸所', 'prod': {'gold': 15.0, 'cd': 3.2, 'wave': 5.0}},
    'armory': {'name': '战时兵工厂', 'cost': 200, 'hp': 270, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '战斗中产出×2', 'map': '战时兵工厂', 'prod': {'gold': 18.0, 'cd': 2.4, 'fight_mul': 2.0}},
    'treasury': {'name': '军费中心', 'cost': 260, 'hp': 300, 'dmg': 0.0, 'cd': 0.0, 'range': 0, 'splash': 0, 'desc': '每多1座产出设施产量+8', 'map': '军费府', 'prod': {'gold': 42.0, 'cd': 3.0, 'per_prod': 8.0}},
}
for _k in TD_CARDS:
    TD_DEFS[_k].setdefault('map', TD_DEFS[_k]['name'])
TD_RARITY = {'wall': 1, 'watch': 1, 'trap': 1, 'mg': 1, 'depot': 1,
             'hospital': 2, 'barracks': 2, 'onegun': 2, 'minefield': 2, 'oilfield': 2,
             'bunker': 3, 'signal': 3, 'flamer': 3, 'icetower': 3, 'factory': 3, 'exchange': 3,
             'sniper': 4, 'mortar': 4, 'laser': 4, 'cannon': 4, 'tesla': 4, 'armory': 4,
             'minigun': 5, 'drone': 5, 'missile': 5, 'artillery': 5, 'treasury': 5}
TD_RARITY_NAMES = {1: '白', 2: '绿', 3: '蓝', 4: '紫', 5: '橙'}
TD_RARITY_COL = {1: '#e8f0fa', 2: '#6fe08a', 3: '#5fb8ff', 4: '#c18cff', 5: '#ff9a3c'}
TD_CARDS_ORDER = sorted(TD_CARDS, key=lambda _k: (TD_RARITY.get(_k, 1), TD_DEFS[_k]['cost'], TD_CARDS.index(_k)))
TD_ENEMIES = {
    'grunt': {'name': '步兵', 'hp': 38.0, 'spd': 25.0, 'dps': 12.0, 'rwd': 12, 'col': '#e0604e'},
    'runner': {'name': '快兵', 'hp': 24.0, 'spd': 46.0, 'dps': 9.0, 'rwd': 13, 'col': '#f0a03c'},
    'shield': {'name': '盾兵', 'hp': 95.0, 'spd': 17.0, 'dps': 18.0, 'rwd': 26, 'col': '#a06ad0'},
    'art': {'name': '炮组', 'hp': 72.0, 'spd': 14.0, 'dps': 26.0, 'rwd': 28, 'col': '#4f7fd0'},
    'gunner': {'name': '机枪手', 'hp': 62.0, 'spd': 18.0, 'dps': 10.0, 'rwd': 34, 'col': '#5fa8d8', 'shoot': {'cd': 1.15, 'dmg': 13.0, 'range': 330.0, 'spd': 520.0}},
    'medic': {'name': '医疗兵', 'hp': 78.0, 'spd': 20.0, 'dps': 5.0, 'rwd': 32, 'col': '#6fe0a0', 'heal': {'r': 115.0, 'hps': 7.0}},
    'sapper': {'name': '爆破兵', 'hp': 46.0, 'spd': 32.0, 'dps': 0.0, 'rwd': 36, 'col': '#ff8a3c', 'boom': {'dmg': 85.0, 'r': 78.0}},
    'bomber': {'name': '掷弹兵', 'hp': 88.0, 'spd': 15.0, 'dps': 14.0, 'rwd': 42, 'col': '#e0a040', 'lob': {'cd': 3.0, 'dmg': 34.0, 'range': 360.0, 'r': 54.0, 'spd': 240.0}},
    'boss': {'name': '重装BOSS', 'hp': 1650.0, 'spd': 11.0, 'dps': 42.0, 'rwd': 160, 'col': '#ff3b3b'},
}
TD_ENEMIES.update({
    'scout': {'name': '侦察兵', 'hp': 34.0, 'spd': 40.0, 'dps': 11.0, 'rwd': 14, 'col': '#d98a4a', 'et': 'smg', 'desc': '轻装侦察兵，移动迅速，适合步兵与机枪清理。'},
    'sandman': {'name': '风沙兵', 'hp': 72.0, 'spd': 21.0, 'dps': 15.0, 'rwd': 20, 'col': '#c9a24a', 'et': 'dao', 'slow_res': 0.30, 'desc': '风沙中行进的盾兵，对减速效果有较高抗性。'},
    'volley': {'name': '步枪连', 'hp': 60.0, 'spd': 19.0, 'dps': 8.0, 'rwd': 22, 'col': '#b86a4e', 'et': 'rifle', 'shoot': {'cd': 1.0, 'dmg': 10.0, 'range': 300.0, 'spd': 560.0}, 'desc': '步枪连：停下向同排设施齐射步枪子弹。'},
    'banner': {'name': '战旗手', 'hp': 78.0, 'spd': 22.0, 'dps': 8.0, 'rwd': 30, 'col': '#f0b24a', 'et': 'rifle', 'aura': {'r': 130.0, 'spd': 0.12, 'dps': 0.08}, 'desc': '战旗手：附近敌军移速与攻击提高，优先击杀。'},
    'w0s': {'name': '沙暴督军', 'hp': 380.0, 'spd': 17.0, 'dps': 24.0, 'rwd': 90, 'col': '#ffd27a', 'et': 'mg', 'special': 0, 'scale': 2.8, 'breach': 26.0,
            'aura': {'r': 170.0, 'spd': 0.18, 'dps': 0.15}, 'shoot': {'cd': 1.4, 'dmg': 18.0, 'range': 340.0, 'spd': 480.0},
            'desc': '黎明时空特殊敌军：沙暴督军鼓舞周围敌军，并开枪压制防线。'},
    'snowfoot': {'name': '雪地步兵', 'hp': 56.0, 'spd': 22.0, 'dps': 13.0, 'rwd': 16, 'col': '#a8d8f0', 'et': 'rifle', 'slow_res': 0.50, 'desc': '适应严寒的雪地步兵，减速与冰冻效果减半。'},
    'icerider': {'name': '冰原游骑', 'hp': 40.0, 'spd': 50.0, 'dps': 12.0, 'rwd': 17, 'col': '#7fe0ff', 'et': 'smg', 'slow_res': 0.40, 'desc': '冰原游骑：高速突进，对减速有较强抗性。'},
    'frostshot': {'name': '寒霜射手', 'hp': 64.0, 'spd': 18.0, 'dps': 6.0, 'rwd': 30, 'col': '#9ad0ff', 'et': 'sniper', 'shoot': {'cd': 1.5, 'dmg': 16.0, 'range': 360.0, 'spd': 500.0}, 'desc': '寒霜射手：远程精确射击同排设施，注意掩体。'},
    'icecorps': {'name': '寒地军医', 'hp': 86.0, 'spd': 19.0, 'dps': 5.0, 'rwd': 34, 'col': '#c8f4ff', 'et': 'rifle', 'heal': {'r': 130.0, 'hps': 9.0}, 'desc': '寒地军医：持续为周围敌军恢复生命，优先击杀。'},
    'w1s': {'name': '冰原巨熊', 'hp': 560.0, 'spd': 15.0, 'dps': 30.0, 'rwd': 115, 'col': '#dff8ff', 'et': 'dao', 'special': 1, 'scale': 2.9, 'breach': 30.0,
            'regen': 0.025, 'slow_res': 0.80, 'rage': {'hp': 0.45, 'spd': 1.25, 'dps': 1.30},
            'desc': '寒霜时空特殊敌军：冰原巨熊会回血、抗击减速，残血后暴怒。'},
    'ember': {'name': '余烬兵', 'hp': 48.0, 'spd': 30.0, 'dps': 16.0, 'rwd': 18, 'col': '#ff8a4c', 'et': 'smg', 'rage': {'hp': 0.50, 'spd': 1.30, 'dps': 1.20},
              'split': {'tp': 'grunt', 'n': 2, 'hp': 0.35}, 'desc': '余烬兵：残血暴怒，击倒后分裂出两名步兵。'},
    'magma': {'name': '熔火盾卫', 'hp': 128.0, 'spd': 16.0, 'dps': 21.0, 'rwd': 30, 'col': '#e0683c', 'et': 'dao', 'regen': 0.015, 'desc': '熔火盾卫：厚重护甲并能缓慢自愈，适合范围火力。'},
    'firelob': {'name': '烈焰掷弹', 'hp': 88.0, 'spd': 16.0, 'dps': 10.0, 'rwd': 38, 'col': '#ff9a3c', 'et': 'mortar', 'lob': {'cd': 2.6, 'dmg': 38.0, 'range': 340.0, 'r': 64.0, 'spd': 220.0}, 'desc': '烈焰掷弹：抛射燃烧榴弹，落点范围伤害设施与步兵。'},
    'burner': {'name': '喷火兵', 'hp': 54.0, 'spd': 24.0, 'dps': 24.0, 'rwd': 28, 'col': '#ffb24c', 'et': 'mg', 'desc': '喷火兵：贴身后持续高伤害灼烧设施，需尽快击杀。'},
    'w2s': {'name': '熔岩巨兵', 'hp': 720.0, 'spd': 12.0, 'dps': 38.0, 'rwd': 135, 'col': '#ff7a3c', 'et': 'dao', 'special': 2, 'scale': 3.0, 'breach': 38.0,
            'regen': 0.03, 'rage': {'hp': 0.50, 'spd': 1.35, 'dps': 1.40},
            'desc': '赤焰时空特殊敌军：熔岩巨兵持续回血，半血后进入狂暴。'},
    'sparker': {'name': '电光兵', 'hp': 44.0, 'spd': 44.0, 'dps': 15.0, 'rwd': 19, 'col': '#b9a8ff', 'et': 'smg', 'slow_res': 0.60, 'desc': '电光兵：高速突进且几乎不受减速影响。'},
    'arcgun': {'name': '电弧射手', 'hp': 62.0, 'spd': 18.0, 'dps': 6.0, 'rwd': 32, 'col': '#9fb8ff', 'et': 'mg', 'shoot': {'cd': 0.9, 'dmg': 12.0, 'range': 330.0, 'spd': 600.0}, 'desc': '电弧射手：高速连发子弹压制同排设施。'},
    'shockdoc': {'name': '电磁医护', 'hp': 84.0, 'spd': 21.0, 'dps': 5.0, 'rwd': 34, 'col': '#c9b0ff', 'et': 'rifle', 'heal': {'r': 125.0, 'hps': 8.0}, 'desc': '电磁医护：为周围敌军持续修复，优先点杀。'},
    'capacitor': {'name': '蓄能重兵', 'hp': 150.0, 'spd': 14.0, 'dps': 20.0, 'rwd': 36, 'col': '#8f9cff', 'et': 'dao', 'regen': 0.02, 'slow_res': 0.50, 'desc': '蓄能重兵：血厚自愈，并抵抗减速与冰冻。'},
    'w3s': {'name': '雷霆磁暴兵', 'hp': 600.0, 'spd': 18.0, 'dps': 30.0, 'rwd': 122, 'col': '#ffe27a', 'et': 'mg', 'special': 3, 'scale': 2.9, 'breach': 34.0,
            'shoot': {'cd': 0.75, 'dmg': 19.0, 'range': 360.0, 'spd': 640.0}, 'slow_res': 0.80, 'aura': {'r': 150.0, 'dps': 0.12},
            'desc': '雷霆时空特殊敌军：磁暴兵高速射击，并为周围敌军提升火力。'},
    'sapper2': {'name': '爆破工兵', 'hp': 58.0, 'spd': 31.0, 'dps': 0.0, 'rwd': 24, 'col': '#ff9a5a', 'et': 'smg', 'boom': {'dmg': 95.0, 'r': 84.0}, 'desc': '爆破工兵：贴近设施后自爆，范围伤害更高。'},
    'plater': {'name': '装甲步兵', 'hp': 132.0, 'spd': 17.0, 'dps': 18.0, 'rwd': 34, 'col': '#8fa6ba', 'et': 'dao', 'slow_res': 0.30, 'desc': '装甲步兵：披挂钢板稳步推进，对减速有抗性。'},
    'autogun': {'name': '自动炮台', 'hp': 78.0, 'spd': 14.0, 'dps': 8.0, 'rwd': 40, 'col': '#a8b8c8', 'et': 'mg', 'shoot': {'cd': 0.65, 'dmg': 11.0, 'range': 350.0, 'spd': 560.0}, 'desc': '自动炮台：慢速推进，停下后高频扫射同排设施。'},
    'repairman': {'name': '维修兵', 'hp': 92.0, 'spd': 22.0, 'dps': 5.0, 'rwd': 36, 'col': '#9be37a', 'et': 'rifle', 'heal': {'r': 120.0, 'hps': 10.0}, 'desc': '维修兵：快速修复附近受损敌军，优先击毙。'},
    'w4s': {'name': '钢铁泰坦', 'hp': 980.0, 'spd': 10.0, 'dps': 42.0, 'rwd': 170, 'col': '#cfe2f2', 'et': 'mg', 'special': 4, 'scale': 3.3, 'breach': 44.0,
            'aura': {'r': 170.0, 'spd': 0.10, 'dps': 0.12}, 'regen': 0.02, 'slow_res': 0.60,
            'desc': '钢铁时空特殊敌军：钢铁泰坦装甲厚重，回血并强化周围敌军。'},
    'para': {'name': '伞兵', 'hp': 54.0, 'spd': 36.0, 'dps': 15.0, 'rwd': 20, 'col': '#8fd0ff', 'et': 'smg', 'desc': '伞兵：机降后快速穿插，血量不高但速度很快。'},
    'jetgun': {'name': '机炮手', 'hp': 66.0, 'spd': 20.0, 'dps': 6.0, 'rwd': 38, 'col': '#6fc8f0', 'et': 'mg', 'shoot': {'cd': 0.55, 'dmg': 8.0, 'range': 360.0, 'spd': 680.0}, 'desc': '机炮手：极快射速远程扫射，子弹飞行速度很高。'},
    'skyboat': {'name': '空投炮艇', 'hp': 96.0, 'spd': 15.0, 'dps': 8.0, 'rwd': 42, 'col': '#7fd0ff', 'et': 'mortar', 'lob': {'cd': 2.4, 'dmg': 36.0, 'range': 390.0, 'r': 60.0, 'spd': 240.0}, 'desc': '空投炮艇：远距离抛射炮弹，覆盖设施与驻守步兵。'},
    'airdoc': {'name': '空降医护', 'hp': 86.0, 'spd': 24.0, 'dps': 5.0, 'rwd': 36, 'col': '#a0e8ff', 'et': 'rifle', 'heal': {'r': 130.0, 'hps': 9.0}, 'desc': '空降医护：跟随突击部队治疗周围敌军。'},
    'w5s': {'name': '空降指挥官', 'hp': 540.0, 'spd': 22.0, 'dps': 22.0, 'rwd': 128, 'col': '#c8f0ff', 'et': 'mg', 'special': 5, 'scale': 2.8, 'breach': 32.0,
            'aura': {'r': 180.0, 'spd': 0.20, 'dps': 0.15}, 'shoot': {'cd': 0.8, 'dmg': 16.0, 'range': 370.0, 'spd': 640.0}, 'slow_res': 0.50,
            'summon': {'tp': 'para', 'n': 1, 'cd': 6.0, 'max': 4},
            'desc': '长空时空特殊敌军：空降指挥官大幅加速周围敌军，并呼叫伞兵增援。'},
    'raider': {'name': '废土掠兵', 'hp': 52.0, 'spd': 34.0, 'dps': 16.0, 'rwd': 20, 'col': '#c9a06a', 'et': 'smg', 'desc': '废土掠兵：成群高速掠夺，单兵血量较低。'},
    'scrap': {'name': '铁皮盾兵', 'hp': 124.0, 'spd': 18.0, 'dps': 18.0, 'rwd': 32, 'col': '#a8946a', 'et': 'dao', 'desc': '铁皮盾兵：废铁拼装的重甲肉盾，适合爆破处理。'},
    'junkshot': {'name': '废铁射手', 'hp': 60.0, 'spd': 19.0, 'dps': 7.0, 'rwd': 34, 'col': '#b0a070', 'et': 'rifle', 'shoot': {'cd': 1.05, 'dmg': 14.0, 'range': 320.0, 'spd': 520.0}, 'desc': '废铁射手：改装步枪远程攻击同排设施。'},
    'roaddoc': {'name': '流浪医师', 'hp': 80.0, 'spd': 23.0, 'dps': 5.0, 'rwd': 35, 'col': '#9be37a', 'et': 'rifle', 'heal': {'r': 120.0, 'hps': 8.0}, 'desc': '流浪医师：为附近敌军疗伤，队伍续航核心。'},
    'w6s': {'name': '废土掠夺王', 'hp': 540.0, 'spd': 20.0, 'dps': 28.0, 'rwd': 128, 'col': '#ff9a5a', 'et': 'dao', 'special': 6, 'scale': 2.9, 'breach': 34.0,
            'aura': {'r': 160.0, 'spd': 0.16, 'dps': 0.12}, 'rage': {'hp': 0.50, 'spd': 1.30, 'dps': 1.30}, 'summon': {'tp': 'raider', 'n': 2, 'cd': 7.0, 'max': 6},
            'desc': '荒原时空特殊敌军：掠夺王鼓舞并暴怒，还会不断召集掠兵。'},
    'worker': {'name': '兵工工人', 'hp': 62.0, 'spd': 24.0, 'dps': 13.0, 'rwd': 20, 'col': '#c9a07a', 'et': 'rifle', 'desc': '兵工工人：被武装起来的厂区劳工，数量众多。'},
    'steam': {'name': '蒸汽重兵', 'hp': 150.0, 'spd': 15.0, 'dps': 22.0, 'rwd': 36, 'col': '#a88a6a', 'et': 'dao', 'regen': 0.015, 'desc': '蒸汽重兵：厚重锅炉装甲缓慢推进并自我修复。'},
    'boltgun': {'name': '螺栓机枪手', 'hp': 72.0, 'spd': 16.0, 'dps': 6.0, 'rwd': 40, 'col': '#d0a070', 'et': 'mg', 'shoot': {'cd': 0.5, 'dmg': 7.0, 'range': 340.0, 'spd': 560.0}, 'desc': '螺栓机枪手：高射速轻机枪，单发伤害低但连绵不断。'},
    'tech': {'name': '战地技师', 'hp': 90.0, 'spd': 20.0, 'dps': 6.0, 'rwd': 36, 'col': '#9be37a', 'et': 'rifle', 'heal': {'r': 125.0, 'hps': 9.0}, 'desc': '战地技师：抢修附近敌军单位，应优先清除。'},
    'w7s': {'name': '兵工巨像', 'hp': 940.0, 'spd': 9.0, 'dps': 45.0, 'rwd': 175, 'col': '#ffcf7a', 'et': 'dao', 'special': 7, 'scale': 3.3, 'breach': 46.0,
            'aura': {'r': 180.0, 'spd': 0.08, 'dps': 0.15}, 'regen': 0.025, 'slow_res': 0.50, 'summon': {'tp': 'worker', 'n': 1, 'cd': 6.0, 'max': 5},
            'desc': '工业时空特殊敌军：兵工巨像缓慢回血，强化并召唤兵工工人。'},
    'rocketinf': {'name': '火箭步兵', 'hp': 68.0, 'spd': 18.0, 'dps': 8.0, 'rwd': 38, 'col': '#d0a0ff', 'et': 'mortar', 'lob': {'cd': 3.0, 'dmg': 32.0, 'range': 360.0, 'r': 56.0, 'spd': 240.0}, 'desc': '火箭步兵：远程抛射火箭弹，范围轰炸设施。'},
    'flareman': {'name': '星火快兵', 'hp': 42.0, 'spd': 48.0, 'dps': 14.0, 'rwd': 20, 'col': '#ff9ad0', 'et': 'smg', 'desc': '星火快兵：极高移速的突击兵，容易突破薄弱防线。'},
    'missileman': {'name': '单兵导弹手', 'hp': 76.0, 'spd': 16.0, 'dps': 7.0, 'rwd': 44, 'col': '#e08aff', 'et': 'rifle', 'shoot': {'cd': 1.8, 'dmg': 24.0, 'range': 400.0, 'spd': 440.0}, 'desc': '单兵导弹手：超远射程重弹，优先摧毁其发射阵地。'},
    'rocketshield': {'name': '重盾火箭兵', 'hp': 132.0, 'spd': 14.0, 'dps': 10.0, 'rwd': 48, 'col': '#b08aff', 'et': 'dao', 'lob': {'cd': 2.7, 'dmg': 30.0, 'range': 340.0, 'r': 60.0, 'spd': 230.0}, 'desc': '重盾火箭兵：扛盾推进并抛射火箭，攻防兼备。'},
    'w8s': {'name': '星火火箭王', 'hp': 640.0, 'spd': 14.0, 'dps': 26.0, 'rwd': 145, 'col': '#ffb066', 'et': 'mortar', 'special': 8, 'scale': 3.0, 'breach': 38.0,
            'lob': {'cd': 1.9, 'dmg': 48.0, 'range': 420.0, 'r': 88.0, 'spd': 260.0}, 'regen': 0.02, 'slow_res': 0.40,
            'desc': '星火时空特殊敌军：火箭王远程重炮覆盖，范围巨大并会回血。'},
    'doomguard': {'name': '终焉禁卫', 'hp': 165.0, 'spd': 20.0, 'dps': 26.0, 'rwd': 40, 'col': '#d0708a', 'et': 'dao', 'slow_res': 0.40, 'desc': '终焉禁卫：高阶重甲近卫，血厚且不惧减速。'},
    'voidshot': {'name': '虚空射手', 'hp': 76.0, 'spd': 18.0, 'dps': 8.0, 'rwd': 44, 'col': '#c08ad0', 'et': 'mg', 'shoot': {'cd': 0.7, 'dmg': 15.0, 'range': 380.0, 'spd': 620.0}, 'desc': '虚空射手：高频远程点射，火力压制极强。'},
    'shadowdoc': {'name': '暗影医护', 'hp': 98.0, 'spd': 22.0, 'dps': 6.0, 'rwd': 44, 'col': '#ff8ad0', 'et': 'rifle', 'heal': {'r': 140.0, 'hps': 12.0}, 'desc': '暗影医护：大范围高效治疗，必须第一时间击杀。'},
    'doomlob': {'name': '末日炮手', 'hp': 105.0, 'spd': 15.0, 'dps': 10.0, 'rwd': 48, 'col': '#ff7ab0', 'et': 'mortar', 'lob': {'cd': 2.2, 'dmg': 44.0, 'range': 400.0, 'r': 80.0, 'spd': 250.0}, 'desc': '末日炮手：超远范围重型榴弹，覆盖面积极大。'},
    'w9s': {'name': '终焉审判者', 'hp': 1200.0, 'spd': 12.0, 'dps': 50.0, 'rwd': 190, 'col': '#ff3b6a', 'et': 'mg', 'special': 9, 'scale': 3.5, 'breach': 50.0,
            'shoot': {'cd': 0.9, 'dmg': 22.0, 'range': 380.0, 'spd': 640.0}, 'regen': 0.03, 'slow_res': 0.80, 'aura': {'r': 180.0, 'spd': 0.12, 'dps': 0.18},
            'summon': {'tp': 'doomguard', 'n': 1, 'cd': 8.0, 'max': 4},
            'desc': '终焉时空特殊敌军：终焉审判者回血、射击、强化全军并召唤终焉禁卫。'},
})
TD_ENEMY_ORDER = ['grunt', 'runner', 'shield', 'art', 'gunner', 'medic', 'sapper', 'bomber', 'boss',
                  'scout', 'sandman', 'volley', 'banner', 'w0s',
                  'snowfoot', 'icerider', 'frostshot', 'icecorps', 'w1s',
                  'ember', 'magma', 'firelob', 'burner', 'w2s',
                  'sparker', 'arcgun', 'shockdoc', 'capacitor', 'w3s',
                  'sapper2', 'plater', 'autogun', 'repairman', 'w4s',
                  'para', 'jetgun', 'skyboat', 'airdoc', 'w5s',
                  'raider', 'scrap', 'junkshot', 'roaddoc', 'w6s',
                  'worker', 'steam', 'boltgun', 'tech', 'w7s',
                  'rocketinf', 'flareman', 'missileman', 'rocketshield', 'w8s',
                  'doomguard', 'voidshot', 'shadowdoc', 'doomlob', 'w9s']
TD_ENEMY_DESC = {'grunt': '普通近战步兵，贴近设施后持续攻击。', 'runner': '高速快兵，血量较低但突破很快。', 'shield': '高血量盾兵，适合用范围炮火处理。', 'art': '炮组，高伤害慢速推进。',
                 'gunner': '机枪手：停在射程内，向同排防御连续发射子弹。', 'medic': '医疗兵：持续治疗周围敌兵，优先击杀。', 'sapper': '爆破兵：贴近设施后自爆，造成高额范围伤害。', 'bomber': '掷弹兵：停在射程内投掷榴弹，抛物落点范围伤害设施与驻守步兵。', 'boss': '重装BOSS：血厚且冲进指挥部伤害极高。'}
for _ek, _ev in TD_ENEMIES.items():
    if _ev.get('desc'):
        TD_ENEMY_DESC[_ek] = _ev['desc']
TD_ETYPE = {}
for _sk, _sv in {'shield': 0.35, 'boss': 0.20, 'sandman': 0.25, 'w0s': 0.15, 'snowfoot': 0.15, 'w1s': 0.25,
                  'magma': 0.20, 'w2s': 0.20, 'capacitor': 0.25, 'w3s': 0.20, 'plater': 0.30, 'w4s': 0.35,
                  'w5s': 0.20, 'scrap': 0.25, 'w6s': 0.20, 'steam': 0.25, 'w7s': 0.30, 'rocketshield': 0.30,
                  'w8s': 0.20, 'doomguard': 0.25, 'w9s': 0.30, 'autogun': 0.20}.items():
    TD_ENEMIES[_sk]['shield'] = _sv
TD_WORLD_ENEMIES = [
    ('scout', 'sandman', 'volley', 'banner', 'w0s'),
    ('snowfoot', 'icerider', 'frostshot', 'icecorps', 'w1s'),
    ('ember', 'magma', 'firelob', 'burner', 'w2s'),
    ('sparker', 'arcgun', 'shockdoc', 'capacitor', 'w3s'),
    ('sapper2', 'plater', 'autogun', 'repairman', 'w4s'),
    ('para', 'jetgun', 'skyboat', 'airdoc', 'w5s'),
    ('raider', 'scrap', 'junkshot', 'roaddoc', 'w6s'),
    ('worker', 'steam', 'boltgun', 'tech', 'w7s'),
    ('rocketinf', 'flareman', 'missileman', 'rocketshield', 'w8s'),
    ('doomguard', 'voidshot', 'shadowdoc', 'doomlob', 'w9s'),
]
TD_WORLD_SPECIAL = [q[-1] for q in TD_WORLD_ENEMIES]
TD_ENEMY_TAGS = {'grunt': '近战', 'runner': '突进', 'shield': '重甲', 'art': '炮击', 'gunner': '远程射击', 'medic': '治疗', 'sapper': '自爆', 'bomber': '范围炮击', 'boss': '首领'}


def td_enemy_tag(et):
    if et in TD_ENEMY_TAGS:
        return TD_ENEMY_TAGS[et]
    E = TD_ENEMIES.get(et) or {}
    if E.get('special') is not None:
        return '时空特殊'
    if E.get('aura'):
        return '光环'
    if E.get('heal'):
        return '治疗'
    if E.get('boom'):
        return '自爆'
    if E.get('lob'):
        return '范围炮击'
    if E.get('shoot'):
        return '远程射击'
    if E.get('spd', 0) >= 36:
        return '突进'
    if E.get('hp', 0) >= 110:
        return '重甲'
    return '近战'


def td_world_special(world=None):
    wd = td_world_clamp(world if world is not None else G.get('td_world', 0))
    return TD_WORLD_SPECIAL[wd]


def td_enemy_shield_setup(e, E):
    _sm = max(0.0, float(E.get('shield', 0.0))) * float(e.get('maxhp', 0.0))
    e['shp_max'] = _sm
    e['shp'] = _sm
    return e


def td_enemy_damage(e, dmg):
    try:
        d = max(0.0, float(dmg))
    except Exception:
        return 0.0
    if d <= 0.0:
        return 0.0
    _sh = max(0.0, float(e.get('shp', 0.0)))
    if _sh > 0.0:
        _ab = min(_sh, d)
        e['shp'] = _sh - _ab
        d -= _ab
        e['sh_hit'] = 0.14
        if e['shp'] <= 0.001:
            e['shp'] = 0.0
            e['sh_break'] = 0.36
    if d > 0.0:
        e['hp'] = float(e.get('hp', 0.0)) - d
    return d


def td_enemy_child(T, parent, tp, hp_ratio=0.7, dx=-18.0):
    if tp not in TD_ENEMIES:
        return None
    ch = td_new_enemy(T, tp, int(parent.get('row', 0)), int(T.get('wave', 1) or 1))
    ch['x'] = max(130.0, float(parent.get('x', TD_W - 62)) + float(dx))
    ch['y'] = float(parent.get('y', TD_FY0 + int(parent.get('row', 0)) * TD_LH + TD_LH / 2.0))
    ch['tier'] = int(parent.get('tier', ch.get('tier', 1)))
    _ratio = max(0.05, float(hp_ratio))
    ch['maxhp'] = max(1.0, float(ch.get('maxhp', 1.0)) * _ratio)
    ch['hp'] = ch['maxhp']
    ch['shp_max'] = float(ch.get('shp_max', 0.0)) * _ratio
    ch['shp'] = ch['shp_max']
    ch['carry'] = 0
    ch['is_child'] = 1
    ch['sum_n'] = 0
    return ch
TD_DECK_BASE, TD_DECK_CAP = 4, 17
TD_ENERGY_BASE, TD_ENERGY_CAP = 3, 5
TD_CART_CAP = 5
TD_DECK_UP_COST = (120, 240, 400, 600, 800, 1000, 1200, 1400, 1650, 1900, 2200, 2500, 2850)
TD_ENERGY_UP_COST = (150, 280)
TD_CART_UP_COST = (100, 150, 200, 250, 300)
TD_START_GOLD_CAP = 1000
TD_START_GOLD_TIERS = (180, 260, 360, 480, 620, 780, 1000)
TD_START_GOLD_UP_COST = (160, 300, 460, 640, 860, 1100)
TD = {}


def td_level(t):
    if not G.get('td_unlock_v2') or not isinstance(G.get('td_level'), dict) or len(G['td_level']) < len(TD_CARDS):
        td_ensure_prog()
    lv = G['td_level'].get(t, 0)
    return max(0, min(TD_MAXSTAR, int(lv)))


def td_deck_available():
    td_ensure_prog()
    _lv = G.get('td_level') or {}
    return [k for k in TD_CARDS_ORDER if int(_lv.get(k, 0) or 0) >= 1]


def td_level_enemy_types(level=1, world=0, mode='main', dungeon=0):
    try:
        lv = max(1, min(TD_LEVELS, int(level or 1)))
    except Exception:
        lv = 1
    wd = td_world_clamp(world)
    if mode == 'dungeon':
        dg = td_dung_clamp(dungeon)
        st = td_dung_stage_clamp(lv)
        maxw = td_dung_maxwave(dg, st)
        seen = set()
        for w in range(1, maxw + 1):
            for _t, tp, _r in td_dung_wave_list(dg, st, w):
                seen.add(tp)
        return [et for et in TD_ENEMY_ORDER if et in seen]
    maxw = td_world_maxwave(lv)
    seen = set()
    for w in range(1, maxw + 1):
        for _t, tp, _r in td_wave_list(w, maxw, lv, wd):
            seen.add(tp)
    return [et for et in TD_ENEMY_ORDER if et in seen]


def td_set_level(t, lv):
    td_ensure_prog()
    G['td_level'][t] = max(0, min(TD_MAXSTAR, int(lv)))


TD_STAR_COST = (10, 30, 50, 80, 100)


def td_star_mul(star):
    return 1.0 + 0.22 * (star - 1)


def td_shard_cost(star):
    return TD_STAR_COST[max(0, min(4, int(star)))]


TD_SHARDS = {'mg': '机枪碎片', 'mortar': '迫击炮碎片', 'wall': '沙袋碎片', 'barracks': '兵营碎片', 'watch': '瞭望塔碎片', 'hospital': '医院碎片', 'missile': '导弹碎片',
             'flamer': '喷火堡碎片', 'laser': '激光塔碎片', 'tesla': '电磁塔碎片', 'sniper': '狙击哨碎片', 'icetower': '寒冰塔碎片', 'cannon': '榴弹炮碎片',
             'minigun': '加特林碎片', 'bunker': '碉堡碎片', 'minefield': '地雷阵碎片', 'signal': '雷达站碎片', 'artillery': '火箭炮碎片', 'drone': '无人机碎片', 'trap': '陷阱碎片', 'onegun': '炮楼碎片',
             'depot': '补给站碎片', 'oilfield': '油田碎片', 'factory': '军工厂碎片', 'exchange': '交易所碎片', 'armory': '战时兵工厂碎片', 'treasury': '军费中心碎片'}
TD_SHARD_SHORT = {'mg': '机枪', 'mortar': '迫击炮', 'wall': '沙袋', 'barracks': '兵营', 'watch': '瞭望塔', 'hospital': '医院', 'missile': '导弹',
                  'flamer': '喷火堡', 'laser': '激光塔', 'tesla': '电磁塔', 'sniper': '狙击哨', 'icetower': '寒冰塔', 'cannon': '榴弹炮',
                  'minigun': '加特林', 'bunker': '碉堡', 'minefield': '地雷阵', 'signal': '雷达站', 'artillery': '火箭炮', 'drone': '无人机', 'trap': '陷阱', 'onegun': '炮楼',
                  'depot': '补给站', 'oilfield': '油田', 'factory': '军工厂', 'exchange': '交易所', 'armory': '战时兵工厂', 'treasury': '军费中心'}
TD_SHARD_COL = {'mg': '#7fd6ff', 'mortar': '#ffb066', 'wall': '#d7c08a', 'barracks': '#8fe37a', 'watch': '#ffe27a', 'hospital': '#8fe3b4', 'missile': '#e08aff',
                'flamer': '#ff8a4c', 'laser': '#5fe8ff', 'tesla': '#c9b0ff', 'sniper': '#ffd35a', 'icetower': '#8fe3f0', 'cannon': '#d9a066',
                'minigun': '#9be37a', 'bunker': '#b9c9d8', 'minefield': '#ff9a5a', 'signal': '#8fd0ff', 'artillery': '#ffb066', 'drone': '#8fe37a', 'trap': '#ffcf4a', 'onegun': '#ff8a5a',
                'depot': '#ffd35a', 'oilfield': '#ffb066', 'factory': '#8fd0ff', 'exchange': '#8fe3b4', 'armory': '#ff9a5a', 'treasury': '#ffe27a'}


def td_deck_max():
    return TD_DECK_BASE + max(0, min(TD_DECK_CAP - TD_DECK_BASE, int(G.get('td_deck_lv', 0) or 0)))


def td_energy_max():
    return TD_ENERGY_BASE + max(0, min(TD_ENERGY_CAP - TD_ENERGY_BASE, int(G.get('td_energy_lv', 0) or 0)))


def td_cart_max():
    return max(0, min(TD_CART_CAP, int(G.get('td_carts', 0) or 0)))


def td_start_gold_lv():
    return max(0, min(len(TD_START_GOLD_TIERS) - 1, int(G.get('td_start_lv', 0) or 0)))


def td_start_gold():
    return TD_START_GOLD_TIERS[td_start_gold_lv()]


def td_world_clamp(w):
    try:
        w = int(w)
    except Exception:
        w = 0
    return max(0, min(TD_WORLDS - 1, w))


def td_world_info(w=None):
    if w is None:
        w = G.get('td_world', 0)
    return TD_WORLD_DEFS[td_world_clamp(w)]


def td_diff_idx(v=None):
    if v is None:
        v = G.get('td_diff', 0)
    if isinstance(v, str):
        _t = v.strip().lower()
        if _t in ('2', 'expert', '专家', 'master', 'extreme'):
            return 2
        return 1 if _t in ('1', 'hard', '困难', 'hardcore') else 0
    try:
        return max(0, min(2, int(v or 0)))
    except Exception:
        return 0


def td_diff_info(v=None):
    return TD_DIFFS[td_diff_idx(v)]


def td_max_level(diff=None):
    return int(TD_DIFFS[td_diff_idx(diff)].get('levels', TD_LEVELS))


def td_diff_keys(diff=None):
    di = td_diff_idx(diff)
    if di == 2:
        return ('td_world_prog_expert', 'td_world_rewards_expert')
    if di == 1:
        return ('td_world_prog_hard', 'td_world_rewards_hard')
    return ('td_world_prog', 'td_world_rewards')


def td_diff_word(diff=None):
    di = td_diff_idx(diff)
    return '专家' if di == 2 else ('困难' if di == 1 else '时空')


def td_dung_clamp(d):
    try:
        d = int(d or 0)
    except Exception:
        d = 0
    return max(0, min(len(TD_DUNGEONS) - 1, d))


def td_dung_stage_clamp(st):
    try:
        st = int(st or 1)
    except Exception:
        st = 1
    return max(1, min(TD_DUNG_STAGES, st))


def td_dung_info(d=0):
    return TD_DUNGEONS[td_dung_clamp(d)]


def td_is_dungeon(T):
    return bool(T) and T.get('mode') == 'dungeon'


def td_dung_maxwave(d=0, stage=1):
    st = td_dung_stage_clamp(stage)
    return min(12, 6 + 2 * st)


def td_dung_scale(d=0, stage=1):
    dg = td_dung_clamp(d)
    st = td_dung_stage_clamp(stage)
    return (1.0 + 0.10 * dg) * (1.0 + 0.12 * (st - 1))


def td_dung_tier(T):
    dg = td_dung_clamp(T.get('dungeon', 0))
    st = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
    try:
        return max(1, min(10, int(TD_DUNGEONS[dg]['tiers'][st - 1])))
    except Exception:
        return 1


def td_dung_hp_mul(T):
    if not td_is_dungeon(T):
        return 1.0
    D = td_dung_info(T.get('dungeon', 0))
    k = D.get('rule_kind')
    if k in ('hp', 'both'):
        return 1.0 + float(D.get('rule_val', 0.0))
    return 1.0


def td_dung_spd_mul(T):
    if not td_is_dungeon(T):
        return 1.0
    D = td_dung_info(T.get('dungeon', 0))
    k = D.get('rule_kind')
    if k == 'spd':
        return 1.0 + float(D.get('rule_val', 0.0))
    if k == 'both':
        return 1.0 + float(D.get('rule_val2', 0.0))
    return 1.0


def td_dung_ranged_mul(T):
    if not td_is_dungeon(T):
        return 1.0
    D = td_dung_info(T.get('dungeon', 0))
    if D.get('rule_kind') == 'ranged':
        return 1.0 + float(D.get('rule_val', 0.0))
    return 1.0


def td_dung_prog_raw():
    arr = G.get('td_dung_prog')
    out = []
    for dg in range(len(TD_DUNGEONS)):
        try:
            v = int(arr[dg] or 0) if isinstance(arr, list) and dg < len(arr) else 0
        except Exception:
            v = 0
        out.append(max(0, min(TD_DUNG_STAGES, v)))
    return out


def td_dung_unlocked(dg, stage=1):
    dg = td_dung_clamp(dg)
    st = td_dung_stage_clamp(stage)
    dp = td_dung_prog_raw()
    if st == 1:
        return dg == 0 or dp[dg - 1] >= TD_DUNG_STAGES
    return dp[dg] >= st - 1


def td_dung_card_rect(dg):
    dg = td_dung_clamp(dg)
    x0 = 24 + dg * (286 + 16)
    return x0, 92, x0 + 286, 728


def td_dung_stage_rect(dg, stage):
    x0, _y0, x1, _y1 = td_dung_card_rect(dg)
    st = td_dung_stage_clamp(stage)
    sy0 = 354 + (st - 1) * 94
    return x0 + 14, sy0, x1 - 14, sy0 + 86


def td_world_short(w=None):
    wd = td_world_clamp(G.get('td_world', 0) if w is None else w)
    return TD_WORLD_DEFS[wd]['name'][:2]


def td_battle_title(T):
    if td_is_endless(T):
        wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        return '无尽试炼·%s 第%d波 · 最高%d波' % (TD_WORLD_DEFS[wd]['name'][:2], int(T.get('wave', 1) or 1), max(int(G.get('td_endless_best', 0) or 0), int(T.get('wave', 1) or 1) - 1))
    if td_is_dungeon(T):
        dg = td_dung_clamp(T.get('dungeon', 0))
        st = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
        return '副本·%s %d/%d层 · %d/%d波' % (TD_DUNGEONS[dg]['short'], st, TD_DUNG_STAGES, T.get('wave', 1), T.get('maxwave', 10))
    di = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
    wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
    _mx = td_max_level(di)
    lv = max(1, min(_mx, int(T.get('level', 1) or 1)))
    return '%s·%s %d/%d关 · 第%d/%d波' % (TD_DIFFS[di]['name'], TD_WORLD_DEFS[wd]['name'][:2], lv, _mx, T.get('wave', 1), T.get('maxwave', 10))


def td_battle_ctx_line(T):
    if td_is_endless(T):
        wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        return '无尽试炼·%s 第%d波' % (TD_WORLD_DEFS[wd]['name'], int(T.get('wave', 1) or 1))
    if td_is_dungeon(T):
        dg = td_dung_clamp(T.get('dungeon', 0))
        return '副本·%s 第%d/%d层' % (TD_DUNGEONS[dg]['name'], td_dung_stage_clamp(T.get('dstage', 1)), TD_DUNG_STAGES)
    di = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
    wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
    _mx = td_max_level(di)
    return '%s·%s 第%d/%d关' % (TD_DIFFS[di]['name'], TD_WORLD_DEFS[wd]['name'], max(1, min(_mx, int(T.get('level', 1) or 1))), _mx)


def td_world_prog_raw(diff=None):
    _di = td_diff_idx(diff)
    _mx = td_max_level(_di)
    if _di != 0:
        arr = G.get(td_diff_keys(_di)[0])
        out = []
        for i in range(TD_WORLDS):
            try:
                v = int(arr[i] or 0) if isinstance(arr, list) and i < len(arr) else 0
            except Exception:
                v = 0
            out.append(max(0, min(_mx, v)))
        return out
    arr = G.get('td_world_prog')
    old = G.get('td_prog', 1)
    out = []
    for i in range(TD_WORLDS):
        if isinstance(arr, list) and i < len(arr):
            try:
                v = int(arr[i] or 0)
            except Exception:
                v = 0
        elif i == 0:
            try:
                v = max(1, int(old or 1)) - 1
            except Exception:
                v = 0
        else:
            v = 0
        out.append(max(0, min(TD_WORLD_LEVELS, v)))
    return out



def td_grant_expert_medal(w=None):
    td_ensure_prog()
    w = td_world_clamp(G.get('td_world', 0) if w is None else w)
    arr = G.get('td_expert_medals')
    if not isinstance(arr, list):
        arr = [0] * TD_WORLDS
    while len(arr) < TD_WORLDS:
        arr.append(0)
    if int(arr[w] or 0):
        return False
    arr[w] = 1
    G['td_expert_medals'] = arr[:TD_WORLDS]
    td_funds_add(300)
    return True


def td_expert_medal_count():
    arr = G.get('td_expert_medals') or []
    return sum(1 for i in range(TD_WORLDS) if isinstance(arr, list) and i < len(arr) and int(arr[i] or 0))


def td_is_endless(T):
    return bool(T) and T.get('mode') == 'endless'


def td_endless_wave_list(w, world=0):
    w = max(1, int(w or 1))
    wd = td_world_clamp(world)
    base = td_wave_list(1 + ((w - 1) % 12), 25, 25, wd, 0)
    mult = min(3, 1 + max(0, w - 12) // 8)
    out = []
    for j in range(mult):
        for (t, tp, row) in base:
            out.append((t + j * 2.4, tp, row))
    if w % 5 == 0:
        out.append((0.8, 'boss', (w // 5) % TD_ROWS))
        out.append((1.8, td_world_special(wd), (w // 5 + 2) % TD_ROWS))
    out.sort(key=lambda q: q[0])
    return out


def td_world_unlocked(w=None, diff=None):
    td_ensure_prog()
    if w is None:
        w = G.get('td_world', 0)
    w = td_world_clamp(w)
    return min(td_max_level(diff), td_world_prog_raw(diff)[w] + 1)


def td_world_done(w=None, diff=None):
    td_ensure_prog()
    if w is None:
        w = G.get('td_world', 0)
    return td_world_prog_raw(diff)[td_world_clamp(w)] >= td_max_level(diff)


def td_world_reward_kind(w=None):
    return td_world_info(w)['reward']


def td_world_reward_label(w=None):
    w = td_world_clamp(G.get('td_world', 0) if w is None else w)
    return TD_DEFS[TD_WORLD_DEFS[w]['reward']]['name']


def td_world_reward_claimed(w=None, diff=None):
    td_ensure_prog()
    w = td_world_clamp(G.get('td_world', 0) if w is None else w)
    arr = G.get(td_diff_keys(diff)[1])
    return bool(isinstance(arr, list) and w < len(arr) and int(arr[w] or 0))


def td_world_maxwave(level=1):
    try:
        lv = max(1, min(TD_LEVELS, int(level or 1)))
    except Exception:
        lv = 1
    return min(12, 4 + lv)


def td_world_scale(world=0, level=1):
    wd = td_world_clamp(world)
    try:
        lv = max(1, min(TD_LEVELS, int(level or 1)))
    except Exception:
        lv = 1
    lv_mul = 1.0 + 0.20 * (lv - 1) * max(0.45, 1.0 - (lv - 1) / 55.0)
    wd_mul = 1.0 + 0.16 * wd
    return lv_mul * wd_mul


def td_world_rule(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return TD_WORLD_RULES[wd]


def td_world_rule_text(w=None):
    r = td_world_rule(w)
    return '%s（%s）' % (r['name'], r['desc'])


def td_world_gold_bonus(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 40 if wd == 0 else 0


def td_world_enemy_spd_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 0.88 if wd == 1 else 1.0


def td_world_blast_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 1.20 if wd == 2 else 1.0


def td_world_spd_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 1.10 if wd == 3 else 1.0


def td_world_cost_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 0.90 if wd == 4 else 1.0


def td_build_cost(kind, w=None):
    if kind not in TD_DEFS:
        return 0
    return max(1, int(round(TD_DEFS[kind]['cost'] * td_world_cost_mul(w))))


def td_world_start_energy(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 1 if wd == 5 else 0


def td_world_enemy_hp_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 0.92 if wd == 6 else 1.0


def td_world_prod_mul(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 1.15 if wd == 7 else 1.0


def td_world_kill_funds(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 3 if wd == 8 else 0


def td_world_wave_gold(w=None):
    wd = td_world_clamp(w if w is not None else G.get('td_world', 0))
    return 30 if wd == 9 else 0


def td_grant_world_reward(w=None, diff=None):
    di = td_diff_idx(diff)
    arrk = td_diff_keys(di)[1]
    w = td_world_clamp(G.get('td_world', 0) if w is None else w)
    arr = G.get(arrk)
    if not isinstance(arr, list):
        arr = [0] * TD_WORLDS
    while len(arr) < TD_WORLDS:
        arr.append(0)
    if int(arr[w] or 0):
        return None
    arr[w] = 1
    G[arrk] = arr[:TD_WORLDS]
    rk = TD_WORLD_DEFS[w]['reward']
    lvmap = G.get('td_level')
    if not isinstance(lvmap, dict):
        lvmap = {}
        G['td_level'] = lvmap
    nm = TD_DEFS[rk]['name']
    pfx = '第12关%s奖励' % td_diff_word(di)
    if int(lvmap.get(rk, 0) or 0) < 1:
        lvmap[rk] = 1
        return {'kind': rk, 'name': nm, 'unlocked': True, 'shards': 0,
                'msg': '%s：解锁防御设施「%s」★1！' % (pfx, nm)}
    sb = G.get('td_shards_by')
    if not isinstance(sb, dict):
        sb = {k: 0 for k in TD_CARDS}
        G['td_shards_by'] = sb
    sb[rk] = int(sb.get(rk, 0) or 0) + 10
    G['td_shards'] = sum(int(sb.get(k, 0) or 0) for k in TD_CARDS)
    return {'kind': rk, 'name': nm, 'unlocked': False, 'shards': 10,
            'msg': '%s：%s已拥有，转化为碎片×10！' % (pfx, nm)}


def td_prog_need_ensure():
    if (not G.get('td_unlock_v2')) or int(G.get('td_fac_rev', 0) or 0) != 2 or (not isinstance(G.get('td_level'), dict)) or len(G['td_level']) < len(TD_CARDS):
        return True
    if (not isinstance(G.get('td_shards_by'), dict)) or len(G['td_shards_by']) < len(TD_CARDS):
        return True
    for _k in ('td_world_prog', 'td_world_rewards', 'td_world_prog_hard', 'td_world_rewards_hard',
               'td_world_prog_expert', 'td_world_rewards_expert', 'td_expert_medals'):
        if not isinstance(G.get(_k), list):
            return True
    return False


def td_ensure_prog():
    if not isinstance(G.get('td_shards_by'), dict):
        old = int(G.get('td_shards', 0) or 0)
        if old > 0:
            base = old // len(TD_CARDS)
            rem = old % len(TD_CARDS)
            G['td_shards_by'] = {k: base + (1 if i < rem else 0) for i, k in enumerate(TD_CARDS)}
        else:
            G['td_shards_by'] = {k: 0 for k in TD_CARDS}
    for k in TD_CARDS:
        G['td_shards_by'][k] = max(0, int(G['td_shards_by'].get(k, 0)))
    G['td_shards'] = sum(G['td_shards_by'].values())
    G.setdefault('td_prog', 1)
    G.setdefault('td_level', {})
    if not G.get('td_unlock_v2'):
        for k in TD_CARDS:
            G['td_level'].setdefault(k, 1)
        G['td_unlock_v2'] = 1
    else:
        for k in TD_CARDS:
            G['td_level'].setdefault(k, 1 if (k not in TD_ORIG_SET or k in ('trap', 'onegun', 'depot')) else 0)
    if int(G.get('td_fac_rev', 0) or 0) != 2:
        _ks = set(TD_CARDS)
        for _dn in ('td_level', 'td_shards_by', 'td_skins_by', 'td_skin_worn'):
            _dd = G.get(_dn)
            if isinstance(_dd, dict):
                for _dk in list(_dd.keys()):
                    if _dk not in _ks:
                        _dd.pop(_dk, None)
        for _nk in TD_CARDS:
            G['td_level'].setdefault(_nk, 1)
            G['td_shards_by'].setdefault(_nk, 0)
        if not isinstance(G.get('td_skins_by'), dict):
            G['td_skins_by'] = {}
        if not isinstance(G.get('td_skin_worn'), dict):
            G['td_skin_worn'] = {}
        for _nk in TD_CARDS:
            G['td_skins_by'].setdefault(_nk, 0)
            G['td_skin_worn'].setdefault(_nk, 0)
        G['td_deck'] = [k for k in (G.get('td_deck') or []) if k in _ks]
        G['td_shards'] = sum(int(G['td_shards_by'].get(k, 0) or 0) for k in TD_CARDS)
        G['td_fac_rev'] = 2
    _wp_old = G.get('td_prog', 1)
    _warr = G.get('td_world_prog')
    if not isinstance(_warr, list):
        _wp = [0] * TD_WORLDS
        try:
            _wp[0] = max(0, min(TD_WORLD_LEVELS, int(_wp_old or 1) - 1))
        except Exception:
            _wp[0] = 0
    else:
        _wp = []
        for _wi in range(TD_WORLDS):
            try:
                _wv = int(_warr[_wi] or 0) if _wi < len(_warr) else 0
            except Exception:
                _wv = 0
            _wp.append(max(0, min(TD_WORLD_LEVELS, _wv)))
    G['td_world_prog'] = _wp
    G['td_world'] = td_world_clamp(G.get('td_world', 0))
    _wr = G.get('td_world_rewards')
    _wrn = []
    for _wi in range(TD_WORLDS):
        try:
            _wrn.append(1 if (isinstance(_wr, list) and _wi < len(_wr) and int(_wr[_wi] or 0)) else 0)
        except Exception:
            _wrn.append(0)
    G['td_world_rewards'] = _wrn
    _wharr = G.get('td_world_prog_hard')
    _wh = []
    for _wi in range(TD_WORLDS):
        try:
            _wv = int(_wharr[_wi] or 0) if isinstance(_wharr, list) and _wi < len(_wharr) else 0
        except Exception:
            _wv = 0
        _wh.append(max(0, min(TD_WORLD_LEVELS, _wv)))
    G['td_world_prog_hard'] = _wh
    _wrhr = G.get('td_world_rewards_hard')
    _wrh = []
    for _wi in range(TD_WORLDS):
        try:
            _wrh.append(1 if (isinstance(_wrhr, list) and _wi < len(_wrhr) and int(_wrhr[_wi] or 0)) else 0)
        except Exception:
            _wrh.append(0)
    G['td_world_rewards_hard'] = _wrh
    _wparr = G.get('td_world_prog_expert')
    _wpe = []
    _mx_ex = td_max_level(2)
    for _wi in range(TD_WORLDS):
        try:
            _wv = int(_wparr[_wi] or 0) if isinstance(_wparr, list) and _wi < len(_wparr) else 0
        except Exception:
            _wv = 0
        _wpe.append(max(0, min(_mx_ex, _wv)))
    G['td_world_prog_expert'] = _wpe
    _wrer = G.get('td_world_rewards_expert')
    _wre = []
    for _wi in range(TD_WORLDS):
        try:
            _wre.append(1 if (isinstance(_wrer, list) and _wi < len(_wrer) and int(_wrer[_wi] or 0)) else 0)
        except Exception:
            _wre.append(0)
    G['td_world_rewards_expert'] = _wre
    _wmed = G.get('td_expert_medals')
    _wmn = []
    for _wi in range(TD_WORLDS):
        try:
            _wmn.append(1 if (isinstance(_wmed, list) and _wi < len(_wmed) and int(_wmed[_wi] or 0)) else 0)
        except Exception:
            _wmn.append(0)
    G['td_expert_medals'] = _wmn
    G['td_endless_best'] = max(0, int(G.get('td_endless_best', 0) or 0))
    G['td_lite'] = 1 if G.get('td_lite', 0) else 0
    G['td_diff'] = td_diff_idx()
    G['td_dung_prog'] = td_dung_prog_raw()
    for _wi in range(TD_WORLDS):
        if _wp[_wi] >= TD_WORLD_REWARD_LEVEL and not _wrn[_wi]:
            td_grant_world_reward(_wi, 0)
        if _wh[_wi] >= TD_WORLD_REWARD_LEVEL and not _wrh[_wi]:
            td_grant_world_reward(_wi, 1)
        if _wpe[_wi] >= TD_WORLD_REWARD_LEVEL and not _wre[_wi]:
            td_grant_world_reward(_wi, 2)
    _wc = G['td_world_prog'][G['td_world']]
    G['td_prog'] = min(TD_LEVELS, (_wc + 1) if _wc < TD_WORLD_LEVELS else TD_LEVELS)
    G['td_deck_lv'] = max(0, min(TD_DECK_CAP - TD_DECK_BASE, int(G.get('td_deck_lv', 0) or 0)))
    G['td_energy_lv'] = max(0, min(TD_ENERGY_CAP - TD_ENERGY_BASE, int(G.get('td_energy_lv', 0) or 0)))
    G['td_carts'] = max(0, min(TD_CART_CAP, int(G.get('td_carts', 0) or 0)))
    G['td_start_lv'] = max(0, min(len(TD_START_GOLD_TIERS) - 1, int(G.get('td_start_lv', 0) or 0)))
    _dmx = TD_DECK_BASE + max(0, min(TD_DECK_CAP - TD_DECK_BASE, int(G.get('td_deck_lv', 0) or 0)))
    _unlocked = [k for k in TD_CARDS_ORDER if int(G['td_level'].get(k, 0) or 0) >= 1]
    _dk = G.get('td_deck')
    if not isinstance(_dk, list):
        _dk = []
    _nd = []
    _had_locked = False
    for _k in _dk:
        if _k in _unlocked and _k not in _nd and len(_nd) < _dmx:
            _nd.append(_k)
        elif _k not in _unlocked:
            _had_locked = True
    if _had_locked or not _nd:
        for _k in _unlocked:
            if len(_nd) >= _dmx:
                break
            if _k not in _nd:
                _nd.append(_k)
    if not _nd:
        _nd = list(_unlocked[:1] or TD_CARDS[:1])
    if int(G['td_level'].get('depot', 0) or 0) >= 1 and not any(_k in TD_PRODUCERS for _k in _nd):
        if 'onegun' in _nd:
            _nd[_nd.index('onegun')] = 'depot'
        elif len(_nd) < _dmx:
            _nd.append('depot')
        elif _nd:
            _nd[-1] = 'depot'
    G['td_deck'] = _nd
    if 'td_funds' not in G:
        G['td_funds'] = 200
    G['td_funds'] = max(0, int(G.get('td_funds', 0) or 0))
    if not isinstance(G.get('td_skins_by'), dict):
        G['td_skins_by'] = {}
    if not isinstance(G.get('td_skin_worn'), dict):
        G['td_skin_worn'] = {}
    for _k in TD_CARDS:
        _mk = int(G['td_skins_by'].get(_k, 0) or 0)
        _wk = int(G['td_skin_worn'].get(_k, 0) or 0)
        if _mk < 0 or _mk > 7:
            _mk = 0
        if _wk:
            _mk = _mk or 1
            if not (_mk & (1 << min(TD_SKIN_COUNT - 1, _wk - 1))):
                _wk = 1 if (_mk & 1) else 0
        G['td_skins_by'][_k] = _mk
        G['td_skin_worn'][_k] = _wk


TD_SKINS = {
    'mg': {'name': '黄金机枪', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：狂暴弹链持续与伤害+30%'},
    'mortar': {'name': '熔岩重炮', 'price': 120, 'col': '#ff7a3c', 'desc': '大招强化：急速炮击持续与威力+30%'},
    'wall': {'name': '翡翠壁垒', 'price': 120, 'col': '#5fe07a', 'desc': '大招强化：荆棘护盾无敌更久、回复更多'},
    'barracks': {'name': '海军陆战队', 'price': 120, 'col': '#5fa8ff', 'desc': '大招强化：火力支援持续与射速+30%'},
    'watch': {'name': '鹰眼特工', 'price': 120, 'col': '#c9a2ff', 'desc': '大招强化：信号干扰持续更久、减速更强'},
    'hospital': {'name': '天使白衣', 'price': 120, 'col': '#8fe3f0', 'desc': '大招强化：战地空投修复更多、指挥部+30'},
    'missile': {'name': '雷霆紫电', 'price': 120, 'col': '#e08aff', 'desc': '大招强化：导弹雨伤害与爆炸范围+30%'},
    'flamer': {'name': '赤焰战甲', 'price': 120, 'col': '#ff6a3c', 'desc': '大招强化：火海持续更久、灼烧更强'},
    'laser': {'name': '星辉棱镜', 'price': 120, 'col': '#5fe8ff', 'desc': '大招强化：超载射线威力+30%'},
    'tesla': {'name': '紫雷线圈', 'price': 120, 'col': '#c9b0ff', 'desc': '大招强化：雷暴弹射更多、伤害更高'},
    'sniper': {'name': '暗夜猎手', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：斩首伤害+40%'},
    'icetower': {'name': '霜华雪冠', 'price': 120, 'col': '#8fe3f0', 'desc': '大招强化：冰封千里减速更强更久'},
    'cannon': {'name': '钢铁重装', 'price': 120, 'col': '#d9a066', 'desc': '大招强化：重炮轰击范围+30%'},
    'minigun': {'name': '狂热枪手', 'price': 120, 'col': '#9be37a', 'desc': '大招强化：枪林弹雨持续更久'},
    'bunker': {'name': '钢铁要塞', 'price': 120, 'col': '#b9c9d8', 'desc': '大招强化：堡垒加固无敌与反伤更久'},
    'minefield': {'name': '烈焰雷阵', 'price': 120, 'col': '#ff9a5a', 'desc': '大招强化：雷海爆炸范围+30%'},
    'signal': {'name': '天眼雷达', 'price': 120, 'col': '#8fd0ff', 'desc': '大招强化：雷达增幅攻速与持续更强'},
    'artillery': {'name': '赤龙火箭', 'price': 120, 'col': '#ffb066', 'desc': '大招强化：万箭齐发威力与范围+30%'},
    'drone': {'name': '蜂群指挥官', 'price': 120, 'col': '#8fe37a', 'desc': '大招强化：无人机群伤害+30%'},
    'trap': {'name': '连环爆破', 'price': 120, 'col': '#ffcf4a', 'desc': '大招强化：定点爆破威力与范围+30%'},
    'onegun': {'name': '连环重炮', 'price': 120, 'col': '#ff8a5a', 'desc': '大招强化：定点轰炸威力与范围+30%'},
    'depot': {'name': '黄金补给站', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
    'oilfield': {'name': '黄金油田', 'price': 120, 'col': '#ffb066', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
    'factory': {'name': '金牌兵工厂', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
    'exchange': {'name': '黄金交易所', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
    'armory': {'name': '烈焰兵工厂', 'price': 120, 'col': '#ff7a3c', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
    'treasury': {'name': '黄金国库', 'price': 120, 'col': '#ffd35a', 'desc': '大招强化：紧急补给收益+30%、增产持续+50%'},
}
_TD_SKIN_EXTRA = {
    'mg': [('夜枭迷彩', '#5fe0c0', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('炽焰枪管', '#ff8a4c', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'mortar': [('沙暴重炮', '#e0c070', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('远程榴炮', '#8fd0ff', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'wall': [('玄铁壁垒', '#b9c9d8', '耐久强化：沙袋耐久+35%', {'hp': 0.35}), ('尖刺荆棘', '#ff8a7a', '反伤强化：反伤+50%、耐久+15%', {'refl': 0.5, 'hp': 0.15})],
    'barracks': [('钢铁营房', '#a8c8d8', '耐久强化：兵营耐久+30%', {'hp': 0.30}), ('精锐教官', '#ffd35a', '普攻强化：驻守步兵伤害+25%', {'dmg': 0.25})],
    'watch': [('金鹰哨塔', '#ffe27a', '光环强化：相邻增伤光环+10%', {'aura': 0.10}), ('铁壁哨所', '#b9c9d8', '耐久强化：瞭望塔耐久+35%', {'hp': 0.35})],
    'hospital': [('坚固医疗站', '#8fe3b4', '耐久强化：医院耐久+30%', {'hp': 0.30}), ('战地急救队', '#ffb0b0', '治疗强化：修理效率+30%', {'aura': 0.30})],
    'missile': [('钴蓝导弹', '#5fa8ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('战术核弹', '#ffd35a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'flamer': [('蓝焰喷火', '#5fb8ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('长管喷枪', '#ffe27a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'laser': [('赤红激光', '#ff6a6a', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('广域棱镜', '#c9a2ff', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'tesla': [('金色线圈', '#ffd35a', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('雷云塔', '#8fd0ff', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'sniper': [('血色狙击', '#ff6a6a', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('鹰眼高塔', '#8fe37a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'icetower': [('极光冰晶', '#c9a2ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('霜环冰塔', '#5fe0ff', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'cannon': [('白银榴弹', '#d8e6f2', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('远程加农', '#8fe37a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'minigun': [('蓝火加特林', '#5fb8ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('长管机枪阵', '#ffd35a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'bunker': [('钢铁穹顶', '#8fd0ff', '耐久强化：碉堡耐久+35%', {'hp': 0.35}), ('机枪暗堡', '#ffd35a', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15})],
    'minefield': [('寒霜雷阵', '#8fe3f0', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('广域雷区', '#c9a2ff', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'signal': [('极速电波', '#ffe27a', '光环强化：相邻攻速光环+8%', {'aura': 0.08}), ('装甲雷达', '#b9c9d8', '耐久强化：雷达站耐久+35%', {'hp': 0.35})],
    'artillery': [('紫电火箭', '#c9a2ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('远火营', '#8fe37a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'drone': [('夜袭蜂群', '#c9a2ff', '普攻强化：伤害+25%、射速+15%', {'dmg': 0.25, 'spd': 0.15}), ('远航无人机', '#ffd35a', '普攻强化：射程+15%、伤害+15%', {'dmg': 0.15, 'range': 0.15})],
    'trap': [('烈焰爆坑', '#ff7a3c', '爆炸强化：伤害+25%、范围+15%', {'dmg': 0.25, 'range': 0.15}), ('寒霜陷阱', '#8fe3f0', '控制强化：减速时间+1秒', {'slow': 1.0})],
    'onegun': [('烈焰炮楼', '#ff7a3c', '爆炸强化：伤害+25%、范围+15%', {'dmg': 0.25, 'range': 0.15}), ('寒霜炮楼', '#8fe3f0', '控制强化：爆炸冰冻敌人1.5秒', {'slow': 1.5})],
    'depot': [('空投迷彩', '#5fe07a', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('钢铁补给', '#8fd0ff', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
    'oilfield': [('深海钻井', '#5fb8ff', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('黑金喷井', '#ffd35a', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
    'factory': [('流水线涂装', '#8fe37a', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('军工重镇', '#8fd0ff', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
    'exchange': [('战时商队', '#8fe3b4', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('军贸枢纽', '#c9a2ff', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
    'armory': [('极夜军工', '#8fd0ff', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('全速产线', '#ffd35a', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
    'treasury': [('战时金库', '#c9a2ff', '产出强化：军费产出+25%、间隔-15%', {'prod': 0.25, 'pspd': 0.15}), ('复利中心', '#8fe37a', '收益强化：军费产出+15%、大招+20%', {'prod': 0.15, 'ult_dmg': 1.2})],
}
_TD_SKINS_TMP = {}
for _k in TD_CARDS:
    _base = dict(TD_SKINS[_k])
    _base['eff'] = {'ult_dmg': 1.3, 'ult_dur': 1.5}
    _base['price'] = 120
    _lst = [_base]
    for _ni, (_nm, _cl, _ds, _ef) in enumerate(_TD_SKIN_EXTRA[_k]):
        _lst.append({'name': _nm, 'price': 150 + _ni * 30, 'col': _cl, 'desc': _ds, 'eff': _ef})
    _TD_SKINS_TMP[_k] = _lst
TD_SKINS = _TD_SKINS_TMP
TD_SKIN_COUNT = 3


def td_skin_mask(kind):
    td_ensure_prog()
    return int((G.get('td_skins_by') or {}).get(kind, 0) or 0)


def td_skin_owned(kind, idx=None):
    td_ensure_prog()
    _m = int((G.get('td_skins_by') or {}).get(kind, 0) or 0)
    if idx is None:
        return bool(_m)
    return bool(_m & (1 << int(idx)))


def td_skin_worn_idx(kind):
    if (not G.get('td_unlock_v2')) or (not isinstance(G.get('td_level'), dict)) or len(G['td_level']) < len(TD_CARDS) or (not isinstance(G.get('td_shards_by'), dict)):
        td_ensure_prog()
    if kind not in TD_CARDS:
        return -1
    _w = int((G.get('td_skin_worn') or {}).get(kind, 0) or 0)
    if _w <= 0:
        return -1
    _idx = _w - 1
    if _idx >= len(TD_SKINS.get(kind, [])) or not td_skin_owned(kind, _idx):
        return -1
    return _idx


def td_skin_worn_idx_fast(kind):
    _w = int((G.get('td_skin_worn') or {}).get(kind, 0) or 0)
    if _w <= 0 or kind not in TD_CARDS:
        return -1
    _i = _w - 1
    _m = int((G.get('td_skins_by') or {}).get(kind, 0) or 0)
    if _i >= len(TD_SKINS.get(kind, ())) or not (_m & (1 << _i)):
        return -1
    return _i


def td_skin_worn(kind):
    return td_skin_worn_idx(kind) >= 0


_TD_TRAIL_CACHE = {}


def td_skin_trail(kind):
    wi = td_skin_worn_idx_fast(kind)
    if wi < 0:
        _nm = TD_NEW_META.get(kind)
        if _nm is None:
            return None
        _nk = ('new', kind)
        _nc = _TD_TRAIL_CACHE.get(_nk)
        if _nc is not None:
            return _nc
        _base = _nm['col']
        _nc = (td_col_mix(_base, '#0a1018', 0.55), _nm['acc'], td_col_mix(_nm['alt'], '#ffffff', 0.35))
        _TD_TRAIL_CACHE[_nk] = _nc
        return _nc
    _key = (kind, wi, int((G.get('td_skin_worn') or {}).get(kind, 0) or 0), int((G.get('td_skins_by') or {}).get(kind, 0) or 0))
    _c = _TD_TRAIL_CACHE.get(_key)
    if _c is not None:
        return _c
    c = TD_SKINS[kind][wi]['col']
    _c = (td_col_mix(c, '#0a1018', 0.55), c, td_col_mix(c, '#ffffff', 0.62))
    _TD_TRAIL_CACHE[_key] = _c
    return _c


def td_skin_eff(kind):
    _i = td_skin_worn_idx(kind)
    if _i < 0:
        return {}
    try:
        return dict(TD_SKINS[kind][_i].get('eff') or {})
    except Exception:
        return {}


def td_skin_toggle(kind, idx=0):
    td_ensure_prog()
    if kind not in TD_CARDS or not td_skin_owned(kind, idx):
        return False
    if td_skin_worn_idx(kind) == idx:
        G['td_skin_worn'][kind] = 0
    else:
        G['td_skin_worn'][kind] = int(idx) + 1
    return True


def td_funds_get():
    td_ensure_prog()
    return max(0, int(G.get('td_funds', 0)))


def td_funds_add(n):
    td_ensure_prog()
    G['td_funds'] = max(0, int(G.get('td_funds', 0)) + int(n))
    return G['td_funds']


TD_GACHA_COST = 30
TD_GACHA_TEN_COST = 270
TD_SHOP_PACK = 5
TD_SHOP_COST = 90


def td_gacha_draw(n):
    td_ensure_prog()
    n = 10 if int(n) >= 10 else 1
    cost = TD_GACHA_TEN_COST if n == 10 else TD_GACHA_COST
    if td_funds_get() < cost:
        return None
    td_funds_add(-cost)
    out = []
    for _ in range(n):
        kind = td_rand_card_kind()
        r = random.random()
        if r < 0.60:
            cnt = random.randint(1, 2)
        elif r < 0.90:
            cnt = random.randint(3, 4)
        elif r < 0.98:
            cnt = random.randint(5, 6)
        else:
            cnt = random.randint(8, 10)
        td_shard_add(kind, cnt)
        out.append({'kind': kind, 'n': cnt})
    return out


def td_gacha_do(T, n):
    n = 10 if int(n) >= 10 else 1
    out = td_gacha_draw(n)
    if out is None:
        T['gacha_msg'] = '经费不足：需要 %d 经费（当前 %d）' % (TD_GACHA_TEN_COST if n == 10 else TD_GACHA_COST, td_funds_get())
    else:
        T['gacha_res'] = out
        T['gacha_msg'] = '抽奖消耗 %d 经费 · 获得 %d 枚碎片' % (TD_GACHA_TEN_COST if n == 10 else TD_GACHA_COST, sum(o['n'] for o in out))
        td_snd('win', 0.2)
    if T.get('screen') == 'gacha':
        td_draw_gacha(T)
    return out


def td_shop_buy(kind, idx=0):
    td_ensure_prog()
    if kind not in TD_CARDS:
        return False
    if idx < 0 or idx >= len(TD_SKINS[kind]):
        return False
    if td_skin_owned(kind, idx):
        return False
    _pf = TD_SKINS[kind][idx]['price']
    if td_funds_get() < _pf:
        return False
    td_funds_add(-_pf)
    G['td_skins_by'][kind] = td_skin_mask(kind) | (1 << int(idx))
    return True


def td_shop_do(T, kind, idx=0):
    td_ensure_prog()
    if kind not in TD_CARDS:
        return
    _sk = TD_SKINS[kind][idx]
    if td_skin_owned(kind, idx):
        T['shop_msg'] = '已拥有装扮：%s（可到图鉴详情穿戴）' % _sk['name']
    elif td_shop_buy(kind, idx):
        T['shop_msg'] = '购买成功：%s（剩余经费 %d）· 到图鉴详情穿戴' % (_sk['name'], td_funds_get())
        td_snd('click', 0.05)
    else:
        T['shop_msg'] = '经费不足：需要 %d 经费（当前 %d）' % (_sk['price'], td_funds_get())
    if T.get('screen') == 'shop':
        td_draw_shop(T)


def td_shard_get(kind):
    _sb = G.get('td_shards_by')
    if not isinstance(_sb, dict) or len(_sb) < len(TD_CARDS) or not G.get('td_unlock_v2'):
        td_ensure_prog()
        _sb = G['td_shards_by']
    return int(_sb.get(kind, 0))


def td_shard_add(kind, n):
    td_ensure_prog()
    if kind not in TD_CARDS:
        kind = td_rand_card_kind()
    G['td_shards_by'][kind] = int(G['td_shards_by'].get(kind, 0)) + int(n)
    G['td_shards'] = sum(G['td_shards_by'].values())
    return G['td_shards_by'][kind]


def td_shard_try_pay(kind, n):
    td_ensure_prog()
    if int(G['td_shards_by'].get(kind, 0)) < n:
        return False
    G['td_shards_by'][kind] = int(G['td_shards_by'].get(kind, 0)) - n
    G['td_shards'] = sum(G['td_shards_by'].values())
    return True


def td_shard_total():
    if td_prog_need_ensure():
        td_ensure_prog()
    return sum(G['td_shards_by'].values())


TD_SYNTH_COST = 3
TD_SYNTH_DIST = (
    (75.0, 22.0, 3.0, 0.0, 0.0),
    (35.0, 45.0, 17.0, 3.0, 0.0),
    (10.0, 28.0, 40.0, 18.0, 4.0),
    (0.0, 10.0, 30.0, 45.0, 15.0),
    (0.0, 0.0, 15.0, 45.0, 40.0),
)


def td_synth_pick_list(T):
    pk = T.get('synth_pick')
    if not isinstance(pk, list):
        pk = []
    pk = [k for k in pk if k in TD_CARDS][:TD_SYNTH_COST]
    T['synth_pick'] = pk
    return pk


TD_SYNTH_ADV_COST = 80
TD_SYNTH_ADV_TOP = (0.0, 0.0, 0.08, 0.32, 0.60)


def td_synth_probs(picks, adv=False):
    if not picks:
        raw0 = [v / 100.0 for v in TD_SYNTH_DIST[0]]
    else:
        q = sum(TD_RARITY.get(k, 1) for k in picks) / float(len(picks))
        q = max(1.0, min(5.0, q + (0.8 if adv else 0.0)))
        lo = int(math.floor(q))
        hi = min(5, lo + 1)
        f = q - lo
        a = TD_SYNTH_DIST[lo - 1]
        b = TD_SYNTH_DIST[hi - 1]
        raw0 = [max(0.0, (a[i] * (1.0 - f) + b[i] * f) / 100.0) for i in range(5)]
    if adv:
        raw = [0.72 * raw0[i] + 0.28 * TD_SYNTH_ADV_TOP[i] for i in range(5)]
    else:
        raw = list(raw0)
    tot = sum(raw) or 1.0
    return tuple(x / tot for x in raw)


def td_synth_roll(picks, rng=None, adv=False):
    rng = rng or random
    probs = td_synth_probs(picks, adv=adv)
    x = rng.random()
    rr = 5
    acc = 0.0
    for i, pr in enumerate(probs):
        acc += pr
        if x < acc:
            rr = i + 1
            break
    pool = [k for k in TD_CARDS_ORDER if TD_RARITY.get(k, 1) == rr]
    if not pool:
        pool = list(TD_CARDS_ORDER)
    w = [5.0 if k in TD_ORIG_SET else 1.0 for k in pool]
    x2 = rng.random() * sum(w)
    acc2 = 0.0
    for k, wi in zip(pool, w):
        acc2 += wi
        if x2 < acc2:
            return k
    return pool[-1]


def td_synth_check(picks):
    td_ensure_prog()
    if not isinstance(picks, (list, tuple)) or len(picks) != TD_SYNTH_COST:
        return False, '需要选择 %d 张碎片作为材料（当前 %d 张）' % (TD_SYNTH_COST, len(picks) if isinstance(picks, (list, tuple)) else 0)
    need = {}
    for k in picks:
        if k not in TD_CARDS:
            return False, '材料碎片不存在'
        need[k] = need.get(k, 0) + 1
    for k, n in need.items():
        have = int(G['td_shards_by'].get(k, 0) or 0)
        if have < n:
            return False, '材料不足：%s仅有 %d 张，本次需要 %d 张' % (TD_SHARDS[k], have, n)
    return True, ''


def td_synth_mats_label(picks):
    order = []
    cnt = {}
    for k in picks:
        if k not in cnt:
            order.append(k)
            cnt[k] = 0
        cnt[k] += 1
    return ' + '.join('%s×%d' % (TD_SHARDS[k], cnt[k]) for k in order)


def td_synth_do(picks, adv=False):
    ok, msg = td_synth_check(picks)
    if not ok:
        return False, msg, None
    if adv:
        _fd = td_funds_get()
        if _fd < TD_SYNTH_ADV_COST:
            return False, '高级合成需要 %d 经费（当前仅 %d 经费）' % (TD_SYNTH_ADV_COST, _fd), None
        td_funds_add(-TD_SYNTH_ADV_COST)
    picks = list(picks)
    for k in picks:
        G['td_shards_by'][k] = int(G['td_shards_by'].get(k, 0) or 0) - 1
    res = td_synth_roll(picks, adv=adv)
    G['td_shards_by'][res] = int(G['td_shards_by'].get(res, 0) or 0) + 1
    G['td_shards'] = sum(int(v or 0) for v in G['td_shards_by'].values())
    _tag = ('高级合成（消耗%d经费）' % TD_SYNTH_ADV_COST) if adv else '普通合成'
    return True, '%s成功：消耗 %s → 随机获得 1 张%s（%s）！' % (_tag, td_synth_mats_label(picks), TD_SHARDS[res], TD_RARITY_NAMES[TD_RARITY[res]]), res


def td_skill_short(kind, star):
    t = td_skill_desc(kind, star).replace('（5阶觉醒）', '')
    return t if len(t) <= 14 else t[:13] + '…'


def td_skill_desc(kind, star):
    if star < 1:
        return '未解锁：在图鉴升阶后可在战斗中使用'
    _sf = TD_SKILL_FULL[kind]
    if star < 2:
        return '★1 ' + _sf[0]
    if star < 3:
        return '★2 ' + _sf[1] + '（3阶增强）'
    if star < 5:
        return '★3 ' + _sf[2] + '（5阶觉醒）'
    return '★5 ' + _sf[4]


def td_cell(col, row):
    return TD_GX0 + col * TD_GW + TD_GW / 2.0, TD_FY0 + row * TD_LH + TD_LH / 2.0


def td_tile_at(x, y):
    if x < TD_GX0 or x >= TD_GX0 + TD_COLS * TD_GW:
        return None
    if y < TD_FY0 or y >= TD_FY0 + TD_ROWS * TD_LH:
        return None
    return int((x - TD_GX0) // TD_GW), int((y - TD_FY0) // TD_LH)


def td_fx(T, kind, x, y, txt='', dur=0.6, r=20.0):
    if kind == 'ring' and td_set_get('lite'):
        return
    T['fx'].append({'kind': kind, 'x': x, 'y': y, 'txt': txt, 't': 0.0, 'dur': dur, 'r': r})


def td_set_get(name):
    if name == 'sfx':
        return 1 if G.get('td_sfx', 1) else 0
    if name == 'dmgnum':
        return 1 if G.get('td_dmgnum', 1) else 0
    if name == 'lite':
        return 1 if G.get('td_lite', 0) else 0
    return 0


def td_set_toggle(name):
    if name == 'sfx':
        G['td_sfx'] = 0 if G.get('td_sfx', 1) else 1
    elif name == 'dmgnum':
        G['td_dmgnum'] = 0 if G.get('td_dmgnum', 1) else 1
    elif name == 'lite':
        G['td_lite'] = 0 if G.get('td_lite', 0) else 1
        return True
    else:
        return False
    return True


def td_snd(name, gap=0.05):
    if not td_set_get('sfx'):
        return
    try:
        play_snd(name, gap)
    except Exception:
        pass


def td_set_dmg(T, x, y, n, col='#ffffff'):
    if not td_set_get('dmgnum') or td_set_get('lite'):
        return
    n = int(round(n or 0))
    if n <= 0:
        return
    fx = T.setdefault('fx', [])
    for f in reversed(fx):
        if f.get('kind') == 'dmg' and f.get('t', 0.0) < 0.12 and abs(f['x'] - x) < 20 and abs(f['y'] - y) < 20:
            f['val'] = f.get('val', 0) + n
            f['txt'] = '-%d' % f['val']
            return
    if sum(1 for f in fx if f.get('kind') == 'dmg') >= 24:
        return
    fx.append({'kind': 'dmg', 'x': x + random.uniform(-8, 8), 'y': y - 22, 'txt': '-%d' % n, 'val': n, 't': 0.0, 'dur': 0.55, 'col': col})


def td_big_waves(T):
    if td_is_endless(T):
        return [5]
    mw = max(1, int(T.get('maxwave', 10) or 10))
    out = list(range(5, mw + 1, 5))
    if mw not in out:
        out.append(mw)
    return out


def td_is_big_wave(T, w=None):
    try:
        w = int(w if w is not None else T.get('wave', 1))
    except Exception:
        w = 1
    if td_is_endless(T):
        return w > 0 and w % 5 == 0
    return w in td_big_waves(T)


def td_wave_clear_frac(T):
    if T.get('state') == 'win':
        return 1.0
    if T.get('state') == 'prep':
        return 0.0
    total = int(T.get('wave_total', 0) or 0)
    sp = T.get('spawns') or []
    en = T.get('enemies') or []
    if total <= 0:
        total = len(sp) + len(en)
    if total <= 0:
        return 0.0
    spawned = max(0, min(total, total - len(sp)))
    cleared = max(0, min(total, total - len(sp) - len(en)))
    return max(0.0, min(1.0, 0.55 * (spawned / float(total)) + 0.45 * (cleared / float(total))))


def td_battle_progress(T):
    w = max(1, int(T.get('wave', 1) or 1))
    if T.get('state') == 'win':
        return 1.0, w, 1.0
    fr = td_wave_clear_frac(T)
    if td_is_endless(T):
        pos = (((w - 1) % 5) + fr) / 5.0
    else:
        mw = max(1, int(T.get('maxwave', 10) or 10))
        pos = ((w - 1) + fr) / float(mw)
    return max(0.0, min(1.0, pos)), w, fr


def td_wave_list(w, maxw=10, level=1, world=0, diff=0):
    wd = td_world_clamp(world)
    _di = td_diff_idx(diff)
    _qm = 1.75 if _di == 2 else 1.0
    _gs = (0.82 if _di == 2 else 1.0)
    rnd = random.Random(9000 + w * 17 + 3 + level * 101 + wd * 1009)
    out = []
    def add(tp, n, gap):
        if n > 0 and _qm > 1.0:
            n = max(1, int(round(n * _qm)))
        gap = gap * _gs
        for i in range(n):
            out.append((0.4 + i * gap + rnd.uniform(0.0, 0.35), tp, rnd.randrange(TD_ROWS)))
    add('grunt', 2 + w + (level - 1) // 4 + wd // 2, 1.05)
    if w >= 2:
        add('runner', 1 + w // 2, 0.8)
    if w >= 3:
        add('shield', 1 + (w - 2) // 2, 1.9)
    if w >= 3:
        add('sapper', 1 + (w - 3) // 3, 1.7)
        add('gunner', 1 + (w - 3) // 4, 2.1)
    if w >= 4:
        add('bomber', 1 + (w - 4) // 3, 2.8)
    if w >= 5:
        add('art', 1 + (w - 4) // 2, 2.4)
    if w >= 5:
        add('medic', 1 + (w - 5) // 4, 2.7)
    if w >= 8:
        add('shield', 1, 3.0)
    _we = TD_WORLD_ENEMIES[wd]
    if w >= 2:
        add(_we[0], 1 + (w - 2) // 3, 1.5)
    if w >= 4:
        add(_we[1], 1 + (w - 4) // 3, 2.0)
    if w >= 5:
        add(_we[2], 1 + (w - 5) // 4, 2.3)
    if w >= 7:
        add(_we[3], 1 + (w - 7) // 4, 2.6)
    if w >= maxw:
        out.append((1.0, 'boss', 2))
        add(_we[4], 1 + (1 if wd >= 4 else 0), 3.4)
    return out


def td_tier_col(t):
    return '#9fd6ff' if t <= 3 else ('#ffe27a' if t <= 6 else ('#ffb066' if t <= 9 else '#ff6ad0'))


def td_dung_wave_list(dg, stage, w):
    dg = td_dung_clamp(dg)
    st = td_dung_stage_clamp(stage)
    D = TD_DUNGEONS[dg]
    maxw = td_dung_maxwave(dg, st)
    w = max(1, min(maxw, int(w or 1)))
    base = td_wave_list(w, maxw, st, D['world'])
    rnd = random.Random(12000 + dg * 211 + st * 37 + w * 13)
    extras = []
    def add(tp, n, gap):
        for i in range(max(0, int(n))):
            extras.append((0.55 + i * gap + rnd.uniform(0.0, 0.4), tp, rnd.randrange(TD_ROWS)))
    if dg == 0:
        add('runner', 2 + st + w // 3, 0.7)
        if w >= 4:
            add('medic', 1, 2.4)
    elif dg == 1:
        add('shield', 1 + st + w // 4, 1.7)
        add('gunner', 1 + w // 4, 2.0)
    elif dg == 2:
        add('bomber', 1 + st + w // 4, 2.2)
        add('gunner', 2 + w // 5, 1.8)
    else:
        add('art', 1 + st + w // 4, 2.0)
        add('sapper', 2 + w // 3, 1.4)
        add('runner', 2 + w // 3, 0.8)
    out = base + extras
    out.sort(key=lambda q: q[0])
    return out


def td_new_enemy(T, tp, row, wave):
    E = TD_ENEMIES[tp]
    _is_sp = E.get('special') is not None
    _big = (tp == 'boss') or _is_sp
    T = T or {}
    if td_is_endless(T):
        _ew = max(1, int(wave or 1))
        wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        lv = min(25, 5 + _ew // 2)
        tier = 1 + (_ew - 1) // 2 + (1 if _big else 0)
        tier = max(1, min(10, int(tier)))
        sc = td_world_scale(wd, lv)
    elif td_is_dungeon(T):
        lv = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
        wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        tier = td_dung_tier(T) + (1 if _big else 0)
        tier = max(1, min(10, int(tier)))
        sc = td_dung_scale(T.get('dungeon', 0), lv)
    else:
        di = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
        try:
            lv = max(1, min(td_max_level(di), int(T.get('level', 1) or 1)))
        except Exception:
            lv = 1
        wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        if di == 1:
            tier = 2 + (0 if lv <= 8 else (1 if lv <= 17 else 2))
            if int(wave or 1) >= 6 or _big:
                tier += 1
            tier = max(2, min(4, int(tier)))
        elif di == 2:
            tier = 6 + (0 if lv <= 4 else (1 if lv <= 8 else 2))
            if int(wave or 1) >= 10 or _big:
                tier += 1
            tier = max(6, min(8, int(tier)))
        else:
            tier = 1
        sc = td_world_scale(wd, lv)
    hp = E['hp'] * (1.0 + 0.12 * (max(1, wave) - 1)) * sc * (1.0 + TD_TIER_HP * (tier - 1))
    if tp == 'boss':
        hp = E['hp'] * (1.0 + 0.10 * (max(1, wave) - 1)) * sc * 1.15 * (1.0 + TD_TIER_HP * (tier - 1))
    hp *= td_world_enemy_hp_mul(wd) * td_dung_hp_mul(T)
    dps = E['dps'] * (1.0 + TD_TIER_DPS * (tier - 1)) * (1.0 + 0.03 * wd)
    rwd = E['rwd'] + TD_TIER_RWD * (tier - 1) + wd * 2
    x = TD_W - 62
    y = TD_FY0 + row * TD_LH + TD_LH / 2.0
    e = {'tp': tp, 'x': x, 'y': y, 'row': row, 'hp': hp, 'maxhp': hp, 'bob': random.random() * 6.0, 'tier': tier, 'dps': dps, 'rwd': rwd,
         'scd': random.uniform(0.35, 0.9), 'lob_t': random.uniform(0.8, 1.5), 'heal_t': 0.0, 'fire_t': 0.0,
         'sum_t': random.uniform(1.2, 2.8), 'sum_n': 0, 'sh_hit': 0.0, 'sh_break': 0.0,
         'carry': 1 if (_big or random.random() < 0.10) else 0}
    return td_enemy_shield_setup(e, E)


def td_start_wave(T):
    if T['state'] != 'prep':
        return
    T['state'] = 'fight'
    if td_is_endless(T):
        T['spawns'] = td_endless_wave_list(T['wave'], T.get('world', G.get('td_world', 0)))
    elif td_is_dungeon(T):
        T['spawns'] = td_dung_wave_list(T.get('dungeon', 0), T.get('dstage', T.get('level', 1)), T['wave'])
    else:
        T['spawns'] = td_wave_list(T['wave'], T.get('maxwave', 10), T.get('level', 1), T.get('world', G.get('td_world', 0)), T.get('diff', G.get('td_diff', 0)))
    T['wave_total'] = len(T['spawns'])
    T['spawn_t'] = 0.0
    T['prep_t'] = 0.0
    if td_is_big_wave(T, T.get('wave', 1)) and isinstance(T.get('fx'), list):
        td_fx(T, 'text', TD_W / 2.0, 286, '一大波敌军来袭！', 1.5)
    td_snd('drum', 0.2)


def td_build(T, col, row, kind):
    D = TD_DEFS[kind]
    if T.get('deck') is not None and kind not in T['deck']:
        td_fx(T, 'text', 300, 300, '该卡未选入本局卡组！', 1.0)
        return False
    star = td_level(kind)
    cost = td_build_cost(kind, T.get('world', G.get('td_world', 0)))
    if star < 1:
        td_fx(T, 'text', 300, 300, '%s未解锁！请到图鉴升阶解锁' % D['name'], 1.1)
        return False
    if T['gold'] < cost:
        td_fx(T, 'text', 300, 300, '军费不足！', 0.9)
        return False
    if (col, row) in T['occ']:
        return False
    T['gold'] -= cost
    x, y = td_cell(col, row)
    sm = td_star_mul(star)
    _skhp = 1.0 + float(td_skin_eff(kind).get('hp', 0.0))
    T['defs'].append({'id': T['seq'], 'kind': kind, 'col': col, 'row': row, 'x': x, 'y': y,
                      'star': star, 'invest': cost,
                      'hp': D['hp'] * sm * _skhp * (2.0 if (td_arch(kind) in ('wall', 'bunker') and star >= 5) else 1.0),
                      'maxhp': D['hp'] * sm * _skhp * (2.0 if (td_arch(kind) in ('wall', 'bunker') and star >= 5) else 1.0),
                      'cd': (0.55 if td_arch(kind) == 'onegun' else 0.2), 'flash': 0.0, 'sold_cd': 0.0, 'lane': row, 'ult_cd': 2.0 if td_arch(kind) in ('mg', 'missile', 'hospital') else 0.5, 'shotn': 0,
                      'prod_cd': 0.8, 'prod_boost': 0.0, 'prod_ult_cd': float((TD_PROD_SPECIAL.get(kind) or ('', 12.0, 0.0))[1]), 'prod_n': 0,
                      'shp': 0.0, 'shp_max': 0.0, 'sh_t': 0.0, 'sh_break': 0.0})
    T['seq'] += 1
    T['occ'][(col, row)] = kind
    T.setdefault('cds', {})[kind] = TD_CARD_CD.get(kind, 3.0)
    td_snd('click', 0.05)
    td_fx(T, 'ring', x, y, '', 0.4, 40.0)
    _ap = float((TD_NEW_META.get(kind) or {}).get('auto_prob', 35.0))
    if star >= 4 and random.random() < _ap / 100.0:
        if td_arch(kind) == 'trap':
            td_fx(T, 'text', x, y - 30, '★4 伺机引爆！', 1.0)
            td_trap_explode(T, T['defs'][-1], 1.0, True, '伺机引爆！')
        else:
            T.setdefault('ult_queue', []).append(T['defs'][-1]['id'])
            td_fx(T, 'text', x, y - 30, '★4 伺机开大！', 1.0)
    return True


def td_upgrade(T, d):
    kind = d['kind']
    cur = td_level(kind)
    if cur >= TD_MAXSTAR:
        return False
    D = TD_DEFS[kind]
    cost = td_shard_cost(cur)
    td_ensure_prog()
    have = td_shard_get(kind)
    if have < cost:
        td_fx(T, 'text', d['x'], d['y'] - 26, '%s不足（需%d/有%d）' % (TD_SHARDS[kind], cost, have), 1.1)
        return False
    td_shard_try_pay(kind, cost)
    nst = cur + 1
    td_set_level(kind, nst)
    d['star'] = nst
    if cur >= 1 and 'hp' in d:
        old = td_star_mul(cur)
        sm = td_star_mul(nst)
        d['maxhp'] = D['hp'] * sm * (1.0 + float(td_skin_eff(kind).get('hp', 0.0))) * (2.0 if (td_arch(kind) in ('wall', 'bunker') and nst >= 5) else 1.0)
        d['hp'] = min(d['maxhp'], d['hp'] / old * sm + d['maxhp'] * 0.15)
    if nst == 1:
        td_fx(T, 'text', d['x'], d['y'] - 28, '解锁 ★1！', 1.0)
    elif nst == 5:
        td_fx(T, 'text', d['x'], d['y'] - 40, '终极觉醒！', 1.4)
    else:
        td_fx(T, 'text', d['x'], d['y'] - 28, '升阶 ★%d' % nst, 0.9)
    return True


def td_codex_upgrade(T, kind):
    cur = td_level(kind)
    D = TD_DEFS[kind]
    _cards = td_codex_cards(T) if 'td_codex_cards' in globals() else TD_CARDS_ORDER
    _idx = _cards.index(kind) if kind in _cards else 0
    cx = 24 + (_idx % 4) * 302
    cy = 92 + (_idx // 4) * 318 - int(T.get('codex_scroll', 0) or 0)
    d = {'kind': kind, 'star': cur, 'x': cx + 143, 'y': cy + 40}
    if cur >= TD_MAXSTAR:
        T['codex_msg'] = ('%s 已满阶 ★5' % D['name'], '#c9a25a')
        return False
    cost = td_shard_cost(cur)
    have = td_shard_get(kind)
    _had = 'fx' in T
    T.setdefault('fx', [])
    ok = td_upgrade(T, d)
    if not _had:
        T.pop('fx', None)
    if ok:
        T['codex_msg'] = ('%s %s！(★%d)' % (D['name'], '解锁成功' if cur == 0 else '升阶成功', cur + 1), '#8fe37a')
    else:
        T['codex_msg'] = ('%s不足：升级需 %d，当前仅有 %d' % (TD_SHARDS[kind], cost, have), '#ff9a8a')
    return ok


TD_ULT_NAME = {'mg': '狂暴弹链', 'mortar': '急速炮击', 'wall': '荆棘护盾', 'barracks': '火力支援', 'watch': '信号干扰', 'hospital': '战地护盾', 'missile': '导弹雨',
               'flamer': '火海', 'laser': '超载射线', 'tesla': '雷暴', 'sniper': '斩首', 'icetower': '冰封千里', 'cannon': '重炮轰击',
               'minigun': '枪林弹雨', 'bunker': '堡垒加固', 'minefield': '雷海', 'signal': '雷达增幅', 'artillery': '万箭齐发', 'drone': '无人机群', 'trap': '定点爆破', 'onegun': '定点轰炸',
               'depot': '紧急补给', 'oilfield': '紧急补给', 'factory': '紧急补给', 'exchange': '紧急补给', 'armory': '紧急补给', 'treasury': '紧急补给'}
TD_ULT_DESC = {
    'mg': '狂暴弹链：8秒内攻速×2.5且伤害+30%，并立刻扫射同排敌人',
    'mortar': '急速炮击：8秒内装填时间减半，并立刻齐射前沿3个目标',
    'wall': '荆棘护盾：回复50%耐久，6秒无敌且反伤×3',
    'barracks': '火力支援：驻守步兵回满血，8秒内伤害×1.5且射速翻倍',
    'watch': '信号干扰：全场敌人减速60%并标记6秒',
    'hospital': '战地空投：立即修复全场设施与步兵，指挥部耐久+20',
    'missile': '导弹雨：立即向全场每个敌人各发射一枚追踪导弹',
    'flamer': '火海：整排敌人立刻受到大量灼烧并减速',
    'laser': '超载射线：发射贯穿全排的高能激光',
    'tesla': '雷暴：对全场敌人释放连锁雷电',
    'sniper': '斩首：对场上血量最高的敌人造成巨额伤害',
    'icetower': '冰封千里：全场敌人冰冻减速5秒',
    'cannon': '重炮轰击：对最多6个敌人各来一发大范围爆炸',
    'minigun': '枪林弹雨：10秒内攻速×2.5且伤害+30%',
    'bunker': '堡垒加固：回满耐久，8秒无敌并反伤',
    'minefield': '雷海：在最多8个敌人脚下引爆地雷',
    'signal': '雷达增幅：全场友方攻速+50%持续8秒',
    'artillery': '万箭齐发：对最多8个敌人各发射一枚火箭',
    'drone': '无人机群：对最多8个敌人各放飞一架自杀无人机',
    'trap': '定点爆破：立刻引爆陷阱，对周围敌人造成巨额伤害并减速',
    'onegun': '定点轰炸：立刻发射强化重炮轰炸敌群，随后炮楼自毁',
    'depot': '紧急补给：立即获得8次产出军费，8秒内产出提速（装扮可强化）',
    'oilfield': '紧急补给：立即获得8次产出军费，8秒内产出提速（装扮可强化）',
    'factory': '紧急补给：立即获得8次产出军费，8秒内产出提速（装扮可强化）',
    'exchange': '紧急补给：立即获得8次当前产出军费，8秒内产出提速（装扮可强化）',
    'armory': '紧急补给：立即获得8次当前产出军费，8秒内产出提速（装扮可强化）',
    'treasury': '紧急补给：立即获得8次当前产出军费，8秒内产出提速（装扮可强化）',
}


def td_trap_explode(T, d, mult=1.0, consume=True, txt='陷阱引爆！'):
    kind = d['kind']
    D = TD_DEFS[kind]
    st = max(1, int(d.get('star', 1)))
    sm = td_star_mul(st)
    _ske = td_skin_eff_fast(kind)
    _skm = 1.0 + float(_ske.get('dmg', 0.0))
    _skr = 1.0 + float(_ske.get('range', 0.0))
    _sks = float(_ske.get('slow', 0.0))
    dmg = D['dmg'] * sm * _skm * mult * td_world_blast_mul(T.get('world'))
    spl = D['splash'] * _skr
    _mx = TD_NEW_META.get(kind) or {}
    if _mx:
        dmg *= 1.0 + max(0, st - 1) * float(_mx.get('sk_dmg', 0.0)) + (float(_mx.get('sk5_mul', 0.0)) if st >= 5 else 0.0)
        spl *= 1.0 + max(0, st - 2) * float(_mx.get('sk_splash', 0.0)) + (float(_mx.get('sk5_splash', 0.0)) if st >= 5 else 0.0)
    if st >= 2:
        dmg *= 1.2
        spl *= 1.15
    if st >= 5:
        dmg *= 1.6
    if mult > 1.0:
        spl *= 1.2
    x, y = d['x'], d['y']
    for e in T['enemies']:
        if e.get('hp', 0) > 0 and math.hypot(e['x'] - x, e['y'] - y) <= spl:
            e['killer'] = kind
            td_enemy_damage(e, dmg)
            td_set_dmg(T, e['x'], e['y'], dmg, '#ffcf4a')
            e['hit'] = 0.2
            if st >= 3 or mult > 1.0:
                e['slow_t'] = max(e.get('slow_t', 0.0), 2.0 + _sks + (1.0 if st >= 5 else 0.0) + (1.5 if mult > 1.0 else 0.0))
            if st >= 5:
                e['ice_t'] = max(e.get('ice_t', 0.0), 2.0)
    td_fx(T, 'boom', x, y, '', 0.45, max(24.0, spl * 0.9))
    td_fx(T, 'ring', x, y, txt, 0.55, spl)
    td_fx(T, 'text', x, y - 36, txt, 1.1)
    td_snd('boom', 0.12)
    if consume:
        T['occ'].pop((d['col'], d['row']), None)
        T['defs'] = [q for q in T['defs'] if q['id'] != d['id']]
        T['soldiers'] = [sd for sd in T['soldiers'] if sd['src'] != d['id']]
        if T.get('sel_def') == d['id']:
            T['sel_def'] = 0
    return True


def td_onegun_fire(T, d, mult=1.0, consume=True, txt='重炮发射！'):
    kind = d['kind']
    D = TD_DEFS[kind]
    st = max(1, int(d.get('star', 1)))
    sm = td_star_mul(st)
    _ske = td_skin_eff_fast(kind)
    _skm = 1.0 + float(_ske.get('dmg', 0.0))
    _skr = 1.0 + float(_ske.get('range', 0.0))
    _sks = float(_ske.get('slow', 0.0))
    dmg = D['dmg'] * sm * _skm * mult * td_world_blast_mul(T.get('world'))
    spl = D['splash'] * _skr
    _mx = TD_NEW_META.get(kind) or {}
    if _mx:
        dmg *= 1.0 + max(0, st - 1) * float(_mx.get('sk_dmg', 0.0)) + (float(_mx.get('sk5_mul', 0.0)) if st >= 5 else 0.0)
        spl *= 1.0 + max(0, st - 2) * float(_mx.get('sk_splash', 0.0)) + (float(_mx.get('sk5_splash', 0.0)) if st >= 5 else 0.0)
    if st >= 2:
        dmg *= 1.25
        spl *= 1.15
    if st >= 5:
        dmg *= 1.6
        spl *= 1.3
    if mult > 1.0:
        spl *= 1.2
    alive = [e for e in T['enemies'] if e.get('hp', 0) > 0]
    if not alive:
        return False

    def _pick(chosen):
        best = None
        bs = -1
        for e in alive:
            if id(e) in chosen:
                continue
            c = sum(1 for o in alive if id(o) not in chosen and math.hypot(o['x'] - e['x'], o['y'] - e['y']) <= spl * 0.85)
            if c > bs:
                bs = c
                best = e
        return best

    n = 1 + (1 if st >= 3 else 0) + (2 if st >= 5 else 0)
    if mult > 1.0:
        n += 1
    chosen = set()
    targets = []
    for i in range(n):
        e = _pick(chosen)
        if e is None:
            break
        targets.append((e, 1.0 if i == 0 else 0.55))
        for o in alive:
            if math.hypot(o['x'] - e['x'], o['y'] - e['y']) <= spl * 0.85:
                chosen.add(id(o))
    if not targets:
        targets = [(alive[0], 1.0)]
    _sl = 1.5 if st >= 5 else _sks
    _psrc = kind if kind in TD_NEW_META else 'onegun'
    for ti, (e, k) in enumerate(targets):
        T['projs'].append({'x0': e['x'] + random.uniform(-20, 20), 'y0': -80.0, 'x1': e['x'], 'y1': e['y'], 't': 0.0,
                           'dur': 0.6 + 0.05 * ti, 'arc': 0.0, 'missile': True,
                           'hitdmg': dmg * k, 'splash': spl, 'tg': e, 'src': _psrc,
                           'slow': _sl, 'ice': (st >= 5)})
    x, y = d['x'], d['y']
    td_fx(T, 'ring', x, y, txt, 0.6, 60.0)
    td_fx(T, 'text', x, y - 44, txt, 1.1)
    td_snd('boom', 0.12)
    if consume:
        T['occ'].pop((d['col'], d['row']), None)
        T['defs'] = [q for q in T['defs'] if q['id'] != d['id']]
        T['soldiers'] = [sd for sd in T['soldiers'] if sd['src'] != d['id']]
        if T.get('sel_def') == d['id']:
            T['sel_def'] = 0
    return True


def td_cast_ult(T, d, from_bean=False):
    _real = d['kind']
    kind = td_arch(_real)
    D = TD_DEFS[_real]
    st = d['star']
    sm = td_star_mul(max(1, st))
    if not any(q['id'] == d['id'] for q in T.get('defs', [])):
        return False
    d['ult_flash'] = 1.2
    x, y = d['x'], d['y']
    _ske = td_skin_eff(_real)
    _skm = float(_ske.get('ult_dmg', 1.0))
    _skd = float(_ske.get('ult_dur', 1.0))
    _mu = TD_NEW_META.get(_real) or TD_ORIG_TUNE.get(_real) or {}
    _um = float(_mu.get('ult_mul', 1.0) or 1.0)
    _ud = float(_mu.get('ult_dur', 1.0) or 1.0)
    _ue = int(_mu.get('ult_extra', 0) or 0)
    _skm *= _um
    _skd *= _ud
    _un = TD_ULT_NAME.get(_real, '终极技能')
    _skw = _skm > 1.001
    _skfx = '·装扮' if _skw else ''
    if kind == 'trap':
        return td_trap_explode(T, d, 2.6 * _skm, True, '定点爆破%s！' % _skfx)
    if kind == 'onegun':
        return td_onegun_fire(T, d, 2.6 * _skm, True, '定点轰炸%s！' % _skfx)
    if kind == 'mg':
        d['ult_buff'] = 8.0 * _skd
        es = [e for e in T['enemies'] if e['row'] == d['row'] and e['hp'] > 0]
        if not es:
            es = [e for e in T['enemies'] if e['hp'] > 0]
        es.sort(key=lambda e: e['x'])
        for e in es[:4 + _ue]:
            nd = D['dmg'] * sm * 1.6 * _skm
            e['killer'] = 'mg'
            td_enemy_damage(e, nd)
            td_set_dmg(T, e['x'], e['y'], nd, '#ffe27a')
            e['hit'] = 0.14
            T['projs'].append({'x0': x, 'y0': y + random.uniform(-8, 8), 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.16, 'arc': 0.0, 'src': 'mg'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'mortar':
        d['ult_buff'] = 8.0 * _skd
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:3 + _ue]
        for e in es:
            T['projs'].append({'x0': x + random.uniform(-10, 10), 'y0': y - 10, 'x1': e['x'] + random.uniform(-14, 14), 'y1': e['y'] + random.uniform(-14, 14), 't': 0.0, 'dur': 0.6,
                               'arc': 100.0, 'hitdmg': D['dmg'] * sm * 1.5 * _skm, 'splash': 50.0 + (12.0 if _skw else 0.0), 'tg': e, 'src': 'mortar'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'wall':
        d['hp'] = min(d['maxhp'], d.get('hp', d['maxhp']) + d['maxhp'] * (0.7 if _skw else 0.5))
        d['invuln'] = 6.0 * _skd
        d['ult_buff'] = 6.0 * _skd
        for e in T['enemies']:
            if e['row'] == d['row'] and e['hp'] > 0:
                e['slow_t'] = max(e.get('slow_t', 0.0), 2.4 * _skd)
        td_fx(T, 'ring', x, y, '荆棘护盾%s！' % _skfx, 0.9, 64.0)
    elif kind == 'barracks':
        d['ult_buff'] = 8.0 * _skd
        for o in T['soldiers']:
            if o['src'] == d['id'] and o['hp'] > 0:
                o['hp'] = o['maxhp']
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'watch':
        T['jam_t'] = 6.0 * _skd
        for e in T['enemies']:
            if e['hp'] > 0:
                e['slow_t'] = max(e.get('slow_t', 0.0), 2.4 * _skd)
        td_fx(T, 'text', TD_W / 2, 64, _un + '%s！全场敌人减速 %d%%（%.1f秒）' % (_skfx, 70 if _skw else 60, T['jam_t']), 1.4)
    elif kind == 'hospital':
        for o in T['defs']:
            o['hp'] = max(float(o.get('hp', 0.0)), float(o.get('maxhp', o.get('hp', 1.0))))
        for sd in T['soldiers']:
            sd['hp'] = sd.get('maxhp', sd['hp'])
        td_def_shield_tick(T, 0.0)
        _scaps = td_def_shield_caps(T)
        for o in T['defs']:
            _cap = float(_scaps.get(o['id'], 0.0))
            o['shp_max'] = _cap
            if _cap > 0:
                o['shp'] = _cap
                o['sh_t'] = 0.0
        T['base_hp'] = min(100, T['base_hp'] + (30 if _skw else 20))
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'missile':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])
        for e in es[:8 + _ue]:
            T['projs'].append({'x0': e['x'] + random.uniform(-24, 24), 'y0': -60.0, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.42, 'arc': 0.0,
                               'missile': True, 'hitdmg': D['dmg'] * sm * 2.2 * _skm, 'splash': 46.0 + (14.0 if _skw else 0.0), 'tg': e, 'src': 'missile'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'flamer':
        d['ult_buff'] = 8.0 * _skd
        for e in T['enemies']:
            if e['row'] == d['row'] and e['hp'] > 0:
                nd = D['dmg'] * sm * 9.0 * _skm
                e['killer'] = 'flamer'
                td_enemy_damage(e, nd)
                td_set_dmg(T, e['x'], e['y'], nd, '#ff7a3c')
                e['hit'] = 0.2
                e['slow_t'] = max(e.get('slow_t', 0.0), 3.0 * _skd)
                T['projs'].append({'x0': x, 'y0': y, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.3, 'arc': 0.0, 'src': 'flamer'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'laser':
        _rowes = sorted([e for e in T['enemies'] if e['row'] == d['row'] and e['hp'] > 0], key=lambda e: e['x'])
        if not _rowes:
            _rowes = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:3]
        for e in _rowes:
            nd = D['dmg'] * sm * 4.0 * _skm
            e['killer'] = 'laser'
            td_enemy_damage(e, nd)
            td_set_dmg(T, e['x'], e['y'], nd, '#5fe8ff')
            e['hit'] = 0.2
        T['projs'].append({'x0': x, 'y0': y, 'x1': TD_W - 10, 'y1': y, 't': 0.0, 'dur': 0.55, 'arc': 0.0, 'src': 'laser'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'tesla':
        for e in T['enemies']:
            if e['hp'] > 0:
                nd = D['dmg'] * sm * 2.4 * _skm
                e['killer'] = 'tesla'
                td_enemy_damage(e, nd)
                td_set_dmg(T, e['x'], e['y'], nd, '#c9b0ff')
                e['hit'] = 0.2
                e['slow_t'] = max(e.get('slow_t', 0.0), 1.5 * _skd)
                T['projs'].append({'x0': x, 'y0': y, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.25, 'arc': 0.0, 'src': 'tesla'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'sniper':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: -e['hp'])
        if es:
            e = es[0]
            nd = D['dmg'] * sm * 5.0 * (1.4 if _skw else 1.0) * _skm
            e['killer'] = 'sniper'
            td_enemy_damage(e, nd)
            td_set_dmg(T, e['x'], e['y'], nd, '#ffd35a')
            e['hit'] = 0.3
            T['projs'].append({'x0': x, 'y0': y, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.2, 'arc': 0.0, 'src': 'sniper'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'icetower':
        for e in T['enemies']:
            if e['hp'] > 0:
                nd = D['dmg'] * sm * 1.5 * _skm
                e['killer'] = 'icetower'
                td_enemy_damage(e, nd)
                td_set_dmg(T, e['x'], e['y'], nd, '#8fe3f0')
                e['slow_t'] = max(e.get('slow_t', 0.0), 5.0 * _skd)
                e['ice_t'] = max(e.get('ice_t', 0.0), 5.0 * _skd)
        T['projs'].append({'x0': x, 'y0': y, 'x1': TD_W - 10, 'y1': y, 't': 0.0, 'dur': 0.5, 'arc': 0.0, 'src': 'icetower'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'cannon':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:6 + _ue]
        for e in es:
            T['projs'].append({'x0': x + random.uniform(-10, 10), 'y0': y - 8, 'x1': e['x'] + random.uniform(-16, 16), 'y1': e['y'] + random.uniform(-16, 16), 't': 0.0, 'dur': 0.55,
                               'arc': 110.0, 'hitdmg': D['dmg'] * sm * 2.2 * _skm, 'splash': 90.0 * _skm, 'tg': e, 'src': 'cannon'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'minigun':
        d['ult_buff'] = 10.0 * _skd
        for e in T['enemies']:
            if e['row'] == d['row'] and e['hp'] > 0:
                nd = D['dmg'] * sm * 2.0 * _skm
                e['killer'] = 'minigun'
                td_enemy_damage(e, nd)
                td_set_dmg(T, e['x'], e['y'], nd, '#9be37a')
                T['projs'].append({'x0': x, 'y0': y, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.1, 'arc': 0.0, 'src': 'minigun'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'bunker':
        d['hp'] = d['maxhp']
        d['invuln'] = 8.0 * _skd
        d['ult_buff'] = 8.0 * _skd
        td_fx(T, 'ring', x, y, _un + '%s！' % _skfx, 0.9, 64.0)
    elif kind == 'minefield':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:8 + _ue]
        for e in es:
            T['projs'].append({'x0': x + random.uniform(-10, 10), 'y0': y, 'x1': e['x'] + random.uniform(-12, 12), 'y1': e['y'] + random.uniform(-12, 12), 't': 0.0, 'dur': 0.35,
                               'arc': 20.0, 'hitdmg': D['dmg'] * sm * 3.2 * _skm, 'splash': 76.0 * _skm, 'tg': e, 'src': 'minefield'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'signal':
        T['speed_boost_t'] = 8.0 * _skd
        td_fx(T, 'text', TD_W / 2, 64, _un + '%s！全场攻速 +%d%%（%.1f秒）' % (_skfx, 75 if _skw else 50, T['speed_boost_t']), 1.4)
    elif kind == 'artillery':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:8 + _ue]
        for e in es:
            T['projs'].append({'x0': x + random.uniform(-12, 12), 'y0': y - 10, 'x1': e['x'] + random.uniform(-14, 14), 'y1': e['y'] + random.uniform(-14, 14), 't': 0.0, 'dur': 0.65,
                               'arc': 120.0, 'hitdmg': D['dmg'] * sm * 2.0 * _skm, 'splash': 72.0 * _skm, 'tg': e, 'src': 'artillery'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind == 'drone':
        es = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:8 + _ue]
        for e in es:
            T['projs'].append({'x0': x + random.uniform(-16, 16), 'y0': y - 10, 'x1': e['x'] + random.uniform(-8, 8), 'y1': e['y'] + random.uniform(-8, 8), 't': 0.0, 'dur': 0.5,
                               'arc': 0.0, 'hitdmg': D['dmg'] * sm * 3.0 * _skm, 'splash': 40.0 * _skm, 'tg': e, 'src': 'drone'})
        td_fx(T, 'text', x, y - 38, _un + '%s！' % _skfx, 1.0)
    elif kind in TD_PRODUCERS:
        td_prod_payout(T, d, 8.0 * _skm, False, True, _un + _skfx)
        d['prod_boost'] = 8.0 * _skd
        td_fx(T, 'ring', x, y, _un + _skfx, 0.8, 64.0)
    td_snd('boom' if kind in ('mortar', 'missile', 'cannon', 'minefield', 'artillery', 'drone', 'flamer') else 'click', 0.08)
    return True

def td_sell(T, d):
    T['gold'] += int(d['invest'] * 0.5)
    td_fx(T, 'text', d['x'], d['y'] - 20, '+%d' % int(d['invest'] * 0.5), 0.7)
    T['occ'].pop((d['col'], d['row']), None)
    T['defs'] = [q for q in T['defs'] if q['id'] != d['id']]
    T['soldiers'] = [s for s in T['soldiers'] if s['src'] != d['id']]
    if T.get('sel_def') == d['id']:
        T['sel_def'] = 0


def td_shoot(T, d, tg, dmg_mult=1.0):
    _ak = td_arch(d['kind'])
    D = TD_DEFS[d['kind']]
    sm = td_star_mul(d['star']) * dmg_mult
    _msh = TD_NEW_META.get(d['kind']) or {}
    if _msh:
        _mst = max(1, int(d['star']))
        sm *= 1.0 + max(0, _mst - 1) * float(_msh.get('sk_dmg', 0.0) or 0.0) + (float(_msh.get('sk5_mul', 0.0) or 0.0) if _mst >= 5 else 0.0)
    rng = D['range'] if _ak in ('mg', 'mortar') else 999
    if D['splash'] > 0:
        spl = D['splash'] * (0.85 + 0.05 * d['star'])
        _ms0 = TD_NEW_META.get(d.get('kind')) or {}
        if _ms0:
            spl *= 1.0 + max(0, int(d['star']) - 2) * float(_ms0.get('sk_splash', 0.0) or 0.0) + (float(_ms0.get('sk5_splash', 0.0) or 0.0) if int(d['star']) >= 5 else 0.0)
        if _ak == 'cannon' and d['star'] >= 5:
            spl *= 1.4
        if _ak == 'missile':
            T['projs'].append({'x0': tg['x'] + random.uniform(-30, 30), 'y0': -60.0, 'x1': tg['x'], 'y1': tg['y'],
                               't': 0.0, 'dur': 0.55, 'arc': 0.0, 'missile': True,
                               'hitdmg': D['dmg'] * sm, 'splash': spl, 'tg': tg, 'src': _ak})
        else:
            for _ in range(1):
                x0 = d['x'] + random.uniform(-12, 12)
                y0 = d['y'] + random.uniform(-12, 12)
                x1 = tg['x'] + random.uniform(-22, 22)
                y1 = tg['y'] + random.uniform(-22, 22)
                dd = math.hypot(x1 - x0, y1 - y0)
                T['projs'].append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 't': 0.0,
                                   'dur': 0.75 + random.random() * 0.15, 'arc': clamp(dd * 0.38, 70.0, 170.0),
                                   'hitdmg': D['dmg'] * sm, 'splash': spl, 'tg': tg, 'src': _ak})
    else:
        for _ in range(1):
            x0 = d['x'] + random.uniform(-5, 5)
            y0 = d['y'] + random.uniform(-6, 6)
            x1 = tg['x'] + random.uniform(-6, 6)
            y1 = tg['y'] + random.uniform(-6, 6)
            dd = math.hypot(x1 - x0, y1 - y0)
            T['projs'].append({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 't': 0.0,
                               'dur': clamp(dd / 1050.0, 0.05, 0.34), 'arc': 0.0,
                               'hitdmg': D['dmg'] * sm, 'splash': 4.0, 'tg': tg, 'src': _ak})
    td_snd('shot', 0.05)


def td_skin_eff_fast(kind):
    _w = int((G.get('td_skin_worn') or {}).get(kind, 0) or 0)
    if _w <= 0:
        return {}
    _i = _w - 1
    _m = int((G.get('td_skins_by') or {}).get(kind, 0) or 0)
    _sl = TD_SKINS.get(kind, ())
    if _i >= len(_sl) or not (_m & (1 << _i)):
        return {}
    try:
        return _sl[_i].get('eff') or {}
    except Exception:
        return {}


def td_prod_star_mul(star):
    st = max(1, min(TD_MAXSTAR, int(star or 1)))
    mul = td_star_mul(st)
    if st >= 2:
        mul *= 1.25
    if st >= 3:
        mul *= 1.35
    if st >= 5:
        mul *= 1.5
    return mul


def td_prod_base_amount(kind, star=1):
    P = (TD_DEFS.get(kind) or {}).get('prod')
    if not P:
        return 0
    return max(1, int(round(float(P.get('gold', 0.0)) * td_prod_star_mul(star))))


def td_prod_interval(T, d, _so=None):
    kind = d.get('kind')
    P = (TD_DEFS.get(kind) or {}).get('prod') or {}
    st = max(1, int(d.get('star', 1) or 1))
    _ske = td_skin_eff_fast(kind) if _so is None else _so
    _iv = float(P.get('cd', 2.0)) / (1.0 + float(_ske.get('pspd', 0.0)))
    if td_arch(kind) == 'armory' and st >= 5 and T.get('state') == 'fight':
        _iv *= 0.7
    if d.get('prod_boost', 0.0) > 0:
        _iv *= 0.5
    return max(0.35, _iv)


def td_prod_amount(T, d, use_boost=True, _so=None):
    kind = d.get('kind')
    D = TD_DEFS.get(kind)
    if not D:
        return 0
    P = D.get('prod') or {}
    st = max(1, int(d.get('star', 1) or 1))
    amt = float(P.get('gold', 0.0)) * td_prod_star_mul(st)
    _pm = TD_NEW_META.get(kind) or {}
    if _pm:
        amt *= 1.0 + (float(_pm.get('sk3_mul', 0.0)) if st >= 3 else 0.0) + (float(_pm.get('sk5_mul', 0.0)) if st >= 5 else 0.0)
    _ske = td_skin_eff_fast(kind) if _so is None else _so
    amt *= 1.0 + float(_ske.get('prod', 0.0))
    _pk = td_arch(kind)
    if _pk == 'exchange':
        amt += float(P.get('wave', 5.0)) * float(max(1, int(T.get('wave', 1) or 1))) * td_star_mul(st)
    elif _pk == 'armory' and T.get('state') == 'fight':
        amt *= float(P.get('fight_mul', 2.0) or 2.0)
    elif _pk == 'treasury':
        _np = sum(1 for o in T.get('defs', []) if o is not d and o.get('kind') in TD_PRODUCERS and o.get('hp', 1) > 0)
        amt += float(P.get('per_prod', 8.0)) * _np * td_star_mul(st)
    if _pk != 'factory':
        _bonus = 0.0
        _g5 = False
        for o in T.get('defs', []):
            if td_arch(o.get('kind')) != 'factory' or o is d or o.get('hp', 1) <= 0:
                continue
            ost = max(1, int(o.get('star', 1) or 1))
            if ost >= 5:
                _g5 = True
            if abs(int(o.get('col', 0)) - int(d.get('col', 0))) <= 1 and abs(int(o.get('row', 0)) - int(d.get('row', 0))) <= 1:
                _bonus += 0.20 + (0.10 if ost >= 2 else 0.0) + (0.10 if ost >= 3 else 0.0) + (0.10 if ost >= 5 else 0.0)
        if _g5:
            _bonus += 0.10
        amt *= 1.0 + _bonus
    if use_boost and d.get('prod_boost', 0.0) > 0:
        amt *= 1.5
    amt *= td_world_prod_mul(T.get('world', G.get('td_world', 0)))
    return max(1, int(round(amt)))


def td_prod_payout(T, d, mult=1.0, use_boost=True, show=True, label='', _so=None):
    amt = int(round(td_prod_amount(T, d, use_boost, _so) * float(mult)))
    if amt <= 0:
        return 0
    T['gold'] = int(T.get('gold', 0)) + amt
    d['prod_total'] = int(d.get('prod_total', 0) or 0) + amt
    if show:
        if label:
            T.setdefault('fx', []).append({'kind': 'text', 'x': d['x'], 'y': d['y'] - 42, 'txt': '%s +%d军费' % (label, amt), 't': 0.0, 'dur': 1.15, 'col': '#ffe27a'})
        else:
            T.setdefault('fx', []).append({'kind': 'text', 'x': d['x'], 'y': d['y'] - 38, 'txt': '+%d军费' % amt, 't': 0.0, 'dur': 0.72, 'col': '#ffd35a'})
    return amt


def td_prod_update(T, dt, need_ensure=True):
    if T.get('state') not in ('prep', 'fight'):
        return
    if need_ensure:
        td_ensure_prog()
    for d in T.get('defs', []):
        kind = d.get('kind')
        if kind not in TD_PRODUCERS or d.get('hp', 0) <= 0:
            continue
        if d.get('prod_boost', 0.0) > 0:
            d['prod_boost'] = max(0.0, float(d['prod_boost']) - dt)
        d['prod_cd'] = float(d.get('prod_cd', 0.8)) - dt
        if d['prod_cd'] <= 0:
            _so = td_skin_eff_fast(kind)
            _iv = td_prod_interval(T, d, _so)
            d['prod_cd'] = _iv + max(0.0, d['prod_cd'])
            td_prod_payout(T, d, 1.0, True, True, '', _so=_so)
            d['prod_n'] = int(d.get('prod_n', 0) or 0) + 1
        st = max(1, int(d.get('star', 1) or 1))
        _sp = TD_PROD_SPECIAL.get(kind)
        if st >= 5 and _sp is not None:
            _skey, _siv, _smul = _sp[0], float(_sp[1]), float(_sp[2])
            d['prod_ult_cd'] = float(d.get('prod_ult_cd', _siv)) - dt
            if d['prod_ult_cd'] <= 0:
                d['prod_ult_cd'] = _siv
                td_prod_payout(T, d, _smul, True, True, _skey, _so=td_skin_eff_fast(kind))
                td_snd('click', 0.03)


def td_on_win(T):
    T['state'] = 'win'
    td_snd('win', 0.5)
    td_ensure_prog()
    if td_is_dungeon(T):
        dg = td_dung_clamp(T.get('dungeon', 0))
        st = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
        T['dungeon'] = dg
        T['dstage'] = st
        T['level'] = st
        dp = td_dung_prog_raw()
        first = st > dp[dg]
        if first:
            dp[dg] = st
            G['td_dung_prog'] = dp
        D = TD_DUNGEONS[dg]
        rw = int(D['funds'][st - 1])
        sh = int(D['shards'][st - 1])
        if first:
            td_funds_add(rw)
            picks = [td_rand_card_kind() for _ in range(sh)]
            for _k in picks:
                td_shard_add(_k, 1)
            T['world_reward_msg'] = '副本首通：经费 +%d · 随机碎片 ×%d' % (rw, sh)
        else:
            T['world_reward_msg'] = '副本已通关：可重复挑战（无首通奖励）'
        T['chest'] = td_make_chest(8 + dg * 2 + st * 2, T.get('world', 0), bonus=6 + dg + st * 2)
        _wfr = 500 + 100 * st
        T['win_funds'] = _wfr
        td_funds_add(_wfr)
        return
    di = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
    T['diff'] = di
    _wdi = td_world_clamp(T.get('world', G.get('td_world', 0)))
    _lvl = max(1, min(td_max_level(di), int(T.get('level', 1) or 1)))
    T['world'] = _wdi
    _arrk = td_diff_keys(di)[0]
    _wp = G.get(_arrk)
    if not isinstance(_wp, list):
        _wp = [0] * TD_WORLDS
        G[_arrk] = _wp
    while len(_wp) < TD_WORLDS:
        _wp.append(0)
    _old_cl = int(_wp[_wdi] or 0)
    _was_claimed = td_world_reward_claimed(_wdi, di)
    _wmx = td_max_level(di)
    _wp[_wdi] = max(0, min(_wmx, max(_old_cl, _lvl)))
    G[_arrk] = _wp[:TD_WORLDS]
    G['td_world'] = _wdi
    if di == 0:
        G['td_prog'] = min(TD_LEVELS, (_wp[_wdi] + 1) if _wp[_wdi] < TD_WORLD_LEVELS else TD_LEVELS)
    _wr_msg = None
    _wrc = _was_claimed
    if _lvl >= TD_WORLD_REWARD_LEVEL and not _wrc:
        _rinfo = td_grant_world_reward(_wdi, di)
        if _rinfo:
            _wr_msg = _rinfo.get('msg')
    elif _lvl == TD_WORLD_REWARD_LEVEL and _wrc:
        _wr_msg = '第12关%s奖励：%s（已领取）' % (td_diff_word(di), TD_DEFS[TD_WORLD_DEFS[_wdi]['reward']]['name'])
    T['expert_medal_new'] = 0
    if di == 2 and _lvl >= td_max_level(2) and td_grant_expert_medal(_wdi):
        T['expert_medal_new'] = 1
        _mc = td_expert_medal_count()
        _mt = '专家首通勋章+1（%d/10）· 经费+300%s' % (_mc, ' · 全通称号：时空统帅' if _mc >= TD_WORLDS else '')
        _wr_msg = ((_wr_msg + ' · ') if _wr_msg else '') + _mt
    T['world_reward_msg'] = _wr_msg
    T['chest'] = td_make_chest(_lvl, _wdi)
    _wfr = 500
    T['win_funds'] = _wfr
    td_funds_add(_wfr)


def td_update(T, dt):
    td_ensure_prog()
    td_def_shield_tick(T, dt)
    T['t'] += dt
    if T.get('cds'):
        for _ck in list(T['cds'].keys()):
            if T['cds'][_ck] > 0:
                T['cds'][_ck] = max(0.0, T['cds'][_ck] - dt)
    T['cmd_t'] = max(0.0, T.get('cmd_t', 0.0) - dt)
    if T.get('jam_t', 0.0) > 0:
        T['jam_t'] = max(0.0, T['jam_t'] - dt)
    if T.get('speed_boost_t', 0.0) > 0:
        T['speed_boost_t'] = max(0.0, T['speed_boost_t'] - dt)
    for c in T.get('coins', []):
        if c.get('fly'):
            c['ft'] = c.get('ft', 0.0) + dt
            _fd = max(0.05, c.get('fdur', 0.46))
            _f = max(0.0, min(1.0, c['ft'] / _fd))
            _e = _f * _f * (3.0 - 2.0 * _f)
            _x0 = c.get('fx0', c.get('x', 620))
            _y0 = c.get('fy0', c.get('y', 400))
            _tx = c.get('tx', 492)
            _ty = c.get('ty', 22)
            _cx = c.get('cx', (_x0 + _tx) * 0.5)
            _cy = c.get('cy', min(_y0, _ty) - 110)
            c['x'] = (1 - _e) ** 2 * _x0 + 2 * (1 - _e) * _e * _cx + _e ** 2 * _tx
            c['y'] = (1 - _e) ** 2 * _y0 + 2 * (1 - _e) * _e * _cy + _e ** 2 * _ty
            if _f >= 1.0:
                T['charge'] = min(td_energy_max(), int(T.get('charge', 0)) + 1)
                td_fx(T, 'ring', _tx, _ty, '', 0.32, 18.0)
                td_snd('click', 0.03)
                c['_done'] = True
            continue
        c['t'] = c.get('t', 0.0) + dt
        c.setdefault('vx', random.uniform(-24, 24))
        c.setdefault('vy', random.uniform(-18, 18))
        c.setdefault('ph', random.random() * 6.0)
        c['vx'] += (math.cos(c['t'] * 1.7 + c['ph']) * 26.0 + random.uniform(-18, 18)) * dt
        c['vy'] += (math.sin(c['t'] * 1.3 + c['ph'] * 1.7) * 22.0 + random.uniform(-14, 14)) * dt
        _sp = math.hypot(c['vx'], c['vy'])
        if _sp > 34.0:
            c['vx'] = c['vx'] / _sp * 34.0
            c['vy'] = c['vy'] / _sp * 34.0
        c['x'] = c.get('x', 620) + c['vx'] * dt
        c['y'] = c.get('y', 400) + c['vy'] * dt
        if c['x'] < 122:
            c['x'] = 122
            c['vx'] = abs(c['vx'])
        elif c['x'] > TD_W - 26:
            c['x'] = TD_W - 26
            c['vx'] = -abs(c['vx'])
        _yt = TD_FY0 + 26
        _yb = TD_FY0 + TD_ROWS * TD_LH - 26
        if c['y'] < _yt:
            c['y'] = _yt
            c['vy'] = abs(c['vy'])
        elif c['y'] > _yb:
            c['y'] = _yb
            c['vy'] = -abs(c['vy'])
    if T.get('coins'):
        T['coins'] = [c for c in T['coins'] if not c.get('_done') and (c.get('fly') or c.get('t', 0.0) < c.get('life', 14.0))]
    for f in T['fx']:
        f['t'] += dt
    T['fx'] = [f for f in T['fx'] if f['t'] < f['dur']]
    keep_p = []
    for pj in T['projs']:
        pj['t'] += dt
        if pj['t'] < pj['dur']:
            keep_p.append(pj)
            continue
        if pj.get('hitdmg'):
            tg = pj.get('tg')
            ex = tg['x'] if (tg is not None and tg in T['enemies']) else pj['x1']
            ey = tg['y'] if (tg is not None and tg in T['enemies']) else pj['y1']
            for e in T['enemies']:
                if e['hp'] > 0 and math.hypot(e['x'] - ex, e['y'] - ey) <= pj['splash']:
                    e['killer'] = pj.get('src', e.get('killer'))
                    td_enemy_damage(e, pj['hitdmg'])
                    td_set_dmg(T, e['x'], e['y'], pj['hitdmg'], '#ffcf7a')
                    e['hit'] = 0.12
                    if pj.get('slow'):
                        e['slow_t'] = max(e.get('slow_t', 0.0), float(pj['slow']))
                        if pj.get('ice'):
                            e['ice_t'] = max(e.get('ice_t', 0.0), float(pj['slow']))
            if pj.get('splash', 0.0) >= 24.0:
                td_fx(T, 'boom', ex, ey, '', 0.28, pj['splash'] * 0.8)
                td_snd('boom', 0.12)
            else:
                td_fx(T, 'boom', ex, ey, '', 0.10, max(8.0, pj['splash'] * 0.8))
    T['projs'] = keep_p
    _ch = T.get('chest')
    if T.get('state') == 'win' and _ch and _ch.get('stage') == 1:
        _ch['rt'] = _ch.get('rt', 0.0) + dt
        td_ensure_prog()
        while _ch['rt'] >= 0.14 and _ch['rn'] < len(_ch['rewards']):
            _ch['rt'] -= 0.14
            _rw = _ch['rewards'][_ch['rn']]
            td_shard_add(_rw['kind'], _rw['n'])
            _ch['rn'] += 1
        if _ch['rn'] >= len(_ch['rewards']):
            _ch['stage'] = 2
            _ch['rt'] = 0.0
    if T['state'] == 'win' or T['state'] == 'lose':
        return
    td_prod_update(T, dt, False)
    if T['state'] == 'prep':
        T['prep_t'] -= dt
        if T['prep_t'] <= 0:
            td_start_wave(T)
        return
    T['spawn_t'] += dt
    while T['spawns'] and T['spawns'][0][0] <= T['spawn_t']:
        _, tp, row = T['spawns'].pop(0)
        T['enemies'].append(td_new_enemy(T, tp, row, T['wave']))
    for e in T['enemies']:
        e['bob'] = e.get('bob', 0.0) + dt * 6.0
        if e.get('hit', 0.0) > 0:
            e['hit'] -= dt
        if e.get('ice_t', 0.0) > 0:
            e['ice_t'] = max(0.0, e['ice_t'] - dt)
        if e.get('fire_t', 0.0) > 0:
            e['fire_t'] = max(0.0, e['fire_t'] - dt)
        if e.get('heal_t', 0.0) > 0:
            e['heal_t'] = max(0.0, e['heal_t'] - dt)
        if e.get('burn_t', 0.0) > 0 and e.get('hp', 0) > 0:
            e['burn_t'] = max(0.0, e['burn_t'] - dt)
            _bd = e.get('burn_dps', 0.0) * dt
            e['killer'] = 'flamer'
            td_enemy_damage(e, _bd)
            e['burn_fx_t'] = e.get('burn_fx_t', 0.0) + dt
            if e['burn_fx_t'] >= 0.45:
                e['burn_fx_t'] = 0.0
                td_fx(T, 'text', e['x'] + random.uniform(-8, 8), e['y'] - 22, '-%d' % max(1, round(e.get('burn_dps', 0.0) * 0.45)), 0.55)
                td_fx(T, 'boom', e['x'] + random.uniform(-8, 8), e['y'] + random.uniform(-8, 4), '', 0.22, 12.0)
    _wa = float(td_skin_eff_fast('watch').get('aura', 0.0))
    _sa = float(td_skin_eff_fast('signal').get('aura', 0.0))
    for _sd0 in T['defs']:
        if td_arch(_sd0['kind']) == 'watch':
            _wa = max(_wa, float(td_skin_eff_fast(_sd0['kind']).get('aura', 0.0)))
        elif td_arch(_sd0['kind']) == 'signal':
            _sa = max(_sa, float(td_skin_eff_fast(_sd0['kind']).get('aura', 0.0)))
    _ak = (T.get('cmd_t', 0.0) > 0, _wa, _sa, tuple((d['id'], d['kind'], d['col'], d['row'], d.get('star', 1)) for d in T['defs']))
    if T.get('_auraKey') == _ak and T.get('_auraMap') is not None:
        aura = T['_auraMap']
        spd_aura = T['_spdAuraMap']
    else:
        aura = {}
        spd_aura = {}
        for d in T['defs']:
            n = 0.0
            for o in T['defs']:
                if td_arch(o['kind']) != 'watch' or o['id'] == d['id']:
                    continue
                ost = o['star']
                near = abs(o['col'] - d['col']) <= 1 and abs(o['row'] - d['row']) <= 1
                if ost >= 5:
                    near = True
                if not near:
                    continue
                _om = min(1.6, float(TD_DEFS.get(o['kind'], {}).get('fac_mul', 1.0) or 1.0))
                _oam = TD_NEW_META.get(o['kind']) or {}
                if _oam:
                    _om *= 1.0 + (float(_oam.get('sk3_mul', 0.0)) if ost >= 3 else 0.0) + (float(_oam.get('sk5_mul', 0.0)) if ost >= 5 else 0.0)
                n += (0.2 if ost < 2 else (0.3 if ost == 2 else (0.45 if ost < 5 else 0.5))) * _om
            n += _wa
            aura[d['id']] = 1.0 + n
            if T.get('cmd_t', 0.0) > 0:
                aura[d['id']] *= 1.5
            spd_aura[d['id']] = 0.0
        for o in T['defs']:
            if td_arch(o['kind']) != 'signal':
                continue
            ost = o['star']
            _om = min(1.6, float(TD_DEFS.get(o['kind'], {}).get('fac_mul', 1.0) or 1.0))
            _oam = TD_NEW_META.get(o['kind']) or {}
            if _oam:
                _om *= 1.0 + (float(_oam.get('sk3_mul', 0.0)) if ost >= 3 else 0.0) + (float(_oam.get('sk5_mul', 0.0)) if ost >= 5 else 0.0)
            amp = ((0.25 if ost < 2 else (0.30 if ost == 2 else 0.40))) * _om + _sa
            for d in T['defs']:
                if d['id'] != o['id'] and abs(o['col'] - d['col']) <= 1 and abs(o['row'] - d['row']) <= 1:
                    spd_aura[d['id']] = spd_aura.get(d['id'], 0.0) + amp
            if ost >= 5:
                for d in T['defs']:
                    spd_aura[d['id']] = spd_aura.get(d['id'], 0.0) + 0.15
        T['_auraKey'] = _ak
        T['_auraMap'] = aura
        T['_spdAuraMap'] = spd_aura
    if T.get('ult_queue') and any(e['hp'] > 0 for e in T['enemies']):
        _q = T['ult_queue'][:]
        T['ult_queue'] = []
        for _did in _q:
            _dd = next((q2 for q2 in T['defs'] if q2['id'] == _did), None)
            if _dd is not None:
                td_cast_ult(T, _dd)
    for d in T['defs']:
        _p0 = len(T['projs'])
        D = TD_DEFS[d['kind']]
        _dk = td_arch(d['kind'])
        if _dk == 'trap':
            if any(e.get('hp', 0) > 0 and e['row'] == d['row'] and abs(e['x'] - d['x']) <= 50 for e in T['enemies']):
                td_trap_explode(T, d)
            continue
        if _dk == 'onegun':
            if any(e.get('hp', 0) > 0 for e in T['enemies']):
                d['cd'] = float(d.get('cd', 0.55)) - dt
                if d['cd'] <= 0:
                    td_onegun_fire(T, d, 1.0, True)
            continue
        if d['flash'] > 0:
            d['flash'] -= dt
        if d.get('invuln', 0.0) > 0:
            d['invuln'] -= dt
        if d.get('ult_flash', 0.0) > 0:
            d['ult_flash'] -= dt
        if d.get('ult_buff', 0.0) > 0:
            d['ult_buff'] = max(0.0, d['ult_buff'] - dt)
        st = d['star']
        if D['dmg'] > 0:
            d['cd'] -= dt
            if _dk == 'mg' and st >= 5:
                d['ult_cd'] -= dt
                if d['ult_cd'] <= 0:
                    d['ult_cd'] = 6.0
                    smu = td_star_mul(st) * aura[d['id']]
                    rowes = [e for e in T['enemies'] if e['row'] == d['row'] and e['hp'] > 0]
                    if rowes:
                        td_fx(T, 'text', d['x'], d['y'] - 36, '弹幕风暴！', 1.0)
                        for e in rowes:
                            e['killer'] = 'mg'
                            td_enemy_damage(e, D['dmg'] * smu * 4.0)
                            td_set_dmg(T, e['x'], e['y'], D['dmg'] * smu * 4.0, '#ffe27a')
                            e['hit'] = 0.12
                            for _ in range(2):
                                T['projs'].append({'x0': d['x'], 'y0': d['y'] + random.uniform(-10, 10), 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.18, 'arc': 0.0})
            if d['cd'] <= 0:
                _ske = td_skin_eff_fast(d['kind'])
                _skdm = 1.0 + float(_ske.get('dmg', 0.0))
                _mfd = TD_NEW_META.get(d['kind']) or TD_ORIG_TUNE.get(d['kind']) or {}
                _fdmg = float(_mfd.get('sk_dmg', 0.0) or 0.0)
                _fspd = float(_mfd.get('sk_spd', 0.0) or 0.0)
                _frng = float(_mfd.get('sk_rng', 0.0) or 0.0)
                _f5m = (float(_mfd.get('sk5_mul', 0.0) or 0.0) if st >= 5 else 0.0)
                _f5s = (float(_mfd.get('sk5_spd', 0.0) or 0.0) if st >= 5 else 0.0)
                _f5r = (float(_mfd.get('sk5_rng', 0.0) or 0.0) if st >= 5 else 0.0)
                _krng = D['range'] * (1.0 + float(_ske.get('range', 0.0)) + max(0, st - 1) * _frng + _f5r)
                cand = []
                for e in T['enemies']:
                    if e.get('hp', 0) <= 0:
                        continue
                    if _dk == 'mg' and e['row'] != d['row']:
                        continue
                    dist = math.hypot(e['x'] - d['x'], e['y'] - d['y'])
                    if dist <= _krng:
                        cand.append(e)
                if cand:
                    tg = min(cand, key=lambda e: e['x'])
                    _ub = d.get('ult_buff', 0.0) > 0
                    _am = aura.get(d['id'], 1.0)
                    _sm = td_star_mul(st) * _am * _skdm * (1.0 + max(0, st - 1) * _fdmg) * (1.0 + _f5m)
                    _spd = (1.0 + spd_aura.get(d['id'], 0.0) + (1.5 if T.get('speed_boost_t', 0.0) > 0 else 0.0) + float(_ske.get('spd', 0.0)) + max(0, st - 1) * _fspd + _f5s) * td_world_spd_mul(T.get('world'))
                    _nk = _dk
                    d['flash'] = 0.08
                    d['shotn'] = d.get('shotn', 0) + 1
                    if _nk in ('flamer', 'laser', 'tesla', 'sniper', 'icetower', 'cannon', 'minigun', 'bunker', 'minefield', 'artillery', 'drone'):
                        if _nk == 'flamer':
                            d['cd'] = D['cd'] / _spd
                            _es = [e for e in cand if e['row'] == d['row'] and abs(e['x'] - d['x']) <= _krng + (20 if st >= 2 else 0)]
                            for e in _es:
                                nd = D['dmg'] * _sm * (1.25 if st >= 3 else 1.0) * (1.5 if st >= 5 else 1.0) * (1.3 if _ub else 1.0)
                                e['killer'] = 'flamer'
                                td_enemy_damage(e, nd * 0.55)
                                td_set_dmg(T, e['x'], e['y'], nd * 0.55, '#ffb066')
                                e['hit'] = 0.08
                                e['burn_t'] = max(e.get('burn_t', 0.0), 2.2)
                                e['burn_dps'] = max(e.get('burn_dps', 0.0), nd * 0.45 / 2.2)
                                if st >= 5:
                                    e['slow_t'] = max(e.get('slow_t', 0.0), 0.8)
                                T['projs'].append({'x0': d['x'], 'y0': d['y'] - 2, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.12, 'arc': 0.0, 'src': 'flamer'})
                            td_snd('shot', 0.05)
                        elif _nk == 'laser':
                            d['cd'] = D['cd'] / _spd
                            _base = D['dmg'] * _sm * (1.25 if st >= 3 else 1.0) * (1.3 if _ub else 1.0)
                            _rowes = sorted([e for e in cand if e['row'] == d['row']], key=lambda e: e['x'])
                            tg = _rowes[0] if _rowes else tg
                            _hits = [(tg, 1.0)]
                            if st >= 2:
                                for e in _rowes[1:2]:
                                    _hits.append((e, 0.6))
                            if st >= 5:
                                for e in _rowes[1:]:
                                    _hits.append((e, 0.6))
                            for e, k in _hits:
                                nd = _base * k
                                e['killer'] = 'laser'
                                td_enemy_damage(e, nd)
                                td_set_dmg(T, e['x'], e['y'], nd, '#5fe8ff')
                                e['hit'] = 0.12
                            T['projs'].append({'x0': d['x'], 'y0': d['y'], 'x1': min(TD_W - 20, d['x'] + D['range']), 'y1': d['y'], 't': 0.0, 'dur': 0.14, 'arc': 0.0, 'src': 'laser'})
                            td_snd('shot', 0.05)
                        elif _nk == 'tesla':
                            d['cd'] = D['cd'] / _spd
                            _cn = 2 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0) + (2 if st >= 5 else 0) + (1 if _ub else 0)
                            _es = sorted(cand, key=lambda e: math.hypot(e['x'] - d['x'], e['y'] - d['y']))[:_cn]
                            _px0, _py0 = d['x'], d['y'] - 2
                            for ci, e in enumerate(_es):
                                nd = D['dmg'] * _sm * (1.2 if st >= 3 else 1.0) * (1.3 if _ub else 1.0) * (0.85 ** ci)
                                e['killer'] = 'tesla'
                                td_enemy_damage(e, nd)
                                td_set_dmg(T, e['x'], e['y'], nd, '#c9b0ff')
                                e['hit'] = 0.1
                                T['projs'].append({'x0': _px0, 'y0': _py0, 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.12, 'arc': 0.0, 'src': 'tesla'})
                                _px0, _py0 = e['x'], e['y']
                            td_snd('shot', 0.05)
                        elif _nk == 'sniper':
                            d['cd'] = D['cd'] / _spd * (0.9 if st >= 2 else 1.0)
                            tg = max(cand, key=lambda e: e['x'])
                            nd = D['dmg'] * _sm * (1.3 if st >= 3 else 1.0) * (1.3 if _ub else 1.0)
                            if st >= 5 and tg['hp'] < tg['maxhp'] * 0.35:
                                nd *= 2.0
                            _sdst = math.hypot(tg['x'] - d['x'], tg['y'] - d['y'])
                            T['projs'].append({'x0': d['x'], 'y0': d['y'] - 2, 'x1': tg['x'], 'y1': tg['y'], 't': 0.0,
                                               'dur': clamp(_sdst / 1700.0, 0.05, 0.22), 'arc': 0.0,
                                               'hitdmg': nd, 'splash': 4.0, 'tg': tg, 'src': 'sniper'})
                            td_snd('shot', 0.06)
                        elif _nk == 'icetower':
                            d['cd'] = D['cd'] / _spd
                            _es = sorted(cand, key=lambda e: math.hypot(e['x'] - d['x'], e['y'] - d['y']))[:(2 if st >= 2 else 1) + (1 if st >= 5 else 0)]
                            for e in _es:
                                nd = D['dmg'] * _sm * (1.25 if st >= 3 else 1.0) * (1.3 if _ub else 1.0)
                                e['killer'] = 'icetower'
                                td_enemy_damage(e, nd)
                                td_set_dmg(T, e['x'], e['y'], nd, '#8fe3f0')
                                e['hit'] = 0.1
                                _sl = 2.0 + (0.6 if st >= 3 else 0.0) + (1.5 if st >= 5 else 0.0) + (1.0 if _ub else 0.0)
                                e['slow_t'] = max(e.get('slow_t', 0.0), _sl)
                                e['ice_t'] = max(e.get('ice_t', 0.0), _sl)
                                T['projs'].append({'x0': d['x'], 'y0': d['y'], 'x1': e['x'], 'y1': e['y'], 't': 0.0, 'dur': 0.12, 'arc': 0.0, 'src': _nk})
                            td_snd('shot', 0.05)
                        elif _nk == 'cannon':
                            d['cd'] = D['cd'] / _spd * (0.9 if st >= 2 else 1.0)
                            td_shoot(T, d, tg, _am * (1.25 if st >= 3 else 1.0) * (1.3 if _ub else 1.0))
                            if st >= 2:
                                others = [e for e in cand if e is not tg and e.get('hp', 0) > 0]
                                others.sort(key=lambda e: e['x'])
                                for extra in others[:1]:
                                    td_shoot(T, d, extra, _am * 0.8)
                        elif _nk == 'minigun':
                            d['spin'] = min(2.5 + (2.0 if st >= 5 else 0.0), d.get('spin', 0.0) + 1.0)
                            d['cd'] = D['cd'] / _spd * (0.75 if st >= 2 else 1.0) * (0.8 if st >= 3 else 1.0)
                            nd = D['dmg'] * _sm * (1.0 + 0.09 * d['spin']) * (1.15 if st >= 3 else 1.0) * (1.3 if _ub else 1.0)
                            T['projs'].append({'x0': d['x'], 'y0': d['y'] - 2 + random.uniform(-5, 5), 'x1': tg['x'] + random.uniform(-6, 6), 'y1': tg['y'] + random.uniform(-6, 6), 't': 0.0, 'dur': 0.12, 'arc': 0.0,
                                               'hitdmg': nd, 'splash': 4.0, 'tg': tg, 'src': 'minigun'})
                            td_snd('shot', 0.04)
                        elif _nk == 'bunker':
                            d['cd'] = D['cd'] / _spd * (0.85 if st >= 3 else 1.0)
                            td_shoot(T, d, tg, _am * (1.2 if st >= 3 else 1.0) * (1.3 if _ub else 1.0))
                        elif _nk == 'minefield':
                            d['cd'] = D['cd'] / _spd
                            _n = 1 + (1 if st >= 2 else 0) + (1 if st >= 5 else 0)
                            _es = sorted(cand, key=lambda e: e['x'])[:_n]
                            for e in _es:
                                T['projs'].append({'x0': d['x'], 'y0': d['y'], 'x1': e['x'] + random.uniform(-10, 10), 'y1': e['y'] + random.uniform(-10, 10), 't': 0.0, 'dur': 0.35,
                                                   'arc': 78.0, 'hitdmg': D['dmg'] * _sm * (1.25 if st >= 3 else 1.0) * (1.3 if _ub else 1.0), 'splash': D['splash'], 'tg': e, 'src': 'minefield'})
                            td_snd('shot', 0.05)
                        elif _nk == 'artillery':
                            d['cd'] = D['cd'] / _spd
                            _n = 1 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0) + (2 if st >= 5 else 0)
                            _es = sorted(cand, key=lambda e: e['x'])[:_n]
                            for e in _es:
                                td_shoot(T, d, e, _am * (1.2 if st >= 3 else 1.0) * (1.3 if _ub else 1.0))
                        elif _nk == 'drone':
                            d['cd'] = D['cd'] / _spd
                            _n = 1 + (1 if st >= 2 else 0) + (2 if st >= 5 else 0)
                            _es = sorted(cand, key=lambda e: e['x'])[:_n]
                            for e in _es:
                                T['projs'].append({'x0': d['x'] + random.uniform(-14, 14), 'y0': d['y'] - 8.0, 'x1': e['x'] + random.uniform(-8, 8), 'y1': e['y'] + random.uniform(-8, 8), 't': 0.0, 'dur': 0.40,
                                                   'arc': 0.0, 'hitdmg': D['dmg'] * _sm * (1.25 if st >= 3 else 1.0) * (1.3 if _ub else 1.0), 'splash': 34.0, 'tg': e, 'src': 'drone'})
                            td_snd('shot', 0.05)
                    else:
                        d['cd'] = D['cd'] / (2.5 if (_dk == 'mg' and _ub) else 1.0) * (0.5 if (_dk == 'mortar' and _ub) else 1.0) / _spd
                        dm = 1.0
                        if _dk == 'mg' and _ub:
                            dm *= 1.3
                        if _dk == 'mortar' and st >= 3:
                            dm = 1.25
                        td_shoot(T, d, tg, _am * dm * _skdm)
                        if _dk == 'mg' and st >= 2 and d['shotn'] % (4 if st >= 3 else 5) == 0:
                            pier = D['dmg'] * td_star_mul(st) * _am * (2.0 if st >= 3 else 1.0)
                            for e2 in T['enemies']:
                                if e2['row'] == d['row'] and e2['hp'] > 0:
                                    e2['killer'] = 'mg'
                                    td_enemy_damage(e2, pier)
                                    td_set_dmg(T, e2['x'], e2['y'], pier, '#8fe3ff')
                                    e2['hit'] = 0.12
                            T['projs'].append({'x0': d['x'], 'y0': d['y'], 'x1': TD_W - 20, 'y1': d['y'], 't': 0.0, 'dur': 0.22, 'arc': 0.0, 'src': 'mg'})
                            td_fx(T, 'text', d['x'], d['y'] - 30, '穿甲弹', 0.6)
                        if _dk == 'mortar' and st >= 2:
                            others = [e for e in cand if e is not tg and e.get('hp', 0) > 0]
                            others.sort(key=lambda e: e['x'])
                            for extra in others[:1 if st < 3 else 2]:
                                td_shoot(T, d, extra, _am * 0.9)
                        if _dk == 'missile' and st >= 2:
                            others = [e for e in T['enemies'] if e is not tg and e.get('hp', 0) > 0]
                            others.sort(key=lambda e: e['x'])
                            for extra in others[:1 if st < 3 else 2]:
                                td_shoot(T, d, extra, _am * 0.8)
                elif _dk == 'minigun':
                    d['spin'] = 0.0
            if _dk == 'mortar' and st >= 5:
                d['ult_cd'] -= dt
                if d['ult_cd'] <= 0:
                    d['ult_cd'] = 5.0
                    es5 = sorted([e for e in T['enemies'] if e['hp'] > 0], key=lambda e: e['x'])[:4]
                    if es5:
                        td_fx(T, 'text', d['x'], d['y'] - 36, '火雨风暴！', 1.0)
                        for e5 in es5:
                            T['projs'].append({'x0': d['x'] + random.uniform(-12, 12), 'y0': d['y'] - 10, 'x1': e5['x'] + random.uniform(-16, 16), 'y1': e5['y'] + random.uniform(-16, 16),
                                               't': 0.0, 'dur': 0.62, 'arc': 110.0, 'hitdmg': D['dmg'] * td_star_mul(st) * aura[d['id']] * 1.6, 'splash': 52.0, 'tg': e5, 'src': 'mortar'})
            if _dk == 'missile' and st >= 5:
                d['ult_cd'] -= dt
                if d['ult_cd'] <= 0:
                    best = None
                    bs = 0
                    for e in T['enemies']:
                        if e['hp'] <= 0:
                            continue
                        cc = sum(1 for o in T['enemies'] if o['hp'] > 0 and math.hypot(o['x'] - e['x'], o['y'] - e['y']) <= 160)
                        if cc > bs:
                            bs = cc
                            best = e
                    if best is not None:
                        d['ult_cd'] = 4.0
                        nd = D['dmg'] * td_star_mul(st) * aura[d['id']] * 3.5
                        for e in T['enemies']:
                            if e['hp'] > 0 and math.hypot(e['x'] - best['x'], e['y'] - best['y']) <= 160:
                                e['killer'] = 'missile'
                                td_enemy_damage(e, nd)
                                td_set_dmg(T, e['x'], e['y'], nd, '#ffb066')
                                e['hit'] = 0.2
                        td_fx(T, 'boom', best['x'], best['y'], '核弹头！', 0.7, 150.0)
                        T['projs'].append({'x0': best['x'], 'y0': -60.0, 'x1': best['x'], 'y1': best['y'], 't': 0.0, 'dur': 0.5, 'arc': 0.0, 'missile': True, 'src': 'missile'})
        elif _dk == 'barracks':
            mine = [sd for sd in T['soldiers'] if sd['src'] == d['id'] and sd['hp'] > 0]
            maxs = 2 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0)
            d['sold_cd'] -= dt
            if len(mine) < maxs and d['sold_cd'] <= 0:
                d['sold_cd'] = 2.6 if st >= 5 else 4.0
                sm = td_star_mul(st) * (1.3 if st >= 2 else 1.0) * (1.5 if st >= 3 else 1.0) * (2.0 if st >= 5 else 1.0) * float(D.get('fac_mul', 1.0) or 1.0)
                _bm = TD_NEW_META.get(d['kind']) or {}
                if _bm:
                    sm *= 1.0 + (float(_bm.get('sk3_mul', 0.0)) if st >= 3 else 0.0) + (float(_bm.get('sk5_mul', 0.0)) if st >= 5 else 0.0)
                T['soldiers'].append({'src': d['id'], 'x': d['x'] + 26, 'y': d['y'] + 8, 'row': d['row'], 'hp': 42.0 * sm, 'maxhp': 42.0 * sm, 'dps': 8.0 * sm, 'cd': 0.0})
        elif _dk == 'hospital':
            _hf = float(D.get('fac_mul', 1.0) or 1.0)
            hr = 16.0 * td_star_mul(st) * (1.5 if st >= 2 else 1.0) * (1.6 if st >= 3 else 1.0) * (1.0 + float(td_skin_eff_fast(d['kind']).get('aura', 0.0))) * _hf
            _hm = TD_NEW_META.get(d['kind']) or {}
            if _hm:
                hr *= 1.0 + (float(_hm.get('sk3_mul', 0.0)) if st >= 3 else 0.0) + (float(_hm.get('sk5_mul', 0.0)) if st >= 5 else 0.0)
            for o in T['defs']:
                if o['id'] != d['id'] and math.hypot(o['x'] - d['x'], o['y'] - d['y']) <= TD_DEF_SHIELD_RANGE and o['hp'] < o['maxhp']:
                    o['hp'] = min(o['maxhp'], o['hp'] + hr * dt)
            for sd in T['soldiers']:
                if sd['hp'] < sd['maxhp'] and math.hypot(sd['x'] - d['x'], sd['y'] - d['y']) <= TD_DEF_SHIELD_RANGE:
                    sd['hp'] = min(sd['maxhp'], sd['hp'] + 12.0 * dt * _hf)
            if st >= 5:
                d['ult_cd'] -= dt
                if d['ult_cd'] <= 0:
                    d['ult_cd'] = 4.0
                    _hcaps = td_def_shield_caps(T)
                    for o in T['defs']:
                        o['hp'] = min(o['maxhp'], o['hp'] + o['maxhp'] * 0.15)
                        _hcap = float(_hcaps.get(o['id'], 0.0))
                        if _hcap > 0:
                            o['shp'] = min(_hcap, float(o.get('shp', 0.0) or 0.0) + _hcap * 0.2)
                    T['base_hp'] = min(100, T['base_hp'] + 2)
                    td_fx(T, 'text', d['x'], d['y'] - 34, '战场复活！护盾充能！', 1.0)
        _rk0 = d['kind']
        if _rk0 in TD_NEW_META:
            for _pj in T['projs'][_p0:]:
                _ps = _pj.get('src')
                if _ps is None or _ps == _dk:
                    _pj['src'] = _rk0
    for sd in T['soldiers']:
        if sd['hp'] <= 0:
            continue
        src = next((d for d in T['defs'] if d['id'] == sd['src']), None)
        if src is None:
            sd['hp'] = 0
            continue
        home_x = src['x'] + 26
        es = [e for e in T['enemies'] if e.get('hp', 0) > 0 and e['row'] == sd['row']]
        near = min(es, key=lambda e: abs(e['x'] - sd['x'])) if es else None
        if near is not None:
            if abs(near['x'] - sd['x']) > 26 and near['x'] > sd['x']:
                sd['x'] = min(sd['x'] + 46.0 * dt, near['x'] - 24)
            elif abs(near['x'] - sd['x']) <= 30:
                sd['cd'] -= dt
                if sd['cd'] <= 0:
                    _bub = src.get('ult_buff', 0.0) > 0
                    sd['cd'] = 0.25 if _bub else 0.5
                    _sdd = sd['dps'] * (1.5 if _bub else 1.0) * (1.0 + float(td_skin_eff_fast(src.get('kind', 'barracks')).get('dmg', 0.0)))
                    _sdd_d = math.hypot(near['x'] - sd['x'], near['y'] - sd['y'])
                    T['projs'].append({'x0': sd['x'] + 10, 'y0': sd['y'] - 8, 'x1': near['x'], 'y1': near['y'], 't': 0.0,
                                       'dur': clamp(_sdd_d / 1250.0, 0.05, 0.18), 'arc': 0.0,
                                       'hitdmg': _sdd, 'splash': 4.0, 'tg': near, 'src': 'barracks'})
            elif near['x'] < sd['x']:
                sd['x'] = max(home_x, sd['x'] - 40.0 * dt)
        else:
            if sd['x'] > home_x:
                sd['x'] = max(home_x, sd['x'] - 36.0 * dt)
    for c in T.get('carts', []):
        if c.get('state') == 'run':
            c['x'] += 760.0 * dt
            for e in T['enemies']:
                if e['hp'] > 0 and e['row'] == c['row'] and abs(e['x'] - c['x']) <= 58:
                    e['hp'] = 0
                    e['killer'] = 'cart'
                    td_fx(T, 'boom', e['x'], e['y'], '', 0.32, 26.0)
            if c['x'] > TD_W + 40:
                c['state'] = 'done'
    _eb = []
    for b in T.get('ebullets', []):
        b['x'] += b['vx'] * dt
        b['t'] = b.get('t', 0.0) + dt
        if b['x'] < 40 or b['x'] > TD_W:
            continue
        hit = None
        for d in T['defs']:
            if d['row'] == b['row'] and abs(d['x'] - b['x']) <= 28 and d.get('invuln', 0.0) <= 0:
                if hit is None or abs(d['x'] - b['x']) < abs(hit['x'] - b['x']):
                    hit = d
        if hit is None:
            for sd in T['soldiers']:
                if sd['hp'] > 0 and sd['row'] == b['row'] and abs(sd['x'] - b['x']) <= 22:
                    hit = sd
                    break
        if hit is not None:
            if 'kind' in hit:
                td_def_damage(T, hit, b['dmg'])
            else:
                hit['hp'] -= b['dmg']
                if 'flash' in hit:
                    hit['flash'] = 0.08
            td_set_dmg(T, hit['x'], hit['y'] - 18, b['dmg'], '#ff9a80')
            td_fx(T, 'boom', b['x'], b['y'], '', 0.18, 10.0)
            continue
        _eb.append(b)
    T['ebullets'] = _eb
    _ep = []
    for gp in T.get('eprojs', []):
        gp['t'] = gp.get('t', 0.0) + dt
        if gp['t'] < gp['dur']:
            _ep.append(gp)
            continue
        _ex, _ey = gp['x1'], gp['y1']
        _gr, _gd = float(gp.get('r', 54.0)), float(gp.get('dmg', 30.0))
        _hit_any = False
        for d in T['defs']:
            if d.get('hp', 0) > 0 and d.get('invuln', 0.0) <= 0 and math.hypot(d['x'] - _ex, d['y'] - _ey) <= _gr:
                td_def_damage(T, d, _gd)
                td_set_dmg(T, d['x'], d['y'] - 18, _gd, '#ffb06a')
                _hit_any = True
        for sd in T['soldiers']:
            if sd.get('hp', 0) > 0 and math.hypot(sd['x'] - _ex, sd['y'] - _ey) <= _gr:
                sd['hp'] -= _gd * 0.8
                td_set_dmg(T, sd['x'], sd['y'] - 18, _gd * 0.8, '#ffb06a')
                _hit_any = True
        td_fx(T, 'boom', _ex, _ey, '', 0.36, _gr * 0.9)
        if _hit_any:
            td_snd('boom', 0.10)
    T['eprojs'] = _ep
    sol_blk = {}
    for sd in T['soldiers']:
        if sd['hp'] > 0:
            sol_blk.setdefault(sd['row'], []).append(sd)
    _w_enemy_spd = td_world_enemy_spd_mul(T.get('world')) * td_dung_spd_mul(T)
    _auras = []
    for _ae in T['enemies']:
        if _ae.get('hp', 0) > 0:
            _au = TD_ENEMIES.get(_ae.get('tp'), {}).get('aura')
            if _au:
                _auras.append((_ae, _au))
    _sum_new = []
    _split_new = []
    for e in T['enemies']:
        if e['hp'] <= 0:
            continue
        E = TD_ENEMIES[e['tp']]
        if e.get('sh_hit', 0.0) > 0:
            e['sh_hit'] = max(0.0, e['sh_hit'] - dt)
        if e.get('sh_break', 0.0) > 0:
            e['sh_break'] = max(0.0, e['sh_break'] - dt)
        _spd_mul = 1.0
        _dps_mul = 1.0
        for _ae, _au in _auras:
            if _ae is not e and _ae.get('hp', 0) > 0 and math.hypot(_ae['x'] - e['x'], _ae['y'] - e['y']) <= float(_au.get('r', 140.0)):
                _spd_mul += float(_au.get('spd', 0.0))
                _dps_mul += float(_au.get('dps', 0.0))
        _rge = E.get('rage')
        if _rge and e['hp'] <= e['maxhp'] * float(_rge.get('hp', 0.5)):
            _spd_mul *= float(_rge.get('spd', 1.3))
            _dps_mul *= float(_rge.get('dps', 1.3))
        _spd_mul = min(1.75, _spd_mul)
        _dps_mul = min(1.85, _dps_mul)
        if E.get('regen') and e['hp'] < e['maxhp']:
            e['hp'] = min(e['maxhp'], e['hp'] + e['maxhp'] * float(E['regen']) * dt)
            if random.random() < dt * 1.2:
                e['heal_t'] = 0.12
        _smn = E.get('summon')
        if _smn and e['x'] > 190 and int(e.get('sum_n', 0)) < int(_smn.get('max', 4)):
            e['sum_t'] = float(e.get('sum_t', 2.0)) - dt
            if e['sum_t'] <= 0:
                e['sum_t'] = float(_smn.get('cd', 7.0))
                _cnt = int(_smn.get('n', 1))
                for _si in range(_cnt):
                    _sm = td_enemy_child(T, e, _smn.get('tp', 'grunt'), 0.65, -16.0 - _si * 16.0)
                    if _sm is not None:
                        _sum_new.append(_sm)
                e['sum_n'] = int(e.get('sum_n', 0)) + _cnt
                e['heal_t'] = 0.12
                td_fx(T, 'text', e['x'], e['y'] - 44, '呼叫增援！', 0.8)
        target = None
        tkind = ''
        for d in T['defs']:
            if d.get('hp', 0) <= 0 or d['row'] != e['row']:
                continue
            if d['x'] <= e['x'] + 4:
                if target is None or d['x'] > target['x']:
                    target = d
                    tkind = 'def'
        for sd in sol_blk.get(e['row'], []):
            if sd['x'] <= e['x'] + 6 and abs(sd['x'] - e['x']) <= 34:
                if target is None or sd['x'] > target['x']:
                    target = sd
                    tkind = 'sol'
        if target is not None and abs(target['x'] - e['x']) <= 42:
            if E.get('boom'):
                _bdmg = float(E.get('boom', {}).get('dmg', 85.0)) * (1.0 + TD_TIER_SPEC * (int(e.get('tier', 1)) - 1)) * td_dung_ranged_mul(T)
                if tkind == 'def':
                    td_def_damage(T, target, _bdmg)
                    for _od in T['defs']:
                        if _od is not target and math.hypot(_od['x'] - target['x'], _od['y'] - target['y']) <= float(E.get('boom', {}).get('r', 78.0)):
                            td_def_damage(T, _od, _bdmg * 0.5)
                else:
                    target['hp'] -= _bdmg
                e['hp'] = 0
                e['shp'] = 0.0
                e['killer'] = e['tp']
                e['x'] = max(e['x'], 109.0)
                td_fx(T, 'boom', e['x'] - 12, e['y'], '自爆！', 0.45, 44.0)
                td_snd('boom', 0.08)
                continue
            if not (tkind == 'def' and target.get('invuln', 0.0) > 0):
                if tkind == 'def':
                    td_def_damage(T, target, e.get('dps', E['dps']) * dt * _dps_mul)
                else:
                    target['hp'] -= e.get('dps', E['dps']) * dt * _dps_mul
            if tkind == 'def':
                if td_arch(target.get('kind')) == 'wall' and target.get('star', 1) >= 2:
                    rf = (0.5 if target['star'] < 3 else 1.0) * (1.0 + float(td_skin_eff_fast('wall').get('refl', 0.0)))
                    if target.get('ult_buff', 0.0) > 0:
                        rf *= 3.0
                    e['killer'] = 'wall'
                    td_enemy_damage(e, e.get('dps', E['dps']) * dt * rf)
                    if target['star'] >= 3:
                        e['slow_t'] = 0.8
                if td_arch(target.get('kind')) == 'bunker' and target.get('star', 1) >= 5:
                    e['killer'] = 'bunker'
                    td_enemy_damage(e, e.get('dps', E['dps']) * dt * 0.5)
            if target['hp'] <= 0 and tkind == 'def':
                T['occ'].pop((target['col'], target['row']), None)
                T['defs'] = [q for q in T['defs'] if q['id'] != target['id']]
                td_fx(T, 'boom', target['x'], target['y'], '被摧毁', 0.5, 36.0)
                if T.get('sel_def') == target['id']:
                    T['sel_def'] = 0
        else:
            E = TD_ENEMIES[e['tp']]
            _stop = False
            if E.get('shoot'):
                _rng = float(E['shoot']['range'])
                _tgts = [d for d in T['defs'] if d['row'] == e['row'] and 0 < e['x'] - d['x'] <= _rng]
                _tgts += [sd for sd in T['soldiers'] if sd['hp'] > 0 and sd['row'] == e['row'] and 0 < e['x'] - sd['x'] <= _rng]
                if _tgts:
                    _stop = True
                    e['scd'] = float(e.get('scd', 0.6)) - dt
                    if e['scd'] <= 0:
                        e['scd'] = float(E['shoot']['cd'])
                        e['fire_t'] = 0.14
                        T.setdefault('ebullets', []).append({'x': e['x'] - 16, 'y': e['y'] - 4, 'row': e['row'], 'vx': -float(E['shoot']['spd']),
                                                             'dmg': float(E['shoot']['dmg']) * (1.0 + TD_TIER_SPEC * (int(e.get('tier', 1)) - 1)) * td_dung_ranged_mul(T) * _dps_mul, 't': 0.0})
                        td_snd('shot', 0.02)
            if E.get('lob'):
                _lb = E['lob']
                _lr = float(_lb.get('range', 360.0))
                _ltg = [d for d in T['defs'] if d.get('hp', 0) > 0 and 0 < e['x'] - d['x'] <= _lr]
                _ltg += [sd for sd in T['soldiers'] if sd.get('hp', 0) > 0 and 0 < e['x'] - sd['x'] <= _lr]
                if _ltg:
                    _stop = True
                    e['lob_t'] = float(e.get('lob_t', 1.0)) - dt
                    if e['lob_t'] <= 0:
                        e['lob_t'] = float(_lb.get('cd', 3.0))
                        _tgt = min(_ltg, key=lambda q: abs(q['x'] - e['x']))
                        _dst = math.hypot(_tgt['x'] - e['x'], _tgt['y'] - e['y'])
                        T.setdefault('eprojs', []).append({'x0': e['x'] - 12.0, 'y0': e['y'] - 20.0, 'x1': _tgt['x'], 'y1': _tgt['y'],
                                                            't': 0.0, 'dur': clamp(_dst / max(80.0, float(_lb.get('spd', 240.0))), 0.45, 1.2),
                                                            'arc': 72.0, 'dmg': float(_lb.get('dmg', 34.0)) * (1.0 + TD_TIER_SPEC * (int(e.get('tier', 1)) - 1)) * td_dung_ranged_mul(T) * _dps_mul,
                                                            'r': float(_lb.get('r', 54.0))})
                        e['fire_t'] = 0.16
                        td_snd('shot', 0.03)
            if E.get('heal'):
                for _o in T['enemies']:
                    if _o is not e and _o.get('hp', 0) > 0 and _o['hp'] < _o['maxhp'] and math.hypot(_o['x'] - e['x'], _o['y'] - e['y']) <= float(E['heal']['r']):
                        _o['hp'] = min(_o['maxhp'], _o['hp'] + float(E['heal']['hps']) * (1.0 + TD_TIER_SPEC * (int(e.get('tier', 1)) - 1)) * dt)
                        e['heal_t'] = 0.12
            if _stop:
                continue
            sl = 0.55 if e.get('slow_t', 0.0) > 0 else 1.0
            if e.get('ice_t', 0.0) > 0:
                sl = min(sl, 0.35)
            if T.get('jam_t', 0.0) > 0:
                sl *= 0.3 if (td_skin_worn_idx_fast('watch') >= 0) else 0.4
            _sr = float(E.get('slow_res', 0.0))
            if _sr > 0.0:
                sl = 1.0 - (1.0 - sl) * max(0.0, 1.0 - min(1.0, _sr))
            if e.get('slow_t', 0.0) > 0:
                e['slow_t'] -= dt
            e['x'] -= E['spd'] * dt * sl * (0.75 if e['tp'] == 'boss' else 1.0) * _w_enemy_spd * _spd_mul
            if e['x'] <= 146:
                _ct = next((c for c in T.get('carts', []) if c['row'] == e['row'] and c.get('state') == 'idle'), None)
                if _ct is not None:
                    _ct['state'] = 'run'
                    td_fx(T, 'text', 116, e['y'] - 34, '小推车启动！', 0.9)
                    td_snd('drum', 0.15)
                    continue
            if e['x'] <= 108:
                _bdmg_base = float(E.get('breach', 28.0 if e['tp'] == 'boss' else (22.0 if E.get('boom') else 8.0)))
                T['base_hp'] -= _bdmg_base
                e['hp'] = 0
                e['shp'] = 0.0
                td_fx(T, 'boom', 86, e['y'], '', 0.4, 30.0)
                if T['base_hp'] <= 0:
                    T['base_hp'] = 0
                    T['state'] = 'lose'
                    if td_is_endless(T):
                        _ec = max(0, int(T.get('wave', 1) or 1) - 1)
                        G['td_endless_best'] = max(int(G.get('td_endless_best', 0) or 0), _ec)
                        _efu = 20 * _ec
                        _esn = (_ec // 3) + (2 if _ec >= 10 else (1 if _ec >= 3 else 0))
                        if _efu > 0:
                            td_funds_add(_efu)
                        for _ei in range(_esn):
                            td_shard_add(td_rand_card_kind(), 1)
                        T['endless_reached'] = _ec
                        T['endless_funds'] = _efu
                        T['endless_shards'] = _esn
                    td_snd('lose', 0.5)
                    return
    if _sum_new:
        T['enemies'].extend([q for q in _sum_new if q is not None])
    _dead_defs = [q for q in T['defs'] if q['hp'] <= 0]
    if _dead_defs:
        for _dd in _dead_defs:
            T['occ'].pop((_dd['col'], _dd['row']), None)
            td_fx(T, 'boom', _dd['x'], _dd['y'], '被摧毁', 0.5, 36.0)
            if T.get('sel_def') == _dd['id']:
                T['sel_def'] = 0
        T['defs'] = [q for q in T['defs'] if q['hp'] > 0]
    alive = []
    for e in T['enemies']:
        if e['hp'] <= 0:
            E = TD_ENEMIES[e['tp']]
            _is_sp = E.get('special') is not None
            if e['x'] > 108:
                _kwf = td_world_kill_funds(T.get('world'))
                if _kwf > 0:
                    td_funds_add(_kwf)
                if random.random() < (1.0 if e['tp'] == 'boss' else (0.65 if _is_sp else 0.20)):
                    _kf = 120 if e['tp'] == 'boss' else ((50 + 8 * int(E.get('special', 0))) if _is_sp else (random.randint(8, 16) + 2 * int(T.get('level', 1))))
                    td_funds_add(_kf)
                    td_fx(T, 'text', e['x'], e['y'] - 54, '掉经费 +%d！' % _kf, 0.9)
                td_ensure_prog()
                kk = e.get('killer')
                if kk not in TD_CARDS:
                    kk = None
                _drop = bool(e.get('carry')) or e['tp'] == 'boss' or random.random() < (0.45 if _is_sp else 0.12)
                if _drop and len(T.get('coins', [])) >= max(4, td_energy_max()):
                    if e.get('carry') or e['tp'] == 'boss' or _is_sp:
                        T['coins'].pop(0)
                    else:
                        _drop = False
                if _drop:
                    T.setdefault('coins', []).append({'x': min(TD_W - 40, max(130, e['x'])), 'y': min(TD_FY0 + TD_ROWS * TD_LH - 30, max(TD_FY0 + 30, e['y'])), 't': 0.0, 'life': 14.0,
                                                      'vx': random.uniform(-26, 26), 'vy': random.uniform(-18, 18), 'ph': random.random() * 6.0})
                    td_fx(T, 'text', e['x'], e['y'] - 34, '掉能量石！', 0.8)
                _spl = E.get('split')
                if _spl:
                    for _si in range(int(_spl.get('n', 2))):
                        _sc = td_enemy_child(T, e, _spl.get('tp', 'grunt'), float(_spl.get('hp', 0.45)), -14.0 - _si * 16.0)
                        if _sc is not None:
                            _split_new.append(_sc)
            continue
        alive.append(e)
    if _split_new:
        alive.extend([q for q in _split_new if q is not None])
    T['enemies'] = alive
    T['soldiers'] = [sd for sd in T['soldiers'] if sd['hp'] > 0]
    if not T['spawns'] and not T['enemies']:
        if td_is_endless(T):
            _cw = max(1, int(T.get('wave', 1) or 1))
            _ebest = max(int(G.get('td_endless_best', 0) or 0), _cw)
            G['td_endless_best'] = _ebest
            T['wave'] = _cw + 1
            T['state'] = 'prep'
            T['prep_t'] = 0.0
            _ewg = 45 + td_world_wave_gold(T.get('world'))
            T['gold'] += _ewg
            td_funds_add(15)
            _emsg = '第 %d 波已击退！+%d军费 +15经费 · 最高纪录 %d 波' % (_cw, _ewg, _ebest)
            if _cw % 3 == 0:
                td_funds_add(60)
                _eshk = td_rand_card_kind()
                td_shard_add(_eshk, 1)
                _emsg += ' · 突破奖励：经费+60 %s碎片+1' % TD_SHARDS[_eshk]
            T['endless_msg'] = _emsg
            td_fx(T, 'text', TD_W / 2, 320, _emsg, 1.6)
            td_start_wave(T)
            return
        if T['wave'] >= T.get('maxwave', 10):
            td_on_win(T)
            return
        T['wave'] += 1
        T['state'] = 'prep'
        T['prep_t'] = 0.0
        _wgold = 45 + td_world_wave_gold(T.get('world'))
        T['gold'] += _wgold
        td_funds_add(20)
        td_ensure_prog()
        td_fx(T, 'text', TD_W / 2, 320, '第 %d 波已击退！+%d军费 +20经费 · 下一波来袭！' % (T['wave'] - 1, _wgold), 1.4)
        td_start_wave(T)
        try:
            td_save_battle(T)
        except Exception:
            pass


TD_ETYPE = {k: v.get('et', 'rifle') for k, v in TD_ENEMIES.items()}
TD_DEF_SHIELD_CAP = 1.2
TD_DEF_SHIELD_RATE = (0.0, 0.0, 0.20, 0.20, 0.30, 0.40)
TD_DEF_SHIELD_RANGE = 150.0
TD_DEF_SHIELD_MAXMUL = 0.5


def td_def_shield_caps(T):
    defs = T.get('defs') or []
    hs = [h for h in defs if td_arch(h.get('kind')) == 'hospital' and h.get('hp', 0) > 0 and int(h.get('star', 1) or 1) >= 2]
    caps = {}
    if not hs:
        return caps
    for o in defs:
        if o.get('hp', 0) <= 0:
            continue
        cap = 0.0
        base = float(o.get('maxhp', o.get('hp', 1.0)) or 1.0)
        for h in hs:
            hst = max(2, min(TD_MAXSTAR, int(h.get('star', 2) or 2)))
            if math.hypot(h['x'] - o['x'], h['y'] - o['y']) <= TD_DEF_SHIELD_RANGE:
                _hm = float(TD_DEFS.get(h.get('kind'), {}).get('fac_mul', 1.0) or 1.0)
                cap = max(cap, base * TD_DEF_SHIELD_RATE[hst] * _hm)
        if cap > 0:
            caps[o['id']] = min(base * TD_DEF_SHIELD_MAXMUL, cap)
    return caps


def td_def_shield_tick(T, dt):
    caps = td_def_shield_caps(T)
    for d in T.get('defs', []):
        if d.get('hp', 0) <= 0:
            continue
        cap = float(caps.get(d['id'], 0.0))
        if d.get('sh_t', 0.0) > 0:
            d['sh_t'] = max(0.0, float(d['sh_t']) - dt)
        cur = max(0.0, float(d.get('shp', 0.0) or 0.0))
        if cap > 0:
            if cur > cap:
                cur = cap
            if cur < cap and d.get('sh_t', 0.0) <= 0:
                cur = min(cap, cur + (cap / 7.0) * dt)
        else:
            cur = 0.0
        d['shp_max'] = cap
        d['shp'] = cur
        if d.get('sh_break', 0.0) > 0:
            d['sh_break'] = max(0.0, float(d['sh_break']) - dt)


def td_def_damage(T, d, dmg):
    dmg = max(0.0, float(dmg or 0.0))
    if d.get('hp', 0) <= 0 or dmg <= 0:
        return 0.0
    sh = max(0.0, float(d.get('shp', 0.0) or 0.0))
    if sh > 0:
        absb = min(sh, dmg)
        sh -= absb
        dmg -= absb
        if sh <= 0.0001:
            sh = 0.0
            d['sh_t'] = 2.6
            d['sh_break'] = 0.45
            if T is not None:
                td_fx(T, 'text', d['x'], d['y'] - 32, '护盾破碎！', 0.8)
        d['shp'] = sh
    if dmg > 0:
        d['hp'] = float(d.get('hp', 0.0)) - dmg
    d['flash'] = 0.08
    return dmg


def td_et_of(tp):
    return TD_ETYPE.get(tp, 'rifle')
TD_DTYPE = {'mg': 'mg', 'mortar': 'mortar', 'barracks': 'rifle', 'watch': 'sniper', 'hospital': 'rifle', 'missile': 'warship'}


TD_SKIN_TP = {'mg': 'mg', 'mortar': 'mortar', 'wall': 'dao', 'barracks': 'rifle', 'watch': 'sniper', 'hospital': 'rifle', 'missile': 'warship',
             'flamer': 'mg', 'laser': 'sniper', 'tesla': 'sniper', 'sniper': 'sniper', 'icetower': 'smg', 'cannon': 'mortar',
             'minigun': 'mg', 'bunker': 'dao', 'minefield': 'dao', 'signal': 'sniper', 'artillery': 'mortar', 'drone': 'smg', 'trap': 'dao', 'onegun': 'mortar',
             'depot': 'rifle', 'oilfield': 'rifle', 'factory': 'rifle', 'exchange': 'rifle', 'armory': 'rifle', 'treasury': 'rifle'}


def td_col_mix(a, b, t):
    try:
        ar = int(a[1:3], 16); ag = int(a[3:5], 16); ab = int(a[5:7], 16)
        br = int(b[1:3], 16); bg = int(b[3:5], 16); bb = int(b[5:7], 16)
        t = max(0.0, min(1.0, float(t)))
        return '#%02x%02x%02x' % (int(ar + (br - ar) * t), int(ag + (bg - ag) * t), int(ab + (bb - ab) * t))
    except Exception:
        return a


_TD_COMPACT_CACHE = {}
_TD_NEW_GROUPS = {}
_TD_LITE_CACHE = {}
_TD_LITE_U = {}
_TD_MICRO_U = {}
_TD_MICRO_L = {}


def td_draw_prim_list(cv, prims, x, y, s):
    for _p in prims:
        _t = _p[0]
        if _t == 'r':
            cv.create_rectangle(x + _p[1] * s, y + _p[2] * s, x + _p[3] * s, y + _p[4] * s, fill=_p[5], outline=_p[6], width=_p[7])
        elif _t == 'o':
            cv.create_oval(x + _p[1] * s, y + _p[2] * s, x + _p[3] * s, y + _p[4] * s, fill=_p[5], outline=_p[6], width=_p[7])
        elif _t == 'l':
            cv.create_line(x + _p[1] * s, y + _p[2] * s, x + _p[3] * s, y + _p[4] * s, fill=_p[5], width=_p[6], capstyle='round')
        elif _t == 'p':
            _q = []
            for _ci in range(1, len(_p) - 3, 2):
                _q.append(x + _p[_ci] * s)
                _q.append(y + _p[_ci + 1] * s)
            cv.create_polygon(_q, fill=_p[-3], outline=_p[-2], width=_p[-1])


def td_draw_new_trail(cv, kind, qx, qy, px, py, sc=1.0):
    meta = TD_NEW_META.get(kind)
    if not meta:
        return
    acc = meta['acc']; alt = meta['alt']; hi = meta['hi']; out = meta['out']
    pat = int(meta.get('trail', 0)) % 20
    dx, dy = px - qx, py - qy
    dd = math.hypot(dx, dy)
    if dd < 1.0:
        return
    ux, uy = dx / dd, dy / dd
    nx, ny = -uy, ux
    w = max(1, int(round(2.0 * sc)))
    mx, my = qx + dx * 0.55, qy + dy * 0.55
    a = 5.0 * sc
    if pat == 0:
        x0, y0 = qx + dx * 0.72, qy + dy * 0.72
        cv.create_line(x0, y0, px - ux * 3 * sc, py - uy * 3 * sc, fill=hi, width=max(1, w - 1), capstyle='round')
    elif pat == 1:
        cv.create_line(qx, qy, px, py, fill=acc, width=1, capstyle='round')
    elif pat == 2:
        cv.create_line(qx + dx * 0.2, qy + dy * 0.2, px, py, fill=alt, width=w + 2, capstyle='round')
    elif pat == 3:
        cv.create_oval(mx - a, my - a, mx + a, my + a, fill='', outline=acc, width=w)
    elif pat == 4:
        cv.create_polygon(mx, my - a, mx + a, my, mx, my + a, mx - a, my, fill=acc, outline='')
    elif pat == 5:
        q = []
        for k, off in ((0.35, a), (0.6, 0.0), (0.85, a)):
            tx, ty = qx + dx * k, qy + dy * k
            q += [tx + nx * off, ty + ny * off]
        cv.create_line(*q, fill=acc, width=w, capstyle='round', joinstyle='round')
    elif pat == 6:
        q = []
        for k, off in ((0.2, -a * 0.6), (0.45, a * 0.6), (0.7, -a * 0.6), (0.9, a * 0.4)):
            tx, ty = qx + dx * k, qy + dy * k
            q += [tx + nx * off, ty + ny * off]
        cv.create_line(*q, fill=alt, width=w, capstyle='round', joinstyle='round')
    elif pat == 7:
        cv.create_polygon(mx - ux * a, my - uy * a, mx + nx * a * 0.85, my + ny * a * 0.85, mx - nx * a * 0.85, my - ny * a * 0.85, fill='', outline=alt, width=w)
    elif pat == 8:
        cv.create_rectangle(mx - a * 0.75, my - a * 0.75, mx + a * 0.75, my + a * 0.75, outline=acc, width=w)
    elif pat == 9:
        b = a * 0.38
        cv.create_polygon(mx - b, my - a, mx + b, my - a, mx + b, my - b, mx + a, my - b, mx + a, my + b, mx + b, my + b, mx + b, my + a, mx - b, my + a, mx - b, my + b, mx - a, my + b, mx - a, my - b, mx - b, my - b, fill=acc, outline='')
    elif pat == 10:
        cv.create_polygon(px - ux * a * 2.2, py - uy * a * 2.2, px + nx * a * 0.55, py + ny * a * 0.55, px - nx * a * 0.55, py - ny * a * 0.55, fill=alt, outline='')
    elif pat == 11:
        cv.create_arc(mx - a, my - a, mx + a, my + a, start=35, extent=250, style='arc', outline=alt, width=w)
    elif pat == 12:
        cv.create_polygon(qx + dx * 0.25 + nx * a * 0.5, qy + dy * 0.25 + ny * a * 0.5, qx + dx * 0.85 + nx * a * 0.25, qy + dy * 0.85 + ny * a * 0.25, qx + dx * 0.85 - nx * a * 0.25, qy + dy * 0.85 - ny * a * 0.25, qx + dx * 0.25 - nx * a * 0.5, qy + dy * 0.25 - ny * a * 0.5, fill=alt, outline='')
    elif pat == 13:
        b = a * 0.75
        cv.create_oval(mx - b + 2 * sc, my - b - 2 * sc, mx + b + 2 * sc, my + b - 2 * sc, fill='', outline=alt, width=w)
    elif pat == 14:
        cv.create_line(qx + dx * 0.3, qy + dy * 0.3, px, py, fill='#ffffff', width=1, capstyle='round')
    elif pat == 15:
        cv.create_oval(mx - 2.0 * sc, my - 2.0 * sc, mx + 2.0 * sc, my + 2.0 * sc, fill=hi, outline='')
    elif pat == 16:
        cv.create_line(qx + dx * 0.22, qy + dy * 0.22, px, py, fill=acc, width=w, dash=(4, 3))
    elif pat == 17:
        cv.create_polygon(mx, my - a * 0.7, mx + a * 0.9, my - a * 0.25, mx + a * 0.7, my + a * 0.65, mx - a * 0.65, my + a * 0.65, mx - a * 0.9, my - a * 0.2, fill='', outline=alt, width=w)
    elif pat == 18:
        q = []
        for i in range(8):
            aa = i * math.pi / 4.0
            rr = a if i % 2 == 0 else a * 0.42
            q += [mx + math.cos(aa) * rr, my + math.sin(aa) * rr]
        cv.create_polygon(q, fill=acc, outline='')
    else:
        cv.create_line(qx + dx * 0.15, qy + dy * 0.15, px - ux * 2 * sc, py - uy * 2 * sc, fill=alt, width=w + 2, capstyle='round')
    cv.create_oval(px - 2.2 * sc, py - 2.2 * sc, px + 2.2 * sc, py + 2.2 * sc, fill=alt, outline=acc, width=1)


def td_draw_new_shot(cv, kind, px, py, ux, uy, sc=1.0):
    meta = TD_NEW_META.get(kind)
    if not meta:
        return
    st = int(meta.get('shot', 0)) % 20
    acc = meta['acc']; alt = meta['alt']; out = meta['out']; hi = meta['hi']; dk = meta['dk']
    dd = math.hypot(ux, uy)
    if dd < 0.001:
        ux, uy = 1.0, 0.0
    else:
        ux, uy = ux / dd, uy / dd
    nx, ny = -uy, ux
    r = 6.0 * sc

    def _q(a, b):
        return px + (ux * a + nx * b) * sc, py + (uy * a + ny * b) * sc

    def _poly(pts, fill, outline=None, w=1):
        q = []
        for a, b in pts:
            x, y = _q(a, b); q += [x, y]
        cv.create_polygon(q, fill=fill, outline=(outline or out), width=w)

    def _line(pts, fill, w=2):
        q = []
        for a, b in pts:
            x, y = _q(a, b); q += [x, y]
        cv.create_line(*q, fill=fill, width=w, capstyle='round', joinstyle='round')

    R = r
    if st == 0:
        cv.create_oval(px - R, py - R, px + R, py + R, fill=hi, outline=out, width=1)
        cv.create_oval(px - R * 0.4, py - R * 0.4, px + R * 0.4, py + R * 0.4, fill=acc, outline='')
    elif st == 1:
        _poly([(R * 1.45, 0), (0, R), (-R, 0), (0, -R)], acc, out, 1)
        _poly([(R * 0.7, 0), (0, R * 0.4), (-R * 0.3, 0), (0, -R * 0.4)], hi, acc, 1)
    elif st == 2:
        _poly([(R * 1.6, 0), (-R * 0.8, R * 0.95), (-R * 0.25, 0), (-R * 0.8, -R * 0.95)], alt, out, 1)
        _line([(-R * 1.3, 0), (-R * 0.5, 0)], acc, 2)
    elif st == 3:
        _poly([(R * 0.85, -R * 0.85), (R * 0.85, R * 0.85), (-R * 0.85, R * 0.85), (-R * 0.85, -R * 0.85)], alt, out, 1)
        _poly([(R * 0.4, -R * 0.4), (R * 0.4, R * 0.4), (-R * 0.4, R * 0.4), (-R * 0.4, -R * 0.4)], hi, acc, 1)
    elif st == 4:
        for b in (-R * 0.9, 0.0, R * 0.9):
            x, y = _q(0, b)
            cv.create_oval(x - R * 0.35, y - R * 0.35, x + R * 0.35, y + R * 0.35, fill=(acc if b == 0 else alt), outline=out, width=1)
    elif st == 5:
        _line([(-R * 1.1, 0), (R * 1.1, 0)], acc, 2)
        _line([(0, -R * 1.1), (0, R * 1.1)], acc, 2)
        cv.create_oval(px - R * 0.35, py - R * 0.35, px + R * 0.35, py + R * 0.35, fill=hi, outline=out, width=1)
    elif st == 6:
        cv.create_oval(px - R * 1.15, py - R * 1.15, px + R * 1.15, py + R * 1.15, fill='', outline=acc, width=2)
        cv.create_oval(px - R * 0.35, py - R * 0.35, px + R * 0.35, py + R * 0.35, fill=hi, outline=out, width=1)
    elif st == 7:
        _poly([(R * 0.7, -R * 1.1), (R * 1.3, 0), (R * 0.7, 0), (-R * 0.4, 0)], alt, out, 1)
        _poly([(-R * 0.2, R * 1.1), (-R * 0.2, 0), (R * 0.4, 0), (R * 1.2, 0)], acc, out, 1)
        cv.create_oval(px - 2.5, py - 2.5, px + 2.5, py + 2.5, fill=hi, outline='')
    elif st == 8:
        _poly([(R * 1.35, 0), (R * 0.65, R * 1.05), (-R * 0.7, R * 1.05), (-R * 1.1, 0), (-R * 0.7, -R * 1.05), (R * 0.65, -R * 1.05)], alt, out, 1)
        cv.create_oval(px - R * 0.38, py - R * 0.38, px + R * 0.38, py + R * 0.38, fill=hi, outline=acc, width=1)
    elif st == 9:
        _line([(-R * 1.2, -R * 0.2), (-R * 0.4, R * 0.65), (R * 0.25, -R * 0.55), (R * 1.35, R * 0.25)], acc, 2)
        x, y = _q(R * 1.25, R * 0.2)
        cv.create_oval(x - 2.5, y - 2.5, x + 2.5, y + 2.5, fill=hi, outline=out, width=1)
    elif st == 10:
        cv.create_arc(px - R * 1.2, py - R * 1.2, px + R * 1.2, py + R * 1.2, start=30, extent=250, style='arc', outline=acc, width=3)
        x, y = _q(R * 0.45, 0)
        cv.create_oval(x - R * 0.32, y - R * 0.32, x + R * 0.32, y + R * 0.32, fill=hi, outline=out, width=1)
    elif st == 11:
        pts = []
        for i in range(8):
            aa = i * math.pi / 4.0 + 0.15
            rr = R * (1.55 if i % 2 == 0 else 0.55)
            pts.append((math.cos(aa) * rr, math.sin(aa) * rr))
        _poly(pts, acc, out, 1)
        cv.create_oval(px - R * 0.3, py - R * 0.3, px + R * 0.3, py + R * 0.3, fill=hi, outline='')
    elif st == 12:
        pts = []
        for i in range(10):
            aa = -math.pi / 2.0 + i * math.pi / 5.0
            rr = R * (1.5 if i % 2 == 0 else 0.65)
            pts.append((math.cos(aa) * rr, math.sin(aa) * rr))
        _poly(pts, alt, out, 1)
        cv.create_oval(px - R * 0.3, py - R * 0.3, px + R * 0.3, py + R * 0.3, fill=hi, outline='')
    elif st == 13:
        _poly([(R * 1.85, 0), (R * 0.65, R * 0.62), (-R * 0.85, R * 0.62), (-R * 0.85, -R * 0.62), (R * 0.65, -R * 0.62)], alt, out, 1)
        _poly([(-R * 0.7, R * 0.62), (-R * 1.55, R * 1.15), (-R * 1.15, R * 0.25)], acc, out, 1)
        _poly([(-R * 0.7, -R * 0.62), (-R * 1.55, -R * 1.15), (-R * 1.15, -R * 0.25)], acc, out, 1)
        _line([(R * 0.55, 0), (R * 1.25, 0)], hi, 1)
    elif st == 14:
        _poly([(R * 1.8, 0), (-R * 0.8, R * 0.85), (-R * 0.25, 0), (-R * 0.8, -R * 0.85)], acc, out, 1)
        _line([(0, 0), (R * 1.2, 0)], hi, 1)
    elif st == 15:
        for b in (-R * 0.62, R * 0.62):
            _poly([(R * 1.0, b), (0, b + R * 0.42), (-R * 0.8, b), (0, b - R * 0.42)], (acc if b < 0 else alt), out, 1)
    elif st == 16:
        _poly([(R * 1.35, -R * 0.55), (R * 1.35, R * 0.55), (-R * 1.05, R * 0.55), (-R * 1.05, -R * 0.55)], alt, out, 1)
        _line([(-R * 0.8, R * 0.2), (R * 1.1, R * 0.2)], hi, 2)
        _line([(-R * 0.8, -R * 0.25), (R * 0.7, -R * 0.25)], acc, 1)
    elif st == 17:
        for aa in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
            _line([(math.cos(aa) * R * 0.55, math.sin(aa) * R * 0.55), (math.cos(aa) * R * 1.55, math.sin(aa) * R * 1.55)], acc, 2)
        cv.create_oval(px - R * 0.45, py - R * 0.45, px + R * 0.45, py + R * 0.45, fill=hi, outline=out, width=1)
    elif st == 18:
        for aa in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
            _line([(math.cos(aa) * R * 0.4, math.sin(aa) * R * 0.4), (math.cos(aa + 0.7) * R * 1.5, math.sin(aa + 0.7) * R * 1.5)], (acc if aa < 2 else alt), 2)
        cv.create_oval(px - R * 0.35, py - R * 0.35, px + R * 0.35, py + R * 0.35, fill=hi, outline=out, width=1)
    else:
        for off, c in ((-R * 0.45, alt), (R * 0.45, acc)):
            _poly([(R * 1.3, off), (R * 0.35, off + R * 0.55), (R * 0.35, off - R * 0.55)], c, out, 1)
            _line([(-R * 0.6, off), (R * 0.25, off)], hi, 1)


def _td_new_pal(kind, flash=False, pal=None):
    m = TD_NEW_META.get(kind)
    if not m:
        return None
    if pal is None:
        if flash:
            col = '#fff3c4'; out = m['out']; acc = m['acc']; alt = m['alt']
            return {'col': col, 'acc': acc, 'alt': alt, 'out': out, 'mi': td_col_mix(col, out, 0.25),
                    'dk': td_col_mix(col, out, 0.55), 'hi': td_col_mix(col, '#ffffff', 0.58)}
        return {'col': m['col'], 'acc': m['acc'], 'alt': m['alt'], 'out': m['out'], 'mi': m['mid'], 'dk': m['dk'], 'hi': m['hi']}
    col = pal[0]; out = pal[1] or m['out']; acc = pal[2] or m['acc']
    alt = pal[3] if len(pal) > 3 and pal[3] else td_col_mix(acc, '#ffffff', 0.35)
    return {'col': col, 'acc': acc, 'alt': alt, 'out': out, 'mi': td_col_mix(col, out, 0.30),
            'dk': td_col_mix(col, out, 0.58), 'hi': td_col_mix(col, '#ffffff', 0.58)}


def _td_new_prims(kind, flash=False, pal=None, level=2):
    ck = (kind, bool(flash), pal if pal is None or isinstance(pal, tuple) else tuple(pal), int(level))
    _c = _TD_COMPACT_CACHE.get(ck)
    if _c is not None:
        return _c
    m = TD_NEW_META.get(kind)
    if not m:
        return []
    C = _td_new_pal(kind, flash, pal)
    col, mid, dk, hi, acc, alt, out = C['col'], C['mi'], C['dk'], C['hi'], C['acc'], C['alt'], C['out']
    bp = int(m.get('bp', int(m.get('idx', 0)) % 10)) % 10
    cr = int(m.get('cr', (int(m.get('idx', 0)) // 10) % 8)) % 8
    sd = int(m.get('sd', (int(m.get('idx', 0)) // 80) % 5)) % 5
    arch = TD_ARCH.get(kind, 'mg')
    P = []
    def R(a, b, c, d, fill, ol=None, w=1):
        P.append(('r', a, b, c, d, fill, ol or out, w))
    def O(a, b, c, d, fill, ol=None, w=1):
        P.append(('o', a, b, c, d, fill, ol or out, w))
    def L(a, b, c, d, fill, w=2):
        P.append(('l', a, b, c, d, fill, w))
    def G(pts, fill, ol=None, w=1):
        q = ['p']
        for px, py in pts:
            q += [px, py]
        q += [fill, ol or out, w]
        P.append(tuple(q))
    O(-30, 17, 30, 26, '#0d1a14', '#0d1a14', 1)
    # ---- body plans: 10 distinct multi-part silhouettes ----
    if bp == 0:
        R(-26, 11, 26, 23, dk, out, 2)
        for wx in (-18, -6, 6, 18):
            O(wx - 4, 13, wx + 4, 21, mid, out, 1)
            O(wx - 1.5, 16, wx + 1.5, 19, acc, out, 1)
        G([(-23, 10), (-16, -2), (16, -2), (24, 10)], mid, out, 2)
        L(-15, -2, 17, -2, hi, 1)
    elif bp == 1:
        O(-31, 6, 31, 21, mid, out, 2)
        O(-20, 10, 20, 17, dk, out, 1)
        G([(-19, 8), (-10, -5), (11, -5), (21, 8)], col, out, 2)
        L(-10, -5, 11, -5, hi, 1)
        O(-9, 21, -2, 26, acc, out, 1)
        O(2, 21, 9, 26, acc, out, 1)
    elif bp == 2:
        L(-14, 6, -26, 24, out, 4); L(-14, 6, -26, 24, hi, 1)
        L(14, 6, 26, 24, out, 4); L(14, 6, 26, 24, hi, 1)
        L(0, 8, 0, 25, out, 4); L(0, 8, 0, 25, hi, 1)
        G([(-27, 24), (-20, 21), (-18, 25)], acc, out, 1)
        G([(27, 24), (20, 21), (18, 25)], acc, out, 1)
        O(-18, -3, 18, 12, mid, out, 2)
        O(-5, 1, 5, 10, col, out, 1)
        L(-12, 1, 12, 1, hi, 1)
    elif bp == 3:
        O(-32, -1, -9, 18, mid, out, 2)
        O(9, -1, 32, 18, mid, out, 2)
        R(-14, 4, 14, 14, col, out, 2)
        L(-9, 9, 9, 9, hi, 1)
        L(-22, 4, -14, 4, acc, 2); L(14, 4, 22, 4, acc, 2)
        O(-27, 7, -22, 13, acc, out, 1); O(22, 7, 27, 13, acc, out, 1)
    elif bp == 4:
        G([(-35, 3), (-20, -10), (0, 8), (20, -10), (35, 3), (21, 16), (-21, 16)], mid, out, 2)
        G([(-21, 4), (-10, -3), (0, 10), (10, -3), (21, 4), (12, 11), (-12, 11)], dk, out, 1)
        O(-12, -3, 12, 12, col, out, 2)
        L(-10, 4, 10, 4, hi, 1)
        G([(-6, -1), (0, -13), (6, -1)], alt, out, 1)
    elif bp == 5:
        G([(-27, 17), (-9, -8), (14, -6), (33, 8), (14, 20), (-18, 20)], mid, out, 2)
        G([(-10, -1), (8, 1), (11, 7), (-11, 8)], alt, out, 1)
        G([(-27, 17), (-34, 11), (-22, 12)], dk, out, 1)
        G([(-18, 20), (-24, 26), (-8, 20)], dk, out, 1)
        L(-6, 1, 10, 2, hi, 1)
    elif bp == 6:
        G([(0, -28), (-14, -8), (-20, 17), (14, 17), (20, -2), (8, -15)], col, out, 2)
        G([(1, -19), (-7, 1), (-4, 15), (7, 12), (10, -4)], alt, out, 1)
        L(1, -19, 1, 12, hi, 1)
        O(-26, 15, 26, 23, '', acc, 2)
    elif bp == 7:
        O(-28, -8, 28, 24, '', acc, 3)
        O(-19, -1, 19, 17, '', out, 1)
        O(-12, 2, 12, 16, col, out, 2)
        O(-5, 6, 5, 12, alt, out, 1)
        O(-29, 5, -23, 11, alt, out, 1); O(23, 5, 29, 11, alt, out, 1)
        O(-4, -11, 4, -5, alt, out, 1); O(-4, 21, 4, 27, alt, out, 1)
    elif bp == 8:
        G([(-26, 2), (-18, -12), (18, -12), (27, 2), (18, 19), (-18, 19)], mid, out, 2)
        G([(-15, 0), (-9, -5), (9, -5), (15, 0), (9, 10), (-9, 10)], col, out, 1)
        L(-19, -3, -9, -3, hi, 1); L(9, -3, 19, -3, hi, 1)
        O(-4, 2, 4, 8, alt, out, 1)
    else:
        G([(-19, -2), (-31, -23), (-12, -8)], mid, out, 2)
        G([(19, -2), (31, -23), (12, -8)], mid, out, 2)
        L(-28, -19, -16, -4, acc, 1); L(28, -19, 16, -4, acc, 1)
        R(-22, 4, 22, 14, col, out, 2)
        O(-8, 0, 8, 11, alt, out, 1)
        L(-14, 24, -14, 14, out, 3); L(14, 24, 14, 14, out, 3)
        L(-24, 24, -4, 24, hi, 2); L(4, 24, 24, 24, hi, 2)
    _g1 = len(P)
    # ---- side modules: 5 structural variants ----
    if sd == 0:
        G([(-24, 4), (-38, -1), (-31, 13)], alt, out, 2)
        G([(24, 4), (38, -1), (31, 13)], alt, out, 2)
        L(-35, 2, -27, 8, hi, 1); L(35, 2, 27, 8, hi, 1)
    elif sd == 1:
        for sx in (-28, 28):
            O(sx - 4, -4, sx + 4, 2, acc, out, 1)
            O(sx - 4, 2, sx + 4, 8, alt, out, 1)
            L(sx, -4, sx, -10, hi, 1)
            O(sx - 2, -15, sx + 2, -11, acc, out, 1)
    elif sd == 2:
        G([(-25, 7), (-37, -6), (-29, -2), (-22, 2)], col, out, 2)
        G([(25, 7), (37, -6), (29, -2), (22, 2)], col, out, 2)
        O(-33, -6, -29, -2, acc, out, 1); O(29, -6, 33, -2, acc, out, 1)
    elif sd == 3:
        R(-35, 8, -27, 18, dk, out, 2); R(27, 8, 35, 18, dk, out, 2)
        L(-34, 18, -29, 24, acc, 2); L(29, 18, 34, 24, acc, 2)
        O(-33, 9, -29, 13, alt, out, 1); O(29, 9, 33, 13, alt, out, 1)
    else:
        G([(-18, 17), (-30, 27), (-10, 22)], alt, out, 2)
        G([(18, 17), (30, 27), (10, 22)], alt, out, 2)
        L(-25, 24, -14, 20, hi, 1); L(25, 24, 14, 20, hi, 1)
    _g2 = len(P)
    # ---- role weapon / core motif ----
    if arch == 'mg':
        G([(2, 3), (12, 3), (12, 11), (2, 11)], dk, out, 2)
        L(12, -1, 34, -2, acc, 2); L(12, 2, 36, 1, hi, 2); L(12, 5, 34, 5, acc, 2)
        O(32, -4, 36, 0, alt, out, 1); O(34, -1, 38, 3, alt, out, 1); O(32, 3, 36, 7, alt, out, 1)
    elif arch == 'minigun':
        O(6, 1, 18, 13, dk, out, 2); O(9, 4, 15, 10, alt, out, 1)
        for k in (-3, -1, 1, 3):
            L(14, 7 + k, 35, 5 + k * 1.5, out, 3); L(14, 7 + k, 35, 5 + k * 1.5, hi, 1)
        O(35, 1, 41, 10, acc, out, 1)
    elif arch == 'mortar':
        O(0, 8, 20, 21, dk, out, 2)
        L(7, 9, 24, -17, out, 7); L(7, 9, 24, -17, hi, 3)
        O(20, -23, 30, -14, alt, out, 2); O(23, -20, 27, -16, acc, out, 1)
        L(-3, 18, -15, 27, out, 2); L(22, 18, 34, 27, out, 2)
    elif arch == 'cannon':
        R(0, 2, 14, 14, dk, out, 2)
        L(12, 8, 37, 2, out, 7); L(12, 8, 37, 2, hi, 3)
        R(32, -3, 42, 7, alt, out, 2); O(-6, 7, -2, 13, acc, out, 1)
    elif arch == 'artillery':
        R(2, -6, 16, 12, mid, out, 2)
        for k in (-3, 0, 3):
            L(15, 3 + k, 36, -5 + k * 2.2, out, 3); L(15, 3 + k, 36, -5 + k * 2.2, acc, 1)
            O(34, -8 + k * 2.2, 39, -3 + k * 2.2, alt, out, 1)
    elif arch == 'missile':
        R(4, -4, 20, 14, dk, out, 2)
        for ox in (9, 15):
            R(ox - 2, -18, ox + 2, 4, alt, out, 1)
            G([(ox - 2, -18), (ox, -24), (ox + 2, -18)], acc, out, 1)
        L(-2, 12, 26, 12, hi, 2)
    elif arch == 'minefield':
        O(-24, 14, -14, 22, acc, out, 1)
        O(-4, 16, 6, 24, alt, out, 1)
        O(14, 13, 24, 21, acc, out, 1)
        L(6, 14, 6, -8, hi, 2); O(2, -13, 10, -5, alt, out, 1)
        L(-8, 18, -9, 12, hi, 1)
    elif arch == 'drone':
        O(14, -8, 24, 2, alt, out, 2)
        L(10, -2, 2, 4, hi, 1); L(28, -2, 36, 4, hi, 1)
        O(1, 1, 6, 6, acc, out, 1); O(34, 1, 39, 6, acc, out, 1)
        O(16, 10, 22, 16, acc, out, 1)
    elif arch == 'sniper':
        L(4, 2, 39, -5, out, 3); L(4, 2, 39, -5, hi, 1)
        O(8, -8, 18, 0, alt, out, 2); O(11, -5, 15, -1, acc, out, 1)
        R(-2, 4, 8, 12, dk, out, 1); L(-2, 10, -12, 17, out, 2)
    elif arch == 'laser':
        G([(12, -17), (24, -8), (19, 4), (8, 3)], alt, out, 2)
        L(10, 0, 24, -4, hi, 1); L(22, -4, 38, -7, acc, 2)
        O(20, -10, 25, -5, hi, out, 1); R(0, 4, 12, 12, dk, out, 1)
    elif arch == 'icetower':
        G([(4, 10), (4, -12), (9, -12), (9, 10)], alt, out, 1)
        G([(12, 10), (12, -19), (17, -19), (17, 10)], col, out, 1)
        G([(20, 10), (20, -8), (25, -8), (25, 10)], alt, out, 1)
        L(8, -12, 8, -20, hi, 1); L(16, -19, 16, -27, hi, 1)
        O(-2, 9, 26, 15, acc, out, 1)
    elif arch == 'tesla':
        for yy in (8, 2, -4):
            O(10, yy - 3, 26, yy + 2, mid, out, 1)
        L(18, -4, 18, -18, hi, 2); O(13, -25, 23, -15, acc, out, 2)
        L(22, -18, 34, -10, alt, 2); L(22, -14, 32, -2, alt, 2)
        L(0, 10, 8, 4, out, 2)
    elif arch == 'barracks':
        R(4, 0, 22, 12, mid, out, 2)
        G([(3, 0), (13, -9), (23, 0)], alt, out, 2)
        R(10, 5, 16, 12, dk, out, 1)
        L(22, 10, 22, -18, hi, 2); G([(22, -18), (36, -14), (22, -9)], acc, out, 1)
    elif arch == 'watch':
        L(4, 6, 14, -4, out, 3); L(4, 6, 14, -4, hi, 1)
        L(14, -4, 36, -16, out, 4); L(14, -4, 36, -16, hi, 2)
        O(33, -20, 39, -12, alt, out, 2); O(13, -5, 19, 1, acc, out, 1)
        L(10, 9, 10, 22, out, 2)
    elif arch == 'bunker':
        G([(2, 12), (6, 0), (16, -4), (26, 0), (30, 12)], mid, out, 2)
        R(8, 4, 24, 7, dk, out, 1)
        L(16, 5, 38, 2, out, 3); L(16, 5, 38, 2, hi, 1)
        O(4, 9, 8, 13, acc, out, 1); O(24, 9, 28, 13, acc, out, 1)
    elif arch == 'hospital':
        R(4, -5, 24, 12, alt, out, 2)
        L(14, -2, 14, 9, '#ffffff', 3); L(9, 3, 19, 3, '#ffffff', 3)
        L(24, 3, 36, 0, acc, 2); O(33, -3, 39, 3, alt, out, 1)
    elif arch == 'signal':
        L(20, 10, 20, -16, hi, 2); O(13, -25, 27, -13, alt, out, 2)
        L(20, -19, 25, -22, '#ffffff', 1)
        L(26, 10, 36, -4, acc, 1); O(34, -7, 39, -2, acc, out, 1)
        R(4, 8, 14, 14, dk, out, 1)
    elif arch == 'depot':
        R(6, 2, 16, 12, alt, out, 2); R(16, 5, 26, 13, mid, out, 2)
        R(8, -6, 18, 2, col, out, 2); L(11, -2, 15, -2, hi, 1)
        L(19, 9, 23, 9, acc, 1)
    elif arch == 'oilfield':
        G([(4, 14), (14, -14), (24, 14)], mid, out, 2)
        L(9, 6, 19, 6, hi, 1); L(11, -2, 17, -2, hi, 1)
        L(14, -14, 30, -2, hi, 2); G([(30, -2), (37, -2), (37, 5)], acc, out, 1)
        L(15, 8, 36, 12, out, 2)
    elif arch == 'factory':
        R(4, 2, 24, 12, mid, out, 2)
        G([(4, 2), (10, -6), (16, 2)], alt, out, 1)
        R(20, -18, 26, 2, dk, out, 2)
        O(20, -24, 28, -16, acc, out, 1)
        O(26, 8, 34, 16, alt, out, 2); O(30, 12, 36, 18, acc, out, 1)
        L(8, 7, 18, 7, hi, 1)
    elif arch == 'exchange':
        L(4, 10, 28, 0, acc, 2); G([(28, 0), (20, -2), (24, 5)], alt, out, 1)
        L(6, 2, 30, -8, acc, 2); G([(30, -8), (22, -10), (26, -3)], alt, out, 1)
        O(10, 8, 20, 18, alt, out, 2); R(13, 11, 17, 15, acc, out, 1)
    elif arch == 'armory':
        O(8, -2, 24, 14, mid, out, 2)
        O(13, 3, 19, 9, dk, out, 1)
        for gx, gy in ((16, 0), (16, 12), (10, 6), (22, 6)):
            O(gx - 2, gy - 2, gx + 2, gy + 2, acc, out, 1)
        L(26, 12, 34, 2, hi, 2); O(32, 0, 36, 4, alt, out, 1)
    elif arch == 'treasury':
        O(12, -2, 26, 12, mid, out, 2)
        O(16, 2, 22, 8, alt, out, 1); R(18, 4, 20, 6, out, out, 1)
        L(4, 10, 12, 10, acc, 2); L(26, 10, 34, 10, acc, 2)
        O(28, 2, 36, 10, alt, out, 2)
    elif arch == 'trap':
        O(-22, 12, -14, 20, acc, out, 1)
        O(-6, 14, 4, 22, alt, out, 1)
        O(10, 12, 18, 20, acc, out, 1)
        G([(-2, 14), (-2, 0), (2, 0), (2, 14)], alt, out, 1)
        L(0, 0, 0, -10, hi, 2); O(-3, -14, 3, -8, acc, out, 1)
    elif arch == 'onegun':
        R(-2, 2, 10, 14, dk, out, 2)
        L(8, 8, 36, -8, out, 7); L(8, 8, 36, -8, hi, 3)
        O(33, -13, 41, -5, acc, out, 2); O(0, 5, 4, 9, alt, out, 1)
    elif arch == 'flamer':
        O(4, 0, 12, 10, alt, out, 2); O(4, 9, 12, 18, alt, out, 2)
        L(10, 5, 36, -1, out, 5); L(10, 5, 36, -1, hi, 2)
        G([(36, -5), (44, -2), (40, 0), (45, 4), (36, 2)], acc, out, 1)
        O(1, 2, 5, 6, hi, out, 1)
    _g3 = len(P)
    # ---- crown / roof: 8 structural variants ----
    if cr == 0:
        L(-8, -8, -13, -28, acc, 2); L(8, -8, 13, -28, alt, 2)
        O(-15, -31, -11, -27, hi, out, 1); O(11, -31, 15, -27, hi, out, 1)
    elif cr == 1:
        L(0, -8, 0, -18, hi, 2)
        G([(-14, -24), (-8, -30), (0, -32), (8, -30), (14, -24), (7, -26), (0, -27), (-7, -26)], alt, out, 2)
        O(-2, -24, 2, -20, acc, out, 1)
    elif cr == 2:
        O(-12, -20, 12, -4, col, out, 2)
        O(-4, -16, 4, -10, alt, out, 1)
        L(-6, -14, -2, -14, hi, 1)
    elif cr == 3:
        G([(-10, -8), (-14, -27), (-3, -15)], alt, out, 1)
        G([(0, -8), (0, -34), (7, -14)], acc, out, 1)
        G([(8, -12), (16, -25), (12, -7)], alt, out, 1)
    elif cr == 4:
        R(-12, -28, -8, -6, col, out, 1); R(8, -34, 12, -6, col, out, 1)
        G([(-12, -28), (-10, -34), (-8, -28)], alt, out, 1)
        G([(8, -34), (10, -40), (12, -34)], acc, out, 1)
    elif cr == 5:
        L(0, -8, 0, -34, hi, 2)
        G([(0, -34), (17, -29), (0, -23)], acc, out, 2)
        O(-2, -30, 2, -26, alt, out, 1)
    elif cr == 6:
        G([(-14, -6), (2, -34), (15, -6), (6, -2), (-6, -2)], mid, out, 2)
        L(2, -30, 2, -4, hi, 1); O(-3, -9, 3, -3, alt, out, 1)
    else:
        O(-17, -33, 17, -15, '', acc, 2)
        O(-9, -29, 9, -19, alt, out, 1)
        L(0, -15, 0, -7, hi, 2)
    _TD_NEW_GROUPS[ck] = (1, _g1, _g2, _g3, len(P))
    _TD_COMPACT_CACHE[ck] = P
    return P


def td_compact_prims(kind, flash=False, pal=None, level=1):
    return _td_new_prims(kind, flash, pal, 2 if int(level) >= 2 else 1)


def _td_prim_area(p):
    t = p[0]
    if t in ('r', 'o'):
        return abs(p[3] - p[1]) * abs(p[4] - p[2])
    if t == 'p':
        xs = [p[i] for i in range(1, len(p) - 3, 2)]
        ys = [p[i] for i in range(2, len(p) - 3, 2)]
        return (max(xs) - min(xs)) * (max(ys) - min(ys)) if xs else 0.0
    return 0.0


def _td_prim_len(p):
    if p[0] != 'l':
        return -1.0
    return math.hypot(p[3] - p[1], p[4] - p[2])


def _td_new_prims_lite(kind, flash=False, pal=None):
    ck = (kind, bool(flash), pal if pal is None or isinstance(pal, tuple) else tuple(pal), 2)
    _lc = _TD_LITE_CACHE.get(('L',) + ck)
    if _lc is not None:
        return _lc
    full = _td_new_prims(kind, flash, pal, 2)
    g = _TD_NEW_GROUPS.get(ck)
    if not g or len(full) < 8:
        _TD_LITE_CACHE[('L',) + ck] = full
        return full
    s0, b1, b2, b3, total = g
    out = []
    for lo, hi in ((1, b1), (b1, b2), (b2, b3), (b3, total)):
        part = list(range(lo, hi))
        if not part:
            continue
        part.sort(key=lambda i: _td_prim_area(full[i]), reverse=True)
        chosen = part[:1]
        for i in sorted(chosen):
            out.append(full[i])
    _TD_LITE_CACHE[('L',) + ck] = out
    return out


def _td_new_prims_micro(kind, pal=None):
    ck = (kind, False, pal if pal is None or isinstance(pal, tuple) else tuple(pal), 2)
    _mc = _TD_LITE_CACHE.get(('M',) + ck)
    if _mc is not None:
        return _mc
    full = _td_new_prims(kind, False, pal, 2)
    g = _TD_NEW_GROUPS.get(ck)
    if not g or len(full) < 6:
        out = full[1:5]
        _TD_LITE_CACHE[('M',) + ck] = out
        return out
    s0, b1, b2, b3, total = g
    out = []
    for lo, hi in ((1, b1), (b2, b3), (b3, total)):
        part = list(range(lo, hi))
        if not part:
            continue
        part.sort(key=lambda i: _td_prim_area(full[i]), reverse=True)
        out.append(full[part[0]])
    _TD_LITE_CACHE[('M',) + ck] = out
    return out


def td_draw_new_fac(cv, kind, x, y, flash=False, s=1.0, pal=None, compact=False):
    if kind not in TD_NEW_META:
        return
    if compact:
        if pal is None and not flash:
            _pr = _TD_LITE_U.get(kind)
            if _pr is None:
                _pr = _td_new_prims_lite(kind, False, None)
                _TD_LITE_U[kind] = _pr
        else:
            _pr = _td_new_prims_lite(kind, flash, pal)
    else:
        _pr = _td_new_prims(kind, flash, pal, 2)
    td_draw_prim_list(cv, _pr, x, y, s)


def td_draw_base_fac(cv, kind, x, y, flash=False, s=1.0, pal=None, compact=False):
    if kind in TD_NEW_META:
        return td_draw_new_fac(cv, kind, x, y, flash, s, pal, compact)
    if kind in TD_ARCH:
        kind = TD_ARCH[kind]
    if pal is None:
        B = '#fff3c4' if flash else '#69a6ff'
        D = '#1d4176'
        A = '#ffe27a'
        S = '#c9d6df'
        W = '#e8eef4'
        T = '#8a7648'
        def _pc(c):
            return c
    else:
        _pcol, _pout, _pacc = pal
        _pcache = {}
        def _pc(c):
            if not c:
                return c
            if c in _pcache:
                return _pcache[c]
            if c == '#69a6ff':
                v = _pcol
            elif c == '#fff3c4':
                v = td_col_mix(_pcol, '#ffffff', 0.68)
            elif c == '#1d4176':
                v = _pout
            elif c in ('#ffe27a', '#ffd35a', '#ffcf4a', '#ff5a4a', '#ff4a3a', '#ff6a4a'):
                v = _pacc
            elif c in ('#ffffff', '#eaffff', '#eaffef'):
                v = td_col_mix(_pcol, '#ffffff', 0.8)
            elif c in ('#dff8ff', '#bff0ff', '#bfe4ff', '#dfe8f2', '#c9d6df', '#e8eef4'):
                v = td_col_mix(_pcol, '#ffffff', 0.52)
            else:
                try:
                    r = int(c[1:3], 16); g = int(c[3:5], 16); b = int(c[5:7], 16)
                    lum = (0.30 * r + 0.59 * g + 0.11 * b) / 255.0
                except Exception:
                    v = c
                else:
                    if lum < 0.28:
                        v = td_col_mix(_pout, _pcol, max(0.0, lum / 0.28 * 0.42))
                    elif lum < 0.64:
                        v = td_col_mix(_pout, _pcol, 0.42 + (lum - 0.28) / 0.36 * 0.58)
                    else:
                        v = td_col_mix(_pcol, '#ffffff', min(0.55, 0.08 + (lum - 0.64) / 0.36 * 0.55))
            _pcache[c] = v
            return v
        B = _pcol
        D = _pout
        A = _pacc
        S = td_col_mix(_pcol, '#ffffff', 0.44)
        W = td_col_mix(_pcol, '#ffffff', 0.66)
        T = td_col_mix(_pcol, _pout, 0.5)

    def R(a, b, c, d, fill, outline=D, w=1):
        cv.create_rectangle(x + a * s, y + b * s, x + c * s, y + d * s, fill=_pc(fill), outline=_pc(outline), width=w)

    def O(a, b, c, d, fill, outline=D, w=1):
        cv.create_oval(x + a * s, y + b * s, x + c * s, y + d * s, fill=_pc(fill), outline=_pc(outline), width=w)

    def L(a, b, c, d, fill=A, w=2):
        cv.create_line(x + a * s, y + b * s, x + c * s, y + d * s, fill=_pc(fill), width=w, capstyle='round')

    def P(pts, fill, outline=D, w=1):
        q = []
        for px, py in pts:
            q += [x + px * s, y + py * s]
        cv.create_polygon(q, fill=_pc(fill), outline=_pc(outline), width=w)

    def sol(tp, ox, oy, sc, facing=1):
        pts = []
        for px, py in SHAPES.get(tp, SHAPES['rifle']):
            pts.append(x + (ox + px * sc * facing) * s)
            pts.append(y + (oy + py * 0.78 * sc) * s)
        cv.create_polygon(pts, fill=B, outline=D, width=1)

    cv.create_oval(x - 30 * s, y + 16 * s, x + 30 * s, y + 26 * s, fill=_pc('#12251c'), outline='')
    if kind == 'mg':
        sol('mg', -2, 2, 2.6)
        R(-30, 10, -4, 24, '#b79a5c')
        R(-2, 10, 28, 24, '#a88c52')
        L(-26, 17, 24, 17, '#ffe27a', 2)
        L(18, -6, 34, -6, '#dfe8f2', 3)
        O(28, 12, 32, 16, '#ffd35a', D)
    elif kind == 'mortar':
        sol('mortar', -8, 4, 2.5)
        L(2, 4, 22, -22, '#55606c', 7)
        L(2, 4, 22, -22, '#aeb9c4', 3)
        O(-14, 14, 12, 26, '#6b7682')
        O(22, -31, 33, -20, A, D)
        L(18, -16, 27, -27, '#ff9a3c', 2)
    elif kind == 'wall':
        R(-34, 6, -2, 22, '#b79a5c')
        R(2, 6, 34, 22, '#a88c52')
        R(-26, -12, 6, 4, '#c2a566')
        R(10, -12, 30, 4, '#b79a5c')
        R(-12, -28, 14, -14, '#cdb078')
        for _bx, _by in ((-34, 6), (2, 6), (-26, -12), (10, -12), (-12, -28)):
            L(_bx + 4, _by + 2, _bx + 14, _by + 10, '#8a7648', 1)
            L(_bx + 14, _by + 2, _bx + 4, _by + 10, '#8a7648', 1)
    elif kind == 'barracks':
        P([(-26, 18), (0, -22), (26, 18)], '#4f7a5c', D, 2)
        L(-26, 18, 0, 4, '#2f5a40', 2)
        L(0, 4, 26, 18, '#2f5a40', 2)
        L(22, -24, 22, 4, T, 2)
        P([(22, -24), (38, -19), (22, -14)], '#ff6a4a', D, 1)
        sol('rifle', -12, 12, 1.8)
        sol('smg', 2, 14, 1.6)
    elif kind == 'watch':
        L(-16, 26, -8, -6, T, 3)
        L(16, 26, 8, -6, T, 3)
        L(-12, 10, 12, 10, T, 2)
        L(-16, 22, 16, 4, '#6b5b3d', 1)
        R(-22, -14, 22, -4, T)
        P([(-26, -14), (0, -32), (26, -14)], '#8a5a3a', D, 2)
        sol('sniper', 0, -12, 1.6)
        cv.create_arc(x - 26 * s, y - 30 * s, x + 26 * s, y + 12 * s, start=200, extent=140, style='arc', outline=A, width=1)
    elif kind == 'hospital':
        R(-22, -6, 22, 20, W)
        P([(-26, -6), (0, -26), (26, -6)], '#7fce9c', D, 2)
        L(0, 0, 0, 12, '#2fbf6a', 4)
        L(-6, 6, 6, 6, '#2fbf6a', 4)
        sol('rifle', 30, 12, 1.6)
    elif kind == 'missile':
        R(-26, 10, 26, 26, '#5b6672')
        L(-24, 18, 24, 18, A, 2)
        O(-16, 12, 16, 26, '#2e3640')
        R(-7, -30, 7, 10, W)
        P([(-7, -30), (0, -44), (7, -30)], '#ff5a4a', D, 1)
        P([(-7, -2), (-17, 9), (-7, 5)], '#55606c', D, 1)
        P([(7, -2), (17, 9), (7, 5)], '#55606c', D, 1)
        L(0, -24, 0, 4, '#ff9a3c', 2)
    elif kind == 'flamer':
        O(-32, -4, -14, 14, '#ff9a3c')
        O(-26, 2, -8, 20, '#e07a2a')
        sol('mg', 4, 6, 2.6)
        L(-14, 10, 8, 2, '#b05a20', 2)
        L(20, -4, 36, -4, '#55606c', 4)
        P([(36, -8), (46, -4), (36, 0)], '#ffd35a', D, 1)
    elif kind == 'laser':
        R(-18, 14, 18, 26, '#3a4a60')
        P([(-14, 14), (10, 2), (-10, 2)], '#4a5a70', D, 1)
        P([(0, -32), (16, -6), (-16, -6)], '#7fe6ff', '#2ab8e8', 2)
        L(0, -24, 0, -8, '#ffffff', 2)
        L(16, -4, 32, -10, '#5fe8ff', 3)
        O(28, -14, 36, -6, '#eaffff', '#2ab8e8')
    elif kind == 'tesla':
        R(-20, 16, 20, 26, '#3a3550')
        O(-16, 4, 16, 14, '#4a3a6a', '#c9b0ff', 2)
        O(-13, -6, 13, 4, '#4a3a6a', '#c9b0ff', 2)
        O(-10, -16, 10, -6, '#4a3a6a', '#c9b0ff', 2)
        O(-7, -30, 7, -16, '#c9b0ff', '#6b3fd0', 2)
        L(-14, -28, -22, -36, '#c9b0ff', 2)
        L(14, -22, 24, -28, '#c9b0ff', 2)
        L(-4, -34, -8, -42, '#ffffff', 1)
    elif kind == 'sniper':
        sol('sniper', -4, 6, 3.0)
        L(8, 10, 20, 24, '#55606c', 2)
        L(8, 10, -2, 24, '#55606c', 2)
        O(-4, -18, 8, -8, '#dfe8f2', D, 1)
        L(20, -6, 32, -14, '#ffe27a', 2)
        O(28, -20, 36, -12, A, D)
    elif kind == 'icetower':
        R(-18, 14, 18, 26, '#8fa3b8')
        P([(0, -34), (10, -12), (0, 4), (-10, -12)], '#dff8ff', '#2a8fb0', 2)
        P([(-12, -16), (-6, -4), (-14, 6), (-20, -4)], '#bff0ff', '#2a8fb0', 1)
        P([(12, -16), (20, -4), (14, 6), (6, -4)], '#bff0ff', '#2a8fb0', 1)
        L(-14, -18, -14, -10, '#7fe6ff', 1)
        L(16, -20, 16, -12, '#7fe6ff', 1)
    elif kind == 'cannon':
        O(-18, 2, 2, 22, '#6b5b3d', D, 2)
        O(-12, 8, -4, 16, '#3a2a1e')
        L(-22, 24, -10, 14, '#6b5b3d', 3)
        L(-10, 14, 4, 22, '#6b5b3d', 3)
        P([(8, -6), (22, -2), (18, 18), (4, 14)], '#5b6672', D, 2)
        L(10, 4, 34, -14, '#55606c', 7)
        L(10, 4, 34, -14, '#aeb9c4', 3)
        O(30, -22, 41, -11, A, D)
    elif kind == 'minigun':
        L(-2, 6, -20, 24, '#55606c', 3)
        L(-2, 6, 16, 24, '#55606c', 3)
        L(-2, 6, 0, 24, '#55606c', 2)
        R(-20, -10, 8, 8, '#4a6a48')
        R(8, -9, 32, -7, '#9be37a')
        R(8, -4, 34, -2, '#9be37a')
        R(8, 1, 32, 3, '#9be37a')
        O(-24, -12, -8, 4, '#6b8f5a', D, 2)
        O(0, -4, 4, 0, '#ffe27a', D)
    elif kind == 'bunker':
        O(-28, 0, 28, 28, '#9aa6b2', D, 2)
        O(-22, 6, 22, 26, '#7f8b97', D, 1)
        R(-15, 3, 15, 9, '#1d242c', '#55606c', 1)
        L(10, 6, 38, 2, '#55606c', 4)
        R(-30, 20, -2, 30, '#b79a5c')
        R(2, 20, 30, 30, '#a88c52')
    elif kind == 'minefield':
        L(-32, -4, -32, 22, T, 2)
        P([(-40, -22), (-24, -22), (-24, -6), (-40, -6)], A, D, 1)
        L(-32, -18, -32, -10, '#3a2a1e', 2)
        O(-22, 10, -8, 24, '#3a2a1e', '#8a7648', 1)
        L(-19, 11, -21, 6, '#8a7648', 1)
        L(-11, 11, -9, 6, '#8a7648', 1)
        O(-15, 13, -11, 17, '#ff4a3a', '#ff4a3a')
        O(2, 14, 16, 28, '#3a2a1e', '#8a7648', 1)
        O(6, 17, 10, 21, '#ff4a3a', '#ff4a3a')
        O(16, 2, 30, 16, '#3a2a1e', '#8a7648', 1)
        O(20, 5, 24, 9, '#ffe27a', '#ffe27a')
    elif kind == 'signal':
        R(-7, 0, 7, 26, '#55606c')
        R(-14, 20, 14, 28, '#3a4a60')
        P([(-24, -10), (0, -28), (24, -10), (18, 0), (-18, 0)], '#bfe4ff', '#2a8fb0', 2)
        L(0, -24, 0, -10, '#2a8fb0', 2)
        cv.create_arc(x - 32 * s, y - 40 * s, x + 32 * s, y + 4 * s, start=200, extent=140, style='arc', outline=_pc('#8fe37a'), width=2)
        cv.create_arc(x - 24 * s, y - 32 * s, x + 24 * s, y - 2 * s, start=200, extent=140, style='arc', outline=_pc('#8fe37a'), width=1)
    elif kind == 'artillery':
        R(-28, 6, 24, 18, '#4a6a48')
        R(8, 0, 28, 16, '#3a5638')
        O(-24, 12, -10, 26, '#2a2a2a', D, 1)
        O(8, 12, 22, 26, '#2a2a2a', D, 1)
        L(-10, 2, 14, -18, '#55606c', 5)
        L(-6, -2, 16, -20, '#ffb066', 3)
        L(-2, 2, 20, -16, '#ffb066', 3)
        L(2, 6, 22, -12, '#ffb066', 3)
        P([(16, -22), (22, -28), (22, -18)], '#ff5a4a', D, 1)
    elif kind == 'drone':
        R(-26, 18, 26, 28, '#3a4a60')
        R(-10, -8, 10, 8, '#4a6a48')
        L(-22, -16, 22, 2, '#bfe4ff', 2)
        L(-22, 2, 22, -16, '#bfe4ff', 2)
        for _rx, _ry in ((-24, -18), (24, -18), (-24, 2), (24, 2)):
            O(_rx - 7, _ry - 3, _rx + 7, _ry + 3, '#eaffef', '#8fe37a')
        O(-3, 7, 3, 13, A, D)
        L(0, -8, 0, -20, '#9be37a', 2)
    elif kind == 'onegun':
        R(-26, 4, 26, 24, '#8f9aa6')
        R(-30, -2, 30, 6, '#6b7682')
        R(-18, 10, -6, 18, '#22303c')
        R(6, 10, 18, 18, '#22303c')
        P([(-14, -2), (-8, -18), (8, -18), (14, -2)], '#c9a25a', D, 2)
        L(-6, -4, 26, -22, '#4a5560', 8)
        L(-6, -4, 26, -22, '#aeb9c4', 3)
        O(23, -29, 35, -17, A, D)
        L(-26, 26, 26, 26, '#55606c', 2)
        for _dx in (-18, -6, 6, 18):
            L(_dx, 20, _dx + 6, 14, A, 2)
    elif kind == 'depot':
        R(-28, 4, 28, 26, '#b79a5c')
        P([(-32, 4), (0, -22), (32, 4)], '#4f7a5c', D, 2)
        R(-22, 10, -6, 24, '#a88c52')
        R(6, 10, 22, 24, '#c2a566')
        L(-20, 17, 20, 17, '#8a7648', 1)
        O(-10, -16, 10, 2, A, D, 2)
        L(-4, -7, 4, -7, '#8a6a1f', 2)
        L(0, -11, 0, -3, '#8a6a1f', 2)
        O(12, -2, 26, 12, A, D)
    elif kind == 'oilfield':
        R(-30, 18, 30, 28, '#5b6672')
        L(-22, 18, -4, -30, T, 4)
        L(22, 18, 4, -30, T, 4)
        L(-18, 4, 18, 4, T, 2)
        L(-14, -8, 14, -8, T, 2)
        L(-9, -20, 9, -20, T, 2)
        R(-16, -42, -2, -31, '#3a4a60')
        L(-16, -36, -2, -36, A, 2)
        O(-20, 10, -4, 24, '#3a4a60', D)
        L(-12, 12, -12, 22, A, 2)
        P([(16, -20), (26, -20), (22, -10)], A, D, 1)
        O(12, -6, 22, 4, '#ff9a3c', D)
    elif kind == 'factory':
        R(-28, 4, 28, 26, '#6b7682')
        P([(-28, 4), (-28, -8), (-14, 2), (-14, -10), (0, 0), (0, -12), (14, -2), (14, 4)], '#55606c', D, 2)
        R(16, -32, 27, 4, '#4a5560')
        R(16, -32, 27, -26, A)
        R(16, -20, 27, -14, A)
        O(-12, 10, 4, 26, '#2e3640', D)
        O(14, -42, 26, -30, '#c9d6df', '')
        O(24, -46, 34, -36, '#dfe8f2', '')
        O(-22, 10, -6, 26, A, D)
        L(-17, 18, -11, 18, '#8a6a1f', 2)
        L(-14, 15, -14, 21, '#8a6a1f', 2)
    elif kind == 'exchange':
        R(-28, 8, 28, 26, '#4a6a48')
        P([(-30, 8), (-22, -6), (22, -6), (30, 8)], '#c9a25a', D, 2)
        L(-24, 14, 24, 14, A, 2)
        L(-18, 12, -10, 20, A, 2)
        L(-10, 20, -2, 12, A, 2)
        L(18, 12, 10, 20, A, 2)
        L(10, 20, 2, 12, A, 2)
        O(-10, -28, 10, -8, A, D, 2)
        L(-4, -18, 4, -18, '#8a6a1f', 2)
        L(0, -23, 0, -13, '#8a6a1f', 2)
    elif kind == 'armory':
        R(-28, 6, 28, 26, '#6b5b3d')
        P([(-28, 6), (-28, -4), (-12, 4), (-12, -6), (4, 4), (4, -8), (20, 2), (20, 6)], '#8a7648', D, 2)
        R(12, -30, 23, 4, '#55606c')
        R(12, -32, 23, -26, A)
        O(-6, 10, 12, 28, '#2e2420', D, 2)
        P([(-2, 24), (0, 14), (4, 20), (7, 12), (9, 24)], '#ff9a3c', D, 1)
        L(-22, 10, -12, 22, '#dfe8f2', 3)
        L(-12, 10, -22, 22, '#dfe8f2', 3)
        O(-24, 22, -16, 30, A, D)
    elif kind == 'treasury':
        R(-28, 8, 28, 25, '#8f9aa6')
        P([(-32, 8), (0, -20), (32, 8)], '#c9a25a', D, 2)
        R(-34, 25, 34, 31, '#6b7682')
        for _bx in (-21, -7, 7, 21):
            R(_bx - 3, 10, _bx + 3, 24, '#c9d6df', D)
        O(-11, -24, 11, -2, A, D, 2)
        L(-5, -13, 5, -13, '#8a6a1f', 2)
        L(0, -19, 0, -7, '#8a6a1f', 2)
    elif kind == 'trap':
        O(-34, -8, 34, 20, '#2a2018', '#ffcf4a', 2)
        O(-25, -2, 25, 16, '#3a2a18', '#c9862e', 1)
        for _dx in (-24, -12, 0, 12, 24):
            P([(_dx - 5, 12), (_dx, -10), (_dx + 5, 12)], '#d9c7a0', '#6b5b3d', 1)
        P([(-7, -6), (7, -6), (0, -26)], A, '#c9862e', 2)
        R(-1.5, -20, 1.5, -12, '#3a2a18', '#3a2a18', 1)
        O(-2, -10, 2, -6, '#3a2a18', '#3a2a18')


def td_draw_skin_def(cv, kind, x, y, flash=False, idx=None, scale=1.0, compact=False):
    if idx is None:
        td_draw_base_fac(cv, kind, x, y, flash, scale, None, compact)
        return
    _sklist = TD_SKINS.get(kind) or []
    _sk = _sklist[int(idx)] if 0 <= int(idx) < len(_sklist) else {'col': '#69a6ff'}
    _idx = int(idx)
    _ring = _sk['col']
    _col = '#fff3c4' if flash else _ring
    _out = '#10202c'
    _acc = '#fff2c0' if _idx == 0 else (td_col_mix(_col, '#fff0a0', 0.55) if _idx == 1 else '#ffe27a')
    _s = float(scale)
    if _s >= 0.8:
        _rr = 37 if _idx >= 2 else 34
        cv.create_oval(x - _rr * _s, y - _rr * _s + 2 * _s, x + _rr * _s, y + _rr * _s + 2 * _s, outline=td_col_mix(_col, '#0a1018', 0.35), width=4)
        cv.create_oval(x - (_rr - 2) * _s, y - (_rr - 2) * _s + 2 * _s, x + (_rr - 2) * _s, y + (_rr - 2) * _s + 2 * _s, outline=_col, width=2)
    td_draw_base_fac(cv, kind, x, y, flash, _s, (_col, _out, _acc), compact)
    _lc = td_col_mix(_col, '#ffffff', 0.35)
    _dk = td_col_mix(_col, '#061018', 0.55)
    if _idx == 0:
        cv.create_oval(x - 36 * _s, y + 4 * _s, x - 25 * _s, y + 15 * _s, fill=_lc, outline=_out, width=1)
        cv.create_oval(x + 25 * _s, y + 4 * _s, x + 36 * _s, y + 15 * _s, fill=_lc, outline=_out, width=1)
        cv.create_polygon(x, y - 44 * _s, x + 6 * _s, y - 35 * _s, x, y - 30 * _s, x - 6 * _s, y - 35 * _s, fill=_acc, outline=_out, width=1)
    elif _idx == 1:
        cv.create_polygon(x - 22 * _s, y - 4 * _s, x - 44 * _s, y - 26 * _s, x - 34 * _s, y - 2 * _s, x - 22 * _s, y + 8 * _s, fill=_dk, outline=_acc, width=2)
        cv.create_polygon(x + 22 * _s, y - 4 * _s, x + 44 * _s, y - 26 * _s, x + 34 * _s, y - 2 * _s, x + 22 * _s, y + 8 * _s, fill=_dk, outline=_acc, width=2)
        cv.create_polygon(x, y - 46 * _s, x + 7 * _s, y - 32 * _s, x - 7 * _s, y - 32 * _s, fill=_acc, outline=_out, width=1)
        cv.create_line(x - 34 * _s, y - 8 * _s, x - 20 * _s, y + 2 * _s, fill=_acc, width=2)
        cv.create_line(x + 34 * _s, y - 8 * _s, x + 20 * _s, y + 2 * _s, fill=_acc, width=2)
    else:
        cv.create_polygon(x - 18 * _s, y - 6 * _s, x - 48 * _s, y - 34 * _s, x - 42 * _s, y - 4 * _s, x - 22 * _s, y + 8 * _s, fill=_lc, outline=_acc, width=2)
        cv.create_polygon(x + 18 * _s, y - 6 * _s, x + 48 * _s, y - 34 * _s, x + 42 * _s, y - 4 * _s, x + 22 * _s, y + 8 * _s, fill=_lc, outline=_acc, width=2)
        cv.create_polygon(x - 22 * _s, y - 32 * _s, x, y - 52 * _s, x + 22 * _s, y - 32 * _s, x + 14 * _s, y - 26 * _s, x, y - 36 * _s, x - 14 * _s, y - 26 * _s, fill=_acc, outline=_out, width=1)
        cv.create_oval(x - 44 * _s, y - 30 * _s, x - 37 * _s, y - 23 * _s, fill='#fffbe6', outline=_acc)
        cv.create_oval(x + 37 * _s, y - 30 * _s, x + 44 * _s, y - 23 * _s, fill='#fffbe6', outline=_acc)
        cv.create_oval(x - 50 * _s, y + 8 * _s, x - 43 * _s, y + 15 * _s, fill=_acc, outline='')
        cv.create_oval(x + 43 * _s, y + 8 * _s, x + 50 * _s, y + 15 * _s, fill=_acc, outline='')
    if td_arch(kind) in ('mg', 'flamer', 'laser', 'tesla', 'sniper', 'cannon', 'minigun', 'bunker', 'artillery', 'missile', 'onegun', 'drone'):
        cv.create_oval(x + 28 * _s, y - 24 * _s, x + 38 * _s, y - 14 * _s, fill=_acc, outline=_out, width=1)
        cv.create_oval(x + 31 * _s, y - 21 * _s, x + 35 * _s, y - 17 * _s, fill='#ffffff', outline='')
    if flash:
        cv.create_polygon(x + 34 * _s, y - 2 * _s, x + 46 * _s, y - 8 * _s, x + 42 * _s, y - 2 * _s, x + 48 * _s, y + 4 * _s, x + 36 * _s, y + 3 * _s, fill='#ffe27a', outline='#ff9a3c', width=1)
        cv.create_oval(x + 34 * _s, y - 5 * _s, x + 42 * _s, y + 3 * _s, fill='#fffbe6', outline='')
    _rf = (_s if _s < 1.0 else max(1.0, _s * 0.8))
    cv.create_oval(x - 32 * _rf, y - 26 * _rf, x + 32 * _rf, y + 28 * _rf, outline=_ring, width=(3 if _idx > 0 else 2))
    if _idx >= 2:
        cv.create_oval(x - 37 * _rf, y - 31 * _rf, x + 37 * _rf, y + 33 * _rf, outline=_acc, width=1)
    if _idx > 0 and _s >= 0.8:
        cv.create_oval(x + 18 * _rf, y - 32 * _rf, x + 36 * _rf, y - 14 * _rf, fill='#10202c', outline=_ring, width=2)
        cv.create_text(x + 27 * _rf, y - 23 * _rf, text=('Ⅱ' if _idx == 1 else 'Ⅲ'), fill=_ring, font=('Microsoft YaHei', 8, 'bold'))

def td_draw_soldier(cv, x, y, tp, side, scale=1.9, facing=1, flash=False, tint=None):
    pts0 = SHAPES.get(tp, SHAPES['rifle'])
    col = '#fff3c4' if flash else (tint if tint else ('#69a6ff' if side == 'P' else '#ff7261'))
    out = '#1d4176' if side == 'P' else ('#2a1410' if tint else '#7a2418')
    pts = []
    for px, py in pts0:
        py *= 0.78
        pts.append(x + px * scale * facing)
        pts.append(y + py * scale)
    cv.create_polygon(pts, fill=col, outline=out, width=1)


def td_make_chest(level, world=0, bonus=0):
    lv = max(1, min(TD_LEVELS, int(level or 1)))
    wd = td_world_clamp(world)
    eff = min(30, lv + wd * 4 + max(0, int(bonus or 0)))
    rewards = []
    for _ in range(10):
        k = td_rand_card_kind()
        lo = min(9, 1 + (eff - 1) // 2)
        hi = min(10, 2 + eff + (1 if eff >= 5 else 0))
        n = random.randint(lo, max(lo, hi))
        crit = random.random() < min(0.35, 0.05 + 0.03 * eff)
        if crit:
            n2 = min(10, n * 2)
            crit = n2 > n
            n = n2
        rewards.append({'kind': k, 'n': min(10, n), 'crit': crit})
    return {'rewards': rewards, 'stage': 0, 'rt': 0.0, 'rn': 0, 'total': sum(r['n'] for r in rewards)}


def td_chest_finish(T):
    ch = T.get('chest')
    if not ch or ch.get('stage') == 2:
        return
    td_ensure_prog()
    while ch['rn'] < len(ch['rewards']):
        rw = ch['rewards'][ch['rn']]
        td_shard_add(rw['kind'], rw['n'])
        ch['rn'] += 1
    ch['stage'] = 2
    ch['rt'] = 0.0


def td_draw_mini_fac_icon(cv, kind, cx, cy, locked=False, flash=False, scale=0.42):
    _arch = TD_ARCH.get(kind, 'mg')
    if kind in TD_NEW_META:
        _mc = _TD_MICRO_L if locked else _TD_MICRO_U
        _pr = _mc.get(kind)
        if _pr is None:
            _m = TD_NEW_META[kind]
            _pal = (('#445666', '#19242e', '#8a9aa8', '#a9b7c4') if locked else (_m['col'], _m['out'], _m['acc'], _m['alt']))
            _pr = _td_new_prims_micro(kind, _pal)
            _mc[kind] = _pr
        td_draw_prim_list(cv, _pr, cx, cy, 0.35)
        return
    col = '#3d5166' if locked else ('#fff3c4' if flash else '#69a6ff')
    out = '#24374a' if locked else '#1d4176'

    def sol(tp, ox, oy, sc):
        pts = []
        for px, py in SHAPES.get(tp, SHAPES['rifle']):
            pts.append(cx + ox + px * sc)
            pts.append(cy + oy + py * 0.78 * sc)
        cv.create_polygon(pts, fill=col, outline=out, width=1)

    if kind == 'hospital':
        sol('rifle', -2, 4, scale * 1.0)
        cv.create_text(cx + 11, cy - 15, text='+', fill=('#3f586e' if locked else '#8fe3b4'), font=('Microsoft YaHei', 12, 'bold'))
    elif kind == 'watch':
        sol('sniper', -4, 4, scale * 0.95)
        cv.create_line(cx - 13, cy + 19, cx - 6, cy - 14, fill=('#3f586e' if locked else '#8fd0ff'), width=2)
    elif kind == 'barracks':
        sol('rifle', -9, 6, scale * 0.88)
        sol('smg', 10, 12, scale * 0.84)
    elif kind == 'missile':
        sol('warship', -1, 3, scale * 0.82)
        cv.create_line(cx - 10, cy - 19, cx + 12, cy - 19, fill=('#3f586e' if locked else '#e08aff'), width=3)
    elif kind == 'flamer':
        cv.create_rectangle(cx - 13, cy - 4, cx + 4, cy + 10, fill=('#3c4855' if locked else '#8a4a1e'), outline=out)
        cv.create_line(cx + 4, cy + 2, cx + 16, cy + 2, fill=('#3c4855' if locked else '#ffb066'), width=4)
        cv.create_polygon(cx + 15, cy + 2, cx + 9, cy - 10, cx + 12, cy - 2, cx + 8, cy - 8, cx + 4, cy + 2, fill=('#3d5166' if locked else '#ff7a3c'), outline=out)
    elif kind == 'laser':
        cv.create_polygon(cx - 6, cy + 12, cx - 2, cy - 12, cx + 6, cy - 12, cx + 2, cy + 12, fill=('#3c4855' if locked else '#2a6b8a'), outline=out)
        cv.create_oval(cx - 5, cy - 17, cx + 5, cy - 7, fill=('#3d5166' if locked else '#5fe8ff'), outline=out)
        cv.create_line(cx - 15, cy + 4, cx + 15, cy + 4, fill=('#3d5166' if locked else '#5fe8ff'), width=3)
    elif kind == 'tesla':
        cv.create_rectangle(cx - 7, cy + 4, cx + 7, cy + 15, fill=('#3c4855' if locked else '#5a3f8a'), outline=out)
        cv.create_polygon(cx + 1, cy - 20, cx - 7, cy - 4, cx - 1, cy - 4, cx - 5, cy + 10, cx + 8, cy - 8, cx + 1, cy - 8, cx + 5, cy - 20, fill=('#3d5166' if locked else '#e0d0ff'), outline=out)
        cv.create_oval(cx - 4, cy - 20, cx + 4, cy - 13, fill=('#3d5166' if locked else '#c9b0ff'), outline='')
    elif kind == 'sniper':
        cv.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, outline=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_line(cx - 15, cy, cx + 15, cy, fill=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_line(cx, cy - 15, cx, cy + 15, fill=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=('#3d5166' if locked else '#ff6a55'), outline=out)
    elif kind == 'icetower':
        cv.create_polygon(cx, cy - 16, cx + 12, cy - 2, cx + 7, cy + 13, cx - 7, cy + 13, cx - 12, cy - 2, fill=('#3c4855' if locked else '#5fb8d9'), outline=out)
        cv.create_line(cx, cy - 12, cx, cy + 10, fill=('#3d5166' if locked else '#dff8ff'), width=2)
        cv.create_line(cx - 8, cy - 2, cx + 8, cy - 2, fill=('#3d5166' if locked else '#dff8ff'), width=2)
        cv.create_line(cx - 6, cy + 6, cx + 6, cy + 6, fill=('#3d5166' if locked else '#dff8ff'), width=2)
    elif kind == 'cannon':
        cv.create_rectangle(cx - 12, cy + 4, cx + 12, cy + 14, fill=('#3c4855' if locked else '#6b4a2a'), outline=out)
        cv.create_line(cx - 2, cy + 4, cx + 14, cy - 10, fill=('#3c4855' if locked else '#d9a066'), width=7)
        cv.create_oval(cx + 10, cy - 14, cx + 18, cy - 6, fill=('#3d5166' if locked else '#ffcf7a'), outline=out)
        cv.create_oval(cx - 12, cy - 2, cx - 6, cy + 4, fill=('#3c4855' if locked else '#ffb066'), outline='')
    elif kind == 'minigun':
        for _i in range(3):
            cv.create_line(cx - 12, cy - 4 + _i * 4, cx + 13, cy - 4 + _i * 4, fill=('#3c4855' if locked else '#9be37a'), width=3)
        cv.create_rectangle(cx - 13, cy - 10, cx - 3, cy + 10, fill=('#3c4855' if locked else '#4a6b3a'), outline=out)
        cv.create_oval(cx - 11, cy - 8, cx - 5, cy - 2, fill=('#3d5166' if locked else '#eaffef'), outline='')
    elif kind == 'bunker':
        cv.create_rectangle(cx - 15, cy - 6, cx + 15, cy + 13, fill=('#3c4855' if locked else '#6b7684'), outline=out)
        cv.create_polygon(cx - 17, cy - 6, cx - 10, cy - 15, cx + 10, cy - 15, cx + 17, cy - 6, fill=('#3c4855' if locked else '#8a96a4'), outline=out)
        cv.create_rectangle(cx - 11, cy, cx + 2, cy + 5, fill=('#0b1118' if locked else '#1a2633'), outline=out)
        cv.create_line(cx + 3, cy + 2, cx + 17, cy + 2, fill=('#3c4855' if locked else '#ffd35a'), width=3)
    elif kind == 'minefield':
        cv.create_oval(cx - 10, cy - 6, cx + 10, cy + 12, fill=('#3c4855' if locked else '#4a3a2a'), outline=out)
        for _i in range(8):
            _a = _i * 0.785
            cv.create_line(cx + math.cos(_a) * 9, cy + 3 + math.sin(_a) * 8, cx + math.cos(_a) * 14, cy + 3 + math.sin(_a) * 13, fill=('#3c4855' if locked else '#ff9a5a'), width=2)
        cv.create_oval(cx - 4, cy - 1, cx + 4, cy + 7, fill=('#3d5166' if locked else '#ff6a3c'), outline='')
    elif kind == 'signal':
        cv.create_line(cx - 2, cy + 15, cx - 2, cy - 2, fill=('#3c4855' if locked else '#8fd0ff'), width=3)
        cv.create_oval(cx - 8, cy - 10, cx + 6, cy - 1, fill=('#3c4855' if locked else '#b9e6ff'), outline=out)
        for _r in (7, 12, 17):
            cv.create_arc(cx - _r, cy - 8 - _r, cx + _r, cy - 8 + _r, start=300, extent=120, style='arc', outline=('#3c4855' if locked else '#8fd0ff'), width=2)
    elif kind == 'artillery':
        cv.create_rectangle(cx - 13, cy + 7, cx + 13, cy + 15, fill=('#3c4855' if locked else '#5a3a2a'), outline=out)
        for _i in range(3):
            cv.create_line(cx - 8 + _i * 8, cy + 7, cx - 13 + _i * 8, cy - 12, fill=('#3c4855' if locked else '#ffb066'), width=4, capstyle='round')
            cv.create_polygon(cx - 17 + _i * 8, cy - 17, cx - 10 + _i * 8, cy - 11, cx - 15 + _i * 8, cy - 8, fill=('#3d5166' if locked else '#ffe27a'), outline='')
    elif kind == 'drone':
        cv.create_line(cx - 12, cy - 6, cx - 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx + 12, cy - 6, cx + 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx - 12, cy + 10, cx - 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx + 12, cy + 10, cx + 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_oval(cx - 15, cy - 10, cx - 8, cy - 3, outline=('#3c4855' if locked else '#8fe37a'), width=2)
        cv.create_oval(cx + 8, cy - 10, cx + 15, cy - 3, outline=('#3c4855' if locked else '#8fe37a'), width=2)
        cv.create_oval(cx - 5, cy - 1, cx + 5, cy + 9, fill=('#3c4855' if locked else '#2f6b3a'), outline=out)
    elif kind == 'depot':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 13, cy - 2, cx + 13, cy + 13, fill=('#24374a' if locked else '#8a7648'), outline=out)
        cv.create_polygon(cx - 16, cy - 2, cx, cy - 15, cx + 16, cy - 2, fill=('#3c4855' if locked else '#5f8a5c'), outline=out)
        cv.create_line(cx - 12, cy + 5, cx + 12, cy + 5, fill=out, width=1)
        cv.create_oval(cx - 4, cy - 12, cx + 8, cy, fill=_cg, outline=out)
        cv.create_line(cx + 2, cy - 9, cx + 2, cy - 3, fill=out, width=2)
        cv.create_line(cx - 1, cy - 6, cx + 5, cy - 6, fill=out, width=2)
    elif kind == 'oilfield':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_line(cx - 12, cy + 13, cx - 2, cy - 15, fill=out, width=2)
        cv.create_line(cx + 12, cy + 13, cx + 2, cy - 15, fill=out, width=2)
        cv.create_line(cx - 7, cy + 2, cx + 7, cy + 2, fill=out, width=2)
        cv.create_line(cx - 4, cy - 7, cx + 4, cy - 7, fill=out, width=2)
        cv.create_rectangle(cx - 8, cy - 19, cx + 1, cy - 13, fill=out, outline=out)
        cv.create_oval(cx - 12, cy + 4, cx - 2, cy + 14, fill=('#3d5166' if locked else '#3a4a60'), outline=out)
        cv.create_oval(cx + 5, cy + 2, cx + 13, cy + 10, fill=_cg, outline=out)
    elif kind == 'factory':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 15, cy + 2, cx + 15, cy + 14, fill=('#3c4855' if locked else '#6b7682'), outline=out)
        cv.create_polygon(cx - 15, cy + 2, cx - 15, cy - 8, cx - 5, cy - 1, cx - 5, cy - 9, cx + 5, cy - 2, cx + 5, cy + 2, fill=out, outline=out)
        cv.create_rectangle(cx + 7, cy - 17, cx + 12, cy + 2, fill=out, outline=out)
        cv.create_line(cx + 8, cy - 11, cx + 11, cy - 11, fill=_cg, width=2)
        cv.create_oval(cx - 13, cy + 5, cx - 3, cy + 14, fill=_cg, outline=out)
        cv.create_oval(cx + 6, cy - 20, cx + 12, cy - 14, fill=('#3d5166' if locked else '#c9d6df'), outline='')
    elif kind == 'exchange':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 1, cx + 14, cy + 14, fill=('#3c4855' if locked else '#4a6a48'), outline=out)
        cv.create_polygon(cx - 16, cy + 1, cx - 10, cy - 9, cx + 10, cy - 9, cx + 16, cy + 1, fill=('#3d5166' if locked else '#c9a25a'), outline=out)
        cv.create_line(cx - 11, cy + 7, cx - 2, cy + 7, fill=out, width=2)
        cv.create_line(cx - 2, cy + 4, cx - 2, cy + 10, fill=out, width=2)
        cv.create_line(cx + 2, cy + 8, cx + 11, cy + 8, fill=_cg, width=2)
        cv.create_line(cx + 11, cy + 5, cx + 11, cy + 11, fill=_cg, width=2)
        cv.create_oval(cx - 7, cy - 17, cx + 7, cy - 3, fill=_cg, outline=out)
    elif kind == 'armory':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 3, cx + 14, cy + 14, fill=('#3c4855' if locked else '#6b5b3d'), outline=out)
        cv.create_polygon(cx - 14, cy + 3, cx - 14, cy - 5, cx - 4, cy + 1, cx - 4, cy - 7, cx + 6, cy, cx + 6, cy + 3, fill=out, outline=out)
        cv.create_line(cx - 9, cy + 8, cx + 1, cy + 8, fill=_cg, width=2)
        cv.create_line(cx - 2, cy - 14, cx + 10, cy - 2, fill=('#3d5166' if locked else '#dfe8f2'), width=3)
        cv.create_line(cx - 12, cy - 4, cx - 6, cy - 10, fill=('#3d5166' if locked else '#dfe8f2'), width=3)
        cv.create_oval(cx + 5, cy - 9, cx + 12, cy - 2, fill=_cg, outline=out)
    elif kind == 'treasury':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 3, cx + 14, cy + 14, fill=('#3c4855' if locked else '#8f9aa6'), outline=out)
        cv.create_polygon(cx - 16, cy + 3, cx, cy - 12, cx + 16, cy + 3, fill=('#3d5166' if locked else '#c9a25a'), outline=out)
        for _bx in (-9, -3, 3, 9):
            cv.create_line(cx + _bx, cy + 4, cx + _bx, cy + 13, fill=out, width=2)
        cv.create_oval(cx - 6, cy - 10, cx + 6, cy + 2, fill=_cg, outline=out)
    elif kind == 'trap':
        cv.create_polygon(cx, cy - 18, cx - 15, cy + 10, cx + 15, cy + 10, fill=('#3c4855' if locked else '#8a5a1a'), outline=('#24374a' if locked else '#ffcf4a'), width=2)
        cv.create_line(cx, cy - 9, cx, cy + 2, fill=('#24374a' if locked else '#fff2b8'), width=3)
        cv.create_oval(cx - 2, cy + 4, cx + 2, cy + 8, fill=('#24374a' if locked else '#fff2b8'), outline='')
        for _dx in (-11, -5, 5, 11):
            cv.create_line(cx + _dx, cy + 6, cx + _dx + (2 if _dx > 0 else -2), cy - 3, fill=('#24374a' if locked else '#ffcf4a'), width=2)
    elif kind == 'onegun':
        cv.create_rectangle(cx - 13, cy + 2, cx + 11, cy + 15, fill=('#3c4855' if locked else '#6b7682'), outline=out)
        cv.create_rectangle(cx - 16, cy - 4, cx + 14, cy + 2, fill=('#3c4855' if locked else '#8f9aa6'), outline=out)
        cv.create_line(cx - 2, cy + 5, cx + 13, cy - 12, fill=('#24374a' if locked else '#ff8a5a'), width=6)
        cv.create_oval(cx + 9, cy - 17, cx + 18, cy - 8, fill=('#24374a' if locked else '#ffcf4a'), outline=out)
        cv.create_line(cx - 9, cy + 9, cx + 7, cy + 9, fill=('#24374a' if locked else '#ffcf4a'), width=2)
    else:
        sol(TD_DTYPE.get(kind, 'rifle'), -2 if kind in ('mg', 'mortar') else 0, 3, scale * 1.02)


def td_draw_new_card_art(cv, kind, cx, cy, locked=False, flash=False, col=None, acc=None, scale=1.5):
    meta = TD_NEW_META.get(kind)
    if meta is None:
        return
    k = max(0.55, min(1.30, float(scale) / 1.5))
    if locked:
        pal = ('#445666', '#19242e', '#8a9aa8', '#a9b7c4')
        frame_c = '#3b4c5e'; strip_c = '#2a3846'; num_c = '#93a4b4'
    elif col is not None:
        pal = (col, meta['out'], acc or meta['acc'])
        frame_c = col; strip_c = acc or meta['acc']; num_c = '#fffbe6'
    else:
        pal = None
        frame_c = meta['acc']; strip_c = meta['alt']; num_c = '#fffbe6'
    cv.create_polygon(cx - 20 * k, cy - 27 * k, cx + 20 * k, cy - 27 * k, cx + 24 * k, cy - 19 * k,
                      cx + 24 * k, cy + 20 * k, cx + 18 * k, cy + 27 * k, cx - 18 * k, cy + 27 * k,
                      cx - 24 * k, cy + 20 * k, cx - 24 * k, cy - 19 * k, fill='#0c1621', outline=frame_c, width=2)
    cv.create_rectangle(cx - 17 * k, cy - 25 * k, cx + 17 * k, cy - 21 * k, fill=strip_c, outline='')
    _pr = _td_new_prims(kind, flash, pal, 2)
    td_draw_prim_list(cv, _pr, cx, cy + 3 * k, 0.47 * k)
    if flash:
        cv.create_polygon(cx + 14 * k, cy - 4 * k, cx + 23 * k, cy - 8 * k, cx + 19 * k, cy, cx + 24 * k, cy + 5 * k, cx + 14 * k, cy + 4 * k, fill='#ffe27a', outline='#ff9a3c', width=1)
    cv.create_text(cx, cy + 23 * k, text='%03d' % (int(meta.get('idx', 0)) + 1), fill=num_c, font=('Microsoft YaHei', max(5, int(round(7 * k))), 'bold'))


def td_draw_card_icon(cv, kind, cx, cy, scale=1.5, locked=False, flash=False, simple=False):
    if kind in TD_NEW_META and not simple:
        td_draw_new_card_art(cv, kind, cx, cy, locked, flash, None, None, scale)
        return
    _bcol = '#223243' if locked else ('#42607f' if kind not in TD_NEW_META else TD_NEW_META[kind]['col'])
    cv.create_rectangle(cx - 20, cy - 27, cx + 20, cy + 27, fill=('#0b1118' if locked else '#0f1a25'), outline=_bcol, width=1)
    if kind in TD_ARCH:
        if simple:
            td_draw_mini_fac_icon(cv, kind, cx, cy + 1, locked)
        else:
            _cc = '#4a5a6a' if locked else TD_CAT_COL.get(td_cat_of(kind), '#69a6ff')
            td_draw_base_fac(cv, TD_ARCH[kind], cx, cy + 1, flash, 0.42, (_cc, '#10202c', td_col_mix(_cc, '#ffffff', 0.6)))
        return
    if kind == 'wall':
        col = '#3c4855' if locked else ('#c9d6df' if flash else '#6b5b3d')
        out = '#2a3948' if locked else '#c9b37a'
        cv.create_rectangle(cx - 16, cy - 11, cx + 16, cy + 11, fill=col, outline=out, width=1)
        lc = '#33465a' if locked else '#8a7648'
        cv.create_line(cx - 14, cy - 4, cx + 14, cy - 4, fill=lc, width=2)
        cv.create_line(cx - 14, cy + 4, cx + 14, cy + 4, fill=lc, width=2)
        return
    col = '#3d5166' if locked else ('#fff3c4' if flash else '#69a6ff')
    out = '#24374a' if locked else '#1d4176'

    def sol(tp, ox, oy, sc):
        pts = []
        for px, py in SHAPES.get(tp, SHAPES['rifle']):
            pts.append(cx + ox + px * sc)
            pts.append(cy + oy + py * 0.78 * sc)
        cv.create_polygon(pts, fill=col, outline=out, width=1)

    if kind == 'hospital':
        sol('rifle', -2, 4, scale * 1.0)
        cv.create_text(cx + 11, cy - 15, text='+', fill=('#3f586e' if locked else '#8fe3b4'), font=('Microsoft YaHei', 12, 'bold'))
    elif kind == 'watch':
        sol('sniper', -4, 4, scale * 0.95)
        cv.create_line(cx - 13, cy + 19, cx - 6, cy - 14, fill=('#3f586e' if locked else '#8fd0ff'), width=2)
    elif kind == 'barracks':
        sol('rifle', -9, 6, scale * 0.88)
        sol('smg', 10, 12, scale * 0.84)
    elif kind == 'missile':
        sol('warship', -1, 3, scale * 0.82)
        cv.create_line(cx - 10, cy - 19, cx + 12, cy - 19, fill=('#3f586e' if locked else '#e08aff'), width=3)
    elif kind == 'flamer':
        cv.create_rectangle(cx - 13, cy - 4, cx + 4, cy + 10, fill=('#3c4855' if locked else '#8a4a1e'), outline=out)
        cv.create_line(cx + 4, cy + 2, cx + 16, cy + 2, fill=('#3c4855' if locked else '#ffb066'), width=4)
        cv.create_polygon(cx + 15, cy + 2, cx + 9, cy - 10, cx + 12, cy - 2, cx + 8, cy - 8, cx + 4, cy + 2, fill=('#3d5166' if locked else '#ff7a3c'), outline=out)
    elif kind == 'laser':
        cv.create_polygon(cx - 6, cy + 12, cx - 2, cy - 12, cx + 6, cy - 12, cx + 2, cy + 12, fill=('#3c4855' if locked else '#2a6b8a'), outline=out)
        cv.create_oval(cx - 5, cy - 17, cx + 5, cy - 7, fill=('#3d5166' if locked else '#5fe8ff'), outline=out)
        cv.create_line(cx - 15, cy + 4, cx + 15, cy + 4, fill=('#3d5166' if locked else '#5fe8ff'), width=3)
    elif kind == 'tesla':
        cv.create_rectangle(cx - 7, cy + 4, cx + 7, cy + 15, fill=('#3c4855' if locked else '#5a3f8a'), outline=out)
        cv.create_polygon(cx + 1, cy - 20, cx - 7, cy - 4, cx - 1, cy - 4, cx - 5, cy + 10, cx + 8, cy - 8, cx + 1, cy - 8, cx + 5, cy - 20, fill=('#3d5166' if locked else '#e0d0ff'), outline=out)
        cv.create_oval(cx - 4, cy - 20, cx + 4, cy - 13, fill=('#3d5166' if locked else '#c9b0ff'), outline='')
    elif kind == 'sniper':
        cv.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, outline=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_line(cx - 15, cy, cx + 15, cy, fill=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_line(cx, cy - 15, cx, cy + 15, fill=('#3c4855' if locked else '#ffd35a'), width=2)
        cv.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=('#3d5166' if locked else '#ff6a55'), outline=out)
    elif kind == 'icetower':
        cv.create_polygon(cx, cy - 16, cx + 12, cy - 2, cx + 7, cy + 13, cx - 7, cy + 13, cx - 12, cy - 2, fill=('#3c4855' if locked else '#5fb8d9'), outline=out)
        cv.create_line(cx, cy - 12, cx, cy + 10, fill=('#3d5166' if locked else '#dff8ff'), width=2)
        cv.create_line(cx - 8, cy - 2, cx + 8, cy - 2, fill=('#3d5166' if locked else '#dff8ff'), width=2)
        cv.create_line(cx - 6, cy + 6, cx + 6, cy + 6, fill=('#3d5166' if locked else '#dff8ff'), width=2)
    elif kind == 'cannon':
        cv.create_rectangle(cx - 12, cy + 4, cx + 12, cy + 14, fill=('#3c4855' if locked else '#6b4a2a'), outline=out)
        cv.create_line(cx - 2, cy + 4, cx + 14, cy - 10, fill=('#3c4855' if locked else '#d9a066'), width=7)
        cv.create_oval(cx + 10, cy - 14, cx + 18, cy - 6, fill=('#3d5166' if locked else '#ffcf7a'), outline=out)
        cv.create_oval(cx - 12, cy - 2, cx - 6, cy + 4, fill=('#3c4855' if locked else '#ffb066'), outline='')
    elif kind == 'minigun':
        for _i in range(3):
            cv.create_line(cx - 12, cy - 4 + _i * 4, cx + 13, cy - 4 + _i * 4, fill=('#3c4855' if locked else '#9be37a'), width=3)
        cv.create_rectangle(cx - 13, cy - 10, cx - 3, cy + 10, fill=('#3c4855' if locked else '#4a6b3a'), outline=out)
        cv.create_oval(cx - 11, cy - 8, cx - 5, cy - 2, fill=('#3d5166' if locked else '#eaffef'), outline='')
    elif kind == 'bunker':
        cv.create_rectangle(cx - 15, cy - 6, cx + 15, cy + 13, fill=('#3c4855' if locked else '#6b7684'), outline=out)
        cv.create_polygon(cx - 17, cy - 6, cx - 10, cy - 15, cx + 10, cy - 15, cx + 17, cy - 6, fill=('#3c4855' if locked else '#8a96a4'), outline=out)
        cv.create_rectangle(cx - 11, cy, cx + 2, cy + 5, fill=('#0b1118' if locked else '#1a2633'), outline=out)
        cv.create_line(cx + 3, cy + 2, cx + 17, cy + 2, fill=('#3c4855' if locked else '#ffd35a'), width=3)
    elif kind == 'minefield':
        cv.create_oval(cx - 10, cy - 6, cx + 10, cy + 12, fill=('#3c4855' if locked else '#4a3a2a'), outline=out)
        for _i in range(8):
            _a = _i * 0.785
            cv.create_line(cx + math.cos(_a) * 9, cy + 3 + math.sin(_a) * 8, cx + math.cos(_a) * 14, cy + 3 + math.sin(_a) * 13, fill=('#3c4855' if locked else '#ff9a5a'), width=2)
        cv.create_oval(cx - 4, cy - 1, cx + 4, cy + 7, fill=('#3d5166' if locked else '#ff6a3c'), outline='')
    elif kind == 'signal':
        cv.create_line(cx - 2, cy + 15, cx - 2, cy - 2, fill=('#3c4855' if locked else '#8fd0ff'), width=3)
        cv.create_oval(cx - 8, cy - 10, cx + 6, cy - 1, fill=('#3c4855' if locked else '#b9e6ff'), outline=out)
        for _r in (7, 12, 17):
            cv.create_arc(cx - _r, cy - 8 - _r, cx + _r, cy - 8 + _r, start=300, extent=120, style='arc', outline=('#3c4855' if locked else '#8fd0ff'), width=2)
    elif kind == 'artillery':
        cv.create_rectangle(cx - 13, cy + 7, cx + 13, cy + 15, fill=('#3c4855' if locked else '#5a3a2a'), outline=out)
        for _i in range(3):
            cv.create_line(cx - 8 + _i * 8, cy + 7, cx - 13 + _i * 8, cy - 12, fill=('#3c4855' if locked else '#ffb066'), width=4, capstyle='round')
            cv.create_polygon(cx - 17 + _i * 8, cy - 17, cx - 10 + _i * 8, cy - 11, cx - 15 + _i * 8, cy - 8, fill=('#3d5166' if locked else '#ffe27a'), outline='')
    elif kind == 'drone':
        cv.create_line(cx - 12, cy - 6, cx - 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx + 12, cy - 6, cx + 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx - 12, cy + 10, cx - 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_line(cx + 12, cy + 10, cx + 3, cy + 3, fill=('#3c4855' if locked else '#9be37a'), width=2)
        cv.create_oval(cx - 15, cy - 10, cx - 8, cy - 3, outline=('#3c4855' if locked else '#8fe37a'), width=2)
        cv.create_oval(cx + 8, cy - 10, cx + 15, cy - 3, outline=('#3c4855' if locked else '#8fe37a'), width=2)
        cv.create_oval(cx - 5, cy - 1, cx + 5, cy + 9, fill=('#3c4855' if locked else '#2f6b3a'), outline=out)
    elif kind == 'depot':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 13, cy - 2, cx + 13, cy + 13, fill=('#24374a' if locked else '#8a7648'), outline=out)
        cv.create_polygon(cx - 16, cy - 2, cx, cy - 15, cx + 16, cy - 2, fill=('#3c4855' if locked else '#5f8a5c'), outline=out)
        cv.create_line(cx - 12, cy + 5, cx + 12, cy + 5, fill=out, width=1)
        cv.create_oval(cx - 4, cy - 12, cx + 8, cy, fill=_cg, outline=out)
        cv.create_line(cx + 2, cy - 9, cx + 2, cy - 3, fill=out, width=2)
        cv.create_line(cx - 1, cy - 6, cx + 5, cy - 6, fill=out, width=2)
    elif kind == 'oilfield':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_line(cx - 12, cy + 13, cx - 2, cy - 15, fill=out, width=2)
        cv.create_line(cx + 12, cy + 13, cx + 2, cy - 15, fill=out, width=2)
        cv.create_line(cx - 7, cy + 2, cx + 7, cy + 2, fill=out, width=2)
        cv.create_line(cx - 4, cy - 7, cx + 4, cy - 7, fill=out, width=2)
        cv.create_rectangle(cx - 8, cy - 19, cx + 1, cy - 13, fill=out, outline=out)
        cv.create_oval(cx - 12, cy + 4, cx - 2, cy + 14, fill=('#3d5166' if locked else '#3a4a60'), outline=out)
        cv.create_oval(cx + 5, cy + 2, cx + 13, cy + 10, fill=_cg, outline=out)
    elif kind == 'factory':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 15, cy + 2, cx + 15, cy + 14, fill=('#3c4855' if locked else '#6b7682'), outline=out)
        cv.create_polygon(cx - 15, cy + 2, cx - 15, cy - 8, cx - 5, cy - 1, cx - 5, cy - 9, cx + 5, cy - 2, cx + 5, cy + 2, fill=out, outline=out)
        cv.create_rectangle(cx + 7, cy - 17, cx + 12, cy + 2, fill=out, outline=out)
        cv.create_line(cx + 8, cy - 11, cx + 11, cy - 11, fill=_cg, width=2)
        cv.create_oval(cx - 13, cy + 5, cx - 3, cy + 14, fill=_cg, outline=out)
        cv.create_oval(cx + 6, cy - 20, cx + 12, cy - 14, fill=('#3d5166' if locked else '#c9d6df'), outline='')
    elif kind == 'exchange':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 1, cx + 14, cy + 14, fill=('#3c4855' if locked else '#4a6a48'), outline=out)
        cv.create_polygon(cx - 16, cy + 1, cx - 10, cy - 9, cx + 10, cy - 9, cx + 16, cy + 1, fill=('#3d5166' if locked else '#c9a25a'), outline=out)
        cv.create_line(cx - 11, cy + 7, cx - 2, cy + 7, fill=out, width=2)
        cv.create_line(cx - 2, cy + 4, cx - 2, cy + 10, fill=out, width=2)
        cv.create_line(cx + 2, cy + 8, cx + 11, cy + 8, fill=_cg, width=2)
        cv.create_line(cx + 11, cy + 5, cx + 11, cy + 11, fill=_cg, width=2)
        cv.create_oval(cx - 7, cy - 17, cx + 7, cy - 3, fill=_cg, outline=out)
    elif kind == 'armory':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 3, cx + 14, cy + 14, fill=('#3c4855' if locked else '#6b5b3d'), outline=out)
        cv.create_polygon(cx - 14, cy + 3, cx - 14, cy - 5, cx - 4, cy + 1, cx - 4, cy - 7, cx + 6, cy, cx + 6, cy + 3, fill=out, outline=out)
        cv.create_line(cx - 9, cy + 8, cx + 1, cy + 8, fill=_cg, width=2)
        cv.create_line(cx - 2, cy - 14, cx + 10, cy - 2, fill=('#3d5166' if locked else '#dfe8f2'), width=3)
        cv.create_line(cx - 12, cy - 4, cx - 6, cy - 10, fill=('#3d5166' if locked else '#dfe8f2'), width=3)
        cv.create_oval(cx + 5, cy - 9, cx + 12, cy - 2, fill=_cg, outline=out)
    elif kind == 'treasury':
        _cg = '#3d5166' if locked else '#ffd35a'
        cv.create_rectangle(cx - 14, cy + 3, cx + 14, cy + 14, fill=('#3c4855' if locked else '#8f9aa6'), outline=out)
        cv.create_polygon(cx - 16, cy + 3, cx, cy - 12, cx + 16, cy + 3, fill=('#3d5166' if locked else '#c9a25a'), outline=out)
        for _bx in (-9, -3, 3, 9):
            cv.create_line(cx + _bx, cy + 4, cx + _bx, cy + 13, fill=out, width=2)
        cv.create_oval(cx - 6, cy - 10, cx + 6, cy + 2, fill=_cg, outline=out)
    elif kind == 'trap':
        cv.create_polygon(cx, cy - 18, cx - 15, cy + 10, cx + 15, cy + 10, fill=('#3c4855' if locked else '#8a5a1a'), outline=('#24374a' if locked else '#ffcf4a'), width=2)
        cv.create_line(cx, cy - 9, cx, cy + 2, fill=('#24374a' if locked else '#fff2b8'), width=3)
        cv.create_oval(cx - 2, cy + 4, cx + 2, cy + 8, fill=('#24374a' if locked else '#fff2b8'), outline='')
        for _dx in (-11, -5, 5, 11):
            cv.create_line(cx + _dx, cy + 6, cx + _dx + (2 if _dx > 0 else -2), cy - 3, fill=('#24374a' if locked else '#ffcf4a'), width=2)
    elif kind == 'onegun':
        cv.create_rectangle(cx - 13, cy + 2, cx + 11, cy + 15, fill=('#3c4855' if locked else '#6b7682'), outline=out)
        cv.create_rectangle(cx - 16, cy - 4, cx + 14, cy + 2, fill=('#3c4855' if locked else '#8f9aa6'), outline=out)
        cv.create_line(cx - 2, cy + 5, cx + 13, cy - 12, fill=('#24374a' if locked else '#ff8a5a'), width=6)
        cv.create_oval(cx + 9, cy - 17, cx + 18, cy - 8, fill=('#24374a' if locked else '#ffcf4a'), outline=out)
        cv.create_line(cx - 9, cy + 9, cx + 7, cy + 9, fill=('#24374a' if locked else '#ffcf4a'), width=2)
    else:
        sol(TD_DTYPE.get(kind, 'rifle'), -2 if kind in ('mg', 'mortar') else 0, 3, scale * 1.02)



def td_draw_card_icon_skinned(cv, kind, cx, cy, scale=1.5, locked=False, ensured=False, simple=False):
    wi = -1 if locked else (td_skin_worn_idx_fast(kind) if ensured else td_skin_worn_idx(kind))
    if wi < 0:
        td_draw_card_icon(cv, kind, cx, cy, scale, locked, simple=simple)
        return
    _sx = cx + 10.0 * scale / 1.5
    _sy = cy + 7.0 * scale / 1.5
    _hw = 25.0 * scale / 1.5
    _hh = 28.0 * scale / 1.5
    _skc = TD_SKINS[kind][wi]['col']
    if kind in TD_NEW_META:
        if simple:
            td_draw_mini_fac_icon(cv, kind, cx, cy + 1, False)
        else:
            td_draw_new_card_art(cv, kind, _sx, _sy, False, False, _skc, TD_NEW_META[kind]['acc'], scale)
        return
    cv.create_rectangle(_sx - _hw, _sy - _hh, _sx + _hw, _sy + _hh, fill='#0f1a25', outline=_skc, width=2)
    td_draw_skin_def(cv, kind, _sx, _sy, False, wi, 0.48 * scale / 1.5)


TD_SAVE_NAME = '烽火江山塔防存档.dat'


def td_battle_path():
    return os.path.join(save_dir(), TD_SAVE_NAME)


def td_battle_file():
    p = td_battle_path()
    try:
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            return p
    except Exception:
        pass
    return find_save_file(TD_SAVE_NAME) or p


def td_battle_has():
    try:
        return os.path.getsize(td_battle_file()) > 0
    except Exception:
        return False


def td_battle_info():
    try:
        with open(td_battle_file(), 'rb') as f:
            raw = decrypt_save(f.read())
        if raw is None:
            return None
        pl = json.loads(raw.decode('utf-8'))
        _bm = pl.get('mode', 'main')
        return {'level': max(1, int(pl.get('level', 1))), 'world': td_world_clamp(pl.get('world', 0)), 'wave': max(1, int(pl.get('wave', 1))), 'gold': max(0, int(pl.get('gold', 0))),
                'mode': _bm, 'dungeon': td_dung_clamp(pl.get('dungeon', 0)), 'dstage': td_dung_stage_clamp(pl.get('dstage', pl.get('level', 1)))}
    except Exception:
        return None


def td_save_battle(T):
    if td_is_endless(T):
        return False
    if T.get('screen', 'game') != 'game' or T.get('state') not in ('prep', 'fight'):
        return False
    td_ensure_prog()
    defs = []
    for d in T.get('defs', []):
        if d.get('kind') not in TD_CARDS:
            continue
        defs.append({k: d.get(k, 0) for k in ('id', 'kind', 'col', 'row', 'hp', 'maxhp', 'star', 'invest', 'cd', 'shotn', 'ult_cd', 'ult_buff', 'prod_cd', 'prod_boost', 'prod_ult_cd', 'prod_n', 'shp', 'shp_max', 'sh_t', 'sh_break')})
    sold = []
    for sd in T.get('soldiers', []):
        sold.append({k: sd.get(k, 0) for k in ('src', 'x', 'y', 'row', 'hp', 'maxhp', 'dps', 'cd')})
    _tw = td_world_clamp(T.get('world', G.get('td_world', 0)))
    _bmode = 'dungeon' if td_is_dungeon(T) else 'main'
    _bdg = td_dung_clamp(T.get('dungeon', 0))
    _bst = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
    pl = {'v': 1, 'ver': VER, 'mode': _bmode, 'dungeon': _bdg, 'dstage': _bst,
          'level': int(T.get('level', 1)), 'world': _tw, 'wave': int(T.get('wave', 1)),
          'maxwave': int(T.get('maxwave', 10)), 'gold': int(T.get('gold', 0)), 'base_hp': float(T.get('base_hp', 100)),
          'charge': max(0, min(td_energy_max(), int(T.get('charge', 0)))), 'speed': int(T.get('speed', 1)), 'prep_t': float(T.get('prep_t', 8.0)),
          'cds': {k: float(v) for k, v in (T.get('cds') or {}).items() if k in TD_CARDS},
          'defs': defs, 'soldiers': sold, 'deck': list(T.get('deck') or G.get('td_deck') or TD_CARDS[:TD_DECK_BASE]),
          'carts': [{'row': int(c.get('row', 0)), 'x': float(c.get('x', 72.0)), 'state': c.get('state', 'idle')} for c in T.get('carts', [])],
          'prog': {'td_level': {k: int(td_level(k)) for k in TD_CARDS},
                   'td_deck_lv': int(G.get('td_deck_lv', 0)), 'td_energy_lv': int(G.get('td_energy_lv', 0)), 'td_carts': int(G.get('td_carts', 0)),
                   'td_start_lv': int(G.get('td_start_lv', 0)),
                   'td_shards_by': {k: int(td_shard_get(k)) for k in TD_CARDS},
                   'td_prog': int(G.get('td_prog', 1)),
                   'td_world': _tw,
                   'td_world_prog': [int(x) for x in (G.get('td_world_prog') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_world_rewards': [int(x) for x in (G.get('td_world_rewards') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_world_prog_hard': [int(x) for x in (G.get('td_world_prog_hard') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_world_rewards_hard': [int(x) for x in (G.get('td_world_rewards_hard') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_world_prog_expert': [int(x) for x in (G.get('td_world_prog_expert') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_world_rewards_expert': [int(x) for x in (G.get('td_world_rewards_expert') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_diff': int(G.get('td_diff', 0) or 0),
                   'td_dung_prog': [int(x) for x in (G.get('td_dung_prog') or [0] * len(TD_DUNGEONS))][:len(TD_DUNGEONS)],
                   'td_main_world': int(G.get('td_world', 0) or 0),
                   'td_sfx': int(G.get('td_sfx', 1)), 'td_dmgnum': int(G.get('td_dmgnum', 1)), 'td_lite': int(G.get('td_lite', 0)),
                   'td_expert_medals': [int(x) for x in (G.get('td_expert_medals') or [0] * TD_WORLDS)][:TD_WORLDS],
                   'td_endless_best': int(G.get('td_endless_best', 0) or 0),
                   'td_funds': int(td_funds_get()),
                   'td_skins_by': {k: td_skin_mask(k) for k in TD_CARDS},
                   'td_skin_worn': {k: int((G.get('td_skin_worn') or {}).get(k, 0) or 0) for k in TD_CARDS}}}
    try:
        blob = encrypt_save(json.dumps(pl, ensure_ascii=False).encode('utf-8'))
        _tp = td_battle_path()
        if write_save_blob(_tp, blob):
            return True
        return bool(write_save_blob(os.path.join(os.path.expanduser('~'), TD_SAVE_NAME), blob))
    except Exception:
        return False


def td_load_battle(T):
    T['load_err'] = None
    _cands = []
    for _p in (td_battle_path(), td_battle_path() + '.bak', td_battle_file(), td_battle_file() + '.bak'):
        if _p and _p not in _cands:
            _cands.append(_p)
    _rawblob = None
    raw = None
    _srcp = ''
    for _p in _cands:
        if not os.path.isfile(_p):
            continue
        try:
            with open(_p, 'rb') as f:
                _b = f.read()
            _r = decrypt_save(_b)
            if _r is not None:
                _rawblob = _b
                raw = _r
                _srcp = _p
                break
        except Exception:
            continue
    if _rawblob is None:
        if not td_battle_has():
            T['load_err'] = '未找到塔防存档'
        else:
            T['load_err'] = '存档解密失败（文件损坏或版本不符）'
        return False
    try:
        pl = json.loads(raw.decode('utf-8'))
        pr = pl.get('prog') or {}
        lvmap = pr.get('td_level') or {}
        shmap = pr.get('td_shards_by') or {}
        G['td_unlock_v2'] = 1
        G['td_level'] = {k: max(0, min(TD_MAXSTAR, int(lvmap.get(k, 1 if k in ('trap', 'onegun', 'depot') else 0)))) for k in TD_CARDS}
        G['td_shards_by'] = {k: max(0, int(shmap.get(k, 0))) for k in TD_CARDS}
        G['td_shards'] = sum(G['td_shards_by'].values())
        G['td_prog'] = max(1, min(TD_LEVELS, int(pr.get('td_prog', 1))))
        if isinstance(pr.get('td_world_prog'), list):
            _wpl = pr['td_world_prog']
            _wpm = []
            for _wi in range(TD_WORLDS):
                try:
                    _wv = int(_wpl[_wi] or 0) if _wi < len(_wpl) else 0
                except Exception:
                    _wv = 0
                _wpm.append(max(0, min(TD_WORLD_LEVELS, _wv)))
            G['td_world_prog'] = _wpm
        else:
            _wpm = [0] * TD_WORLDS
            _wpm[0] = max(0, min(TD_WORLD_LEVELS, int(pr.get('td_prog', 1) or 1) - 1))
            G['td_world_prog'] = _wpm
        _wrl = pr.get('td_world_rewards')
        G['td_world_rewards'] = [1 if (isinstance(_wrl, list) and _wi < len(_wrl) and int(_wrl[_wi] or 0)) else 0 for _wi in range(TD_WORLDS)]
        _wple = pr.get('td_world_prog_expert')
        _wpe2 = []
        for _wi in range(TD_WORLDS):
            try:
                _wv = int(_wple[_wi] or 0) if isinstance(_wple, list) and _wi < len(_wple) else 0
            except Exception:
                _wv = 0
            _wpe2.append(max(0, min(td_max_level(2), _wv)))
        G['td_world_prog_expert'] = _wpe2
        _wrle = pr.get('td_world_rewards_expert')
        G['td_world_rewards_expert'] = [1 if (isinstance(_wrle, list) and _wi < len(_wrle) and int(_wrle[_wi] or 0)) else 0 for _wi in range(TD_WORLDS)]
        _medl = pr.get('td_expert_medals')
        G['td_expert_medals'] = [1 if (isinstance(_medl, list) and _wi < len(_medl) and int(_medl[_wi] or 0)) else 0 for _wi in range(TD_WORLDS)]
        G['td_endless_best'] = max(0, int(pr.get('td_endless_best', G.get('td_endless_best', 0)) or 0))
        _wplh = pr.get('td_world_prog_hard')
        _wph = []
        for _wi in range(TD_WORLDS):
            try:
                _wv = int(_wplh[_wi] or 0) if isinstance(_wplh, list) and _wi < len(_wplh) else 0
            except Exception:
                _wv = 0
            _wph.append(max(0, min(TD_WORLD_LEVELS, _wv)))
        G['td_world_prog_hard'] = _wph
        _wrhl = pr.get('td_world_rewards_hard')
        G['td_world_rewards_hard'] = [1 if (isinstance(_wrhl, list) and _wi < len(_wrhl) and int(_wrhl[_wi] or 0)) else 0 for _wi in range(TD_WORLDS)]
        try:
            G['td_diff'] = max(0, min(2, int(pr.get('td_diff', 0) or 0)))
        except Exception:
            G['td_diff'] = 0
        _dpl = pr.get('td_dung_prog')
        G['td_dung_prog'] = [max(0, min(TD_DUNG_STAGES, int(_dpl[_di] or 0))) if isinstance(_dpl, list) and _di < len(_dpl) else 0 for _di in range(len(TD_DUNGEONS))]
        _wld = td_world_clamp(pl.get('world', pr.get('td_world', 0)))
        _bmode = 'dungeon' if pl.get('mode') == 'dungeon' else 'main'
        if _bmode == 'dungeon':
            G['td_world'] = td_world_clamp(pr.get('td_main_world', G.get('td_world', 0)))
        else:
            G['td_world'] = _wld
        G['td_sfx'] = 1 if int(pr.get('td_sfx', 1)) else 0
        G['td_dmgnum'] = 1 if int(pr.get('td_dmgnum', 1)) else 0
        G['td_lite'] = 1 if int(pr.get('td_lite', 0) or 0) else 0
        G['td_funds'] = max(0, int(pr.get('td_funds', 200)))
        G['td_deck_lv'] = max(0, min(TD_DECK_CAP - TD_DECK_BASE, int(pr.get('td_deck_lv', 0) or 0)))
        G['td_energy_lv'] = max(0, min(TD_ENERGY_CAP - TD_ENERGY_BASE, int(pr.get('td_energy_lv', 0) or 0)))
        G['td_carts'] = max(0, min(TD_CART_CAP, int(pr.get('td_carts', 0) or 0)))
        G['td_start_lv'] = max(0, min(len(TD_START_GOLD_TIERS) - 1, int(pr.get('td_start_lv', 0) or 0)))
        _sk2 = pr.get('td_skins_by') if isinstance(pr.get('td_skins_by'), dict) else {}
        _sw2 = pr.get('td_skin_worn') if isinstance(pr.get('td_skin_worn'), dict) else {}
        G['td_skins_by'] = {k: max(0, min(7, int(_sk2.get(k, 0) or 0))) for k in TD_CARDS}
        G['td_skin_worn'] = {k: max(0, min(TD_SKIN_COUNT, int(_sw2.get(k, 0) or 0))) for k in TD_CARDS}
        _sdk = pl.get('deck')
        if isinstance(_sdk, list):
            _dmx2 = td_deck_max()
            _dk2 = []
            for _k in _sdk:
                if _k in TD_CARDS and _k not in _dk2 and len(_dk2) < _dmx2:
                    _dk2.append(_k)
            G['td_deck'] = _dk2 or TD_CARDS[:TD_DECK_BASE]
        td_ensure_prog()
        lvl = max(1, min(td_max_level(), int(pl.get('level', 1))))
        _wld = td_world_clamp(pl.get('world', G.get('td_world', 0)))
        _bmode = 'dungeon' if pl.get('mode') == 'dungeon' else 'main'
        if _bmode == 'dungeon':
            _bdg = td_dung_clamp(pl.get('dungeon', 0))
            _bst = td_dung_stage_clamp(pl.get('dstage', lvl))
            td_reset(T, _bst, _wld, dungeon=_bdg, dstage=_bst, mode='dungeon', auto_start=False)
        else:
            G['td_world'] = _wld
            td_reset(T, lvl, _wld, mode='main', auto_start=False)
        T['deck'] = list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE])
        if isinstance(pl.get('carts'), list):
            _cs = []
            for _c in pl.get('carts', []):
                try:
                    _cs.append({'row': max(0, min(TD_ROWS - 1, int(_c.get('row', 0)))), 'x': float(_c.get('x', 72.0)), 'state': _c.get('state', 'idle')})
                except Exception:
                    pass
            T['carts'] = _cs
        defs = []
        occ = {}
        nid = 0
        old2new = {}
        for it in pl.get('defs', []):
            kind = it.get('kind')
            if kind not in TD_CARDS:
                continue
            try:
                col = int(it.get('col'))
                row = int(it.get('row'))
            except Exception:
                continue
            if not (0 <= col < TD_COLS and 0 <= row < TD_ROWS) or (col, row) in occ:
                continue
            star = max(1, min(TD_MAXSTAR, int(it.get('star', 1))))
            base = TD_DEFS[kind]['hp'] * td_star_mul(star)
            maxhp = max(1.0, float(it.get('maxhp', base)))
            _hpraw = float(it.get('hp', maxhp))
            _shraw = float(it.get('shp', max(0.0, _hpraw - maxhp)) or 0.0)
            hp = max(1.0, min(maxhp, _hpraw))
            _shmax = min(maxhp * TD_DEF_SHIELD_MAXMUL, max(0.0, float(it.get('shp_max', _shraw) or 0.0)))
            _shp = max(0.0, min(_shmax, _shraw))
            x, y = td_cell(col, row)
            nid += 1
            d = {'id': nid, 'kind': kind, 'col': col, 'row': row, 'x': x, 'y': y, 'hp': hp, 'maxhp': maxhp,
                 'shp': _shp, 'shp_max': _shmax, 'sh_t': max(0.0, float(it.get('sh_t', 0.0) or 0.0)), 'sh_break': max(0.0, float(it.get('sh_break', 0.0) or 0.0)),
                 'star': star, 'invest': max(1, int(it.get('invest', TD_DEFS[kind]['cost']))),
                 'cd': float(it.get('cd', 0.0)), 'ult_cd': float(it.get('ult_cd', 0.0)),
                 'shotn': int(it.get('shotn', 0)), 'flash': 0.0, 'invuln': 0.0, 'ult_flash': 0.0, 'ult_buff': float(it.get('ult_buff', 0.0) or 0.0),
                 'prod_cd': float(it.get('prod_cd', 0.8) or 0.8), 'prod_boost': float(it.get('prod_boost', 0.0) or 0.0),
                 'prod_ult_cd': float(it.get('prod_ult_cd', (TD_PROD_SPECIAL.get(kind) or ('', 12.0, 0.0))[1]) or 12.0), 'prod_n': int(it.get('prod_n', 0) or 0)}
            old2new[it.get('id')] = nid
            occ[(col, row)] = nid
            defs.append(d)
        sold = []
        for sd in pl.get('soldiers', []):
            src = old2new.get(sd.get('src'))
            if src is None:
                continue
            sold.append({'src': src, 'x': float(sd.get('x', 0)), 'y': float(sd.get('y', 0)),
                         'row': int(sd.get('row', 0)), 'hp': float(sd.get('hp', 10)),
                         'maxhp': max(1.0, float(sd.get('maxhp', 10))), 'dps': float(sd.get('dps', 8)),
                         'cd': float(sd.get('cd', 0.0))})
        T['defs'] = defs
        T['occ'] = occ
        T['soldiers'] = sold
        T['seq'] = nid + 1
        T['wave'] = max(1, int(pl.get('wave', 1)))
        _mw_def = td_dung_maxwave(T.get('dungeon', 0), T.get('dstage', lvl)) if td_is_dungeon(T) else td_world_maxwave(lvl)
        T['maxwave'] = max(T['wave'], int(pl.get('maxwave', _mw_def)))
        T['gold'] = max(0, int(pl.get('gold', 180)))
        T['base_hp'] = max(1.0, min(100.0, float(pl.get('base_hp', 100))))
        T['charge'] = max(0, min(td_energy_max(), int(pl.get('charge', 0))))
        T['speed'] = 2 if int(pl.get('speed', 1)) == 2 else 1
        T['cds'] = {k: max(0.0, float(v)) for k, v in (pl.get('cds') or {}).items() if k in TD_CARDS}
        T['state'] = 'prep'
        T['prep_t'] = 0.0
        T['enemies'] = []
        T['spawns'] = []
        T['wave_total'] = 0
        T['spawn_t'] = 0.0
        T['projs'] = []
        T['fx'] = []
        T['coins'] = []
        T['ult_queue'] = []
        T['cmd_t'] = 0.0
        T['jam_t'] = 0.0
        T['sel_card'] = None
        T['sel_def'] = 0
        T['chest'] = None
        T['speed_boost_t'] = 0.0
        T['screen'] = 'game'
        T['last'] = time.time()
        td_draw_game(T)
        td_fx(T, 'text', 620, 430, '已读取塔防存档', 1.0)
        try:
            if os.path.abspath(_srcp) != os.path.abspath(td_battle_path()):
                try:
                    if os.path.isfile(td_battle_path()):
                        os.remove(td_battle_path())
                except Exception:
                    pass
            write_save_blob(td_battle_path(), _rawblob)
        except Exception:
            pass
        return True
    except Exception as _ex:
        T['load_err'] = '读档失败：%s' % str(_ex)[:40]
        return False


TD_DECK_COLS = 5
TD_DECK_CW = 216
TD_DECK_CH = 296
TD_DECK_RH = 312


def td_deck_card_cell(i, sc):
    _gap = 14
    _tot = TD_DECK_COLS * TD_DECK_CW + (TD_DECK_COLS - 1) * _gap
    _x = (TD_W - _tot) // 2 + (i % TD_DECK_COLS) * (TD_DECK_CW + _gap)
    _y = 186 + (i // TD_DECK_COLS) * TD_DECK_RH - int(sc)
    return _x, _y


def td_battle_card_rect(i, n):
    _n = max(1, int(n))
    _pitch = min(124.0, 1020.0 / _n)
    _w = min(68.0, max(48.0, _pitch - 2.0))
    _sx = 8.0 + (1020.0 - _pitch * _n) * 0.5
    _x0 = _sx + i * _pitch + (_pitch - _w) * 0.5
    return _x0, 48.0, _x0 + _w, 138.0


def td_draw_battle_progress(cv, T):
    _x0, _x1 = 236.0, 1002.0
    cv.create_rectangle(0, 752, TD_W, TD_H, fill='#0b1219', outline='')
    cv.create_line(0, 752, TD_W, 752, fill='#26384c')
    cv.create_rectangle(_x0, 762, _x1, 774, fill='#152331', outline='#3a5570', width=1)
    _pos, _w, _fr = td_battle_progress(T)
    if _pos > 0.002:
        cv.create_rectangle(_x0 + 1, 764, _x0 + 1 + (_x1 - _x0 - 2) * _pos, 772, fill='#45c777', outline='')
    _end = td_is_endless(T)
    _flags = td_big_waves(T)
    _mw = 5 if _end else max(1, int(T.get('maxwave', 10) or 10))
    _st = T.get('state', 'fight')
    _cur_big = td_is_big_wave(T, _w) and _st != 'win'
    for _fw in _flags:
        _rel = float(_fw) / float(_mw)
        _fx = _x0 + (_x1 - _x0) * _rel
        if _end:
            _active = _cur_big
            _passed = False
        else:
            _active = (_w == _fw) and (_st != 'win')
            _passed = (_w > _fw) or (_st == 'win')
        _fc = '#ff5a4a' if _active else ('#ffd35a' if _passed else '#7f99b0')
        cv.create_polygon(_fx, 755, _fx + 2, 755, _fx + 2, 756, _fx + 14, 759, _fx + 2, 762, _fx + 2, 773, _fx, 773, fill=_fc, outline='#2b1a1a')
    cv.create_text(12, 766, anchor='w', text='战场进度', fill='#9fd6ff', font=('Microsoft YaHei', 9, 'bold'))
    _wt = ('无尽第%d波' % _w) if _end else ('第%d/%d波' % (_w, _mw))
    cv.create_text(88, 766, anchor='w', text=_wt, fill='#ffe2a0', font=('Microsoft YaHei', 9, 'bold'))
    _px = _x0 + (_x1 - _x0) * _pos
    cv.create_oval(_px - 7, 760, _px + 7, 774, fill='#8bd16f', outline='#17301b', width=2)
    cv.create_oval(_px - 4, 764, _px - 1, 768, fill='#251515', outline='')
    cv.create_oval(_px + 1, 764, _px + 4, 768, fill='#251515', outline='')
    if _end:
        _rt = '一大波来袭！' if _cur_big else '每5波一大波 · 1旗'
        _rc = '#ff8a7a' if _cur_big else '#ffd35a'
    elif _cur_big:
        _rt = '一大波 · 第%d波！' % _w
        _rc = '#ff8a7a'
    else:
        _nx = next((q for q in _flags if q > _w), None)
        if _nx is not None and _st != 'win':
            _rt = '下一大波：第%d波' % _nx
        else:
            _rt = '大波旗：' + '·'.join(str(q) for q in _flags)
        _rc = '#ffd35a'
    cv.create_text(1020, 766, anchor='w', text=_rt, fill=_rc, font=('Microsoft YaHei', 8, 'bold'))


def td_draw_game(T):
    cv = T['cv']
    cv.delete('all')
    _lite = td_set_get('lite') > 0
    _wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
    _wdef = TD_WORLD_DEFS[_wd]
    _lw = _wdef['lawn']
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    for r in range(TD_ROWS):
        col = ((_lw[0], _lw[1]) if r % 2 == 0 else (_lw[2], _lw[3]))
        y0 = TD_FY0 + r * TD_LH
        cv.create_rectangle(0, y0, TD_W, y0 + TD_LH, fill=col[0], outline='')
        for c in range(TD_COLS):
            if (r + c) % 2 == 0:
                cv.create_rectangle(TD_GX0 + c * TD_GW, y0, TD_GX0 + (c + 1) * TD_GW, y0 + TD_LH, fill=col[1], outline='')
        cv.create_line(TD_GX0, y0 + TD_LH / 2.0, TD_W, y0 + TD_LH / 2.0, fill='#2f5a40', dash=(10, 8))
    cv.create_rectangle(0, TD_FY0, 100, TD_FY0 + TD_ROWS * TD_LH, fill='#2c3a48', outline='#6f8ba3', width=3)
    cv.create_text(44, 320, text='指\n挥\n部', fill='#ffe2a0', font=('Microsoft YaHei', 18, 'bold'), justify='center')
    cv.create_text(44, 410, text='耐久 %d/100' % int(max(0, T['base_hp'])), fill='#ffb37a', font=('Microsoft YaHei', 9, 'bold'))
    # top bar
    cv.create_rectangle(0, 0, TD_W, 44, fill='#0b1219', outline='')
    if td_prog_need_ensure():
        td_ensure_prog()
    cv.create_text(18, 22, anchor='w', text=td_battle_title(T), fill='#ffe2a0', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_text(255, 22, anchor='w', text='军费 %d' % T['gold'], fill='#f4c64e', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_text(360, 22, anchor='w', text='碎片 %d' % td_shard_total(), fill='#e08aff', font=('Microsoft YaHei', 11, 'bold'))
    _emx = td_energy_max()
    _chg = max(0, min(_emx, int(T.get('charge', 0))))
    cv.create_rectangle(424, 4, 560, 40, fill='#141f2c', outline='#8a6a1f', width=2)
    cv.create_oval(429, 9, 455, 35, fill=('#d99a1f' if _chg > 0 else '#2a3542'), outline=('#fff2b8' if _chg > 0 else '#5b6f86'), width=2)
    cv.create_text(442, 22, text='能', fill=('#fff8e0' if _chg > 0 else '#71808f'), font=('Microsoft YaHei', 12, 'bold'))
    for _ci in range(_emx):
        _cx = 474 + _ci * 19
        if _ci < _chg:
            cv.create_oval(_cx - 7, 15, _cx + 7, 29, fill='#ffd35a', outline='#fff2b8', width=2)
        else:
            cv.create_oval(_cx - 7, 15, _cx + 7, 29, fill='#0d1620', outline='#5b6f86', width=2)
    _st = {'prep': '准备', 'fight': '进攻中', 'win': '胜利', 'lose': '失败'}[T['state']]
    cv.create_text(570, 22, anchor='w', text='状态：' + _st, fill='#cfe4ff', font=('Microsoft YaHei', 11, 'bold'))
    if T.get('cmd_t', 0.0) > 0:
        cv.create_text(700, 22, anchor='w', text='全图指挥 %.1fs' % T['cmd_t'], fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    else:
        _dkd = T.get('deck') or TD_CARDS[:TD_DECK_BASE]
        cv.create_rectangle(700, 6, 858, 38, fill='#182a3c', outline='#3a5270')
        cv.create_text(779, 22, text='卡组 %d/%d' % (len(_dkd), td_deck_max()), fill='#9fc3f0', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(880, 6, 1020, 38, fill=('#3f8f78' if T['state'] == 'prep' else '#243447'), outline='#6fb39f')
    cv.create_text(950, 22, text=('开始第%d波' % T['wave']) if T['state'] == 'prep' else '战斗中', fill='#eafff6', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(1030, 6, 1100, 38, fill='#243447', outline='#5b6f86')
    cv.create_text(1065, 22, text=('速度×%d' % T['speed']), fill='#dfe8f2', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(1110, 6, 1230, 38, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1170, 22, text='返回主界面', fill='#ffd6cf', font=('Microsoft YaHei', 10, 'bold'))
    # 小推车 (lawnmower-style lane defense)
    for c in T.get('carts', []):
        if c.get('state') == 'done':
            continue
        _cx = max(86.0, c['x']) if c.get('state') == 'idle' else c['x']
        _cy = TD_FY0 + c['row'] * TD_LH + TD_LH / 2.0 + 24
        if c.get('state') == 'run':
            for _k in range(3):
                _tx = _cx - 18 - _k * 13
                cv.create_line(_tx, _cy - 7, _tx - 15, _cy - 7, fill=('#ffb066' if _k == 0 else '#8a5a3a'), width=3, capstyle='round')
        cv.create_rectangle(_cx - 18, _cy - 15, _cx + 13, _cy + 4, fill='#b9442c', outline='#ffd6a0', width=2)
        cv.create_rectangle(_cx - 22, _cy - 19, _cx - 8, _cy - 11, fill='#e0713e', outline='#ffe2a0')
        cv.create_rectangle(_cx + 12, _cy - 11, _cx + 22, _cy + 2, fill='#9aa6b2', outline='#3a4a5a')
        cv.create_line(_cx + 20, _cy - 7, _cx + 20, _cy + 2, fill='#dfe8f2', width=2)
        for _wx in (-10, 7):
            cv.create_oval(_cx + _wx - 6, _cy + 2, _cx + _wx + 6, _cy + 14, fill='#1a222c', outline='#9aa6b2', width=2)
            cv.create_oval(_cx + _wx - 2, _cy + 6, _cx + _wx + 2, _cy + 10, fill='#c9d6df', outline='')
        cv.create_text(_cx - 3, _cy - 6, text='车', fill='#fff2c8', font=('Microsoft YaHei', 7, 'bold'))
        if c.get('state') == 'idle':
            cv.create_rectangle(_cx - 16, _cy - 36, _cx + 16, _cy - 23, fill='#2a2018', outline='#ffd35a')
            cv.create_text(_cx, _cy - 29, text='待命', fill='#ffe27a', font=('Microsoft YaHei', 7, 'bold'))
    # occupied/hover grid & defenses
    for d in T['defs']:
        D = TD_DEFS[d['kind']]
        x, y = d['x'], d['y']
        _wi = td_skin_worn_idx_fast(d['kind'])
        td_draw_skin_def(cv, d['kind'], x, y, d['flash'] > 0, (_wi if _wi >= 0 else None), 1.0, 2)
        _skc = TD_SKINS[d['kind']][_wi]['col'] if _wi >= 0 else '#9fc3f0'
        cv.create_text(x, y + 40, text=D['name'], fill=_skc, font=('Microsoft YaHei', 7))
        _dmh = max(1.0, float(d['maxhp']))
        _dhp = max(0.0, float(d['hp']))
        _dhf = max(0.0, min(1.0, _dhp / _dmh))
        _dshp = max(0.0, float(d.get('shp', 0.0) or 0.0))
        _dshm = max(_dshp, float(d.get('shp_max', 0.0) or 0.0))
        _dshf = max(0.0, min(1.0, _dshp / max(1.0, _dshm))) if _dshm > 0.0 else 0.0
        _dhc = '#6fd67a' if _dhf > 0.5 else ('#ffe27a' if _dhf > 0.25 else '#ff6a55')
        if (not _lite) or _dhf < 0.999:
            cv.create_rectangle(x - 26, y - 36, x + 26, y - 31, fill='#14202a', outline='#0b1118', tags=('fac_hp',))
            cv.create_rectangle(x - 26, y - 36, x - 26 + 52 * _dhf, y - 31, fill=_dhc, outline='', tags=('fac_hp',))
        if _dshm > 0.5 and ((not _lite) or _dshp > 0.5):
            cv.create_rectangle(x - 26, y - 43, x + 26, y - 39, fill='#0b1a22', outline='#1c4654', tags=('fac_shield',))
            if _dshp > 0.5:
                cv.create_rectangle(x - 26, y - 43, x - 26 + 52 * _dshf, y - 39, fill='#5fe8ff', outline='', tags=('fac_shield',))
                if not _lite:
                    cv.create_oval(x - 36, y - 36, x + 36, y + 36, outline='#5fe8ff', width=2, dash=(5, 3), tags=('fac_shield_ring',))
        if d.get('sh_break', 0.0) > 0 and not _lite:
            cv.create_text(x, y - 52, text='破盾！', fill='#8ff2ff', font=('Microsoft YaHei', 8, 'bold'))
        cv.create_text(x, y + 52, text='★' * max(1, d['star']), fill='#ffd35a', font=('Microsoft YaHei', 9, 'bold'))
        if d['kind'] in TD_PRODUCERS:
            _so = td_skin_eff_fast(d['kind'])
            _pp = td_prod_amount(T, d, True, _so)
            _piv = td_prod_interval(T, d, _so)
            _ptxt = ('增产 %d军费/%.1fs' % (_pp, _piv)) if d.get('prod_boost', 0.0) > 0 else ('+%d军费/%.1fs' % (_pp, _piv))
            cv.create_text(x, y + 66, text=_ptxt, fill=('#fff2a8' if d.get('prod_boost', 0.0) > 0 else '#ffd35a'), font=('Microsoft YaHei', 7, 'bold'))
        if d.get('ult_flash', 0.0) > 0:
            rr = 34 + 16 * min(1.0, d['ult_flash'])
            cv.create_oval(x - rr, y - rr, x + rr, y + rr, outline='#ffd35a', width=3)
            cv.create_text(x, y - 52, text='大招！', fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
        if d.get('ult_buff', 0.0) > 0:
            cv.create_text(x, y + 64, text='强化 %.1fs' % d['ult_buff'], fill='#ffe27a', font=('Microsoft YaHei', 7, 'bold'))
        if d.get('invuln', 0.0) > 0:
            cv.create_rectangle(x - 40, y - 28, x + 40, y + 28, outline='#8fe3ff', width=2)
        if T.get('sel_def') == d['id']:
            cv.create_rectangle(x - 42, y - 38, x + 42, y + 46, outline='#ffe282', width=2, dash=(4, 3))
        if T.get('drag_energy') and T.get('drag_xy') and math.hypot(T['drag_xy'][0] - x, T['drag_xy'][1] - y) <= 44:
            cv.create_oval(x - 44, y - 44, x + 44, y + 44, outline='#ffe27a', width=3, dash=(6, 4))
    # soldiers
    for sd in T['soldiers']:
        td_draw_soldier(cv, sd['x'], sd['y'], 'rifle', 'P', 1.7, 1, False)
        cv.create_line(sd['x'] - 8, sd['y'] - 12, sd['x'] + 8, sd['y'] - 12, fill='#0b0f12', width=2)
        cv.create_line(sd['x'] - 8, sd['y'] - 12, sd['x'] - 8 + 16 * max(0.0, sd['hp'] / sd['maxhp']), sd['y'] - 12, fill='#5fe07a', width=2)
    # enemies
    for e in T['enemies']:
        E = TD_ENEMIES[e['tp']]
        _is_sp = E.get('special') is not None
        yy = e['y'] + math.sin(e['bob']) * 2.2
        sc = float(E.get('scale', 3.6 if e['tp'] == 'boss' else 2.1))
        _shp_max = float(e.get('shp_max', 0.0) or 0.0)
        _shp_now = max(0.0, float(e.get('shp', 0.0) or 0.0))
        if E.get('aura') and not _lite:
            _ar = 26.0 + math.sin(T.get('t', 0.0) * 4.0 + e.get('bob', 0.0)) * 3.0
            cv.create_oval(e['x'] - _ar, yy - _ar, e['x'] + _ar, yy + _ar, outline='#ffd27a', width=2, dash=(4, 3))
        if _is_sp and not _lite:
            cv.create_oval(e['x'] - 32, yy - 32, e['x'] + 32, yy + 32, outline='#c9a2ff', width=2, dash=(2, 4))
        if _shp_now > 0.5 and not _lite:
            _sr = 18 + sc * 5.2
            cv.create_oval(e['x'] - _sr, yy - _sr, e['x'] + _sr, yy + _sr, outline='#5fe8ff', width=2, dash=(5, 3))
        if e.get('carry'):
            _gr = (27 if e['tp'] != 'boss' else 42) + math.sin(T.get('t', 0.0) * 6.0 + e.get('bob', 0.0)) * 3.0
            if not _lite:
                cv.create_oval(e['x'] - _gr, yy - _gr, e['x'] + _gr, yy + _gr, fill='', outline='#ffd35a', width=3)
                cv.create_oval(e['x'] - _gr + 6, yy - _gr + 6, e['x'] + _gr - 6, yy + _gr - 6, fill='', outline='#fff2b8', width=1)
            _gbx = (e['x'] + 10) if not _lite else (e['x'] + 12)
            _gby = (yy - _gr + 2) if not _lite else (yy - 34)
            cv.create_oval(_gbx, _gby, _gbx + 18, _gby + 18, fill='#d99a1f', outline='#fff2b8', width=2)
            cv.create_text(_gbx + 9, _gby + 9, text='能', fill='#fff8e0', font=('Microsoft YaHei', 8, 'bold'))
        if E.get('heal'):
            if not _lite:
                cv.create_oval(e['x'] - 25, yy - 25, e['x'] + 25, yy + 25, outline=('#6fe0a0' if e.get('heal_t', 0.0) <= 0 else '#c8ffd8'), width=2, dash=(4, 3))
            cv.create_line(e['x'] - 5, yy - 33, e['x'] + 5, yy - 33, fill='#6fe0a0', width=3)
            cv.create_line(e['x'], yy - 38, e['x'], yy - 28, fill='#6fe0a0', width=3)
        if e.get('heal_t', 0.0) > 0:
            cv.create_text(e['x'], yy - 46, text='+', fill='#8fe3a0', font=('Microsoft YaHei', 13, 'bold'))
        if E.get('boom'):
            _bl = '#ff5a3a' if int(T.get('t', 0.0) * 12) % 2 == 0 else '#ffe27a'
            cv.create_oval(e['x'] - 5, yy + 10, e['x'] + 5, yy + 20, fill=_bl, outline='#7a2a12')
        if e.get('fire_t', 0.0) > 0:
            cv.create_line(e['x'] - 18, yy - 4, e['x'] - 40, yy - 4, fill='#fff2b8', width=3, capstyle='round')
            cv.create_line(e['x'] - 16, yy - 9, e['x'] - 32, yy - 9, fill='#ffb24c', width=2, capstyle='round')
            cv.create_oval(e['x'] - 46, yy - 9, e['x'] - 38, yy - 1, fill='#ffd35a', outline='#ff6a24')
        td_draw_soldier(cv, e['x'], yy, td_et_of(e['tp']), 'E', sc, -1, e.get('hit', 0.0) > 0, tint=E.get('col'))
        rr = 32 if e['tp'] == 'boss' else (22 if _is_sp else 16)
        _hpf = max(0.0, min(1.0, e['hp'] / max(1.0, e['maxhp'])))
        cv.create_line(e['x'] - rr, yy - rr - 6, e['x'] + rr, yy - rr - 6, fill='#0b0f12', width=5)
        cv.create_line(e['x'] - rr, yy - rr - 6, e['x'] - rr + 2 * rr * _hpf, yy - rr - 6, fill=('#ff6a55' if _hpf > 0.35 else '#ffd35a'), width=3)
        if _shp_max > 0.0:
            _sf = max(0.0, min(1.0, _shp_now / _shp_max))
            cv.create_line(e['x'] - rr, yy - rr - 13, e['x'] + rr, yy - rr - 13, fill='#0b1a22', width=5)
            if _sf > 0.0:
                cv.create_line(e['x'] - rr, yy - rr - 13, e['x'] - rr + 2 * rr * _sf, yy - rr - 13, fill='#5fe8ff', width=3)
            if e.get('sh_break', 0.0) > 0:
                cv.create_text(e['x'], yy - rr - 27, text='破盾！', fill='#8ff2ff', font=('Microsoft YaHei', 8, 'bold'))
        _tr = int(e.get('tier', 1))
        if _tr > 1 or e['tp'] == 'boss':
            cv.create_text(e['x'] + rr, yy - rr - 23, text='%d阶' % _tr, fill=td_tier_col(_tr), font=('Microsoft YaHei', 8, 'bold'))
        if _is_sp:
            cv.create_text(e['x'], yy + rr + 10, text='特殊', fill='#e0c8ff', font=('Microsoft YaHei', 8, 'bold'))
    # shots & fx
    for p in T['projs']:
        pr = min(1.0, max(0.0, p['t'] / max(0.01, p['dur'])))
        _x0, _y0, _x1, _y1 = p['x0'], p['y0'], p['x1'], p['y1']
        _arc = float(p.get('arc', 0.0) or 0.0)

        def _pt(q, _x0=_x0, _y0=_y0, _x1=_x1, _y1=_y1, _arc=_arc):
            q = max(0.0, min(1.0, q))
            return _x0 + (_x1 - _x0) * q, _y0 + (_y1 - _y0) * q - math.sin(q * math.pi) * _arc

        _px, _py = _pt(pr)
        _src0 = p.get('src') or p.get('kind') or ''
        _tvl = td_skin_trail(_src0) if _src0 in TD_CARDS else None
        _td0, _tm0, _tl0 = _tvl if _tvl else ('', '', '')
        _src = td_arch(_src0) if _src0 in TD_ARCH else _src0
        if p.get('missile') or _src == 'missile':
            _qx, _qy = _pt(max(0.0, pr - 0.26))
            _dx, _dy = _px - _qx, _py - _qy
            _dd = max(1.0, math.hypot(_dx, _dy))
            _ux, _uy = _dx / _dd, _dy / _dd
            _tl = 46.0 + 80.0 * pr
            for _k, _sk in ((0.45, 11), (0.72, 9), (0.98, 6)):
                _sx, _sy = _px - _ux * _tl * _k, _py - _uy * _tl * _k
                cv.create_oval(_sx - _sk, _sy - _sk, _sx + _sk, _sy + _sk, fill='#b8bec6', outline='', stipple='gray50')
            cv.create_line(_px - _ux * _tl * 0.85, _py - _uy * _tl * 0.85, _px, _py, fill=(_td0 or '#5d6570'), width=9, capstyle='round')
            cv.create_line(_px - _ux * _tl * 0.8, _py - _uy * _tl * 0.8, _px, _py, fill=(_tm0 or '#ff8a3c'), width=6, capstyle='round')
            cv.create_line(_px - _ux * _tl * 0.55, _py - _uy * _tl * 0.55, _px, _py, fill=(_tl0 or '#ffe9b0'), width=3, capstyle='round')
            cv.create_oval(_px - 6, _py - 6, _px + 6, _py + 6, fill='#ffd26a', outline=(_tm0 or '#ff6a24'), width=2)
            _nx, _ny = -_uy, _ux
            cv.create_polygon(_px + _ux * 12, _py + _uy * 12, _px - _nx * 5 - _ux * 2, _py - _ny * 5 - _uy * 2, _px + _nx * 5 - _ux * 2, _py + _ny * 5 - _uy * 2, fill='#f2f7ff', outline='#55606c', width=1)
            cv.create_line(_px + _ux * 12, _py + _uy * 12, _px + _ux * 5, _py + _uy * 5, fill='#ff5a4a', width=3)
        elif _src == 'artillery':
            _qx, _qy = _pt(max(0.0, pr - 0.30))
            _dx, _dy = _px - _qx, _py - _qy
            _dd = max(1.0, math.hypot(_dx, _dy))
            _ux, _uy = _dx / _dd, _dy / _dd
            _tl = 22.0 + 34.0 * pr
            cv.create_line(_px - _ux * _tl, _py - _uy * _tl, _px, _py, fill=(_td0 or '#7a3a12'), width=6, capstyle='round')
            cv.create_line(_px - _ux * _tl * 0.9, _py - _uy * _tl * 0.9, _px, _py, fill=(_tm0 or '#ffb24c'), width=3, capstyle='round')
            cv.create_line(_px - _ux * _tl * 0.6, _py - _uy * _tl * 0.6, _px, _py, fill=(_tl0 or '#fff6d8'), width=1, capstyle='round')
            for _k in range(2):
                _sx, _sy = _px - _ux * _tl * (0.75 + 0.25 * _k), _py - _uy * _tl * (0.75 + 0.25 * _k)
                cv.create_oval(_sx - 4, _sy - 4, _sx + 4, _sy + 4, fill='#9aa3ad', outline='', stipple='gray50')
            cv.create_oval(_px - 4, _py - 4, _px + 4, _py + 4, fill='#55606c', outline=(_tm0 or '#ffb066'), width=2)
            cv.create_polygon(_px + _ux * 10, _py + _uy * 10, _px - _uy * 4, _py + _ux * 4, _px + _uy * 4, _py - _ux * 4, fill='#ff6a4a', outline='#7a2a12', width=1)
        elif _src == 'flamer':
            _qx, _qy = _pt(max(0.0, pr - 0.45))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#c93a12'), width=12, capstyle='round', smooth=True)
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ff6a24'), width=8, capstyle='round', smooth=True)
            cv.create_line(_qx, _qy, _px, _py, fill=(_tl0 or '#ffb24c'), width=4, capstyle='round', smooth=True)
            cv.create_line(_qx, _qy, _px, _py, fill='#fff2c0', width=1, capstyle='round', smooth=True)
            for _k in range(3):
                _fx = _px - (_px - _qx) * 0.22 * _k + math.sin(p['t'] * 26 + _k * 2.1) * 5
                _fy = _py + math.cos(p['t'] * 21 + _k * 1.7) * 5
                cv.create_oval(_fx - 2, _fy - 2, _fx + 2, _fy + 2, fill='#ffd26a', outline='')
        elif _src == 'laser':
            for _w, _c in ((12, _td0 or '#125a7a'), (8, _tm0 or '#2ab8e8'), (4, _tl0 or '#8ff2ff'), (1, '#ffffff')):
                cv.create_line(_x0, _y0, _px, _py, fill=_c, width=_w, capstyle='round')
            cv.create_oval(_px - 6, _py - 6, _px + 6, _py + 6, fill='#eaffff', outline=(_tm0 or '#5fe8ff'), width=2)
            cv.create_line(_px - 9, _py, _px + 9, _py, fill='#eaffff', width=2)
            cv.create_line(_px, _py - 9, _px, _py + 9, fill='#eaffff', width=2)
        elif _src == 'tesla':
            _dx, _dy = _px - _x0, _py - _y0
            _dd = max(1.0, math.hypot(_dx, _dy))
            _nx, _ny = -_dy / _dd, _dx / _dd
            _sd = p.get('seed', (_x0 + _y0) * 0.07) + p['t'] * 22.0
            _pts = [_x0, _y0]
            for _k in range(1, 6):
                _tt = _k / 6.0
                _off = math.sin(_sd + _k * 2.3) * min(10.0, _dd * 0.09)
                _pts += [_x0 + _dx * _tt + _nx * _off, _y0 + _dy * _tt + _ny * _off]
            _pts += [_px, _py]
            cv.create_line(*_pts, fill=(_td0 or '#6b3fd0'), width=6, capstyle='round', joinstyle='round')
            cv.create_line(*_pts, fill=(_tm0 or '#c9b0ff'), width=3, capstyle='round', joinstyle='round')
            cv.create_line(*_pts, fill='#ffffff', width=1, capstyle='round', joinstyle='round')
            cv.create_oval(_px - 5, _py - 5, _px + 5, _py + 5, fill='#ffffff', outline=(_tm0 or '#c9b0ff'), width=2)
        elif _src == 'sniper':
            _qx, _qy = _pt(max(0.0, pr - 0.55))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#ff9a2e'), width=5, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ffd35a'), width=3, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tl0 or '#fffbe0'), width=1, capstyle='round')
            cv.create_oval(_px - 4, _py - 4, _px + 4, _py + 4, fill='#fffbe0', outline=(_tm0 or '#ffd35a'), width=2)
        elif _src == 'icetower':
            _qx, _qy = _pt(max(0.0, pr - 0.32))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#2a8fb0'), width=6, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#7fe6ff'), width=3, capstyle='round')
            cv.create_polygon(_px, _py - 8, _px + 5, _py, _px, _py + 8, _px - 5, _py, fill='#dff8ff', outline=(_tm0 or '#5fe0ff'), width=2)
            cv.create_line(_px - 9, _py - 5, _px - 4, _py - 5, fill='#bff0ff', width=1)
            cv.create_line(_px + 4, _py + 5, _px + 9, _py + 5, fill='#bff0ff', width=1)
        elif _src == 'minigun':
            _qx, _qy = _pt(max(0.0, pr - 0.26))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#4c8a30'), width=5, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#9be37a'), width=3, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill='#f6ffd8', width=1, capstyle='round')
            cv.create_oval(_px - 2, _py - 2, _px + 2, _py + 2, fill='#fffbe0', outline='')
        elif _src == 'bunker':
            _qx, _qy = _pt(max(0.0, pr - 0.24))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#4a5a6a'), width=6, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#dfe8f2'), width=3, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill='#ffffff', width=1, capstyle='round')
            cv.create_oval(_px - 2, _py - 2, _px + 2, _py + 2, fill='#ffffff', outline='')
        elif _src == 'minefield':
            if _arc > 0.01:
                _qx, _qy = _pt(max(0.0, pr - 0.2))
                cv.create_line(_qx, _qy, _px, _py, fill='#6b5a4a', width=5, capstyle='round')
                cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ff9a5a'), width=2, capstyle='round')
            cv.create_oval(_px - 7, _py - 7, _px + 7, _py + 7, fill='#3a2a1e', outline=(_tm0 or '#ff9a5a'), width=2)
            _blink = '#ff4a3a' if int(p['t'] * 28) % 2 == 0 else '#ffe27a'
            cv.create_oval(_px - 3, _py - 3, _px + 3, _py + 3, fill=_blink, outline='')
            cv.create_line(_px + 4, _py - 6, _px + 9, _py - 11, fill='#ffcf7a', width=1)
        elif _src == 'drone':
            _qx, _qy = _pt(max(0.0, pr - 0.4))
            cv.create_line(_qx, _qy, _px, _py, fill='#2f6b3a', width=3, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#9be37a'), width=1, capstyle='round')
            cv.create_oval(_px - 7, _py - 4, _px + 7, _py + 5, fill=('#163a26' if not _td0 else _td0), outline=(_tm0 or '#8fe37a'), width=2)
            _ang = p['t'] * 46.0
            for _sg in (-1, 1):
                _rx = _px + _sg * 11
                _ry = _py - 7 + math.sin(_ang + _sg) * 3
                cv.create_line(_px + _sg * 6, _py - 3, _rx, _ry, fill='#bfe4ff', width=2)
                cv.create_line(_rx - 5, _ry, _rx + 5, _ry, fill='#eaffef', width=2)
            cv.create_oval(_px - 2, _py + 5, _px + 2, _py + 9, fill='#ffd35a', outline=(_td0 or '#b07a1a'))
        elif _src == 'cannon':
            _qx, _qy = _pt(max(0.0, pr - 0.17))
            _sx, _sy = _pt(max(0.0, pr - 0.32))
            cv.create_oval(_sx - 5, _sy - 5, _sx + 5, _sy + 5, fill='#8f98a2', outline='', stipple='gray50')
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#3a3f46'), width=8, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ffb24c'), width=4, capstyle='round')
            cv.create_oval(_px - 7, _py - 7, _px + 7, _py + 7, fill='#1f262e', outline=(_tm0 or '#ffcf7a'), width=2)
            cv.create_oval(_px - 3, _py - 3, _px + 1, _py + 1, fill='#9aa6b2', outline='')
        elif _src == 'mortar' or _arc > 0.01:
            _qx, _qy = _pt(max(0.0, pr - 0.24))
            _sx, _sy = _pt(max(0.0, pr - 0.40))
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#c9d6df'), width=2, capstyle='round')
            cv.create_line(_sx, _sy, _qx, _qy, fill=(_td0 or '#8a949e'), width=1, capstyle='round')
            cv.create_oval(_sx - 3, _sy - 3, _sx + 3, _sy + 3, fill=(_tl0 or '#c9d6df'), outline='')
            cv.create_polygon(_px, _py - 6, _px + 5, _py + 4, _px - 5, _py + 4, fill='#3a4a5c', outline=(_tm0 or '#9fd0ff'), width=1)
        elif _src == 'barracks':
            _qx, _qy = _pt(max(0.0, pr - 0.55))
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ff8a3c'), width=2, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill='#fff2c8', width=1, capstyle='round')
            cv.create_oval(_px - 2, _py - 2, _px + 2, _py + 2, fill='#ffe27a', outline='')
        else:
            _qx, _qy = _pt(max(0.0, pr - 0.16))
            cv.create_line(_qx, _qy, _px, _py, fill=(_td0 or '#a8781e'), width=4, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tm0 or '#ffd35a'), width=2, capstyle='round')
            cv.create_line(_qx, _qy, _px, _py, fill=(_tl0 or '#fffbe0'), width=1, capstyle='round')
            cv.create_oval(_px - 2, _py - 2, _px + 2, _py + 2, fill='#ffe9a0', outline=(_td0 or '#b07a1a'))
        if _src0 in TD_NEW_META:
            _dxs = _x1 - _x0
            _dys = _y1 - _y0
            td_draw_new_shot(cv, _src0, _px, _py, _dxs, _dys, 1.0)
            _nqx, _nqy = _pt(max(0.0, pr - 0.28))
            td_draw_new_trail(cv, _src0, _nqx, _nqy, _px, _py, 1.0)
    for gp in T.get('eprojs', []):
        _gq = min(1.0, max(0.0, gp.get('t', 0.0) / max(0.01, gp.get('dur', 0.8))))
        _gx = gp['x0'] + (gp['x1'] - gp['x0']) * _gq
        _gy = gp['y0'] + (gp['y1'] - gp['y0']) * _gq - math.sin(_gq * math.pi) * float(gp.get('arc', 72.0))
        _gp_r = float(gp.get('r', 54.0))
        cv.create_oval(gp['x1'] - _gp_r * 0.55, gp['y1'] - _gp_r * 0.55, gp['x1'] + _gp_r * 0.55, gp['y1'] + _gp_r * 0.55, outline='#ff8a4c', width=1, dash=(4, 3))
        cv.create_oval(_gx - 6, _gy - 6, _gx + 6, _gy + 6, fill='#3a3a2a', outline='#ffb066', width=2)
        cv.create_line(_gx + 4, _gy - 5, _gx + 9, _gy - 9, fill='#ffe27a', width=2)
        cv.create_oval(_gx + 8, _gy - 11, _gx + 12, _gy - 7, fill='#ff5a3a', outline='')
    for b in T.get('ebullets', []):
        cv.create_line(b['x'] + 24, b['y'], b['x'], b['y'], fill='#ff9a5a', width=3, capstyle='round')
        cv.create_line(b['x'] + 14, b['y'], b['x'], b['y'], fill='#fff2b8', width=1, capstyle='round')
        cv.create_oval(b['x'] - 4, b['y'] - 4, b['x'] + 4, b['y'] + 4, fill='#ff5a4a', outline='#ffe2a0', width=1)
    for f in T['fx']:
        k = min(1.0, f['t'] / max(0.05, f['dur']))
        if f['kind'] == 'dmg':
            if td_set_get('dmgnum'):
                cv.create_text(f['x'], f['y'] - 24 * k, text=f.get('txt', ''), fill=f.get('col', '#ffffff'), font=('Microsoft YaHei', 13 if f.get('val', 0) >= 60 else 10, 'bold'))
        elif f['kind'] == 'text':
            cv.create_text(f['x'], f['y'] - 18 * k, text=f.get('txt', ''), fill=f.get('col', '#ffe9b0'), font=('Microsoft YaHei', 12, 'bold'))
        elif f['kind'] == 'ring':
            rr = 10 + f['r'] * k
            cv.create_oval(f['x'] - rr, f['y'] - rr, f['x'] + rr, f['y'] + rr, outline='#ffe08a', width=2)
        elif f['kind'] == 'boom':
            rr = f['r'] * (0.4 + 0.7 * k)
            cv.create_oval(f['x'] - rr, f['y'] - rr, f['x'] + rr, f['y'] + rr, fill=('#ffd26a' if k < 0.4 else '#e0702c'), outline='', stipple='gray50')
    for c in T.get('coins', []):
        if c.get('fly'):
            continue
        _ph = c.get('ph', 0.0)
        _ct = c.get('t', 0.0)
        bob = math.sin(_ct * 5.0 + _ph) * 4.0
        wob = math.sin(_ct * 3.1 + _ph * 2.0) * 4.0
        cx = c['x'] + wob
        cy = c['y'] + bob
        a = 1.0 if _ct < c.get('life', 14.0) - 3.0 else 0.45 + 0.55 * abs(math.sin(_ct * 9.0))
        cv.create_oval(cx - 20, cy - 20, cx + 20, cy + 20, outline='#8a6a1f', width=2, dash=(3, 3))
        cv.create_oval(cx - 15, cy - 15, cx + 15, cy + 15, fill=('#d99a1f' if a > 0.6 else '#7a5a20'), outline='#ffe9a0', width=2)
        cv.create_oval(cx - 11, cy - 11, cx + 11, cy + 11, fill='#ffd35a', outline='#fff2b8')
        cv.create_text(cx, cy, text='能', fill='#6b3d00', font=('Microsoft YaHei', 11, 'bold'))
    # top card bar (PVZ-style seed packets with recharge cooldown)
    cv.create_rectangle(0, 44, TD_W, 140, fill='#0b1219', outline='#26384c')
    _bdeck = T.get('deck') or TD_CARDS
    _bn = len(_bdeck)
    for i, kind in enumerate(_bdeck):
        D = TD_DEFS[kind]
        x0, y0, x1, y1 = td_battle_card_rect(i, _bn)
        _bcx = (x0 + x1) * 0.5
        lv = td_level(kind)
        cdt = float(T.get('cds', {}).get(kind, 0.0) or 0.0)
        cdmax = TD_CARD_CD.get(kind, 3.0)
        _cost = td_build_cost(kind, _wd)
        afford = T['gold'] >= _cost and lv >= 1
        sel = T.get('sel_card') == kind
        ready = cdt <= 0.0
        _rc = TD_RARITY_COL[TD_RARITY[kind]]
        bg = _rc if (afford and ready) else td_col_mix(_rc, '#0b1219', 0.30)
        cv.create_rectangle(x0, y0, x1, y1, fill=bg, outline=('#fff2a0' if sel else '#ffffff'), width=3 if sel else 2)
        _skwi = td_skin_worn_idx_fast(kind)
        if _skwi >= 0:
            _skfc = TD_SKINS[kind][_skwi]['col']
            cv.create_rectangle(x0 + 3.5, y0 + 3.5, x1 - 3.5, y1 - 3.5, outline=_skfc, width=2)
        td_draw_card_icon_skinned(cv, kind, _bcx, y0 + 28, 1.15, lv < 1, True, True)
        _ink = '#0b1620' if (afford and ready) else '#24323e'
        cv.create_text(_bcx, y0 + 63, text=D['name'], fill=_ink, font=('Microsoft YaHei', 8, 'bold'))
        if lv < 1:
            cv.create_text(_bcx, y0 + 78, text='未解锁·%d金' % _cost, fill='#7a1f1f', font=('Microsoft YaHei', 7, 'bold'))
        else:
            cv.create_text(_bcx, y0 + 78, text='★%d·%d金' % (lv, _cost), fill=('#3a2a00' if afford else '#5a2a1a'), font=('Microsoft YaHei', 7, 'bold'))
        if not ready:
            frac = max(0.0, min(1.0, cdt / max(0.01, cdmax)))
            ov_h = int((y1 - y0 - 2) * frac)
            cv.create_rectangle(x0 + 1, y0 + 1, x1 - 1, y0 + 1 + ov_h, fill='#050a10', outline='', stipple='gray50')
            cv.create_text(_bcx, (y0 + y1) * 0.5, text='%.1fs' % cdt, fill='#ffe27a', font=('Microsoft YaHei', 12, 'bold'))
    _top_panel = (1032, 48, 1232, 136)
    d = next((q for q in T['defs'] if q['id'] == T.get('sel_def')), None)
    if d is not None:
        D = TD_DEFS[d['kind']]
        _ch = T.get('charge', 0)
        cv.create_rectangle(1032, 48, 1232, 88, fill=('#8a6a1f' if _ch > 0 else '#243447'), outline='#ffe27a')
        _emx2 = td_energy_max()
        cv.create_text(1132, 68, text=('喂能量石开大 (%d/%d)' % (min(_emx2, _ch), _emx2)) if _ch > 0 else '喂能量石开大 (无能量石)', fill=('#fff6dc' if _ch > 0 else '#8a93a0'), font=('Microsoft YaHei', 8, 'bold'))
        cv.create_rectangle(1032, 94, 1232, 134, fill='#5a2a2a', outline='#a05050')
        cv.create_text(1132, 114, text='出售 +%d' % int(d['invest'] * 0.5), fill='#ffd6cf', font=('Microsoft YaHei', 9, 'bold'))
    else:
        _rule = td_world_rule(_wd)
        if td_is_dungeon(T):
            _dD = TD_DUNGEONS[td_dung_clamp(T.get('dungeon', 0))]
            cv.create_text(1132, 62, text='副本规则 · 敌军%d阶' % td_dung_tier(T), fill='#d9b8ff', font=('Microsoft YaHei', 8, 'bold'))
            cv.create_text(1132, 86, text=_dD['rule_name'], fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
            cv.create_text(1132, 112, text=_dD['rule_desc'], fill='#cfe4ff', font=('Microsoft YaHei', 8), width=188)
        else:
            _di = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
            _dcol = '#ffb066' if _di == 1 else ('#d9a2ff' if _di == 2 else '#9be37a')
            cv.create_text(1132, 62, text='主线难度：%s（%s）' % (TD_DIFFS[_di]['name'], TD_DIFFS[_di]['tier_text']), fill=_dcol, font=('Microsoft YaHei', 8, 'bold'))
            cv.create_text(1132, 86, text=_rule['name'], fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
            cv.create_text(1132, 112, text='%s · 特殊敌：%s' % (_rule['desc'], TD_ENEMIES[td_world_special(_wd)]['name']), fill='#cfe4ff', font=('Microsoft YaHei', 8), width=188)
    if T.get('drag_energy') and T.get('drag_xy'):
        _gx, _gy = T['drag_xy']
        cv.create_oval(_gx - 18, _gy - 18, _gx + 18, _gy + 18, fill='#b07a1f', outline='#fff2b8', width=3)
        cv.create_text(_gx, _gy, text='能', fill='#fff8e0', font=('Microsoft YaHei', 14, 'bold'))
    for c in T.get('coins', []):
        if not c.get('fly'):
            continue
        _f = max(0.0, min(1.0, c.get('ft', 0.0) / max(0.05, c.get('fdur', 0.46))))
        _cx2 = c.get('x', 620)
        _cy2 = c.get('y', 400)
        _sc2 = 1.0 - 0.22 * _f
        _x0 = c.get('fx0', _cx2)
        _y0 = c.get('fy0', _cy2)
        _tx = c.get('tx', 492)
        _ty = c.get('ty', 22)
        _bcx = c.get('cx', (_x0 + _tx) * 0.5)
        _bcy = c.get('cy', min(_y0, _ty) - 110)
        for _i in (3, 2, 1):
            _tt = max(0.0, _f - _i * 0.075)
            _ee = _tt * _tt * (3.0 - 2.0 * _tt)
            _bx = (1 - _ee) ** 2 * _x0 + 2 * (1 - _ee) * _ee * _bcx + _ee ** 2 * _tx
            _by = (1 - _ee) ** 2 * _y0 + 2 * (1 - _ee) * _ee * _bcy + _ee ** 2 * _ty
            _rr = max(2.0, 10.0 - _i * 2.2)
            cv.create_oval(_bx - _rr, _by - _rr, _bx + _rr, _by + _rr, fill=('#ffd35a' if _i < 3 else '#b07a1f'), outline='')
        cv.create_oval(_cx2 - 21 * _sc2, _cy2 - 21 * _sc2, _cx2 + 21 * _sc2, _cy2 + 21 * _sc2, outline='#fff2b8', width=2, dash=(3, 3))
        cv.create_oval(_cx2 - 15 * _sc2, _cy2 - 15 * _sc2, _cx2 + 15 * _sc2, _cy2 + 15 * _sc2, fill='#d99a1f', outline='#ffe9a0', width=2)
        cv.create_oval(_cx2 - 11 * _sc2, _cy2 - 11 * _sc2, _cx2 + 11 * _sc2, _cy2 + 11 * _sc2, fill='#ffd35a', outline='#fff2b8')
        cv.create_text(_cx2, _cy2, text='能', fill='#6b3d00', font=('Microsoft YaHei', int(max(8, 11 * _sc2)), 'bold'))
    td_draw_battle_progress(cv, T)
    if T['state'] == 'lose':
        cv.create_rectangle(320, 240, 920, 470, fill='#0b1219', outline='#ffe2a0', width=2)
        cv.create_text(620, 290, text='指挥部失守！失败', fill='#ff9a8a', font=('Microsoft YaHei', 24, 'bold'))
        if td_is_endless(T):
            _erc = int(T.get('endless_reached', max(0, int(T.get('wave', 1)) - 1)) or 0)
            _ebest = max(int(G.get('td_endless_best', 0) or 0), _erc)
            _efu = int(T.get('endless_funds', 0) or 0)
            _esn = int(T.get('endless_shards', 0) or 0)
            cv.create_text(620, 325, text='无尽试炼 · 击退 %d 波 · 最高纪录 %d 波' % (_erc, _ebest), fill='#ffb3a8', font=('Microsoft YaHei', 13, 'bold'))
            cv.create_text(620, 355, text='试炼结算：经费 +%d · 随机碎片 ×%d · 无宝箱奖励' % (_efu, _esn), fill='#ffe27a', font=('Microsoft YaHei', 10))
        else:
            _lctx = td_battle_ctx_line(T)
            cv.create_text(620, 325, text='%s 失守 · %d/%d 波' % (_lctx, T['wave'], T.get('maxwave', 10)), fill='#ffb3a8', font=('Microsoft YaHei', 13, 'bold'))
            cv.create_text(620, 355, text='剩余耐久 %d · 失败没有宝箱奖励' % int(max(0, T['base_hp'])), fill='#cfe4ff', font=('Microsoft YaHei', 10))
        cv.create_rectangle(370, 395, 570, 445, fill='#3f8f78', outline='#6fb39f')
        cv.create_text(470, 420, text='再来一局', fill='#eafff6', font=('Microsoft YaHei', 13, 'bold'))
        cv.create_rectangle(680, 395, 850, 445, fill='#243447', outline='#5b6f86')
        cv.create_text(765, 420, text=('返回副本' if td_is_dungeon(T) else '返回主界面'), fill='#dfe8f2', font=('Microsoft YaHei', 13, 'bold'))
    elif T['state'] == 'win':
        _wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        _wdef = TD_WORLD_DEFS[_wd]
        _is_dung = td_is_dungeon(T)
        if _is_dung:
            _dgw = td_dung_clamp(T.get('dungeon', 0))
            _dsw = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
            _wline = '副本·%s 第%d/%d层 · %d/%d波 · 耐久%d · 经费+%d' % (TD_DUNGEONS[_dgw]['name'], _dsw, TD_DUNG_STAGES, T['wave'], T.get('maxwave', 10), int(max(0, T['base_hp'])), int(T.get('win_funds', 500)))
        else:
            _diw = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
            _wline = '%s·%s 第%d/%d关 · %d/%d波 · 耐久%d · 经费+%d' % (TD_DIFFS[_diw]['name'], _wdef['name'], T.get('level', 1), td_max_level(_diw), T['wave'], T.get('maxwave', 10), int(max(0, T['base_hp'])), int(T.get('win_funds', 500)))
        cv.create_rectangle(286, 148, 954, 624, fill='#0b1219', outline='#ffe2a0', width=2)
        cv.create_text(620, 180, text='防线守住了！胜利！', fill='#ffe6a8', font=('Microsoft YaHei', 24, 'bold'))
        cv.create_text(620, 207, text=_wline, fill='#ffe6a8', font=('Microsoft YaHei', 11, 'bold'))
        ch = T.get('chest')
        if not ch:
            ch = T['chest'] = td_make_chest(T.get('level', 1), _wd)
        stg = ch.get('stage', 0)
        rn = ch.get('rn', 0)
        _rwmsg = T.get('world_reward_msg')
        _banner = '副本宝箱 · 10 连抽 · 首通奖励更丰厚' if _is_dung else '通关宝箱 · 10 连抽 · 时空越深奖励越好'
        if _rwmsg:
            cv.create_text(620, 230, text=_rwmsg, fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
            cv.create_text(620, 247, text=_banner, fill='#ffd35a', font=('Microsoft YaHei', 9, 'bold'))
        else:
            cv.create_text(620, 234, text=_banner, fill='#ffd35a', font=('Microsoft YaHei', 11, 'bold'))
        for i, rw in enumerate(ch['rewards'][:10]):
            col = i % 5
            row = i // 5
            x0 = 314 + col * 124
            y0 = 258 + row * 102
            shown = (i < rn) or stg == 2
            if shown:
                kc = TD_SHARD_COL.get(rw['kind'], '#ffd35a')
                cv.create_rectangle(x0, y0, x0 + 116, y0 + 92, fill='#1b2c3a', outline=kc, width=2)
                cv.create_text(x0 + 58, y0 + 24, text=TD_SHARD_SHORT[rw['kind']] + '碎片', fill=kc, font=('Microsoft YaHei', 10, 'bold'))
                cv.create_text(x0 + 58, y0 + 54, text='×%d' % rw['n'], fill='#ffffff', font=('Microsoft YaHei', 20, 'bold'))
                if rw.get('crit'):
                    cv.create_text(x0 + 58, y0 + 79, text='暴击翻倍！', fill='#ff9a5a', font=('Microsoft YaHei', 9, 'bold'))
            else:
                cv.create_rectangle(x0, y0, x0 + 116, y0 + 92, fill='#141d27', outline=('#ffe27a' if (stg == 1 and i == rn) else '#2c3d50'), width=(3 if (stg == 1 and i == rn) else 1))
                cv.create_text(x0 + 58, y0 + 46, text='?', fill='#4c6078', font=('Microsoft YaHei', 26, 'bold'))
        if stg == 0:
            cv.create_rectangle(390, 516, 850, 570, fill='#c9862e', outline='#ffe2a0', width=3)
            cv.create_text(620, 543, text='开 启 宝 箱（10 连 抽）', fill='#fff6dc', font=('Microsoft YaHei', 18, 'bold'))
        elif stg == 1:
            cv.create_text(620, 512, text='已抽 %d / 10 · 共获得 %d 碎片' % (rn, sum(r['n'] for r in ch['rewards'][:rn])), fill='#cfe4ff', font=('Microsoft YaHei', 12, 'bold'))
            cv.create_rectangle(390, 526, 850, 574, fill='#3f8f78', outline='#6fb39f', width=2)
            cv.create_text(620, 550, text='点击跳过动画', fill='#eafff6', font=('Microsoft YaHei', 13, 'bold'))
        else:
            cv.create_text(620, 500, text='宝箱已入账：共获得 %d 碎片 · 当前碎片总数 %d' % (ch.get('total', 0), td_shard_total()), fill='#8fe37a', font=('Microsoft YaHei', 12, 'bold'))
            if _is_dung:
                _can_next = _dgw < len(TD_DUNGEONS) - 1 or _dsw < TD_DUNG_STAGES
                _next_lbl = ('下一层 ▶' if _dsw < TD_DUNG_STAGES else ('下一副本 ▶' if _dgw < len(TD_DUNGEONS) - 1 else '副本全通'))
                _right_lbl = '返回副本'
            else:
                _diw2 = td_diff_idx(T.get('diff', G.get('td_diff', 0)))
                _can_next = T.get('level', 1) < td_max_level(_diw2)
                _next_world = (not _can_next) and _wd < TD_WORLDS - 1
                _next_lbl = '下一关 ▶' if _can_next else ('下一时空 ▶' if _next_world else '全部通关')
                _right_lbl = '返回主页'
            cv.create_rectangle(330, 524, 650, 576, fill='#3f8f78', outline='#6fb39f')
            cv.create_text(490, 550, text=_next_lbl, fill='#eafff6', font=('Microsoft YaHei', 14, 'bold'))
            cv.create_rectangle(690, 524, 910, 576, fill='#243447', outline='#5b6f86')
            cv.create_text(800, 550, text=_right_lbl, fill='#dfe8f2', font=('Microsoft YaHei', 14, 'bold'))
        cv.create_text(620, 604, text=('副本首通奖励每层仅一次 · 碎片可前往图鉴升阶' if _is_dung else '碎片仅通过通关宝箱获得 · 升阶请前往图鉴'), fill='#7f93aa', font=('Microsoft YaHei', 9))


def td_draw_dungeon(T):
    cv = T['cv']
    cv.delete('all')
    td_ensure_prog()
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#0d1420', outline='')
    cv.create_rectangle(0, 0, TD_W, 80, fill='#150f22', outline='')
    cv.create_rectangle(0, 78, TD_W, 80, fill='#6b4a9a', outline='')
    cv.create_text(30, 38, anchor='w', text='副 本 挑 战', fill='#f0d5ff', font=('Microsoft YaHei', 26, 'bold'))
    cv.create_text(280, 41, anchor='w', text='4 座副本 × 3 层 · 阶级固定 3~10 阶 · 首通得经费与随机碎片 · 重复挑战得通关经费与宝箱', fill='#c8b6e0', font=('Microsoft YaHei', 9, 'bold'))
    cv.create_rectangle(1030, 19, 1210, 57, fill='#2a3550', outline='#6b7ba0', width=2)
    cv.create_text(1120, 38, text='返回主页', fill='#dfe8f2', font=('Microsoft YaHei', 11, 'bold'))
    dp = td_dung_prog_raw()
    for dg, D in enumerate(TD_DUNGEONS):
        x0, y0, x1, y1 = td_dung_card_rect(dg)
        wdef = TD_WORLD_DEFS[D['world']]
        clear = dp[dg]
        done_all = clear >= TD_DUNG_STAGES
        cv.create_rectangle(x0, y0, x1, y1, fill='#111c29', outline=('#c9a2ff' if done_all else '#3a5270'), width=(3 if done_all else 2))
        cv.create_rectangle(x0, y0, x1, 176, fill=wdef['hdr'], outline='')
        cv.create_rectangle(x0, 172, x1, 176, fill='#2f6a48', outline='')
        cv.create_text(x0 + 16, y0 + 18, anchor='w', text='副本 %d' % (dg + 1), fill='#ffe27a', font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(x0 + 16, y0 + 46, anchor='w', text=D['name'], fill='#ffffff', font=('Microsoft YaHei', 15, 'bold'))
        cv.create_text(x0 + 16, y0 + 70, anchor='w', text='%s · 最高 %d 阶' % (D['sub'], D['tiers'][-1]), fill='#cfe4ff', font=('Microsoft YaHei', 8, 'bold'))
        cv.create_text(x0 + 16, 188, anchor='nw', text=D['desc'], fill='#b8cde0', font=('Microsoft YaHei', 8), width=254, justify='left')
        cv.create_rectangle(x0 + 12, 220, x1 - 12, 270, fill='#1b1428', outline='#7a5aa0', width=1)
        cv.create_text(x0 + 20, 227, anchor='nw', text='副本规则', fill='#c9a2ff', font=('Microsoft YaHei', 8, 'bold'))
        cv.create_text(x0 + 20, 244, anchor='nw', text='%s：%s' % (D['rule_name'], D['rule_desc']), fill='#ffe27a', font=('Microsoft YaHei', 9, 'bold'), width=246)
        cv.create_text(x0 + 18, 286, anchor='w', text='敌军阶级：%s' % ' / '.join('%d阶' % q for q in D['tiers']), fill='#ffb066', font=('Microsoft YaHei', 9, 'bold'))
        wr = td_world_rule(D['world'])
        cv.create_text(x0 + 18, 306, anchor='w', text='场地特性：%s（%s）' % (wr['name'], wr['desc']), fill='#9fc3f0', font=('Microsoft YaHei', 8, 'bold'), width=250)
        cv.create_text(x0 + 18, 331, anchor='w', text='通关进度 %d / %d' % (min(TD_DUNG_STAGES, clear), TD_DUNG_STAGES), fill=('#8fe37a' if done_all else '#cfe4ff'), font=('Microsoft YaHei', 9, 'bold'))
        for st in range(1, TD_DUNG_STAGES + 1):
            sx0, sy0, sx1, sy1 = td_dung_stage_rect(dg, st)
            unl = td_dung_unlocked(dg, st)
            done = clear >= st
            if not unl:
                fill, outline, c1 = '#141d28', '#2f3d4d', '#6c7d90'
            elif done:
                fill, outline, c1 = '#1f3a2c', '#6fb39f', '#bff0d0'
            else:
                fill, outline, c1 = wdef['hdr'], '#ffe27a', '#ffffff'
            cv.create_rectangle(sx0, sy0, sx1, sy1, fill=fill, outline=outline, width=(3 if (unl and not done) else 2))
            cv.create_text(sx0 + 12, sy0 + 17, anchor='w', text='第%d层 %s · %d阶' % (st, TD_DUNG_NAMES[st - 1], D['tiers'][st - 1]), fill=c1, font=('Microsoft YaHei', 11, 'bold'))
            cv.create_text(sx1 - 10, sy0 + 17, anchor='e', text=('已通关' if done else ('可挑战' if unl else '未解锁')), fill=('#8fe37a' if done else ('#ffe27a' if unl else '#6c7d90')), font=('Microsoft YaHei', 8, 'bold'))
            if unl:
                _ft = '首通 经费+%d · 随机碎片×%d' % (D['funds'][st - 1], D['shards'][st - 1])
            elif st > 1 and clear < st - 1:
                _ft = '先通关本副本第 %d 层' % (st - 1)
            else:
                _ft = '先通关上一座副本第 3 层'
            cv.create_text(sx0 + 12, sy0 + 39, anchor='w', text=_ft, fill=('#ffe2a0' if unl else '#6c7d90'), font=('Microsoft YaHei', 8, 'bold'))
            if done:
                _ft2 = '已领取首通 · 可重复挑战'
            elif unl:
                _ft2 = '首次通关后自动入账'
            else:
                _ft2 = '通关后解锁'
            cv.create_text(sx0 + 12, sy0 + 62, anchor='w', text=_ft2, fill=('#8fe37a' if done else ('#9fc3f0' if unl else '#506173')), font=('Microsoft YaHei', 7))
        cv.create_text(x0 + 16, 650, anchor='w', text=('副本全通 · 首通奖励已全部领取' if done_all else '重复通关：通关经费 + 10 连宝箱'), fill=('#8fe37a' if done_all else '#c9a25a'), font=('Microsoft YaHei', 8, 'bold'))
        cv.create_text(x0 + 16, 672, anchor='w', text='层数越高：敌军阶级更高 · 通关经费与奖励更好', fill='#7f93aa', font=('Microsoft YaHei', 7))
    if T.get('dung_msg'):
        cv.create_text(620, 752, text=T['dung_msg'], fill='#ff9a8a', font=('Microsoft YaHei', 10, 'bold'))
    else:
        cv.create_text(620, 754, text='副本独立进度与首通奖励 · 解锁顺序：毒雾 → 熔炉 → 极夜 → 回廊 · 通关第 3 层解锁下一副本', fill='#8fa6bc', font=('Microsoft YaHei', 9, 'bold'))


TD_SEARCH_GEO = {
    'codex': {'box': (836, 18, 1080, 58), 'lab': (851, 38), 'ent': (868, 25, 180, 26), 'clr': (1052, 22, 1078, 54), 'cx': (1065, 38)},
    'deck': {'box': (924, 8, 1228, 46), 'lab': (937, 27), 'ent': (950, 14, 236, 24), 'clr': (1190, 12, 1224, 44), 'cx': (1207, 27)},
}
_TD_FAC_HAY = {}
_TD_ENE_HAY = {}


def td_search_match(q, hay):
    q = (q or '').strip().lower()
    if not q:
        return True
    for w in q.split():
        if w not in hay:
            return False
    return True


def td_fac_hay(kind):
    h = _TD_FAC_HAY.get(kind)
    if h is None:
        D = TD_DEFS.get(kind) or {}
        _cat = td_cat_of(kind) or ''
        p = [kind, D.get('name', ''), D.get('desc', ''), _cat, TD_CAT_SHORT.get(_cat, '')]
        p.append(TD_RARITY_NAMES.get(TD_RARITY.get(kind, 1), ''))
        p.append(TD_SHARDS.get(kind, ''))
        p.append(TD_SHARD_SHORT.get(kind, ''))
        p.append(TD_ULT_DESC.get(kind, ''))
        for _s in (TD_SKILL_FULL.get(kind) or []):
            p.append(_s)
        for _st in range(1, 6):
            try:
                p.append(td_skill_short(kind, _st))
            except Exception:
                pass
        h = ' '.join([str(x) for x in p if x]).lower()
        _TD_FAC_HAY[kind] = h
    return h


def td_enemy_hay(et):
    h = _TD_ENE_HAY.get(et)
    if h is None:
        E = TD_ENEMIES.get(et) or {}
        p = [et, E.get('name', ''), E.get('desc', ''), TD_ENEMY_DESC.get(et, ''), td_enemy_tag(et) or '']
        if E.get('special') is not None:
            p.append('特殊')
            try:
                p.append(TD_WORLD_DEFS[int(E['special'])]['name'])
            except Exception:
                pass
        h = ' '.join([str(x) for x in p if x]).lower()
        _TD_ENE_HAY[et] = h
    return h


def td_enemy_filtered(T):
    q = T.get('codex_q') or ''
    if not q.strip():
        return list(TD_ENEMY_ORDER)
    return [et for et in TD_ENEMY_ORDER if td_search_match(q, td_enemy_hay(et))]


_BLD_HAY = {}
_BLD_KW = {'tower': '射程 增益', 'armory': '伤害 增益', 'hospital': '回血 恢复 治疗', 'radio': '攻速 移速 增益',
           'shelter': '减伤 防护', 'howitzer': '炮击 火炮 远程 曲射', 'drone': '干扰 无人机 电子战',
           'flamer': '火焰 灼烧 喷火', 'airstrip': '空袭 飞机 轰炸 投弹 空军'}


def td_bld_hay(k):
    h = _BLD_HAY.get(k)
    if h is None:
        D = BUILDINGS.get(k) or {}
        p = [k, D.get('name', ''), D.get('desc', ''), _BLD_KW.get(k, ''), '战场建筑', '大战', '攻城', '守城', '建筑']
        h = ' '.join([str(x) for x in p if x]).lower()
        _BLD_HAY[k] = h
    return h


def td_bld_filtered(T, key='codex_q'):
    q = T.get(key) or ''
    keys = list(BUILDINGS.keys())
    if q.strip():
        keys = [k for k in keys if td_search_match(q, td_bld_hay(k))]
    return keys


def td_search_init(T):
    try:
        if T.get('search_ent') is not None:
            return T['search_ent']
        win = T.get('win')
        cv = T.get('cv')
        if win is None or cv is None:
            return None
        sv = tk.StringVar(master=win)
        ent = tk.Entry(cv, textvariable=sv, font=('Microsoft YaHei', 10), bg='#0f1b28', fg='#eafff6', insertbackground='#ffe27a', relief='flat', bd=0, highlightthickness=1, highlightbackground='#2f5570', highlightcolor='#ffe27a', selectbackground='#3f6b8a', selectforeground='#ffffff')
        ent.bind('<Escape>', lambda e: cv.focus_set())
        sv.trace_add('write', lambda *a: td_search_changed(T))
        T['search_sv'] = sv
        T['search_ent'] = ent
        T['search_mode'] = None
        T['search_lock'] = False
        if 'codex_q' not in T:
            T['codex_q'] = ''
        if 'deck_q' not in T:
            T['deck_q'] = ''
        return ent
    except Exception:
        return None


def td_search_sync(T, mode):
    ent = td_search_init(T)
    if ent is None:
        return
    if T.get('search_mode') == mode:
        return
    T['search_mode'] = mode
    if not mode:
        try:
            ent.place_forget()
        except Exception:
            pass
        return
    g = TD_SEARCH_GEO.get(mode)
    if not g:
        return
    q = T.get('codex_q' if mode == 'codex' else 'deck_q') or ''
    ex, ey, ew, eh = g['ent']
    T['search_lock'] = True
    try:
        ent.delete(0, 'end')
        if q:
            ent.insert(0, q)
        ent.place(x=ex, y=ey, width=ew, height=eh)
        ent.lift()
    except Exception:
        pass
    T['search_lock'] = False


def td_search_draw(cv, T, mode):
    g = TD_SEARCH_GEO.get(mode)
    if not g:
        return
    x0, y0, x1, y1 = g['box']
    cv.create_rectangle(x0, y0, x1, y1, fill='#0f1b28', outline='#6fb39f', width=2)
    cv.create_text(g['lab'][0], g['lab'][1], text='搜', fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    cx0, cy0, cx1, cy1 = g['clr']
    q = T.get('codex_q' if mode == 'codex' else 'deck_q') or ''
    cv.create_rectangle(cx0, cy0, cx1, cy1, fill=('#3a4a5c' if q else '#16283a'), outline='#5b7b99', width=1)
    cv.create_text(g['cx'][0], g['cx'][1], text='×', fill=('#eafff6' if q else '#5b7b99'), font=('Microsoft YaHei', 11, 'bold'))
    td_search_sync(T, mode)


def td_search_clear(T, x, y):
    mode = T.get('search_mode')
    if not mode:
        return False
    g = TD_SEARCH_GEO.get(mode)
    if not g:
        return False
    cx0, cy0, cx1, cy1 = g['clr']
    if cx0 <= x <= cx1 and cy0 <= y <= cy1:
        key = 'codex_q' if mode == 'codex' else 'deck_q'
        if T.get(key):
            T[key] = ''
            T['search_lock'] = True
            try:
                T['search_ent'].delete(0, 'end')
            except Exception:
                pass
            T['search_lock'] = False
            T['codex_scroll'] = 0
            T['enemy_scroll'] = 0
            T['bld_scroll'] = 0
            T['deck_scroll'] = 0
            if mode == 'codex':
                T['codex_sel'] = None
                td_draw_codex(T)
            else:
                T['deck_msg'] = None
                td_draw_deck(T)
        td_snd('click', 0.03)
        return True
    return False


def td_search_changed(T):
    if T.get('search_lock'):
        return
    mode = T.get('search_mode')
    if not mode:
        return
    try:
        q = T['search_sv'].get()
    except Exception:
        return
    key = 'codex_q' if mode == 'codex' else 'deck_q'
    if T.get(key) == q:
        return
    T[key] = q
    if mode == 'codex':
        T['codex_scroll'] = 0
        T['enemy_scroll'] = 0
        T['bld_scroll'] = 0
        T['codex_sel'] = None
        td_draw_codex(T)
    elif mode == 'deck':
        T['deck_scroll'] = 0
        T['deck_msg'] = None
        td_draw_deck(T)


def td_cat_tabs_rects(x0=24, x1=1196, y0=706, y1=734):
    names = ['全部'] + TD_CATS
    n = len(names)
    gap = 3
    bw = (x1 - x0 - (n - 1) * gap) / float(n)
    out = []
    for i, name in enumerate(names):
        bx0 = x0 + i * (bw + gap)
        out.append((name, bx0, y0, bx0 + bw, y1))
    return out


def td_draw_cat_tabs(cv, active='全部', y0=706, y1=734, x0=24, x1=1196):
    for name, bx0, by0, bx1, by1 in td_cat_tabs_rects(x0, x1, y0, y1):
        on = (name == (active or '全部'))
        cv.create_rectangle(bx0, by0, bx1, by1, fill=('#4a3a1c' if on else '#16283a'), outline=('#ffe27a' if on else '#3a5270'), width=(2 if on else 1))
        cv.create_text((bx0 + bx1) / 2.0, (by0 + by1) / 2.0, text=TD_CAT_SHORT.get(name, name), fill=('#fff2b8' if on else '#9fc3f0'), font=('Microsoft YaHei', 8, 'bold'))


def td_deck_filtered(T):
    avail_all = td_deck_available()
    cat = T.get('deck_cat', '全部') or '全部'
    if cat != '全部' and cat in TD_CATS:
        _arr = [k for k in avail_all if td_cat_of(k) == cat]
    else:
        _arr = list(avail_all)
    _q = T.get('deck_q') or ''
    if _q.strip():
        _arr = [k for k in _arr if td_search_match(_q, td_fac_hay(k))]
    _pos = {k: i for i, k in enumerate(_arr)}
    _arr.sort(key=lambda k: (td_upgrade_rank(k), _pos.get(k, 0)))
    return _arr


def td_draw_deck(T):
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#16301f', outline='')
    td_ensure_prog()
    dmx = td_deck_max()
    _ps = T.get('pending_start') if (T.get('deck_from') == 'prestart' and isinstance(T.get('pending_start'), dict)) else {}
    if _ps:
        _pv_mode = _ps.get('mode', T.get('mode', 'main')) or 'main'
        _pv_dg = int(_ps.get('dungeon', T.get('dungeon', 0)) or 0)
        _pv_lv = int(_ps.get('level', T.get('level', 1)) or 1)
        _pv_dst = int(_ps.get('dstage', _pv_lv) or 1)
        wd_now = td_world_clamp(_ps.get('world', T.get('world', G.get('td_world', 0))))
        _pv_diff = _ps.get('diff', T.get('diff', G.get('td_diff', 0)))
    else:
        _pv_mode = T.get('mode', 'main') or 'main'
        _pv_dg = int(T.get('dungeon', 0) or 0)
        _pv_lv = int(T.get('level', 1) or 1)
        _pv_dst = int(T.get('dstage', _pv_lv) or 1)
        wd_now = td_world_clamp(T.get('world', G.get('td_world', 0)))
        _pv_diff = T.get('diff', G.get('td_diff', 0))
    avail_all = td_deck_available()
    _dcat = T.get('deck_cat', '全部') or '全部'
    if _dcat != '全部' and _dcat not in TD_CATS:
        _dcat = '全部'
        T['deck_cat'] = '全部'
    _dq = T.get('deck_q') or ''
    _dqs = _dq.strip()
    avail = [k for k in avail_all if _dcat == '全部' or td_cat_of(k) == _dcat]
    if _dqs:
        avail = [k for k in avail if td_search_match(_dq, td_fac_hay(k))]
    _apos = {k: i for i, k in enumerate(avail)}
    avail.sort(key=lambda k: (td_upgrade_rank(k), _apos.get(k, 0)))
    dk = list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE])
    dk = [k for k in dk if k in avail_all]
    if not dk and avail_all:
        dk = list(avail_all[:dmx])
    if dk != list(G.get('td_deck') or []):
        G['td_deck'] = list(dk)
    _rows = (len(avail) + TD_DECK_COLS - 1) // TD_DECK_COLS
    _ms = max(0, _rows * TD_DECK_RH - 416)
    _sc = max(0, min(_ms, int(T.get('deck_scroll', 0) or 0)))
    T['deck_scroll'] = _sc
    for i, kind in enumerate(avail):
        cx, cy = td_deck_card_cell(i, _sc)
        if cy + TD_DECK_CH < 176 or cy > 592:
            continue
        D = TD_DEFS[kind]
        sel = kind in dk
        lv = td_level(kind)
        _up = td_can_upgrade(kind)
        _rc = TD_RARITY_COL[TD_RARITY[kind]]
        cv.create_rectangle(cx, cy, cx + TD_DECK_CW, cy + TD_DECK_CH, fill=_rc, outline=('#fff2a0' if sel else ('#ff9a3c' if _up else '#ffffff')), width=(3 if (sel or _up) else 2))
        cv.create_rectangle(cx + TD_DECK_CW - 36, cy + 8, cx + TD_DECK_CW - 8, cy + 28, fill='#0b1219', outline=_rc, width=1)
        cv.create_text(cx + TD_DECK_CW - 22, cy + 18, text=TD_RARITY_NAMES[TD_RARITY[kind]], fill=_rc, font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(cx + 94, cy + 24, text=D['name'], fill='#0b1620', font=('Microsoft YaHei', 15, 'bold'))
        cv.create_text(cx + 94, cy + 47, text='★%d · %s%s' % (lv, TD_CAT_SHORT.get(td_cat_of(kind), '其他'), ' · 可升级' if _up else ''), fill=('#8a4b00' if _up else '#1d3345'), font=('Microsoft YaHei', 9 if _up else 10, 'bold'))
        td_draw_card_icon_skinned(cv, kind, cx + TD_DECK_CW // 2, cy + 96, 1.5, False)
        cv.create_text(cx + TD_DECK_CW // 2, cy + 140, text='%d 军费 · %s' % (td_build_cost(kind, wd_now), D['desc']), fill='#142633', font=('Microsoft YaHei', 9), width=TD_DECK_CW - 20, justify='center', anchor='n')
        cv.create_text(cx + TD_DECK_CW // 2, cy + 184, text=td_skill_short(kind, max(1, lv)), fill='#123c2a', font=('Microsoft YaHei', 8), width=TD_DECK_CW - 20, justify='center', anchor='n')
        if sel:
            cv.create_rectangle(cx + 18, cy + 238, cx + TD_DECK_CW - 18, cy + 280, fill='#1c6b45', outline='#fff2a0', width=2)
            cv.create_text(cx + TD_DECK_CW // 2, cy + 259, text='已选 · 第%d槽' % (dk.index(kind) + 1), fill='#ffffff', font=('Microsoft YaHei', 10, 'bold'))
        else:
            cv.create_rectangle(cx + 18, cy + 238, cx + TD_DECK_CW - 18, cy + 280, fill='#20323f', outline='#d7e8f5', width=2)
            cv.create_text(cx + TD_DECK_CW // 2, cy + 259, text='放入卡槽', fill='#f2f8ff', font=('Microsoft YaHei', 10, 'bold'))
    if not avail:
        if _dqs:
            cv.create_text(620, 356, text='没有匹配「%s」的设施' % _dqs, fill='#ffe27a', font=('Microsoft YaHei', 20, 'bold'))
            cv.create_text(620, 398, text='可按设施名、分类、技能、大招、碎片名或编号搜索（多个关键字用空格分隔）· 点右上角 × 清空', fill=('#9fc3f0' if not _dqs else '#9fc3f0'), font=('Microsoft YaHei', 10))
            _bm = td_bld_filtered(T, 'deck_q')
            if _bm:
                cv.create_text(620, 446, text='「%s」属于战场建筑（大战模式，由守方布置在战场上，不能放入塔防卡组）' % '、'.join(BUILDINGS[_bk]['name'] for _bk in _bm[:3]), fill='#e0c341', font=('Microsoft YaHei', 12, 'bold'))
                cv.create_text(620, 478, text='可在 图鉴 → 战场建筑 页签查看说明；进入大战（攻城 / 守城）遇到时鼠标悬停即可查看', fill='#9fc3f0', font=('Microsoft YaHei', 10))
        else:
            cv.create_text(620, 360, text='当前分类暂无可选设施，换一个分类试试', fill='#9fc3f0', font=('Microsoft YaHei', 16, 'bold'))
    cv.create_rectangle(0, 0, TD_W, 176, fill='#16324a', outline='')
    cv.create_rectangle(0, 170, TD_W, 176, fill='#2f6a48', outline='')
    if dmx > 9:
        cv.create_text(620, 13, text='选 卡 · 出战卡组（战前选卡 · 开局即战）', fill='#ffe27a', font=('Microsoft YaHei', 16, 'bold'))
        cv.create_text(505, 33, text='从 %d 种已解锁设施中挑选最多 %d 张卡 · 分类：%s（%d 种）· 可升级置顶 · 点卡片放入/移出%s' % (len(avail_all), dmx, _dcat, len(avail), ((' · 搜索「%s」命中 %d 种' % (_dqs, len(avail))) if _dqs else ' · 滚轮浏览 · 右上角搜索')), fill='#bfe4ff', font=('Microsoft YaHei', 7, 'bold'))
        _cols = 9
        _gap = 4
        _bw = (1160 - (_cols - 1) * _gap) // _cols
        _totw = _cols * _bw + (_cols - 1) * _gap
        _startx = (TD_W - _totw) // 2
        for si in range(dmx):
            _rr = si // _cols
            _cc = si % _cols
            sx = _startx + _cc * (_bw + _gap)
            sy = 49 + _rr * 33
            filled = si < len(dk)
            cv.create_rectangle(sx, sy, sx + _bw, sy + 30, fill=('#24523a' if filled else '#122238'), outline=('#9be37a' if filled else '#3a5270'), width=1)
            cv.create_rectangle(sx + 3, sy + 7, sx + 19, sy + 23, fill='#0d1a24', outline='#5b7b99')
            cv.create_text(sx + 11, sy + 15, text=str(si + 1), fill='#ffe27a', font=('Microsoft YaHei', 7, 'bold'))
            if filled:
                kk = dk[si]
                cv.create_text(sx + 23, sy + 15, anchor='w', text='%s ★%d' % (TD_DEFS[kk]['name'], td_level(kk)), fill='#ffe2a0', font=('Microsoft YaHei', 8, 'bold'))
            else:
                cv.create_text(sx + 22 + (_bw - 22) / 2, sy + 15, text='空槽', fill='#3f5670', font=('Microsoft YaHei', 8, 'bold'))
    else:
        cv.create_text(620, 15, text='选 卡 · 出战卡组（战前选卡 · 开局即战）', fill='#ffe27a', font=('Microsoft YaHei', 18, 'bold'))
        cv.create_text(505, 43, text='从 %d 种已解锁设施中挑选最多 %d 张卡 · 分类：%s（%d 种）· 可升级置顶 · 点卡片放入/移出%s' % (len(avail_all), dmx, _dcat, len(avail), ((' · 搜索「%s」命中 %d 种' % (_dqs, len(avail))) if _dqs else ' · 滚轮浏览 · 右上角搜索')), fill='#bfe4ff', font=('Microsoft YaHei', 8, 'bold'))
        pitch = min(168, int(1160 / max(1, dmx)))
        bw = min(150, pitch - 12)
        start_x = (TD_W - dmx * pitch) // 2 + max(0, (pitch - bw) // 2)
        for si in range(dmx):
            sx = start_x + si * pitch
            sy = 56
            filled = si < len(dk)
            cv.create_rectangle(sx, sy, sx + bw, sy + 60, fill=('#24523a' if filled else '#122238'), outline=('#9be37a' if filled else '#3a5270'), width=2)
            cv.create_rectangle(sx + 3, sy + 3, sx + 21, sy + 21, fill='#0d1a24', outline='#5b7b99')
            cv.create_text(sx + 12, sy + 12, text=str(si + 1), fill='#ffe27a', font=('Microsoft YaHei', 8, 'bold'))
            if filled:
                kk = dk[si]
                td_draw_card_icon_skinned(cv, kk, sx + 28, sy + 32, 0.78, False)
                cv.create_text(sx + 48, sy + 18, anchor='w', text=TD_DEFS[kk]['name'], fill='#ffe2a0', font=('Microsoft YaHei', 9, 'bold'))
                cv.create_text(sx + 48, sy + 41, anchor='w', text='★%d' % td_level(kk), fill=TD_SHARD_COL.get(kk, '#ffd35a'), font=('Microsoft YaHei', 8, 'bold'))
            else:
                cv.create_text(sx + bw / 2, sy + 30, text='空 卡 槽', fill='#3f5670', font=('Microsoft YaHei', 10, 'bold'))
    try:
        lv_now = max(1, min(TD_LEVELS, int(_pv_lv)))
    except Exception:
        lv_now = 1
    if _pv_mode == 'dungeon':
        _dgd = td_dung_clamp(_pv_dg)
        _dst = td_dung_stage_clamp(_pv_dst)
        mw_now = td_dung_maxwave(_dgd, _dst)
        ens = td_level_enemy_types(_dst, wd_now, mode='dungeon', dungeon=_dgd)
        try:
            _dtier = max(1, min(10, int(TD_DUNGEONS[_dgd]['tiers'][_dst - 1])))
        except Exception:
            _dtier = 1
        _ehdr = '本关敌人 · 副本·%s %d/%d层（%d波 %d阶）' % (TD_DUNGEONS[_dgd]['short'], _dst, TD_DUNG_STAGES, mw_now, _dtier)
    else:
        _didx = td_diff_idx(_pv_diff)
        mw_now = td_world_maxwave(lv_now)
        ens = td_level_enemy_types(lv_now, wd_now)
        _spn = TD_ENEMIES[td_world_special(wd_now)]['name']
        _ehdr = '本关敌军 · %s·%s %d/%d（%d波 %s）· 特殊敌军：%s' % (TD_DIFFS[_didx]['name'], td_world_short(wd_now), lv_now, td_max_level(_didx), mw_now, TD_DIFFS[_didx]['tier_text'], _spn)
    cv.create_rectangle(22, 122, 1218, 168, fill='#12263a', outline='#3a6a8a', width=1)
    cv.create_text(36, 131, anchor='w', text=_ehdr, fill='#ffe27a', font=('Microsoft YaHei', 8, 'bold'))
    _n = max(1, len(ens))
    _cols = (_n + 1) // 2 if _n > 7 else _n
    _rowsn = 2 if _n > 7 else 1
    _awn = 800.0
    _step = min(112.0, _awn / max(1, _cols))
    for ei, et in enumerate(ens):
        E = TD_ENEMIES[et]
        ex = 336 + (ei % _cols) * _step
        ey = (147 if _rowsn == 1 else (144 + (ei // _cols) * 16))
        td_draw_soldier(cv, ex, ey, td_et_of(et), 'E', 0.82, -1, False, tint=E.get('col'))
        cv.create_text(ex + 12, ey - 1, anchor='w', text=E['name'], fill=('#8fe8ff' if E.get('special') is not None else ('#ff8a8a' if et == 'boss' else '#e8f2ff')), font=('Microsoft YaHei', 7, 'bold'))
    cv.create_text(1210, 131, anchor='e', text='共 %d 类' % len(ens), fill='#9fc8e8', font=('Microsoft YaHei', 8, 'bold'))
    cv.create_rectangle(0, 592, TD_W, TD_H, fill='#16301f', outline='')
    _names = ' / '.join(TD_DEFS[k]['name'] for k in dk)
    if len(_names) > 74:
        _names = _names[:73] + '…'
    cv.create_text(620, 612, text='当前卡组 %d / %d：%s' % (len(dk), dmx, _names), fill='#ffe2a0', font=('Microsoft YaHei', 10 if len(dk) > 10 else 11, 'bold'))
    _rule = td_world_rule(wd_now)
    if _pv_mode == 'dungeon':
        _dgd2 = td_dung_clamp(_pv_dg)
        _dD2 = TD_DUNGEONS[_dgd2]
        _rline = '副本规则：%s（%s） · 场地特性：%s（%s） · 当前分类 %s：%d 种（已解锁 %d 种）' % (_dD2['rule_name'], _dD2['rule_desc'], _rule['name'], _rule['desc'], _dcat, len(avail), len(avail_all))
    else:
        _didx2 = td_diff_idx(_pv_diff)
        _rline = '%s主线（%s） · 时空特性：%s（%s） · 强度：白<绿<蓝<紫<橙 · 当前分类 %s：%d 种（已解锁 %d 种）' % (TD_DIFFS[_didx2]['name'], TD_DIFFS[_didx2]['tier_text'], _rule['name'], _rule['desc'], _dcat, len(avail), len(avail_all))
    if _dqs:
        _rline += ' · 搜索「%s」命中 %d 种' % (_dqs, len(avail))
    cv.create_text(620, 634, text=_rline, fill='#8fd0a0', font=('Microsoft YaHei', 8))
    if T.get('deck_msg'):
        cv.create_text(620, 658, text=T['deck_msg'], fill='#ff9a8a', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(480, 682, 760, 738, fill='#2f7a5a', outline='#9be37a', width=2)
    cv.create_text(620, 710, text=('开始战斗 ▶' if T.get('deck_from') in ('battle', 'prestart') else '返回主页'), fill='#eafff6', font=('Microsoft YaHei', 16, 'bold'))
    if T.get('deck_from') == 'prestart':
        cv.create_rectangle(30, 10, 132, 40, fill='#243447', outline='#5b6f86', width=1)
        cv.create_text(81, 25, text='← 取消', fill='#dfe8f2', font=('Microsoft YaHei', 10, 'bold'))
    td_draw_cat_tabs(cv, _dcat, 744, 774, 24, 1216)
    td_draw_scrollbar(cv, _ms, _sc, 176, 592)
    td_search_draw(cv, T, 'deck')


def td_open_prestart(T, **kw):
    td_ensure_prog()
    T['pending_start'] = dict(kw)
    T['deck_from'] = 'prestart'
    T['deck_cat'] = '全部'
    T['deck_scroll'] = 0
    T['deck_msg'] = None
    T['deck_q'] = ''
    T['screen'] = 'deck'
    T['last'] = time.time()
    td_snd('click', 0.02)
    td_draw_deck(T)


def td_draw_settings(T):
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#0d1a24', outline='')
    cv.create_rectangle(0, 0, TD_W, 180, fill='#16324a', outline='')
    cv.create_text(620, 72, text='塔 防 设 置', fill='#ffe27a', font=('Microsoft YaHei', 42, 'bold'))
    cv.create_text(620, 134, text='游戏体验开关 · 修改立即生效并随进度保存', fill='#9fc3f0', font=('Microsoft YaHei', 12))
    rows = [('sfx', '音效开关', '射击、爆炸、建造、波次与胜负提示音', 196), ('dmgnum', '伤害跳字开关', '命中敌人时飘出伤害数字（连击自动合并）', 320), ('lite', '画面减负模式', '隐藏满血血条、护盾光环与装饰圈，关闭跳字', 444)]
    for key, label, desc, yy in rows:
        on = td_set_get(key) > 0
        cv.create_rectangle(340, yy, 900, yy + 110, fill='#142232', outline=('#c9a25a' if (key == 'lite' and on) else '#3a5270'), width=2)
        cv.create_text(380, yy + 34, anchor='w', text=label, fill='#eaf4ff', font=('Microsoft YaHei', 19, 'bold'))
        cv.create_text(380, yy + 74, anchor='w', text=desc, fill='#9fc3f0', font=('Microsoft YaHei', 10 if key == 'lite' else 11))
        cv.create_rectangle(730, yy + 28, 870, yy + 82, fill=('#2f8a52' if on else '#5a2a2a'), outline=('#9be37a' if on else '#c07070'), width=3)
        cv.create_text(800, yy + 55, text=('开' if on else '关'), fill='#ffffff', font=('Microsoft YaHei', 18, 'bold'))
        cv.create_text(690, yy + 55, anchor='e', text=('已开启' if on else '已关闭'), fill=('#8fe37a' if on else '#ff9a8a'), font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(480, 610, 760, 666, fill='#1f3348', outline='#5b7b99', width=2)
    cv.create_text(620, 638, text='返回主页', fill='#dfe8f2', font=('Microsoft YaHei', 16, 'bold'))
    cv.create_text(620, 712, text='画面减负开启后仍保留受击血条、护盾条与波次提示 · 设置随进度保存', fill='#6f8298', font=('Microsoft YaHei', 10))



def td_synth_cell(idx, side=0, sc=0):
    return 26 + (int(idx) % 5) * 148, 176 + (int(idx) // 5) * 84


def td_synth_cards(T):
    _cat = T.get('synth_cat', '全部') or '全部'
    if _cat != '全部' and _cat in TD_CATS:
        return [k for k in TD_CARDS_ORDER if td_cat_of(k) == _cat]
    return list(TD_CARDS_ORDER)


def td_draw_synth(T):
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    td_ensure_prog()
    pk = td_synth_pick_list(T)
    _cat = T.get('synth_cat', '全部') or '全部'
    if _cat != '全部' and _cat not in TD_CATS:
        _cat = '全部'
        T['synth_cat'] = '全部'
    _cards = td_synth_cards(T)
    _pages = max(1, (len(_cards) + 29) // 30)
    _pg = max(0, min(_pages - 1, int(T.get('synth_page', 0) or 0)))
    T['synth_page'] = _pg
    _page_cards = _cards[_pg * 30:_pg * 30 + 30]
    _adv = bool(int(T.get('synth_mode', 0) or 0))
    _fd = td_funds_get()
    cv.create_rectangle(0, 0, TD_W, 74, fill='#0b1219', outline='')
    cv.create_text(30, 37, anchor='w', text='碎 片 合 成 · 三合一工坊', fill='#ffe27a', font=('Microsoft YaHei', 24, 'bold'))
    cv.create_rectangle(1030, 19, 1210, 57, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1120, 38, text='返回主页', fill='#ffd6cf', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_text(620, 98, text='当前碎片总数 %d 张 · 经费 %d · 任选 3 张碎片合成 1 张新碎片（普通免费 / 高级 80 经费）' % (td_shard_total(), _fd), fill='#9fc3f0', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(18, 116, 770, 708, fill='#16232f', outline='#3a5270', width=2)
    cv.create_rectangle(782, 116, 1202, 708, fill='#16232f', outline='#3a5270', width=2)
    td_draw_cat_tabs(cv, _cat, 120, 144, 26, 756)
    cv.create_text(32, 161, anchor='w', text='① 持有碎片（点击加入材料槽 · 最多 3 张）', fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(616, 148, 648, 174, fill='#243447', outline='#5b6f86')
    cv.create_text(632, 161, text='◀', fill='#dfe8f2', font=('Microsoft YaHei', 9, 'bold'))
    cv.create_text(682, 161, text='%d/%d页' % (_pg + 1, _pages), fill='#9fc3f0', font=('Microsoft YaHei', 8, 'bold'))
    cv.create_rectangle(716, 148, 748, 174, fill='#243447', outline='#5b6f86')
    cv.create_text(732, 161, text='▶', fill='#dfe8f2', font=('Microsoft YaHei', 9, 'bold'))
    if not _page_cards:
        cv.create_text(394, 420, text='该分类暂无碎片', fill='#7f93aa', font=('Microsoft YaHei', 13, 'bold'))
    for i, kind in enumerate(_page_cards):
        x0, y0 = td_synth_cell(i)
        D = TD_DEFS[kind]
        r = TD_RARITY.get(kind, 1)
        rc = TD_RARITY_COL[r]
        cnt = td_shard_get(kind)
        sel = pk.count(kind)
        avail = cnt - sel
        ok = cnt > 0
        bg = rc if ok else '#182632'
        cv.create_rectangle(x0, y0, x0 + 136, y0 + 78, fill=bg, outline=('#ffe27a' if sel > 0 else ('#ffffff' if ok else '#34495c')), width=(3 if sel > 0 else (2 if ok else 1)))
        td_draw_card_icon_skinned(cv, kind, x0 + 23, y0 + 40, 0.82, not ok)
        cv.create_text(x0 + 44, y0 + 14, anchor='w', text=D['name'], fill=('#0b1620' if ok else '#7f93aa'), font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(x0 + 44, y0 + 33, anchor='w', text='持有 ×%d' % cnt, fill=('#1d3345' if ok else '#6f8398'), font=('Microsoft YaHei', 8, 'bold'))
        if sel > 0:
            cv.create_text(x0 + 131, y0 + 13, anchor='e', text='已选%d' % sel, fill='#3a2200', font=('Microsoft YaHei', 7, 'bold'))
        if not ok:
            bt = '暂无碎片'
            btc = '#6f8398'
        elif avail <= 0:
            bt = '已全部选入'
            btc = '#3a2200'
        else:
            bt = ('再点选 +1' if sel > 0 else '点选加入材料')
            btc = '#0b4a2b'
        cv.create_text(x0 + 48, y0 + 54, anchor='w', text=bt, fill=btc, font=('Microsoft YaHei', 8, 'bold'))
        cv.create_text(x0 + 128, y0 + 66, anchor='e', text=TD_CAT_SHORT.get(td_cat_of(kind), '其他'), fill=('#1d3345' if ok else '#6f8398'), font=('Microsoft YaHei', 7, 'bold'))
    cv.create_text(796, 136, anchor='w', text='② 材料槽（3 张）· 点槽位移除', fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_text(1188, 136, anchor='e', text='已选 %d/3' % len(pk), fill=('#8fe3a0' if len(pk) == 3 else '#9fc3f0'), font=('Microsoft YaHei', 8, 'bold'))
    for si in range(TD_SYNTH_COST):
        sx = 794 + si * 136
        sy = 152
        if si < len(pk):
            kind = pk[si]
            r = TD_RARITY.get(kind, 1)
            rc = TD_RARITY_COL[r]
            cv.create_rectangle(sx, sy, sx + 124, sy + 92, fill=rc, outline='#ffffff', width=2)
            td_draw_card_icon_skinned(cv, kind, sx + 27, sy + 46, 0.9, False)
            cv.create_text(sx + 52, sy + 28, anchor='w', text='%s·%s' % (TD_RARITY_NAMES[r], TD_SHARD_SHORT[kind]), fill='#0b1620', font=('Microsoft YaHei', 9, 'bold'))
            cv.create_text(sx + 52, sy + 52, anchor='w', text='碎片 ×1', fill='#1d3345', font=('Microsoft YaHei', 8, 'bold'))
            cv.create_text(sx + 62, sy + 74, text='点击移除', fill='#0b4a2b', font=('Microsoft YaHei', 7, 'bold'))
        else:
            cv.create_rectangle(sx, sy, sx + 124, sy + 92, fill='#142230', outline='#34495c', width=2, dash=(5, 3))
            cv.create_text(sx + 62, sy + 46, text='空槽 %d' % (si + 1), fill='#5b7188', font=('Microsoft YaHei', 11, 'bold'))
    for _mi, (_ml, _bx0, _bx1) in enumerate((('普通合成 · 免费', 794, 986), ('高级合成 · 80经费', 990, 1186))):
        _on = (_mi == 1) == _adv
        cv.create_rectangle(_bx0, 252, _bx1, 280, fill=('#4a3a1c' if _on else '#16283a'), outline=('#ffe27a' if _on else '#3a5270'), width=(2 if _on else 1))
        cv.create_text((_bx0 + _bx1) / 2.0, 266, text=_ml, fill=('#fff2b8' if _on else '#9fc3f0'), font=('Microsoft YaHei', 10, 'bold'))
    cv.create_text(796, 294, anchor='w', text='③ 本次合成概率（%s模式 · 由材料品质决定）' % ('高级' if _adv else '普通'), fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    full = len(pk) == TD_SYNTH_COST
    if full:
        probs = td_synth_probs(pk, adv=_adv)
        for ri in range(5):
            r = ri + 1
            rc = TD_RARITY_COL[r]
            yy = 322 + ri * 27
            p = probs[ri]
            cv.create_text(808, yy, anchor='w', text=TD_RARITY_NAMES[r], fill=rc, font=('Microsoft YaHei', 10, 'bold'))
            cv.create_rectangle(844, yy - 8, 1070, yy + 8, fill='#0d1620', outline='#2c3d50')
            if p > 0.0001:
                cv.create_rectangle(846, yy - 6, 846 + max(2, int(222 * p)), yy + 6, fill=rc, outline='')
            cv.create_text(1080, yy, anchor='w', text='%d%%' % int(round(p * 100.0)), fill='#eaf4ff', font=('Microsoft YaHei', 10, 'bold'))
        cv.create_text(796, 462, anchor='w', text='高品质（紫/橙）合计概率：%d%%' % int(round((probs[3] + probs[4]) * 100.0)), fill='#ffd35a', font=('Microsoft YaHei', 9, 'bold'))
    else:
        cv.create_rectangle(794, 304, 1190, 448, fill='#142230', outline='#2c3d50', width=1, dash=(5, 3))
        cv.create_text(992, 336, text='选满 3 张材料后显示本次概率', fill='#cfe4ff', font=('Microsoft YaHei', 12, 'bold'))
        cv.create_text(992, 368, text='普通：材料品质越高，紫/橙碎片概率越高', fill='#8fd0a0', font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(992, 398, text='高级：额外消耗 80 经费，紫/橙概率大幅提升', fill='#ffd35a', font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(992, 426, text='例：全白普通 0% 紫橙 · 全白高级约 24% 紫橙', fill='#9fc3f0', font=('Microsoft YaHei', 8))
        cv.create_text(796, 462, anchor='w', text='结果随机：先按品质概率抽稀有度，再随机对应设施', fill='#7f93aa', font=('Microsoft YaHei', 8))
    cv.create_text(796, 478, anchor='w', text='白<绿<蓝<紫<橙；高级模式提升高品质概率但需消耗经费', fill='#9fc3f0', font=('Microsoft YaHei', 8))
    _can = full and ((not _adv) or _fd >= TD_SYNTH_ADV_COST)
    if full:
        _btntxt = ('高 级 合 成（3 张 + 80 经费）' if _adv else '随 机 合 成（消耗 3 张）')
        if _adv and _fd < TD_SYNTH_ADV_COST:
            _btntxt = '高级合成经费不足（需 %d 经费）' % TD_SYNTH_ADV_COST
    else:
        _btntxt = '还需 %d 张材料' % (TD_SYNTH_COST - len(pk))
    cv.create_rectangle(800, 490, 1184, 556, fill=('#2f7a5a' if _can else '#243447'), outline=('#8fe3a0' if _can else '#4a5f76'), width=2)
    cv.create_text(992, 523, text=_btntxt, fill=('#eafff6' if _can else '#8a97a6'), font=('Microsoft YaHei', 12, 'bold'))
    cv.create_rectangle(916, 570, 1068, 604, fill='#243447', outline='#5b6f86', width=1)
    cv.create_text(992, 587, text='清空材料', fill=('#dfe8f2' if pk else '#6f8298'), font=('Microsoft YaHei', 10, 'bold'))
    cv.create_text(992, 626, text='左侧卡片可重复点选 · 滚轮或 ◀▶ 翻页 · 点击分类筛选', fill='#9fc3f0', font=('Microsoft YaHei', 8))
    if T.get('synth_last') in TD_CARDS:
        lk = T['synth_last']
        cv.create_text(992, 652, text='上次获得：%s·%s' % (TD_RARITY_NAMES[TD_RARITY[lk]], TD_SHARD_SHORT[lk]), fill=TD_RARITY_COL[TD_RARITY[lk]], font=('Microsoft YaHei', 9, 'bold'))
    cv.create_rectangle(0, 708, TD_W, TD_H, fill='#101822', outline='')
    _msg = T.get('synth_msg')
    if _msg:
        _txt, _col = _msg if isinstance(_msg, tuple) else (_msg, '#8fe3a0')
        cv.create_text(620, 728, text=_txt, fill=_col, font=('Microsoft YaHei', 11, 'bold'))
    cv.create_text(620, 754, text='规则：任选 3 张碎片随机合成 1 张新碎片（可重复选同种）· 普通免费；高级消耗 80 经费，紫/橙概率显著提高', fill='#8fd0a0', font=('Microsoft YaHei', 8))


def td_draw_home(T):
    cv = T['cv']
    cv.delete('all')
    td_ensure_prog()
    _wd = td_world_clamp(G.get('td_world', 0))
    _wdef = TD_WORLD_DEFS[_wd]
    _di = td_diff_idx()
    _dinfo = TD_DIFFS[_di]
    _mx = td_max_level(_di)
    _cl = td_world_prog_raw(_di)[_wd]
    _unl = min(_mx, _cl + 1)
    _rkind = _wdef['reward']
    _rname = TD_DEFS[_rkind]['name']
    _rcol = TD_RARITY_COL.get(TD_RARITY.get(_rkind, 1), '#ffd35a')
    _rgot = td_world_reward_claimed(_wd, _di)
    _lp = _wdef['lawn']
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#0d1a24', outline='')
    cv.create_rectangle(0, 0, TD_W, 300, fill=_wdef['hdr'], outline='')
    cv.create_oval(1050, 30, 1170, 150, fill='#f7c948', outline='#ffe9a0', width=4)
    for i in range(5):
        cv.create_oval(1000 + i * 8, 52 + i * 12, 1050 + i * 8, 86 + i * 12, fill='#f7c948', outline='')
    cv.create_polygon(0, 300, 0, 240, 180, 190, 360, 250, 560, 170, 780, 245, 980, 185, 1240, 250, 1240, 300, fill=_wdef['hill'], outline='')
    for r in range(TD_ROWS):
        y0 = 300 + r * 96
        col = ((_lp[0], _lp[1]) if r % 2 == 0 else (_lp[2], _lp[3]))
        cv.create_rectangle(0, y0, TD_W, y0 + 96, fill=col[0], outline='')
        for c in range(12):
            if (r + c) % 2 == 0:
                cv.create_rectangle(c * 108, y0, c * 108 + 108, y0 + 96, fill=col[1], outline='')
    cv.create_text(620, 82, text='塔 防 防 线', fill='#ffe27a', font=('Microsoft YaHei', 54, 'bold'))
    cv.create_text(620, 142, text='烽火江山 · PVZ式升阶塔防', fill='#cfe4ff', font=('Microsoft YaHei', 17, 'bold'))
    cv.create_text(620, 174, text='%d 种防御卡 · 10 时空 × 25 关（简单/困难/专家）· 副本挑战 · 设施产出军费 · 图鉴升阶' % len(TD_CARDS), fill='#9fc3f0', font=('Microsoft YaHei', 11))
    cv.create_rectangle(236, 202, 446, 250, fill='#1f3348', outline='#5b7b99', width=2)
    cv.create_text(341, 226, text='◀ 上一时空', fill='#ffe2a0', font=('Microsoft YaHei', 13, 'bold'))
    cv.create_text(620, 217, text='第 %d / %d 时空 · %s' % (_wd + 1, TD_WORLDS, _wdef['name']), fill='#ffffff', font=('Microsoft YaHei', 18, 'bold'))
    cv.create_text(620, 239, text='%s · %s · 特殊敌军：%s' % (_wdef['sub'], _wdef['desc'], TD_ENEMIES[td_world_special(_wd)]['name']), fill='#b8d4ee', font=('Microsoft YaHei', 8, 'bold'))
    cv.create_rectangle(794, 202, 1004, 250, fill='#1f3348', outline='#5b7b99', width=2)
    cv.create_text(899, 226, text='下一时空 ▶', fill='#ffe2a0', font=('Microsoft YaHei', 13, 'bold'))
    cv.create_rectangle(340, 257, 900, 292, fill='#10202e', outline=_rcol, width=1)
    _diffword = td_diff_word(_di)
    _mcnt = td_expert_medal_count()
    _mtxt = ' · 专家勋章 %d/%d' % (_mcnt, TD_WORLDS) + (' · 称号：时空统帅' if _mcnt >= TD_WORLDS else '')
    if _rgot:
        cv.create_text(620, 268, text='第12关%s奖励：%s（已领取）%s' % (_diffword, _rname, _mtxt), fill='#8fe37a', font=('Microsoft YaHei', 8, 'bold'))
    else:
        cv.create_text(620, 268, text='第12关%s奖励：%s（未领取 · 已通关 %d/%d）%s' % (_diffword, _rname, _cl, _mx, _mtxt), fill=_rcol, font=('Microsoft YaHei', 8, 'bold'))
    _rule = td_world_rule(_wd)
    cv.create_text(620, 283, text='时空特性：%s · %s' % (_rule['name'], _rule['desc']), fill='#ffe6a8', font=('Microsoft YaHei', 8, 'bold'))
    cv.create_text(372, 325, anchor='e', text='主线难度', fill='#cfe4ff', font=('Microsoft YaHei', 9, 'bold'))
    for _dii in (0, 1, 2):
        _dx0, _dx1 = ((390, 580) if _dii == 0 else ((595, 785) if _dii == 1 else (800, 990)))
        _dact = (_dii == _di)
        _dfill = ('#2f6a3c' if _dii == 0 else ('#7a3024' if _dii == 1 else '#4a2b70')) if _dact else '#152536'
        _dout = ('#9be37a' if _dii == 0 else ('#ffb066' if _dii == 1 else '#d9a2ff')) if _dact else '#3a5270'
        cv.create_rectangle(_dx0, 306, _dx1, 344, fill=_dfill, outline=_dout, width=(3 if _dact else 2))
        cv.create_text((_dx0 + _dx1) / 2, 325, text=('简单 · 敌军1阶' if _dii == 0 else ('困难 · 敌军2-4阶' if _dii == 1 else '专家 · 敌军6-8阶')), fill=('#ffffff' if _dact else '#9fc3f0'), font=('Microsoft YaHei', 10, 'bold'))
    # showcase soldiers standing on lawn
    demo = [('mg', 0.2), ('mortar', 0.5), ('sniper', 0.8), ('rifle', 1.1), ('dao', 1.4), ('warship', 1.7), ('mg', 2.0)]
    for i, (tp, ph) in enumerate(demo):
        yy = 470 + math.sin(T['t'] * 2.0 + ph) * 5
        td_draw_soldier(cv, 180 + i * 150, yy, tp, 'P' if i % 2 == 0 else 'E', 3.0, 1 if i % 2 == 0 else -1, False)
    _sel = max(1, min(int(T.get('sel_level', _unl)), _unl, _mx))
    T['sel_level'] = _sel
    cv.create_rectangle(458, 506, 510, 548, fill='#1f3348', outline='#5b7b99')
    cv.create_text(484, 527, text='◀', fill='#ffe2a0', font=('Microsoft YaHei', 16, 'bold'))
    cv.create_text(620, 527, text='第 %d 关 / 共 %d 关' % (_sel, _mx), fill='#ffffff', font=('Microsoft YaHei', 17, 'bold'))
    cv.create_rectangle(730, 506, 782, 548, fill='#1f3348', outline='#5b7b99')
    cv.create_text(756, 527, text='▶', fill='#ffe2a0', font=('Microsoft YaHei', 16, 'bold'))
    cv.create_rectangle(430, 560, 810, 636, fill='#2f8a52', outline='#9be37a', width=4)
    cv.create_text(620, 598, text='开 始 防 守', fill='#ffffff', font=('Microsoft YaHei', 28, 'bold'))
    _ebest = max(0, int(G.get('td_endless_best', 0) or 0))
    cv.create_rectangle(30, 656, 430, 710, fill='#5a2a3a', outline='#ff9ab0', width=3)
    cv.create_text(230, 675, text='无 尽 试 炼', fill='#ffe4ec', font=('Microsoft YaHei', 18, 'bold'))
    cv.create_text(230, 697, text=('最高纪录 %d 波 · 中后期挑战' % _ebest) if _ebest > 0 else '无波次上限 · 中后期挑战', fill='#ffc2d2', font=('Microsoft YaHei', 8, 'bold'))
    cv.create_rectangle(470, 656, 770, 710, fill='#c9862e', outline='#ffe2a0', width=3)
    cv.create_text(620, 683, text='图 鉴', fill='#fff6dc', font=('Microsoft YaHei', 22, 'bold'))
    cv.create_rectangle(810, 656, 1040, 710, fill='#4a2f6b', outline='#c9a2ff', width=3)
    cv.create_text(925, 683, text='副 本 挑 战', fill='#f3e8ff', font=('Microsoft YaHei', 18, 'bold'))
    cv.create_rectangle(30, 20, 170, 56, fill='#1f3348', outline='#5b7b99')
    cv.create_text(100, 38, text='返回主界面', fill='#dfe8f2', font=('Microsoft YaHei', 11, 'bold'))
    _son = td_set_get('sfx') > 0
    cv.create_rectangle(190, 16, 380, 52, fill=('#245a3c' if _son else '#3a2a2a'), outline=('#6fb39f' if _son else '#a05050'), width=2)
    cv.create_text(285, 34, text=('音效：开' if _son else '音效：关'), fill=('#eafff6' if _son else '#ffd6cf'), font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(392, 16, 500, 52, fill='#1f3348', outline='#5b7b99', width=2)
    cv.create_text(446, 34, text='设置', fill='#dfe8f2', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(540, 16, 748, 52, fill='#1a2633', outline='#c9a25a', width=2)
    cv.create_text(644, 34, text='经费 %d' % td_funds_get(), fill='#ffe27a', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(764, 16, 926, 52, fill='#5b3688', outline='#c9a2ff', width=2)
    cv.create_text(845, 34, text='抽 奖', fill='#f3e8ff', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(942, 16, 1104, 52, fill='#2a6b7a', outline='#8fe3f0', width=2)
    cv.create_text(1023, 34, text='商 店', fill='#eafffb', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(1120, 16, 1224, 52, fill='#7a4a1a', outline='#ffd35a', width=2)
    cv.create_text(1172, 34, text='合 成', fill='#fff2d0', font=('Microsoft YaHei', 11, 'bold'))
    tot = sum(td_level(k) for k in TD_CARDS)
    cv.create_text(620, 730, text='%s %s 已通关 %d/%d 关 · 开局军费 %d（基础 %d/%d）· 碎片总数 %d · 永久升阶总星数 %d/%d' % (_dinfo['name'], _wdef['name'], _cl, _mx, td_start_gold() + td_world_gold_bonus(_wd), td_start_gold(), TD_START_GOLD_CAP, td_shard_total(), tot, len(TD_CARDS) * TD_MAXSTAR), fill='#c9a25a', font=('Microsoft YaHei', 9, 'bold'))
    if T.get('home_msg'):
        cv.create_text(620, 748, text=T['home_msg'], fill='#ffd884', font=('Microsoft YaHei', 9, 'bold'))
    cv.create_text(620, 764, text='10 时空 × 25 关（简单/困难）+ 专家 12 关（6-8阶狂暴 · 首通专家勋章+300经费）· 每时空第12关奖励防御设施 · 4 副本 × 3 层 · 无尽试炼 · 设置可开画面减负', fill='#8fd0a0', font=('Microsoft YaHei', 8))


def td_draw_gacha(T):
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    cv.create_rectangle(0, 0, TD_W, 74, fill='#0b1219', outline='')
    cv.create_text(30, 37, anchor='w', text='经 费 抽 奖', fill='#ffe27a', font=('Microsoft YaHei', 24, 'bold'))
    cv.create_rectangle(1030, 19, 1210, 57, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1120, 38, text='返回主页', fill='#ffd6cf', font=('Microsoft YaHei', 11, 'bold'))
    td_ensure_prog()
    _fd = td_funds_get()
    cv.create_text(620, 104, text='当前经费：%d' % _fd, fill='#ffe27a', font=('Microsoft YaHei', 18, 'bold'))
    cv.create_rectangle(180, 132, 580, 222, fill=('#5b3688' if _fd >= TD_GACHA_COST else '#2c2c34'), outline=('#c9a2ff' if _fd >= TD_GACHA_COST else '#555566'), width=2)
    cv.create_text(380, 162, text='单 抽', fill=('#f3e8ff' if _fd >= TD_GACHA_COST else '#888899'), font=('Microsoft YaHei', 20, 'bold'))
    cv.create_text(380, 196, text='%d 经费 · 随机设施碎片' % TD_GACHA_COST, fill='#bfa8d8', font=('Microsoft YaHei', 10))
    cv.create_rectangle(660, 132, 1060, 222, fill=('#5b3688' if _fd >= TD_GACHA_TEN_COST else '#2c2c34'), outline=('#c9a2ff' if _fd >= TD_GACHA_TEN_COST else '#555566'), width=2)
    cv.create_text(860, 162, text='十 连 抽', fill=('#f3e8ff' if _fd >= TD_GACHA_TEN_COST else '#888899'), font=('Microsoft YaHei', 20, 'bold'))
    cv.create_text(860, 196, text='%d 经费 · 9折 · 必得10次奖励' % TD_GACHA_TEN_COST, fill='#bfa8d8', font=('Microsoft YaHei', 10))
    cv.create_rectangle(70, 244, 1170, 706, fill='#16232f', outline='#3a5270', width=2)
    res = T.get('gacha_res') or []
    if not res:
        cv.create_text(620, 420, text='点击上方按钮消耗经费抽奖', fill='#6f879c', font=('Microsoft YaHei', 16, 'bold'))
        cv.create_text(620, 460, text='可获得各种防御设施的专属碎片（1~10 枚）', fill='#6f879c', font=('Microsoft YaHei', 11))
    else:
        for i, rw in enumerate(res[:10]):
            col = i % 5
            row = i // 5
            x0 = 96 + col * 212
            y0 = 264 + row * 216
            _grc = TD_RARITY_COL[TD_RARITY[rw['kind']]]
            cv.create_rectangle(x0, y0, x0 + 196, y0 + 196, fill=_grc, outline='#ffffff', width=2)
            cv.create_rectangle(x0 + 160, y0 + 7, x0 + 188, y0 + 27, fill='#0b1219', outline=_grc, width=1)
            cv.create_text(x0 + 174, y0 + 17, text=TD_RARITY_NAMES[TD_RARITY[rw['kind']]], fill=_grc, font=('Microsoft YaHei', 9, 'bold'))
            td_draw_card_icon(cv, rw['kind'], x0 + 98, y0 + 66, 2.0)
            cv.create_text(x0 + 98, y0 + 128, text=TD_SHARDS[rw['kind']], fill='#0b1620', font=('Microsoft YaHei', 11, 'bold'))
            cv.create_text(x0 + 98, y0 + 166, text='×%d' % rw['n'], fill='#0b1620', font=('Microsoft YaHei', 18, 'bold'))
    _m = T.get('gacha_msg')
    if _m:
        cv.create_text(620, 728, text=_m, fill='#8fe3a0', font=('Microsoft YaHei', 12, 'bold'))
    cv.create_text(620, 756, text='经费获取：胜利 +500 · 击杀敌人概率掉经费 · 击退一波 +20 · 抽奖消耗经费', fill='#8fd0a0', font=('Microsoft YaHei', 9))


def td_shop_entries():
    out = []
    for k in TD_CARDS_ORDER:
        for si in range(len(TD_SKINS[k])):
            out.append((k, si))
    return out


def td_shop_total():
    return len(td_shop_upgrade_cards()) + len(td_shop_entries())


def td_shop_cell(i, sc):
    return 20 + (i % 3) * 396, 116 + (i // 3) * 204 - int(sc)


def td_shop_maxscroll():
    rows = (td_shop_total() + 2) // 3
    return max(0, rows * 204 - 588 + 14)


def td_shop_upgrade_cards():
    td_ensure_prog()
    dlv = int(G.get('td_deck_lv', 0) or 0)
    elv = int(G.get('td_energy_lv', 0) or 0)
    cnum = int(G.get('td_carts', 0) or 0)
    slv = td_start_gold_lv()
    _sg = td_start_gold()
    _dcur = td_deck_max()
    _ddesc = ('卡组上限已扩容至 %d 张' % _dcur) if _dcur >= TD_DECK_CAP else ('卡组上限 %d → %d 张' % (_dcur, min(TD_DECK_CAP, _dcur + 1)))
    return [
        {'id': 'deck', 'name': '出战卡槽扩容', 'cur': _dcur, 'max': TD_DECK_CAP, 'step': '每次 +1 张出战卡牌',
         'price': TD_DECK_UP_COST[dlv] if dlv < len(TD_DECK_UP_COST) else 0, 'desc': _ddesc, 'col': '#8fd0ff'},
        {'id': 'energy', 'name': '能量石扩容', 'cur': td_energy_max(), 'max': TD_ENERGY_CAP, 'step': '每次 +1 枚能量石上限',
         'price': TD_ENERGY_UP_COST[elv] if elv < len(TD_ENERGY_UP_COST) else 0, 'desc': '能量石上限 %d → %d 枚' % (td_energy_max(), min(TD_ENERGY_CAP, td_energy_max() + 1)), 'col': '#ffd35a'},
        {'id': 'cart', 'name': '小推车', 'cur': cnum, 'max': TD_CART_CAP, 'step': '永久拥有 · 每辆守住一整行',
         'price': TD_CART_UP_COST[cnum] if cnum < len(TD_CART_UP_COST) else 0, 'desc': '再买 1 辆小推车（当前 %d 辆）' % cnum, 'col': '#ff9a6a'},
        {'id': 'startgold', 'name': '初始军费升级', 'cur': _sg, 'max': TD_START_GOLD_CAP, 'step': '每局开局军费提升',
         'price': TD_START_GOLD_UP_COST[slv] if slv < len(TD_START_GOLD_UP_COST) else 0,
         'desc': ('每局初始军费已达上限 %d' % TD_START_GOLD_CAP) if _sg >= TD_START_GOLD_CAP else ('每局初始军费 %d → %d' % (_sg, TD_START_GOLD_TIERS[min(len(TD_START_GOLD_TIERS) - 1, slv + 1)])), 'col': '#ffe27a'},
    ]


def td_shop_do_upgrade(T, uid):
    td_ensure_prog()
    cards = {c['id']: c for c in td_shop_upgrade_cards()}
    c = cards.get(uid)
    if c is None:
        return False
    if c['cur'] >= c['max']:
        T['shop_msg'] = '%s 已达上限（%d）' % (c['name'], c['max'])
        td_snd('click', 0.05)
        td_draw_shop(T)
        return False
    if td_funds_get() < c['price']:
        T['shop_msg'] = '经费不足：需要 %d 经费（当前 %d）' % (c['price'], td_funds_get())
        td_draw_shop(T)
        return False
    td_funds_add(-c['price'])
    if uid == 'deck':
        G['td_deck_lv'] = int(G.get('td_deck_lv', 0) or 0) + 1
        T['shop_msg'] = '扩容成功：出战卡牌上限提升至 %d 张（剩余经费 %d）' % (td_deck_max(), td_funds_get())
    elif uid == 'energy':
        G['td_energy_lv'] = int(G.get('td_energy_lv', 0) or 0) + 1
        T['shop_msg'] = '扩容成功：能量石上限提升至 %d 枚（剩余经费 %d）' % (td_energy_max(), td_funds_get())
    elif uid == 'startgold':
        G['td_start_lv'] = min(len(TD_START_GOLD_TIERS) - 1, int(G.get('td_start_lv', 0) or 0) + 1)
        T['shop_msg'] = '升级成功：每局初始军费提升至 %d（剩余经费 %d）' % (td_start_gold(), td_funds_get())
    else:
        G['td_carts'] = int(G.get('td_carts', 0) or 0) + 1
        T['shop_msg'] = '购买成功：小推车 %d 辆，下次开局生效（剩余经费 %d）' % (td_cart_max(), td_funds_get())
    td_snd('win', 0.15)
    td_draw_shop(T)
    return True


def td_draw_shop_upgrade_card(cv, cx, cy, c, fd):
    full = c['cur'] >= c['max']
    kc = c['col']
    cv.create_rectangle(cx, cy, cx + 386, cy + 196, fill=('#163a32' if full else '#16232f'), outline=(kc if full else '#3a5270'), width=2)
    cv.create_rectangle(cx, cy, cx + 386, cy + 32, fill='#1f3348', outline='')
    cv.create_text(cx + 10, cy + 16, anchor='w', text=c['name'], fill=kc, font=('Microsoft YaHei', 12, 'bold'))
    cv.create_text(cx + 376, cy + 16, anchor='e', text='当前 %d/%d · %s' % (c['cur'], c['max'], c['step']), fill=('#eafff6' if full else '#9fc3f0'), font=('Microsoft YaHei', 8, 'bold'))
    ix, iy = cx + 61, cy + 91
    cv.create_oval(cx + 14, cy + 44, cx + 108, cy + 138, fill='#0d1a24', outline=kc, width=2, dash=(5, 3))
    if c['id'] == 'deck':
        for _j in range(3):
            cv.create_rectangle(ix - 28 + _j * 10, iy - 26 + _j * 8, ix + 4 + _j * 10, iy + 10 + _j * 8, fill='#244a6e', outline=kc, width=2)
        cv.create_text(ix + 20, iy - 18, text='+', fill='#ffe27a', font=('Microsoft YaHei', 18, 'bold'))
    elif c['id'] == 'energy':
        cv.create_oval(ix - 20, iy - 20, ix + 20, iy + 20, fill='#d99a1f', outline='#fff2b8', width=3)
        cv.create_oval(ix - 12, iy - 12, ix + 12, iy + 12, fill='#ffd35a', outline='#fff6c8')
        cv.create_text(ix, iy, text='能', fill='#6b3d00', font=('Microsoft YaHei', 15, 'bold'))
        cv.create_text(ix + 26, iy - 16, text='+1', fill='#ffe27a', font=('Microsoft YaHei', 11, 'bold'))
    elif c['id'] == 'cart':
        cv.create_rectangle(ix - 24, iy - 14, ix + 16, iy + 6, fill='#b9442c', outline='#ffd6a0', width=2)
        cv.create_rectangle(ix + 14, iy - 10, ix + 26, iy + 4, fill='#9aa6b2', outline='#3a4a5a')
        for _wx in (-14, 8):
            cv.create_oval(ix + _wx - 8, iy + 3, ix + _wx + 8, iy + 19, fill='#1a222c', outline='#9aa6b2', width=2)
        cv.create_text(ix - 4, iy - 4, text='车', fill='#fff2c8', font=('Microsoft YaHei', 8, 'bold'))
    else:
        cv.create_oval(ix - 24, iy - 24, ix + 24, iy + 24, fill='#d99a1f', outline='#fff2b8', width=3)
        cv.create_oval(ix - 15, iy - 15, ix + 15, iy + 15, fill='#ffd35a', outline='#fff6c8')
        cv.create_text(ix, iy, text='金', fill='#6b3d00', font=('Microsoft YaHei', 14, 'bold'))
        cv.create_text(ix + 28, iy - 18, text='+', fill='#ffe27a', font=('Microsoft YaHei', 14, 'bold'))
    cv.create_text(cx + 120, cy + 54, anchor='w', text=c['desc'], fill='#bfe4ff', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_text(cx + 120, cy + 80, anchor='w', text=('已永久生效' if full else '使用经费永久购买'), fill=kc, font=('Microsoft YaHei', 9))
    cv.create_text(cx + 120, cy + 104, anchor='w', text=('开局自动携带 · 立即保存' if c['id'] == 'cart' else ('下局开局生效 · 立即保存' if c['id'] == 'startgold' else '购买后立即生效')), fill='#7f93aa', font=('Microsoft YaHei', 8))
    _can = (not full) and fd >= c['price']
    cv.create_rectangle(cx + 110, cy + 142, cx + 376, cy + 188, fill=('#2a2f38' if full else ('#2f7a5a' if _can else '#243447')), outline=('#6b5a2a' if full else ('#8fe3a0' if _can else '#4a5f76')), width=2)
    _act = ('购买' if c['id'] == 'cart' else ('升级' if c['id'] == 'startgold' else '扩容'))
    _bt = ('已达上限' if full else ('%s · %d 经费' % (_act, c['price'])))
    cv.create_text(cx + 243, cy + 165, text=_bt, fill=('#c9a25a' if full else ('#eafff6' if _can else '#8a97a6')), font=('Microsoft YaHei', 10, 'bold'))


def td_draw_shop(T):
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    td_ensure_prog()
    _fd = td_funds_get()
    _ms = td_shop_maxscroll()
    _sc = max(0, min(_ms, int(T.get('shop_scroll', 0))))
    T['shop_scroll'] = _sc
    entries = td_shop_entries()
    ups = td_shop_upgrade_cards()
    _nu = len(ups)
    total = _nu + len(entries)
    for i in range(total):
        cx, cy = td_shop_cell(i, _sc)
        if cy + 196 < 112 or cy > 706:
            continue
        if i < _nu:
            td_draw_shop_upgrade_card(cv, cx, cy, ups[i], _fd)
            continue
        kind, si = entries[i - _nu]
        D = TD_DEFS[kind]
        SK = TD_SKINS[kind][si]
        kc = SK['col']
        owned = td_skin_owned(kind, si)
        worn = td_skin_worn_idx(kind) == si
        _ef = SK.get('eff') or {}
        _tag = ('大招强化' if _ef.get('ult_dmg', 1.0) > 1.001 else ('产出强化' if ('prod' in _ef or 'pspd' in _ef) else ('普攻强化' if ('dmg' in _ef or 'spd' in _ef or 'range' in _ef) else ('耐久强化' if 'hp' in _ef else '辅助强化'))))
        _src = TD_RARITY_COL[TD_RARITY[kind]]
        cv.create_rectangle(cx, cy, cx + 386, cy + 196, fill=td_col_mix(_src, '#5a6670', 0.45 if not owned else 0.0), outline=(kc if owned else '#cbd8e4'), width=(3 if worn else 2))
        cv.create_rectangle(cx, cy, cx + 386, cy + 32, fill=td_col_mix(_src, '#0b1219', 0.16), outline='')
        cv.create_text(cx + 10, cy + 16, anchor='w', text=SK['name'], fill=('#0b1620' if owned else '#1c2a34'), font=('Microsoft YaHei', 12, 'bold'))
        cv.create_text(cx + 376, cy + 16, anchor='e', text='%s卡 · %s · %d/3 %s' % (TD_RARITY_NAMES[TD_RARITY[kind]], D['name'], si + 1, ('已穿戴' if worn else '已拥有') if owned else _tag), fill=('#172833' if owned else '#3c4a55'), font=('Microsoft YaHei', 8, 'bold'))
        cv.create_oval(cx + 14, cy + 44, cx + 108, cy + 138, outline=kc, width=2, dash=(5, 3))
        td_draw_skin_def(cv, kind, cx + 61, cy + 91, False, si)
        cv.create_text(cx + 120, cy + 54, anchor='w', text=SK['desc'], fill='#0f2635', font=('Microsoft YaHei', 10, 'bold'))
        cv.create_text(cx + 120, cy + 80, anchor='w', text=('大招效果强化' if _ef.get('ult_dmg', 1.0) > 1.001 else ('产出增强' if ('prod' in _ef or 'pspd' in _ef) else ('普通攻击增强' if ('dmg' in _ef or 'spd' in _ef or 'range' in _ef) else ('耐久/辅助增强')))), fill='#0d3a28', font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(cx + 120, cy + 104, anchor='w', text='穿戴后在战局与图鉴中展示专属造型', fill='#22343f', font=('Microsoft YaHei', 8))
        _can = (not owned) and _fd >= SK['price']
        cv.create_rectangle(cx + 110, cy + 142, cx + 376, cy + 188, fill=('#3d6a8a' if owned else ('#2f7a5a' if _can else '#243447')), outline=('#8fd0ff' if owned else ('#8fe3a0' if _can else '#4a5f76')), width=2)
        _bt = ('已拥有 · 去图鉴穿戴' if owned else ('购买装扮 · %d 经费' % SK['price']))
        cv.create_text(cx + 243, cy + 165, text=_bt, fill=('#eaf6ff' if owned else ('#eafff6' if _can else '#8a97a6')), font=('Microsoft YaHei', 10, 'bold'))
    # fixed header/footer over scrolled list
    cv.create_rectangle(0, 0, TD_W, 112, fill='#101822', outline='')
    cv.create_rectangle(0, 0, TD_W, 74, fill='#0b1219', outline='')
    cv.create_text(30, 37, anchor='w', text='经 费 商 店 · 强化与装扮（滚动列表）', fill='#ffe27a', font=('Microsoft YaHei', 24, 'bold'))
    cv.create_rectangle(1030, 19, 1210, 57, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1120, 38, text='返回主页', fill='#ffd6cf', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_text(620, 96, text='当前经费：%d · 初始军费 %d/%d · 卡槽 %d/%d · 能量石 %d/%d · 小推车 %d/%d · 滚轮或拖动右侧滑动条浏览' % (_fd, td_start_gold(), TD_START_GOLD_CAP, td_deck_max(), TD_DECK_CAP, td_energy_max(), TD_ENERGY_CAP, td_cart_max(), TD_CART_CAP), fill='#ffe27a', font=('Microsoft YaHei', 10, 'bold'))
    cv.create_rectangle(0, 706, TD_W, TD_H, fill='#101822', outline='')
    td_draw_scrollbar(cv, _ms, _sc, 116, 704)
    _m = T.get('shop_msg')
    if _m:
        cv.create_text(600, 730, text=_m, fill='#8fe3a0', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_text(600, 758, text='共 %d 项（强化 %d + 装扮 %d）· 前 %d 项为永久强化 · 图鉴详情中可穿戴或卸下装扮' % (total, _nu, len(entries), _nu), fill='#8fd0a0', font=('Microsoft YaHei', 8))


def td_scroll_info(T):
    scr = T.get('screen')
    if scr == 'shop':
        return ('shop_scroll', td_shop_maxscroll(), 116, 704, 'shop')
    if scr == 'deck':
        _av = td_deck_filtered(T)
        rows = (len(_av) + TD_DECK_COLS - 1) // TD_DECK_COLS
        return ('deck_scroll', max(0, rows * TD_DECK_RH - 416), 176, 592, 'deck')
    if scr == 'synth':
        _n = len(td_synth_cards(T))
        _pages = max(1, (_n + 29) // 30)
        return ('synth_page', _pages - 1, 0, 1, 'synth')
    if scr == 'codex':
        if T.get('codex_tab', 0) == 1:
            rows = (len(td_enemy_filtered(T)) + 3) // 4
            return ('enemy_scroll', max(0, rows * 334 - 640), 86, 710, 'codex')
        if T.get('codex_tab', 0) == 2:
            rows = (len(td_bld_filtered(T)) + 2) // 3
            return ('bld_scroll', max(0, rows * 176 - 620), 86, 710, 'codex')
        if not T.get('codex_sel'):
            rows = (len(td_codex_cards(T)) + 3) // 4
            return ('codex_scroll', max(0, rows * 318 - 624), 86, 710, 'codex')
    return None


def td_scroll_redraw(T):
    scr = T.get('screen')
    if scr == 'shop':
        td_draw_shop(T)
    elif scr == 'deck':
        td_draw_deck(T)
    elif scr == 'codex':
        td_draw_codex(T)
    elif scr == 'synth':
        td_draw_synth(T)


def td_scroll_by(T, dy):
    info = td_scroll_info(T)
    if not info:
        return
    key, mx = info[0], info[1]
    if key == 'synth_page':
        T[key] = max(0, min(mx, int(T.get(key, 0) or 0) + (-1 if dy < 0 else 1)))
    else:
        T[key] = max(0, min(mx, int(T.get(key, 0) or 0) + int(dy)))
    td_scroll_redraw(T)


def td_wheel(T, delta):
    if not T:
        return
    td_scroll_by(T, delta)


def td_scroll_to(T, y):
    info = td_scroll_info(T)
    if not info:
        return
    key, mx, y0, y1 = info[0], info[1], info[2], info[3]
    if mx <= 0:
        T[key] = 0
    else:
        _th = max(44, int((y1 - y0) * (y1 - y0) / float((y1 - y0) + mx)))
        _fy = max(0.0, min(1.0, (y - y0 - _th / 2.0) / max(1.0, (y1 - y0) - _th)))
        T[key] = int(round(mx * _fy))
    td_scroll_redraw(T)


def td_draw_scrollbar(cv, mx, sc, y0=116, y1=704):
    _th = (y1 - y0) if mx <= 0 else max(44, int((y1 - y0) * (y1 - y0) / float((y1 - y0) + mx)))
    _ty = y0 + (0 if mx <= 0 else int(((y1 - y0) - _th) * sc / float(mx)))
    cv.create_rectangle(1212, y0, 1232, y1 - 2, fill='#0d1620', outline='#2c3d50')
    cv.create_rectangle(1214, _ty, 1230, _ty + _th, fill='#5b7b99', outline='#9fc3f0')
    cv.create_text(1222, y0 - 6, text='▲', fill='#9fc3f0', font=('Microsoft YaHei', 7))
    cv.create_text(1222, y1 + 7, text='▼', fill='#9fc3f0', font=('Microsoft YaHei', 7))


def td_demo_geo(kind):
    i = TD_CARDS_ORDER.index(kind)
    cx = 24 + (i % 4) * 302
    cy = 92 + (i // 4) * 318
    return cx, cy, cx + 58, cy + 48


def td_demo_init(T):
    T['demos'] = {k: {'t': random.random() * 2.0, 'cd': 0.25, 'ult_cd': 1.2, 'flash': 0.0, 'ehit': 0.0, 'shotn': 0, 'projs': [], 'fx': [], 'men': [], 'bhp': 0.8, 'ehp': [100.0, 100.0, 100.0]} for k in TD_CARDS}


def td_can_upgrade(kind):
    lv = td_level(kind)
    if lv >= TD_MAXSTAR:
        return False
    return td_shard_get(kind) >= td_shard_cost(lv)


def td_upgrade_rank(kind):
    try:
        return 0 if td_can_upgrade(kind) else 1
    except Exception:
        return 1


def td_codex_cards(T):
    _cat = T.get('codex_cat', '全部')
    if _cat and _cat != '全部' and _cat in TD_CATS:
        _arr = [k for k in TD_CARDS_ORDER if td_cat_of(k) == _cat]
    else:
        _arr = list(TD_CARDS_ORDER)
    _q = T.get('codex_q') or ''
    if _q.strip():
        _arr = [k for k in _arr if td_search_match(_q, td_fac_hay(k))]
    _pos = {k: i for i, k in enumerate(_arr)}
    _arr.sort(key=lambda k: (td_upgrade_rank(k), _pos.get(k, 0)))
    return _arr


def td_codex_visible(T):
    if T.get('codex_sel'):
        return [T['codex_sel']] if T['codex_sel'] in TD_DEFS else []
    cards = td_codex_cards(T)
    sc = int(T.get('codex_scroll', 0) or 0)
    out = []
    for i, k in enumerate(cards):
        cy = 92 + (i // 4) * 318 - sc
        if cy + 300 >= 86 and cy <= 712:
            out.append(k)
    return out


def td_demo_step(T, dt):
    if not isinstance(T.get('demos'), dict) or set(T['demos'].keys()) != set(TD_CARDS):
        td_demo_init(T)
    _vis = td_codex_visible(T)
    for _rk in _vis:
        if _rk not in T['demos']:
            T['demos'][_rk] = {'t': random.random() * 2.0, 'cd': 0.25, 'ult_cd': 1.2, 'flash': 0.0, 'ehit': 0.0, 'shotn': 0, 'projs': [], 'fx': [], 'men': [], 'bhp': 0.8, 'ehp': [100.0, 100.0, 100.0]}
        kind = td_arch(_rk)
        dm = T['demos'][_rk]
        tx, ty = 30, 56
        ex, ey = 136, 58
        _pv = T.get('demo_preview', {}).get(_rk)
        st = int(_pv) if _pv is not None else td_level(_rk)
        D = TD_DEFS[_rk]
        sm = td_star_mul(max(1, st))
        dm['t'] += dt
        dm['flash'] = max(0.0, dm['flash'] - dt)
        dm['ehit'] = max(0.0, dm['ehit'] - dt)
        ehps = dm.get('ehp')
        if not isinstance(ehps, list) or len(ehps) < 3:
            ehps = dm['ehp'] = [100.0, 100.0, 100.0]
        ehps[0] = max(0.0, float(ehps[0]))
        ehps[1] = max(0.0, float(ehps[1]))
        ehps[2] = max(0.0, float(ehps[2]))
        for f in dm['fx']:
            f['t'] += dt
        dm['fx'] = [f for f in dm['fx'] if f['t'] < f['dur']]
        for p in dm['projs']:
            p['t'] += dt
        landed = [p for p in dm['projs'] if p['t'] >= p['dur']]
        dm['projs'] = [p for p in dm['projs'] if p['t'] < p['dur']]
        for p in landed:
            dm['ehit'] = 0.14
            if p.get('txt'):
                dm['fx'].append({'x': p['x1'], 'y': p['y1'] - 18, 'text': p['txt'], 't': 0.0, 'dur': 0.75, 'col': '#ffe9b0'})
                _dmg = 0.0
                for _w in str(p.get('txt')).replace('-', ' ').split():
                    if _w.isdigit():
                        _dmg = float(_w)
                        break
                if _dmg > 0:
                    _bx = p['x1']
                    _by = p['y1']
                    _bd = math.hypot(_bx - 136, _by - 58)
                    _idx = 0
                    _d1 = math.hypot(_bx - 104, _by - 28)
                    if _d1 < _bd:
                        _idx = 1
                        _bd = _d1
                    _d2 = math.hypot(_bx - 120, _by - 82)
                    if _d2 < _bd:
                        _idx = 2
                        _bd = _d2
                    if _bd <= 26:
                        ehps[_idx] = max(0.0, ehps[_idx] - _dmg)
                        if ehps[_idx] <= 0.0:
                            ehps[_idx] = 100.0
                            dm['ehit'] = 0.3
                            dm['fx'].append({'x': _bx, 'y': _by - 30, 'text': '击倒！重置', 't': 0.0, 'dur': 0.9, 'col': '#ffe27a'})
            if p.get('boom'):
                dm['fx'].append({'boom': True, 'x': p['x1'], 'y': p['y1'], 'r': p.get('boom'), 't': 0.0, 'dur': 0.32})
            if p.get('splash_txt'):
                dm['fx'].append({'x': p['x1'], 'y': p['y1'] - 36, 'text': p['splash_txt'], 't': 0.0, 'dur': 1.0, 'col': '#ffb066'})

        def push(x1, y1, dur, arc, txt, boom=0, beam=False, col=None, splash_txt=None):
            dm['projs'].append({'x0': tx, 'y0': ty - 10, 'x1': x1, 'y1': y1, 't': 0.0, 'dur': dur, 'arc': arc, 'txt': txt, 'boom': boom, 'beam': beam, 'missile': False, 'col': col, 'splash_txt': splash_txt})

        def ftext(x, y, txt, col='#ffe9b0', dur=0.8):
            dm['fx'].append({'x': x, 'y': y, 'text': txt, 't': 0.0, 'dur': dur, 'col': col})

        tgts = [(ex, ey), (104, 28), (120, 82)]
        dm['cd'] -= dt
        dm['ult_cd'] -= dt
        if kind == 'trap':
            if dm['cd'] <= 0:
                dm['cd'] = 1.6
                dm['flash'] = 0.15
                dmg = D['dmg'] * sm * (1.2 if st >= 2 else 1.0) * (1.6 if st >= 5 else 1.0)
                push(ex + random.uniform(-3, 3), ey + random.uniform(-3, 3), 0.18, 0.0, '-%d' % round(dmg), boom=24, col='#ffcf4a', splash_txt='踩中引爆！')
                if st >= 3:
                    ftext(ex - 14, ey - 32, '减速', '#8fe3f0', 0.9)
                if st >= 5:
                    ftext(ex - 10, ey - 44, '冰冻', '#8fe3f0', 0.9)
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                push(ex, ey, 0.22, 0.0, '-%d' % round(D['dmg'] * sm * 2.6), boom=30, col='#ffcf4a', splash_txt='定点爆破')
                ftext(86, 18, '定点爆破！', '#ffcf4a', 0.9)
        elif kind == 'onegun':
            if dm['cd'] <= 0:
                dm['cd'] = 2.0
                dm['flash'] = 0.16
                dmg = D['dmg'] * sm * (1.25 if st >= 2 else 1.0) * (1.6 if st >= 5 else 1.0)
                push(ex, ey, 0.42, 0.0, '-%d' % round(dmg), boom=26, col='#ff5a4a', splash_txt='重炮轰击！')
                if st >= 3:
                    push(104, 28, 0.52, 0.0, '-%d' % round(dmg * 0.55), boom=20, col='#ff5a4a')
                if st >= 5:
                    push(120, 82, 0.58, 0.0, '-%d' % round(dmg * 0.55), boom=20, col='#ff5a4a')
                    ftext(120, 52, '冰冻', '#8fe3f0', 0.8)
                if st >= 2:
                    ftext(70, 22, '范围强化', '#ffcf4a', 0.7)
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 3.0
                push(ex, ey, 0.34, 0.0, '-%d' % round(D['dmg'] * sm * 2.2), boom=32, col='#ff5a4a', splash_txt='定点轰炸')
                ftext(86, 18, '定点轰炸！', '#ff8a5a', 0.9)
        elif kind in TD_PRODUCERS:
            if dm['cd'] <= 0:
                dm['cd'] = 1.0
                dm['flash'] = 0.14
                _pb = td_prod_base_amount(_rk, st)
                ftext(tx + 8, ty - 32, '+%d军费' % _pb, '#ffd35a', 0.85)
            if st >= 5 and kind in TD_PROD_SPECIAL and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.9
                _pbn = td_prod_base_amount(_rk, st)
                _spd = TD_PROD_SPECIAL[kind]
                ftext(84, 18, _spd[0] + '！', '#ffe27a', 0.95)
                ftext(tx + 8, ty - 46, '+%d军费' % int(_pbn * _spd[2]), '#ffd35a', 0.95)
            elif st >= 5 and kind == 'factory' and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.9
                ftext(80, 18, '军工联合体·光环+10%', '#ffe27a', 0.95)
            elif st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.9
                _pbn = td_prod_base_amount(_rk, st)
                ftext(84, 18, '紧急补给！', '#ffe27a', 0.95)
                ftext(tx + 8, ty - 46, '+%d军费' % int(_pbn * 8), '#ffd35a', 0.95)
        elif kind == 'mg':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.12, D['cd'] * 0.9)
                dm['flash'] = 0.06
                dm['shotn'] += 1
                dmg = D['dmg'] * sm
                if st >= 2 and dm['shotn'] % (4 if st >= 3 else 5) == 0:
                    push(ex, ey, 0.08, 0.0, '-%d 穿甲' % round(dmg * (2.0 if st >= 3 else 1.0) * 1.8), beam=True, col='#8fe3ff')
                else:
                    push(ex + random.uniform(-4, 4), ey + random.uniform(-6, 6), 0.10, 0.0, '-%d' % round(dmg))
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 6.0
                for k in range(7):
                    push(14 + k * 23, ey + random.uniform(-7, 7), 0.10 + k * 0.012, 0.0, None, beam=True, col='#ffe27a')
                for _tx, _ty in tgts[1:]:
                    push(_tx, _ty, 0.12, 0.0, '-%d' % round(D['dmg'] * sm * 2.0), beam=True, col='#ffe27a')
                ftext(86, 18, '弹幕风暴！', '#ffe27a', 0.9)
            if st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.4
                for k in range(5):
                    push(ex + random.uniform(-6, 6), ey + random.uniform(-8, 8), 0.06 + k * 0.02, 0.0, '-%d' % round(D['dmg'] * sm * 0.8), beam=True, col='#ffb066')
                ftext(86, 18, '狂暴弹链！', '#ffe27a', 0.9)
        elif kind == 'mortar':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.7, D['cd'] * 0.75)
                dm['flash'] = 0.1
                n = 1 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0)
                base = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                for ti in range(n):
                    _tx, _ty = tgts[ti % len(tgts)]
                    push(_tx + random.uniform(-4, 4), _ty + random.uniform(-4, 4), 0.55 + random.random() * 0.1, 44.0, '-%d' % round(base), boom=16)
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 5.0
                for _tx, _ty in tgts + [(150, 78)]:
                    push(_tx + random.uniform(-4, 4), _ty + random.uniform(-4, 4), 0.62, 50.0, '-%d' % round(D['dmg'] * sm), boom=18, splash_txt='火雨风暴')
            if st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.6
                for _tx, _ty in tgts:
                    push(_tx + random.uniform(-4, 4), _ty + random.uniform(-4, 4), 0.42, 42.0, '-%d' % round(D['dmg'] * sm * 0.9), boom=14, splash_txt='急速炮击')
        elif kind == 'wall':
            dm['flash'] = max(dm['flash'], max(0.0, math.sin(dm['t'] * 3.2)) * 0.5)
            dm['ehit'] = max(0.0, math.sin(dm['t'] * 3.2)) * 0.25
            if dm['cd'] <= 0:
                dm['cd'] = 0.9
                rf = 0.5 if st < 3 else 1.0
                _rd = round(18.0 * rf * sm)
                ftext(tx + 10, ty - 30, '反伤 -%d' % _rd, '#ffb066', 0.9)
                ehps[0] = max(0.0, ehps[0] - _rd)
                if ehps[0] <= 0.0:
                    ehps[0] = 100.0
                    dm['ehit'] = 0.3
                    dm['fx'].append({'x': ex, 'y': ey - 30, 'text': '击倒！重置', 't': 0.0, 'dur': 0.9, 'col': '#ffe27a'})
                if st >= 3:
                    ftext(ex - 8, ey - 34, '减速', '#8fe3ff', 0.9)
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.5
                ftext(tx, ty - 44, '钢铁壁垒', '#ffe27a', 1.0)
            if st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.2
                ftext(tx, ty - 44, '荆棘护盾', '#ffe27a', 1.0)
                ftext(tx + 4, ty - 28, '无敌·反伤×3', '#8fe3ff', 0.9)
        elif kind == 'barracks':
            maxm = 2 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0)
            if len(dm['men']) != maxm:
                dm['men'] = [{'cd': random.random() * 0.5} for _ in range(maxm)]
            dmg = 8.0 * sm * (1.3 if st >= 2 else 1.0) * (1.5 if st >= 3 else 1.0) * (2.0 if st >= 5 else 1.0)
            for mi, mn in enumerate(dm['men']):
                mn['cd'] -= dt
                if mn['cd'] <= 0:
                    mn['cd'] = 0.62 if st < 5 else 0.42
                    mx = 54 + (mi % 2) * 20
                    my = 46 + (mi // 2) * 18
                    _tx, _ty = tgts[mi % len(tgts)]
                    dm['projs'].append({'x0': mx, 'y0': my, 'x1': _tx + random.uniform(-4, 4), 'y1': _ty + random.uniform(-5, 5), 't': 0.0, 'dur': 0.10, 'arc': 0.0, 'txt': '-%d' % round(dmg), 'boom': 0, 'beam': False, 'missile': False, 'col': None})
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.0
                ftext(86, 16, '特种部队', '#8fe37a', 0.9)
            if st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.0
                ftext(86, 16, '火力支援', '#8fe37a', 0.9)
                for _tx, _ty in tgts[:2]:
                    dm['projs'].append({'x0': 60, 'y0': 50, 'x1': _tx, 'y1': _ty, 't': 0.0, 'dur': 0.08, 'arc': 0.0, 'txt': '-%d' % round(dmg * 1.2), 'boom': 0, 'beam': False, 'missile': False, 'col': '#8fe37a'})
        elif kind == 'watch':
            if dm['cd'] <= 0:
                dm['cd'] = 0.85
                dm['flash'] = 0.08
                bn = 0.2 if st < 2 else (0.3 if st == 2 else (0.45 if st < 5 else 0.5))
                push(ex, ey, 0.08, 0.0, '-%d' % round(D['dmg'] * sm * (1.0 + bn)), beam=True, col='#ffe27a')
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.6
                ftext(tx, ty - 36, '全图指挥！', '#ffe27a', 1.0)
            elif st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.2
                ftext(tx, ty - 36, '信号干扰！', '#ffe27a', 1.0)
                ftext(ex - 4, ey - 26, '减速60%', '#8fe3ff', 0.9)
            elif st in (2, 3) and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 1.8
                ftext(tx, ty - 36, '光环 +%d%%' % (30 if st == 2 else 45), '#ffe27a', 1.0)
        elif kind == 'hospital':
            dm['bhp'] = 0.3 + 0.35 * (0.5 + 0.5 * math.sin(dm['t'] * 1.5))
            if dm['cd'] <= 0:
                dm['cd'] = 0.7
                ftext(118, 32, '+%d' % round(16 * sm), '#8fe3b4', 0.8)
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.4
                ftext(tx, ty - 34, '战场复活！', '#8fe3b4', 1.0)
                ftext(118, 32, '+%d' % round(38 * sm), '#8fe3b4', 0.8)
            elif st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.0
                ftext(tx, ty - 34, '战地空投！', '#8fe3b4', 1.0)
                ftext(118, 32, '+%d' % round(55 * sm), '#8fe3b4', 0.8)
            elif st in (2, 3) and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.2
                ftext(tx, ty - 34, '护盾', '#8fe3b4', 1.0)
        elif kind == 'missile':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.8, D['cd'] * 0.65)
                dm['flash'] = 0.1
                n = 1 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0)
                for k in range(n):
                    txx, tyy = tgts[k % len(tgts)]
                    dm['projs'].append({'x0': txx + random.uniform(-20, 20), 'y0': 2, 'x1': txx, 'y1': tyy, 't': 0.0, 'dur': 0.5, 'arc': 0.0, 'txt': '-%d' % round(D['dmg'] * sm), 'boom': 15, 'missile': True, 'beam': False, 'col': None})
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 4.0
                dm['projs'].append({'x0': 90, 'y0': 2, 'x1': ex - 8, 'y1': ey, 't': 0.0, 'dur': 0.62, 'arc': 0.0, 'txt': '-%d' % round(D['dmg'] * sm * 3.5), 'boom': 32, 'missile': True, 'beam': False, 'col': '#ffe27a', 'splash_txt': '核弹头'})
            if st == 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.6
                for _tx, _ty in tgts:
                    dm['projs'].append({'x0': _tx + random.uniform(-20, 20), 'y0': 2, 'x1': _tx, 'y1': _ty, 't': 0.0, 'dur': 0.45, 'arc': 0.0, 'txt': '-%d' % round(D['dmg'] * sm * 1.6), 'boom': 15, 'missile': True, 'beam': False, 'col': '#ffb066', 'splash_txt': '导弹雨'})
        elif kind == 'flamer':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.10, D['cd'] * 0.9)
                dm['flash'] = 0.08
                dm['shotn'] += 1
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                push(ex + random.uniform(-3, 3), ey + random.uniform(-4, 4), 0.12, 0.0, '-%d' % round(dmg), col='#ff7a3c', beam=True)
                ftext(96, 40 + random.uniform(-6, 6), '灼烧', '#ff9a5a', 0.45)
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.4
                for _tx, _ty in tgts:
                    push(_tx, _ty, 0.22, 0.0, '-%d' % round(D['dmg'] * sm * 6.0), boom=14, col='#ff7a3c', beam=True)
                ftext(86, 18, '火海！', '#ff7a3c', 0.9)
        elif kind == 'laser':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.55, D['cd'] * 0.6)
                dm['flash'] = 0.08
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                push(ex, ey, 0.10, 0.0, '-%d' % round(dmg), beam=True, col='#5fe8ff')
                if st >= 2:
                    push(104, 28, 0.10, 0.0, '-%d' % round(dmg * 0.6), beam=True, col='#5fe8ff')
                if st >= 5:
                    push(120, 82, 0.10, 0.0, '-%d' % round(dmg * 0.9), beam=True, col='#8ff4ff')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                for _tx, _ty in tgts:
                    push(_tx, _ty, 0.24, 0.0, '-%d' % round(D['dmg'] * sm * 3.0), beam=True, col='#5fe8ff', splash_txt='超载射线')
                ftext(86, 18, '超载射线！', '#5fe8ff', 0.9)
        elif kind == 'tesla':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.5, D['cd'] * 0.5)
                dm['flash'] = 0.08
                dmg = D['dmg'] * sm * (1.2 if st >= 3 else 1.0)
                push(ex, ey, 0.12, 0.0, '-%d' % round(dmg), beam=True, col='#c9b0ff')
                if st >= 2:
                    push(104, 28, 0.16, 0.0, '-%d' % round(dmg * 0.8), beam=True, col='#c9b0ff')
                if st >= 5:
                    push(120, 82, 0.20, 0.0, '-%d' % round(dmg * 0.8), beam=True, col='#e0d0ff')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                for _tx, _ty in tgts:
                    push(_tx, _ty, 0.30, 0.0, '-%d' % round(D['dmg'] * sm * 2.6), beam=True, col='#c9b0ff', splash_txt='雷暴')
                ftext(86, 18, '雷暴！', '#c9b0ff', 0.9)
        elif kind == 'sniper':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.8, D['cd'] * 0.55)
                dm['flash'] = 0.1
                dmg = D['dmg'] * sm * (1.3 if st >= 3 else 1.0) * (2.0 if st >= 5 else 1.0)
                push(ex, ey, 0.09, 0.0, '-%d' % round(dmg), beam=True, col='#ffd35a')
                if st >= 2:
                    push(ex + 2, ey - 3, 0.13, 0.0, '-%d' % round(dmg * 0.8), beam=True, col='#ffd35a')
                if st >= 5:
                    push(104, 28, 0.16, 0.0, '-%d' % round(dmg * 0.8), beam=True, col='#ffe9b0')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                push(tgts[0][0], tgts[0][1], 0.26, 0.0, '-%d' % round(D['dmg'] * sm * 4.5), beam=True, col='#ffe27a', splash_txt='斩首！')
                ftext(86, 18, '斩首！', '#ffd35a', 0.9)
        elif kind == 'icetower':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.5, D['cd'] * 0.5)
                dm['flash'] = 0.08
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                push(ex, ey, 0.14, 0.0, '-%d' % round(dmg), beam=True, col='#8fe3f0')
                ftext(112, 42, '减速', '#8fe3f0', 0.5)
                if st >= 2:
                    push(104, 28, 0.18, 0.0, '-%d' % round(dmg), beam=True, col='#8fe3f0')
                if st >= 5:
                    push(120, 82, 0.22, 0.0, '-%d' % round(dmg * 1.2), beam=True, col='#dff8ff')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                for _tx, _ty in tgts:
                    push(_tx, _ty, 0.22, 0.0, '-%d' % round(D['dmg'] * sm * 2.0), beam=True, col='#8fe3f0', splash_txt='冰封千里')
                ftext(86, 18, '冰封千里！', '#8fe3f0', 0.9)
        elif kind == 'cannon':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.75, D['cd'] * 0.55)
                dm['flash'] = 0.1
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                push(ex + random.uniform(-5, 5), ey + random.uniform(-5, 5), 0.5, 46.0, '-%d' % round(dmg), boom=18, col='#d9a066')
                if st >= 2:
                    push(104 + random.uniform(-4, 4), 28 + random.uniform(-4, 4), 0.62, 44.0, '-%d' % round(dmg * 0.8), boom=16, col='#d9a066')
                if st >= 5:
                    push(120 + random.uniform(-4, 4), 82 + random.uniform(-4, 4), 0.55, 44.0, '-%d' % round(dmg * 0.8), boom=16, col='#d9a066')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                for _tx, _ty in tgts:
                    push(_tx + random.uniform(-4, 4), _ty + random.uniform(-4, 4), 0.42, 46.0, '-%d' % round(D['dmg'] * sm * 2.0), boom=22, splash_txt='重炮轰击')
                ftext(86, 18, '重炮轰击！', '#d9a066', 0.9)
        elif kind == 'minigun':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.07, D['cd'] * 0.5)
                dm['flash'] = 0.05
                dm['shotn'] += 1
                dmg = D['dmg'] * sm * (1.0 + min(2.5, dm['shotn'] * 0.12)) * (1.15 if st >= 3 else 1.0)
                _sp = 0.05 if st >= 3 else 0.08
                push(ex + random.uniform(-5, 5), ey + random.uniform(-6, 6), _sp, 0.0, '-%d' % round(dmg), col='#9be37a', beam=True)
                if st >= 2 and dm['shotn'] % 3 == 0:
                    push(104 + random.uniform(-3, 3), 28 + random.uniform(-3, 3), _sp + 0.02, 0.0, '-%d' % round(dmg * 0.8), col='#9be37a', beam=True)
            else:
                dm['shotn'] = 0
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.2
                for _k in range(4):
                    for _tx, _ty in tgts:
                        push(_tx + random.uniform(-5, 5), _ty + random.uniform(-5, 5), 0.10 + _k * 0.02, 0.0, '-%d' % round(D['dmg'] * sm * 1.4), col='#9be37a', beam=True)
                    push(tgts[0][0], tgts[0][1], 0.12 + _k * 0.02, 0.0, None, col='#eaffef', beam=True)
                ftext(86, 18, '枪林弹雨！', '#9be37a', 0.9)
        elif kind == 'bunker':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.32, D['cd'] * 0.65)
                dm['flash'] = 0.06
                dmg = D['dmg'] * sm * (1.2 if st >= 3 else 1.0)
                push(ex + random.uniform(-3, 3), ey + random.uniform(-4, 4), 0.14, 0.0, '-%d' % round(dmg), beam=True, col='#b9c9d8')
                if st >= 2:
                    push(ex, ey - 5, 0.2, 0.0, '-%d' % round(dmg * 0.7), beam=True, col='#b9c9d8')
                if st >= 5:
                    push(104, 28, 0.24, 0.0, '-%d' % round(dmg * 0.7), beam=True, col='#ffd35a')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.6
                ftext(90, 24, '堡垒加固！', '#b9c9d8', 0.9)
                push(ex, ey, 0.3, 0.0, None, boom=12, col='#b9c9d8')
        elif kind == 'minefield':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.9, D['cd'] * 0.55)
                dm['flash'] = 0.1
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                push(ex + random.uniform(-4, 4), ey + random.uniform(-4, 4), 0.34, 22.0, '-%d' % round(dmg), boom=18, col='#ff9a5a')
                if st >= 2:
                    push(104 + random.uniform(-4, 4), 28 + random.uniform(-4, 4), 0.42, 22.0, '-%d' % round(dmg), boom=16, col='#ff9a5a')
                if st >= 5:
                    push(120 + random.uniform(-4, 4), 82 + random.uniform(-4, 4), 0.5, 22.0, '-%d' % round(dmg), boom=16, col='#ff9a5a')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.6
                for _tx, _ty in tgts:
                    push(_tx, _ty, 0.3, 22.0, '-%d' % round(D['dmg'] * sm * 2.4), boom=22, col='#ff9a5a', splash_txt='雷海')
                ftext(86, 18, '雷海！', '#ff9a5a', 0.9)
        elif kind == 'signal':
            if dm['cd'] <= 0:
                dm['cd'] = 0.55
                dm['flash'] = 0.3
                ftext(tx + 8, ty - 30, '攻速+%d%%' % (40 if st >= 3 else 30 if st >= 2 else 25), '#8fd0ff', 0.6)
            if st >= 5 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 3.0
                ftext(86, 22, '全域雷达 +15%', '#8fd0ff', 0.9)
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                push(ex, ey, 0.3, 0.0, None, boom=8, col='#8fd0ff')
                ftext(86, 18, '雷达增幅！', '#8fd0ff', 0.9)
        elif kind == 'artillery':
            if dm['cd'] <= 0:
                dm['cd'] = max(1.1, D['cd'] * 0.55)
                dm['flash'] = 0.1
                dmg = D['dmg'] * sm * (1.2 if st >= 3 else 1.0)
                n = 1 + (1 if st >= 2 else 0) + (1 if st >= 3 else 0) + (2 if st >= 5 else 0)
                for ti in range(n):
                    _tx, _ty = tgts[ti % len(tgts)]
                    push(_tx + random.uniform(-6, 6), _ty + random.uniform(-6, 6), 0.55 + 0.06 * ti, 70.0, '-%d' % round(dmg), boom=18, col='#ffb066')
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 3.0
                for _tx, _ty in tgts:
                    push(_tx + random.uniform(-5, 5), _ty + random.uniform(-5, 5), 0.5, 72.0, '-%d' % round(D['dmg'] * sm * 2.0), boom=20, col='#ffb066', splash_txt='万箭齐发')
                ftext(86, 18, '万箭齐发！', '#ffb066', 0.9)
        elif kind == 'drone':
            if dm['cd'] <= 0:
                dm['cd'] = max(0.7, D['cd'] * 0.55)
                dm['flash'] = 0.1
                dmg = D['dmg'] * sm * (1.25 if st >= 3 else 1.0)
                n = 1 + (1 if st >= 2 else 0) + (2 if st >= 5 else 0)
                for ti in range(n):
                    _tx, _ty = tgts[(dm['shotn'] + ti) % len(tgts)]
                    push(_tx + random.uniform(-6, 6), _ty + random.uniform(-6, 6), 0.40 + 0.08 * ti, 26.0, '-%d' % round(dmg), boom=9, col='#8fe37a')
                dm['shotn'] += 1
            if st >= 4 and dm['ult_cd'] <= 0:
                dm['ult_cd'] = 2.8
                for _tx, _ty in tgts:
                    push(_tx + random.uniform(-6, 6), _ty + random.uniform(-6, 6), 0.34, 26.0, '-%d' % round(D['dmg'] * sm * 2.2), boom=11, col='#8fe37a', splash_txt='无人机群')
                ftext(86, 18, '无人机群！', '#8fe37a', 0.9)


def td_draw_demo(cv, kind, dm, bx, by, sc=1.0, star=None):
    _rk = kind
    kind = td_arch(_rk)

    def X(v):
        return bx + v * sc

    def Y(v):
        return by + v * sc

    def F(n):
        return ('Microsoft YaHei', max(6, int(round(n * (0.75 + 0.25 * sc)))), 'bold' if n >= 8 else 'normal')

    st = td_level(_rk) if star is None else int(star)
    ehps = dm.get('ehp')
    if not isinstance(ehps, list) or len(ehps) < 3:
        ehps = [100.0, 100.0, 100.0]
    cv.create_rectangle(bx, by, X(170), Y(98), fill='#1c3327', outline='#2f5a40', width=(1 if sc < 1.5 else 2))
    cv.create_line(X(4), Y(78), X(166), Y(78), fill='#2f5a40', width=(1 if sc < 1.5 else 2))
    _demo_title = ('产出演示' if kind in TD_PRODUCERS else '打击演示')
    cv.create_text(X(6), Y(10), anchor='w', text=((_demo_title + ' ★%d') % st) if star is not None else _demo_title, fill='#7faa8a', font=F(7))
    tx, ty = 30, 56
    ex, ey = 136, 58
    fl = dm['flash'] > 0
    _wi_demo = td_skin_worn_idx(_rk)
    td_draw_skin_def(cv, _rk, X(tx), Y(ty), fl, (_wi_demo if _wi_demo >= 0 else None), (1.0 if sc < 1.5 else (1.45 if _wi_demo >= 0 else 1.7)), sc < 1.5)
    if kind == 'barracks':
        for mi in range(max(0, len(dm['men']) - 1)):
            td_draw_soldier(cv, X(54 + (mi % 2) * 20), Y(50 + (mi // 2) * 18), 'rifle', 'P', 1.0 * sc, 1, False)
    if kind == 'hospital':
        cv.create_rectangle(X(ex - 15), Y(ey - 10), X(ex + 15), Y(ey + 10), fill='#6b5b3d', outline='#c9b37a')
        cv.create_rectangle(X(ex - 20), Y(ey - 24), X(ex + 20), Y(ey - 19), fill='#14202a', outline='')
        cv.create_rectangle(X(ex - 20), Y(ey - 24), X(ex - 20 + 40 * dm['bhp']), Y(ey - 19), fill='#6fd67a', outline='')
        if st >= 2:
            cv.create_rectangle(X(ex - 20), Y(ey - 30), X(ex + 20), Y(ey - 26), fill='#14202a', outline='')
            cv.create_rectangle(X(ex - 20), Y(ey - 30), X(ex - 20 + 40 * min(1.0, dm['bhp'] + 0.3)), Y(ey - 26), fill='#7fd6ff', outline='')
    else:
        mx = ex - 30 * (0.5 + 0.5 * math.sin(dm['t'] * 3.2 - 1.57)) if kind == 'wall' else ex
        td_draw_soldier(cv, X(mx), Y(ey), TD_ETYPE.get('grunt', 'rifle'), 'E', 1.45 * sc, -1, dm['ehit'] > 0.05)
        cv.create_line(X(mx - 13), Y(ey - 22), X(mx + 13), Y(ey - 22), fill='#3a1616', width=max(2, int(round(2 * sc))))
        _r0 = max(0.0, min(1.0, ehps[0] / 100.0))
        if _r0 > 0:
            cv.create_line(X(mx - 13), Y(ey - 22), X(mx - 13 + 26 * _r0), Y(ey - 22), fill='#ff6a55', width=max(2, int(round(2 * sc))))
    if kind in ('mg', 'mortar', 'barracks', 'missile', 'flamer', 'laser', 'tesla', 'sniper', 'icetower', 'cannon', 'minigun', 'bunker', 'minefield', 'artillery', 'drone', 'trap', 'onegun'):
        for _si, (_ox, _oy) in enumerate(((104, 28), (120, 82)), 1):
            td_draw_soldier(cv, X(_ox), Y(_oy), TD_ETYPE.get('grunt', 'rifle'), 'E', 1.15 * sc, -1, False)
            cv.create_line(X(_ox - 10), Y(_oy - 17), X(_ox + 10), Y(_oy - 17), fill='#3a1616', width=max(1, int(round(1.5 * sc))))
            _rs = max(0.0, min(1.0, ehps[_si] / 100.0))
            if _rs > 0:
                cv.create_line(X(_ox - 10), Y(_oy - 17), X(_ox - 10 + 20 * _rs), Y(_oy - 17), fill='#ff6a55', width=max(1, int(round(1.5 * sc))))
    _COL_STY = {'#ff7a3c': 'flamer', '#5fe8ff': 'laser', '#c9b0ff': 'tesla', '#ffd35a': 'sniper', '#8fe3f0': 'icetower',
                '#ffb066': 'artillery', '#d9a066': 'cannon', '#9be37a': 'minigun', '#b9c9d8': 'bunker', '#ff9a5a': 'minefield',
                '#8fd0ff': 'signal', '#8fe37a': 'drone', '#ff5a4a': 'onegun'}
    for p in dm['projs']:
        pr = min(1.0, max(0.0, p['t'] / max(0.01, p['dur'])))
        _x0, _y0, _x1, _y1 = p['x0'], p['y0'], p['x1'], p['y1']
        _arc = float(p.get('arc', 0.0) or 0.0)
        _sty = _COL_STY.get(p.get('col')) or ''

        def _dpt(q, _x0=_x0, _y0=_y0, _x1=_x1, _y1=_y1, _arc=_arc):
            q = max(0.0, min(1.0, q))
            return _x0 + (_x1 - _x0) * q, _y0 + (_y1 - _y0) * q - math.sin(q * math.pi) * _arc

        _px, _py = _dpt(pr)
        if p.get('missile'):
            _qx, _qy = _dpt(max(0.0, pr - 0.30))
            _tl = 22.0 + 30.0 * pr
            _dx, _dy = _px - _qx, _py - _qy
            _dd = max(1.0, math.hypot(_dx, _dy))
            _ux, _uy = _dx / _dd, _dy / _dd
            cv.create_line(X(_px - _ux * _tl), Y(_py - _uy * _tl), X(_px), Y(_py), fill='#6b7280', width=max(3, int(round(7 * sc))), capstyle='round')
            cv.create_line(X(_px - _ux * _tl * 0.95), Y(_py - _uy * _tl * 0.95), X(_px), Y(_py), fill='#ff8a3c', width=max(3, int(round(5 * sc))), capstyle='round')
            cv.create_line(X(_px - _ux * _tl * 0.9), Y(_py - _uy * _tl * 0.9), X(_px), Y(_py), fill='#ffe2a0', width=max(2, int(round(2 * sc))), capstyle='round')
            cv.create_oval(X(_px - 3), Y(_py - 3), X(_px + 3), Y(_py + 3), fill='#e9f2ff', outline='#ff9a3c')
        elif _sty == 'flamer':
            _qx, _qy = _dpt(max(0.0, pr - 0.45))
            for _w, _c in ((12, '#c93a12'), (8, '#ff6a24'), (4, '#ffb24c'), (1, '#fff2c0')):
                cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill=_c, width=max(1, int(round(_w * sc * 0.7))), capstyle='round')
        elif _sty == 'onegun':
            _qx, _qy = _dpt(max(0.0, pr - 0.30))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#6b5a4a', width=max(2, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ffb24c', width=max(1, int(round(2 * sc))), capstyle='round')
            cv.create_oval(X(_px - 4), Y(_py - 4), X(_px + 4), Y(_py + 4), fill='#2e2016', outline='#ff6a4a', width=2)
            cv.create_line(X(_px), Y(_py - 6), X(_px), Y(_py - 12), fill='#ffcf4a', width=max(1, int(round(2 * sc))))
        elif _sty == 'laser':
            for _w, _c in ((11, '#125a7a'), (7, '#2ab8e8'), (3, '#8ff2ff'), (1, '#ffffff')):
                cv.create_line(X(_x0), Y(_y0), X(_px), Y(_py), fill=_c, width=max(1, int(round(_w * sc * 0.6))), capstyle='round')
            cv.create_oval(X(_px - 5), Y(_py - 5), X(_px + 5), Y(_py + 5), fill='#eaffff', outline='#5fe8ff')
        elif _sty == 'tesla':
            _dx, _dy = _px - _x0, _py - _y0
            _dd = max(1.0, math.hypot(_dx, _dy))
            _nx, _ny = -_dy / _dd, _dx / _dd
            _pts = []
            for _k in range(7):
                _tt = _k / 6.0
                _off = 0.0 if _k in (0, 6) else math.sin(p.get('t', 0.0) * 30 + _k * 2.3) * min(5.0, _dd * 0.09)
                _pts += [X(_x0 + _dx * _tt + _nx * _off), Y(_y0 + _dy * _tt + _ny * _off)]
            cv.create_line(*_pts, fill='#6b3fd0', width=max(2, int(round(4 * sc))), capstyle='round', joinstyle='round')
            cv.create_line(*_pts, fill='#e0d0ff', width=max(1, int(round(2 * sc))), capstyle='round', joinstyle='round')
            cv.create_oval(X(_px - 3), Y(_py - 3), X(_px + 3), Y(_py + 3), fill='#ffffff', outline='#c9b0ff')
        elif _sty == 'sniper':
            _qx, _qy = _dpt(max(0.0, pr - 0.55))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ff9a2e', width=max(1, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ffe9a0', width=max(1, int(round(1.5 * sc))), capstyle='round')
        elif _sty == 'icetower':
            _qx, _qy = _dpt(max(0.0, pr - 0.32))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#2a8fb0', width=max(1, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#7fe6ff', width=max(1, int(round(2 * sc))), capstyle='round')
            cv.create_polygon(X(_px), Y(_py - 6), X(_px + 4), Y(_py), X(_px), Y(_py + 6), X(_px - 4), Y(_py), fill='#dff8ff', outline='#5fe0ff')
        elif _sty == 'minigun':
            _qx, _qy = _dpt(max(0.0, pr - 0.26))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#5f9a3a', width=max(1, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#f6ffd8', width=max(1, int(round(1.5 * sc))), capstyle='round')
        elif _sty == 'bunker':
            _qx, _qy = _dpt(max(0.0, pr - 0.24))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#8fa0b0', width=max(1, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ffffff', width=max(1, int(round(1.5 * sc))), capstyle='round')
        elif _sty == 'minefield':
            cv.create_oval(X(_px - 6), Y(_py - 6), X(_px + 6), Y(_py + 6), fill='#3a2a1e', outline='#ff9a5a', width=2)
            _blink = '#ff4a3a' if int(p.get('t', 0.0) * 28) % 2 == 0 else '#ffe27a'
            cv.create_oval(X(_px - 2), Y(_py - 2), X(_px + 2), Y(_py + 2), fill=_blink, outline='')
        elif _sty == 'drone':
            _qx, _qy = _dpt(max(0.0, pr - 0.4))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#2f6b3a', width=2)
            cv.create_oval(X(_px - 6), Y(_py - 4), X(_px + 6), Y(_py + 4), fill='#2f6b3a', outline='#8fe37a', width=2)
            cv.create_line(X(_px - 11), Y(_py - 7 + math.sin(p.get('t', 0.0) * 40) * 2), X(_px - 4), Y(_py - 3), fill='#bfe4ff', width=2)
            cv.create_line(X(_px + 11), Y(_py - 7 - math.sin(p.get('t', 0.0) * 40) * 2), X(_px + 4), Y(_py - 3), fill='#bfe4ff', width=2)
        elif p.get('beam'):
            cv.create_line(X(_x0), Y(_y0), X(_px), Y(_py), fill=(p.get('col') or '#fff5d2'), width=max(2, int(round(3 * sc))))
            cv.create_line(X(_x0), Y(_y0), X(_px), Y(_py), fill='#ffffff', width=max(1, int(round(1 * sc))))
        elif p['arc'] > 0.01:
            _qx, _qy = _dpt(max(0.0, pr - 0.16))
            _sx, _sy = _dpt(max(0.0, pr - 0.30))
            cv.create_oval(X(_sx - 4), Y(_sy - 4), X(_sx + 4), Y(_sy + 4), fill='#9aa3ad', outline='', stipple='gray50')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#7a6a5a', width=max(2, int(round(4 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ffcf7a', width=max(1, int(round(2 * sc))), capstyle='round')
            cv.create_oval(X(_px - 3), Y(_py - 3), X(_px + 3), Y(_py + 3), fill='#2e2016', outline='#ffb066')
        else:
            _qx, _qy = _dpt(max(0.0, pr - (0.28 if p['arc'] <= 0.01 else 0.08)))
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#ffcf7a', width=max(2, int(round(3 * sc))), capstyle='round')
            cv.create_line(X(_qx), Y(_qy), X(_px), Y(_py), fill='#fffbe0', width=max(1, int(round(1.2 * sc))), capstyle='round')
        if _rk in TD_NEW_META:
            td_draw_new_shot(cv, _rk, X(_px), Y(_py), X(_x1) - X(_x0), Y(_y1) - Y(_y0), sc * 0.82)
            _nqx, _nqy = _dpt(max(0.0, pr - 0.28))
            td_draw_new_trail(cv, _rk, X(_nqx), Y(_nqy), X(_px), Y(_py), sc)
    for f in dm['fx']:
        k = min(1.0, f['t'] / max(0.05, f['dur']))
        if f.get('boom'):
            rr = f['r'] * (0.4 + 0.6 * k)
            cv.create_oval(X(f['x'] - rr), Y(f['y'] - rr), X(f['x'] + rr), Y(f['y'] + rr), fill=('#ffd26a' if k < 0.4 else '#e0702c'), outline='', stipple='gray50')
        else:
            cv.create_text(X(f['x']), Y(f['y'] - 14 * k), text=f['text'], fill=f.get('col', '#ffe9b0'), font=F(8))
    if kind == 'watch':
        rr = 15 + 9 * ((dm['t'] * 0.7) % 1.0)
        cv.create_oval(X(tx - rr), Y(ty - rr), X(tx + rr), Y(ty + rr), outline='#ffe27a')


TD_SKILL_FULL = {
    'mg': ('基础形态：升阶解锁后可在战斗中使用', '穿甲连射：每5发打出穿透弹', '穿甲强化：穿透弹伤害翻倍且每4发触发', '种植有概率开大：种下时35%概率自动触发一次大招', '弹幕风暴：每6秒扫射全排敌人'),
    'mortar': ('基础形态：升阶解锁后可在战斗中使用', '双发炮击：每次额外轰击1个目标', '三发覆盖：额外再轰1个目标并增伤', '种植有概率开大：种下时35%概率自动触发一次大招', '火雨风暴：每5秒自动覆盖4个目标'),
    'wall': ('基础形态：升阶解锁后可在战斗中使用', '荆棘沙袋：反弹近战伤害', '钢铁荆棘：反伤翻倍并减速敌人', '种植有概率开大：种下时35%概率自动触发一次大招', '钢铁壁垒：耐久×2并使敌人持续减速'),
    'barracks': ('基础形态：升阶解锁后可在战斗中使用', '老兵班组：可派驻3名步兵', '精锐班组：可派驻4名并增伤', '种植有概率开大：种下时35%概率自动触发一次大招', '特种部队：全员精锐，血量伤害翻倍'),
    'watch': ('基础形态：升阶解锁后可在战斗中使用', '雷达增伤：相邻增伤30%', '战术指挥：相邻增伤45%', '种植有概率开大：种下时35%概率自动触发一次大招', '全图指挥：全图友方伤害+50%'),
    'hospital': ('基础形态：升阶解锁后可在战斗中使用', '战地护盾：范围150内器械获得20%-40%护盾并自动回充', '高效维修：维修速度翻倍', '种植有概率开大：种下时35%概率自动触发一次大招', '战场复活：每4秒全体修理、护盾充能并修复指挥部'),
    'missile': ('基础形态：升阶解锁后可在战斗中使用', '双联导弹：每次齐射2枚', '三联储弹：每次齐射3枚', '种植有概率开大：种下时35%概率自动触发一次大招', '核弹头：每4秒核爆最大敌群'),
    'flamer': ('基础形态：升阶解锁后可在战斗中使用', '宽幅喷火：灼烧范围扩大', '烈焰加温：灼烧伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '烈焰风暴：灼烧伤害再提升50%并减速'),
    'laser': ('基础形态：升阶解锁后可在战斗中使用', '双线折射：额外伤害1个目标', '高能聚焦：激光伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '聚能光束：激光贯穿整排敌人'),
    'tesla': ('基础形态：升阶解锁后可在战斗中使用', '双极弹射：连锁2个目标', '高压电弧：连锁伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '超载链：额外弹射2个目标'),
    'sniper': ('基础形态：升阶解锁后可在战斗中使用', '精确瞄准：射速提升', '穿甲弹：无视部分装甲伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '致命狙杀：残血目标伤害翻倍'),
    'icetower': ('基础形态：升阶解锁后可在战斗中使用', '霜冻蔓延：额外冰冻1个目标', '寒冰强化：减速时间提升', '种植有概率开大：种下时35%概率自动触发一次大招', '绝对零度：冰封减速70%持续更久'),
    'cannon': ('基础形态：升阶解锁后可在战斗中使用', '重型炮弹：爆炸范围提升', '高爆装药：伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '震荡弹：爆炸范围+40%'),
    'minigun': ('基础形态：升阶解锁后可在战斗中使用', '双管预热：射速提升', '高速旋转：伤害叠加更快', '种植有概率开大：种下时35%概率自动触发一次大招', '枪管红热：最高伤害倍率翻倍'),
    'bunker': ('基础形态：升阶解锁后可在战斗中使用', '加厚钢板：耐久提升', '射击孔：射速提升', '种植有概率开大：种下时35%概率自动触发一次大招', '钢铁碉堡：耐久×2并近身反伤'),
    'minefield': ('基础形态：升阶解锁后可在战斗中使用', '双雷齐布：额外布雷1颗', '高爆地雷：伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '连环雷区：每次自动布雷2颗'),
    'signal': ('基础形态：升阶解锁后可在战斗中使用', '雷达增强：相邻攻速+30%', '阵列天线：相邻攻速+40%', '种植有概率开大：种下时35%概率自动触发一次大招', '全域雷达：全场友方攻速+15%'),
    'artillery': ('基础形态：升阶解锁后可在战斗中使用', '双联火箭：额外轰炸1个目标', '三连齐射：额外再轰炸1个目标', '种植有概率开大：种下时35%概率自动触发一次大招', '集束火箭：每次额外轰炸2个目标'),
    'drone': ('基础形态：升阶解锁后可在战斗中使用', '双机编队：额外无人机1架', '蜂群战术：伤害提升', '种植有概率开大：种下时35%概率自动触发一次大招', '蜂群出击：额外放飞2架无人机'),
    'trap': ('基础形态：踩中敌人即引爆并消失', '双响引爆：伤害+20%、爆炸范围+15%', '震荡冲击：引爆使敌人减速50%持续2秒', '种植有概率开大：种下时35%概率自动触发一次大招', '毁灭爆破：伤害×1.6并冰冻敌人2秒'),
    'onegun': ('基础形态：自动向敌群发射重炮一击后自毁', '重装炮弹：伤害+25%、爆炸范围+15%', '双发齐射：额外向第二个敌群发射一枚炮弹', '种植有概率开大：种下时35%概率自动触发一次大招', '核弹炮击：伤害×1.6、范围扩大并额外发射2枚炮弹'),
    'depot': ('基础形态：每2秒产出军费，稳定补给', '集约补给：产出效率+25%', '高效补给：产出效率再+35%', '种植有概率开大：种下时35%概率自动触发一次大招', '前线空投：每12秒额外空投4次产出军费'),
    'oilfield': ('基础形态：每4秒产出大量军费', '高压注水：产出效率+25%', '深层油脉：产出效率再+35%', '种植有概率开大：种下时35%概率自动触发一次大招', '油井喷发：每12秒喷发，额外获得4次产出军费'),
    'factory': ('基础形态：产出军费，相邻产出设施产出+20%', '流水线改造：产出效率+25%，光环再+10%', '军民融合：产出效率再+35%，光环再+10%', '种植有概率开大：种下时35%概率自动触发一次大招', '军工联合体：光环再+10%，并令全场产出设施产出+10%'),
    'exchange': ('基础形态：每3.2秒产出军费，产量随波次提升', '战时行情：产出效率+25%', '军贸繁荣：产出效率再+35%', '种植有概率开大：种下时35%概率自动触发一次大招', '军需牛市：每12秒额外获得4次当前产出军费'),
    'armory': ('基础形态：每2.4秒产出军费，战斗中产出×2', '全速产线：产出效率+25%', '战时扩产：产出效率再+35%', '种植有概率开大：种下时35%概率自动触发一次大招', '全线开火：战斗中产出间隔-30%，每10秒额外获得4次产出军费'),
    'treasury': ('基础形态：每3秒产出军费，每多1座产出设施+8', '军费统筹：产出效率+25%', '战争金融：产出效率再+35%', '种植有概率开大：种下时35%概率自动触发一次大招', '战争红利：每12秒额外获得5次产出军费'),
}


TD_CATS = ['机枪火力', '炮击重炮', '爆破导弹', '精准狙击', '控制电磁', '兵营哨所', '防御工事', '医疗护盾', '雷达支援', '军费产出', '一次性设施', '火焰喷射']
TD_CAT_SHORT = {'全部': '全部', '机枪火力': '机枪', '炮击重炮': '炮击', '爆破导弹': '爆破', '精准狙击': '狙击', '控制电磁': '控制', '兵营哨所': '兵营', '防御工事': '防御', '医疗护盾': '医疗', '雷达支援': '支援', '军费产出': '经济', '一次性设施': '一次性', '火焰喷射': '火焰'}
TD_CAT_COL = {'机枪火力': '#8fd0ff', '炮击重炮': '#ffb066', '爆破导弹': '#ff8a5a', '精准狙击': '#ffd35a', '控制电磁': '#c9b0ff', '兵营哨所': '#8fe37a', '防御工事': '#b9c9d8', '医疗护盾': '#8fe3b4', '雷达支援': '#7fe8d0', '军费产出': '#ffd35a', '一次性设施': '#ffcf4a', '火焰喷射': '#ff7a3c'}
TD_CAT = {}
TD_ARCH = {}
TD_ORIG_CARDS = list(TD_CARDS)
TD_ORIG_SET = set(TD_ORIG_CARDS)
TD_NEW_CARDS = []
TD_NEW_META = {}
TD_ORIG_TUNE = {}


def td_new_style_cols(idx):
    hue = (float(idx) * 137.508 + 9.0) % 360.0
    c1 = colorsys.hsv_to_rgb(hue / 360.0, 0.62, 0.94)
    c2 = colorsys.hsv_to_rgb(((hue + 148.0) % 360.0) / 360.0, 0.78, 1.0)
    c3 = colorsys.hsv_to_rgb(((hue + 62.0) % 360.0) / 360.0, 0.58, 1.0)
    def _hx(v):
        return '#%02x%02x%02x' % (int(v[0] * 255), int(v[1] * 255), int(v[2] * 255))
    return _hx(c1), _hx(c2), _hx(c3)


def td_arch(kind):
    return TD_ARCH.get(kind, kind)


def td_cat_of(kind):
    return TD_CAT.get(kind, '其他')


def td_rand_card_kind(rarity=None):
    if rarity is None:
        pool = list(TD_CARDS)
    else:
        pool = [k for k in TD_CARDS if TD_RARITY.get(k, 1) == int(rarity)]
        if not pool:
            pool = list(TD_CARDS)
    w = [5.0 if k in TD_ORIG_SET else 1.0 for k in pool]
    x = random.random() * sum(w)
    acc = 0.0
    for k, wi in zip(pool, w):
        acc += wi
        if x < acc:
            return k
    return pool[-1]


def td_new_style_cols(idx):
    def _hx(h, sa, va):
        h = (float(h) % 360.0) / 60.0
        c = va * sa
        x = c * (1.0 - abs(h % 2.0 - 1.0))
        m = va - c
        if h < 1:
            r, g, b = c, x, 0.0
        elif h < 2:
            r, g, b = x, c, 0.0
        elif h < 3:
            r, g, b = 0.0, c, x
        elif h < 4:
            r, g, b = 0.0, x, c
        elif h < 5:
            r, g, b = x, 0.0, c
        else:
            r, g, b = c, 0.0, x
        return '#%02x%02x%02x' % (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
    _i = int(idx) % 200
    _h = (_i * 137.508 + 18.0) % 360.0
    _s = 0.62 + 0.025 * ((_i * 3) % 5)
    _v = 0.78 + 0.016 * ((_i * 7) % 4)
    _c1 = _hx(_h, _s, _v)
    _c2 = _hx(_h + 148.0 + (_i % 5) * 7.0, 0.78, 0.98)
    _c3 = _hx(_h + 32.0 + (_i % 4) * 8.0, 0.72, 0.95)
    return _c1, _c2, _c3


_TD_NEW_CATS = [
    ('机枪火力', ('mg', 'minigun'),
     ('织星弹幕', '霓虹针雨', '磁轨蜂群', '量子割草机', '赤蜂速射巢', '霜牙连射塔', '曜光脉冲阵', '幽影飞蝗', '苍穹火舌', '裂空弹链', '炽羽机炮', '星轨速射舱', '电光獠牙', '极昼蜂针', '幻棱连珠', '岚息弹雨', '熔芯机炮台'),
     ('三线脉冲点射', '高频光针扫射', '磁轨连珠齐射', '贴地旋刃连割', '六管追踪速射', '冰铀双轨穿射', '环形脉冲齐发', '扇形飞蝗弹幕', '交替双管喷吐', '穿透弹链连击', '暴烈霰弹连轰', '螺旋弹轨扫射', '电弧引雷速射', '高频蜂针攒射', '折射激光连珠', '斜角弹雨覆盖', '熔芯重弹压制')),
    ('炮击重炮', ('mortar', 'cannon', 'artillery'),
     ('陨星迫击阵', '穹顶裂地炮', '熔岩重榴', '霜原震爆台', '雷霆攻城锤', '赤潮炮垒', '星陨臼炮', '极光加榴', '深渊回响炮', '天穹投石机', '磁暴重炮', '幻影曲射炮', '烬火榴弹阵', '霓虹震击炮', '苍龙重迫', '岚海炮台', '曜斑轰击塔'),
     ('四联曲射迫击', '震地抛射重弹', '熔岩爆裂榴弹', '冰爆震荡抛射', '超重穿甲曲射', '齐射燃烧炮弹', '高弧陨石重击', '极光照明曲射', '范围声波震爆', '集束石弹抛射', '电磁爆裂重炮', '三发幻影覆盖', '子母燃烧榴弹', '霓虹冲击抛射', '远程龙息重迫', '潮汐连发炮击', '日斑高热轰击')),
    ('爆破导弹', ('missile', 'minefield', 'drone'),
     ('蜂巢游隼', '星矛导弹列', '熔核流星雨', '幽庭雷阵', '苍穹巡航弹', '赤鳞火箭营', '霜棱布雷车', '脉冲猎隼', '极昼飞鱼', '天罚导弹巢', '岚影巡飞弹', '深渊鱼雷架', '霓虹蝰蛇', '幻域智能雷', '霆光火箭阵', '曦和空袭舱', '烬羽集束弹'),
     ('蜂群多目标追踪', '垂直齐射导弹', '熔核集束轰炸', '隐形感应布雷', '全图巡航打击', '赤鳞火箭连射', '冰棱减速地雷', '脉冲高速导弹', '低空掠海飞弹', '六联天罚齐射', '盘旋延迟引爆', '潜行鱼雷爆破', '蛇形追踪导弹', '智能追击地雷', '雷光链爆火箭', '轨道空投炸弹', '子母集束打击')),
    ('精准狙击', ('sniper', 'laser'),
     ('极光穿云弩', '星芒狙击台', '霜瞳裁决塔', '霓虹长弓', '天穹光矛', '幽影折光镜', '赤霄追星铳', '霆迹轨道枪', '岚息冷枪哨', '幻棱聚能炮', '曦光穿透塔', '极昼鹰眼', '熔芯磁轨狙', '冥河折跃炮', '苍隼远望台', '曜斑光棱哨', '渊瞳狙击塔'),
     ('超远光束点杀', '星芒弱点狙击', '冰瞳破甲狙杀', '蓄力霓虹重箭', '全图光矛投掷', '反弹折光狙击', '追星连发重狙', '磁轨贯穿狙杀', '静默远距冷枪', '聚能棱镜点射', '曙光穿透射击', '鹰眼标记狙杀', '熔芯轨道狙击', '折跃空间狙杀', '超视距狙击', '日斑光棱点杀', '深渊锁魂狙击')),
    ('控制电磁', ('icetower', 'tesla'),
     ('霜环冻结阵', '雷霆织网塔', '极光冰晶塔', '霓虹磁暴环', '幽蓝冷凝炮', '赤电锁链塔', '星尘冰冻舱', '苍穹雷云阵', '岚雾磁阱', '幻域冰棱塔', '天穹电弧哨', '霜月磁轨台', '熔芯寒冬塔', '曦光静电场', '霆渊引力井', '冥息冰封塔', '极昼雷光塔'),
     ('环形冻结脉冲', '电网连锁麻痹', '冰晶锥形冻结', '磁暴牵引减速', '冷凝弹减速场', '弹跳电弧锁敌', '星尘冻结领域', '雷云随机落雷', '磁阱吸附加速', '冰棱折射冻结', '弧形电弧连击', '磁轨减速射线', '寒潮脉冲控场', '静电力场迟滞', '引力井聚怪减速', '冥息冰封射线', '高频雷光链击')),
    ('兵营哨所', ('barracks', 'watch'),
     ('星刃突击营', '霓虹机甲站', '霜狼哨塔', '苍穹空降舱', '幽影潜行营', '赤焰陆战堡', '极光守卫塔', '岚风斥候站', '天穹鹰巢', '幻棱训练营', '霆光哨戒所', '熔芯步兵舱', '曦和先锋营', '冥河守望塔', '苍狼哨所', '曜斑机动营', '渊海登陆站'),
     ('星刃步兵突进', '双足机甲驻守', '霜狼猎手巡防', '空降兵快速部署', '潜行刺客驻守', '火焰战士兵营', '光盾卫兵驻防', '轻装斥候游走', '鹰眼哨兵预警', '幻影士兵增援', '电磁哨兵巡逻', '重甲步兵驻守', '先锋盾兵推进', '冥卫远程警戒', '苍狼战士驻防', '高速机动兵营', '两栖陆战驻守')),
    ('防御工事', ('bunker',),
     ('星穹能量墙', '霓虹力场盾', '极光晶格垒', '熔核装甲闸', '霜壁堡垒', '苍穹护盾座', '幽钢防线', '赤岩要塞', '岚雾屏障塔', '幻棱反射壁', '天穹拒马阵', '霆钢掩体', '曦光护城闸', '冥铁棱堡', '苍山壁垒', '曜晶护盾机', '渊铁堡垒'),
     ('能量护盾屏障', '力场弧形屏障', '晶格反射壁垒', '熔甲反震闸门', '冰甲减速壁垒', '区域护盾发生器', '吸能合金屏障', '尖刺岩甲要塞', '迷雾隐匿屏障', '弹射棱镜护壁', '拒马电击防线', '掩体射击堡垒', '激光反制闸门', '磁吸反伤棱堡', '高耐久山岳壁垒', '晶盾修复屏障', '深渊合金堡垒')),
    ('医疗护盾', ('hospital',),
     ('星露修复舱', '霓虹再生塔', '极光生命舱', '霜莲疗愈台', '赤霞护盾站', '苍穹医疗舱', '幽兰回春塔', '岚息净化舱', '天穹庇护所', '幻域修复塔', '霆光充能舱', '熔芯护盾塔', '曦和回血阵', '冥泉再生站', '苍灵医疗塔', '曜光庇护舱'),
     ('单体持续修复', '光束快速再生', '群体生命链接', '霜莲净化治疗', '霞光护盾充能', '空投急救治疗', '群体回春修复', '净化持续恢复', '范围庇护减伤', '幻域重构装甲', '电场充能护盾', '熔芯修复护盾', '曦光群体回血', '冥泉持续再生', '苍灵群体救护', '曜光护盾修复')),
    ('雷达支援', ('signal', 'watch'),
     ('星眼雷达阵', '霓虹导引塔', '极光扫描舱', '霜雾预警台', '赤霄火控塔', '苍穹天眼', '幽波雷达站', '岚风信标塔', '天穹星链阵', '幻棱干扰塔', '霆光指挥舱', '熔芯增幅塔', '曦和导航站', '冥波侦测塔', '苍隼火控台', '曜晶雷达塔'),
     ('广域索敌标记', '霓虹导引强化', '极光扫描增伤', '霜雾预警支援', '火控齐射增幅', '天眼全图视野', '幽波穿透侦测', '信标加速光环', '星链全域增幅', '幻棱干扰减速', '雷光攻速指挥', '熔芯增伤光环', '曦和精准导航', '冥波隐身侦测', '苍隼锁定火控', '曜晶聚能雷达')),
    ('军费产出', ('depot', 'oilfield', 'factory', 'exchange', 'armory', 'treasury'),
     ('星币铸币厂', '霓虹交易所', '极光能量井', '霜银矿区', '赤金精炼厂', '苍穹补给舰', '幽晶矿场', '岚风贸易站', '天穹军需库', '幻域铸币塔', '霆光能源站', '熔芯冶炼厂', '曦和金融塔', '冥晶采集场', '苍蓝补给港', '曜金国库'),
     ('持续铸造军费', '波动军费交易', '光能萃取军费', '霜银开采收益', '赤金精炼产出', '空投补给收益', '幽晶采集收益', '周期贸易结算', '军需储备利息', '幻域造币收益', '电能并网产出', '熔芯冶炼产出', '曦和复利结算', '冥晶持续采集', '港口补给收入', '国库分红收益')),
    ('一次性设施', ('trap', 'onegun'),
     ('星爆地雷', '霓虹脉冲雷', '极光冰封弹', '霜刺陷阱', '赤焰自爆桩', '苍穹轨道炮', '幽影诡雷', '岚风音爆雷', '熔核火山雷', '幻棱折射炮', '霆光电磁雷', '天穹陨石桩', '曦光灼爆雷', '冥河腐蚀雷', '苍雷爆破台', '曜斑歼灭炮'),
     ('踩踏星爆范围伤害', '脉冲连锁引爆', '触发冰封减速', '地刺穿刺爆发', '近身烈焰自爆', '单发轨道轰炸', '延迟追踪诡雷', '范围音爆震伤', '熔岩喷发灼烧', '折射光束炮击', '电磁瘫痪爆炸', '陨石砸落重击', '光爆范围灼烧', '酸蚀持续伤害', '连锁雷爆清场', '高爆日斑歼击')),
    ('火焰喷射', ('flamer',),
     ('星焰喷射塔', '霓虹焚风堡', '极光炽焰阵', '霜焰对冲炉', '赤龙火舌塔', '苍穹烈焰舱', '幽蓝鬼火堡', '岚风熔火塔', '天穹日冕炉', '幻棱等离子焰', '霆光爆燃塔', '熔芯龙息堡', '曦和太阳炉', '冥火喷射台', '苍炎喷吐塔', '曜日熔炉', '渊红焚城塔'),
     ('星焰扇形喷射', '霓虹焚风扫射', '极光束流灼烧', '冰焰交替喷射', '龙息长舌喷吐', '空投凝固燃烧', '鬼火追踪燃烧', '风助熔火横扫', '日冕高温喷流', '等离子束喷射', '电浆爆燃连锁', '熔芯重焰喷射', '太阳炉聚焰灼烧', '冥火持续阴燃', '苍炎锥形喷吐', '熔金喷流灼烧', '渊火全排焚烧')),
]

_NEW_T2_WORDS = ('增幅', '超频', '聚能', '破甲', '连锁', '折射', '共振', '过载', '速射', '精准', '压制', '穿透', '灼烧', '冻结', '扩散', '蓄能', '追猎', '校准', '协同', '裂变')
_NEW_T3_WORDS = ('核心', '极限', '合击', '解放', '跃迁', '爆发', '矩阵', '风暴', '星轨', '穹顶', '蜂群', '龙息', '棱镜', '雷网', '寒潮', '熔流', '追踪', '齐鸣', '破晓', '终式')
_NEW_ULT_WORDS = ('裂空', '星陨', '天崩', '永夜', '穹裂', '湮灭', '天罚', '凌霄', '渊潮', '雷狱', '幻域', '焚海', '破晓', '归墟', '星爆', '神裁', '流火', '鸣镝', '光临', '霜天', '炽阳', '岚舞', '冥涌', '霆裂', '曦轮')


def _td_install_new_facilities():
    global TD_CARDS_ORDER, TD_PRODUCERS
    _oc = {'mg': '机枪火力', 'minigun': '机枪火力', 'mortar': '炮击重炮', 'cannon': '炮击重炮', 'artillery': '炮击重炮',
           'missile': '爆破导弹', 'minefield': '爆破导弹', 'drone': '爆破导弹', 'sniper': '精准狙击', 'laser': '精准狙击',
           'icetower': '控制电磁', 'tesla': '控制电磁', 'barracks': '兵营哨所', 'watch': '兵营哨所', 'wall': '防御工事', 'bunker': '防御工事',
           'hospital': '医疗护盾', 'signal': '雷达支援', 'depot': '军费产出', 'oilfield': '军费产出', 'factory': '军费产出',
           'exchange': '军费产出', 'armory': '军费产出', 'treasury': '军费产出', 'trap': '一次性设施', 'onegun': '一次性设施', 'flamer': '火焰喷射'}
    for _k, _c in _oc.items():
        TD_CAT[_k] = _c
        TD_DEFS[_k]['cat'] = _c
    _combat = {'mg', 'minigun', 'mortar', 'cannon', 'artillery', 'missile', 'minefield', 'drone', 'sniper', 'laser', 'icetower', 'tesla', 'bunker', 'flamer', 'trap', 'onegun'}
    _eff_lbl = {'hospital': '治疗效能', 'barracks': '驻军战力', 'watch': '增幅光环', 'signal': '增速光环', 'depot': '产出效能', 'oilfield': '产出效能', 'factory': '产出效能', 'exchange': '产出效能', 'armory': '产出效能', 'treasury': '产出效能'}
    _idx = 0
    for _ci, _item in enumerate(_TD_NEW_CATS):
        _cat, _archs, _names, _descs = _item
        _n = len(_names)
        if len(_descs) != _n:
            raise RuntimeError('bad new facility data %s' % _cat)
        for _j in range(_n):
            _arch = _archs[_j % len(_archs)]
            _key = 'n%03d' % _idx
            _name = _names[_j]
            _desc = _descs[_j]
            _r = 1 + (_j * 5) // _n
            _vr = 0.94 + 0.03 * (_j % 5)
            _fm = (0.90 + 0.18 * (_r - 1)) * _vr
            _c1, _c2, _c3 = td_new_style_cols(_idx)
            _dout = td_col_mix(_c1, '#061018', 0.62)
            _bp = _idx % 10
            _cr = (_idx // 10) % 8
            _grp = _idx // 80
            _sd = (_grp + _idx % 5) % 5
            _shot = _idx % 20
            _trail = (_idx % 20 + _idx // 20) % 20
            _sk_dmg = round(0.012 + 0.001 * (_idx % 47) + 0.0001 * (_idx // 47), 4)
            _sk_spd = round(0.008 + 0.001 * ((_idx * 7) % 43) + 0.0001 * (_idx // 43), 4)
            _sk_rng = round(0.004 + 0.001 * ((_idx * 5) % 37), 4)
            _sk_splash = round(0.02 + 0.01 * ((_idx * 3) % 19), 2)
            _sk3_mul = round(0.12 + 0.01 * ((_idx * 5) % 19), 2)
            _sk5_mul = round(0.08 + 0.01 * ((_idx * 11) % 17), 2)
            _sk5_spd = round(0.04 + 0.01 * ((_idx * 13) % 15), 2)
            _sk5_rng = round(0.02 + 0.01 * ((_idx * 17) % 13), 2)
            _sk5_splash = round(0.10 + 0.04 * ((_idx * 19) % 11), 2)
            _auto_prob = 24 + ((_idx * 7) % 21)
            _ult_mul = round(1.08 + 0.01 * ((_idx * 7) % 53), 2)
            _ult_dur = round(0.86 + 0.02 * ((_idx * 11) % 19), 2)
            _ult_extra = int(_idx % 4)
            TD_NEW_META[_key] = {'idx': _idx, 'bp': _bp, 'cr': _cr, 'sd': _sd, 'v': _j, 'chassis': _j % 5, 'turret': (_j // 5) % 5,
                                 'shot': _shot, 'trail': _trail, 'sk_dmg': _sk_dmg, 'sk_spd': _sk_spd, 'sk_rng': _sk_rng,
                                 'sk_splash': _sk_splash, 'sk3_mul': _sk3_mul, 'sk5_mul': _sk5_mul, 'sk5_spd': _sk5_spd,
                                 'sk5_rng': _sk5_rng, 'sk5_splash': _sk5_splash, 'auto_prob': _auto_prob,
                                 'ult_mul': _ult_mul, 'ult_dur': _ult_dur, 'ult_extra': _ult_extra,
                                 'col': _c1, 'acc': _c2, 'alt': _c3, 'out': _dout,
                                 'hi': td_col_mix(_c1, '#ffffff', 0.58), 'dk': td_col_mix(_c1, _dout, 0.55),
                                 'mid': td_col_mix(_c1, _dout, 0.25)}
            B = TD_DEFS[_arch]
            _cost = max(30, int(round(B['cost'] * (0.85 + 0.20 * (_r - 1)) * _vr / 5.0) * 5))
            _rng = B['range'] if (B['range'] >= 999 or B['range'] <= 0) else int(round(B['range'] * (0.94 + 0.03 * ((_j * 2) % 5))))
            _cd = round(B['cd'] * (0.94 + 0.04 * ((_j * 3) % 5)), 2) if B['cd'] else 0.0
            _nd = {'name': _name, 'cost': _cost, 'hp': max(40.0, round(B['hp'] * _fm, 1)),
                   'dmg': round(B['dmg'] * _fm, 2) if B['dmg'] > 0 else 0.0,
                   'cd': _cd, 'range': _rng,
                   'splash': round(B['splash'] * (0.94 + 0.04 * (_j % 5)), 1) if B['splash'] > 0 else B['splash'],
                   'desc': _desc, 'map': _name, 'cat': _cat, 'arch': _arch, 'fac_mul': round(_fm, 3)}
            if 'prod' in B:
                _p = dict(B['prod'])
                _p['gold'] = round(float(_p.get('gold', 0.0)) * _fm, 1)
                _p['cd'] = round(float(_p.get('cd', 2.0)) * (0.94 + 0.04 * (_j % 5)), 2)
                _nd['prod'] = _p
            TD_DEFS[_key] = _nd
            TD_CARDS.append(_key)
            TD_NEW_CARDS.append(_key)
            TD_RARITY[_key] = _r
            TD_ARCH[_key] = _arch
            TD_CAT[_key] = _cat
            TD_CARD_CD[_key] = round(TD_CARD_CD.get(_arch, 3.0) * (0.92 + 0.02 * (_j % 5)), 2)
            TD_SHARDS[_key] = _name + '碎片'
            TD_SHARD_SHORT[_key] = _name
            TD_SHARD_COL[_key] = _c2
            TD_DTYPE[_key] = TD_DTYPE.get(_arch, 'rifle')
            TD_SKIN_TP[_key] = TD_SKIN_TP.get(_arch, 'rifle')
            _s2n = _name + '·' + _NEW_T2_WORDS[(_idx + _ci * 3) % len(_NEW_T2_WORDS)]
            _s3n = _name + '·' + _NEW_T3_WORDS[(_idx * 3 + _ci * 5) % len(_NEW_T3_WORDS)]
            _uname = _name + '·' + _NEW_ULT_WORDS[(_ci * 5 + _j * 7) % len(_NEW_ULT_WORDS)]
            _uline = '%s：倍率×%.2f·持续×%.2f·额外+%d' % (_uname, _ult_mul, _ult_dur, _ult_extra)
            if _arch in _combat:
                _sk2 = '%s：伤害+%.1f%%·射速+%.1f%%·射程+%.1f%%' % (_s2n, _sk_dmg * 100.0, _sk_spd * 100.0, _sk_rng * 100.0)
                _sk3 = '%s：溅射+%.0f%%/阶·伤害+%.1f%%·攻速+%.1f%%' % (_s3n, _sk_splash * 100.0, _sk_dmg * 200.0, _sk_spd * 200.0)
                _sk5 = '%s：觉伤+%.0f%%·倍率×%.2f·持续×%.2f' % (_uname, _sk5_mul * 100.0, _ult_mul, _ult_dur)
            else:
                _lb = _eff_lbl.get(_arch, '设施效能')
                _sk2 = '%s：%s×%.2f·每阶基础属性+22%%' % (_s2n, _lb, _fm)
                _sk3 = '%s：%s+%.0f%%·耐久+22%%' % (_s3n, _lb, _sk3_mul * 100.0)
                _sk5 = '%s：觉效+%.0f%%·倍率×%.2f·持续×%.2f' % (_uname, _sk5_mul * 100.0, _ult_mul, _ult_dur)
            TD_SKILL_FULL[_key] = ('基础形态：' + _desc, _sk2, _sk3,
                                   '速成开大：种下时%d%%概率自动触发「%s」' % (_auto_prob, _uname), _sk5)
            TD_ULT_NAME[_key] = _uname
            TD_ULT_DESC[_key] = _uline
            if _arch in TD_PROD_SPECIAL:
                TD_PROD_SPECIAL[_key] = TD_PROD_SPECIAL[_arch]
            _sc1, _sc2, _sc3 = _c2, _c3, td_col_mix(_c1, '#ffffff', 0.28)
            _sk1 = {'name': _name + '·专武', 'price': 120, 'col': _sc1, 'desc': '大招强化：终极技能持续与威力+30%', 'eff': {'ult_dmg': 1.3, 'ult_dur': 1.5}}
            if _arch in TD_PRODUCERS:
                _sk2d = {'name': _name + '·速产', 'price': 150, 'col': _sc2, 'desc': '产出强化：军费产出+25%、间隔-15%', 'eff': {'prod': 0.25, 'pspd': 0.15}}
                _sk3d = {'name': _name + '·丰产', 'price': 180, 'col': _sc3, 'desc': '收益强化：军费产出+15%、大招+20%', 'eff': {'prod': 0.15, 'ult_dmg': 1.2}}
            elif _arch == 'wall':
                _sk2d = {'name': _name + '·玄铁', 'price': 150, 'col': _sc2, 'desc': '耐久强化：工事耐久+35%', 'eff': {'hp': 0.35}}
                _sk3d = {'name': _name + '·荆棘', 'price': 180, 'col': _sc3, 'desc': '反伤强化：反伤+50%、耐久+15%', 'eff': {'refl': 0.5, 'hp': 0.15}}
            elif _arch == 'barracks':
                _sk2d = {'name': _name + '·固守', 'price': 150, 'col': _sc2, 'desc': '耐久强化：兵营耐久+30%', 'eff': {'hp': 0.30}}
                _sk3d = {'name': _name + '·精兵', 'price': 180, 'col': _sc3, 'desc': '普攻强化：驻守步兵伤害+25%', 'eff': {'dmg': 0.25}}
            elif _arch in ('watch', 'signal'):
                _sk2d = {'name': _name + '·金鹰', 'price': 150, 'col': _sc2, 'desc': '光环强化：相邻光环+10%', 'eff': {'aura': 0.10}}
                _sk3d = {'name': _name + '·铁壁', 'price': 180, 'col': _sc3, 'desc': '耐久强化：设施耐久+35%', 'eff': {'hp': 0.35}}
            elif _arch == 'hospital':
                _sk2d = {'name': _name + '·坚固', 'price': 150, 'col': _sc2, 'desc': '耐久强化：医院耐久+30%', 'eff': {'hp': 0.30}}
                _sk3d = {'name': _name + '·急救', 'price': 180, 'col': _sc3, 'desc': '治疗强化：修理效率+30%', 'eff': {'aura': 0.30}}
            elif _arch in ('trap', 'onegun'):
                _sk2d = {'name': _name + '·烈焰', 'price': 150, 'col': _sc2, 'desc': '爆炸强化：伤害+25%、范围+15%', 'eff': {'dmg': 0.25, 'range': 0.15}}
                _sk3d = {'name': _name + '·寒霜', 'price': 180, 'col': _sc3, 'desc': '控制强化：爆炸减速/冰冻强化', 'eff': {'slow': 1.5}}
            else:
                _sk2d = {'name': _name + '·夜枭', 'price': 150, 'col': _sc2, 'desc': '普攻强化：伤害+25%、射速+15%', 'eff': {'dmg': 0.25, 'spd': 0.15}}
                _sk3d = {'name': _name + '·远火', 'price': 180, 'col': _sc3, 'desc': '普攻强化：射程+15%、伤害+15%', 'eff': {'dmg': 0.15, 'range': 0.15}}
            TD_SKINS[_key] = [_sk1, _sk2d, _sk3d]
            _idx += 1
    if _idx != 200:
        raise RuntimeError('new facility count %d' % _idx)
    TD_CARDS_ORDER = sorted(TD_CARDS, key=lambda _k: (TD_RARITY.get(_k, 1), TD_DEFS[_k]['cost'], TD_CARDS.index(_k)))
    TD_PRODUCERS = tuple(k for k in TD_CARDS if 'prod' in TD_DEFS[k])


def _td_install_orig_unique():
    _pult = {'depot': ('补给空投', '立即获得8次产出军费，8秒内产出提速'),
             'oilfield': ('油脉喷涌', '立即获得8次产出军费，油田持续增产8秒'),
             'factory': ('流水线总攻', '立即获得8次产出军费，并短暂提升周边产能'),
             'exchange': ('军需牛市', '立即获得8次当前产出军费，行情持续走高8秒'),
             'armory': ('兵工全开', '立即获得8次产出军费，兵工厂全速运转8秒'),
             'treasury': ('金库倾泻', '立即获得8次产出军费，金库持续结算8秒')}
    for _oi, _k in enumerate(TD_ORIG_CARDS):
        _nm = TD_DEFS[_k]['name']
        _un = TD_ULT_NAME.get(_k, '终极技能')
        if _k in _pult:
            _un, _ubase = _pult[_k]
            TD_ULT_NAME[_k] = _un
            TD_ULT_DESC[_k] = '%s：%s（%s专属）' % (_un, _ubase, _nm)
        _prob = 30 + (_oi * 3) % 13
        _sf = list(TD_SKILL_FULL[_k])
        _sf[0] = '基础形态：%s（%s专属）' % (TD_DEFS[_k]['desc'], _nm)
        _sf[3] = '速成大招：种下时%d%%概率自动触发「%s」' % (_prob, _un)
        TD_SKILL_FULL[_k] = tuple(_sf)
        _td = {'sk_dmg': round(0.012 + (_oi % 9) * 0.003, 4),
               'sk_spd': round(0.008 + (_oi % 7) * 0.004, 4),
               'sk_rng': round(0.004 + (_oi % 5) * 0.002, 4),
               'ult_mul': round(1.05 + (_oi % 11) * 0.02, 3),
               'ult_dur': round(0.88 + (_oi % 9) * 0.03, 3),
               'ult_extra': int(_oi % 3)}
        TD_ORIG_TUNE[_k] = _td
        TD_ULT_DESC[_k] = TD_ULT_DESC[_k]


_td_install_orig_unique()
_td_install_new_facilities()


def td_skill_full(kind, star):
    return TD_SKILL_FULL[kind][max(1, min(5, int(star))) - 1]


def td_draw_codex_detail(T):
    cv = T['cv']
    td_search_sync(T, None)
    cv.delete('all')
    kind = T.get('codex_sel')
    D = TD_DEFS[kind]
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    cv.create_rectangle(0, 0, TD_W, 74, fill='#0b1219', outline='')
    cv.create_text(30, 37, anchor='w', text='图 鉴 · ' + D['name'] + ' 详情', fill='#ffe27a', font=('Microsoft YaHei', 24, 'bold'))
    _drc = TD_RARITY_COL[TD_RARITY[kind]]
    cv.create_rectangle(392, 21, 446, 53, fill=_drc, outline='#ffffff', width=2)
    cv.create_text(419, 37, text=TD_RARITY_NAMES[TD_RARITY[kind]] + '卡', fill='#0b1219', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(860, 19, 1020, 57, fill='#243447', outline='#6fb39f')
    cv.create_text(940, 38, text='◀ 返回图鉴', fill='#eafff6', font=('Microsoft YaHei', 11, 'bold'))
    cv.create_rectangle(1030, 19, 1210, 57, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1120, 38, text='返回主页', fill='#ffd6cf', font=('Microsoft YaHei', 11, 'bold'))
    if not isinstance(T.get('demos'), dict):
        td_demo_init(T)
    _lv = td_level(kind)
    if 'demo_preview' not in T or not isinstance(T.get('demo_preview'), dict):
        T['demo_preview'] = {}
    if T['demo_preview'].get(kind) is None:
        T['demo_preview'][kind] = max(1, _lv)
    _pv = max(1, min(TD_MAXSTAR, int(T['demo_preview'][kind])))
    T['demo_preview'][kind] = _pv
    sm = td_star_mul(_pv)
    cv.create_rectangle(56, 128, 496, 408, fill='#16232f', outline=('#ffd35a' if _pv != _lv else '#3a5270'), width=2)
    td_draw_demo(cv, kind, T['demos'].get(kind) or td_demo_init(T) or T['demos'][kind], 70, 150, 2.4, _pv)
    _sk_owned = td_skin_worn(kind)
    _wi = td_skin_worn_idx(kind)
    _sk_worn = _wi >= 0
    _sk = TD_SKINS[kind][_wi if _wi >= 0 else 0]
    if _sk_worn:
        cv.create_rectangle(64, 136, 488, 400, outline=_sk['col'], width=3, dash=(8, 5))
    cv.create_text(276, 426, text='★%d %s%s' % (_pv, ('产出演示' if kind in TD_PRODUCERS else '打击示范'), ('（当前已解锁）' if _pv <= _lv else '（未解锁 · 预览）')), fill=('#ffd35a' if _pv != _lv else '#9fc3f0'), font=('Microsoft YaHei', 11, 'bold'))
    if _pv == 4:
        cv.create_text(276, 447, text='大招效果：' + TD_ULT_DESC[kind], fill='#ffe27a', font=('Microsoft YaHei', 9, 'bold'))
    elif _pv == 5:
        cv.create_text(276, 447, text='★5 技能：' + TD_SKILL_FULL[kind][4], fill='#ffe27a', font=('Microsoft YaHei', 9, 'bold'))
    cv.create_text(70, 468, anchor='w', text='分类：%s   ·   造价：%d 军费   ·   专属碎片：%s' % (td_cat_of(kind), D['cost'], TD_SHARDS[kind]), fill='#f4c64e', font=('Microsoft YaHei', 11, 'bold'))
    if kind in TD_PRODUCERS:
        _ppv = td_prod_base_amount(kind, _pv)
        _pivv = float((D.get('prod') or {}).get('cd', 2.0))
        cv.create_text(70, 494, anchor='w', text='★%d 属性  耐久：%d   ·   基础产出：%d 军费 / %.1fs' % (_pv, int(D['hp'] * sm), _ppv, _pivv), fill='#cfe4ff', font=('Microsoft YaHei', 11))
    else:
        cv.create_text(70, 494, anchor='w', text='★%d 属性  耐久：%d   ·   伤害：%s   ·   冷却：%s' % (_pv, int(D['hp'] * sm), ('%.1f' % (D['dmg'] * sm)) if D['dmg'] > 0 else '无', ('%.2fs' % D['cd']) if D['dmg'] > 0 else '—'), fill='#cfe4ff', font=('Microsoft YaHei', 11))
    cv.create_text(70, 520, anchor='w', text='射程：%s   ·   卡牌冷却：%.1fs   ·   每阶属性 +22%%' % ('全图' if td_arch(kind) in ('missile', 'sniper', 'artillery', 'drone') else (str(D['range']) if D['range'] else '—'), TD_CARD_CD.get(kind, 3.0)), fill='#9fc3f0', font=('Microsoft YaHei', 11))
    cv.create_text(70, 548, anchor='w', text=D['desc'], fill='#d8e6f2', font=('Microsoft YaHei', 14, 'bold'))
    cv.create_text(70, 576, anchor='w', text='持有 %s ×%d' % (TD_SHARDS[kind], td_shard_get(kind)), fill=TD_SHARD_COL.get(kind, '#c9a25a'), font=('Microsoft YaHei', 12, 'bold'))
    cv.create_text(70, 604, anchor='w', text='战斗卡牌置顶并带冷却；升阶仅在图鉴进行，永久生效。', fill='#7f93aa', font=('Microsoft YaHei', 10))
    for _si, _skc2 in enumerate(TD_SKINS[kind]):
        _sx = 56 + _si * 148
        _own2 = td_skin_owned(kind, _si)
        _worn2 = (_wi == _si)
        cv.create_rectangle(_sx, 620, _sx + 140, 706, fill=('#163a32' if _worn2 else '#1a2633'), outline=(_skc2['col'] if _own2 else '#3a5270'), width=(3 if _worn2 else 1))
        cv.create_text(_sx + 8, 635, anchor='w', text=_skc2['name'], fill=_skc2['col'], font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(_sx + 132, 635, anchor='e', text=('%d/%d' % (_si + 1, len(TD_SKINS[kind]))), fill='#7f93aa', font=('Microsoft YaHei', 7))
        _ds = _skc2['desc']
        if len(_ds) > 15:
            _ln1, _ln2 = _ds[:15], _ds[15:]
            cv.create_text(_sx + 8, 654, anchor='w', text=_ln1, fill='#bfe4ff', font=('Microsoft YaHei', 7))
            cv.create_text(_sx + 8, 668, anchor='w', text=_ln2, fill='#bfe4ff', font=('Microsoft YaHei', 7))
        else:
            cv.create_text(_sx + 8, 656, anchor='w', text=_ds, fill='#bfe4ff', font=('Microsoft YaHei', 7))
        _stt = '已穿戴 · 点此卸下' if _worn2 else ('已拥有 · 点此穿戴' if _own2 else '未拥有 · %d 经费' % _skc2['price'])
        cv.create_text(_sx + 8, 692, anchor='w', text=_stt, fill=('#8fe3a0' if _own2 else '#ff9a8a'), font=('Microsoft YaHei', 7, 'bold'))
    _dword = '产出演示' if kind in TD_PRODUCERS else '打击示范'
    cv.create_text(600, 112, anchor='w', text='升 阶 路 线（点击任意星级预览该阶%s）' % _dword, fill='#ffe27a', font=('Microsoft YaHei', 14, 'bold'))
    for st in range(1, 6):
        yy = 132 + (st - 1) * 88
        unlocked = _lv >= st
        cur = _lv == st
        selp = _pv == st
        bg = '#2a3d55' if selp else ('#1f3348' if cur else ('#162a22' if unlocked else '#141d27'))
        oc = '#ffe27a' if selp else ('#6fb39f' if cur else ('#3f8f78' if unlocked else '#2c3d50'))
        cv.create_rectangle(574, yy, 1206, yy + 78, fill=bg, outline=oc, width=(3 if selp else 1))
        cv.create_text(592, yy + 22, anchor='w', text='★%d' % st, fill=('#ffd35a' if (unlocked or selp) else '#71808f'), font=('Microsoft YaHei', 15, 'bold'))
        _lbl = ('已解锁' if unlocked else '未解锁') + (' · 当前' if cur else '') + ('  ▶预览中' if selp else '')
        cv.create_text(630, yy + 22, anchor='w', text=_lbl, fill=('#ffe27a' if selp else ('#8fd0a0' if unlocked else '#7a8a9a')), font=('Microsoft YaHei', 10, 'bold'))
        cv.create_text(1190, yy + 22, anchor='e', text='消耗 %d %s' % (TD_STAR_COST[st - 1], TD_SHARDS[kind]), fill='#c9a25a', font=('Microsoft YaHei', 9, 'bold'))
        cv.create_text(592, yy + 48, anchor='w', text=td_skill_full(kind, st), fill=('#e8f2fa' if unlocked else '#a8b8c8'), font=('Microsoft YaHei', 11))
        cv.create_text(592, yy + 66, anchor='w', text=('解锁条件：%d %s' % (TD_STAR_COST[st - 1], TD_SHARDS[kind])) if st == 1 else ('升阶到 ★%d 消耗 %d' % (st, TD_STAR_COST[st - 1])), fill='#6f879c', font=('Microsoft YaHei', 8))
    _have = td_shard_get(kind)
    if _lv < TD_MAXSTAR:
        _cost = td_shard_cost(_lv)
        _can = _have >= _cost
        cv.create_rectangle(760, 596, 1190, 656, fill=('#3f8f78' if _can else '#243447'), outline=('#8fe3a0' if _can else '#4a5f76'), width=2)
        _bt = ('解锁 ★1 · 消耗 %d %s（持有 %d）' % (_cost, TD_SHARDS[kind], _have)) if _lv == 0 else ('升阶到 ★%d · 消耗 %d %s（持有 %d）' % (_lv + 1, _cost, TD_SHARDS[kind], _have))
        cv.create_text(975, 626, text=_bt, fill=('#eafff6' if _can else '#8a97a6'), font=('Microsoft YaHei', 13, 'bold'))
    else:
        cv.create_rectangle(760, 596, 1190, 656, fill='#2a2f38', outline='#6b5a2a', width=2)
        cv.create_text(975, 626, text='已满阶 ★5 · 终极觉醒', fill='#c9a25a', font=('Microsoft YaHei', 14, 'bold'))
    _msg = T.get('codex_msg')
    if _msg:
        cv.create_text(620, 700, text=_msg[0], fill=_msg[1], font=('Microsoft YaHei', 13, 'bold'))
    cv.create_text(620, 744, text='点击左侧 ★1-★5 任意一阶即可预览该阶%s · 通关宝箱10连抽得专属碎片' % _dword, fill='#8fd0a0', font=('Microsoft YaHei', 10))


def td_draw_codex(T):
    if T.get('codex_tab', 0) == 0 and T.get('codex_sel'):
        td_draw_codex_detail(T)
        return
    cv = T['cv']
    cv.delete('all')
    cv.create_rectangle(0, 0, TD_W, TD_H, fill='#101822', outline='')
    td_ensure_prog()
    if T.get('codex_tab', 0) == 0:
        if not isinstance(T.get('demos'), dict):
            td_demo_init(T)
        _cards = td_codex_cards(T)
        _cat = T.get('codex_cat', '全部') or '全部'
        _rows = (len(_cards) + 3) // 4
        _ms = max(0, _rows * 318 - 624)
        _sc = max(0, min(_ms, int(T.get('codex_scroll', 0) or 0)))
        T['codex_scroll'] = _sc
        for i, kind in enumerate(_cards):
            cx = 24 + (i % 4) * 302
            cy = 92 + (i // 4) * 318 - _sc
            if cy + 300 < 86 or cy > 710:
                continue
            D = TD_DEFS[kind]
            _rc = TD_RARITY_COL[TD_RARITY[kind]]
            _up = td_can_upgrade(kind)
            cv.create_rectangle(cx, cy, cx + 286, cy + 300, fill=_rc, outline=('#ff9a3c' if _up else '#ffffff'), width=(4 if _up else 2))
            cv.create_rectangle(cx, cy, cx + 286, cy + 34, fill=td_col_mix(_rc, '#0b1219', 0.16), outline='')
            _lv = td_level(kind)
            cv.create_text(cx + 12, cy + 17, anchor='w', text=D['name'], fill=('#0b1620' if _lv >= 1 else '#46545e'), font=('Microsoft YaHei', 14, 'bold'))
            cv.create_rectangle(cx + 186, cy + 7, cx + 218, cy + 28, fill='#0b1219', outline=_rc, width=1)
            cv.create_text(cx + 202, cy + 17, text=TD_RARITY_NAMES[TD_RARITY[kind]], fill=_rc, font=('Microsoft YaHei', 9, 'bold'))
            cv.create_text(cx + 274, cy + 17, anchor='e', text=('★%d 阶' % _lv) if _lv >= 1 else '未解锁', fill=('#1d3345' if _lv >= 1 else '#7a1f1f'), font=('Microsoft YaHei', 10, 'bold'))
            td_draw_demo(cv, kind, T['demos'].get(kind) or td_demo_init(T) or T['demos'][kind], cx + 58, cy + 48)
            sm = td_star_mul(max(1, _lv))
            cv.create_text(cx + 16, cy + 168, anchor='w', text='%s类 · 造价 %d · %s' % (TD_CAT_SHORT.get(td_cat_of(kind), '其他'), D['cost'], TD_SHARDS[kind]), fill='#3a2a00', font=('Microsoft YaHei', 8, 'bold'))
            cv.create_text(cx + 16, cy + 188, anchor='w', text='耐久：%d  ·  伤害：%s  ·  冷却：%s' % (int(D['hp'] * sm), ('%.1f' % (D['dmg'] * sm)) if D['dmg'] > 0 else '无', ('%.2fs' % D['cd']) if D['dmg'] > 0 else '—'), fill='#142634', font=('Microsoft YaHei', 8))
            cv.create_text(cx + 16, cy + 210, anchor='w', text=D['desc'], fill='#0b1620', font=('Microsoft YaHei', 10, 'bold'))
            cv.create_text(cx + 16, cy + 234, anchor='w', text=td_skill_short(kind, max(1, _lv)), fill=('#0d3a28' if _lv >= 1 else '#7a1f1f'), font=('Microsoft YaHei', 8, 'bold'))
            nxt = ('下阶：' + td_skill_short(kind, _lv + 1)) if _lv < TD_MAXSTAR else '已满阶 · 终极觉醒'
            cv.create_text(cx + 16, cy + 254, anchor='w', text=nxt, fill='#22343f', font=('Microsoft YaHei', 8))
            _have = td_shard_get(kind)
            if _lv < TD_MAXSTAR:
                _cost = td_shard_cost(_lv)
                _can = _have >= _cost
                cv.create_rectangle(cx + 150, cy + 262, cx + 276, cy + 292, fill=('#1c6b45' if _can else '#20323f'), outline=('#fff2a0' if _can else '#cbd8e4'))
                _bt = ('解锁 ★1 · %d' % _cost) if _lv == 0 else ('升阶 ★%d · %d' % (_lv + 1, _cost))
                cv.create_text(cx + 213, cy + 277, text=_bt, fill=('#ffffff' if _can else '#e8f0f8'), font=('Microsoft YaHei', 9, 'bold'))
            else:
                cv.create_rectangle(cx + 150, cy + 262, cx + 276, cy + 292, fill='#20323f', outline='#fff2a0')
                cv.create_text(cx + 213, cy + 277, text='已满阶 ★5', fill='#ffe9a0', font=('Microsoft YaHei', 9, 'bold'))
            cv.create_text(cx + 16, cy + 270, anchor='w', text='持有 %s ×%d' % (TD_SHARD_SHORT[kind], _have), fill='#2a1f00', font=('Microsoft YaHei', 9, 'bold'))
            cv.create_text(cx + 16, cy + 286, anchor='w', text=('★ 可升级 · 每阶+22%' if _up else '每阶属性 +22%'), fill=('#8a4b00' if _up else '#22343f'), font=('Microsoft YaHei', 7, 'bold' if _up else 'normal'))
        _cq = (T.get('codex_q') or '').strip()
        if not _cards:
            if _cq:
                _bm = td_bld_filtered(T)
                if _bm:
                    cv.create_text(620, 240, text='塔防设施中没有「%s」' % _cq, fill='#ffe27a', font=('Microsoft YaHei', 22, 'bold'))
                    cv.create_text(620, 288, text='但在「战场建筑」中找到 %d 种（大战 · 攻城/守城战场由守方布置）：' % len(_bm), fill='#e0c341', font=('Microsoft YaHei', 13, 'bold'))
                    for _j, _bk in enumerate(_bm[:3]):
                        _bd = BUILDINGS[_bk]
                        _bc = _bd.get('color', '#e0c341')
                        _by = 330 + _j * 96
                        cv.create_rectangle(170, _by, 1070, _by + 82, fill='#16222f', outline=_bc, width=2)
                        cv.create_polygon(198, _by + 41, 212, _by + 24, 226, _by + 41, 212, _by + 58, fill=_bc, outline='')
                        cv.create_text(246, _by + 24, anchor='w', text=_bd['name'], fill=_bc, font=('Microsoft YaHei', 14, 'bold'))
                        cv.create_text(246, _by + 52, anchor='w', text=_bd['desc'], fill='#e9f2fb', font=('Microsoft YaHei', 9))
                    cv.create_text(620, 660, text='点顶部「战场建筑」页签查看全部战场建筑', fill='#9fc3f0', font=('Microsoft YaHei', 11, 'bold'))
                else:
                    cv.create_text(620, 360, text='没有匹配「%s」的设施' % _cq, fill='#ffe27a', font=('Microsoft YaHei', 22, 'bold'))
                    cv.create_text(620, 404, text='可按设施名、分类、技能、大招、碎片名或编号搜索（多个关键字用空格分隔）· 点右上角 × 清空', fill='#9fc3f0', font=('Microsoft YaHei', 11))
            else:
                cv.create_text(620, 380, text='当前分类暂无设施', fill='#9fc3f0', font=('Microsoft YaHei', 18, 'bold'))
        cv.create_rectangle(0, 710, TD_W, TD_H, fill='#101822', outline='')
        td_draw_cat_tabs(cv, _cat, 716, 744, 24, 1196)
        cv.create_text(620, 764, text='上下滑动 · 当前分类 %s：%d 种（共 %d 种设施）· 可升级设施优先置顶 · 强度 白<绿<蓝<紫<橙 · 点击卡片查看升阶详情与演示%s' % (_cat, len(_cards), len(TD_CARDS), ((' · 搜索「%s」命中 %d 种' % (_cq, len(_cards))) if _cq else ' · 右上角可搜索')), fill='#9fc3f0', font=('Microsoft YaHei', 8, 'bold'))
        _msg = T.get('codex_msg')
        if _msg:
            cv.create_text(620, 778, text=_msg[0], fill=_msg[1], font=('Microsoft YaHei', 9, 'bold'))
        td_draw_scrollbar(cv, _ms, _sc, 86, 710)
    elif T.get('codex_tab', 0) == 1:
        evs = td_enemy_filtered(T)
        _rows = (len(evs) + 3) // 4
        _ms = max(0, _rows * 334 - 640)
        _sc = max(0, min(_ms, int(T.get('enemy_scroll', 0) or 0)))
        T['enemy_scroll'] = _sc
        for i, et in enumerate(evs):
            E = TD_ENEMIES[et]
            cx = 24 + (i % 4) * 302
            cy = 92 + (i // 4) * 334 - _sc
            if cy + 310 < 86 or cy > 710:
                continue
            _spc = E.get('special') is not None
            cv.create_rectangle(cx, cy, cx + 286, cy + 310, fill='#16232f', outline=('#c9a2ff' if _spc else '#3a5270'), width=(3 if _spc else 2))
            cv.create_rectangle(cx, cy, cx + 286, cy + 34, fill=('#3b2c52' if _spc else '#3a2226'), outline='')
            cv.create_text(cx + 12, cy + 17, anchor='w', text=E['name'], fill=('#f0dcff' if _spc else '#ffb3a8'), font=('Microsoft YaHei', 13, 'bold'))
            cv.create_text(cx + 276, cy + 17, anchor='e', text=td_enemy_tag(et), fill=('#d9b0ff' if _spc else '#c98f86'), font=('Microsoft YaHei', 9, 'bold'))
            cv.create_rectangle(cx + 18, cy + 44, cx + 268, cy + 166, fill='#1c3327', outline='#2f5a40')
            _sc_draw = float(E.get('scale', 4.0 if et == 'boss' else 3.0))
            _sc_draw = min(4.2, max(2.0, _sc_draw))
            _sx, _sy = cx + 143, cy + 104
            if E.get('heal'):
                cv.create_oval(_sx - 42, _sy - 36, _sx + 42, _sy + 42, outline='#6fe0a0', width=2, dash=(4, 3))
                cv.create_line(_sx, _sy - 28, _sx, _sy - 16, fill='#8fe3a0', width=3)
                cv.create_line(_sx - 6, _sy - 22, _sx + 6, _sy - 22, fill='#8fe3a0', width=3)
            if E.get('shoot'):
                cv.create_line(_sx - 26, _sy - 4, _sx - 58, _sy - 4, fill='#ff9a5a', width=3, capstyle='round')
                cv.create_oval(_sx - 64, _sy - 8, _sx - 56, _sy, fill='#ffe27a', outline='#ff6a24')
            if E.get('boom'):
                cv.create_oval(_sx - 16, _sy + 14, _sx + 16, _sy + 38, outline='#ff8a3c', width=2, dash=(3, 2))
                cv.create_text(_sx + 24, _sy + 22, text='!', fill='#ff8a3c', font=('Microsoft YaHei', 13, 'bold'))
            if E.get('lob'):
                cv.create_oval(_sx - 72, _sy + 10, _sx - 36, _sy + 46, outline='#ffb066', width=2, dash=(4, 3))
                cv.create_text(_sx - 54, _sy + 28, text='爆', fill='#ffb066', font=('Microsoft YaHei', 10, 'bold'))
            if E.get('aura'):
                cv.create_oval(_sx - 46, _sy - 36, _sx + 46, _sy + 40, outline='#ffd27a', width=2, dash=(4, 3))
            if E.get('rage'):
                cv.create_text(_sx + 52, _sy - 30, text='怒', fill='#ff7a5a', font=('Microsoft YaHei', 10, 'bold'))
            if _spc:
                cv.create_oval(_sx - 52, _sy - 40, _sx + 52, _sy + 46, outline='#c9a2ff', width=2, dash=(2, 4))
            td_draw_soldier(cv, _sx, _sy, td_et_of(et), 'E', _sc_draw, -1, False, tint=E.get('col'))
            _st = '血量 %.0f  ·  速度 %.0f  ·  攻击 %.0f' % (E['hp'], E['spd'], E['dps'])
            if E.get('shield'):
                _st += '  ·  护盾%d%%' % int(round(float(E['shield']) * 100))
            cv.create_text(cx + 14, cy + 182, anchor='w', text=_st, fill='#ffd6cf', font=('Microsoft YaHei', 8, 'bold'))
            cv.create_text(cx + 14, cy + 201, anchor='w', text='每波血量 +13%%  ·  击倒概率掉经费%s' % ('  ·  第12关奖励' if False else ''), fill='#f4c64c', font=('Microsoft YaHei', 8))
            cv.create_text(cx + 14, cy + 220, anchor='nw', text=TD_ENEMY_DESC.get(et, ''), fill='#bfe4ff', font=('Microsoft YaHei', 8), width=256, justify='left')
        _cq = (T.get('codex_q') or '').strip()
        if not evs:
            if _cq:
                cv.create_text(620, 360, text='没有匹配「%s」的敌军' % _cq, fill='#ffe27a', font=('Microsoft YaHei', 22, 'bold'))
                cv.create_text(620, 404, text='可按敌军名、类型标签（射击/治疗/自爆/光环/突进/重甲/特殊）或编号搜索 · 点右上角 × 清空', fill='#ffb3a8', font=('Microsoft YaHei', 11))
            else:
                cv.create_text(620, 380, text='暂无敌军情报', fill='#ffb3a8', font=('Microsoft YaHei', 18, 'bold'))
        cv.create_rectangle(0, 714, TD_W, TD_H, fill='#101822', outline='')
        cv.create_text(620, 735, text='上下滑动浏览 · 共 %d 种敌军（含 10 种时空特殊敌军）· 射击/治疗/自爆/光环/暴怒/分裂/护盾各有应对%s' % (len(evs), ((' · 搜索「%s」命中 %d 种' % (_cq, len(evs))) if _cq else ' · 右上角可搜索')), fill='#ffb3a8', font=('Microsoft YaHei', 10, 'bold'))
        td_draw_scrollbar(cv, _ms, _sc, 86, 710)
    else:
        _blds = td_bld_filtered(T)
        _rows = (len(_blds) + 2) // 3
        _ms = max(0, _rows * 176 - 620)
        _sc = max(0, min(_ms, int(T.get('bld_scroll', 0) or 0)))
        T['bld_scroll'] = _sc
        for i, bk in enumerate(_blds):
            D = BUILDINGS[bk]
            col = D.get('color', '#e0c341')
            cx = 24 + (i % 3) * 392
            cy = 92 + (i // 3) * 176 - _sc
            if cy + 168 < 86 or cy > 706:
                continue
            cv.create_rectangle(cx, cy, cx + 368, cy + 166, fill='#16222f', outline=col, width=2)
            cv.create_rectangle(cx, cy, cx + 368, cy + 36, fill='#0f1a24', outline='')
            cv.create_polygon(cx + 22, cy + 18, cx + 34, cy + 8, cx + 46, cy + 18, cx + 34, cy + 28, fill=col, outline='')
            cv.create_text(cx + 58, cy + 18, anchor='w', text=D['name'], fill=col, font=('Microsoft YaHei', 14, 'bold'))
            cv.create_text(cx + 358, cy + 18, anchor='e', text='战场建筑', fill='#9fc3f0', font=('Microsoft YaHei', 9, 'bold'))
            cv.create_text(cx + 14, cy + 52, anchor='nw', text=D['desc'], fill='#e9f2fb', font=('Microsoft YaHei', 10), width=340, justify='left')
            cv.create_text(cx + 14, cy + 148, anchor='w', text='仅在大战（攻城 / 守城）战场由守方布置 · 编号 %s' % bk, fill='#8fb5d6', font=('Microsoft YaHei', 8))
        _cq = (T.get('codex_q') or '').strip()
        if not _blds:
            if _cq:
                cv.create_text(620, 360, text='没有匹配「%s」的战场建筑' % _cq, fill='#ffe27a', font=('Microsoft YaHei', 22, 'bold'))
                cv.create_text(620, 404, text='可按建筑名或功能描述搜索（如：前线机场 / 轰炸 / 治疗 / 炮击）· 点右上角 × 清空', fill='#9fc3f0', font=('Microsoft YaHei', 11))
            else:
                cv.create_text(620, 380, text='暂无战场建筑', fill='#9fc3f0', font=('Microsoft YaHei', 18, 'bold'))
        cv.create_rectangle(0, 710, TD_W, TD_H, fill='#101822', outline='')
        cv.create_text(620, 742, text='大战（攻城 / 守城）战场建筑 · 共 %d 种 · 由守方布置在战场内 · 含前线机场：每18秒呼叫轰炸机投下三枚航弹%s' % (len(_blds), ((' · 搜索「%s」命中 %d 种' % (_cq, len(_blds))) if _cq else ' · 右上角可搜索')), fill='#e0c341', font=('Microsoft YaHei', 10, 'bold'))
        td_draw_scrollbar(cv, _ms, _sc, 86, 710)
    cv.create_rectangle(0, 0, TD_W, 84, fill='#101822', outline='')

    cv.create_rectangle(0, 0, TD_W, 74, fill='#0b1219', outline='')
    _ctb = int(T.get('codex_tab', 0) or 0)
    cv.create_text(30, 37, anchor='w', text='图 鉴 · ' + ('防御设施' if _ctb == 0 else ('敌军情报' if _ctb == 1 else '战场建筑')), fill='#ffe27a', font=('Microsoft YaHei', 24, 'bold'))
    cv.create_rectangle(420, 19, 620, 57, fill=('#3f8f78' if _ctb == 0 else '#243447'), outline='#6fb39f')
    cv.create_text(520, 38, text='防御设施', fill='#eafff6', font=('Microsoft YaHei', 12, 'bold'))
    cv.create_rectangle(630, 19, 830, 57, fill=('#3f8f78' if _ctb == 1 else '#243447'), outline='#6fb39f')
    cv.create_text(730, 38, text='敌军情报', fill='#eafff6', font=('Microsoft YaHei', 12, 'bold'))
    cv.create_rectangle(840, 19, 1040, 57, fill=('#3f8f78' if _ctb == 2 else '#243447'), outline='#6fb39f')
    cv.create_text(940, 38, text='战场建筑', fill='#eafff6', font=('Microsoft YaHei', 12, 'bold'))
    cv.create_rectangle(1080, 19, 1210, 57, fill='#5a2a2a', outline='#a05050')
    cv.create_text(1145, 38, text='返回主页', fill='#ffd6cf', font=('Microsoft YaHei', 11, 'bold'))
    if _ctb == 0 and T.get('codex_sel'):
        td_search_sync(T, None)
    else:
        td_search_draw(cv, T, 'codex')


def td_press(T, x, y):
    _si = td_scroll_info(T)
    if _si and 1204 <= x <= 1240 and _si[2] - 10 <= y <= _si[3] + 12:
        T['scroll_drag'] = True
        T['shop_drag'] = True
        td_scroll_to(T, y)
        return
    if T.get('screen', 'game') == 'game' and T.get('state') in ('prep', 'fight') and 424 <= x <= 560 and 4 <= y <= 40:
        if T.get('charge', 0) > 0:
            T['drag_energy'] = True
            T['drag_xy'] = (x, y)
        else:
            td_fx(T, 'text', 620, 430, '没有能量石：击杀敌人概率掉落', 1.1)
        return
    td_click(T, x, y)


def td_drag(T, x, y):
    if T.get('shop_drag') or T.get('scroll_drag'):
        td_scroll_to(T, y)
        return
    if T.get('drag_energy'):
        T['drag_xy'] = (x, y)


def td_release(T, x, y):
    if T.get('shop_drag') or T.get('scroll_drag'):
        T['shop_drag'] = False
        T['scroll_drag'] = False
        return
    if not T.get('drag_energy'):
        return
    T['drag_energy'] = False
    T.pop('drag_xy', None)
    if T.get('charge', 0) <= 0:
        return
    best = None
    bd = 999.0
    for d in T.get('defs', []):
        dd = math.hypot(d['x'] - x, d['y'] - y)
        if dd <= 46 and dd < bd:
            best = d
            bd = dd
    if best is None:
        td_fx(T, 'text', 620, 430, '拖到设施上松开开大', 0.9)
        return
    T['charge'] -= 1
    T['sel_def'] = best['id']
    T['sel_card'] = None
    td_cast_ult(T, best, True)


def td_click(T, x, y):
    scr = T.get('screen', 'game')
    if scr == 'home':
        td_ensure_prog()
        _wsel = td_world_clamp(G.get('td_world', 0))
        if 390 <= x <= 580 and 306 <= y <= 344:
            if td_diff_idx() != 0:
                G['td_diff'] = 0
                td_ensure_prog()
                T['sel_level'] = td_world_unlocked(_wsel)
                T['home_msg'] = '主线难度已切换：简单（敌军仅 1 阶）'
            T['last'] = time.time()
            td_draw_home(T)
            return
        if 595 <= x <= 785 and 306 <= y <= 344:
            if td_diff_idx() != 1:
                G['td_diff'] = 1
                td_ensure_prog()
                T['sel_level'] = td_world_unlocked(_wsel)
                T['home_msg'] = '主线难度已切换：困难（敌军 2-4 阶大幅加强）'
            T['last'] = time.time()
            td_draw_home(T)
            return
        if 800 <= x <= 990 and 306 <= y <= 344:
            if td_diff_idx() != 2:
                G['td_diff'] = 2
                td_ensure_prog()
                T['sel_level'] = td_world_unlocked(_wsel)
                T['home_msg'] = '主线难度已切换：专家（敌军6-8阶 · 仅12关 · 数量大幅提升）'
            T['last'] = time.time()
            td_draw_home(T)
            return
        if 430 <= x <= 810 and 560 <= y <= 636:
            _unl = td_world_unlocked(_wsel)
            T['home_msg'] = None
            td_open_prestart(T, level=max(1, min(_unl, int(T.get('sel_level', 1)))), world=_wsel, mode='main')
        elif 236 <= x <= 446 and 202 <= y <= 250:
            _nw = (_wsel - 1) % TD_WORLDS
            G['td_world'] = _nw
            td_ensure_prog()
            T['sel_level'] = td_world_unlocked(_nw)
            T['home_msg'] = '已切换至第%d时空·%s · 第12关奖励：%s' % (_nw + 1, TD_WORLD_DEFS[_nw]['name'], td_world_reward_label(_nw))
            T['last'] = time.time()
            td_draw_home(T)
        elif 794 <= x <= 1004 and 202 <= y <= 250:
            _nw = (_wsel + 1) % TD_WORLDS
            G['td_world'] = _nw
            td_ensure_prog()
            T['sel_level'] = td_world_unlocked(_nw)
            T['home_msg'] = '已切换至第%d时空·%s · 第12关奖励：%s' % (_nw + 1, TD_WORLD_DEFS[_nw]['name'], td_world_reward_label(_nw))
            T['last'] = time.time()
            td_draw_home(T)
        elif 458 <= x <= 510 and 506 <= y <= 548:
            _unl = td_world_unlocked(_wsel)
            T['sel_level'] = max(1, min(_unl, int(T.get('sel_level', 1)) - 1))
            td_draw_home(T)
        elif 730 <= x <= 782 and 506 <= y <= 548:
            _unl = td_world_unlocked(_wsel)
            T['sel_level'] = max(1, min(_unl, int(T.get('sel_level', 1)) + 1))
            td_draw_home(T)
        elif 30 <= x <= 430 and 656 <= y <= 710:
            T['home_msg'] = None
            td_open_prestart(T, level=1, world=_wsel, mode='endless')
        elif 470 <= x <= 770 and 656 <= y <= 710:
            T['screen'] = 'codex'
            T['codex_page'] = 0
            T['codex_scroll'] = 0
            T['enemy_scroll'] = 0
            T['bld_scroll'] = 0
            T['codex_tab'] = 0
            T['codex_sel'] = None
            T['codex_cat'] = '全部'
            T['demo_preview'] = {}
            T['codex_msg'] = None
            T['last'] = time.time()
            td_demo_init(T)
            td_draw_codex(T)
        elif 800 <= x <= 1040 and 656 <= y <= 710:
            T['screen'] = 'dungeon'
            T['dung_sel'] = 0
            T['dung_msg'] = None
            T['last'] = time.time()
            td_draw_dungeon(T)
        elif 190 <= x <= 380 and 16 <= y <= 52:
            td_set_toggle('sfx')
            td_snd('click', 0.0)
            td_draw_home(T)
        elif 392 <= x <= 500 and 16 <= y <= 52:
            T['screen'] = 'settings'
            td_draw_settings(T)
        elif 764 <= x <= 926 and 16 <= y <= 52:
            T['screen'] = 'gacha'
            T['gacha_msg'] = None
            td_draw_gacha(T)
        elif 942 <= x <= 1104 and 16 <= y <= 52:
            T['screen'] = 'shop'
            T['shop_page'] = 0
            T['shop_scroll'] = 0
            T['scroll_drag'] = False
            T['shop_msg'] = None
            td_draw_shop(T)
        elif 1120 <= x <= 1226 and 16 <= y <= 52:
            T['screen'] = 'synth'
            T['synth_pick'] = []
            T['synth_last'] = None
            T['synth_msg'] = None
            T['synth_scroll'] = 0
            T['synth_cat'] = '全部'
            T['synth_page'] = 0
            T['synth_mode'] = 0
            td_draw_synth(T)
        elif 30 <= x <= 170 and 20 <= y <= 56:
            td_close()
        return
    if scr == 'dungeon':
        td_ensure_prog()
        if 1030 <= x <= 1210 and 19 <= y <= 57:
            T['screen'] = 'home'
            T['dung_msg'] = None
            T['last'] = time.time()
            td_draw_home(T)
            return
        for _dg in range(len(TD_DUNGEONS)):
            for _st in range(1, TD_DUNG_STAGES + 1):
                sx0, sy0, sx1, sy1 = td_dung_stage_rect(_dg, _st)
                if sx0 <= x <= sx1 and sy0 <= y <= sy1:
                    if td_dung_unlocked(_dg, _st):
                        T['dung_sel'] = _dg
                        T['dung_msg'] = None
                        T['last'] = time.time()
                        td_open_prestart(T, level=_st, world=TD_DUNGEONS[_dg]['world'], dungeon=_dg, dstage=_st, mode='dungeon')
                    else:
                        if _st > 1 and td_dung_prog_raw()[_dg] < _st - 1:
                            _m = '第 %d 层未解锁：请先通关本副本第 %d 层' % (_st, _st - 1)
                        else:
                            _m = '副本 %d 未解锁：请先通关副本 %d 第 %d 层' % (_dg + 1, _dg, TD_DUNG_STAGES)
                        T['dung_msg'] = _m
                        T['last'] = time.time()
                        td_draw_dungeon(T)
                    return
        return
    if scr == 'deck':
        td_ensure_prog()
        if td_search_clear(T, x, y):
            return
        if T.get('deck_from') == 'prestart' and 30 <= x <= 132 and 10 <= y <= 40:
            T['pending_start'] = None
            T['deck_from'] = None
            T['screen'] = 'home'
            T['last'] = time.time()
            td_snd('click', 0.02)
            td_draw_home(T)
            return
        for _cn, _bx0, _by0, _bx1, _by1 in td_cat_tabs_rects(24, 1216, 744, 774):
            if _bx0 <= x <= _bx1 and _by0 <= y <= _by1:
                T['deck_cat'] = _cn
                T['deck_scroll'] = 0
                T['deck_msg'] = None
                td_snd('click', 0.0)
                td_draw_deck(T)
                return
        dmx = td_deck_max()
        avail_all = td_deck_available()
        avail = td_deck_filtered(T)
        dk = [k for k in list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE]) if k in avail_all]
        if not dk and avail_all:
            dk = list(avail_all[:dmx])
        _sc = max(0, int(T.get('deck_scroll', 0) or 0))
        for i, kind in enumerate(avail):
            if y < 176 or y > 592:
                break
            cx, cy = td_deck_card_cell(i, _sc)
            if cy + TD_DECK_CH < 176 or cy > 592:
                continue
            if cx <= x <= cx + TD_DECK_CW and cy <= y <= cy + TD_DECK_CH:
                if kind in dk:
                    if len(dk) <= 1:
                        T['deck_msg'] = '至少保留 1 张卡！'
                    else:
                        dk.remove(kind)
                        G['td_deck'] = dk
                        T['deck_msg'] = None
                else:
                    if len(dk) >= dmx:
                        T['deck_msg'] = '当前卡组上限 %d 张！先取消一张，或到商店购买出战卡槽扩容（最多 %d）' % (dmx, TD_DECK_CAP)
                    else:
                        dk.append(kind)
                        G['td_deck'] = dk
                        T['deck_msg'] = None
                td_snd('click', 0.0)
                td_draw_deck(T)
                return
        if 480 <= x <= 760 and 682 <= y <= 738:
            T['deck_msg'] = None
            if T.get('deck_from') == 'prestart':
                _ps = dict(T.get('pending_start') or {})
                T['pending_start'] = None
                T['deck_from'] = None
                td_snd('click', 0.0)
                td_reset(T, **_ps)
            elif T.get('deck_from') == 'battle':
                T['deck_from'] = None
                T['deck'] = list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE])
                T['screen'] = 'game'
                T['last'] = time.time()
                td_draw_game(T)
            else:
                T['screen'] = 'home'
                td_draw_home(T)
        return
    if scr == 'settings':
        if 340 <= x <= 900 and 220 <= y <= 330:
            td_set_toggle('sfx')
            td_snd('click', 0.0)
            td_draw_settings(T)
        elif 340 <= x <= 900 and 360 <= y <= 470:
            td_set_toggle('dmgnum')
            td_snd('click', 0.0)
            td_draw_settings(T)
        elif 340 <= x <= 900 and 444 <= y <= 554:
            td_set_toggle('lite')
            td_snd('click', 0.0)
            td_draw_settings(T)
        elif 480 <= x <= 760 and 610 <= y <= 666:
            T['screen'] = 'home'
            td_draw_home(T)
        return
    if scr == 'gacha':
        if 180 <= x <= 580 and 132 <= y <= 222:
            td_gacha_do(T, 1)
            return
        if 660 <= x <= 1060 and 132 <= y <= 222:
            td_gacha_do(T, 10)
            return
        if 1030 <= x <= 1210 and 19 <= y <= 57:
            T['screen'] = 'home'
            td_draw_home(T)
        return
    if scr == 'shop':
        if 1204 <= x <= 1240 and 104 <= y <= 716:
            td_scroll_to(T, y)
            return
        _sc = int(T.get('shop_scroll', 0))
        _total = td_shop_total()
        _skentries = td_shop_entries()
        _ups = td_shop_upgrade_cards()
        _nu = len(_ups)
        for i in range(_total):
            cx, cy = td_shop_cell(i, _sc)
            if cy + 196 < 112 or cy > 706:
                continue
            if cx + 110 <= x <= cx + 376 and cy + 142 <= y <= cy + 188 and 112 <= y <= 706:
                if i < _nu:
                    td_shop_do_upgrade(T, _ups[i]['id'])
                else:
                    kind, si = _skentries[i - _nu]
                    td_shop_do(T, kind, si)
                return
        if 1030 <= x <= 1210 and 19 <= y <= 57:
            T['screen'] = 'home'
            T['shop_drag'] = False
            T['scroll_drag'] = False
            td_draw_home(T)
        return
    if scr == 'codex':
        if td_search_clear(T, x, y):
            return
        if T.get('codex_tab', 0) == 0 and T.get('codex_sel'):
            kind = T['codex_sel']
            if 56 <= x <= 496 and 620 <= y <= 706:
                _si = int((x - 56) // 148)
                _si = max(0, min(len(TD_SKINS[kind]) - 1, _si))
                _skk = TD_SKINS[kind][_si]
                if td_skin_toggle(kind, _si):
                    if td_skin_worn_idx(kind) == _si:
                        T['codex_msg'] = ('已穿戴装扮：%s（%s）' % (_skk['name'], _skk['desc']), '#ffe27a')
                    else:
                        T['codex_msg'] = ('已卸下装扮：%s' % _skk['name'], '#ffe27a')
                    td_snd('click', 0.05)
                else:
                    T['codex_msg'] = ('尚未拥有装扮「%s」，请到主页商店购买（%d 经费）' % (_skk['name'], _skk['price']), '#ff9a8a')
                T['last'] = time.time()
                td_draw_codex(T)
                return
            if 574 <= x <= 1206 and 132 <= y <= 563:
                _st = (y - 132) // 88 + 1
                _st = max(1, min(TD_MAXSTAR, int(_st)))
                T.setdefault('demo_preview', {})[kind] = _st
                T.setdefault('demos', {})[kind] = {'t': random.random() * 2.0, 'cd': 0.1, 'ult_cd': 0.8, 'flash': 0.0, 'ehit': 0.0, 'shotn': 0, 'projs': [], 'fx': [], 'men': [], 'bhp': 0.8}
                T['last'] = time.time()
                td_draw_codex(T)
                return
            if 760 <= x <= 1190 and 596 <= y <= 656:
                _ok = td_codex_upgrade(T, kind)
                if _ok:
                    T.setdefault('demo_preview', {})[kind] = td_level(kind)
                    T.setdefault('demos', {})[kind] = {'t': random.random() * 2.0, 'cd': 0.1, 'ult_cd': 0.8, 'flash': 0.0, 'ehit': 0.0, 'shotn': 0, 'projs': [], 'fx': [], 'men': [], 'bhp': 0.8}
                T['last'] = time.time()
                td_draw_codex(T)
            elif 860 <= x <= 1020 and 19 <= y <= 57:
                T['codex_sel'] = None
                T['demo_preview'] = {}
                T['last'] = time.time()
                td_draw_codex(T)
            elif 1030 <= x <= 1210 and 19 <= y <= 57:
                T['codex_sel'] = None
                T['demo_preview'] = {}
                T['screen'] = 'home'
                td_draw_home(T)
            return
        if T.get('codex_tab', 0) == 0:
            for _cn, _bx0, _by0, _bx1, _by1 in td_cat_tabs_rects(24, 1196, 716, 744):
                if _bx0 <= x <= _bx1 and _by0 <= y <= _by1:
                    T['codex_cat'] = _cn
                    T['codex_scroll'] = 0
                    T['codex_sel'] = None
                    T['codex_msg'] = None
                    td_snd('click', 0.04)
                    td_draw_codex(T)
                    return
            _sc = max(0, int(T.get('codex_scroll', 0) or 0))
            _vis = []
            for i, kind in enumerate(td_codex_cards(T)):
                cx = 24 + (i % 4) * 302
                cy = 92 + (i // 4) * 318 - _sc
                if cy + 300 < 86 or cy > 710:
                    continue
                _vis.append((kind, cx, cy))
            for kind, cx, cy in _vis:
                if cx + 150 <= x <= cx + 276 and cy + 262 <= y <= cy + 292:
                    td_codex_upgrade(T, kind)
                    T['last'] = time.time()
                    td_draw_codex(T)
                    return
            for kind, cx, cy in _vis:
                if cx <= x <= cx + 286 and cy <= y <= cy + 300:
                    T['codex_sel'] = kind
                    T['demo_preview'] = {kind: max(1, td_level(kind))}
                    T.setdefault('demos', {})[kind] = {'t': random.random() * 2.0, 'cd': 0.1, 'ult_cd': 0.8, 'flash': 0.0, 'ehit': 0.0, 'shotn': 0, 'projs': [], 'fx': [], 'men': [], 'bhp': 0.8}
                    T['codex_msg'] = None
                    T['last'] = time.time()
                    td_draw_codex(T)
                    return
        if 1080 <= x <= 1210 and 19 <= y <= 57:
            T['screen'] = 'home'
            T['demo_paused'] = False
            td_draw_home(T)
        elif 420 <= x <= 620 and 19 <= y <= 57:
            T['codex_tab'] = 0
            T['last'] = time.time()
            td_draw_codex(T)
        elif 630 <= x <= 830 and 19 <= y <= 57:
            T['codex_tab'] = 1
            T['codex_sel'] = None
            T['demo_preview'] = {}
            T['last'] = time.time()
            td_draw_codex(T)
        elif 840 <= x <= 1040 and 19 <= y <= 57:
            T['codex_tab'] = 2
            T['codex_sel'] = None
            T['demo_preview'] = {}
            T['last'] = time.time()
            td_draw_codex(T)
        return
    if scr == 'synth':
        td_ensure_prog()
        if 1030 <= x <= 1210 and 19 <= y <= 57:
            T['screen'] = 'home'
            T['synth_msg'] = None
            td_draw_home(T)
            return
        for _cn, _bx0, _by0, _bx1, _by1 in td_cat_tabs_rects(26, 756, 120, 144):
            if _bx0 <= x <= _bx1 and _by0 <= y <= _by1:
                T['synth_cat'] = _cn
                T['synth_page'] = 0
                T['synth_msg'] = None
                td_snd('click', 0.04)
                td_draw_synth(T)
                return
        _cards = td_synth_cards(T)
        _pages = max(1, (len(_cards) + 29) // 30)
        _pg = max(0, min(_pages - 1, int(T.get('synth_page', 0) or 0)))
        if 616 <= x <= 648 and 148 <= y <= 174:
            if _pg > 0:
                T['synth_page'] = _pg - 1
                td_snd('click', 0.04)
                td_draw_synth(T)
            return
        if 716 <= x <= 748 and 148 <= y <= 174:
            if _pg < _pages - 1:
                T['synth_page'] = _pg + 1
                td_snd('click', 0.04)
                td_draw_synth(T)
            return
        if 794 <= x <= 986 and 252 <= y <= 280:
            T['synth_mode'] = 0
            T['synth_msg'] = None
            td_snd('click', 0.04)
            td_draw_synth(T)
            return
        if 990 <= x <= 1186 and 252 <= y <= 280:
            T['synth_mode'] = 1
            T['synth_msg'] = None
            td_snd('click', 0.04)
            td_draw_synth(T)
            return
        pk = td_synth_pick_list(T)
        for si in range(TD_SYNTH_COST):
            sx = 794 + si * 136
            if sx <= x <= sx + 124 and 152 <= y <= 244:
                if si < len(pk):
                    k = pk.pop(si)
                    T['synth_pick'] = pk
                    T['synth_msg'] = ('已移除材料：%s' % TD_SHARDS[k], '#9fc3f0')
                    td_snd('click', 0.04)
                    td_draw_synth(T)
                return
        if 916 <= x <= 1068 and 570 <= y <= 604:
            if pk:
                T['synth_pick'] = []
                T['synth_msg'] = ('已清空材料槽', '#9fc3f0')
                td_snd('click', 0.04)
            td_draw_synth(T)
            return
        if 800 <= x <= 1184 and 490 <= y <= 556:
            ok, msg, res = td_synth_do(pk, adv=bool(int(T.get('synth_mode', 0) or 0)))
            if ok:
                T['synth_pick'] = []
                T['synth_last'] = res
                T['synth_msg'] = (msg, TD_RARITY_COL.get(TD_RARITY.get(res, 1), '#8fe3a0'))
                td_snd('win', 0.15)
            else:
                T['synth_msg'] = (msg, '#ff9a8a')
                td_snd('click', 0.05)
            td_draw_synth(T)
            return
        if 18 <= x <= 770 and 176 <= y <= 674:
            for i, kind in enumerate(_cards[_pg * 30:_pg * 30 + 30]):
                x0, y0 = td_synth_cell(i)
                if x0 <= x <= x0 + 136 and y0 <= y <= y0 + 78:
                    cnt = td_shard_get(kind)
                    used = pk.count(kind)
                    if cnt <= 0:
                        T['synth_msg'] = ('暂无%s，无法选为材料' % TD_SHARDS[kind], '#ff9a8a')
                        td_snd('click', 0.05)
                    elif len(pk) >= TD_SYNTH_COST:
                        T['synth_msg'] = ('材料槽已满 3 张，请先随机合成或移除材料', '#ff9a8a')
                        td_snd('click', 0.05)
                    elif used >= cnt:
                        T['synth_msg'] = ('%s已全部选入，当前共持有 %d 张' % (TD_SHARDS[kind], cnt), '#ff9a8a')
                        td_snd('click', 0.05)
                    else:
                        pk.append(kind)
                        T['synth_pick'] = pk
                        T['synth_msg'] = ('已加入材料：%s（%d/3）' % (TD_SHARDS[kind], len(pk)), '#ffe27a')
                        td_snd('click', 0.04)
                    td_draw_synth(T)
                    return
            return
        return
    if T['state'] == 'win':
        _wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
        ch = T.get('chest')
        if not ch:
            ch = T['chest'] = td_make_chest(T.get('level', 1), _wd)
        stg = ch.get('stage', 0)
        if stg == 0:
            if 390 <= x <= 850 and 516 <= y <= 570:
                ch['stage'] = 1
                ch['rt'] = 0.0
                ch['rn'] = 0
            return
        if stg == 1:
            td_chest_finish(T)
            return
        if 330 <= x <= 650 and 524 <= y <= 576:
            if td_is_dungeon(T):
                _dgw = td_dung_clamp(T.get('dungeon', 0))
                _dsw = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
                if _dsw < TD_DUNG_STAGES:
                    td_open_prestart(T, level=_dsw + 1, world=TD_DUNGEONS[_dgw]['world'], dungeon=_dgw, dstage=_dsw + 1, mode='dungeon')
                elif _dgw < len(TD_DUNGEONS) - 1:
                    td_open_prestart(T, level=1, world=TD_DUNGEONS[_dgw + 1]['world'], dungeon=_dgw + 1, dstage=1, mode='dungeon')
                else:
                    T['screen'] = 'dungeon'
                    T['dung_sel'] = _dgw
                    T['dung_msg'] = '全部副本已通关！'
                    T['last'] = time.time()
                    td_draw_dungeon(T)
            else:
                _lv = int(T.get('level', 1) or 1)
                _mxw = td_max_level(T.get('diff', G.get('td_diff', 0)))
                if _lv < _mxw:
                    td_open_prestart(T, level=_lv + 1, world=_wd, mode='main')
                elif _wd < TD_WORLDS - 1:
                    G['td_world'] = _wd + 1
                    td_ensure_prog()
                    T['home_msg'] = None
                    td_open_prestart(T, level=1, world=_wd + 1, mode='main')
                else:
                    G['td_world'] = _wd
                    T['screen'] = 'home'
                    T['sel_level'] = td_world_unlocked(_wd)
                    td_draw_home(T)
        elif 690 <= x <= 910 and 524 <= y <= 576:
            if td_is_dungeon(T):
                T['screen'] = 'dungeon'
                T['dung_sel'] = td_dung_clamp(T.get('dungeon', 0))
                T['last'] = time.time()
                td_draw_dungeon(T)
            else:
                G['td_world'] = _wd
                T['screen'] = 'home'
                T['sel_level'] = td_world_unlocked(_wd)
                td_draw_home(T)
        return
    if T['state'] == 'lose':
        if 370 <= x <= 570 and 395 <= y <= 445:
            if td_is_endless(T):
                td_open_prestart(T, level=1, world=T.get('world', G.get('td_world', 0)), mode='endless')
            elif td_is_dungeon(T):
                _dgl = td_dung_clamp(T.get('dungeon', 0))
                _dsl = td_dung_stage_clamp(T.get('dstage', T.get('level', 1)))
                td_open_prestart(T, level=_dsl, world=TD_DUNGEONS[_dgl]['world'], dungeon=_dgl, dstage=_dsl, mode='dungeon')
            else:
                td_open_prestart(T, level=T.get('level', 1), world=T.get('world', G.get('td_world', 0)), mode='main')
        elif 680 <= x <= 850 and 395 <= y <= 445:
            if td_is_dungeon(T):
                T['screen'] = 'dungeon'
                T['dung_sel'] = td_dung_clamp(T.get('dungeon', 0))
                T['last'] = time.time()
                td_draw_dungeon(T)
            else:
                _wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
                G['td_world'] = _wd
                T['screen'] = 'home'
                T['sel_level'] = td_world_unlocked(_wd)
                td_draw_home(T)
        return
    if y <= 44:
        if 880 <= x <= 1020 and T.get('state') == 'prep':
            td_start_wave(T)
        elif 1030 <= x <= 1100:
            T['speed'] = 2 if T['speed'] == 1 else 1
        elif 1110 <= x <= 1230:
            if T.get('state') in ('prep', 'fight'):
                td_save_battle(T)
            if td_is_dungeon(T):
                T['screen'] = 'dungeon'
                T['dung_sel'] = td_dung_clamp(T.get('dungeon', 0))
                T['last'] = time.time()
                td_draw_dungeon(T)
            else:
                _wd = td_world_clamp(T.get('world', G.get('td_world', 0)))
                G['td_world'] = _wd
                T['screen'] = 'home'
                T['sel_level'] = td_world_unlocked(_wd)
                td_draw_home(T)
        return
    if 44 < y < 140:
        _bdeck = T.get('deck') or TD_CARDS
        for i, kind in enumerate(_bdeck):
            x0, _by0, x1, _by1 = td_battle_card_rect(i, len(_bdeck))
            if x0 <= x <= x1 and _by0 <= y <= _by1:
                if td_level(kind) < 1:
                    td_fx(T, 'text', 620, 400, td_skill_desc(kind, 0), 1.2)
                    return
                _cd = float(T.get('cds', {}).get(kind, 0.0) or 0.0)
                if _cd > 0:
                    td_fx(T, 'text', 620, 400, '%s 冷却中 %.1fs' % (TD_DEFS[kind]['name'], _cd), 0.8)
                    return
                T['sel_card'] = None if T.get('sel_card') == kind else kind
                T['sel_def'] = 0
                return
        if 1032 <= x <= 1232 and T.get('sel_def'):
            d = next((q for q in T['defs'] if q['id'] == T['sel_def']), None)
            if d is not None:
                if 48 <= y <= 88:
                    if T.get('charge', 0) > 0:
                        T['charge'] -= 1
                        td_cast_ult(T, d, True)
                    else:
                        td_fx(T, 'text', 620, 400, '没有能量石：击杀敌人概率掉落', 1.3)
                elif 94 <= y <= 134:
                    td_sell(T, d)
        return
    for c in T.get('coins', []):
        if c.get('fly'):
            continue
        _cb = math.sin(c.get('t', 0.0) * 5.0 + c.get('ph', 0.0)) * 4.0
        if math.hypot(c['x'] - x, (c['y'] + _cb) - y) <= 28:
            _emx = td_energy_max()
            _pend = sum(1 for q in T.get('coins', []) if q.get('fly'))
            if T.get('charge', 0) + _pend >= _emx:
                td_fx(T, 'text', 620, 400, '能量石已满（最多 %d 枚）' % _emx, 0.9)
                return
            c['fly'] = True
            c['ft'] = 0.0
            c['fdur'] = 0.46
            c['fx0'] = c.get('x', 620)
            c['fy0'] = c.get('y', 400)
            _slot = max(0, min(_emx - 1, int(T.get('charge', 0)) + _pend))
            c['tx'] = 474 + _slot * 19
            c['ty'] = 22
            c['cx'] = (c['fx0'] + c['tx']) * 0.5 + (c['tx'] - c['fx0']) * 0.24
            c['cy'] = min(c['fy0'], c['ty']) - 110
            td_snd('click', 0.04)
            return
    tile = td_tile_at(x, y)
    for d in T['defs']:
        if math.hypot(d['x'] - x, d['y'] - y) <= 38:
            T['sel_def'] = d['id']
            T['sel_card'] = None
            return
    if tile is not None:
        col, row = tile
        if T.get('sel_card'):
            if td_build(T, col, row, T['sel_card']):
                T['sel_card'] = None
        else:
            T['sel_def'] = 0


def td_tick():
    T = TD
    if not T or not T.get('alive'):
        return
    try:
        if not T['win'].winfo_exists():
            T['alive'] = False
            return
        if T.get('screen', 'game') not in ('codex', 'deck'):
            td_search_sync(T, None)
        if T.get('screen', 'game') == 'game':
            now = time.time()
            dt = min(0.06, max(0.0, now - T.get('last', now)))
            T['last'] = now
            td_update(T, dt * T['speed'])
            if now - float(T.get('autosave_t', 0.0)) >= 5.0 and T.get('state') in ('prep', 'fight'):
                T['autosave_t'] = now
                td_save_battle(T)
            td_draw_game(T)
        elif T.get('screen') == 'codex':
            now = time.time()
            dt = min(0.06, max(0.0, now - T.get('last', now)))
            T['last'] = now
            if T.get('codex_tab', 0) == 0:
                td_demo_step(T, dt)
                td_draw_codex(T)
    except Exception:
        pass
    if T.get('alive'):
        try:
            T['job'] = T['win'].after(33, td_tick)
        except Exception:
            T['alive'] = False


def td_reset(T, level=None, world=None, dungeon=None, dstage=None, mode=None, auto_start=True):
    td_ensure_prog()
    if mode is None:
        mode = 'main'
    if mode == 'dungeon':
        dg = td_dung_clamp(dungeon if dungeon is not None else T.get('dungeon', 0))
        st = td_dung_stage_clamp(dstage if dstage is not None else (level if level is not None else T.get('dstage', 1)))
        if world is None:
            world = TD_DUNGEONS[dg]['world']
        world = td_world_clamp(world)
        level = st
        maxwave = td_dung_maxwave(dg, st)
        _sel = int(T.get('sel_level', 1) or 1)
    elif mode == 'endless':
        dg = 0
        st = 1
        if world is None:
            world = T.get('world', G.get('td_world', 0))
        world = td_world_clamp(world)
        level = max(1, int(T.get('level', 1) or 1))
        maxwave = 9999
        _sel = int(T.get('sel_level', 1) or 1)
        G['td_world'] = world
    else:
        mode = 'main'
        dg = 0
        st = 1
        if world is None:
            world = T.get('world', G.get('td_world', 0))
        world = td_world_clamp(world)
        if level is None:
            level = int(T.get('level', 1))
        level = max(1, min(td_max_level(), int(level)))
        maxwave = td_world_maxwave(level)
        _sel = level
        G['td_world'] = world
    if T.get('job'):
        try:
            T['win'].after_cancel(T['job'])
        except Exception:
            pass
    T.update({'gold': td_start_gold() + td_world_gold_bonus(world), 'base_hp': 100, 'wave': 1, 'state': 'prep', 'prep_t': 0.0, 'spawns': [], 'wave_total': 0, 'spawn_t': 0.0,
              'level': level, 'world': world, 'maxwave': maxwave, 'sel_level': _sel, 'world_reward_msg': None,
              'mode': mode, 'dungeon': dg, 'dstage': st, 'diff': td_diff_idx(),
              'enemies': [], 'defs': [], 'soldiers': [], 'projs': [], 'fx': [], 'occ': {}, 'seq': 1,
              'sel_card': None, 'sel_def': 0, 'gold_t': 0.0, 't': 0.0, 'speed': 1, 'last': time.time(),
              'coins': [], 'charge': min(td_energy_max(), td_world_start_energy(world)), 'cmd_t': 0.0, 'ult_queue': [], 'cds': {}, 'chest': None, 'screen': 'game',
              'ebullets': [], 'eprojs': [], 'carts': [{'row': _ci, 'x': 86.0, 'state': 'idle'} for _ci in range(td_cart_max())],
              'deck': list(G.get('td_deck') or TD_CARDS[:TD_DECK_BASE]), 'deck_msg': None, 'deck_from': None,
              'deck_scroll': 0, 'codex_scroll': 0, 'enemy_scroll': 0, 'scroll_drag': False,
              'drag_energy': False, 'drag_xy': None, 'win_funds': 0, 'gacha_res': [], 'gacha_msg': None, 'shop_msg': None, 'synth_pick': [], 'synth_last': None, 'synth_msg': None, 'synth_scroll': 0, 'synth_mode': 0, 'synth_page': 0, 'pending_start': None, 'deck_cat': '全部', 'codex_cat': '全部', 'jam_t': 0.0, 'speed_boost_t': 0.0,
              'endless_msg': None, 'endless_reached': 0, 'endless_funds': 0, 'endless_shards': 0, 'expert_medal_new': 0})
    if mode == 'main' and td_diff_idx() == 0:
        G['td_prog'] = td_world_unlocked(world)
    if auto_start:
        td_start_wave(T)
    td_draw_game(T)
    T['job'] = T['win'].after(33, td_tick)


def td_close():
    T = TD
    if T:
        try:
            if T.get('screen', 'game') == 'game' and T.get('state') in ('prep', 'fight'):
                td_save_battle(T)
        except Exception:
            pass
        T['alive'] = False
        if T.get('job'):
            try:
                T['win'].after_cancel(T['job'])
            except Exception:
                pass
        try:
            T['win'].destroy()
        except Exception:
            pass
        TD.clear()


def td_open():
    td_close()
    try:
        win = tk.Toplevel(UI['root'])
        win.title('烽火江山 · 塔防防线（升阶）')
        win.geometry('%dx%d+20+10' % (TD_W, TD_H))
        win.resizable(False, False)
        win.configure(bg='#0b1219')
        cv = tk.Canvas(win, width=TD_W, height=TD_H, bg='#101822', highlightthickness=0)
        cv.pack()
        win.protocol('WM_DELETE_WINDOW', td_close)
        cv.bind('<ButtonPress-1>', lambda e: td_press(TD, e.x, e.y))
        cv.bind('<B1-Motion>', lambda e: td_drag(TD, e.x, e.y))
        cv.bind('<ButtonRelease-1>', lambda e: td_release(TD, e.x, e.y))
        cv.bind('<MouseWheel>', lambda e: td_wheel(TD, -30 if e.delta > 0 else 30))
        cv.bind('<Button-4>', lambda e: td_wheel(TD, -70))
        cv.bind('<Button-5>', lambda e: td_wheel(TD, 70))
        td_ensure_prog()
        _wd0 = td_world_clamp(G.get('td_world', 0))
        TD.update({'win': win, 'cv': cv, 'alive': True, 'job': None, 't': 0.0, 'screen': 'home', 'codex_tab': 0,
                   'sel_level': td_world_unlocked(_wd0), 'gacha_res': [], 'gacha_msg': None, 'shop_msg': None,
                   'mode': 'main', 'dungeon': 0, 'dstage': 1, 'dung_sel': 0, 'dung_msg': None,
                   'deck_cat': '全部', 'codex_cat': '全部', 'synth_cat': '全部', 'synth_page': 0, 'synth_mode': 0,
                   'pending_start': None, 'deck_from': None, 'codex_q': '', 'deck_q': '', 'search_mode': None, 'search_lock': False,
                   'search_ent': None, 'search_sv': None})
        td_search_init(TD)
        _auto = td_load_battle(TD) if td_battle_has() else False
        if _auto:
            if not TD.get('job'):
                TD['job'] = win.after(33, td_tick)
        else:
            if td_battle_has():
                TD['home_msg'] = TD.get('load_err') or '读档失败：存档无法读取'
            td_draw_home(TD)
            TD['job'] = win.after(33, td_tick)
    except Exception:
        TD.clear()


# ================= 启动 =================
def main():
    build_ui()
    bind_global_wheel()
    mc = UI['map_canvas']
    mc.bind('<ButtonPress-1>', on_map_down)
    mc.bind('<B1-Motion>', on_map_motion)
    mc.bind('<ButtonRelease-1>', on_map_up)
    mc.bind('<ButtonPress-3>', on_map_down)
    mc.bind('<B3-Motion>', on_map_motion)
    mc.bind('<ButtonRelease-3>', on_map_up)
    mc.bind('<ButtonPress-2>', on_map_down)
    mc.bind('<B2-Motion>', on_map_motion)
    mc.bind('<ButtonRelease-2>', on_map_up)
    UI['root'].bind('<plus>', lambda e: map_zoom_step(1.2) if G['phase'] == 'map' else None)
    UI['root'].bind('<equal>', lambda e: map_zoom_step(1.2) if G['phase'] == 'map' else None)
    UI['root'].bind('<minus>', lambda e: map_zoom_step(1.0 / 1.2) if G['phase'] == 'map' else None)
    UI['root'].bind('<KP_Add>', lambda e: map_zoom_step(1.2) if G['phase'] == 'map' else None)
    UI['root'].bind('<KP_Subtract>', lambda e: map_zoom_step(1.0 / 1.2) if G['phase'] == 'map' else None)
    bc = UI['battle_canvas']
    bc.bind('<Button-1>', on_battle_down)
    bc.bind('<Button-3>', on_battle_down)
    bc.bind('<B1-Motion>', on_battle_motion)
    bc.bind('<ButtonRelease-1>', on_battle_up)
    bc.bind('<Motion>', on_battle_motion)
    init_game()
    G['general'] = 'peng'
    show_main_menu()
    UI['root'].after(120, map_tick)
    UI['root'].mainloop()


if __name__ == '__main__':
    main()