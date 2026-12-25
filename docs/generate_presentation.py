#!/usr/bin/env python3
"""Genere la presentation PDF du projet « Gestion d'Ecole ».

Module : Programmation Orientee Objet — Realise par Rima Harrath.

Utilisation :
    .venv/bin/python docs/generate_presentation.py

Dependances : reportlab (pip install reportlab).
Polices : DejaVu Sans (Linux) pour les accents et les symboles.
"""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

# --------------------------------------------------------------------- #
#  Format et polices
# --------------------------------------------------------------------- #

W, H = 960, 540                     # 16:9, en points
RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "Presentation_POO_Gestion_Ecole_Rima_Harrath.pdf"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DJ", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DJB", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DJM", str(FONT_DIR / "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DJMB", str(FONT_DIR / "DejaVuSansMono-Bold.ttf")))
pdfmetrics.registerFontFamily(
    "DJ", normal="DJ", bold="DJB", italic="DJ", boldItalic="DJB"
)

# --------------------------------------------------------------------- #
#  Palette
# --------------------------------------------------------------------- #

NAVY = HexColor("#0E2237")
NAVY_SOFT = HexColor("#17334D")
INK = HexColor("#14293C")
MUTED = HexColor("#5C7183")
FAINT = HexColor("#8FA2B1")
PAPER = HexColor("#FFFFFF")
SOFT = HexColor("#F4F7FA")
BORDER = HexColor("#DFE6ED")
BLUE = HexColor("#2F6FED")
TEAL = HexColor("#0FA3A3")
AMBER = HexColor("#E8A33D")
GREEN = HexColor("#17A673")
RED = HexColor("#D64545")
PURPLE = HexColor("#7C5CFC")

CODE_BG = HexColor("#0F1B26")
CODE_BAR = HexColor("#16283A")
TERM_BG = HexColor("#101820")
TERM_BAR = HexColor("#1B2733")

C_DEFAULT = HexColor("#D6E2EC")
C_KW = HexColor("#7AA2F7")
C_STR = HexColor("#E0AF68")
C_COM = HexColor("#6F8899")
C_NUM = HexColor("#FF9E64")
C_FN = HexColor("#7DCFFF")
C_SELF = HexColor("#BB9AF7")

TOTAL_SLIDES = 19


# --------------------------------------------------------------------- #
#  Primitives de dessin (coordonnees depuis le haut de la page)
# --------------------------------------------------------------------- #

def bg(c, color=PAPER):
    c.setFillColor(color)
    c.rect(0, 0, W, H, stroke=0, fill=1)


def txt(c, x, top, s, font="DJ", size=12, color=INK, align="l"):
    """Ecrit un texte ; `top` est la distance depuis le haut de la page."""
    c.setFillColor(color)
    c.setFont(font, size)
    y = H - top - size
    if align == "c":
        c.drawCentredString(x, y, s)
    elif align == "r":
        c.drawRightString(x, y, s)
    else:
        c.drawString(x, y, s)
    return pdfmetrics.stringWidth(s, font, size)


def para(c, x, top, width, text, font="DJ", size=12, leading=None,
         color=INK, align=TA_LEFT):
    leading = leading or size * 1.5
    style = ParagraphStyle(
        "p", fontName=font, fontSize=size, leading=leading,
        textColor=color, alignment=align,
        spaceBefore=0, spaceAfter=0,
    )
    p = Paragraph(text, style)
    _, h = p.wrapOn(c, width, 4000)
    p.drawOn(c, x, H - top - h)
    return h


def bullets(c, x, top, width, items, size=11.5, leading=None, color=INK,
            dot=AMBER, gap=5, indent=16):
    """Liste a puces : petit point colore dessine a la main + paragraphe."""
    leading = leading or size * 1.45
    y = top
    for item in items:
        c.setFillColor(dot)
        c.circle(x + 4.5, H - y - size * 0.62, 2.1, stroke=0, fill=1)
        style = ParagraphStyle(
            "b", fontName="DJ", fontSize=size, leading=leading,
            textColor=color, leftIndent=indent - 4,
        )
        p = Paragraph(item, style)
        _, h = p.wrapOn(c, width - indent, 4000)
        p.drawOn(c, x + indent, H - y - h)
        y += h + gap
    return y


def card(c, x, top, w, h, fill=SOFT, stroke=BORDER, r=14, lw=1,
         shadow=True, accent=None):
    if shadow:
        c.setFillColor(HexColor("#E6EBF1"))
        c.roundRect(x, H - top - h - 3, w, h, r, stroke=0, fill=1)
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(lw)
    c.roundRect(x, H - top - h, w, h, r, stroke=1 if stroke else 0, fill=1)
    if accent:
        c.setFillColor(accent)
        c.roundRect(x + 9, H - top - h + 14, 3.5, h - 28, 1.8, stroke=0, fill=1)


def pill(c, x, top, label, size=9.5, fg=NAVY, bg=SOFT, h=22, padx=11,
         font="DJB", stroke=None):
    w = pdfmetrics.stringWidth(label, font, size) + 2 * padx
    c.setFillColor(bg)
    if stroke:
        c.setStrokeColor(stroke)
        c.setLineWidth(0.8)
        c.roundRect(x, H - top - h, w, h, h / 2, stroke=1, fill=1)
    else:
        c.roundRect(x, H - top - h, w, h, h / 2, stroke=0, fill=1)
    c.setFillColor(fg)
    c.setFont(font, size)
    c.drawString(x + padx, H - top - h + (h - size * 0.72) / 2, label)
    return w


def gradient(c, x, top, w, h, c1, c2, steps=140):
    for i in range(steps):
        t = i / (steps - 1)
        # c1.rgb() / c2.rgb() renvoient des flottants 0..1 -> conversion en 0..255
        col = HexColor("#%02x%02x%02x" % tuple(
            int(round(255 * (a + (b - a) * t)))
            for a, b in zip(c1.rgb(), c2.rgb())
        ))
        c.setFillColor(col)
        c.rect(x + w * i / steps, H - top - h, w / steps + 1, h,
               stroke=0, fill=1)


# --------------------------------------------------------------------- #
#  Bloc de code et faux terminal
# --------------------------------------------------------------------- #

TOKEN_RE = re.compile(
    r"(?P<comment>#.*$)"
    r"|(?P<string>\"\"\".*?\"\"\"|[fr]?'[^']*'|[fr]?\"[^\"]*\")"
    r"|(?P<deco>@[A-Za-z_][\w.]*)"
    r"|(?P<kw>\b(?:def|class|return|if|elif|else|for|while|in|not|is|and|or"
    r"|None|True|False|import|from|try|except|finally|raise|with|as|pass"
    r"|lambda|super|property|yield|global|assert)\b)"
    r"|(?P<self>\bself\b)"
    r"|(?P<num>\b\d+(?:\.\d+)?\b)"
    r"|(?P<fn>[A-Za-z_]\w*(?=\())"
)

TOKEN_COLORS = {
    "comment": C_COM, "string": C_STR, "deco": C_STR, "kw": C_KW,
    "self": C_SELF, "num": C_NUM, "fn": C_FN,
}


def _segments(line):
    out, pos = [], 0
    for m in TOKEN_RE.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], C_DEFAULT))
        out.append((m.group(), TOKEN_COLORS.get(m.lastgroup, C_DEFAULT)))
        pos = m.end()
    if pos < len(line):
        out.append((line[pos:], C_DEFAULT))
    return out or [("", C_DEFAULT)]


def _fit_size(c, lines, width, size, font="DJM"):
    while size > 7.2:
        if max(pdfmetrics.stringWidth(l, font, size) for l in lines) <= width:
            return size
        size -= 0.3
    return size


