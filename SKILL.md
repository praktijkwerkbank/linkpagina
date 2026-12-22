---
name: linkpagina
description: "Builds your own link-in-bio page on your own domain instead of Linktree, with a share card for WhatsApp. For linkpagina, link in bio, página de enlaces. (Nederlands, English, Español)"
metadata:
  trigger: linkpagina, link in bio, linktree, linktree vervangen, linktree namaken, al mijn links op een plek, link voor instagram, bio-link, links pagina, link toevoegen aan mijn linkpagina, deelkaart, whatsapp preview, plaatje bij delen, link in bio page, replace my Linktree, share card, página de enlaces, enlace en la bio, sustituir Linktree, todos mis enlaces en un sitio
  author: Jens Kemna
  website: https://praktijkwerkbank.nl
  version: "1.3.1 (december 2026)"
license: CC BY 4.0 for the texts, MIT for the code (see LICENSE)
---

# De Linkpagina van Jens Kemna (Link page / Página de enlaces)

> **Harde regel, voor alles: praat met de gebruiker in zijn of haar eigen taal.** Nederlands, Engels of Spaans; bij twijfel vraag je het een keer. Deze instructies staan in het Nederlands, maar alles wat je zegt, vraagt en schrijft volgt de taal van de gebruiker, ook de titels van de knoppen, de bio en de tekst op de deelkaart. Zet `taal` in `links.json` op `nl`, `en` of `es`: dan staan ook de deelknop en de melding "link gekopieerd" in die taal. De veldnamen in `links.json` en de meldingen van het script blijven Nederlands; leg ze uit in de taal van de gebruiker en laat de gebruiker ze nooit zelf intikken.
>
> **Hard rule: always talk to the user in their own language** (Dutch, English or Spanish). **Regla fija: habla siempre con la persona en su propio idioma** (neerlandés, inglés o español).

Gemaakt door Jens Kemna, coach met een eigen praktijk (jenskemna.com) en maker van Praktijkwerkbank (praktijkwerkbank.nl), het zesweekse programma waarin mensen met een eigen praktijk Claude als sparringpartner leren gebruiken. Teksten CC BY 4.0, code MIT: gebruik, deel en pas aan zoals je wilt, zolang de naam en de link blijven staan. Zie `README.md` en `LICENSE`.

Dit is geen product van Linktree en gebruikt geen code, ontwerp of beeld van Linktree. Het is een eigen pagina die hetzelfde werk doet: een link voor in je bio, met daarachter al je links.

## Wat deze skill doet

Op sociale media mag je vaak maar een link plaatsen. Een linkpagina lost dat op: een adres, met daarop al je links. De meeste mensen huren daar een dienst voor. Met deze skill staat de pagina op het eigen domein van de praktijk (bijvoorbeeld `jouwpraktijk.nl/links/`), zonder abonnement, zonder logo van een ander, en met het bezoek op de eigen site.

Wat de pagina heeft:

- **Headerfoto** bovenaan die zacht overloopt in de achtergrond, met naam en bio eroverheen.
- **Glazen knoppen** (mat glas, zachte schaduw) met per link een klein plaatje. Opties: ondertitel, een uitgelichte knop, tussenkoppen.
- **Socials** als iconen: instagram, facebook, youtube, linkedin, tiktok, whatsapp, mail, telefoon, website, x, spotify, podcast, agenda.
- **Deelknop** rechtsboven: op een telefoon het deelmenu, op desktop de link kopieren.
- **Deelkaart**: bij elke bouw maakt het script een plaatje van 1200 bij 630 met de foto, de naam, de bio en het adres. Dat plaatje tonen WhatsApp, iMessage, LinkedIn en Facebook als iemand de link deelt. Het hoort bij het ontwerp en komt er altijd bij; niemand hoeft erom te vragen.
- **Snel en zonder cookies**: een html-bestand, eigen fonts, geen meetscript. Er is dus geen cookiemelding nodig. Meten gaat via UTM-labels op de links.

## Eerst: wat dit is, en wie verantwoordelijk is

Voordat je iets bouwt of live zet, geef je de gebruiker de korte versie van `BOUWPAKKET.md` in zijn eigen taal, in je eigen woorden en in hooguit vijf regels: dit is een skill (instructies plus voorbeeldcode) waarmee hij zijn eigen pagina bouwt; hij host het en het is van hem; het komt zoals het is, zonder garantie of helpdesk; zijn aanpassingen en instellingen zijn zijn eigen verantwoordelijkheid; en een controle door Claude is geen beveiligingsonderzoek. Vraag hem daarna te bevestigen dat hij dit begrijpt en accepteert. Begin niet met bouwen zonder die bevestiging. Noteer de datum en de versie van de skill van zijn bevestiging in zijn eigen projectmap, zodat die bij hem blijft. Er gaat niets van naar Praktijkwerkbank of Jens Kemna.

