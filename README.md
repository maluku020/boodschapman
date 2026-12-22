# BOODSCHAPMAN

Maluku's eigen boodschappen-app (Android, alleen voor eigen gebruik).

- Lijstje typen → per supermarkt de prijs → slimste plan (1, 2 of 3 winkels).
- Acties: wat nu duidelijk goedkoper is dan normaal.
- Kaart: dichtstbijzijnde winkels en winkels langs je route (lopen, fiets, auto).

**Download:** https://github.com/maluku020/boodschapman/releases/latest/download/Boodschapman.apk

## Hoe het werkt
- `app/` – de Android-app (een webpagina in een WebView, zie `app/src/main/assets/`).
- `data/build.py` – maakt elke ochtend het prijzenbestand (workflow `prijzen.yml`) en zet het op de tak
  `boodschapdata`: `prices.json` (prijzen + acties) en `meta.json` (datum, hoe oud per winkel).
- `.github/workflows/app.yml` – bouwt bij elke wijziging de APK en zet hem bij de release.

Bronnen: prijzen uit de open data van Checkjebon.nl, winkels uit OpenStreetMap (Overpass),
adressen via Nominatim, routes via OSRM (routing.openstreetmap.de), kaart van CARTO.
