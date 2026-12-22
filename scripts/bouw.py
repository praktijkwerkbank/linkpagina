#!/usr/bin/env python3
"""Linkpagina van Praktijkwerkbank: bouwt een eigen linkpagina (link in bio) uit links.json.

Gebruik:
  python3 bouw.py --nieuw pad/naar/map     maakt een nieuwe projectmap met een voorbeeld-links.json
  python3 bouw.py pad/naar/map/links.json  bouwt de pagina
  python3 bouw.py --waarheen pad/naar/map  toont host, map op de server en uitvoermap (voor het uploadscript)

Uitvoer: site/<mapnaam uit het adres>/ naast links.json, met index.html, img/ en fonts/.
Bij elke bouw wordt ook de deelkaart gemaakt (img/deel.jpg, 1200x630): het plaatje dat
WhatsApp, iMessage, LinkedIn en Facebook tonen als iemand de link deelt.
Het script vervangt alleen een uitvoermap die het zelf maakte, en pas als de nieuwe pagina af is.

Alles staat in links.json: naam, bio, headerfoto, links met plaatje, socials en kleuren.
Nodig: Python 3.9 of nieuwer met Pillow 10.1 of nieuwer, in een venv in de projectmap (zie SKILL.md).

Jens Kemna, Praktijkwerkbank (https://praktijkwerkbank.nl). Licentie van dit script: MIT (zie LICENSE-MIT).
"""
import hashlib
import html
import io
import json
import math
import os
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
    PILLOW = tuple(int(d) for d in re.findall(r"\d+", Image.__version__)[:2]) >= (10, 1)
except ImportError:
    PILLOW = False

# Lijn-iconen (24x24, stroke). Nieuwe soort toevoegen = een regel erbij.
ICONEN = {
    "instagram": '<rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r=".6" fill="currentColor"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "youtube": '<path d="M2.5 17a24.12 24.12 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.56 49.56 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.12 24.12 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.55 49.55 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "tiktok": '<path d="M9 12a4 4 0 1 0 4 4V3a5 5 0 0 0 5 5"/>',
    "whatsapp": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "telefoon": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "website": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "x": '<path d="M4 4l16 16M20 4 4 20"/>',
    "spotify": '<circle cx="12" cy="12" r="10"/><path d="M8 15.2c2.6-.9 5.4-.7 7.8.6"/><path d="M7.2 12.1c3.2-1.1 6.9-.9 9.8.8"/><path d="M6.6 9c3.7-1.3 8.4-1.1 11.6 1"/>',
    "podcast": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
    "agenda": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
}
SKILL_MAP = Path(__file__).resolve().parent.parent
SKILL_FONTS = SKILL_MAP / "assets" / "fonts"
KOPFONT = "playfair-600-latin.woff2"
# Wat een bezoeker leest of hoort, per taal van de pagina ("taal" in links.json).
TEKSTEN = {
    "nl": {"deel": "Deel deze pagina", "gekopieerd": "Link gekopieerd"},
    "en": {"deel": "Share this page", "gekopieerd": "Link copied"},
    "es": {"deel": "Compartir esta página", "gekopieerd": "Enlace copiado"},
    "de": {"deel": "Diese Seite teilen", "gekopieerd": "Link kopiert"},
    "fr": {"deel": "Partager cette page", "gekopieerd": "Lien copié"},
}
DEEL_ICOON = '<path d="M12 3v12"/><path d="m8 7 4-4 4 4"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>'


def e(tekst):
    return html.escape(str(tekst), quote=True)


def icoon(inhoud):
    return ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + inhoud + "</svg>")


def slug(tekst):
    s = re.sub(r"[^a-z0-9]+", "-", tekst.lower()).strip("-")
    return s[:40] or "beeld"


def pad_uit(tekst, waar):
    """Een pad dat met ~ begint wijst naar de thuismap. Zonder dit zou er een map ontstaan die echt ~ heet,
    en zo'n map wissen in de terminal is gevaarlijk."""
    try:
        return Path(tekst).expanduser()
    except RuntimeError:
        sys.exit(f"Het pad bij {waar} klopt niet: {tekst}. Schrijf het hele pad, zonder ~ ervoor.")


def open_beeld(pad, doorzichtig=False):
    """Leest een foto. Doorzichtige delen worden wit, tenzij doorzichtig=True (dan komt er RGBA of RGB uit)."""
    try:
        im = Image.open(pad)
        im.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        # OSError dekt ook UnidentifiedImageError (onbekend formaat) en een half bestand.
        extra = (" Dit is een HEIC-foto van een iPhone. Zet hem eerst om naar jpg; op een Mac kan dat met: "
                 f"sips -s format jpeg {shlex.quote(str(pad))} --out {shlex.quote(str(Path(pad).with_suffix('.jpg')))}"
                 if Path(pad).suffix.lower() in (".heic", ".heif") else " Gebruik een jpg, png of webp.")
        sys.exit(f"Ik kan deze foto niet lezen: {pad}.{extra}")
    soort = im.format
    try:
        im = ImageOps.exif_transpose(im)  # telefoons bewaren de draaiing los van het beeld
        if im.mode.startswith("I;16") or (im.mode == "I" and soort == "PNG"):
            # Een grijze foto met 16 bits per kleur: zonder omrekenen wordt die helemaal wit.
            im = im.convert("I").point(lambda v: v * (1 / 256)).convert("L")
        elif im.mode in ("I", "F"):
            raise ValueError("onbekend bereik")
        if doorzichtig and (im.mode in ("LA", "PA", "RGBA") or "transparency" in im.info):
            return im.convert("RGBA")
        if im.mode in ("P", "LA"):
            im = im.convert("RGBA")
        if im.mode == "RGBA":
            wit = Image.new("RGB", im.size, (255, 255, 255))
            wit.paste(im, mask=im.split()[3])
            im = wit
        return im.convert("RGB")
    except (OSError, SyntaxError, ValueError):
        sys.exit(f"Deze foto heeft een kleurformaat dat ik niet kan omzetten: {pad}. Bewaar hem opnieuw als jpg.")


def bewaar_logo(bron, doel):
    """Slaat het logo opnieuw op, met alleen het beeld. In een foto van een telefoon staan ook het toestel en de
    locatie, en die horen niet op een openbare site. Een svg heeft geen beeldpunten en gaat ongewijzigd mee."""
    soort = {".png": "PNG", ".webp": "WEBP", ".gif": "GIF", ".jpg": "JPEG", ".jpeg": "JPEG"}.get(doel.suffix)
    if soort is None:
        if b"<svg" not in bron.read_bytes().replace(b"\0", b""):
            sys.exit(f"Het logo {bron} is geen svg, ook al heet het zo. Bewaar het opnieuw als svg of png.")
        shutil.copyfile(bron, doel)
        return
    im = open_beeld(bron, doorzichtig=soort != "JPEG")
    with Image.open(bron) as ruw:
        if getattr(ruw, "n_frames", 1) > 1 and ruw.format != "MPO":  # MPO: een gewone foto van sommige telefoons
            print("LET OP: het logo beweegt. Op de pagina komt alleen het eerste beeld.")
    kleuren = im.info.get("icc_profile")
    schoon = Image.new(im.mode, im.size)  # een leeg vel: zo gaat er niets uit het oude bestand mee
    schoon.paste(im)
    if kleuren:
        schoon = naar_srgb(schoon, kleuren)
    schoon.save(doel, soort, **{"PNG": {"optimize": True}, "GIF": {}, "JPEG": {"quality": 92, "optimize": True},
                                "WEBP": {"quality": 92}}[soort])


def naar_srgb(im, profiel):
    """Zet de kleuren om naar die van het web. Zonder dit verkleurt bijvoorbeeld een schermafdruk van een Mac."""
    try:
        from PIL import ImageCms
        van = ImageCms.ImageCmsProfile(io.BytesIO(profiel))
        nieuw_ = ImageCms.profileToProfile(im.convert("RGB"), van, ImageCms.createProfile("sRGB"), outputMode="RGB")
        if im.mode == "RGBA":
            nieuw_.putalpha(im.getchannel("A"))
        nieuw_.info.clear()
        return nieuw_
    except Exception:  # een profiel dat niet bij dit beeld past: dan de kleuren laten zoals ze zijn
        return im


