# De Linkpagina van Jens Kemna

Een skill voor Claude waarmee je een eigen linkpagina bouwt (link in bio, zoals Linktree), op je eigen domein en zonder abonnement. Gemaakt door Jens Kemna voor de deelnemers van Praktijkwerkbank (https://praktijkwerkbank.nl).

## Wat je krijgt

- Een pagina met je foto, naam, bio, links met plaatje en iconen voor je socials.
- Een deelknop, en automatisch een nette deelkaart voor WhatsApp, iMessage, LinkedIn en Facebook.
- Alles in je eigen kleuren en fonts, op je eigen adres, zonder cookies.

## Installeren

- **In Claude Code** (ook in de Claude-app op je computer, onder Code): pak de zip uit in `~/.claude/skills/`, zodat er `~/.claude/skills/linkpagina/SKILL.md` staat. Dat is een verborgen map in je thuismap; vind je hem niet, vraag Claude dan om de zip daar uit te pakken. Start daarna een nieuw gesprek en typ `/linkpagina`.
- **In de gewone Claude-app of op claude.ai:** upload de zip onder Instellingen, Mogelijkheden, Skills. De pagina bouwen kan daar alleen als code uitvoeren aanstaat en Claude een pakket voor foto's kan gebruiken. In Claude Code werkt het makkelijker, omdat je foto's en je pagina daar gewoon in een map op je computer staan.

Wat je typt en de foto's die Claude bekijkt gaan naar Anthropic, de maker van Claude, niet naar Praktijkwerkbank of Jens Kemna.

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

Nodig: Python 3.9 of nieuwer met Pillow, een pakket dat foto's bewerkt. Claude kijkt of het er is en zet het, na jouw ja, in een eigen omgeving in je projectmap.

## Licentie

Teksten CC BY 4.0, code MIT: gebruik, deel en pas aan, zolang de naam (Jens Kemna, Praktijkwerkbank) en de link (praktijkwerkbank.nl) blijven staan en je aangeeft wat je hebt veranderd. Zie `LICENSE`. De skill komt zoals hij is; wat dit is en wie waarvoor verantwoordelijk is, staat in `BOUWPAKKET.md`. Dit is geen product van Linktree.

Versie 1.3.1, december 2026. Wat er nieuw is, staat in `CHANGELOG.md`. Español: `README.es.md`.