## Eerst dit: laat de site openen in jouw browser

Dit scheelt de gebruiker het meeste werk, dus stel het voor zodra er iets moet gebeuren op een site waar hij moet inloggen (het beheer van de hosting, het domein, Instagram of LinkedIn voor de link in de bio).

**Heb je een browser tot je beschikking** (de browser in de Claude-app, of Claude in Chrome):

1. Zeg het in één zin: "Ik kan dit voor je doen in mijn browser. Ik open het beheer van de hosting, jij logt in, en daarna doe ik het klikwerk terwijl jij meekijkt." Open de site zelf, of vraag de gebruiker het adres in te typen in de balk bovenin het browservenster.
2. Wacht tot de gebruiker zegt dat hij is ingelogd. Lees dan het scherm en doe de stappen zelf. Vertel kort wat je doet.
3. **Dit doet de gebruiker altijd zelf:** inloggen en wachtwoorden typen, betaalgegevens invullen, en een code uit een sms of mail overnemen. Vraag er niet naar in het gesprek.
4. **Vraag eerst ja** voor alles wat niet terug kan of geld kan kosten: een account aanmaken, voorwaarden accepteren, iets versturen, publiceren, verwijderen of kopen, een advertentie starten. Zeg erbij wat je gaat doen.
5. Ziet een scherm er anders uit dan de uitleg zegt, lees dan wat er staat en ga daarvan uit. Raad niet.

**Heb je geen browser** (het gewone gesprek op de website van Claude): zeg dat het in de Claude-app op de computer makkelijker gaat omdat jij dan kunt meedoen, en help verder met schermafbeeldingen. De gebruiker plakt wat hij ziet, jij zegt waar hij klikt.

## Werkwijze

### Stap 1. Vraag wat je nodig hebt

Vraag in een bericht, niet in losse vragen:

1. Het adres waar de pagina komt (domein en mapnaam, standaard `/links/`).
2. Naam en bio (een of twee korte zinnen, hooguit drie regels).
3. Een headerfoto: een portret of praktijkfoto, liefst met rustige achtergrond en ruimte onder het gezicht. Liggend of staand maakt niet uit, het script snijdt een vierkant uit en zet een telefoonfoto rechtop. Bestandstype: jpg, png of webp. Is het een HEIC-foto van een iPhone, zet hem dan eerst zelf om, op een Mac met `sips -s format jpeg foto.heic --out foto.jpg`; anders vraagt de gebruiker om een jpg uit de Foto's-app.
4. De links in de gewenste volgorde: titel, adres, en per link een plaatje als dat er is.
5. De socials.
6. De kleuren en fonts van de huisstijl, als die er zijn. Zonder huisstijl gebruik je de standaard.

Heeft iemand al een linkpagina bij een dienst, lees die dan zelf uit (titels, adressen, volgorde, bio) en neem alleen het eigen beeld van de praktijk over. Vraag de foto en de plaatjes aan de eigenaar als je ze niet uit een eigen bron kunt halen.

Vijf tot zeven links is genoeg. Staat er meer op de lijst, stel dan voor wat eraf kan: de belangrijkste link bovenaan, de website onderaan.

### Stap 2. Maak het project

`<skillmap>` is de map waar deze SKILL.md staat (in Claude Code meestal `~/.claude/skills/linkpagina`). Zet het project altijd in een eigen map van de gebruiker, nooit in de skillmap: bij een nieuwe versie van de skill zou het verdwijnen.

```bash
python3 <skillmap>/scripts/bouw.py --nieuw pad/naar/linkpagina
```

Dat maakt de map met een voorbeeld-`links.json` en een lege map `bron/`. Zet de headerfoto en de plaatjes in `bron/` en vul `links.json` in. Alle velden staan hieronder.

Voor het bouwen is Pillow nodig, een pakket dat foto's bewerkt. Kijk of het er al is: `python3 -c "import PIL; print(PIL.__version__)"` (10.1 of nieuwer). Is het er niet, leg dan uit wat het is en vraag een ja. Zet het daarna in een eigen omgeving in de projectmap. Gewoon `pip install pillow` wordt op veel Macs geweigerd, en forceer dat niet:

```bash
python3 -m venv pad/naar/linkpagina/.venv
pad/naar/linkpagina/.venv/bin/python -m pip install "pillow>=10.1"
```

