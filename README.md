# De Linkpagina van Jens Kemna

Een skill voor Claude waarmee je een eigen linkpagina bouwt (link in bio, zoals Linktree), op je eigen domein en zonder abonnement. Gemaakt door Jens Kemna voor de deelnemers van Praktijkwerkbank (https://praktijkwerkbank.nl).

## Wat je krijgt

- Een pagina met je foto, naam, bio, links met plaatje en iconen voor je socials.
- Een deelknop, en automatisch een nette deelkaart voor WhatsApp, iMessage, LinkedIn en Facebook.
- Alles in je eigen kleuren en fonts, op je eigen adres, zonder cookies.

## Zo gebruik je hem

Zeg tegen Claude: "Maak een linkpagina voor mijn praktijk." Claude vraagt om je adres, bio, foto en links, bouwt de pagina, laat hem zien en helpt met live zetten.

Een link toevoegen of wijzigen: "Zet deze link erbij op mijn linkpagina."

## Wat erin zit

| Bestand | Wat |
|---|---|
| `SKILL.md` | De werkwijze voor Claude en alle instellingen. |
| `scripts/bouw.py` | Bouwt de pagina en de deelkaart uit `links.json`. |
| `scripts/zet-live-hostinger.sh` | Uploadt de pagina naar Hostinger. |
| `referentie/live-zetten.md` | Live zetten bij Hostinger, een andere host, naast WordPress of op een subdomein. |
| `assets/fonts/` | Playfair Display en Inter (SIL Open Font License). |

Nodig: Python 3 met Pillow (`pip install pillow`).

## Licentie

Teksten CC BY 4.0, code MIT: gebruik, deel en pas aan, zolang de naam (Jens Kemna, Praktijkwerkbank) en de link (praktijkwerkbank.nl) blijven staan en je aangeeft wat je hebt veranderd. Zie `LICENSE`. De skill komt zoals hij is; wat dit is en wie waarvoor verantwoordelijk is, staat in `BOUWPAKKET.md`. Dit is geen product van Linktree.

Versie 1.2, november 2026 (nieuw: Spaans en Engels voor de pagina, en Claude praat in jouw taal). Español: `README.es.md`.
