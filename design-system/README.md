# Design system

Het ontwerp van Leo als losse bouwstenen, om in andere repo's te gebruiken. Gewone CSS, zonder
framework of bouwstap. De app in `docs/` gebruikt deze map zelf (nog) niet: een wijziging hier
verandert Leo niet, en andersom.

| Bestand | Inhoud |
|---|---|
| `tokens.css` | kleuren, lettergroottes, afstanden, hoeken, schaduwen |
| `components.css` | alle onderdelen, klassen beginnen met `ds-` |
| `fonts/` | font-leo (normaal en cursief) |
| `index.html` | voorbeelden van alle onderdelen, met de HTML om te kopiëren |

Voorbeelden bekijken: `python3 -m http.server` in deze map en dan <http://localhost:8000>.
Rechtstreeks openen kan ook, maar dan ontbreken de kleurstalen en lettergroottes.

## Overnemen in een andere repo

1. Kopieer deze map.
2. Koppel de bestanden, in deze volgorde:

   ```html
   <link rel="stylesheet" href="design-system/fonts/font-leo.css">
   <link rel="stylesheet" href="design-system/tokens.css">
   <link rel="stylesheet" href="design-system/components.css">
   <body class="ds">
   ```

3. Kopieer de HTML van de onderdelen die je nodig hebt uit `index.html`. Venster, zijpaneel,
   tabbladen en keuzes hebben ook het stukje JavaScript onderaan die pagina nodig.

Werk je met Claude in die andere repo, zet dan dit in de `CLAUDE.md` daar:

> Gebruik voor alle schermen het design system in `design-system/`. Lees eerst
> `design-system/README.md` en neem de HTML over uit `design-system/index.html`. Gebruik alleen
> kleuren en maten uit `tokens.css`.

## Regels van het ontwerp

- **Blauw is de hoofdkleur, oranje een tweede soort informatie.** In Leo is blauw voor de klant en
  oranje voor de voorlichter. Gebruik oranje niet als versiering.
- **Vlakken hebben rechte hoeken**, knoppen en velden zijn licht afgerond (3 px) en alleen de
  gekleurde banden hebben één grote ronde hoek.
- **Een kaart is een wit vlak met een streep links**, zonder rand of schaduw. Schaduw is alleen voor
  wat boven de pagina zweeft.
- **Eén hoofdknop per blok**; de rest is `--rand` of `--stil`.
- **Geen losse kleuren of maten in je eigen CSS**, altijd een variabele uit `tokens.css`.

## Andere huisstijl

Het uiterlijk volgt de rijkshuisstijl. Voor een project daarbuiten: koppel `fonts/font-leo.css` niet
en overschrijf de kleuren en letter na `tokens.css`:

```css
:root{--ds-primair:#5b2a86;--ds-primair-donker:#3f1c5e;--ds-grond:#f8f5fb;--ds-letter:system-ui,sans-serif;}
```

Pas dan ook `--ds-primair-licht`, `--ds-primair-zacht` en `--ds-lint` aan. In deze repo staat geen
licentie voor font-leo; controleer of je de letter in het andere project mag gebruiken.

## Bekende aandachtspunten: contrast

Deze kleuren zijn ongewijzigd uit Leo overgenomen. WCAG AA vraagt 4,5 voor gewone tekst en 3 voor
grote tekst en focusranden.

| Combinatie | Contrast |
|---|---|
| `--ds-primair` op wit | 4,51, voldoet net |
| `--ds-primair` op `--ds-grond` (bv. links buiten een kaart) | 4,26, net te laag voor gewone tekst |
| `--ds-accent-tekst` op `--ds-grond` | 4,30, net te laag voor gewone tekst |
| `--ds-fout` op `--ds-fout-zacht` | 4,38, net te laag voor gewone tekst |
| `--ds-focus` op wit | 1,42, te laag voor een focusrand |

`--ds-accent` haalt op wit maar 3,22. Daarom gebruiken de onderdelen voor oranje tekst
`--ds-accent-tekst`.
