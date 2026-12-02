"""Afbeeldingen uit de hoofdinhoud van een pagina, met hun plek in de opgeslagen tekst.

Gebruikt door crawl.py (bij een nieuwe crawl) en add_images.py (verrijken van het bestaande
corpus). Net als "lists" krijgt elke pagina een veld met tekstposities:

    "images": [[src, alt, pos], ...]

src is een absolute URL, alt de alternatieve tekst (die de app ook als onderschrift toont) en pos
het teken in "text" waarna de afbeelding staat: het einde van de laatste tekstregel vóór de
afbeelding. De app zet de afbeelding daar in de bronweergave, en toont hem bij een antwoord als
het citaat onder hetzelfde kopje staat (bijvoorbeeld de kaart bij een reisadvies).

Overgeslagen: pictogrammen (svg), afbeeldingen zonder alt-tekst die kleiner zijn dan MIN_BREED
pixels, en dubbele bronnen. Een afbeelding waarvan de plek niet in de tekst terug te vinden is,
valt weg: liever geen afbeelding dan een op de verkeerde plek.
"""
import re
from urllib.parse import urljoin, urlsplit, urlunsplit, parse_qsl, urlencode

BASE = "https://www.nederlandwereldwijd.nl"
MIN_BREED = 200
# Cache-buster van de kaarten bij reisadviezen ("&t=1785920659126"): weglaten, dan haalt de
# browser altijd de actuele kaart op in plaats van de versie van het moment van crawlen.
WEG_PARAMS = {"t"}


def _schone_src(src: str) -> str:
    src = urljoin(BASE + "/", src.strip())
    deel = urlsplit(src)
    q = [(k, v) for k, v in parse_qsl(deel.query, keep_blank_values=True) if k not in WEG_PARAMS]
    return urlunsplit((deel.scheme, deel.netloc, deel.path, urlencode(q), ""))


def _bruikbaar(img) -> bool:
    src = (img.get("src") or img.get("data-src") or "").strip()
    if not src or src.startswith("data:") or src.lower().split("?")[0].endswith(".svg"):
        return False
    alt = (img.get("alt") or "").strip()
    try:
        breed = int(img.get("width") or 0)
    except ValueError:
        breed = 0
    return bool(alt) or breed >= MIN_BREED


def _tekst_ervoor(img, main) -> str:
    """De laatste niet-lege tekstregel vóór de afbeelding, binnen de hoofdinhoud."""
    for s in img.find_all_previous(string=True):
        if main not in s.parents:
            break
        regel = " ".join(s.split())
        if regel:
            return regel
    return ""


def beelden(main, text: str) -> list:
    """[[src, alt, pos], ...] voor de afbeeldingen in main, met pos als offset in text."""
    uit, gezien = [], set()
    if main is None or not text:
        return uit
    for img in main.find_all("img"):
        if not _bruikbaar(img):
            continue
        src = _schone_src(img.get("src") or img.get("data-src"))
        if src in gezien:
            continue
        anker = _tekst_ervoor(img, main)
        if anker:
            # De site breekt zinnen soms over regels af ("Meld u aan\n voor de ..."): zoek de
            # woorden met willekeurige witruimte ertussen. Komt het anker vaker voor, dan telt
            # de eerste treffer na de vorige afbeelding.
            patroon = re.compile(r"\s+".join(re.escape(w) for w in anker.split()))
            na = uit[-1][2] if uit else 0
            m = patroon.search(text, na) or patroon.search(text)
            if not m:
                continue
            pos = m.end()
        else:
            pos = 0  # helemaal bovenaan de inhoud
        gezien.add(src)
        uit.append([src, " ".join((img.get("alt") or "").split()), pos])
    return uit
