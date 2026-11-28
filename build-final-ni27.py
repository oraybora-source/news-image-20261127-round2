# build-final-ni27.py — L3 Builder, Tahap 5–8 (Line Art s.d. Rendering)
# Skill: makefun-profesi-chain v1.4 LIVE. Bounty: news-image-20261127.
# Dibangun dari konsep C TRIPTYCH yang sudah di-lock (Tahap 4 + perbaikan 1x)
# dan LOLOS kritikus L2. Struktur, headline, deck, sumber, pin, dan palet
# mengikuti lock PERSIS — yang ditingkatkan hanya kualitas gambar (line art
# bersih, warna dasar, cahaya/bayangan, rendering material), dari kode.
# Output: gambar-final-ni27.png (1024x1024) + angka audit 5 aturan keras.
# Deterministik: re-run menghasilkan byte identik (tanpa acak / waktu).
import math
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)

SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)

# ---------------------------------------------------------------- data terkunci
# (disalin persis dari konten Fase A yang terkunci — jangan diubah)
HEROES = [
    # id, kicker, headline, deck, source
    ("1", "1  CLOUD ONE · CYBER", "HACKERS BREACH AIR FORCE CLOUD",
     "Hackers reach the control plane of the Air Force cloud; data theft unconfirmed.",
     "Reuters + Military.com"),
    ("2", "2  GULF OF OMAN · SEA", "US DISABLES 15TH IRAN SHIP",
     "US warplane fires on the Pacific Archer's stern; 15th ship disabled.",
     "AP via Military.com"),
    ("3", "3  NEW YORK · MARKETS", "WALL ST BEST WEEK IN A YEAR",
     "S&P 500 +1.6% Friday, +5.6% in a week; Dow +1.2%, Nasdaq +2.3%.", "AP"),
]
CARDS = [
    # (no, kicker, headline, deck, sumber)
    ("4", "SICILY STRAIT · SEA", "RUSSIAN FLEET TURNS FROM LIBYA",
     "Two convoys turn back. Reuters: unprecedented.", "Reuters"),
    ("5", "MOMBASA · COURT", "CULT LEADER GUILTY: 123 DEAD",
     "Court convicts Mackenzie over 123 deaths.", "Reuters"),
    ("6", "OTTAWA · COURT", "CANADA UPHOLDS QUEBEC LAW",
     "Bill 21 stands; Article 8 struck down.", "SCC / Reuters"),
    ("7", "WELLINGTON · VOTE", "NZ COALITION ONE SEAT SHORT",
     "Coalition one seat short of a majority.", "Reuters / AP"),
    ("8", "BERLIN · FISCAL", "GERMANY PASSES €556BN BUDGET",
     "Bundestag passes the €556bn 2027 budget; defence €109.7bn, Ukraine gets ~€12bn.", "Reuters"),
    ("9", "DHAKA · TRADE", "ZARA, H&M SHIFT $254M ORDERS",
     "Zara and H&M shift $254m of orders out of Bangladesh, mostly to India and Vietnam.", "Reuters"),
    ("10", "KAMPALA · HEALTH", "AFRICA'S FIRST mRNA EBOLA TRIAL",
     "Africa's first mRNA Ebola trial opens in Kampala for children aged one and up.", "Reuters"),
    ("11", "TAIZ · CLAIM", "CLAIM: 11 KILLED IN TAIZ STRIKE",
     "Claim: 11 killed in a Taiz strike; the toll comes from Houthi media, unconfirmed.", "Al Jazeera + AP"),
    ("12", "NEW YORK · SALES", "THANKSGIVING: $7.1BN ONLINE",
     "Thanksgiving online spending hits $7.1bn, up 10.4% on last year, Adobe says.", "AP"),
    ("13", "TAIPEI · GDP", "TAIWAN GDP TO JUMP 13.3%",
     "Taiwan GDP revised up to +13.3%, the fastest growth since 1978, on exports.", "Reuters"),
]
# Deck pendek untuk kartu yang deck-nya harus tampil 1 baris (C4 + kolom
# tinggi C7–C10). Fakta sama dengan deck panjang di CARDS; hanya dipadatkan
# supaya tidak ada kata yatim. C8 tetap "Claim:" + tanpa gedung.
DECK_SHORT = {
    "7": "Coalition one seat short.",
    "10": "First mRNA Ebola trial opens in Kampala.",
    "11": "Claim: 11 killed in Taiz strike, unconfirmed.",
    "12": "Online spending hits $7.1bn on Thanksgiving.",
    "13": "GDP revised up to +13.3%, fastest since 1978.",
}
LIST_ITEMS = [
    "14. SOUTH ASIA WIVES UNPROTECTED", "15. EU SUMMIT ENDS WITHOUT A DEAL",
    "16. DWP SERVICES OFFLINE IN CYBER SCARE", "17. NY SENATE LEADER DIES AT 76",
    "18. HAMAS CHIEF'S SON SURVIVES HIT", "19. TRUMP BACKS IRAQ PM ON OIL",
    "20. MEXICO PROTESTS DEA TIP LINE", "21. LULA TAPS ALCKMIN FOR SECURITY",
    "22. REPUBLICANS RETHINK TARIFFS", "23. VERIZON EYES $6BN FIDIUM DEAL",
    "24. POISON SELLER FACES 25 YEARS", "25. PALMEIRAS-ESTUDIANTES FINAL",
    "26. FOREST STUN CHELSEA 3-2", "27. S&P CUTS FRANCE OUTLOOK",
    "28. SPAIN INFLATION FALLS TO 4.1%", "29. ZELENSKY: TRUMP-PUTIN 'ODD'",
    "30. RAIZEN EYES FUEL ARM SALE", "31. CPTPP OPENS 3-WAY ACCESSION TALKS",
    "32. PRABOWO: RI SEAS LIKE HORMUZ", "33. RI READIES 3 STEPS ON AI CHIPS",
    "34. DUTERTE ICC TRIAL SET TO START", "35. 3 AIR OFFICERS IN METH BUST",
    "36. AIRASIA DELAYS STAFF PAY TO 30TH", "37. JAPAN: HUMANS DECIDE ON AI ARMS",
    "38. TOKYO INFLATION HITS 2.9%", "39. CHINA TESTS TAIWAN LANDING TACTIC",
    "40. SEOUL RETURNS 6 N. KOREAN FISHERS", "41. HUNGER TO WORSEN IN 16 HOTSPOTS",
    "42. REFUGEE SHELTERS SHUT AMID CUTS", "43. ZAMBIA HOLDS RATES AT 10.75%",
    "44. MASHABA BACK AS JOBURG MAYOR", "45. S&P LIFTS S. AFRICA TO BB+",
    "46. GTA 6 SONGS STORM UK TOP 100", "47. ROOS SEAL HISTORIC AFLW 3-PEAT",
    "48. 8 MIGRANTS DEAD OFF CANARIES",
]
REGIONS = [("N. AMERICA", 7), ("LATIN AM.", 4), ("EUROPE", 10), ("MIDDLE EAST", 4),
           ("AFRICA", 7), ("E. ASIA", 5), ("S. ASIA", 1), ("SE ASIA", 6),
           ("OCEANIA", 2), ("GLOBAL", 2)]