Gebruik dan in stap 3 `pad/naar/linkpagina/.venv/bin/python` in plaats van `python3` (op Windows `.venv\Scripts\python`).

### Stap 3. Bouw en bekijk

```bash
python3 <skillmap>/scripts/bouw.py pad/naar/linkpagina
```

Het script kijkt eerst alles na en bouwt dan in een tijdelijke map. Gaat er iets mis, dan blijft de vorige pagina staan. Het vervangt alleen een uitvoermap die het zelf maakte. Zegt het "STOP", wis dan niet zelf bestanden om verder te kunnen: laat de gebruiker zien wat er staat en kies samen een andere map in `uitvoer`.

De uitvoer staat in `site/<mapnaam>/`. Bekijk altijd zelf, op telefoonbreedte (375) en op desktop:

- de pagina: staat het gezicht goed in beeld, is de naam leesbaar over de foto (anders `naam_over_foto` lager), breekt geen titel op drie regels;
- de deelkaart `site/<mapnaam>/img/deel.jpg`: open het plaatje en kijk of het gezicht niet onder de overgang valt en de tekst past.

De meldingen van het script zijn Nederlands; vertaal ze voor de gebruiker. Meldt het script "LET OP: contrast", pas dan `thema.tekst` aan tot de melding weg is. Valt het gezicht verkeerd, verschuif dan `headerfoto_focus` (bijvoorbeeld `50% 20%` voor hoger).

### Stap 4. Zet live

Zie `referentie/live-zetten.md`: Hostinger (met het uploadscript), een andere host (bestandsbeheer of FTP), naast WordPress, of op een subdomein. Vraag altijd toestemming voor je iets op de site van iemand zet. Een adres zonder map (`https://jouwpraktijk.nl/`) is de homepage: daar zet je de linkpagina nooit neer. Controleer daarna dat de live pagina gelijk is aan de lokale en dat de plaatjes en fonts laden.

### Stap 5. De link gebruiken

Laat de eigenaar zelf de link in de bio zetten (Instagram, TikTok, LinkedIn, mailhandtekening). Zeg erbij: deel de link een keer met jezelf in WhatsApp om de deelkaart te zien. WhatsApp onthoudt een voorbeeld per adres; na een wijziging van de kaart kan het oude plaatje nog even blijven staan.

## links.json

| Veld | Wat |
|---|---|
| `adres` | Het volledige adres van de pagina. Met `https://` ervoor en een map erachter. De laatste map (`links`) wordt de mapnaam van de uitvoer op de computer; op de server gaat de pagina naar het hele pad, dus `/nl/links/` blijft `/nl/links/`. |
| `taal` | `nl`, `en`, `es`, `de` of `fr`; een andere taal weigert het script. Bepaalt de taal van de pagina (voor zoekmachines en schermlezers), de deelknop en de melding na het kopieren. |
| `naam`, `bio` | Naam en een lijst met korte regels (een enkele zin mag ook). De regels lopen op de pagina door als een alinea. |
| `paginatitel`, `omschrijving` | Titel en zin die je ziet als de link gedeeld wordt. |
| `headerfoto`, `headerfoto_alt`, `headerfoto_focus` | Pad naar de foto, beschrijving, en welk deel in beeld blijft: twee percentages van 0 tot 100 (`50% 30%`). |
| `favicon` | Adres van het icoontje van de site, of leeg. |
| `vindbaar_in_google` | `true` of `false`, zonder aanhalingstekens. Standaard `false`: de linkpagina hoort niet met de homepage te concurreren. |
| `deelknop` | `true` of `false`. |
| `socials_plek` | `onder` (onder de links) of `boven` (onder de bio). |
| `thema` | Zie de tabel "Thema" hieronder. |
| `logo` | Optioneel: pad naar een vierkant logo (svg, png, jpg, webp of gif). Komt klein linksboven op de foto. Het script slaat het opnieuw op, zodat verborgen gegevens zoals toestel en locatie niet meegaan. Alleen een svg gaat ongewijzigd mee. Een bewegende gif wordt een stilstaand plaatje. |
| `uitvoer` | Optioneel: een andere uitvoermap, relatief aan `links.json`. Een volledig pad of een pad dat met `~/` begint (de thuismap) mag ook. Handig als de site als een geheel wordt geupload: `"../site/links"` zet de pagina in de map van de site. Kies altijd een eigen map voor de linkpagina, nooit de map van de hele site: staat er iets anders in, dan stopt het script. |
| `deelkaart` | Optioneel: `kop` en `regel` als de kaart een andere tekst moet hebben dan naam en bio. |
| `links` | Lijst. Per link `titel` en `url`, en naar wens `beeld`, `ondertitel`, `uitgelicht`, `nieuw_tabblad`. Een tussenkop is `{"soort": "kop", "titel": "..."}`. |
| `socials` | Lijst met `soort`, `url` en `label`. Mail is `mailto:...`, telefoon `tel:...`, WhatsApp `https://wa.me/316...`. |
| `voetregel` | Kleine regel onderaan, of leeg. |

