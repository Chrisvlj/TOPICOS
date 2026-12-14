"""Genera las fuentes SVG de las ilustraciones de producto para VulnStore.

Uso:
    python scripts/generate_product_art.py
    python scripts/build_product_webp.py

Las fuentes se guardan en scripts/art_sources/. El runtime usa los WebP
generados en app/static/img/products/.
Cada producto tiene una vista completa (n-1.svg) y un recorte de detalle
(n-2.svg) que reutiliza el mismo dibujo con otro viewBox.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent / "art_sources"
INK = "#0A0A0A"
CREAM = "#FFF9F1"
PEACH = "#FFE8D4"
ORANGE = "#FF5A1F"
PINK = "#FF4F87"
LIME = "#C6F135"
BUTTER = "#FFE66D"
POOL = "#9DD9FF"
BLUSH = "#FFB7D5"
LILAC = "#D9D2FF"
GREY = "#DCE2E8"
GREY_DARK = "#8B949E"


def frame(bg: str, title: str, desc: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900" width="1200" height="900" role="img" aria-labelledby="title desc">
  <title id="title">{escape(title)}</title>
  <desc id="desc">{escape(desc)}</desc>
  <rect width="1200" height="900" fill="{bg}"/>
  <defs>
    <pattern id="dots" width="38" height="38" patternUnits="userSpaceOnUse">
      <circle cx="3" cy="3" r="3" fill="{INK}" opacity=".13"/>
    </pattern>
  </defs>
  <rect width="1200" height="900" fill="url(#dots)"/>
  {body}
</svg>
'''


def decor() -> str:
    return f'''
  <g fill="{INK}">
    <path d="M108 156 l14 34 34 14 -34 14 -14 34 -14 -34 -34 -14 34 -14z"/>
    <path d="M1042 96 l9 22 22 9 -22 9 -9 22 -9 -22 -22 -9 22 -9z"/>
    <circle cx="1080" cy="214" r="13"/>
    <circle cx="150" cy="790" r="10"/>
    <circle cx="1010" cy="792" r="16"/>
  </g>
  <g fill="none" stroke="{INK}" stroke-width="7" stroke-dasharray="12 16" stroke-linecap="round">
    <path d="M96 730 H250"/>
    <path d="M950 770 H1100"/>
  </g>
'''


def keyboard() -> str:
    keys = []
    tones = [ORANGE, LIME, PINK, BUTTER, CREAM]
    for row in range(4):
        y = 392 + row * 48
        if row < 3:
            count = 14 - row
            start = 282 + row * 14
            for col in range(count):
                x = start + col * 46
                fill = CREAM
                if (row, col) in {(0, 0), (1, 12), (2, 5)}:
                    fill = tones[(row + col) % 3]
                keys.append(
                    f'<rect x="{x}" y="{y}" width="38" height="34" rx="8" '
                    f'fill="{fill}" stroke="{INK}" stroke-width="5"/>'
                )
        else:
            for col in range(4):
                keys.append(
                    f'<rect x="{282 + col * 46}" y="{y}" width="38" height="34" rx="8" '
                    f'fill="{CREAM}" stroke="{INK}" stroke-width="5"/>'
                )
            keys.append(
                f'<rect x="476" y="{y}" width="196" height="34" rx="12" '
                f'fill="{BUTTER}" stroke="{INK}" stroke-width="5"/>'
            )
            for col in range(4):
                keys.append(
                    f'<rect x="{700 + col * 46}" y="{y}" width="38" height="34" rx="8" '
                    f'fill="{CREAM}" stroke="{INK}" stroke-width="5"/>'
                )
    keys_svg = "\n      ".join(keys)
    return frame(
        BUTTER,
        "Teclado mecánico compacto",
        "Ilustración vectorial de un teclado mecánico compacto con teclas cream y acentos naranja, lima y rosa.",
        f'''
  <g transform="rotate(-4 600 450)">
    <rect x="242" y="354" width="760" height="300" rx="42" fill="{INK}"/>
    <rect x="220" y="330" width="760" height="300" rx="42" fill="#202020" stroke="{INK}" stroke-width="12"/>
    <rect x="250" y="360" width="700" height="240" rx="28" fill="{CREAM}" stroke="{INK}" stroke-width="10"/>
    <g>
      {keys_svg}
    </g>
    <circle cx="928" cy="378" r="8" fill="{LIME}" stroke="{INK}" stroke-width="5"/>
    <circle cx="900" cy="378" r="8" fill="{ORANGE}" stroke="{INK}" stroke-width="5"/>
    <path d="M980 392 C 1060 380 1084 314 1140 330" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
    <path d="M1030 348 c -22 28 26 36 4 64 c -22 28 26 36 4 64" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
  </g>
  <g transform="rotate(-10 996 738)">
    <rect x="940" y="700" width="112" height="76" rx="14" fill="{LIME}" stroke="{INK}" stroke-width="8"/>
    <path d="M974 738 l12 16 24 -34" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  {decor()}
''',
    )


def mouse() -> str:
    body = "M600 244 C 722 244 766 326 766 420 L 766 566 C 766 678 692 742 600 742 C 508 742 434 678 434 566 L 434 420 C 434 326 478 244 600 244 Z"
    return frame(
        POOL,
        "Mouse inalámbrico ergonómico",
        "Ilustración vectorial de un mouse inalámbrico ergonómico color cream con rueda naranja.",
        f'''
  <path d="{body}" transform="translate(24 26)" fill="{INK}"/>
  <g transform="rotate(-5 600 500)">
    <path d="{body}" fill="{CREAM}" stroke="{INK}" stroke-width="12"/>
    <path d="M600 262 V 468" fill="none" stroke="{INK}" stroke-width="8"/>
    <rect x="582" y="310" width="36" height="92" rx="18" fill="{ORANGE}" stroke="{INK}" stroke-width="8"/>
    <path d="M592 330 V 382 M608 330 V 382" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <rect x="438" y="376" width="34" height="58" rx="14" fill="{LIME}" stroke="{INK}" stroke-width="7"/>
    <rect x="438" y="448" width="34" height="70" rx="14" fill="{PINK}" stroke="{INK}" stroke-width="7"/>
    <g fill="{INK}">
      <circle cx="600" cy="570" r="8"/>
      <circle cx="600" cy="600" r="8"/>
      <circle cx="600" cy="630" r="8"/>
    </g>
    <path d="M470 600 C 500 690 560 710 600 712" fill="none" stroke="{POOL}" stroke-width="12" stroke-linecap="round"/>
  </g>
  <g transform="translate(884 236) rotate(12)">
    <rect x="0" y="0" width="74" height="38" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="8"/>
    <rect x="54" y="9" width="12" height="20" rx="6" fill="{INK}"/>
    <path d="M18 -8 C 4 -34 -18 -18 -8 2" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
  </g>
  <path d="M230 630 C 170 520 252 400 360 370" fill="none" stroke="{INK}" stroke-width="7" stroke-dasharray="14 18" stroke-linecap="round"/>
  <g transform="rotate(8 930 690)">
    <circle cx="930" cy="690" r="56" fill="{BUTTER}" stroke="{INK}" stroke-width="9"/>
    <path d="M930 654 l10 25 25 10 -25 10 -10 25 -10 -25 -25 -10 25 -10z" fill="{INK}"/>
  </g>
  {decor()}
''',
    )


def monitor() -> str:
    return frame(
        BLUSH,
        "Monitor de 24 pulgadas",
        "Ilustración vectorial de un monitor de escritorio con pantalla abstracta y soporte minimalista.",
        f'''
  <rect x="244" y="238" width="760" height="438" rx="28" fill="{INK}"/>
  <rect x="220" y="214" width="760" height="438" rx="28" fill="{INK}" stroke="{INK}" stroke-width="12"/>
  <rect x="248" y="242" width="704" height="382" rx="14" fill="#151515"/>
  <defs>
    <clipPath id="screenClip">
      <rect x="248" y="242" width="704" height="382" rx="14"/>
    </clipPath>
  </defs>
  <g clip-path="url(#screenClip)">
    <rect x="270" y="264" width="148" height="338" fill="{PEACH}"/>
    <rect x="438" y="264" width="492" height="46" rx="10" fill="{POOL}"/>
    <rect x="438" y="334" width="144" height="132" rx="12" fill="{BUTTER}" stroke="{INK}" stroke-width="7"/>
    <rect x="602" y="334" width="144" height="132" rx="12" fill="{LIME}" stroke="{INK}" stroke-width="7"/>
    <rect x="766" y="334" width="144" height="132" rx="12" fill="{PINK}" stroke="{INK}" stroke-width="7"/>
    <rect x="438" y="500" width="180" height="40" rx="20" fill="{ORANGE}" stroke="{INK}" stroke-width="7"/>
    <g fill="{INK}">
      <rect x="458" y="520" width="94" height="9" rx="4"/>
      <rect x="438" y="570" width="320" height="10" rx="5"/>
      <rect x="438" y="594" width="250" height="10" rx="5"/>
      <circle cx="310" cy="304" r="18"/>
      <rect x="286" y="344" width="112" height="12" rx="6"/>
      <rect x="286" y="372" width="82" height="12" rx="6"/>
      <rect x="286" y="420" width="104" height="12" rx="6"/>
      <rect x="286" y="448" width="70" height="12" rx="6"/>
    </g>
    <path d="M330 500 l36 66 34 -66" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="894" cy="289" r="9" fill="{ORANGE}"/>
  </g>
  <rect x="566" y="650" width="68" height="96" rx="12" fill="{GREY}" stroke="{INK}" stroke-width="10"/>
  <rect x="452" y="736" width="296" height="44" rx="22" fill="{GREY}" stroke="{INK}" stroke-width="10"/>
  <path d="M828 760 l-30 64" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
  <g fill="{INK}">
    <path d="M974 154 l16 40 40 16 -40 16 -16 40 -16 -40 -40 -16 40 -16z"/>
    <circle cx="900" cy="160" r="10"/>
  </g>
  {decor()}
''',
    )


def headphones() -> str:
    headband = "M 372 500 C 372 218 828 218 828 500"
    return frame(
        LIME,
        "Auriculares studio",
        "Ilustración vectorial de auriculares de estudio negros con almohadillas cream y acentos naranja.",
        f'''
  <g transform="translate(24 28)">
    <path d="{headband}" fill="none" stroke="{INK}" stroke-width="66" stroke-linecap="round"/>
    <rect x="704" y="470" width="190" height="250" rx="74" fill="{INK}" transform="rotate(8 799 595)"/>
    <rect x="282" y="470" width="190" height="250" rx="74" fill="{INK}" transform="rotate(-8 377 595)"/>
  </g>
  <g>
    <path d="{headband}" fill="none" stroke="{INK}" stroke-width="64" stroke-linecap="round"/>
    <path d="{headband}" fill="none" stroke="{CREAM}" stroke-width="34" stroke-linecap="round"/>
    <rect x="700" y="456" width="190" height="250" rx="74" fill="{INK}" stroke="{INK}" stroke-width="12" transform="rotate(8 795 581)"/>
    <rect x="722" y="486" width="146" height="190" rx="58" fill="{CREAM}" stroke="{INK}" stroke-width="8" transform="rotate(8 795 581)"/>
    <rect x="278" y="456" width="190" height="250" rx="74" fill="{INK}" stroke="{INK}" stroke-width="12" transform="rotate(-8 373 581)"/>
    <rect x="300" y="486" width="146" height="190" rx="58" fill="{CREAM}" stroke="{INK}" stroke-width="8" transform="rotate(-8 373 581)"/>
    <circle cx="795" cy="581" r="30" fill="{ORANGE}" stroke="{INK}" stroke-width="8"/>
    <circle cx="373" cy="581" r="30" fill="{ORANGE}" stroke="{INK}" stroke-width="8"/>
    <path d="M392 700 C 392 804 470 844 560 850" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
    <rect x="544" y="826" width="34" height="52" rx="12" fill="{INK}" stroke="{INK}" stroke-width="6"/>
  </g>
  <g transform="rotate(-7 900 730)">
    <rect x="846" y="690" width="108" height="82" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="9"/>
    <path d="M870 718 h24 M870 736 h42" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
    <path d="M916 690 v82" stroke="{INK}" stroke-width="8"/>
  </g>
  {decor()}
''',
    )


def hub() -> str:
    return frame(
        PEACH,
        "Hub USB-C de aluminio",
        "Ilustración vectorial de un hub USB-C compacto con puertos HDMI, USB-A, USB-C y lector de tarjetas.",
        f'''
  <g transform="rotate(-4 600 470)">
    <rect x="314" y="374" width="600" height="220" rx="40" fill="{INK}"/>
    <rect x="292" y="350" width="600" height="220" rx="40" fill="{GREY}" stroke="{INK}" stroke-width="12"/>
    <rect x="316" y="374" width="552" height="34" rx="17" fill="#F4F7FA" opacity=".75"/>
    <g>
      <rect x="356" y="444" width="102" height="46" rx="7" fill="{INK}"/>
      <rect x="368" y="458" width="52" height="18" rx="4" fill="{POOL}"/>
      <rect x="482" y="444" width="102" height="46" rx="7" fill="{INK}"/>
      <rect x="494" y="458" width="52" height="18" rx="4" fill="{POOL}"/>
      <rect x="606" y="452" width="64" height="30" rx="15" fill="{INK}"/>
      <rect x="614" y="461" width="48" height="12" rx="6" fill="{CREAM}"/>
      <path d="M694 444 H 786 L 774 490 H 706 Z" fill="{INK}"/>
      <rect x="710" y="454" width="60" height="22" rx="4" fill="{CREAM}"/>
      <rect x="808" y="452" width="66" height="28" rx="5" fill="{INK}"/>
      <rect x="818" y="462" width="46" height="8" rx="3" fill="{CREAM}"/>
    </g>
    <g transform="rotate(-5 798 404)">
      <rect x="758" y="374" width="82" height="56" rx="10" fill="{LIME}" stroke="{INK}" stroke-width="8"/>
      <path d="M792 392 l10 14 10 -22" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    <path d="M292 462 C 220 462 190 536 142 548" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>
    <path d="M292 462 C 220 462 190 536 142 548" fill="none" stroke="{CREAM}" stroke-width="7" stroke-linecap="round" stroke-dasharray="7 10"/>
    <g transform="rotate(-18 126 566)">
      <rect x="86" y="540" width="82" height="50" rx="16" fill="{INK}"/>
      <rect x="94" y="550" width="54" height="30" rx="10" fill="{CREAM}"/>
    </g>
  </g>
  <g fill="{INK}">
    <circle cx="972" cy="690" r="14"/>
    <path d="M146 282 l12 30 30 12 -30 12 -12 30 -12 -30 -30 -12 30 -12z"/>
  </g>
  {decor()}
''',
    )


def lamp() -> str:
    return frame(
        LILAC,
        "Lámpara de escritorio articulada",
        "Ilustración vectorial de una lámpara de escritorio con brazos articulados, pantalla naranja y luz cálida.",
        f'''
  <path d="M 742 430 L 980 796 L 540 796 Z" fill="{BUTTER}" opacity=".55"/>
  <path d="M 742 430 L 980 796 M 742 430 L 540 796" fill="none" stroke="{INK}" stroke-width="5" stroke-dasharray="12 16" stroke-linecap="round"/>
  <rect x="454" y="720" width="296" height="48" rx="24" fill="{INK}" transform="translate(22 18)"/>
  <rect x="454" y="720" width="296" height="48" rx="24" fill="{CREAM}" stroke="{INK}" stroke-width="12"/>
  <path d="M602 722 V 512" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>
  <path d="M602 722 V 512" stroke="{CREAM}" stroke-width="11" stroke-linecap="round"/>
  <path d="M602 512 L 754 342" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>
  <path d="M602 512 L 754 342" stroke="{CREAM}" stroke-width="11" stroke-linecap="round"/>
  <circle cx="602" cy="512" r="34" fill="{ORANGE}" stroke="{INK}" stroke-width="11"/>
  <circle cx="602" cy="512" r="11" fill="{INK}"/>
  <circle cx="754" cy="342" r="30" fill="{POOL}" stroke="{INK}" stroke-width="11"/>
  <circle cx="754" cy="342" r="9" fill="{INK}"/>
  <g transform="translate(22 20)">
    <path d="M 722 268 H 906 L 858 446 H 766 Z" fill="{INK}"/>
  </g>
  <path d="M 722 268 H 906 L 858 446 H 766 Z" fill="{ORANGE}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <path d="M 770 430 H 852 L 838 446 H 784 Z" fill="{BUTTER}" stroke="{INK}" stroke-width="8"/>
  <path d="M 742 470 l -28 52 M 786 470 l 0 58 M 830 470 l 28 52" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-dasharray="8 12"/>
  <path d="M 470 742 C 380 760 360 820 320 836" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
  <g fill="{INK}">
    <path d="M 250 250 l 14 34 34 14 -34 14 -14 34 -14 -34 -34 -14 34 -14z"/>
    <circle cx="964" cy="206" r="14"/>
    <circle cx="324" cy="166" r="9"/>
  </g>
  {decor()}
''',
    )


def placeholder() -> str:
    return frame(
        CREAM,
        "Imagen de referencia",
        "Ilustración vectorial de una caja de producto genérica para productos sin imagen asignada.",
        f'''
  <rect x="92" y="92" width="1016" height="716" rx="24" fill="none" stroke="{INK}" stroke-width="9" stroke-dasharray="20 18"/>
  <path d="M 300 590 L 600 470 L 900 590 L 900 770 L 600 880 L 300 770 Z" fill="{BUTTER}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <path d="M 300 590 L 600 710 L 900 590" fill="none" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <path d="M 600 710 V 880" fill="none" stroke="{INK}" stroke-width="12"/>
  <path d="M 300 590 L 450 520 L 750 640 L 600 710 Z" fill="{ORANGE}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <path d="M 750 640 L 900 590 M 750 640 V 800" fill="none" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <path d="M 560 330 C 560 260 680 250 700 330 C 716 396 620 406 620 454" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>
  <circle cx="620" cy="500" r="20" fill="{INK}"/>
  <g transform="rotate(-9 900 240)">
    <rect x="838" y="198" width="124" height="76" rx="12" fill="{LIME}" stroke="{INK}" stroke-width="8"/>
    <path d="M870 236 l12 16 24 -34" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  {decor()}
''',
    )


PRODUCTS = {
    "keyboard": (keyboard(), (380, 340, 520, 390)),
    "mouse": (mouse(), (400, 270, 500, 375)),
    "monitor": (monitor(), (380, 300, 560, 420)),
    "headphones": (headphones(), (300, 390, 480, 360)),
    "hub": (hub(), (400, 400, 480, 360)),
    "lamp": (lamp(), (580, 250, 480, 360)),
}


def detail_svg(svg: str, crop: tuple[int, int, int, int]) -> str:
    x, y, w, h = crop
    svg = svg.replace('viewBox="0 0 1200 900"', f'viewBox="{x} {y} {w} {h}"')
    svg = svg.replace("<title id=\"title\">", "<title id=\"title\">Detalle · ", 1)
    svg = svg.replace("Ilustración vectorial", "Detalle de la ilustración vectorial", 1)
    return svg


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (svg, crop) in PRODUCTS.items():
        (OUT / f"{name}-1.svg").write_text(svg, encoding="utf-8")
        (OUT / f"{name}-2.svg").write_text(detail_svg(svg, crop), encoding="utf-8")
    (OUT / "placeholder.svg").write_text(placeholder(), encoding="utf-8")
    files = sorted(OUT.glob("*.svg"))
    print(f"Generados {len(files)} SVG en {OUT}")
    for path in files:
        print(f"  {path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
