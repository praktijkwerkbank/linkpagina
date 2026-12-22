# Live zetten

De uitvoer is een gewone map met een `index.html`, een map `img/` en een map `fonts/`. Die map moet in de webruimte van het domein komen, onder de naam uit het adres. Staat het adres op `https://jouwpraktijk.nl/links/`, dan komt de map `site/links/` in de hoofdmap van de site (vaak `public_html`) te staan als `links`. Heeft het adres meer mappen, zoals `https://jouwpraktijk.nl/nl/links/`, dan komt de map op de server in `nl/` te staan, dus als `nl/links`.

In de uitvoermap staat ook een klein bestand `.linkpagina-uitvoer`. Daaraan herkent het bouwscript zijn eigen map. Het hoeft niet mee naar de server; staat het er toch, dan is dat niet erg.

Vraag altijd toestemming voor je iets op de site van iemand zet, en kijk eerst of het adres vrij is: geeft `https://jouwpraktijk.nl/links/` nu een 404, dan is het vrij. Bestaat er al een pagina met die naam, kies dan een andere mapnaam (`/start/`, `/hallo/`) en pas `adres` aan.

## Naast WordPress

Een echte map in de webruimte gaat voor op WordPress. Een map `links` naast `wp-content` wordt dus rechtstreeks getoond, zonder thema, plugins of cache van WordPress. Er hoeft in WordPress niets ingesteld te worden. Let alleen op dat er geen WordPress-pagina met dezelfde naam bestaat.

## Hostinger

Met de Hostinger-koppeling in Claude:

1. Vraag een upload-adres op met `hosting_generateUploadURLV1` (domein en gebruikersnaam). Dat geeft `url`, `auth_key` en `rest_auth_key`, zes uur geldig.
2. Draai:

```bash
UPLOAD_URL="..." AUTH="..." REST="..." bash <skillmap>/scripts/zet-live-hostinger.sh pad/naar/linkpagina
```

`<skillmap>` is de map waar SKILL.md staat. Het script leest uit `links.json` waar de gebouwde pagina staat en in welke map op de server hij hoort, uploadt alleen de bestanden die `bouw.py` maakte en meldt per bestand `201 204` als het gelukt is. De rest van de site blijft zoals hij is. Heeft het adres geen map, dan stopt het script, want dan zou het de homepage overschrijven.

Zonder de koppeling: hPanel, Bestandsbeheer, `public_html`, en sleep de map `links` erin.

## Een andere host

Elke host heeft een bestandsbeheer of FTP. Upload de map `site/links/` naar de hoofdmap van de site, zodat `index.html` op `.../links/index.html` staat. Hetzelfde werkt bij TransIP, Antagonist, Vimexx, mijndomein, Strato en SiteGround.

Bij een sitebouwer zonder eigen webruimte (Wix, Squarespace, Webflow, Jimdo) kan een losse map niet. Dan is een subdomein de weg: zie hieronder.

## Op een subdomein of zonder eigen webruimte

Een adres als `links.jouwpraktijk.nl` kan ook. Zet dan in `adres` alleen het subdomein, zonder map erachter (`https://links.jouwpraktijk.nl/`). De uitvoer heet dan nog steeds `site/links/`; de inhoud van die map gaat naar de hoofdmap van het subdomein. Gebruik dit alleen voor een subdomein dat leeg is en alleen voor de linkpagina bedoeld is: wat er in de hoofdmap staat, wordt vervangen.

Bij Hostinger: open eerst het subdomein in de browser en kijk of er nog niets staat. Vraag het upload-adres op voor het subdomein zelf en niet voor het hoofddomein, want anders komt de pagina op de hoofdsite terecht. Lukt dat niet, gebruik dan Bestandsbeheer. Vraag de gebruiker om een ja en zet dan `--subdomein` achter de projectmap:

```bash
UPLOAD_URL="..." AUTH="..." REST="..." bash <skillmap>/scripts/zet-live-hostinger.sh pad/naar/linkpagina --subdomein
```

Gratis plekken voor een statische map zijn Cloudflare Pages, Netlify en GitHub Pages: map uploaden, subdomein koppelen.

## Controleren na het live zetten

```bash
curl -s https://jouwpraktijk.nl/links/ | cmp - pad/naar/linkpagina/site/links/index.html && echo "live is gelijk aan lokaal"
curl -s -o /dev/null -w "%{http_code} %{content_type}\n" https://jouwpraktijk.nl/links/img/deel.jpg
```

Open de pagina daarna op telefoonbreedte en kijk of de foto, de plaatjes en de fonts laden. Open een link en kijk of die op de goede pagina uitkomt.

## De deelkaart in WhatsApp

WhatsApp haalt het plaatje op uit de pagina (de regel `og:image`). Het adres van het plaatje krijgt bij elke wijziging een ander versienummer, zodat een nieuwe kaart ook als nieuw gezien wordt. Toch onthoudt WhatsApp een voorbeeld soms een tijd per adres. Zie je nog de oude kaart, deel de link dan met een vraagteken erachter (`.../links/?`) om het te testen.

Verschijnt er geen plaatje: controleer of `img/deel.jpg` bereikbaar is, of het adres in `links.json` exact het live adres is (met `https` en zonder `www` als de site dat ook zo doet), en of de pagina niet achter een wachtwoord of onderhoudsmodus staat.