NUMBERS = [("15th", "Iran ship disabled"), ("123", "cult followers dead"),
           ("$7.1BN", "Thanksgiving online"), ("13.3%", "Taiwan GDP jump"),
           ("€556BN", "Germany budget"), ("10", "GTA 6 songs")]
FOOTER_L = "Sources named beside each illustrated story"
FOOTER_R = "All 48 stories first reported 27 November 2026"

# ---------------------------------------------------------------- helpers teks
def wrap(text, font, width, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_font(draw, text, start, fname, max_w, min_s=8):
    s = start
    while s > min_s and draw.textlength(text, font=F(fname, s)) > max_w:
        s -= 1
    return F(fname, s)

def _hex2rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def lerp(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))

def vgrad(d, rect, top, bottom):
    """Gradasi vertikal halus di rect (Tahap 8: transisi warna halus)."""
    x0, y0, x1, y1 = rect
    h = max(1, y1 - y0)
    c1, c2 = _hex2rgb(top), _hex2rgb(bottom)
    for y in range(y0, y1):
        d.line([(x0, y), (x1 - 1, y)], fill=lerp(c1, c2, (y - y0) / h))

class Audit:
    """Pencatat untuk audit 5 aturan keras — semua angka diukur, bukan diklaim."""
    def __init__(self):
        self.texts = []        # (bbox, card_rect, kind) — teks di dalam card/band
        self.labels_in_art = []  # bbox label yang jatuh di dalam rect gambar
        self.art_rects = []    # rect tiap area gambar
        self.art_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.pin_labels = []   # bbox label pin peta
        self.map_rect = None
        self.hero_rects = []   # rect gambar hero (untuk zona aman 60%)
        self.min_pad_card = 999
        self.min_pad_band = 999

    def text(self, draw, xy, s, font, fill, card=None, anchor="la", kind="card"):
        d = draw
        d.text(xy, s, font=font, fill=fill, anchor=anchor)
        bb = d.textbbox(xy, s, font=font, anchor=anchor)
        if card is not None:
            self.texts.append((bb, card, kind))
            ds = (bb[0]-card[0], bb[1]-card[1], card[2]-bb[2], card[3]-bb[3])
            m = min(ds)
            if kind == "card" and m < self.min_pad_card:
                self.min_pad_card = m
            if kind == "band" and m < self.min_pad_band:
                self.min_pad_band = m
        return bb

    def art(self, img, rect, tile):
        """Tempel tile gambar TEPAT di rect-nya (clip by construction) + catat."""
        img.paste(tile, (rect[0], rect[1]))
        self.art_layer.paste(tile.convert("RGBA"), (rect[0], rect[1]))
        self.art_rects.append(rect)

def rects_overlap(a, b, gap=0):
    return not (a[2]+gap <= b[0] or b[2]+gap <= a[0] or a[3]+gap <= b[1] or b[3]+gap <= a[1])

# ---------------------------------------------------------------- peta dunia
# Poligon benua (lon, lat) — garis besar, cukup untuk peta kecil. (Terkunci.)
CONTINENTS = [
    [(-168,66),(-140,70),(-125,72),(-110,73),(-95,80),(-85,80),(-80,73),(-75,72),
     (-65,60),(-55,52),(-60,47),(-70,42),(-75,35),(-80,25),(-85,30),(-90,21),
     (-95,19),(-100,16),(-105,20),(-110,23),(-115,30),(-125,40),(-125,49),
     (-135,58),(-150,60),(-165,60)],
    [(-58,64),(-45,60),(-40,65),(-30,68),(-20,70),(-30,76),(-45,80),(-58,76),(-60,70)],
    [(-80,10),(-75,5),(-80,-5),(-80,-15),(-75,-25),(-70,-35),(-65,-45),(-70,-55),
     (-65,-50),(-60,-40),(-55,-30),(-48,-25),(-40,-20),(-35,-10),(-40,-5),(-50,0),(-60,5),(-70,10)],
    [(-10,36),(-9,43),(-2,48),(-5,50),(0,51),(5,53),(8,57),(10,59),(18,56),
     (21,55),(24,58),(28,60),(30,62),(25,65),(20,70),(15,70),(10,65),(5,60),
     (0,55),(-5,50),(-10,45),(-10,38)],
    [(-5,50),(-3,53),(-5,56),(-3,58),(-1,57),(0,53),(1,51),(-2,50)],
    [(-17,15),(-10,30),(0,35),(10,37),(20,32),(30,31),(35,28),(40,20),(43,12),
     (48,10),(51,5),(48,0),(42,-5),(40,-15),(35,-25),(30,-35),(25,-33),(20,-35),
     (15,-30),(12,-18),(12,-8),(9,0),(9,5),(-5,5),(-10,8),(-15,12)],
    [(30,36),(35,36),(40,38),(45,40),(50,42),(55,45),(60,50),(65,55),(70,60),
     (75,65),(80,68),(90,70),(100,72),(110,74),(120,73),(130,72),(140,72),
     (150,70),(160,66),(170,66),(178,65),(170,60),(162,58),(158,52),(150,50),
     (142,45),(140,40),(135,35),(130,32),(127,35),(122,30),(120,25),(115,22),
     (110,20),(108,12),(105,8),(100,7),(98,10),(95,15),(92,20),(90,22),(88,22),
     (85,20),(80,15),(77,8),(75,12),(72,20),(68,22),(65,25),(60,25),(57,26),
     (55,28),(52,28),(50,30),(48,30),(45,29),(43,28),(40,30),(38,32),(36,36),(33,36)],
    [(130,31),(132,33),(135,34),(138,35),(140,37),(141,39),(141,41),(140,43),
     (142,44),(144,44),(141,42),(139,38),(137,35),(133,33)],
    [(113,-22),(114,-30),(115,-35),(120,-34),(125,-32),(130,-32),(135,-35),(140,-38),
     (145,-38),(150,-37),(153,-32),(150,-25),(146,-20),(142,-15),(140,-17),
     (136,-12),(132,-11),(128,-14),(124,-15),(120,-20),(116,-20)],
    [(167,-45),(170,-42),(173,-40),(176,-38),(178,-37),(175,-40),(172,-43),(168,-46)],
]
# pin: (nomor, nama pendek, lon, lat) — H1 TANPA PIN (larangan N3). (Terkunci.)
PINS = [
    ("2", "GULF OF OMAN", 58, 24.5), ("3", "NEW YORK", -74, 40.7),
    ("4", "SICILY STRAIT", 11.5, 37.5), ("5", "MOMBASA", 39.7, -4.05),
    ("6", "OTTAWA", -75.7, 45.4), ("7", "WELLINGTON", 174.8, -41.3),
    ("8", "BERLIN", 13.4, 52.5), ("9", "DHAKA", 90.4, 23.8),
    ("10", "KAMPALA", 32.6, 0.3), ("11", "TAIZ", 44.0, 13.6),
    ("12", "NEW YORK", -74, 40.7), ("13", "TAIPEI", 121.6, 25.0),
]