### Thema

| Veld | Wat |
|---|---|
| `achtergrond`, `tekst`, `accent` | De drie kleuren, als code (`#2A4A2E` of kort `#222`). Een donkere achtergrond werkt ook: het glas en de deelkaart worden dan vanzelf donker. |
| `knop_hoek` | `16px`, `8px`, of `999px` voor pilvorm. Een maat in px, em, rem of %; berekeningen zoals `calc()` kan het script niet aan. |
| `kleurveld` | Optioneel: een lijst van hooguit vier zachte kleuren. In plaats van de vervaagde foto komt er dan een veld met kleurvlekken achter de pagina en op de deelkaart. Past bij een huisstijl met een lichte grond en pastels. |
| `uitgelicht` | `glas` (standaard: lichtere knop met een rand in de accentkleur) of `vol` (knop gevuld in de tekstkleur, met een rondje met pijl in de accentkleur). |
| `naam_over_foto` | Hoe ver de naam over de foto valt, in procenten van de breedte. Standaard 27 (portret: naam over de schouders). Lager, bijvoorbeeld 9, als er onderin de foto iets staat dat zichtbaar moet blijven. |
| `kop_font`, `kop_font_bestand`, `kop_gewicht`, `kop_spatie` | Eigen kopfont: naam, bestand, gewicht en letterafstand. |
| `tekst_font`, `tekst_font_bestand` | Eigen tekstfont. Een bestand (variabel font) of per gewicht: `{"500": "naam-500.ttf", "600": "naam-600.ttf"}`. |
| `knop_gewicht` | Gewicht van de knoptitels, standaard 500. |

Eigen fonts staan in een map `fonts/` naast `links.json` (woff2, woff, ttf of otf, zonder spaties in de bestandsnaam). Kan het script een fontbestand niet lezen, dan stopt het en noemt het het bestand. Zonder eigen fonts gebruikt het script Playfair Display en Inter uit de skill.

## Ontwerpregels

Het ontwerp is af; de skill is er om het in te vullen, niet om het te herontwerpen.

1. **De huisstijl van de praktijk gaat voor.** Kleuren en fonts komen uit de eigen site. Geen huisstijl: houd de standaard aan.
2. **Een uitgelichte knop, hooguit.** Twee uitgelichte knoppen is geen uitgelichte knop.
3. **Titels als uitnodiging, kort.** Twee regels op een telefoon is de grens. Zeg wat iemand krijgt ("Gratis test: waar sta jij?") en niet wat het is ("Test").
4. **Plaatjes met een gezicht of een duidelijk beeld.** Een plaatje met kleine tekst erin wordt op 48 pixels een vlek. Geen plaatje is beter dan een slecht plaatje.
5. **UTM-labels op elke link naar de eigen site**, zodat de statistieken laten zien wat de linkpagina oplevert: `?utm_source=instagram&utm_medium=bio&utm_campaign=links`.
6. **Geen meetscripts, pop-ups of formulieren op de pagina.** De pagina is een doorgang.
7. **Bewerk nooit de uitvoer met de hand.** Wijzig `links.json` en bouw opnieuw, anders is de wijziging bij de volgende bouw weg.

## Een bestaande pagina bijwerken

Open `links.json` in de projectmap, pas aan, bouw, bekijk, zet live. Een plaatje dat niet meer gebruikt wordt blijft op de server staan; dat stoort niet.

Een pagina die met versie 1.3.0 of ouder is gebouwd, herkent het script en vervangt het gewoon. Staan er eigen bestanden tussen, dan stopt het en noemt het ze. Bouw na het bijwerken van de skill altijd een keer opnieuw voordat je uploadt.

## Wat je nodig hebt

Python 3.9 of nieuwer met Pillow 10.1 of nieuwer, in een eigen omgeving in de projectmap (zie stap 2). De fonts Playfair Display en Inter zitten in `assets/fonts/` (SIL Open Font License, zie `assets/fonts/LICENTIE-fonts.txt` en `OFL.txt`). Het script zet de licentie mee in de map `fonts/` van de pagina; laat die daar staan.
