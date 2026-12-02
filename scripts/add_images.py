#!/usr/bin/env python3
"""Verrijkt het bestaande corpus.json met de AFBEELDINGEN per pagina (zie beelden.py).

Net als add_lists.py blijven de pagina's IN VOLGORDE staan en blijven url/title/desc/text
ONGEWIJZIGD, zodat bm25.bin en de embeddings blijven kloppen. Er komt alleen een veld "images"
bij. Pagina's die nu niet op te halen zijn krijgen GEEN veld; een lege lijst betekent
"gecontroleerd, geen afbeeldingen".

Gebruik:
  python scripts/add_images.py            hele corpus (daarna: node scripts/split_corpus.mjs)
  python scripts/add_images.py 50         alleen de eerste 50 pagina's (testrun)
  python scripts/add_images.py --url https://www.nederlandwereldwijd.nl/reisadvies/spanje
                                          één pagina ophalen en het resultaat tonen, zonder
                                          het corpus te wijzigen
"""
import asyncio
import json
import sys
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from beelden import beelden  # noqa: E402

CORPUS = Path(__file__).resolve().parent.parent / "docs" / "data" / "corpus.json"
CONCURRENCY = 10
HEADERS = {"User-Agent": "VoorlichterBot/1.0 (testomgeving; contact via klantcontactcentrum)"}


def hoofdinhoud(html: str):
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer"]):
        tag.decompose()
    return soup.find("main") or soup.find("article") or soup.body


async def een_url(url: str):
    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True) as client:
        r = await client.get(url, timeout=25)
        r.raise_for_status()
    main = hoofdinhoud(r.text)
    text = "\n".join(ln.strip() for ln in main.get_text(separator="\n", strip=True).splitlines() if ln.strip())
    print(json.dumps(beelden(main, text), ensure_ascii=False, indent=1))


async def verrijk(limiet):
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    doel = corpus[:limiet] if limiet else corpus
    sem = asyncio.Semaphore(CONCURRENCY)
    gevonden = mislukt = 0

    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True) as client:
        async def een(p):
            nonlocal gevonden, mislukt
            async with sem:
                try:
                    r = await client.get(p["url"], timeout=25)
                    r.raise_for_status()
                except Exception:
                    mislukt += 1
                    return
                p["images"] = beelden(hoofdinhoud(r.text), p.get("text", ""))
                if p["images"]:
                    gevonden += 1

        await asyncio.gather(*(een(p) for p in doel))

    CORPUS.write_text(json.dumps(corpus, ensure_ascii=False), encoding="utf-8")
    print(f"KLAAR: {len(doel)} pagina's bekeken, {gevonden} met afbeeldingen, {mislukt} mislukt.")
    print("Vergeet niet: node scripts/split_corpus.mjs")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--url":
        asyncio.run(een_url(sys.argv[2]))
    else:
        asyncio.run(verrijk(int(sys.argv[1]) if len(sys.argv) > 1 else 0))