def code(c, x, top, w, lines, size=10, title=None, padx=16, pady=13,
         bar=CODE_BAR, bgcolor=CODE_BG, radius=12):
    head = 22 if title else 0
    size = _fit_size(c, lines, w - 2 * padx - 2, size)
    leading = size * 1.62
    h = pady * 2 + head + leading * len(lines)
    c.setFillColor(bgcolor)
    c.roundRect(x, H - top - h, w, h, radius, stroke=0, fill=1)
    if title:
        c.setFillColor(bar)
        c.roundRect(x, H - top - head + 2, w, head - 2, radius, stroke=0, fill=1)
        c.setFillColor(HexColor("#4C6376"))
        c.circle(x + 15, H - top - head / 2 - 1, 3, stroke=0, fill=1)
        txt(c, x + 25, top + head / 2 - 3.5, title, "DJMB", 8, HexColor("#8CA3B5"))
    y = top + head + pady
    for line in lines:
        cursor = x + padx
        for piece, color in _segments(line):
            c.setFillColor(color)
            c.setFont("DJM", size)
            c.drawString(cursor, H - y - size, piece)
            cursor += pdfmetrics.stringWidth(piece, "DJM", size)
        y += leading
    return h


def terminal(c, x, top, w, lines, title="terminal", size=9, max_lines=None):
    lines = lines[:max_lines] if max_lines else lines
    size = _fit_size(c, lines, w - 2 * 14 - 2, size, font="DJM")
    leading = size * 1.55
    head = 24
    h = head + 14 + leading * len(lines) + 14
    c.setFillColor(TERM_BG)
    c.roundRect(x, H - top - h, w, h, 12, stroke=0, fill=1)
    c.setFillColor(TERM_BAR)
    c.roundRect(x, H - top - head + 2, w, head - 2, 12, stroke=0, fill=1)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        c.setFillColor(HexColor(col))
        c.circle(x + 16 + i * 14, H - top - head / 2 - 1, 4, stroke=0, fill=1)
    txt(c, x + 64, top + head / 2 - 3.5, title, "DJMB", 8, HexColor("#8CA3B5"))

    y = top + head + 14
    for line in lines:
        color = C_DEFAULT
        if line.startswith("$"):
            color = HexColor("#7EE787")
        elif "PASSED" in line:
            color = HexColor("#4EC97A")
        elif "FAILED" in line or " failed" in line or "error" in line.lower():
            color = HexColor("#FF7B72")
        elif line.startswith("=") or line.startswith("-"):
            color = HexColor("#6A8395")
        elif "passed" in line:
            color = HexColor("#7EE787")
        c.setFillColor(color)
        c.setFont("DJM", size)
        c.drawString(x + 16, H - y - size, line)
        y += leading
    return h


def table(c, x, top, widths, rows, size=9.6, header_bg=NAVY, header_fg=PAPER,
          row_h=27, zebra=SOFT, first_bold=False, aligns=None):
    """Tableau simple : header + lignes, sans bordures verticales."""
    aligns = aligns or ["l"] * len(widths)
    y = top
    c.setFillColor(header_bg)
    c.roundRect(x, H - y - row_h, sum(widths), row_h, 6, stroke=0, fill=1)
    cx = x
    for wcol, label, al in zip(widths, rows[0], aligns):
        txt(c, cx + (9 if al == "l" else wcol - 9), y + row_h / 2 - 4.5, label,
            "DJB", size, header_fg, align=al)
        cx += wcol
    y += row_h
    for i, row in enumerate(rows[1:]):
        if i % 2 == 1:
            c.setFillColor(zebra)
            c.rect(x, H - y - row_h, sum(widths), row_h, stroke=0, fill=1)
        cx = x
        for wcol, cell, al in zip(widths, row, aligns):
            font = "DJB" if (first_bold and cell is row[0]) else "DJ"
            col = NAVY if cell is row[0] and first_bold else INK
            if cell in ("OK", "PASSED", "✔"):
                col, font = GREEN, "DJB"
            if cell in ("KO", "FAILED", "✘"):
                col, font = RED, "DJB"
            txt(c, cx + (9 if al == "l" else wcol - 9), y + row_h / 2 - 4.5,
                cell, font, size, col, align=al)
            cx += wcol
        y += row_h
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.line(x, H - y, x + sum(widths), H - y)
    return y - top


# --------------------------------------------------------------------- #
#  Habillage des pages
# --------------------------------------------------------------------- #

def chrome(c, num, title, kicker=None, accent=BLUE):
    bg(c, PAPER)
    c.setFillColor(NAVY)
    c.rect(0, H - 6, W, 6, stroke=0, fill=1)
    c.setFillColor(accent)
    c.rect(0, H - 6, 132, 6, stroke=0, fill=1)

    if kicker:
        txt(c, 48, 32, kicker.upper(), "DJB", 9, accent)
    txt(c, 48, 46 if kicker else 40, title, "DJB", 25, NAVY)
    txt(c, W - 48, 42, f"{num:02d}", "DJB", 20, HexColor("#C6D2DD"), "r")

    c.setStrokeColor(BORDER)
    c.setLineWidth(0.9)
    c.line(48, H - 508, W - 48, H - 508)
    txt(c, 48, 514, "Gestion d'École  ·  Programmation Orientée Objet",
        "DJ", 8.5, FAINT)
    txt(c, W - 48, 514, "Rima Harrath", "DJB", 8.5, FAINT, "r")


def section(c, num, title, subtitle, accent=AMBER, points=None):
    bg(c, NAVY)
    gradient(c, 0, 0, W, H, HexColor("#123049"), HexColor("#1F5172"))
    c.setFillColor(HexColor("#26506F"))
    c.circle(W - 80, H - 40, 200, stroke=0, fill=1)
    c.setFillColor(HexColor("#2C5B7C"))
    c.circle(W - 210, H - 10, 110, stroke=0, fill=1)
    c.setFillColor(accent)
    c.rect(0, 0, W, 8, stroke=0, fill=1)

    txt(c, 72, 132, "PARTIE", "DJB", 9, HexColor("#7E97AA"))
    txt(c, 66, 148, num, "DJB", 100, HexColor("#2C5474"))
    txt(c, 78, 272, title, "DJB", 40, PAPER)
    c.setFillColor(accent)
    c.roundRect(78, H - 336, 64, 5, 2.5, stroke=0, fill=1)
    para(c, 78, 352, 640, subtitle, size=12.5,
         color=HexColor("#CFE0EB"), leading=20)

    if points:
        c.setStrokeColor(HexColor("#3D6A8A"))
        c.setLineWidth(0.9)
        c.line(78, H - 430, 620, H - 430)
        txt(c, 78, 442, "AU PROGRAMME", "DJB", 8.5, HexColor("#8FAABB"))
        x = 78
        for point in points:
            x += pill(c, x, 462, point, size=9, fg=HexColor("#DCE9F2"),
                      bg=HexColor("#1C4159"), h=26, padx=13) + 10

    txt(c, W - 70, 500, "Rima Harrath", "DJB", 9, HexColor("#7E94A6"), "r")


# --------------------------------------------------------------------- #
#  01 — Page de titre
# --------------------------------------------------------------------- #