def vierkant(im, focus=(0.5, 0.5)):
    b, h = im.size
    z = min(b, h)
    x = int((b - z) * focus[0])
    y = int((h - z) * focus[1])
    return im.crop((x, y, x + z, y + z))


def font_pad(basis, naam):
    for map_ in (basis / "fonts", SKILL_FONTS):
        if (map_ / naam).exists():
            return map_ / naam
    sys.exit(f"Font {naam} niet gevonden in {basis / 'fonts'} of {SKILL_FONTS}")


FORMAAT = {".woff2": ("woff2", "font/woff2"), ".woff": ("woff", "font/woff"),
           ".ttf": ("truetype", "font/ttf"), ".otf": ("opentype", "font/otf")}


def tekst_bestanden(t):
    """Geeft {gewicht: bestandsnaam}. Een los bestand telt als variabel font (400 tot 600)."""
    spec = t.get("tekst_font_bestand", "inter-latin.woff2")
    if isinstance(spec, dict):
        return {int(g): naam for g, naam in spec.items()}
    return {0: spec}


def tekst_font_voor(basis, t, gewicht):
    b = tekst_bestanden(t)
    if 0 in b:
        return font_pad(basis, b[0]), gewicht
    dichtst = min(b, key=lambda g: abs(g - gewicht))
    return font_pad(basis, b[dichtst]), None


def helderheid(hexkleur):
    k = hexkleur.lstrip("#")
    w = []
    for i in (0, 2, 4):
        v = int(k[i:i + 2], 16) / 255
        w.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * w[0] + 0.7152 * w[1] + 0.0722 * w[2]