def draw_map(tile_draw, rect, pal, audit, title="WHERE IT HAPPENED"):
    """Gambar peta dunia di rect (tile sudah berukuran rect). Pin 2-13 + label anti-tabrakan."""
    mw, mh = rect[2]-rect[0], rect[3]-rect[1]
    d = tile_draw
    d.rectangle([0, 0, mw-1, mh-1], fill=pal["map_ocean"])
    for gx in range(0, mw, 44):
        d.line([(gx, 0), (gx, mh)], fill=pal["map_grid"], width=1)
    for gy in range(0, mh, 30):
        d.line([(0, gy), (mw, gy)], fill=pal["map_grid"], width=1)
    def proj(lon, lat):
        return ((lon+180)/360.0*mw, (75-lat)/130.0*mh)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=pal["map_land"], outline=pal["map_coast"])
    # judul peta — 12/8px dari garis (dicatat di audit margin, kind=band).
    audit.text(d, (12, 8), title, SANS_B(10), pal["ink"], card=rect, kind="band")
    placed = []
    pins_draw = []
    f_lab = SANS_B(9)
    for num, name, lon, lat in PINS:
        px, py = proj(lon, lat)
        px, py = max(6, min(mw-6, px)), max(16, min(mh-6, py))
        lab = f"{num} {name}"
        lw = d.textlength(lab, font=f_lab) + 8
        lh = 14
        cands = [(11,-7),(11,4),(-lw-11,-7),(-lw-11,4),(11,-19),(-lw-11,-19),
                 (11,15),(-lw-11,15),(11,-30),(-lw-11,-30),(22,-7),(-lw-22,-7),
                 (11,-45),(-lw-11,-45),(11,30),(-lw-11,30),(30,-7),(-lw-30,-7),
                 (30,15),(-lw-30,15),(11,-56),(-lw-11,-56)]
        chosen = None
        for dx, dy in cands:
            r = (px+dx, py+dy, px+dx+lw, py+dy+lh)
            if r[0] < 2 or r[1] < 8 or r[2] > mw-2 or r[3] > mh-2:
                continue
            if any(rects_overlap(r, p, gap=4) for p in placed):
                continue
            chosen = r
            break
        if chosen is None:  # fallback: posisi paling tidak bertabrakan, lalu jepit
            best, best_over = None, 1e9
            for dx, dy in cands:
                r = (px+dx, py+dy, px+dx+lw, py+dy+lh)
                over = sum(1 for p in placed if rects_overlap(r, p, gap=4))
                if over < best_over:
                    best, best_over = r, over
            bx0 = max(2, min(best[0], mw-2-lw))
            by0 = max(8, min(best[1], mh-2-lh))
            chosen = (bx0, by0, bx0+lw, by0+lh)
        placed.append(chosen)
        audit.pin_labels.append((chosen[0]+rect[0], chosen[1]+rect[1],
                                 chosen[2]+rect[0], chosen[3]+rect[1]))
        lx = chosen[0] if px < chosen[0] else (chosen[2] if px > chosen[2] else px)
        ly = chosen[1] if py < chosen[1] else (chosen[3] if py > chosen[3] else py)
        d.line([(lx, ly), (px, py)], fill=pal["ink"], width=1)
        d.rectangle(chosen, fill=pal["label_bg"], outline=pal["ink"])
        d.text((chosen[0]+4, chosen[1]+3), lab, font=f_lab, fill=pal["ink"])
        pins_draw.append((px, py, num))
    # pin digambar terakhir supaya tidak ada yang tertutup kotak label
    for px, py, num in pins_draw:
        d.ellipse([px-5, py-5, px+5, py+5], fill=pal["pin"], outline=(255,255,255))
        _f = SANS_B(7)
        _tw = d.textlength(num, font=_f)
        d.text((px-_tw/2, py-4), num, font=_f, fill=(255,255,255))
    audit.map_rect = rect
    return placed

# ---------------------------------------------------------------- komponen bersama
# Semua teks digambar lewat audit.text (margin tercatat). Gambar hanya lewat audit.art.

def region_strip(d, y, pal, x0=20, x1=1004):
    f = SANS_B(9)
    x = x0
    cols = [(27, 90, 120), (150, 60, 40), (20, 110, 60), (120, 40, 90), (30, 90, 140),
            (60, 120, 160), (150, 120, 30), (40, 140, 110), (90, 80, 150), (110, 110, 110)]
    for (name, n), c in zip(REGIONS, cols):
        d.ellipse([x, y+4, x+7, y+11], fill=c)
        d.text((x+10, y+2), f"{name} {n}", font=f, fill=pal["ink"])
        x += d.textlength(f"{name} {n}", font=f) + 24

def number_strip(d, rect, pal, audit):
    """Strip angka: 6 sel. Teks dijaga >=8px dari garis band."""
    x0, y0, x1, y1 = rect
    w = (x1-x0)/6
    d.rectangle(rect, outline=pal["ink"], width=1)
    for i, (val, lab) in enumerate(NUMBERS):
        cx0 = x0 + i*w
        if i:
            d.line([(cx0, y0), (cx0, y1)], fill=pal["line"], width=1)
        f_v = fit_font(d, val, 18, "DejaVuSans-Bold.ttf", w-16)
        vw = d.textlength(val, font=f_v)
        audit.text(d, (cx0 + (w-vw)/2, y0+8), val, f_v, pal["accent"], card=rect, kind="band")
        f_l = SANS(8)
        lw = d.textlength(lab, font=f_l)
        audit.text(d, (cx0 + (w-lw)/2, y0+26), lab, f_l, pal["muted"], card=rect, kind="band")

def draw_list(d, rect, pal, audit, cols, header="ALSO ON FRIDAY", fs=10, lh=12,
              head_gap=16):
    x0, y0, x1, y1 = rect
    cw = (x1-x0)/cols
    f_h = SANS_B(11)
    audit.text(d, (x0, y0), header, f_h, pal["ink"])
    f = SANS(fs)
    per = math.ceil(len(LIST_ITEMS)/cols)
    for c in range(cols):
        items = LIST_ITEMS[c*per:(c+1)*per]
        cx = x0 + c*cw
        for j, it in enumerate(items):
            yy = y0 + head_gap + j*lh
            if yy + fs > y1:
                break
            audit.text(d, (cx, yy), it, f, pal["ink"])

def footer(d, y, pal, audit):
    f = SANS(9)
    audit.text(d, (20, y), FOOTER_L, f, pal["muted"])
    rw = d.textlength(FOOTER_R, font=f)
    audit.text(d, (1004-rw, y), FOOTER_R, f, pal["muted"])

def kicker_text(d, x, y, text, pal, audit, card):
    """Kicker sebagai teks aksen — teks >=12px dari garis card."""
    audit.text(d, (x, y), text, SANS_B(10), pal["accent"], card=card)