def slide_titre(c):
    bg(c, NAVY)
    gradient(c, 0, 0, W, H, HexColor("#10273C"), HexColor("#1D4A66"))

    c.setFillColor(HexColor("#1B3E57"))
    c.circle(W - 50, H - 20, 210, stroke=0, fill=1)
    c.setFillColor(HexColor("#1A3D58"))
    c.circle(-30, 40, 160, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(0, H - 10, W, 10, stroke=0, fill=1)

    txt(c, 70, 84, "PROJET DE FIN DE MODULE", "DJB", 11, AMBER)
    txt(c, 70, 108, "Programmation Orientée Objet  ·  Python", "DJ", 12,
        HexColor("#9DB3C4"))

    txt(c, 66, 142, "GESTION", "DJB", 60, PAPER)
    txt(c, 66, 204, "D’ÉCOLE", "DJB", 60, PAPER)

    c.setFillColor(AMBER)
    c.roundRect(70, H - 288, 74, 5, 2.5, stroke=0, fill=1)

    para(c, 70, 304, 500,
         "Une application de gestion scolaire bâtie autour d’un modèle objet : "
         "élèves, enseignants, notes, moyennes et classement — avec une interface "
         "web et une version console.",
         size=12, color=HexColor("#B9CAD7"), leading=20)

    # cartouche du nom
    c.setFillColor(HexColor("#0F2A3F"))
    c.setStrokeColor(HexColor("#2A4A65"))
    c.setLineWidth(1)
    c.roundRect(70, H - 482, 440, 98, 16, stroke=1, fill=1)
    c.setFillColor(AMBER)
    c.roundRect(70, H - 482, 6, 98, 3, stroke=0, fill=1)
    txt(c, 96, 400, "RÉALISÉ PAR", "DJB", 8.5, HexColor("#7E97AA"))
    txt(c, 96, 414, "RIMA HARRATH", "DJB", 27, PAPER)
    txt(c, 96, 452, "Année universitaire 2025 – 2026", "DJ", 10,
        HexColor("#9DB3C4"))

    # pile technologique a droite
    x = W - 300
    y = 154
    for label in ("Python 3.11", "FastAPI", "Jinja2 / CSS", "pytest"):
        pill(c, x, y, label, size=10, fg=PAPER, bg=HexColor("#1B3B55"),
             h=30, padx=16)
        y += 42

    txt(c, 70, 498, "4 classes métier  ·  36 tests automatisés  ·  10 routes web",
        "DJ", 9.5, HexColor("#7E97AA"))


# --------------------------------------------------------------------- #
#  02 — Sommaire
# --------------------------------------------------------------------- #

def slide_sommaire(c):
    chrome(c, 2, "Sommaire", kicker="Plan de la présentation")

    items = [
        ("01", "Présentation du projet", AMBER,
         "Contexte, objectifs, fonctionnalités et architecture en trois couches."),
        ("02", "Diagramme UML", BLUE,
         "Diagramme de classes du modèle et lecture des relations."),
        ("03", "Explication des concepts", TEAL,
         "Classe et objet · héritage · encapsulation · polymorphisme · contrôle d’erreur."),
        ("04", "Tests et exécution", PURPLE,
         "Stratégie de test, jeu de 36 tests automatisés et résultats réels."),
    ]

    y = 112
    for num, titre, color, desc in items:
        card(c, 48, y, 864, 76, fill=SOFT, accent=color)
        c.setFillColor(PAPER)
        c.setStrokeColor(BORDER)
        c.setLineWidth(1)
        c.roundRect(64, H - y - 62, 52, 52, 12, stroke=1, fill=1)
        txt(c, 90, y + 17, num, "DJB", 19, color, "c")
        txt(c, 134, y + 14, titre, "DJB", 15.5, NAVY)
        para(c, 134, y + 38, 700, desc, size=10.5, color=MUTED, leading=15)
        txt(c, 886, y + 28, "›", "DJB", 20, FAINT, "r")
        y += 90

    para(c, 48, 478, 864,
         "Chaque partie suit la même logique : <b>le code du projet</b>, puis "
         "<b>la notion du cours qu’il illustre</b>, puis <b>la preuve par le test</b>.",
         size=10, color=MUTED, leading=15)


# --------------------------------------------------------------------- #
#  04 — Presentation du projet
# --------------------------------------------------------------------- #

def slide_presentation(c):
    chrome(c, 4, "Présentation du projet", kicker="01 · Présentation", accent=AMBER)

    card(c, 48, 100, 470, 296, fill=SOFT)
    txt(c, 72, 118, "Le contexte", "DJB", 12.5, NAVY)
    para(c, 72, 142, 424,
         "<b>Gestion d’École</b> centralise la vie scolaire d’un établissement : "
         "élèves, enseignants, notes, moyennes et classement. Le cœur du projet est "
         "un <b>modèle objet en Python</b> (dossier <font face='DJM' size='9'>"
         "entities/</font>) réutilisé par une <b>interface web FastAPI</b> et par une "
         "<b>version console</b>.",
         size=10.2, color=INK, leading=16.5)

    txt(c, 72, 242, "Objectifs pédagogiques", "DJB", 12.5, NAVY)
    bullets(c, 72, 266, 424, [
        "Modéliser les acteurs avec des classes claires : <b>Personne, Étudiant, "
        "Professeur, École</b>.",
        "Appliquer les piliers de la POO : héritage, encapsulation, polymorphisme.",
        "Valider les données et produire des messages d’erreur compréhensibles.",
        "Vérifier le code par des <b>tests automatisés</b> (pytest).",
    ], size=9.8, leading=14.2, gap=5)

    stats = [
        ("4", "classes métier", BLUE),
        ("2", "sous-classes héritées", TEAL),
        ("10", "routes web", PURPLE),
        ("36", "tests automatisés", GREEN),
    ]
    for i, (valeur, label, color) in enumerate(stats):
        cx = 540 + (i % 2) * 186
        cy = 100 + (i // 2) * 122
        card(c, cx, cy, 170, 108, fill=PAPER)
        txt(c, cx + 20, cy + 16, valeur, "DJB", 32, color)
        para(c, cx + 20, cy + 62, 132, label, size=10, color=MUTED, leading=14)

    card(c, 48, 412, 864, 78, fill=PAPER, accent=NAVY)
    txt(c, 72, 426, "Fonctionnement", "DJB", 12, NAVY)
    para(c, 72, 448, 812,
         "Les données vivent <b>en mémoire</b> : aucune base de données n’est requise. "
         "Au démarrage, un <b>jeu de démonstration</b> est chargé (4 professeurs, "
         "7 étudiants) dont le profil de <b>Rima Harrath</b>, utilisé pour le tableau "
         "de bord et la page « Mes notes ». La version <b>console</b> "
         "(<font face='DJM' size='8.5'>gestion_ecole.py</font>) réutilise les mêmes classes.",
         size=9.6, color=INK, leading=15)


# --------------------------------------------------------------------- #
#  05 — Fonctionnalites et architecture
# --------------------------------------------------------------------- #

def slide_architecture(c):
    chrome(c, 5, "Fonctionnalités & architecture", kicker="01 · Présentation", accent=AMBER)

    card(c, 48, 100, 400, 262, fill=SOFT)
    txt(c, 72, 118, "Ce que fait l’application", "DJB", 12.5, NAVY)
    bullets(c, 72, 144, 352, [
        "<b>Tableau de bord</b> : moyenne, rang, meilleure matière, dernières notes.",
        "<b>Mes notes</b> : détail par matière, note maximale et minimale.",
        "<b>Répertoires</b> : étudiants et professeurs, recherche, statistiques.",
        "<b>Ajouts</b> : étudiant, professeur, note (avec validation).",
        "<b>Suppression</b> et <b>classement</b> automatique de la classe.",
    ], size=10, leading=14.5, gap=6)

    txt(c, 72, 292, "Technologies", "DJB", 9, MUTED)
    xp = 72
    for label in ("Python 3.11", "FastAPI", "Jinja2", "pytest"):
        xp += pill(c, xp, 310, label, size=8.5, fg=NAVY, bg=PAPER,
                   h=21, padx=10, stroke=BORDER) + 7

    card(c, 48, 382, 400, 108, fill=PAPER, accent=TEAL)
    para(c, 72, 398, 356,
         "Chaque action passe par un <b>objet du modèle</b> : la page web ne manipule "
         "jamais directement des dictionnaires de données.",
         size=9.8, color=MUTED, leading=15)

    couches = [
        ("ENTITIES — le modèle objet", "personne.py · etudiant.py · professeur.py · ecole.py",
         "Règles métier, validation, calculs de moyennes", BLUE),
        ("APP — la couche web", "app.py · FastAPI",
         "Routes, formulaires, messages d’erreur, redirections", TEAL),
        ("FRONTEND — la présentation", "frontend/templates · style.css",
         "Tableau de bord, listes, formulaires, badges", PURPLE),
    ]
    y = 100
    for titre, fichiers, role, color in couches:
        card(c, 480, y, 432, 92, fill=PAPER, accent=color)
        txt(c, 504, y + 13, titre, "DJB", 11.5, NAVY)
        txt(c, 504, y + 34, fichiers, "DJM", 8.2, color)
        para(c, 504, y + 52, 384, role, size=9.4, color=MUTED, leading=13)
        y += 114

    for ytop in (196, 310):
        c.setStrokeColor(HexColor("#C7D4E0"))
        c.setLineWidth(1.4)
        c.line(696, H - ytop, 696, H - ytop - 14)
        c.setFillColor(HexColor("#C7D4E0"))
        p = c.beginPath()
        p.moveTo(696, H - ytop - 20)
        p.lineTo(692, H - ytop - 13)
        p.lineTo(700, H - ytop - 13)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        txt(c, 708, ytop + 3, "objets" if ytop == 196 else "HTML", "DJ", 8, FAINT)


# --------------------------------------------------------------------- #
#  07 — Diagramme UML
# --------------------------------------------------------------------- #

UML_MONO = "DJM"
UML_SIZE = 8.3
UML_LEAD = 13.2


def uml_box(c, x, top, w, name, attrs, methods, color):
    """Boite de classe UML : en-tete + compartiment attributs + methodes."""
    head = 22
    body = 9 + len(attrs) * UML_LEAD + 9 + len(methods) * UML_LEAD + 8
    h = head + body

    c.setFillColor(PAPER)
    c.setStrokeColor(color)
    c.setLineWidth(1.2)
    c.roundRect(x, H - top - h, w, h, 7, stroke=1, fill=1)

    c.setFillColor(color)
    c.roundRect(x, H - top - head, w, head, 7, stroke=0, fill=1)
    c.rect(x, H - top - head, w, 8, stroke=0, fill=1)
    txt(c, x + w / 2, top + 5, name, "DJB", 11.5, PAPER, "c")

    y = top + head + 9
    c.setStrokeColor(HexColor("#DCE4EB"))
    c.setLineWidth(0.7)
    for line in attrs:
        txt(c, x + 9, y, line, UML_MONO, UML_SIZE, INK)
        y += UML_LEAD
    c.line(x, H - y + 5, x + w, H - y + 5)
    y += 9
    for line in methods:
        txt(c, x + 9, y, line, UML_MONO, UML_SIZE,
            MUTED if line.startswith("__") else INK)
        y += UML_LEAD
    return h


def arrow_triangle(c, x, y, color=BLUE, size=11):
    """Triangle vide pointant vers le haut (generalisation UML)."""
    c.setFillColor(PAPER)
    c.setStrokeColor(color)
    c.setLineWidth(1.2)
    p = c.beginPath()
    p.moveTo(x, H - y)
    p.lineTo(x - size / 2, H - y - size)
    p.lineTo(x + size / 2, H - y - size)
    p.close()
    c.drawPath(p, stroke=1, fill=1)


def diamond(c, x, y, color=AMBER, w=18, h=9):
    c.setFillColor(color)
    c.setStrokeColor(color)
    p = c.beginPath()
    p.moveTo(x, H - y)
    p.lineTo(x + w / 2, H - y - h / 2)
    p.lineTo(x + w, H - y)
    p.lineTo(x + w / 2, H - y + h / 2)
    p.close()
    c.drawPath(p, stroke=1, fill=1)


def slide_uml(c):
    chrome(c, 7, "Diagramme de classes", kicker="02 · Diagramme UML", accent=BLUE)

    px, pw, ptop = 348, 264, 96
    ph = uml_box(c, px, ptop, pw, "Personne",
                 ["- _nom : str", "- _age : int"],
                 ["+ afficher() : void", "+ __str__() : str"], NAVY)

    etop = 300
    ex, ew = 250, 236
    uml_box(c, ex, etop, ew, "Etudiant",
            ["- _notes : dict"],
            ["+ ajouter_note(matiere, note)", "+ moyenne() : float",
             "+ __str__() : str"], TEAL)

    prx, prw = 560, 250
    uml_box(c, prx, etop, prw, "Professeur",
            ["- _matieres : list"],
            ["+ enseigne() : str", "+ __str__() : str"], PURPLE)

    ecx, ecw, ectop = 48, 244, 96
    uml_box(c, ecx, ectop, ecw, "Ecole",
            ["- nom : str", "- _liste_personnes : list"],
            ["+ rechercher(nom) : Personne", "+ ajouter_personne(p) : void",
             "+ supprimer_personne(nom)", "+ moyenne_generale() : float",
             "+ meilleur_etudiant() : Etudiant"], AMBER)

    # heritage : Personne <- Etudiant / Professeur
    trunk_y = 268
    c.setStrokeColor(BLUE)
    c.setLineWidth(1.3)
    c.line(px + pw / 2, H - ptop - ph, px + pw / 2, H - trunk_y)
    c.line(ex + ew / 2, H - trunk_y, px + pw / 2, H - trunk_y)
    c.line(prx + prw / 2, H - trunk_y, px + pw / 2, H - trunk_y)
    c.line(ex + ew / 2, H - etop, ex + ew / 2, H - trunk_y)
    c.line(prx + prw / 2, H - etop, prx + prw / 2, H - trunk_y)
    arrow_triangle(c, px + pw / 2, ptop + ph, BLUE)

    # composition : Ecole <>-- 0..* Personne
    comp_y = 150
    c.setStrokeColor(AMBER)
    c.setLineWidth(1.3)
    c.line(ecx + ecw + 18, H - comp_y, px, H - comp_y)
    diamond(c, ecx + ecw, comp_y, AMBER)
    txt(c, px - 6, comp_y + 3, "0..*", "DJB", 7.5, AMBER, "r")
    txt(c, ecx + ecw + 22, comp_y - 16, "1", "DJB", 7.5, AMBER)

    # annotation
    card(c, 648, 196, 264, 70, fill=SOFT, shadow=False)
    para(c, 666, 210, 228,
         "<b>Personne</b> porte le nom, l’âge et leur validation : écrits "
         "<b>une seule fois</b>, hérités par les deux sous-classes.",
         size=8.6, color=INK, leading=12.5)

    # legende
    txt(c, 48, 430, "LECTURE DU DIAGRAMME", "DJB", 8, FAINT)
    card(c, 48, 444, 864, 48, fill=SOFT, shadow=False)
    c.setStrokeColor(BLUE)
    c.setLineWidth(1.2)
    c.line(66, H - 461, 96, H - 461)
    arrow_triangle(c, 81, 456, BLUE, size=9)
    txt(c, 104, 455, "héritage", "DJ", 8.5, INK)
    diamond(c, 176, 456, AMBER, w=14, h=8)
    c.setStrokeColor(AMBER)
    c.line(192, H - 460, 216, H - 460)
    txt(c, 222, 455, "composition", "DJ", 8.5, INK)
    txt(c, 320, 455, "-  attribut privé", "DJM", 8, MUTED)
    txt(c, 434, 455, "+  méthode publique", "DJM", 8, MUTED)
    txt(c, 590, 455, "Etudiant et Professeur héritent de Personne ;", "DJ", 8.5, MUTED)
    txt(c, 590, 470, "Ecole en contient 0..* (composition).", "DJ", 8.5, MUTED)


def slide_lecture_uml(c):
    chrome(c, 8, "Lire le diagramme", kicker="02 · Diagramme UML", accent=BLUE)

    cards = [
        ("Héritage / généralisation", BLUE,
         "La flèche à triangle vide relie les sous-classes à leur classe mère.",
         ["<b>Etudiant</b> et <b>Professeur</b> <i>sont des</i> <b>Personne</b>.",
          "Elles héritent de <font face='DJM' size='8.6'>_nom</font>, "
          "<font face='DJM' size='8.6'>_age</font> et de "
          "<font face='DJM' size='8.6'>__str__()</font>.",
          "Le code : <font face='DJM' size='8.6'>class Etudiant(Personne)</font>."]),
        ("Composition", AMBER,
         "Le losange plein côté École indique que l’école possède ses personnes.",
         ["Une <b>Ecole</b> contient <b>0..*</b> personnes (liste interne).",
          "Les personnes sont créées, puis rattachées à l’école.",
          "Le code : <font face='DJM' size='8.6'>self._liste_personnes = []</font>."]),
        ("Visibilité & multiplicités", TEAL,
         "Les symboles UML disent ce que le code protège.",
         ["<b>-</b> attribut privé — accès par propriété.",
          "<b>+</b> méthode publique — utilisable depuis l’interface.",
          "<b>0..*</b> « zéro ou plusieurs » objets."]),
    ]

    y = 100
    for titre, color, intro, points in cards:
        card(c, 48, y, 864, 92, fill=PAPER, accent=color)
        txt(c, 72, y + 15, titre, "DJB", 12, NAVY)
        para(c, 72, y + 36, 330, intro, size=9.4, color=MUTED, leading=13.5)
        bullets(c, 420, y + 16, 470, points, size=9.1, leading=13.2, gap=2, dot=color)
        y += 104

    card(c, 48, 424, 864, 62, fill=SOFT, shadow=False)
    txt(c, 72, 436, "Correspondance code ↔ diagramme", "DJB", 9, MUTED)
    entetes = [("Personne", "entities/personne.py", 74),
               ("Etudiant", "entities/etudiant.py", 300),
               ("Professeur", "entities/professeur.py", 526),
               ("Ecole", "entities/ecole.py", 752)]
    for nom, fichier, cx in entetes:
        txt(c, cx, 456, nom, "DJB", 9, NAVY)
        txt(c, cx, 470, fichier, "DJM", 7.8, FAINT)


# --------------------------------------------------------------------- #
#  10 — Classe et objet
# --------------------------------------------------------------------- #

def slide_classe_objet(c):
    chrome(c, 10, "Classe et objet", kicker="03 · Explication", accent=TEAL)

    card(c, 48, 100, 300, 126, fill=SOFT)
    txt(c, 72, 112, "CLASSE", "DJB", 9, TEAL)
    txt(c, 72, 126, "Le plan de construction", "DJB", 12.5, NAVY)
    para(c, 72, 150, 252,
         "Elle décrit les <b>attributs</b> (l’état) et les <b>méthodes</b> "
         "(le comportement) communs à un type d’objet. Exemple : <b>Personne</b>.",
         size=9.6, color=INK, leading=15)

    card(c, 372, 100, 300, 126, fill=SOFT, accent=TEAL)
    txt(c, 396, 112, "OBJET", "DJB", 9, AMBER)
    txt(c, 396, 126, "Une instance concrète", "DJB", 12.5, NAVY)
    para(c, 396, 150, 252,
         "Il est créé en mémoire par l’appel du constructeur. Chaque objet possède "
         "<b>ses propres valeurs</b> : ses attributs sont indépendants.",
         size=9.6, color=INK, leading=15)

    code(c, 48, 244, 380, [
        "class Personne:",
        "    def __init__(self, nom, age):",
        "        if not nom.strip():",
        "            raise ValueError(\"Nom vide.\")",
        "        self._nom = nom.strip()",
        "        self.age = age",
        "",
        "    def __str__(self):",
        "        return f\"{self.nom} ({self.age} ans)\"",
    ], size=8.7, title="entities/personne.py")

    code(c, 444, 244, 468, [
        "rima  = Personne(\"Rima Harrath\", 21)",
        "sarah = Personne(\"Sarah Ben Ahmed\", 22)",
        "",
        "print(rima)   # -> Rima Harrath (21 ans)",
        "",
        "# etat observe de l'objet :",
        "rima.__dict__",
        "# {'_nom': 'Rima Harrath', '_age': 21}",
    ], size=8.7, title="interpréteur Python")

    card(c, 48, 424, 864, 66, fill=PAPER, shadow=False)
    bullets(c, 70, 436, 400, [
        "<b>__init__</b> : constructeur appelé à la création.",
        "<b>self</b> : référence à l’objet en cours (l’instance).",
    ], size=9.2, leading=13.5, dot=TEAL)
    bullets(c, 500, 436, 400, [
        "Un objet = un <b>état</b> + un <b>comportement</b>.",
        "<b>rima</b> et <b>sarah</b> : deux objets distincts de la même classe.",
    ], size=9.2, leading=13.5, dot=TEAL)


# --------------------------------------------------------------------- #
#  11 — Heritage
# --------------------------------------------------------------------- #

def slide_heritage(c):
    chrome(c, 11, "Héritage", kicker="03 · Explication", accent=BLUE)

    code(c, 48, 100, 452, [
        "class Etudiant(Personne):",
        "",
        "    def __init__(self, nom, age):",
        "        super().__init__(nom, age)   # reutilise",
        "        self._notes = {}            # etend",
        "",
        "    def __str__(self):",
        "        return f\"Etudiant : {super().__str__()}\"",
        "        # -> Etudiant : Rima Harrath (21 ans)",
    ], size=8.9, title="entities/etudiant.py")

    card(c, 512, 100, 400, 150, fill=SOFT, shadow=False)
    c.setFillColor(NAVY)
    c.roundRect(636, H - 126, 152, 28, 6, stroke=0, fill=1)
    txt(c, 712, 103, "Personne", "DJB", 10, PAPER, "c")
    for label, color, cx in (("Etudiant", TEAL, 590), ("Professeur", PURPLE, 736)):
        c.setFillColor(color)
        c.roundRect(cx - 58, H - 200, 116, 28, 6, stroke=0, fill=1)
        txt(c, cx, 177, label, "DJB", 9.5, PAPER, "c")
        c.setStrokeColor(BLUE)
        c.setLineWidth(1.1)
        c.line(cx, H - 172, cx, H - 148)
        c.line(cx, H - 148, 712, H - 148)
        c.line(712, H - 148, 712, H - 126)
    txt(c, 712, 218, "1 classe mère  →  2 sous-classes", "DJ", 8.5, MUTED, "c")

    txt(c, 512, 268, "Ce que ça apporte", "DJB", 11.5, NAVY)
    bullets(c, 512, 290, 400, [
        "<b>Réutilisation</b> : nom, âge et validation écrits une seule fois.",
        "<b>Spécialisation</b> : chaque sous-classe ajoute ses données.",
        "<b>super()</b> : appelle le constructeur de la classe mère.",
        "<b>isinstance / issubclass</b> : vérifient le type réel.",
    ], size=9.3, leading=13.6, gap=4, dot=BLUE)

    card(c, 48, 300, 452, 96, fill=PAPER, shadow=False, accent=BLUE)
    txt(c, 72, 312, "Vérifié en console", "DJB", 9, BLUE)
    txt(c, 72, 330, "issubclass(Etudiant, Personne)    # True", "DJM", 8.6, INK)
    txt(c, 72, 346, "issubclass(Professeur, Personne)  # True", "DJM", 8.6, INK)
    txt(c, 72, 362, "etudiant.nom   # hérité de Personne", "DJM", 8.6, MUTED)
    txt(c, 72, 378, "isinstance(fatma, Personne)       # True", "DJM", 8.6, MUTED)

    card(c, 48, 412, 864, 78, fill=SOFT, shadow=False, accent=TEAL)
    txt(c, 72, 424, "À retenir", "DJB", 9, TEAL)
    para(c, 72, 442, 812,
         "L’héritage évite la duplication : le code commun vit dans <b>Personne</b>, "
         "chaque sous-classe ne décrit que ce qui la distingue. Une seule boucle "
         "suffit ensuite pour traiter étudiants et professeurs (voir polymorphisme).",
         size=9.5, color=INK, leading=15)


# --------------------------------------------------------------------- #
#  12 — Encapsulation
# --------------------------------------------------------------------- #

def slide_encapsulation(c):
    chrome(c, 12, "Encapsulation", kicker="03 · Explication", accent=TEAL)

    code(c, 48, 100, 452, [
        "class Personne:",
        "    @property",
        "    def age(self):",
        "        return self._age",
        "    @age.setter",
        "    def age(self, valeur):",
        "        if not 3 <= valeur <= 100:",
        "            raise ValueError(\"Age invalide.\")",
        "        self._age = valeur",
    ], size=8.4, title="entities/personne.py · propriété + contrôle")

    code(c, 512, 100, 400, [
        "class Etudiant(Personne):",
        "    @property",
        "    def notes(self):",
        "        return dict(self._notes)  # copie",
        "    def ajouter_note(self, matiere, note):",
        "        if not 0 <= note <= 20:",
        "            raise ValueError(...)",
        "        self._notes[matiere] = note",
    ], size=8.4, title="entities/etudiant.py · lecture seule")

    txt(c, 48, 278, "Les quatre gestes de l’encapsulation", "DJB", 11.5, NAVY)
    bullets(c, 48, 300, 430, [
        "<b>Attributs protégés</b> : <font face='DJM' size='8.6'>_nom</font>, "
        "<font face='DJM' size='8.6'>_notes</font> — jamais modifiés de l’extérieur.",
        "<b>Propriétés</b> : lecture contrôlée via <font face='DJM' size='8.6'>@property</font>.",
        "<b>Setters</b> : la valeur est validée avant d’être stockée.",
        "<b>Copies défensives</b> : les listes et dictionnaires sont renvoyés en copie.",
    ], size=9.3, leading=13.6, gap=4, dot=TEAL)

    card(c, 512, 278, 400, 100, fill=PAPER, accent=TEAL)
    txt(c, 536, 290, "Pourquoi c’est indispensable", "DJB", 9.5, NAVY)
    para(c, 536, 308, 356,
         "Sans setter, une note de 25/20 ou un âge de 150 ans entreraient dans le "
         "modèle. La validation est centralisée : l’interface web comme la console "
         "en bénéficient.",
         size=9.1, color=INK, leading=13.5)

    card(c, 48, 396, 864, 96, fill=PAPER, shadow=False, accent=GREEN)
    txt(c, 72, 408, "Preuve par l’exécution  ·  python demo_poo.py", "DJB", 8.6, GREEN)
    txt(c, 72, 426, "rima.notes  →  {'Mathematiques': 17, 'Algorithmique': 15, 'Physique': 14}",
        "DJM", 8.5, INK)
    txt(c, 72, 443, "copie['Physique'] = 0     # tentative de modification d'une copie",
        "DJM", 8.5, MUTED)
    txt(c, 72, 460, "rima.moyenne()  →  15.33 / 20   # la vraie moyenne est intacte",
        "DJM", 8.5, GREEN)
    txt(c, 72, 477, "Personne('Rima Harrath', 150)  →  ValueError : l'age doit etre entre 3 et 100",
        "DJM", 8.2, RED)


# --------------------------------------------------------------------- #
#  13 — Polymorphisme
# --------------------------------------------------------------------- #

def slide_polymorphisme(c):
    chrome(c, 13, "Polymorphisme", kicker="03 · Explication", accent=PURPLE)

    code(c, 48, 100, 452, [
        "for personne in ecole.liste_personnes:",
        "    print(personne)   # meme appel, 2 resultats",
        "",
        "# Etudiant.__str__   -> 'Etudiant : ...'",
        "# Professeur.__str__ -> 'Professeur : ...'",
    ], size=8.9, title="app.py / gestion_ecole.py")

    code(c, 512, 100, 400, [
        "meilleur = max(",
        "    etudiants_notes,",
        "    key=Etudiant.moyenne,",
        "    default=None,",
        ")",
        "# les etudiants sans note sont ignores",
    ], size=8.9, title="entities/ecole.py")

    card(c, 48, 232, 452, 146, fill=SOFT, shadow=False)
    txt(c, 70, 244, "Sortie réelle", "DJB", 9, PURPLE)
    lignes = [
        "Etudiant : Sarah Ben Ahmed (22 ans)",
        "          - moyenne 17.50/20",
        "Etudiant : Rima Harrath (21 ans)",
        "          - moyenne 15.33/20",
        "Professeur : Fatma Ben Salah (45 ans)",
        "          - enseigne Mathematiques, Physique",
    ]
    yy = 262
    for ligne in lignes:
        txt(c, 70, yy, ligne, "DJM", 8.4, INK)
        yy += 17

    txt(c, 512, 250, "Un même message, des comportements différents", "DJB", 10.5, NAVY)
    bullets(c, 512, 272, 400, [
        "<b>Redéfinition</b> : chaque classe réécrit <font face='DJM' size='8.6'>__str__()</font>.",
        "<b>Collection hétérogène</b> : une seule boucle traite les deux types.",
        "<b>isinstance()</b> pour les traitements spécifiques.",
        "<b>key=Etudiant.moyenne</b> : le tri s’adapte à l’objet comparé.",
    ], size=9.3, leading=13.6, gap=4, dot=PURPLE)

    card(c, 48, 396, 864, 100, fill=PAPER, shadow=False, accent=PURPLE)
    txt(c, 72, 408, "Définition", "DJB", 9, PURPLE)
    para(c, 72, 426, 812,
         "Le polymorphisme permet d’appeler la <b>même méthode</b> (ici "
         "<font face='DJM' size='8.8'>str()</font>, "
         "<font face='DJM' size='8.8'>moyenne()</font>, "
         "<font face='DJM' size='8.8'>enseigne()</font>) sur des objets de types "
         "différents : c’est l’objet, et non l’appelant, qui choisit le code exécuté. "
         "Le code de l’interface reste générique : aucun <i>if type == ...</i> pour "
         "l’affichage des personnes : <font face='DJM' size='8.8'>"
         "for personne in ecole.liste_personnes: print(personne)</font> traite indifféremment "
         "les deux types.",
         size=9.4, color=INK, leading=15.5)


# --------------------------------------------------------------------- #
#  14 — Controle d'erreur
# --------------------------------------------------------------------- #

def slide_erreurs(c):
    chrome(c, 14, "Contrôle d’erreur", kicker="03 · Explication", accent=RED)

    txt(c, 48, 100, "Une exception explicite à chaque règle métier", "DJB", 11.5, NAVY)
    bullets(c, 48, 122, 420, [
        "Validation <b>au plus près de la donnée</b> : constructeurs, setters, ajouts.",
        "<b>ValueError</b> pour une valeur interdite, <b>TypeError</b> pour un type invalide.",
        "Messages <b>en français</b>, prêts à être affichés à l’utilisateur.",
        "La couche web intercepte (<font face='DJM' size='8.4'>try / except</font>) "
        "et redirige avec <font face='DJM' size='8.4'>?erreur=</font>.",
        "Le menu console redemande la saisie (<font face='DJM' size='8.4'>saisir_nombre</font>).",
        "Aucune trace serveur : l’application reste utilisable.",
    ], size=9.2, leading=13.5, gap=5, dot=RED)

    rows = [
        ["Cas", "Exception", "Message affiché"],
        ["Nom vide", "ValueError", "Le nom ne peut pas etre vide."],
        ["Âge hors bornes (150)", "ValueError", "L'age doit etre un entier entre 3 et 100."],
        ["Note > 20", "ValueError", "La note doit etre comprise entre 0 et 20."],
        ["Matière vide", "ValueError", "La matiere ne peut pas etre vide."],
        ["Professeur sans matière", "ValueError", "...au moins une matiere."],
        ["Doublon dans l’école", "ValueError", "Rima Harrath existe deja."],
        ["Type non-Personne", "TypeError", "Seules des personnes peuvent ..."],
    ]
    table(c, 490, 96, [122, 66, 258], rows, size=8.3, row_h=23)

    card(c, 48, 252, 420, 78, fill=SOFT, shadow=False)
    txt(c, 70, 264, "Vérification HTTP réelle", "DJB", 9, RED)
    txt(c, 70, 282, "POST /ajouter/etudiant   →   303", "DJM", 8.6, INK)
    txt(c, 70, 298, "/ajouter?erreur=Erreur+%3A+", "DJM", 8.6, MUTED)
    txt(c, 70, 314, "Rima+Harrath+existe+deja.", "DJM", 8.6, MUTED)

    card(c, 48, 346, 420, 146, fill=PAPER, shadow=False, accent=AMBER)
    txt(c, 72, 360, "Principe", "DJB", 9, AMBER)
    para(c, 72, 378, 350,
         "Une erreur n’est jamais ignorée ni corrigée en silence : elle est "
         "<b>levée</b> par le modèle, <b>capturée</b> par la couche web, puis "
         "<b>présentée</b> à l’utilisateur. Le modèle reste utilisable par "
         "n’importe quelle interface, web ou console.",
         size=9.2, color=INK, leading=14.5)

    code(c, 490, 292, 422, [
        "try:",
        "    ecole.ajouter_personne(Etudiant(nom, age))",
        "    return rediriger(\"/ajouter\", succes=...)",
        "except (ValueError, TypeError) as erreur:",
        "    return rediriger(\"/ajouter\",",
        "                     erreur=f\"Erreur : {erreur}\")",
        "",
        "# le message repart dans l'URL (?erreur=...)",
    ], size=8.4, title="app.py · route POST /ajouter/etudiant")

    txt(c, 490, 468, "→ L’utilisateur lit le message, l’application continue de fonctionner.",
        "DJ", 8.6, MUTED)


# --------------------------------------------------------------------- #
#  16 — Strategie de test
# --------------------------------------------------------------------- #

def slide_tests(c):
    chrome(c, 16, "Stratégie de test", kicker="04 · Tests & exécution", accent=PURPLE)

    stats = [("24", "tests unitaires", "sur le modèle objet", BLUE),
             ("12", "tests d’intégration", "sur les routes web", TEAL),
             ("36", "tests au total", "0 échec", GREEN)]
    x = 48
    for valeur, titre, sous, color in stats:
        card(c, x, 100, 276, 86, fill=PAPER, accent=color)
        txt(c, x + 22, 112, valeur, "DJB", 30, color)
        txt(c, x + 78, 124, titre, "DJB", 10.2, NAVY)
        txt(c, x + 78, 144, sous, "DJ", 8.6, MUTED)
        x += 294

    rows = [
        ["Concept vérifié", "Exemple de test", "Résultat"],
        ["Classe et objet", "test_creation_objet_personne", "PASSED"],
        ["Héritage", "test_etudiant_et_professeur_heritent_de_personne", "PASSED"],
        ["Encapsulation", "test_listes_exposees_en_lecture_seule", "PASSED"],
        ["Polymorphisme", "test_str_est_redefini_dans_chaque_classe", "PASSED"],
        ["Contrôle d’erreur", "test_personne_leve_value_error  (5 cas)", "PASSED"],
        ["Règles de l’école", "test_ecole_refuse_un_doublon_et_une_suppression_inconnue", "PASSED"],
        ["Moyennes", "test_moyenne_et_meilleur_etudiant", "PASSED"],
        ["Pages web", "test_tableau_de_bord", "PASSED"],
        ["Erreurs web", "test_note_hors_bornes_affiche_une_erreur", "PASSED"],
    ]
    table(c, 48, 200, [172, 548, 144], rows, size=8.6, row_h=23)

    txt(c, 48, 470, "Outils : pytest (asserts, tests paramétrés) et "
        "fastapi.testclient pour interroger l’application sans navigateur.",
        "DJ", 8.8, MUTED)
    txt(c, 48, 486, "Les 36 tests s’exécutent en moins d’une seconde : "
        "ils peuvent tourner à chaque modification du code.", "DJ", 8.8, MUTED)


# --------------------------------------------------------------------- #
#  17 — Execution des tests
# --------------------------------------------------------------------- #

def slide_execution_tests(c):
    chrome(c, 17, "Exécution des tests", kicker="04 · Tests & exécution", accent=GREEN)

    lignes = [
        "$ python -m pytest -v",
        "collecting ... collected 36 items",
        "",
        "tests/test_app.py::test_tableau_de_bord PASSED",
        "tests/test_app.py::test_page_mes_notes PASSED",
        "tests/test_app.py::test_ajout_etudiant_doublon_aff... PASSED",
        "tests/test_app.py::test_note_hors_bornes_affiche... PASSED",
        "tests/test_app.py::test_etudiant_introuvable... PASSED",
        "tests/test_entities.py::test_creation_objet_personne PASSED",
        "tests/test_entities.py::test_listes_exposees... PASSED",
        "tests/test_entities.py::test_etudiant_et_professe... PASSED",
        "tests/test_entities.py::test_str_est_redefini... PASSED",
        "tests/test_entities.py::test_note_hors_bornes... PASSED",
        "",
        "======== 36 passed, 1 warning in 0.37s ========",
    ]
    terminal(c, 48, 100, 560, lignes, title="gestion_ecole_RimaHarrath")

    card(c, 48, 380, 560, 112, fill=PAPER, shadow=False, accent=GREEN)
    txt(c, 72, 392, "Comment lire cette sortie", "DJB", 9.5, NAVY)
    bullets(c, 72, 410, 508, [
        "<b>PASSED</b> : le comportement attendu est vérifié (une assertion par test).",
        "<b>36 passed</b> : aucun échec, aucune erreur — la ligne finale le résume.",
        "Un test en échec affiche le fichier, la ligne et la valeur fautive.",
    ], size=8.9, leading=13, gap=2, dot=GREEN)

    card(c, 632, 100, 280, 128, fill=HexColor("#EAF8F1"), stroke=HexColor("#BFE8D5"))
    txt(c, 656, 114, "36 / 36", "DJB", 30, GREEN)
    txt(c, 656, 152, "tests réussis", "DJB", 12, NAVY)
    txt(c, 656, 172, "0 échec  ·  0,37 s", "DJ", 9.5, MUTED)
    txt(c, 656, 194, "pytest 9.2 · Python 3.11", "DJ", 8.5, FAINT)

    card(c, 632, 244, 280, 148, fill=PAPER)
    txt(c, 656, 258, "Reproduire", "DJB", 11, NAVY)
    txt(c, 656, 280, "pip install pytest", "DJM", 9, INK)
    txt(c, 656, 298, "python -m pytest -v", "DJM", 9, INK)
    txt(c, 656, 316, "python -m pytest -v \\", "DJM", 9, INK)
    txt(c, 656, 334, "    tests/test_entities.py", "DJM", 9, MUTED)
    para(c, 656, 356, 240,
         "Résultats complets archivés dans "
         "<font face='DJM' size='8'>docs/resultats_pytest.txt</font>.",
         size=8.6, color=MUTED, leading=12.5)

    card(c, 632, 408, 280, 80, fill=SOFT, shadow=False)
    txt(c, 656, 420, "Ce que les tests prouvent", "DJB", 9.2, NAVY)
    para(c, 656, 438, 240,
         "Héritage, encapsulation et polymorphisme fonctionnent — et les erreurs "
         "sont bien levées.", size=8.6, color=INK, leading=12.5)


# --------------------------------------------------------------------- #
#  18 — Execution de l'application
# --------------------------------------------------------------------- #

def slide_execution_app(c):
    chrome(c, 18, "Exécution de l’application", kicker="04 · Tests & exécution", accent=GREEN)

    lignes = [
        "$ python app.py",
        "Gestion Ecole : ouvrez http://localhost:8000",
        "INFO:     Application startup complete.",
        "",
        "GET  /                       200",
        "GET  /mes-notes              200",
        "GET  /etudiants              200",
        "GET  /professeurs            200",
        "GET  /ajouter                200",
        "GET  /docs                   200",
        "GET  /static/css/style.css   200",
        "POST /ajouter/etudiant       303",
    ]
    terminal(c, 48, 100, 540, lignes, title="terminal", size=8.6)

    code(c, 48, 306, 540, [
        "Moyenne generale : 16.42/20",
        "Meilleur etudiant: Sarah Ben Ahmed - 17.50/20",
        "Doublon refuse    : Rima Harrath existe deja.",
    ], size=8.6, title="sortie console · demo_poo.py")

    card(c, 612, 100, 300, 132, fill=SOFT, accent=GREEN)
    txt(c, 634, 114, "Vérifié en direct", "DJB", 10.5, NAVY)
    para(c, 634, 136, 258,
         "Les 8 pages répondent <b>200</b> : le modèle objet alimente bien "
         "l’interface. Un doublon renvoie <b>303</b> avec un message d’erreur "
         "dans l’URL, pas une page d’exception.",
         size=9, color=INK, leading=13.5)

    card(c, 612, 246, 300, 120, fill=PAPER)
    txt(c, 634, 258, "3 façons d’utiliser le projet", "DJB", 9.6, NAVY)
    bullets(c, 634, 278, 258, [
        "Site web : <font face='DJM' size='8'>python app.py</font>",
        "Console : <font face='DJM' size='8'>python gestion_ecole.py</font>",
        "Démo POO : <font face='DJM' size='8'>python demo_poo.py</font>",
    ], size=8.7, leading=12, gap=4, dot=GREEN)

    card(c, 612, 380, 300, 112, fill=PAPER)
    txt(c, 634, 392, "Documentation de l’API", "DJB", 9.6, NAVY)
    para(c, 634, 410, 258,
         "<font face='DJM' size='8'>http://localhost:8000/docs</font> : FastAPI génère "
         "la documentation interactive des routes, utilisable pendant la démonstration.",
         size=8.6, color=INK, leading=12.5)

    card(c, 48, 404, 540, 88, fill=PAPER, shadow=False, accent=BLUE)
    txt(c, 72, 416, "Scénario de démonstration", "DJB", 9, BLUE)
    para(c, 72, 434, 496,
         "L’application est lancée depuis le terminal, puis parcourue dans le "
         "navigateur : tableau de bord, notes de Rima Harrath, répertoires, ajout "
         "d’une note, tentative d’ajout en double (message d’erreur) et suppression.",
         size=8.8, color=INK, leading=13.5)


# --------------------------------------------------------------------- #
#  19 — Bilan
# --------------------------------------------------------------------- #

def slide_bilan(c):
    chrome(c, 19, "Bilan & perspectives", kicker="Conclusion", accent=AMBER)

    card(c, 48, 100, 424, 216, fill=SOFT, accent=GREEN)
    txt(c, 72, 118, "Ce que le projet m’a apporté", "DJB", 12.5, NAVY)
    bullets(c, 72, 144, 376, [
        "Concevoir un <b>modèle objet cohérent</b> avant l’interface.",
        "Utiliser l’<b>héritage</b> pour éviter la duplication.",
        "Protéger les données par l’<b>encapsulation</b>.",
        "Faire varier les comportements sans changer les appels "
        "(<b>polymorphisme</b>).",
        "Traiter les erreurs <b>au bon niveau</b>.",
        "Écrire des <b>tests</b> qui prouvent le comportement.",
    ], size=9.8, leading=14, gap=5, dot=GREEN)

    card(c, 488, 100, 424, 216, fill=SOFT, accent=BLUE)
    txt(c, 512, 118, "Perspectives", "DJB", 12.5, NAVY)
    bullets(c, 512, 144, 376, [
        "Persistance réelle des données (<b>SQLite</b> + ORM).",
        "Authentification et rôles (étudiant, professeur, administration).",
        "Gestion des <b>coefficients</b> et des trimestres.",
        "Export des bulletins en <b>PDF</b>.",
        "Déploiement en ligne et base de tests élargie.",
    ], size=9.8, leading=14, gap=5, dot=BLUE)

    card(c, 48, 336, 864, 148, fill=NAVY, stroke=NAVY, shadow=False)
    txt(c, 76, 354, "RIMA HARRATH", "DJB", 22, PAPER)
    txt(c, 76, 392, "Module Programmation Orientée Objet  ·  Projet Gestion d’École",
        "DJ", 10.5, HexColor("#A9BECD"))
    txt(c, 76, 416, "Merci de votre attention", "DJB", 12.5, AMBER)
    txt(c, 76, 442, "Application, tests et documentation disponibles dans le dépôt du projet.",
        "DJ", 9, HexColor("#7E94A6"))
    txt(c, 880, 366, "19", "DJB", 46, HexColor("#24445F"), "r")


# --------------------------------------------------------------------- #
#  Generation
# --------------------------------------------------------------------- #

def main():
    c = canvas.Canvas(str(SORTIE), pagesize=(W, H))
    c.setTitle("Gestion d’École — Projet Programmation Orientée Objet — Rima Harrath")
    c.setAuthor("Rima Harrath")
    c.setSubject("Présentation du projet Gestion d’École (POO, UML, tests)")
    c.setCreator("docs/generate_presentation.py")

    slides = [
        slide_titre,
        slide_sommaire,
        lambda c: section(c, "01", "Présentation du projet",
                          "Le contexte, les objectifs, les fonctionnalités et "
                          "l’architecture en trois couches de l’application.", AMBER,
                          ["Contexte", "Objectifs", "Fonctionnalités", "Architecture"]),
        slide_presentation,
        slide_architecture,
        lambda c: section(c, "02", "Diagramme UML",
                          "Le diagramme de classes du modèle objet, puis la lecture "
                          "des relations : héritage, composition, visibilité.", BLUE,
                          ["Diagramme de classes", "Héritage", "Composition",
                           "Visibilité"]),
        slide_uml,
        slide_lecture_uml,
        lambda c: section(c, "03", "Explication des concepts",
                          "Classe et objet, héritage, encapsulation, polymorphisme "
                          "et contrôle d’erreur — illustrés par le code du projet.", TEAL,
                          ["Classe & objet", "Héritage", "Encapsulation",
                           "Polymorphisme", "Contrôle d’erreur"]),
        slide_classe_objet,
        slide_heritage,
        slide_encapsulation,
        slide_polymorphisme,
        slide_erreurs,
        lambda c: section(c, "04", "Tests & exécution",
                          "Une stratégie de test en deux niveaux, 36 tests automatisés "
                          "et les résultats réels d’exécution.", PURPLE,
                          ["Stratégie de test", "36 tests", "Résultats",
                           "Application"]),
        slide_tests,
        slide_execution_tests,
        slide_execution_app,
        slide_bilan,
    ]

    assert len(slides) == TOTAL_SLIDES, (len(slides), TOTAL_SLIDES)

    for fonction in slides:
        fonction(c)
        c.showPage()

    c.save()
    print(f"PDF genere : {SORTIE}")


if __name__ == "__main__":
    main()