def contrast(a, b):
    x, y = helderheid(a), helderheid(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def focus_punt(tekst):
    """Maakt van "50% 30%" de getallen (0.5, 0.3). De vorm is in controleer() al nagekeken."""
    x, y = (float(d) / 100 for d in (tekst or "50% 50%").replace("%", "").split())
    return (x, y)


def rgb(hexkleur):
    k = hexkleur.lstrip("#")
    return ",".join(str(int(k[i:i + 2], 16)) for i in (0, 2, 4))


def laad_font(pad, grootte, gewicht=None):
    """Laadt een font uit fonts/. Lukt dat niet, dan het standaardfont van Pillow."""
    try:
        f = ImageFont.truetype(str(pad), grootte)
        if gewicht:
            try:
                f.set_variation_by_axes([gewicht])
            except Exception:
                pass
        return f
    except Exception:
        return ImageFont.load_default(grootte)


def font_compleet(d):
    """Een half gedownload font tekent soms nog wel, maar een browser weigert het. Voorin staat hoe lang het hoort te zijn."""
    def getal(plek, n=4):
        return int.from_bytes(d[plek:plek + n], "big")
    if d[:4] in (b"wOFF", b"wOF2"):
        return getal(8) <= len(d)
    if d[:4] == b"ttcf":
        return False  # een verzameling van fonts in een bestand: dat kan een browser niet aan
    return all(getal(p + 8) + getal(p + 12) <= len(d) for p in range(12, 12 + 16 * getal(4, 2), 16))


def leesbaar_font(pad):
    """Kijkt of het bestand heel is en tekent een paar letters."""
    try:
        # Via de inhoud en niet via de naam: Pillow zoekt anders stil een font met dezelfde naam op de computer.
        d = pad.read_bytes()
        ImageFont.truetype(io.BytesIO(d), 40).getmask("Aa Ee Gg Rr 019 ./-")
        return font_compleet(d)
    except Exception:
        return False


def controleer_font(pad):
    if leesbaar_font(pad):
        return
    if pad.suffix.lower() == ".woff2" and not leesbaar_font(SKILL_FONTS / KOPFONT):
        print(f"LET OP: Pillow op deze computer kan geen woff2 lezen, dus {pad.name} kon ik niet nakijken. De deelkaart "
              "krijgt een ander lettertype. Met een ttf- of otf-bestand in fonts/ gaat het wel goed.")
        return
    sys.exit(f"Ik kan het fontbestand {pad} niet lezen. Het is kapot of het is geen lettertype. Download het opnieuw, "
             "of haal het veld uit 'thema' om het standaardfont te gebruiken.")


def breek(teken, tekst, font, breedte):
    regels, regel = [], ""
    for woord in tekst.split():
        proef = (regel + " " + woord).strip()
        if teken.textlength(proef, font=font) <= breedte or not regel:
            regel = proef
        else:
            regels.append(regel)
            regel = woord
    if regel:
        regels.append(regel)
    return regels


def pas_in(teken, tekst, font, breedte):
    """Kort tekst in met drie puntjes als hij echt niet past."""
    if teken.textlength(tekst, font=font) <= breedte:
        return tekst
    while tekst and teken.textlength(tekst + "\u2026", font=font) > breedte:
        tekst = tekst[:-1]
    return tekst.rstrip() + "\u2026"


def maak_deelkaart(c, t, kop_v, basis, doel):
    """De kaart die WhatsApp, iMessage, LinkedIn en Facebook tonen als iemand de link deelt.
    1200x630: foto links die overloopt in de achtergrond, rechts naam, bio en het adres."""
    S = 2  # dubbel tekenen en verkleinen geeft scherpe letters
    B, H = 1200 * S, 630 * S
    bg = tuple(int(v) for v in rgb(t.get("achtergrond", "#F5F1E9")).split(","))
    inkt = tuple(int(v) for v in rgb(t.get("tekst", "#2A4A2E")).split(","))
    licht_op_donker = helderheid(t.get("tekst", "#2A4A2E")) > 0.5
    kaart = Image.new("RGB", (B, H), bg)
    veld = t.get("kleurveld") or []
    if veld:
        plekken = [(0.62, -0.05), (1.02, 0.10), (0.70, 1.08), (1.02, 0.95)]
        klein = (B // 8, H // 8)
        for i, kleur in enumerate(veld[:4]):
            # Alleen de dekking vervagen, de kleur blijft egaal: zo wordt de rand niet grauw.
            dekking = Image.new("L", klein, 0)
            cx, cy = plekken[i][0] * klein[0], plekken[i][1] * klein[1]
            r = klein[1] * 0.50
            ImageDraw.Draw(dekking).ellipse([cx - r * 1.5, cy - r, cx + r * 1.5, cy + r], fill=215)
            dekking = dekking.filter(ImageFilter.GaussianBlur(klein[1] * 0.20)).resize((B, H), Image.BICUBIC)
            vlak = Image.new("RGB", (B, H), tuple(int(v) for v in rgb(kleur).split(",")))
            kaart.paste(vlak, (0, 0), dekking)
    foto = kop_v.resize((H, H), Image.LANCZOS)
    masker = Image.new("L", (H, H), 255)
    md = ImageDraw.Draw(masker)
    start = int(H * 0.60)
    for x in range(start, H):
        md.line([(x, 0), (x, H)], fill=int(255 * (1 - (x - start) / (H - start)) ** 1.6))
    kaart.paste(foto, (0, 0), masker)
    d = ImageDraw.Draw(kaart)
    links, rechts = int(H * 0.99), B - 70 * S
    ruimte = rechts - links
    kopfont = font_pad(basis, t.get("kop_font_bestand", "playfair-600-latin.woff2"))
    tekst500, as500 = tekst_font_voor(basis, t, 500)
    tekst600, as600 = tekst_font_voor(basis, t, 600)
    dk = c.get("deelkaart", {})
    naam = dk.get("kop") or c["naam"]
    regel = dk.get("regel") or " ".join(c.get("bio", [])[:2])
    adres = re.sub(r"^https?://(www\.)?", "", c["adres"]).rstrip("/")

    gk = 84 * S
    fk = laad_font(kopfont, gk)
    while d.textlength(naam, font=fk) > ruimte and gk > 40 * S:
        gk -= 4 * S
        fk = laad_font(kopfont, gk)
    namen = [naam]
    if d.textlength(naam, font=fk) > ruimte:
        # Een lange naam gaat over twee regels, zo groot als past.
        gk = 64 * S
        while True:
            fk = laad_font(kopfont, gk)
            namen = breek(d, naam, fk, ruimte)
            if (len(namen) <= 2 and all(d.textlength(n, font=fk) <= ruimte for n in namen)) or gk <= 32 * S:
                break
            gk -= 4 * S
    heel = [" ".join(namen), " ".join(regel.split()), adres]
    if len(namen) > 2:
        namen = [namen[0], " ".join(namen[1:])]
    namen = [pas_in(d, n, fk, ruimte) for n in namen]
    gt = 33 * S
    while True:
        ft = laad_font(tekst500, gt, as500)
        regels = breek(d, regel, ft, ruimte)
        if len(regels) <= 4 or gt <= 24 * S:
            break
        gt -= 2 * S
    if len(regels) > 5:
        regels = regels[:4] + [" ".join(regels[4:])]
    regels = [pas_in(d, r, ft, ruimte) for r in regels]
    ga = 27 * S
    fa = laad_font(tekst600, ga, as600)
    while d.textlength(adres, font=fa) + 56 * S > ruimte and ga > 18 * S:
        ga -= S
        fa = laad_font(tekst600, ga, as600)
    adres = pas_in(d, adres, fa, ruimte - 56 * S)
    for wat, hele, getoond in zip(("de naam", "de tekst", "het adres"), heel,
                                  (" ".join(namen), " ".join(regels), adres)):
        if hele != getoond:
            print(f"LET OP: {wat} past niet helemaal op de deelkaart en is ingekort."
                  + ("" if wat == "het adres" else " Zet een kortere tekst in 'deelkaart' ('kop' of 'regel')."))
    pil_h = 62 * S
    pil_b = int(d.textlength(adres, font=fa)) + 56 * S
    hoogte = len(namen) * int(gk * 1.15) + 22 * S + len(regels) * int(gt * 1.42) + 44 * S + pil_h
    y = (H - hoogte) // 2
    for n in namen:
        d.text((links, y), n, font=fk, fill=inkt)
        y += int(gk * 1.15)
    y += 22 * S
    for r in regels:
        d.text((links, y), r, font=ft, fill=inkt)
        y += int(gt * 1.42)
    y += 44 * S
    # Glazen pil met het adres, in dezelfde taal als de knoppen op de pagina.
    laag = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(laag)
    ld.rounded_rectangle([links, y + 6 * S, links + pil_b, y + pil_h + 6 * S], radius=pil_h // 2, fill=(40, 30, 20, 26))
    laag = laag.filter(ImageFilter.GaussianBlur(9 * S))
    ld = ImageDraw.Draw(laag)
    ld.rounded_rectangle([links, y, links + pil_b, y + pil_h], radius=pil_h // 2,
                         fill=(255, 255, 255, 34) if licht_op_donker else (255, 255, 255, 190),
                         outline=(255, 255, 255, 120) if licht_op_donker else (255, 255, 255, 255), width=2 * S)
    kaart = Image.alpha_composite(kaart.convert("RGBA"), laag).convert("RGB")
    d = ImageDraw.Draw(kaart)
    d.text((links + 28 * S, y + pil_h // 2), adres, font=fa, fill=inkt, anchor="lm")
    kaart = kaart.resize((1200, 630), Image.LANCZOS)
    kaart.save(doel, "JPEG", quality=86, optimize=True, progressive=True)


MERK = ".linkpagina-uitvoer"  # lijst van wat dit script zelf in de uitvoermap zette
MERK_KOP = "# Gemaakt door bouw.py. Laat dit bestand staan: zo weet het script welke map van hem is."
STANDAARD_KLEUR = {"achtergrond": "#F5F1E9", "tekst": "#2A4A2E", "accent": "#BF8C2E"}
PILLOW_UITLEG = """Pillow ontbreekt of is te oud (nodig: 10.1 of nieuwer). Dat is het pakket waarmee het script foto's bewerkt.
Zet het in een eigen omgeving in de projectmap (niet in de skillmap):
  python3 -m venv <projectmap>/.venv
  <projectmap>/.venv/bin/python -m pip install "pillow>=10.1"
en start het script daarna met <projectmap>/.venv/bin/python (op Windows: .venv\\Scripts\\python)."""


def lees_config(pad):
    if not pad.is_file():
        sys.exit(f"Ik vind geen links.json op {pad}. Geef de projectmap mee, of maak er een met --nieuw.")
    try:
        c = json.loads(pad.read_text(encoding="utf-8-sig"))
    except OSError as fout:
        sys.exit(f"Ik kan {pad} niet lezen ({fout.strerror or type(fout).__name__}).")
    except UnicodeDecodeError:
        sys.exit("links.json is niet als UTF-8 opgeslagen. Sla het bestand opnieuw op als UTF-8.")
    except json.JSONDecodeError as fout:
        sys.exit(f"links.json klopt niet op regel {fout.lineno}: vaak een komma of aanhalingsteken te veel of te weinig.")
    if not isinstance(c, dict):
        sys.exit("links.json moet met { beginnen en met } eindigen.")
    return c


def adres_delen(c):
    """Geeft (host, lijst met mappen) uit het adres. Stopt bij een adres dat niet kan kloppen."""
    adres = c.get("adres")
    if not isinstance(adres, str) or not adres.strip():
        sys.exit("links.json mist het veld 'adres'.")
    adres = adres.strip()
    try:
        u = urlparse(adres)
        host, _ = u.hostname, u.port
    except ValueError:
        host = None
    if not host or u.scheme not in ("https", "http") or "." not in host or u.username is not None:
        sys.exit(f"Het adres '{adres}' klopt niet. Schrijf het hele adres, met https:// ervoor, "
                 "bijvoorbeeld https://jouwpraktijk.nl/links/")
    if u.query or u.fragment or u.params:
        sys.exit(f"Het adres '{adres}' mag geen ? of # of ; bevatten. Bijvoorbeeld: https://jouwpraktijk.nl/links/")
    delen = [d for d in u.path.split("/") if d]
    for d in delen:
        if d == "~":
            sys.exit("Een map die alleen ~ heet kan niet in het adres. Bijvoorbeeld: https://jouwpraktijk.nl/links/")
        if not re.fullmatch(r"[A-Za-z0-9_~-][A-Za-z0-9._~-]*", d):
            sys.exit(f"De map '{d}' in het adres kan niet. Gebruik letters, cijfers en streepjes, zonder spaties of '..'.")
    if delen and re.search(r"\.(html?|php)$", delen[-1], re.I):
        sys.exit(f"Het adres moet op een map eindigen, niet op een bestand ('{delen[-1]}'). Bijvoorbeeld: https://jouwpraktijk.nl/links/")
    return host.lower(), delen


def is_hoofddomein(host):
    """jouwpraktijk.nl en www.jouwpraktijk.nl zijn een hoofddomein, links.jouwpraktijk.nl niet."""
    delen = host.split(".")
    if delen[0] == "www":
        return True
    dubbel = len(delen[-1]) == 2 and len(delen) > 2 and delen[-2] in {
        "co", "com", "org", "net", "gov", "gob", "edu", "ac", "nom", "me", "ltd"}
    return len(delen) <= (3 if dubbel else 2)


def uitvoermap(basis, c):
    if c.get("uitvoer"):
        if not isinstance(c["uitvoer"], str) or leeg(c["uitvoer"]) or "\0" in c["uitvoer"]:
            sys.exit("Het veld 'uitvoer' moet een pad als tekst zijn, bijvoorbeeld \"../site/links\".")
        return (basis / pad_uit(c["uitvoer"].strip(), "'uitvoer'")).resolve()
    delen = adres_delen(c)[1]
    return (basis / "site" / (delen[-1] if delen else "links")).resolve()


def bestanden_in(map_):
    return {f.relative_to(map_).as_posix() for f in map_.rglob("*")
            if (f.is_file() or f.is_symlink()) and f.name != ".DS_Store"}


def controleer_uitvoer(basis, uit):
    """Vervangt alleen een map die dit script zelf maakte. Bij twijfel stoppen en niets wissen."""
    thuis = Path(os.path.expanduser("~")).resolve()
    for map_ in (basis, *basis.parents, thuis, *thuis.parents):
        if uit == map_ or (uit.exists() and map_.exists() and uit.samefile(map_)):
            sys.exit(f"STOP, er is niets gewijzigd. De uitvoermap {uit} is je projectmap, je thuismap of een map daarboven. "
                     "Kies in 'uitvoer' een eigen map voor de linkpagina, bijvoorbeeld \"../site/links\".")
    if SKILL_MAP == uit or uit in SKILL_MAP.parents:
        sys.exit(f"STOP, er is niets gewijzigd. De uitvoermap {uit} is de skillmap of bevat hem. Kies een map in je eigen project.")
    if not uit.exists():
        return
    if not uit.is_dir():
        sys.exit(f"STOP, er is niets gewijzigd. {uit} is een bestand en geen map.")
    er_staat = bestanden_in(uit)
    mappen = {m.relative_to(uit).as_posix() for m in uit.rglob("*") if m.is_dir() and not m.is_symlink()}
    if not er_staat and not mappen:
        return
    if (uit / MERK).is_file():
        regels = (uit / MERK).read_text(encoding="utf-8", errors="replace").splitlines()
        eigen = {r for r in regels if r and not r.startswith("#")} | {MERK}
        vreemd = er_staat - eigen
    else:
        # Een pagina van versie 1.3.0 of ouder heeft nog geen merkbestand. Die herkennen we aan de inhoud.
        try:
            pagina = (uit / "index.html").read_text(encoding="utf-8", errors="replace")
        except OSError:
            pagina = ""
        oud = '<main class="kaart">' in pagina and "img/deel.jpg?v=" in pagina
        vorm = re.compile(r"index\.html|img/(header\.webp|deel\.jpg|achtergrond\.webp|logo\.[a-z0-9]+|\d+-[a-z0-9-]+\.webp)"
                          r"|fonts/[^/]+\.(woff2?|ttf|otf)", re.I)
        vreemd = {f for f in er_staat if not oud or not vorm.fullmatch(f)}
    vreemd |= {m for m in mappen if m not in ("img", "fonts")}
    if vreemd:
        namen = ", ".join(sorted(vreemd)[:5]) + (" en meer" if len(vreemd) > 5 else "")
        sys.exit(f"STOP, er is niets gewijzigd. In {uit} staan bestanden die niet van de linkpagina zijn: {namen}.\n"
                 "Kies in 'uitvoer' een andere, lege map, of haal die bestanden daar eerst zelf weg.")


def kleur(waarde, veld):
    k = waarde.strip().lstrip("#") if isinstance(waarde, str) else ""
    if re.fullmatch(r"[0-9a-fA-F]{3}", k):
        k = "".join(t * 2 for t in k)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", k):
        sys.exit(f"De kleur in '{veld}' klopt niet: {waarde!r}. Schrijf een kleurcode als #2A4A2E of #222.")
    return "#" + k


def controleer_link(url, waar):
    if not isinstance(url, str) or not url.strip():
        sys.exit(f"{waar} heeft geen 'url'.")
    url = url.strip()
    soort = re.match(r"([A-Za-z][A-Za-z0-9+-]*):", url)
    if soort and soort.group(1).lower() in ("javascript", "data", "vbscript", "file"):
        sys.exit(f"{waar}: een adres dat met {soort.group(1)}: begint kan niet.")
    if not soort and not url.startswith(("/", "#")):
        sys.exit(f"{waar}: het adres '{url}' mist https:// ervoor.")
    return url


GETAL = r"(?:\d{1,4}(?:\.\d{1,4})?|\.\d{1,4})"
MAAT = GETAL + r"(?:px|em|rem|%)"
STIJL = {  # wat er in het stijlblok van de pagina mag komen; al het andere zou de opmaak kunnen breken
    "knop_hoek": (rf"0|{MAAT}(?: (?:0|{MAAT})){{0,3}}", "een maat zijn, bijvoorbeeld 16px of 999px"),
    "kop_spatie": (rf"normal|0|-?{MAAT}", "een maat zijn, bijvoorbeeld -.005em of 1px"),
    "kop_gewicht": (r"[1-9]\d{0,2}|1000", "een getal van 1 tot 1000 zijn, bijvoorbeeld 600"),
    "knop_gewicht": (r"[1-9]\d{0,2}|1000", "een getal van 1 tot 1000 zijn, bijvoorbeeld 500"),
    "kop_font": (r"[^\W_][\w .,&'+-]*", "de naam van een lettertype zijn, bijvoorbeeld Playfair Display"),
    "tekst_font": (r"[^\W_][\w .,&'+-]*", "de naam van een lettertype zijn, bijvoorbeeld Inter"),
}


def leeg(waarde):
    return waarde is None or (isinstance(waarde, str) and not waarde.strip())


def ja_nee(blok, veld, waar):
    """true of false. Het woord "false" tussen aanhalingstekens zou anders als ja tellen."""
    if leeg(blok.get(veld)):
        blok.pop(veld, None)
    elif not isinstance(blok[veld], bool):
        sys.exit(f"{waar} moet true of false zijn, zonder aanhalingstekens.")


def controleer(basis, c):
    """Kijkt alles na voordat er iets gemaakt wordt, en maakt kleine vormverschillen gelijk."""
    for veld in ("adres", "naam", "headerfoto", "links"):
        if not c.get(veld) or leeg(c[veld]):
            sys.exit(f"links.json mist het veld '{veld}'.")
    adres_delen(c)
    c["adres"] = c["adres"].strip()
    for veld in ("naam", "headerfoto", "headerfoto_alt", "headerfoto_focus", "paginatitel", "omschrijving",
                 "taal", "favicon", "logo", "voetregel", "socials_plek"):
        if leeg(c.get(veld)):  # leeg telt als niet ingevuld
            c.pop(veld, None)
        elif not isinstance(c[veld], str):
            sys.exit(f"Het veld '{veld}' moet tekst zijn, tussen aanhalingstekens.")
    if "taal" in c:
        # en-US of EN wordt en. Een andere taal weigeren we: dan zou de deelknop Nederlands zijn.
        taal = re.split(r"[-_]", c["taal"].strip().lower())[0]
        if taal not in TEKSTEN:
            sys.exit(f"De taal {c['taal']!r} kent het script niet. Kies uit: {', '.join(TEKSTEN)}.")
        c["taal"] = taal
    if "headerfoto_focus" in c:
        m = re.fullmatch(r"(\d{1,3}(?:\.\d{1,4})?)%?\s+(\d{1,3}(?:\.\d{1,4})?)%?", c["headerfoto_focus"].strip(), re.A)
        if not m or max(float(m[1]), float(m[2])) > 100:
            sys.exit(f"Het veld 'headerfoto_focus' klopt niet: {c['headerfoto_focus']!r}. "
                     "Schrijf twee percentages van 0 tot 100, bijvoorbeeld \"50% 30%\".")
        c["headerfoto_focus"] = f"{m[1]}% {m[2]}%"
    if c.get("socials_plek", "onder") not in ("onder", "boven"):
        sys.exit("Het veld 'socials_plek' moet \"onder\" of \"boven\" zijn.")
    for veld in ("vindbaar_in_google", "deelknop"):
        ja_nee(c, veld, f"Het veld '{veld}'")
    bio = c.get("bio") or []
    if isinstance(bio, str):
        bio = [bio]
    if not isinstance(bio, list) or not all(isinstance(r, str) for r in bio):
        sys.exit("Het veld 'bio' moet een zin zijn, of een lijst met zinnen: [\"regel 1\", \"regel 2\"].")
    c["bio"] = bio
    for veld in ("thema", "deelkaart"):
        if not isinstance(c.get(veld) or {}, dict):
            sys.exit(f"Het veld '{veld}' moet een blok met {{ }} zijn.")
        c[veld] = {k: v for k, v in (c.get(veld) or {}).items() if not leeg(v)}
    for veld in ("kop", "regel"):
        if not isinstance(c["deelkaart"].get(veld, ""), str):
            sys.exit(f"Het veld 'deelkaart.{veld}' moet tekst zijn.")
    t = c["thema"]
    for veld, standaard in STANDAARD_KLEUR.items():
        t[veld] = kleur(t.get(veld) or standaard, f"thema.{veld}")
    veld = t.get("kleurveld") or []
    if not isinstance(veld, list):
        sys.exit("Het veld 'thema.kleurveld' moet een lijst met kleuren zijn.")
    t["kleurveld"] = [kleur(k, "thema.kleurveld") for k in veld]
    try:
        over = math.nan if isinstance(t.get("naam_over_foto"), bool) else float(t.get("naam_over_foto", 27))
    except (TypeError, ValueError, OverflowError):
        over = math.nan
    if not 0 <= over <= 100:  # nan valt hier ook buiten
        sys.exit("Het veld 'thema.naam_over_foto' moet een getal van 0 tot 100 zijn, bijvoorbeeld 27.")
    t["naam_over_foto"] = over
    if t.get("uitgelicht", "glas") not in ("glas", "vol"):
        sys.exit("Het veld 'thema.uitgelicht' moet \"glas\" of \"vol\" zijn.")
    for sleutel, (vorm, uitleg) in STIJL.items():
        if sleutel not in t:
            continue
        waarde = "" if isinstance(t[sleutel], bool) else str(t[sleutel]).strip()
        if sleutel == "knop_hoek" and re.fullmatch(GETAL, waarde, re.A) and float(waarde):
            waarde += "px"  # 16 zonder eenheid is geen geldige maat
        if not re.fullmatch(vorm, waarde, re.A if sleutel in ("knop_hoek", "kop_spatie", "kop_gewicht", "knop_gewicht") else 0):
            sys.exit(f"Het veld 'thema.{sleutel}' klopt niet: {t[sleutel]!r}. Het moet {uitleg}.")
        t[sleutel] = waarde
    try:
        fonts = tekst_bestanden(t)
        if isinstance(t.get("tekst_font_bestand"), dict) and not all(1 <= g <= 1000 for g in fonts):
            raise ValueError
        fonts = list(fonts.values())
    except (TypeError, ValueError):
        sys.exit("Het veld 'thema.tekst_font_bestand' klopt niet. Geef een bestandsnaam, of per gewicht een bestand: "
                 '{"500": "naam-500.ttf", "600": "naam-600.ttf"}.')
    if not fonts:
        sys.exit("Het veld 'thema.tekst_font_bestand' is leeg.")
    for naam in [*fonts, t.get("kop_font_bestand", KOPFONT)]:
        if not isinstance(naam, str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", naam):
            sys.exit(f"De naam van het fontbestand {naam!r} kan niet. Gebruik letters, cijfers en streepjes, zonder spaties.")
        if Path(naam).suffix.lower() not in FORMAAT:
            sys.exit(f"Font {naam}: gebruik woff2, woff, ttf of otf.")
        controleer_font(font_pad(basis, naam))
    beelden = [(c, "headerfoto", "Headerfoto")]
    if not isinstance(c["links"], list):
        sys.exit("Het veld 'links' moet een lijst zijn, tussen [ en ].")
    for i, link in enumerate(c["links"], 1):
        if not isinstance(link, dict):
            sys.exit(f"Link {i} klopt niet: elke link is een blok met {{ }}.")
        if not isinstance(link.get("titel"), str) or not link["titel"].strip():
            sys.exit(f"Link {i} heeft geen 'titel'.")
        if link.get("soort") == "kop":
            continue
        if leeg(link.get("ondertitel")):
            link.pop("ondertitel", None)
        elif not isinstance(link["ondertitel"], str):
            sys.exit(f"De 'ondertitel' van link {i} moet tekst zijn, tussen aanhalingstekens.")
        for veld in ("uitgelicht", "nieuw_tabblad"):
            ja_nee(link, veld, f"'{veld}' bij link {i}")
        link["url"] = controleer_link(link.get("url"), f"Link {i} ({link['titel']})")
        if link.get("beeld"):
            beelden.append((link, "beeld", f"Plaatje van link {i} ({link['titel']})"))
    if not isinstance(c.get("socials") or [], list):
        sys.exit("Het veld 'socials' moet een lijst zijn, tussen [ en ].")
    c["socials"] = c.get("socials") or []
    for i, s in enumerate(c["socials"], 1):
        if not isinstance(s, dict) or not isinstance(s.get("soort"), str):
            sys.exit(f"Social {i} mist het veld 'soort'. Kies uit: {', '.join(sorted(ICONEN))}")
        if s["soort"] not in ICONEN:
            sys.exit(f"Onbekende social '{s['soort']}'. Kies uit: {', '.join(sorted(ICONEN))}")
        s["url"] = controleer_link(s.get("url"), f"Social {i} ({s['soort']})")
        if leeg(s.get("label")):
            s.pop("label", None)
        elif not isinstance(s["label"], str):
            sys.exit(f"Het 'label' van social {i} moet tekst zijn, tussen aanhalingstekens.")
    if c.get("logo"):
        if Path(c["logo"]).suffix.lower() not in (".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"):
            sys.exit(f"Logo {c['logo']}: gebruik svg, png, jpg, webp of gif.")
        beelden.append((c, "logo", "Logo"))
    for blok, veld, wat in beelden:
        pad = blok[veld]
        vol = basis / pad_uit(str(pad), f"'{veld}'")
        if not isinstance(pad, str) or not vol.is_file():
            sys.exit(f"{wat} niet gevonden: {vol}")
        blok[veld] = str(vol)


def bouw(config_pad):
    """Bouwt in een tijdelijke map en zet die pas op zijn plek als alles gelukt is."""
    if not PILLOW:
        sys.exit(PILLOW_UITLEG)
    c = lees_config(config_pad)
    basis = config_pad.parent
    controleer(basis, c)
    uit = uitvoermap(basis, c)
    controleer_uitvoer(basis, uit)
    if SKILL_MAP == basis or SKILL_MAP in basis.parents:
        print("LET OP: je project staat in de skillmap. Verplaats het: bij een nieuwe versie van de skill kan het verdwijnen.")
    werk = None
    try:
        uit.parent.mkdir(parents=True, exist_ok=True)
        werk = Path(tempfile.mkdtemp(prefix=".linkpagina-bouw-", dir=uit.parent))
        vers = werk / "nieuw"
        aantal_socials = maak_pagina(basis, c, vers)
        merk = [MERK_KOP, *sorted(bestanden_in(vers))]
        (vers / MERK).write_bytes(("\n".join(merk) + "\n").encode("utf-8"))
        oud = werk / "oud"
        if uit.exists():
            uit.rename(oud)
        try:
            vers.rename(uit)
        except OSError:
            if oud.exists():
                oud.rename(uit)
            raise
    except OSError as fout:
        sys.exit(f"Het wegschrijven lukte niet ({fout.strerror or type(fout).__name__}). Stond er al een pagina, dan staat die er nog. "
                 f"Kijk of je in de map {uit.parent} mag schrijven. Staat er een bestand uit de uitvoermap open, sluit dat dan en probeer het opnieuw.")
    finally:
        if werk:
            shutil.rmtree(werk, ignore_errors=True)
    grootte = sum(f.stat().st_size for f in uit.rglob("*") if f.is_file())
    print(f"Klaar: {uit}  ({len(c['links'])} links, {aantal_socials} socials, {grootte // 1024} kB totaal)")
    print(f"Deelkaart voor WhatsApp: {uit / 'img' / 'deel.jpg'}")


def maak_pagina(basis, c, uit):
    t = c["thema"]
    (uit / "img").mkdir(parents=True)
    (uit / "fonts").mkdir()

    # Headerfoto: scherp voor boven, sterk vervaagd als achtergrond onder het glas.
    kop = open_beeld(basis / c["headerfoto"])
    kop_v = vierkant(kop, focus_punt(c.get("headerfoto_focus")))
    kop_v.resize((900, 900), Image.LANCZOS).save(uit / "img" / "header.webp", "WEBP", quality=84)
    maak_deelkaart(c, t, kop_v, basis, uit / "img" / "deel.jpg")
    vaag = kop_v.resize((96, 96), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9))
    vaag.save(uit / "img" / "achtergrond.webp", "WEBP", quality=70)
    # Gemiddelde kleur van de onderrand: daar loopt de foto in over.
    rand = kop_v.resize((8, 8), Image.LANCZOS).crop((0, 6, 8, 8)).resize((1, 1), Image.BOX).getpixel((0, 0))
    # Mengen met de achtergrondkleur: lichter, zodat de tekst eronder goed leesbaar blijft.
    doel = [int(v) for v in rgb(t.get("achtergrond", "#F5F1E9")).split(",")]
    donker_thema = helderheid(t.get("achtergrond", "#F5F1E9")) < 0.18
    menging = 0.78 if donker_thema else 0.45
    rand = tuple(round(r + (d - r) * menging) for r, d in zip(rand, doel))
    veld = t.get("kleurveld") or []
    if veld:
        rand = tuple(doel)
    rand_hex = "#%02x%02x%02x" % rand
    donker = helderheid(rand_hex) < 0.18
    # Leesbaarheid: tekst op de achtergrond onder de foto moet minstens 4,5 halen.
    verhouding = contrast(t.get("tekst", "#2A4A2E"), rand_hex)
    if verhouding < 4.5:
        print(f"LET OP: contrast van de tekst op de achtergrond is {verhouding:.1f} (minimaal 4,5). "
              "Kies een donkerdere of lichtere tekstkleur in thema.tekst.")

    # Links
    regels = []
    for i, link in enumerate(c["links"], 1):
        if link.get("soort") == "kop":
            regels.append(f'<li class="tussenkop"><h2>{e(link["titel"])}</h2></li>')
            continue
        beeld = ""
        if link.get("beeld"):
            naam = f"{i:02d}-{slug(link['titel'])}.webp"
            vierkant(open_beeld(basis / link["beeld"])).resize((168, 168), Image.LANCZOS).save(
                uit / "img" / naam, "WEBP", quality=82)
            beeld = f'<img src="img/{naam}" alt="" width="48" height="48" decoding="async">'
        klasse = "knop uitgelicht" if link.get("uitgelicht") else "knop"
        klasse += "" if beeld else " zonder-beeld"
        nieuw = ' target="_blank" rel="noopener"' if link.get("nieuw_tabblad") else ""
        sub = f'<span class="sub">{e(link["ondertitel"])}</span>' if link.get("ondertitel") else ""
        regels.append(
            f'<li><a class="{klasse}" href="{e(link["url"])}"{nieuw}>{beeld}'
            f'<span class="tekst"><span class="titel">{e(link["titel"])}</span>{sub}</span></a></li>')

    # Socials
    soc = []
    for s in c.get("socials", []):
        label = s.get("label") or s["soort"].capitalize()
        soc.append(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener me" aria-label="{e(label)}" '
                   f'title="{e(label)}">{icoon(ICONEN[s["soort"]])}</a></li>')
    soc_html = f'<ul class="socials">{"".join(soc)}</ul>' if soc else ""
    boven = c.get("socials_plek", "onder") == "boven"

    kopbestand = t.get("kop_font_bestand", "playfair-600-latin.woff2")
    kopfont_naam = t.get("kop_font", "Playfair Display")
    tekstfont_naam = t.get("tekst_font", "Inter")
    faces, preloads = [], []

    def face(familie, gewicht, naam):
        bron = font_pad(basis, naam)
        shutil.copy(bron, uit / "fonts" / naam)
        if bron.parent == SKILL_FONTS:  # de licentie van deze fonts hoort er altijd bij
            shutil.copy(SKILL_FONTS / "OFL.txt", uit / "fonts" / "OFL.txt")
        soort = FORMAAT[Path(naam).suffix.lower()]
        faces.append(f'@font-face{{font-family:"{familie}";font-style:normal;font-weight:{gewicht};'
                     f'font-display:swap;src:url(fonts/{naam}) format("{soort[0]}")}}')
        preloads.append(f'<link rel="preload" href="fonts/{naam}" as="font" type="{soort[1]}" crossorigin>')

    for gewicht, naam in sorted(tekst_bestanden(t).items()):
        face(tekstfont_naam, "400 600" if gewicht == 0 else gewicht, naam)
    face(kopfont_naam, t.get("kop_gewicht", 600), kopbestand)

    veld_css = buiten_css = ""
    if veld:
        plek = ["70% 38% at 0% 22%", "70% 36% at 100% 34%", "80% 34% at 12% 100%", "70% 34% at 100% 92%"]
        lagen = ",".join(f"radial-gradient({plek[i]},{k} 0,transparent 72%)" for i, k in enumerate(veld[:4]))
        veld_css = f'.kaart::before{{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background:{lagen}}}.kaart::after{{display:none}}'
        buiten_css = f".achtergrond{{background:{lagen},var(--bg);filter:none;opacity:.75}}"
    vol_css = ""
    if t.get("uitgelicht") == "vol":
        pijl = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
                "stroke='%231C1405' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E"
                "%3Cpath d='M5 12h14M13 6l6 6-6 6'/%3E%3C/svg%3E\")")
        vol_css = (".knop.uitgelicht{background:var(--inkt);color:var(--bg);-webkit-backdrop-filter:none;backdrop-filter:none;"
                   "box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 14px 30px -12px rgba(var(--inkt-rgb),.55)}"
                   ".knop.uitgelicht::after{content:\"\";position:absolute;right:12px;top:50%;width:34px;height:34px;margin-top:-17px;"
                   f"border-radius:50%;background:var(--accent) {pijl} center/18px no-repeat}}"
                   "@media (hover:hover){.knop.uitgelicht:hover{background:var(--inkt);box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 18px 34px -12px rgba(var(--inkt-rgb),.6)}}")
    logo_html = ""
    if c.get("logo"):
        bron = basis / c["logo"]
        bewaar_logo(bron, uit / "img" / ("logo" + bron.suffix.lower()))
        logo_html = f'<img class="logo" src="img/logo{bron.suffix.lower()}" alt="" width="44" height="44">'

    deel = ""
    script = ""
    tk = TEKSTEN.get(c.get("taal", "nl"), TEKSTEN["nl"])
    deel_label = e(tk["deel"])
    if c.get("deelknop", True):
        deel = (f'<button class="rond deel" type="button" aria-label="{deel_label}">{icoon(DEEL_ICOON)}</button>'
                '<p class="melding" role="status" aria-live="polite"></p>')
        script = """<script>
(function(){
  var knop=document.querySelector('.deel'),melding=document.querySelector('.melding');
  if(!knop)return;
  function toon(t){melding.textContent=t;melding.classList.add('zichtbaar');setTimeout(function(){melding.classList.remove('zichtbaar')},2200)}
  knop.addEventListener('click',function(){
    var adres=location.origin+location.pathname;
    if(navigator.share){navigator.share({title:document.title,url:adres}).catch(function(){});return}
    if(navigator.clipboard){navigator.clipboard.writeText(adres).then(function(){toon(GEKOPIEERD)},function(){toon(adres)})}
    else{toon(adres)}
  });
})();
</script>""".replace("GEKOPIEERD", json.dumps(tk["gekopieerd"], ensure_ascii=False))

    bio = " ".join(e(r) for r in c.get("bio", []))
    voet = f'<p class="voet">{e(c["voetregel"])}</p>' if c.get("voetregel") else ""
    robots = "index,follow" if c.get("vindbaar_in_google") else "noindex,follow"
    favicon = f'<link rel="icon" href="{e(c["favicon"])}">' if c.get("favicon") else ""
    adres = c["adres"].rstrip("/") + "/"
    waarden = {
        "TAAL": e(c.get("taal", "nl")), "TITEL": e(c.get("paginatitel", c["naam"])),
        "OMSCHRIJVING": e(c.get("omschrijving", "")), "ROBOTS": robots, "ADRES": e(adres),
        "LOCALE": {"nl": "nl_NL", "en": "en_GB", "es": "es_ES", "de": "de_DE", "fr": "fr_FR"}.get(c.get("taal", "nl"), "nl_NL"),
        "VERSIE": hashlib.md5((uit / "img" / "deel.jpg").read_bytes()).hexdigest()[:8],
        "FAVICON": favicon, "NAAM": e(c["naam"]), "BIO": bio,
        "ALT": e(c.get("headerfoto_alt", c["naam"])), "FOCUS": e(c.get("headerfoto_focus", "50% 50%")),
        "LINKS": "\n".join(regels), "SOC_BOVEN": soc_html if boven else "",
        "SOC_ONDER": "" if boven else soc_html, "DEEL": deel, "SCRIPT": script, "VOET": voet,
        "BG": t.get("achtergrond", "#F5F1E9"), "BG_RGB": rgb(t.get("achtergrond", "#F5F1E9")),
        "INKT": t.get("tekst", "#2A4A2E"), "INKT_RGB": rgb(t.get("tekst", "#2A4A2E")),
        "ACCENT": t.get("accent", "#BF8C2E"), "HOEK": t.get("knop_hoek", "16px"),
        "RAND_RGB": ",".join(str(v) for v in rand),
        "KOPFONT": t.get("kop_font", "Playfair Display"), "TEKSTFONT": t.get("tekst_font", "Inter"),
        "FONTFACES": "\n".join(faces), "PRELOADS": "\n".join(preloads),
        "EXTRA_CSS": veld_css + buiten_css + vol_css, "LOGO": logo_html,
        "OVERLAP": str(t["naam_over_foto"]), "OVERLAP_PX": str(round(t["naam_over_foto"] * 5.56)),
        "KOPSPATIE": t.get("kop_spatie", "-.005em"), "KNOPGEWICHT": str(t.get("knop_gewicht", 500)),
        "KOPGEWICHT": str(t.get("kop_gewicht", 600)),
        "GLAS_A": ".14" if donker else ".46", "GLAS_B": ".06" if donker else ".20",
        "GLAS_RAND": ".22" if donker else ".55", "GLAS_GLANS": ".30" if donker else ".85",
        "GLAS_UA": ".26" if donker else ".80", "GLAS_UB": ".15" if donker else ".52",
        "GLAS_HA": ".22" if donker else ".66", "GLAS_HB": ".12" if donker else ".36",
    }
    # In een keer invullen: staat er in je eigen tekst iets als [[LINKS]], dan blijft dat gewone tekst.
    pagina = re.sub(r"\[\[([A-Z_]+)\]\]", lambda m: waarden[m[1]], SJABLOON)
    (uit / "index.html").write_text(pagina, encoding="utf-8")
    return len(soc)


VOORBEELD = {
    "adres": "https://jouwpraktijk.nl/links/",
    "taal": "nl",
    "naam": "Je naam of praktijknaam",
    "bio": ["Wat je doet en voor wie, in een zin.", "Online en in Utrecht"],
    "paginatitel": "Je naam | Alle links",
    "omschrijving": "Een zin die mensen zien als ze je link delen.",
    "headerfoto": "bron/header.jpg",
    "headerfoto_alt": "Je naam, wat je doet",
    "headerfoto_focus": "50% 30%",
    "favicon": "",
    "vindbaar_in_google": False,
    "deelknop": True,
    "socials_plek": "onder",
    "thema": {"achtergrond": "#F5F1E9", "tekst": "#2A4A2E", "accent": "#BF8C2E", "knop_hoek": "16px"},
    "links": [
        {"titel": "Plan een kennismaking", "url": "https://jouwpraktijk.nl/kennismaking/?utm_source=instagram&utm_medium=bio&utm_campaign=links", "beeld": "bron/kennismaking.jpg", "uitgelicht": True},
        {"titel": "Lees mijn blog", "url": "https://jouwpraktijk.nl/blog/?utm_source=instagram&utm_medium=bio&utm_campaign=links", "beeld": "bron/blog.jpg"},
        {"titel": "Website", "url": "https://jouwpraktijk.nl/?utm_source=instagram&utm_medium=bio&utm_campaign=links"},
    ],
    "socials": [{"soort": "instagram", "url": "https://instagram.com/jouwnaam", "label": "Instagram"}],
    "voetregel": "",
}


def nieuw(map_):
    if SKILL_MAP == map_ or SKILL_MAP in map_.parents:
        sys.exit("Zet je project niet in de skillmap: bij een nieuwe versie van de skill kan het verdwijnen. Kies een eigen map.")
    doel = map_ / "links.json"
    if doel.exists():
        sys.exit(f"{doel} bestaat al, ik overschrijf niets.")
    try:
        (map_ / "bron").mkdir(parents=True, exist_ok=True)
        doel.write_text(json.dumps(VOORBEELD, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except OSError as fout:
        sys.exit(f"Ik kan het project niet maken in {map_} ({fout.strerror or type(fout).__name__}). "
                 "Kies een map waarin je mag schrijven.")
    print(f"Nieuwe linkpagina in {map_}. Zet de headerfoto en de plaatjes in bron/ en vul links.json in.")


SJABLOON = """<!doctype html>
<html lang="[[TAAL]]">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>[[TITEL]]</title>
<meta name="description" content="[[OMSCHRIJVING]]">
<meta name="robots" content="[[ROBOTS]]">
<link rel="canonical" href="[[ADRES]]">
<meta property="og:type" content="profile">
<meta property="og:title" content="[[TITEL]]">
<meta property="og:description" content="[[OMSCHRIJVING]]">
<meta property="og:url" content="[[ADRES]]">
<meta property="og:site_name" content="[[NAAM]]">
<meta property="og:locale" content="[[LOCALE]]">
<meta property="og:image" content="[[ADRES]]img/deel.jpg?v=[[VERSIE]]">
<meta property="og:image:secure_url" content="[[ADRES]]img/deel.jpg?v=[[VERSIE]]">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="[[ALT]]">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="[[ADRES]]img/deel.jpg?v=[[VERSIE]]">
<meta name="theme-color" content="[[BG]]">
[[FAVICON]]
[[PRELOADS]]
<link rel="preload" href="img/header.webp" as="image">
<style>
[[FONTFACES]]
:root{--bg:[[BG]];--bg-rgb:[[BG_RGB]];--inkt:[[INKT]];--inkt-rgb:[[INKT_RGB]];--accent:[[ACCENT]];--hoek:[[HOEK]];--rand-rgb:[[RAND_RGB]]}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;min-height:100dvh;background:var(--bg);color:var(--inkt);font-family:"[[TEKSTFONT]]",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:16px;line-height:1.5;-webkit-font-smoothing:antialiased}
/* Achtergrond: de headerfoto, sterk vervaagd, met een warme waas. Geeft het glas iets om te breken. */
.achtergrond{position:fixed;inset:-40px;z-index:-1;background:linear-gradient(rgba(var(--bg-rgb),.30),rgba(var(--bg-rgb),.62)),url(img/achtergrond.webp) center/cover no-repeat;filter:saturate(1.15)}
.kaart{position:relative;width:100%;max-width:580px;margin:0 auto;min-height:100vh;min-height:100dvh;overflow:hidden;background:rgb(var(--rand-rgb));display:flex;flex-direction:column}
.kaart::after{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background:linear-gradient(180deg,rgba(var(--bg-rgb),0) 0,rgba(var(--bg-rgb),0) 34%,rgba(var(--bg-rgb),.50) 100%)}
.foto{position:relative;z-index:1;aspect-ratio:1/1;width:100%;max-height:560px}
.foto img{display:block;width:100%;height:100%;object-fit:cover;object-position:[[FOCUS]];-webkit-mask-image:linear-gradient(#000 52%,transparent 97%);mask-image:linear-gradient(#000 52%,transparent 97%)}
.rond{position:absolute;z-index:3;top:calc(14px + env(safe-area-inset-top));right:14px;width:42px;height:42px;display:grid;place-items:center;border:0;border-radius:50%;cursor:pointer;color:#1c1c1c;background:rgba(255,255,255,.72);-webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);box-shadow:inset 0 0 0 1px rgba(255,255,255,.7),0 2px 10px rgba(0,0,0,.08);transition:transform .2s ease,background .2s ease}
.rond svg{width:20px;height:20px}
.rond:hover{background:rgba(255,255,255,.92)}
.rond:active{transform:scale(.94)}
.melding{position:absolute;z-index:3;top:calc(64px + env(safe-area-inset-top));right:14px;margin:0;padding:8px 14px;border-radius:999px;font-size:14px;font-weight:500;color:#fff;background:rgba(var(--inkt-rgb),.92);opacity:0;transform:translateY(-4px);pointer-events:none;transition:opacity .25s ease,transform .25s ease}
.melding.zichtbaar{opacity:1;transform:none}
.inhoud{position:relative;z-index:2;flex:1;display:flex;flex-direction:column;margin-top:-[[OVERLAP]]%;padding:0 14px calc(28px + env(safe-area-inset-bottom))}
.wie{text-align:center;padding:0 22px}
h1{margin:0;font-family:"[[KOPFONT]]",Georgia,serif;font-weight:[[KOPGEWICHT]];font-size:clamp(26px,7.4vw,32px);line-height:1.2;letter-spacing:[[KOPSPATIE]];text-wrap:balance}
.wie h1,.wie .bio{text-shadow:0 0 14px rgba(var(--rand-rgb),.95),0 0 30px rgba(var(--rand-rgb),.8)}
.logo{position:absolute;z-index:3;top:calc(14px + env(safe-area-inset-top));left:14px;width:42px;height:42px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.12)}
.bio{margin:6px auto 0;max-width:23em;font-weight:500;line-height:1.5;text-wrap:balance}
.links{list-style:none;margin:28px 0 0;padding:0;display:grid;gap:14px}
.knop{position:relative;display:flex;align-items:center;min-height:64px;padding:8px 54px 8px 64px;border-radius:var(--hoek);color:var(--inkt);text-decoration:none;text-align:center;font-weight:[[KNOPGEWICHT]];line-height:1.3;
 background:linear-gradient(180deg,rgba(255,255,255,[[GLAS_A]]),rgba(255,255,255,[[GLAS_B]]));
 -webkit-backdrop-filter:blur(20px) saturate(1.5) brightness(1.06);backdrop-filter:blur(20px) saturate(1.5) brightness(1.06);
 box-shadow:inset 0 0 0 1px rgba(255,255,255,[[GLAS_RAND]]),inset 0 1px 0 rgba(255,255,255,[[GLAS_GLANS]]),0 1px 2px rgba(40,30,20,.05),0 8px 24px -10px rgba(40,30,20,.22);
 transition:transform .22s ease,box-shadow .22s ease,background .22s ease}
.knop img{position:absolute;left:8px;top:50%;width:48px;height:48px;margin-top:-24px;border-radius:calc(var(--hoek) - 6px);object-fit:cover;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.knop .tekst{flex:1;min-width:0}
.knop .titel{display:block;text-wrap:balance;overflow-wrap:anywhere}
.knop .sub{display:block;margin-top:2px;font-size:13.5px;font-weight:400;opacity:.82}
.knop.zonder-beeld{padding:8px 22px}
.knop.uitgelicht{background:linear-gradient(180deg,rgba(255,255,255,[[GLAS_UA]]),rgba(255,255,255,[[GLAS_UB]]));font-weight:600;box-shadow:inset 0 0 0 1.5px var(--accent),inset 0 1px 0 rgba(255,255,255,.9),0 10px 28px -10px rgba(40,30,20,.30)}
@media (hover:hover){.knop:hover{transform:translateY(-2px);background:linear-gradient(180deg,rgba(255,255,255,[[GLAS_HA]]),rgba(255,255,255,[[GLAS_HB]]));box-shadow:inset 0 0 0 1px rgba(255,255,255,.7),inset 0 1px 0 rgba(255,255,255,.95),0 2px 4px rgba(40,30,20,.06),0 14px 30px -10px rgba(40,30,20,.28)}}
.knop:active{transform:scale(.985)}
a:focus-visible,button:focus-visible{outline:2.5px solid var(--inkt);outline-offset:3px}
.tussenkop h2{margin:10px 0 -2px;text-align:center;font-family:"[[KOPFONT]]",Georgia,serif;font-weight:600;font-size:19px}
.socials{list-style:none;margin:26px 0 0;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:6px}
.wie .socials{margin-top:14px}
.socials a{display:grid;place-items:center;width:48px;height:48px;border-radius:50%;color:var(--inkt);transition:background .2s ease,transform .2s ease}
.socials svg{width:28px;height:28px}
.socials a:hover{background:rgba(255,255,255,.45)}
.socials a:active{transform:scale(.94)}
.voet{margin:auto 0 0;padding-top:28px;text-align:center;font-size:13px;opacity:.75}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){.knop{background:rgba(255,255,255,.62)}}
@media (min-width:620px){
 body{padding:28px 0}
 .kaart{min-height:calc(100vh - 56px);border-radius:28px;box-shadow:0 30px 80px -30px rgba(40,30,20,.45),0 0 0 1px rgba(255,255,255,.35)}
 .inhoud{margin-top:-[[OVERLAP_PX]]px;padding-left:24px;padding-right:24px;padding-bottom:36px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
[[EXTRA_CSS]]
</style>
</head>
<body>
<div class="achtergrond" aria-hidden="true"></div>
<main class="kaart">
[[DEEL]]
[[LOGO]]
<div class="foto"><img src="img/header.webp" alt="[[ALT]]" width="900" height="900" fetchpriority="high"></div>
<div class="inhoud">
<header class="wie">
<h1>[[NAAM]]</h1>
<p class="bio">[[BIO]]</p>
[[SOC_BOVEN]]
</header>
<ul class="links">
[[LINKS]]
</ul>
[[SOC_ONDER]]
[[VOET]]
</div>
</main>
[[SCRIPT]]
</body>
</html>
"""

if __name__ == "__main__":
    for stroom in (sys.stdout, sys.stderr):
        try:
            stroom.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) == 3 and sys.argv[1] == "--nieuw":
        nieuw(pad_uit(sys.argv[2], "--nieuw").resolve())
    elif len(sys.argv) == 3 and sys.argv[1] == "--waarheen":
        project = pad_uit(sys.argv[2], "--waarheen").resolve()
        instellingen = lees_config(project / "links.json")
        gastheer, mappen = adres_delen(instellingen)
        print("hoofddomein" if is_hoofddomein(gastheer) else "subdomein")
        print("/".join(mappen) or ".")
        print(uitvoermap(project, instellingen))
    elif len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        pad = pad_uit(sys.argv[1], "de projectmap").resolve()
        bouw(pad / "links.json" if pad.is_dir() else pad)
    else:
        sys.exit(__doc__)
