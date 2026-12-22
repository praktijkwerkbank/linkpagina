# Wijzigingen

## 1.3.1 (22 december 2026)

- Het bouwscript vervangt alleen nog een map die het zelf maakte. Staat er iets anders in de uitvoermap, of is het je projectmap, dan stopt het en blijft alles staan.
- Gaat er bij het bouwen iets mis, dan blijft de vorige pagina staan.
- Het uploadscript stopt als het adres geen map heeft, zodat je homepage niet overschreven wordt. Voor een leeg subdomein is er de optie `--subdomein`.
- Een adres met meer mappen, zoals `/nl/links/`, komt nu op de goede plek op de server.
- Foto's van een telefoon staan rechtop. Een HEIC-foto geeft een duidelijke melding met wat je kunt doen.
- Pillow installeer je in een eigen omgeving in je projectmap; de uitleg werkt nu ook op een Mac met Homebrew. Ontbreekt het, dan legt het script uit wat je doet.
- Fouten in `links.json` krijgen een leesbare melding, korte kleurcodes zoals `#222` mogen, en een lange naam staat op de deelkaart over twee regels.
- Meer velden in `links.json` worden vooraf nagekeken: de taal, het deel van de foto dat in beeld blijft, de maten en lettertypes in het thema, en velden die `true` of `false` moeten zijn. Klopt er iets niet, dan zegt het script wat je kunt schrijven in plaats van een verkeerde pagina te maken.
- Een leeg veld telt als niet ingevuld, zodat de pagina altijd een titel heeft. `en-US` wordt gelezen als `en`.
- Een grijze png met 16 bits per kleur wordt geen wit vlak meer.
- Mag het script niet in een map schrijven, dan krijg je een leesbare melding.
- De README's leggen uit hoe je de skill installeert.
- De volledige licentie van de lettertypes zit erbij en gaat mee naar je eigen pagina.
- README en uitleg noemen de goede versie en licentie, en de opdrachten gebruiken het volledige pad naar de skill.
- Het logo wordt opnieuw opgeslagen zonder verborgen gegevens. Eerder kon een jpg van een telefoon het toestel en de locatie op je openbare pagina zetten. Heb je zo'n logo, bouw dan opnieuw en upload de pagina, zodat het oude `img/logo` op je site vervangen wordt.
- Een kapot fontbestand geeft een duidelijke melding. Eerder kreeg de deelkaart zonder melding een ander lettertype.
- Een pad dat met `~` begint, wijst nu naar je thuismap, ook in `links.json`. Eerder maakte het script een map die letterlijk `~` heet. Staat er nog zo een in je project, gooi die dan weg via Finder en niet via de terminal, want daar betekent `~` je hele thuismap.

Heb je al een linkpagina, bouw hem dan na het bijwerken een keer opnieuw voordat je uploadt.

## 1.3.0 (13 december 2026)

- De scripts en de pagina die `bouw.py` maakt, vallen nu onder MIT (`LICENSE-MIT`); de teksten blijven CC BY 4.0. Versies tot en met 1.2.1 houden hun CC BY-licentie.
- Nieuw: `BOUWPAKKET.md` (nl, en, es) over wat de skill is, dat hij komt zoals hij is en wie waarvoor verantwoordelijk is, en `SECURITY.md`. Claude vat dat samen en vraagt je te bevestigen voordat hij bouwt.
- Naam en logo vallen uitdrukkelijk niet onder de licenties.
- De linkpagina zelf is niet gewijzigd.

Eerdere versies (1.0 tot en met 1.2.1) hadden geen apart wijzigingenbestand.