def hero_text(d, rect, hero, pal, audit, card_rect, head_size=24, source_align="left"):
    """Teks hero di bawah gambar: headline + deck + sumber (sumber rata kanan
    bila source_align='right' — mengisi sisi kanan zona teks hero)."""
    x0, y0, x1, y1 = rect
    _, _, headline, deck, source = hero
    f_h = fit_font(d, headline, head_size, "DejaVuSerif-Bold.ttf", x1-x0-28)
    audit.text(d, (x0+14, y0+4), headline, f_h, pal["ink"], card=card_rect)
    f_d = SANS(11)
    dl = wrap(deck, f_d, x1-x0-28, d)
    yy = y0 + 4 + f_h.size + 4
    for ln in dl[:2]:
        audit.text(d, (x0+14, yy), ln, f_d, pal["muted"], card=card_rect)
        yy += 13
    f_s = SANS_B(9)
    if source_align == "right":
        sw = d.textlength(source, font=f_s)
        audit.text(d, (x1-14-sw, yy), source, f_s, pal["muted"], card=card_rect)
    else:
        audit.text(d, (x0+14, yy), source, f_s, pal["muted"], card=card_rect)

def card_text_h(d, rect, card, pal, audit, card_rect, compact=False):
    """Teks kartu horizontal: kicker + headline + deck + sumber."""
    x0, y0, x1, y1 = rect
    _, kicker, headline, deck, source = card
    audit.text(d, (x0, y0), kicker, SANS_B(9), pal["accent"], card=card_rect)
    f_h = SANS_B(11)
    lines = wrap(headline, f_h, x1-x0, d)
    lead_h = 12 if compact else 13
    yy = y0 + (11 if compact else 12)
    for ln in lines[:2]:
        audit.text(d, (x0, yy), ln, f_h, pal["ink"], card=card_rect)
        yy += lead_h
    f_d = SANS(10)
    lead_d = 11 if compact else 12
    for ln in wrap(deck, f_d, x1-x0, d)[:2]:
        audit.text(d, (x0, yy), ln, f_d, pal["muted"], card=card_rect)
        yy += lead_d
    audit.text(d, (x0, yy), source, SANS(8), pal["muted"], card=card_rect)

def card_text_v(d, rect, card, pal, audit, card_rect, show_deck=False):
    """Teks kartu vertikal: kicker + headline + deck + sumber (deck WAJIB tampil)."""
    x0, y0, x1, y1 = rect
    _, kicker, headline, deck, source = card
    audit.text(d, (x0, y0), kicker, SANS_B(9), pal["accent"], card=card_rect)
    f_h = fit_font(d, headline, 11, "DejaVuSans-Bold.ttf", x1-x0)
    audit.text(d, (x0, y0+13), headline, f_h, pal["ink"], card=card_rect)
    yy = y0 + 13 + f_h.size + 2
    if show_deck:
        f_d = SANS(9)
        for ln in wrap(deck, f_d, x1-x0, d)[:2]:
            if yy + 9 > y1:
                break
            audit.text(d, (x0, yy), ln, f_d, pal["muted"], card=card_rect)
            yy += 11
    audit.text(d, (x0, yy), source, SANS(8), pal["muted"], card=card_rect)

def frame(d, rect, pal):
    d.rectangle(rect, outline=pal["ink"], width=1)

# ---------------------------------------------------------------- palet (terkunci)
PAL_C = dict(paper="#F7F0DC", ink="#221C15", accent="#7A1F2B", amber="#D98E04",
             slate="#4A5A6A", muted="#6B6257", line="#D5C9B0", card="#FFFFFF",
             map_ocean="#DCE9E4", map_land="#EADFC6", map_coast="#9A8F77",
             map_grid="#C3D4C9", pin="#7A1F2B", label_bg="#FFFFFF")

