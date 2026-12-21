"""Horóscopo da semana em post único: capa com os 12 signos e a data, um slide por signo e o story.
Uso: python3 scripts/horoscopo_semana.py midia/AAAA horoscopo.json AAAA-MM-DD extra.json
extra.json: {"semana": "21→27/12", "data": "21 a 27 de dezembro", "frases": [12 frases curtas, de Áries a Peixes]}"""
import json, pathlib, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTES = pathlib.Path(__file__).resolve().parent / "fontes"
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1350
FUNDO, CREME, TINTA = (21, 17, 26), (244, 236, 230), (21, 17, 26)
ORQ, ORQ_ESC, MUSGO, MUSGO_ESC = (197, 139, 242), (142, 79, 196), (169, 196, 108), (74, 96, 32)

gotica = lambda s: ImageFont.truetype(str(FONTES / "UnifrakturCook-Bold.ttf"), s)
marker = lambda s: ImageFont.truetype(str(FONTES / "PermanentMarker-Regular.ttf"), s)
inter = lambda s: ImageFont.truetype(str(FONTES / "Inter-Medium.otf"), s)

def mono(s):
    f = ImageFont.truetype(str(FONTES / "JetBrainsMono-var.ttf"), s)
    f.set_variation_by_axes([500])
    return f

def fundo(w=W, h=H, seed=3):
    im = Image.new("RGB", (w, h), FUNDO)
    px = im.load()
    rnd = random.Random(seed)
    for _ in range(w * h // 18):
        x, y = rnd.randrange(w), rnd.randrange(h)
        v = rnd.randrange(24, 40)
        px[x, y] = (v, v - 4, v + 4)
    return im

def fita(larg, cor, ang):
    t = Image.new("RGBA", (larg, 46), (*cor, 205))
    return t.rotate(ang, expand=True, resample=Image.BICUBIC)

def colar(im, peca, ang, cx, cy, cor_fita=ORQ, fita_ang=3, larg_fita=170):
    s = Image.new("RGBA", (peca.width + 80, peca.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((40, 40, peca.width + 40, peca.height + 40), fill=(0, 0, 0, 150))
    s = s.filter(ImageFilter.GaussianBlur(14)).rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(s, (cx - s.width // 2 + 12, cy - s.height // 2 + 16), s)
    p = peca.convert("RGBA").rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(p, (cx - p.width // 2, cy - p.height // 2), p)
    if cor_fita:
        t = fita(larg_fita, cor_fita, fita_ang)
        im.paste(t, (cx - t.width // 2, cy - peca.height // 2 - 22), t)

GLIFOS = {"Áries": "♈", "Touro": "♉", "Gêmeos": "♊", "Câncer": "♋", "Leão": "♌", "Virgem": "♍", "Libra": "♎", "Escorpião": "♏", "Sagitário": "♐", "Capricórnio": "♑", "Aquário": "♒", "Peixes": "♓"}

def signo_papel(signo, lado):
    p = Image.new("RGB", (lado, lado), CREME)
    d = ImageDraw.Draw(p)
    f = ImageFont.truetype(str(FONTES / "DejaVuSans.ttf"), int(lado * 0.62))
    g = GLIFOS[signo] + "\ufe0e"
    x0, y0, x1, y1 = d.textbbox((0, 0), g, font=f)
    d.text(((lado - (x1 - x0)) / 2 - x0, (lado - (y1 - y0)) / 2 - y0 - lado * 0.04), g, font=f, fill=ORQ_ESC)
    return p

def quebra(d, txt, f, larg):
    linhas, atual = [], ""
    for w in txt.split():
        t = f"{atual} {w}".strip()
        if d.textlength(t, font=f) <= larg or not atual:
            atual = t
        else:
            linhas.append(atual)
            atual = w
    return linhas + [atual]

def bloco(d, xy, txt, f, larg, cor, entre):
    x, y = xy
    for l in quebra(d, txt, f, larg):
        d.text((x, y), l, font=f, fill=cor)
        y += entre
    return y

def nota(txt, larg, f, entre, pad=46):
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    linhas = quebra(tmp, txt, f, larg - 2 * pad)
    p = Image.new("RGB", (larg, pad * 2 + entre * len(linhas) - (entre - f.size) + 8), CREME)
    d = ImageDraw.Draw(p)
    for i, l in enumerate(linhas):
        d.text((pad, pad + i * entre), l, font=f, fill=TINTA)
    return p

def slide_signo(s, semana):
    im = fundo(seed=sum(map(ord, s["signo"])))
    d = ImageDraw.Draw(im)
    d.text((70, 64), f"// horóscopo da semana · {semana}", font=mono(24), fill=ORQ)
    colar(im, signo_papel(s["signo"], 360), -4, 260, 400)
    x = 500
    f = gotica(118)
    while d.textlength(s["signo"], font=f) > W - x - 60:
        f = gotica(f.size - 6)
    d.text((x, 175), s["signo"], font=f, fill=CREME)
    bloco(d, (x, 340), s["frase"], marker(42), W - x - 60, MUSGO, 58)
    n = nota(s["texto"], 940, inter(36), 55)
    colar(im, n, 1, W // 2, 760 + n.height // 2, cor_fita=MUSGO, fita_ang=-4, larg_fita=150)
    return im

def capa(sinais, data, w=W, h=H, topo=200, cols=4, lado=180, passo=(240, 225)):
    im = fundo(w, h, seed=11)
    d = ImageDraw.Draw(im)
    angs = [-5, 3, -2, 4, -4, 2, 5, -3]
    x0 = (w - (cols - 1) * passo[0]) // 2
    for i, s in enumerate(sinais):
        a = angs[i % len(angs)]
        colar(im, signo_papel(s["signo"], lado), a, x0 + (i % cols) * passo[0], topo + (i // cols) * passo[1], cor_fita=ORQ if i % 2 == 0 else MUSGO, fita_ang=-a, larg_fita=90)
    y = topo + (len(sinais) + cols - 1) // cols * passo[1] - 30
    for l in quebra(d, "Horóscopo da semana", gotica(124), w - 140):
        d.text((70, y), l, font=gotica(124), fill=CREME)
        y += 128
    d.text((74, y + 16), data, font=marker(52), fill=MUSGO)
    return im

NOMES = list(GLIFOS)
semanas = json.load(open(sys.argv[2]))
chave = sys.argv[3]
extra = json.load(open(sys.argv[4]))
textos = semanas[chave]["textos"]
sinais = [{"signo": n, "texto": t, "frase": f} for n, t, f in zip(NOMES, textos, extra["frases"])]
semana = extra["semana"]
capa(sinais, extra["data"]).save(OUT / "horo-00.jpg", quality=92)
for i, s in enumerate(sinais, 1):
    slide_signo(s, semana).save(OUT / f"horo-{i:02d}.jpg", quality=92)
capa(sinais, extra["data"], 1080, 1920, topo=420, cols=3, lado=210, passo=(320, 270)).save(OUT / "horo-story.jpg", quality=92)