def new_tile(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    return im, ImageDraw.Draw(im)

# ================================================================ GAMBAR FINAL
# Tahap 5–8: line art bersih (kontur tertutup, tebal-tipis konsisten) +
# warna dasar flat (palet terkunci) + cahaya/bayangan (sumber cahaya tunggal:
# kiri atas — highlight di tepi atas/kiri, bayangan di bawah/kanan) +
# rendering material (logam, air, kaca, kain, kertas dibedakan).
# Semua tile digambar TEPAT di rect-nya (clip by construction).
# TIDAK ada teks di dalam tile hero (zona aman 60%).

def art_F_H1(w, h):
    """H1 — dinding monitor 4x3 (peretasan Cloud One). Kaca layar: gradasi
    gelap + garis kode hijau + titik status amber; panel merah = peringatan."""
    im, d = new_tile(w, h)
    vgrad(d, (0, 0, w, h), "#2A3242", "#1B212B")  # cahaya dari atas
    cw, chh, gx, gy = (w-24)//4, 56, 8, 8
    for r in range(3):
        for c in range(4):
            x0 = gx + c*(cw+4)
            y0 = gy + r*(chh+6)
            red = (r == 1 and c == 3)
            # bayangan bawah-kanan tiap layar (kedalaman)
            d.rectangle([x0+2, y0+3, x0+cw+2, y0+chh+2], fill="#141A23")
            d.rectangle([x0, y0, x0+cw, y0+chh], fill="#B3271E" if red else "#1C2B45",
                        outline="#0F141C", width=2)
            # highlight tepi atas (cahaya kiri atas)
            d.line([(x0+2, y0+1), (x0+cw-2, y0+1)], fill="#4A5A70", width=1)
            if red:
                # panel peringatan: segitiga putih + tanda seru + garis bawah
                d.polygon([(x0+cw//2, y0+8), (x0+cw//2+17, y0+42), (x0+cw//2-17, y0+42)],
                          fill="#FFFFFF", outline="#8A1F16")
                d.rectangle([x0+cw//2-2, y0+20, x0+cw//2+2, y0+32], fill="#B3271E")
                d.rectangle([x0+cw//2-2, y0+35, x0+cw//2+2, y0+39], fill="#B3271E")
            else:
                for k in range(3):
                    yy = y0 + 10 + k*12
                    d.line([(x0+8, yy), (x0+cw-8-(k*7), yy)], fill="#7FD08A", width=2)
                d.ellipse([x0+cw-14, y0+6, x0+cw-8, y0+12], fill="#E8A317",
                          outline="#8A6D1F")
    # meja + keyboard (Tahap 5: garis bersih, tombol rata)
    d.rectangle([0, h-22, w-1, h-1], fill="#3A4A63")
    d.line([(0, h-22), (w-1, h-22)], fill="#5A6B7A", width=1)
    for xx in range(20, w-20, 16):
        d.rectangle([xx, h-16, xx+10, h-8], fill="#5A6B7A", outline="#2A3648")
    return im

def art_F_H2(w, h):
    """H2 — buritan kapal M/V Pacific Archer dari belakang (Teluk Oman).
    Langit gradasi + matahari + awan; laut gradasi + ombak; buritan gelap
    dengan rel putih; wake sempit biru-abu terpecah garis alur + busa;
    baling-baling + tiang kemudi digambar SETELAH wake (terlihat)."""
    im, d = new_tile(w, h)
    # langit: gradasi terang ke cakrawala (cahaya dari atas-kanan, matahari)
    vgrad(d, (0, 0, w, int(h*0.38)), "#C4DCEA", "#EAF2F5")
    d.ellipse([w-66, 6, w-34, 38], fill="#F4E9C8")  # matahari
    d.ellipse([w-72, 0, w-28, 44], outline="#E8DCC3", width=2)  # halo
    for cx in (24, 120, 210):
        d.ellipse([cx, 12, cx+34, 20], fill="#FFFFFF")
        d.ellipse([cx+12, 8, cx+44, 18], fill="#FFFFFF")
    for bx in (90, 150, 260):
        d.line([(bx, 44), (bx+4, 48)], fill="#1C2B45", width=2)
        d.line([(bx+4, 48), (bx+8, 44)], fill="#1C2B45", width=2)
    # laut: gradasi (terang di cakrawala, gelap ke bawah) + ombak
    vgrad(d, (0, int(h*0.38), w, h), "#2E6B8A", "#1F4E68")
    for yy in range(int(h*0.38)+8, h, 10):
        for xx in range(0, w, 28):
            d.arc([xx, yy, xx+20, yy+6], 180, 360, fill="#BFD9E4", width=1)
    # buritan: transom lebar + pagar putih + jendela + lambung
    tx0, tx1 = w//2-105, w//2+105
    ty0, ty1 = int(h*0.30), int(h*0.62)
    d.rectangle([tx0+2, ty0+3, tx1+2, ty1+3], fill="#12202E")  # bayangan
    d.rectangle([tx0, ty0, tx1, ty1], fill="#1C2B45", outline="#0F141C", width=2)
    d.rectangle([tx0, ty0, tx1, ty0+16], fill="#F2F0E8")  # rel atas putih
    d.line([(tx0, ty0+16), (tx1, ty0+16)], fill="#8A97A5", width=1)
    for rx in range(tx0+10, tx1-6, 16):
        d.line([(rx, ty0+2), (rx, ty0+14)], fill="#1C2B45", width=2)
    d.rectangle([tx0+30, ty0+30, tx1-30, ty0+52], fill="#3A4A63", outline="#0F141C")
    d.line([(tx0+30, ty0+30), (tx1-30, ty0+30)], fill="#5A6B7A", width=1)
    # baling-baling: elips abu + bilah + hub terang
    d.ellipse([w//2-22, ty1-10, w//2+22, ty1+18], fill="#8A97A5", outline="#0F141C", width=2)
    d.line([(w//2-22, ty1+4), (w//2+22, ty1+4)], fill="#0F141C", width=2)
    d.ellipse([w//2-5, ty1-1, w//2+5, ty1+9], fill="#DCE9EE")
    # wake V sempit biru-abu + garis alur + busa (air bergerak, bukan gunung)
    d.polygon([(w//2-18, ty1+8), (w//2+18, ty1+8), (w//2+46, h-4), (w//2-46, h-4)],
              fill="#A9C6D6")
    d.line([(w//2-18, ty1+8), (w//2-46, h-4)], fill="#DCE9EE", width=2)
    d.line([(w//2+18, ty1+8), (w//2+46, h-4)], fill="#DCE9EE", width=2)
    for wy, ww in ((ty1+18, 20), (ty1+34, 26), (ty1+50, 32), (ty1+66, 38)):
        if wy < h-12:
            d.line([(w//2-ww, wy), (w//2+ww, wy)], fill="#DCE9EE", width=2)
    for wy, ww in ((ty1+26, 16), (ty1+42, 22), (ty1+58, 28), (ty1+74, 34)):
        if wy < h-10:
            d.arc([w//2-ww, wy, w//2+ww, wy+8], 180, 360, fill="#FFFFFF", width=2)
    for fx, fy, fr in ((-20, ty1+30, 3), (16, ty1+44, 3), (-12, ty1+58, 4),
                       (22, ty1+66, 3), (0, ty1+78, 3)):
        if fy < h-8:
            d.ellipse([w//2+fx-fr, fy-fr, w//2+fx+fr, fy+fr], fill="#FFFFFF")
    # tiang kemudi SETELAH wake + outline gelap (terlihat, tidak tertutup)
    d.line([(w//2, ty1+18), (w//2, ty1+30)], fill="#0F141C", width=8)
    d.line([(w//2, ty1+18), (w//2, ty1+30)], fill="#8A97A5", width=5)
    return im

def art_F_H3(w, h):
    """H3 — papan bursa (Wall Street). Baris bergantian + batang hijau/merah
    dengan highlight atas + garis tren naik + kepala panah."""
    im, d = new_tile(w, h)
    d.rectangle([0, 0, w-1, h-1], fill="#2A3A55")
    for r in range(6):
        y0 = 12 + r*28
        row = "#28384F" if r % 2 else "#24334A"
        d.rectangle([12, y0, w-12, y0+20], fill=row, outline="#3A4A63")
        d.line([(12, y0), (w-12, y0)], fill="#4A5A70", width=1)
        for k in range(5):
            x0 = 22 + k*52
            col = "#7FD08A" if (r+k) % 4 else "#E85A50"
            d.rectangle([x0, y0+6, x0+26, y0+14], fill=col)
            d.line([(x0, y0+6), (x0+26, y0+6)], fill="#FFFFFF", width=1)
    d.line([(30, h-30), (w-46, 26)], fill="#7FD08A", width=3)
    d.line([(30, h-30), (w-46, 26)], fill="#A8E0B0", width=1)
    d.polygon([(w-46, 26), (w-68, 30), (w-50, 48)], fill="#7FD08A")
    return im

def art_F_card(kind, w, h):
    """Gambar mini kartu — kontur tertutup rapi + bayangan tanah lembut +
    highlight tepi atas (cahaya kiri atas). C8 'smoke' = gumpalan asap
    abstrak (larangan N3: BUKAN gedung)."""
    im, d = new_tile(w, h)
    d.rectangle([0, 0, w-1, h-1], fill="#F2E8D8")
    d.rectangle([0, 0, w-1, h-1], outline="#7A1F2B", width=3)
    u = w/100.0
    v = h/100.0
    # bayangan tanah lembut di bawah objek (material: objek di atas bidang)
    d.ellipse([18*u, 82*v, 82*u, 92*v], fill="#DCCFB2")
    if kind == "fleet":
        d.rectangle([0, 55*v, w-1, h-1], fill="#2E6B8A")
        d.line([(0, 55*v), (w-1, 55*v)], fill="#7FB3C8", width=1)
        d.polygon([(18*u, 42*v), (62*u, 42*v), (56*u, 58*v), (24*u, 58*v)], fill="#1C2B45",
                  outline="#0F141C")
        d.line([(18*u, 42*v), (62*u, 42*v)], fill="#4A5A70", width=1)
        d.polygon([(10*u, 30*v), (34*u, 30*v), (22*u, 42*v)], fill="#B3271E",
                  outline="#8A1F16")
    elif kind == "court":
        # Palu sidang klasik (perbaikan L3 1x — QC L4): kepala silinder
        # gelap + gagang DIAGONAL + alas bundar (sound block). Kepala dan
        # gagang TERSAMBUNG; gagang menyentuh alas. (Dulu: batang horizontal
        # + balok melayang — terbaca meja/bentuk "T".)
        d.ellipse([24*u, 74*v, 76*u, 86*v], fill="#7A5A38", outline="#3A2E1E")
        d.line([(36*u, 75*v), (64*u, 75*v)], fill="#5A4A38", width=1)
        d.polygon([(65*u, 40*v), (59*u, 36*v), (41*u, 72*v), (47*u, 76*v)],
                  fill="#7A5A38", outline="#3A2E1E")
        d.polygon([(74*u, 52*v), (80*u, 39*v), (50*u, 24*v), (44*u, 37*v)],
                  fill="#3A2E1E", outline="#0F141C")
        d.line([(80*u, 39*v), (50*u, 24*v)], fill="#5A4A38", width=1)
    elif kind == "scales":
        d.line([(50*u, 18*v), (50*u, 80*v)], fill="#1C2B45", width=3)
        d.line([(20*u, 28*v), (80*u, 28*v)], fill="#1C2B45", width=3)
        d.polygon([(20*u, 28*v), (34*u, 28*v), (27*u, 50*v)], fill="#0F6B6B",
                  outline="#0A4A4A")
        d.polygon([(66*u, 28*v), (80*u, 28*v), (73*u, 50*v)], fill="#0F6B6B",
                  outline="#0A4A4A")
        d.ellipse([47*u, 14*v, 53*u, 20*v], fill="#D9A441", outline="#8A6D1F")
    elif kind == "parliament":
        d.ellipse([25*u, 12*v, 75*u, 48*v], fill="#7A1F2B", outline="#5A1620")
        d.line([(25*u, 30*v), (75*u, 30*v)], fill="#9A4A55", width=1)
        d.rectangle([20*u, 48*v, 80*u, 56*v], fill="#7A1F2B", outline="#5A1620")
        for cx in (28, 42, 56, 70):
            d.rectangle([cx*u, 56*v, (cx+5)*u, 84*v], fill="#F2F0E8", outline="#7A1F2B")
    elif kind == "budget":
        d.ellipse([30*u, 22*v, 70*u, 62*v], fill="#D9A441", outline="#8A6D1F", width=2)
        d.arc([34*u, 26*v, 66*u, 58*v], 200, 320, fill="#F2D98A", width=2)
        d.text((40*u, 28*v), "€", font=SANS_B(int(28*u)), fill="#1C2B45")
    elif kind == "fashion":
        d.polygon([(32*u, 26*v), (44*u, 16*v), (56*u, 26*v), (68*u, 20*v),
                   (76*u, 32*v), (68*u, 42*v), (68*u, 82*v), (32*u, 82*v),
                   (32*u, 42*v), (24*u, 32*v)], fill="#0F6B6B", outline="#0A4A4A")
        d.line([(44*u, 16*v), (56*u, 26*v)], fill="#3A9A9A", width=1)
        d.rectangle([38*u, 60*v, 62*u, 68*v], fill="#F2F0E8", outline="#0A4A4A")
    elif kind == "lab":
        # Labu Erlenmeyer (perbaikan L3 1x — QC L4): tubuh conical TINGGI
        # ≈ lebar alas (34px ≈ 34px), leher silinder jelas (lebar ~1/3
        # alas), garis permukaan cairan + gelembung sebagai penanda lab.
        # (Dulu: trapesium lebar ~3x tinggi — terbaca tenda/bukit.)
        d.rectangle([46.4*u, 7*v, 53.6*u, 11*v], fill="#CFE3EC", outline="#1C2B45")
        d.rectangle([47.4*u, 11*v, 52.6*u, 25*v], fill="#CFE3EC", outline="#1C2B45")
        d.polygon([(47.4*u, 25*v), (52.6*u, 25*v), (57.85*u, 85.7*v),
                   (42.15*u, 85.7*v)], fill="#CFE3EC", outline="#1C2B45")
        d.polygon([(44.4*u, 60*v), (55.6*u, 60*v), (57.85*u, 85.7*v),
                   (42.15*u, 85.7*v)], fill="#2E7D4F")
        d.polygon([(47.4*u, 25*v), (52.6*u, 25*v), (57.85*u, 85.7*v),
                   (42.15*u, 85.7*v)], outline="#1C2B45")
        d.line([(44.4*u, 60*v), (55.6*u, 60*v)], fill="#7FBF8F", width=1)
        d.ellipse([48.3*u, 62.9*v, 49.9*u, 69.2*v], fill="#7FBF8F")
        d.ellipse([51.6*u, 70.5*v, 53*u, 75.9*v], fill="#CFE3EC")
        d.ellipse([45.7*u, 74.6*v, 46.9*u, 79*v], fill="#7FBF8F")
        d.line([(47.6*u, 34*v), (45.6*u, 64*v)], fill="#F2F0E8", width=1)
    elif kind == "smoke":
        # gumpalan asap abstrak — BUKAN gedung (larangan N3)
        for sx, sy, sr, col in ((38, 38, 16, "#9AA7B2"), (58, 28, 19, "#8A97A5"),
                                (72, 44, 14, "#9AA7B2"), (44, 58, 13, "#7A8794"),
                                (64, 60, 12, "#8A97A5")):
            d.ellipse([(sx-sr)*u, (sy-sr)*v, (sx+sr)*u, (sy+sr)*v], fill=col)
        d.ellipse([50*u, 20*v, 66*u, 34*v], fill="#AAB6C0")  # sorot atas (cahaya)
    elif kind == "cart":
        d.polygon([(22*u, 34*v), (78*u, 34*v), (70*u, 62*v), (30*u, 62*v)], fill="#0F6B6B",
                  outline="#0A4A4A")
        d.line([(22*u, 34*v), (78*u, 34*v)], fill="#3A9A9A", width=1)
        d.line([(16*u, 26*v), (78*u, 26*v)], fill="#1C2B45", width=3)
        d.ellipse([34*u, 66*v, 44*u, 76*v], fill="#1C2B45")
        d.ellipse([60*u, 66*v, 70*u, 76*v], fill="#1C2B45")
    elif kind == "bars":
        vals = [24, 34, 28, 44, 38, 56, 68]
        bw = 12
        for i, vv in enumerate(vals):
            d.rectangle([(8+i*bw)*u, (88-vv)*v, (8+(i+1)*bw-2)*u, 88*v],
                        fill="#2E7D4F", outline="#1E5A38")
            d.line([(8+i*bw)*u, (88-vv)*v, (8+(i+1)*bw-2)*u, (88-vv)*v],
                   fill="#7FBF8F", width=1)
        d.line([(4*u, 88*v), (96*u, 88*v)], fill="#1C2B45", width=2)
    return im

CARD_ART = ["fleet", "court", "scales", "parliament", "budget",
            "fashion", "lab", "smoke", "cart", "bars"]

# ---------------------------------------------------------------- masthead (lock)
def masthead_F(d, pal, audit, y0=12):
    d.rectangle([20, y0+16, 244, y0+52], outline=pal["accent"], width=1)
    audit.text(d, (32, y0+20), "27", SERIF_B(24), pal["ink"])
    audit.text(d, (78, y0+22), "NOVEMBER 2026", SANS_B(11), pal["accent"])
    audit.text(d, (78, y0+38), "FRIDAY", SANS_B(9), pal["muted"])
    d.rectangle([772, y0+16, 1004, y0+52], outline=pal["accent"], width=1)
    audit.text(d, (784, y0+20), "48", SERIF_B(24), pal["ink"])
    audit.text(d, (828, y0+24), "STORIES", SANS_B(11), pal["accent"])
    audit.text(d, (828, y0+38), "10 REGIONS", SANS_B(9), pal["muted"])
    f_k = SANS_B(11)
    s = "FRIDAY 27 NOVEMBER 2026"
    audit.text(d, ((1024-d.textlength(s, font=f_k))/2, y0+2), s, f_k, pal["accent"])
    f_t = SERIF_B(36)
    t = "THE WORLD IN ONE DAY"
    audit.text(d, ((1024-d.textlength(t, font=f_t))/2, y0+16), t, f_t, pal["ink"])
    f_d = SERIF(10)
    deck = "Hackers breach Air Force cloud · 15th Iran ship disabled · Wall St best week in a year"
    while d.textlength(deck, font=f_d) > 516 and f_d.size > 8:
        f_d = SERIF(f_d.size-1)
    dw = d.textlength(deck, font=f_d)
    audit.text(d, (508-dw/2, y0+54), deck, f_d, pal["muted"])
    d.line([(20, y0+66), (1004, y0+66)], fill=pal["ink"], width=2)

# ---------------------------------------------------------------- layout final (geometri LOCK — tidak diubah)
def layout_final():
    img = Image.new("RGB", (W, H), PAL_C["paper"])
    d = ImageDraw.Draw(img)
    au = Audit()
    masthead_F(d, PAL_C, au)
    region_strip(d, 82, PAL_C)
    # triptych: H1 360px dominan vs H2/H3 302px; art y128-345 (217px);
    # zona teks y345-420; sumber rata kanan.
    arts = [art_F_H1, art_F_H2, art_F_H3]
    col_w = [360, 302, 302]
    col_x0 = [20, 390, 702]
    for i, hero in enumerate(HEROES):
        x0 = col_x0[i]
        x1 = x0 + col_w[i]
        r = (x0, 100, x1, 420)
        frame(d, r, PAL_C)
        kicker_text(d, x0+14, 112, hero[1], PAL_C, au, r)
        au.art(img, (x0+1, 128, x1-1, 345), arts[i](x1-x0-2, 217))
        au.hero_rects.append((x0+1, 128, x1-1, 345))
        hero_text(d, (x0, 345, x1, 420), hero, PAL_C, au, r,
                  head_size=22 if i == 0 else 20, source_align="right")
    number_strip(d, (20, 420, 1004, 464), PAL_C, au)
    # kartu 4 kolom: 3/3/2/2
    col_x = [20, 268, 516, 764]
    col_n = [3, 3, 2, 2]
    ci = 0
    for col, n in enumerate(col_n):
        x0 = col_x[col]
        x1 = x0 + 240
        if n == 3:
            ys = [(464, 558), (566, 660), (668, 764)]
            for (y0, y1) in ys:
                r = (x0, y0, x1, y1)
                frame(d, r, PAL_C)
                card = CARDS[ci]
                short = DECK_SHORT.get(card[0], card[3])
                card = (card[0], card[1], card[2], short, card[4])
                au.art(img, (x0+12, y0+12, x0+82, y0+82),
                       art_F_card(CARD_ART[ci], 70, 70))
                card_text_h(d, (x0+90, y0+12, x1-12, y1-12), card, PAL_C, au, r,
                            compact=True)
                ci += 1
        else:
            ys = [(464, 610), (618, 764)]
            for (y0, y1) in ys:
                r = (x0, y0, x1, y1)
                frame(d, r, PAL_C)
                card = CARDS[ci]
                short = DECK_SHORT.get(card[0], card[3])
                card_s = (card[0], card[1], card[2], short, card[4])
                au.art(img, (x0+12, y0+12, x1-12, y0+68),
                       art_F_card(CARD_ART[ci], 216, 56))
                card_text_v(d, (x0+12, y0+76, x1-12, y1-12), card_s, PAL_C, au, r,
                            show_deck=True)
                ci += 1
    # bawah: peta + DATE CHECK berdampingan, lalu daftar 4 kolom
    d.rectangle([20, 764, 620, 894], outline=PAL_C["ink"], width=1)
    mt = Image.new("RGB", (598, 128), PAL_C["map_ocean"])
    md = ImageDraw.Draw(mt)
    draw_map(md, (0, 0, 598, 128), PAL_C, au)
    img.paste(mt, (21, 765))
    au.art_layer.paste(mt.convert("RGBA"), (21, 765))
    au.art_rects.append((21, 765, 619, 893))
    au.map_rect = (21, 765, 619, 893)
    au.pin_labels = [(x+21, y+765, x2+21, y2+765) for (x, y, x2, y2) in au.pin_labels]
    # DATE CHECK: judul + 4 item yang dikeluarkan (2 kolom) + footer + stempel
    dc = (628, 764, 1004, 894)
    d.rectangle(dc, outline=PAL_C["accent"], width=2)
    f_t = SANS_B(12)
    au.text(d, (641, 778), "DATE CHECK — READ THIS FIRST", f_t, PAL_C["accent"], card=dc)
    f_i = SANS(10)
    left_out = [
        ("Delhi rescue", "late Thu"),
        ("Niger attack", "late Thu"),
        ("Venezuela", "26 Nov"),
        ("Denisovan paper", "25 Nov"),
    ]
    for k, (name, why) in enumerate(left_out):
        cx = 641 if k % 2 == 0 else 836
        yy = 800 + (k//2)*14
        au.text(d, (cx, yy), f"×  {name} — {why}", f_i, PAL_C["ink"], card=dc)
    f_f = SANS_B(9)
    au.text(d, (641, 852), "Every story here first reported", f_f, PAL_C["muted"], card=dc)
    au.text(d, (641, 866), "Friday 27 November 2026.", f_f, PAL_C["muted"], card=dc)
    d.rectangle([820, 840, 990, 882], outline=PAL_C["accent"], width=1)
    f_s = SANS_B(14)
    au.text(d, (905-d.textlength("48/48", font=f_s)/2, 846), "48/48", f_s,
            PAL_C["accent"], card=dc)
    f_s2 = SANS_B(8)
    au.text(d, (905-d.textlength("VERIFIED 27 NOV", font=f_s2)/2, 866),
            "VERIFIED 27 NOV", f_s2, PAL_C["muted"], card=dc)
    # daftar 4 kolom, font 10px
    draw_list(d, (20, 900, 1004, 1004), PAL_C, au, 4, fs=10, lh=10, head_gap=14)
    footer(d, 1008, PAL_C, au)
    return img, au

# ---------------------------------------------------------------- audit ukur
def _largest_empty_rect(empty, min_w_cells, min_h_cells):
    """Persegi kosong terbesar (sel) via histogram per baris."""
    rows, cols = empty.shape
    heights = np.zeros(cols, dtype=int)
    best_area, best = 0, None
    for r in range(rows):
        heights = np.where(empty[r], heights+1, 0)
        stack = []
        for c in range(cols+1):
            hcur = heights[c] if c < cols else 0
            while stack and hcur < heights[stack[-1]]:
                h0 = heights[stack.pop()]
                left = stack[-1]+1 if stack else 0
                wdt = c-left
                if h0 >= min_h_cells and wdt >= min_w_cells:
                    area = h0*wdt
                    if area > best_area:
                        best_area, best = area, (r-h0+1, left, h0, wdt)
            stack.append(c)
    return best_area, best

def audit_fill(img, content, bg_hex, cell=4, thresh=12):
    """Aturan keras 1 — DEFINISI BENAR: blok kosong = persegi >=80x40 px TANPA
    1 piksel tinta di SELURUH halaman. Tinta = piksel yang berbeda >thresh
    (jumlah |selisih| RGB) dari SEMUA warna latar terdaftar. Total = gabungan
    luas semua blok; % = terhadap halaman penuh 1024x1024."""
    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    h, w, _ = arr.shape
    bg = np.array([_hex2rgb(c) for c in bg_hex], dtype=np.int16)
    dmin = np.full((h, w), 10**9)
    for b in bg:
        dd = np.abs(arr - b).sum(axis=2)
        dmin = np.minimum(dmin, dd)
    ink = dmin > thresh
    x0, y0, x1, y1 = content
    rows, cols = (y1-y0)//cell, (x1-x0)//cell
    sub = ink[y0:y0+rows*cell, x0:x0+cols*cell]
    empty = ~sub.reshape(rows, cell, cols, cell).any(axis=(1, 3))
    min_w, min_h = math.ceil(80/cell), math.ceil(40/cell)
    total_cells, largest, lbb = 0, 0, None
    rects = []
    for _ in range(300):
        area_cells, rect = _largest_empty_rect(empty, min_w, min_h)
        if not rect or area_cells == 0:
            break
        r0, c0, hh, ww = rect
        area_px = area_cells*cell*cell
        total_cells += area_cells
        bb = (c0*cell+x0, r0*cell+y0, (c0+ww)*cell+x0, (r0+hh)*cell+y0)
        rects.append((area_px, bb))
        if area_px > largest:
            largest, lbb = area_px, bb
        empty[r0:r0+hh, c0:c0+ww] = False
    total_px = total_cells*cell*cell
    total_pct = round(total_px/(w*h)*100, 2)
    return largest, lbb, total_px, total_pct, rects

def audit_clip(au):
    a = np.asarray(au.art_layer)
    alpha = a[:, :, 3]
    mask = np.zeros((H, W), dtype=bool)
    for (x0, y0, x1, y1) in au.art_rects:
        mask[y0:y1, x0:x1] = True
    return int(((alpha > 0) & (~mask)).sum())

def audit_safezone(au):
    hits = 0
    for (x0, y0, x1, y1) in au.hero_rects:
        cx0, cy0 = x0+0.2*(x1-x0), y0+0.2*(y1-y0)
        cx1, cy1 = x0+0.8*(x1-x0), y0+0.8*(y1-y0)
        for (bb, card, kind) in au.texts:
            if rects_overlap(bb, (cx0, cy0, cx1, cy1)):
                hits += 1
        for lb in au.labels_in_art:
            if rects_overlap(lb, (cx0, cy0, cx1, cy1)):
                hits += 1
    return hits

def audit_pins(au):
    over = 0
    labs = au.pin_labels
    min_gap = 999
    for i in range(len(labs)):
        for j in range(i+1, len(labs)):
            if rects_overlap(labs[i], labs[j], gap=1):
                over += 1
            dx = max(labs[j][0]-labs[i][2], labs[i][0]-labs[j][2])
            dy = max(labs[j][1]-labs[i][3], labs[i][1]-labs[j][3])
            g = max(dx, dy)
            if g < min_gap:
                min_gap = g
    mr = au.map_rect
    outside = sum(1 for lb in labs
                  if not (lb[0] >= mr[0] and lb[1] >= mr[1]
                          and lb[2] <= mr[2] and lb[3] <= mr[3]))
    min_top = min((lb[1]-mr[1] for lb in labs), default=999)
    return over, outside, min_gap, min_top

def audit_margin(au):
    bad_card, bad_band = [], []
    for (bb, card, kind) in au.texts:
        ds = (bb[0]-card[0], bb[1]-card[1], card[2]-bb[2], card[3]-bb[3])
        m = min(ds)
        if kind == "card" and m < 12:
            bad_card.append((bb, card, m))
        if kind == "band" and m < 8:
            bad_band.append((bb, card, m))
    return au.min_pad_card, au.min_pad_band, bad_card, bad_band

def hero_luminance(img, au):
    """Luminansi rata-rata tiap art hero + tiap kolom hero (cek hierarki H1)."""
    arr = np.asarray(img.convert("L")).astype(float)
    out = []
    for (x0, y0, x1, y1) in au.hero_rects:
        out.append(round(float(arr[y0:y1, x0:x1].mean()), 1))
    return out

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    import os
    out = os.path.expanduser("~/workspace/makefun-profesi-chain-test/ni27")
    print("=== L3 BUILDER — gambar final ni27 (C TRIPTYCH, v1.4) ===")
    img, au = layout_final()
    p = f"{out}/gambar-final-ni27.png"
    img.save(p)
    bg = [PAL_C["paper"], PAL_C["card"], PAL_C["map_ocean"], PAL_C["map_land"]]
    largest, lbb, total_px, total_pct, rects = audit_fill(img, (0, 0, W, H), bg)
    clip = audit_clip(au)
    safe = audit_safezone(au)
    pover, pout, pmingap, pmin_top = audit_pins(au)
    mcard, mband, bad_card, bad_band = audit_margin(au)
    print(f"[final] fill blok terbesar={largest}px2 {lbb} total={total_px}px2 "
          f"({total_pct}% halaman, batas 3%={int(W*H*0.03)}px2) "
          f"| clip={clip}px | zona aman={safe} | pin tabrakan={pover} pin keluar={pout} "
          f"pin celah min={pmingap}px pin atas min={pmin_top}px "
          f"| margin card min={mcard}px (pelanggar={len(bad_card)}) "
          f"band min={mband}px (pelanggar={len(bad_band)})")
    for b in bad_card[:5]:
        print(f"    MARJIN CARD <12px: bbox={b[0]} card={b[1]} min={b[2]}")
    for b in bad_band[:5]:
        print(f"    MARJIN BAND <8px: bbox={b[0]} band={b[1]} min={b[2]}")
    for area, bb in sorted(rects, reverse=True)[:6]:
        print(f"    BLOK KOSONG {area}px2 {bb}")
    print("luminansi art hero (H1/H2/H3):", hero_luminance(img, au))
    print("=== SELESAI ===")
