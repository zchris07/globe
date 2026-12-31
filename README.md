# globe

An interactive globe. Click a country to zoom in and see its cities, capital, natural wonders, rivers, recent history
and government. The Districts filter draws its states and regions, then drills into sub-districts and city neighbourhoods.

## Run it

It is a static site with no build step. It loads its data with `fetch`, so open it through a web server, not as a file:

```bash
python3 -m http.server 8000
```

Then go to http://localhost:8000. D3, TopoJSON and the fonts load from public CDNs, so you need an internet connection.

## Put it online

GitHub Pages can serve this repo as it is. In the repo's settings, open Pages, choose "Deploy from a branch", then
`main` and `/ (root)`. Every push to `main` then updates the site. GitHub limits a site to about 1 GB and a file to 100 MB.

## Files

| Path | What it holds |
|---|---|
| `index.html` | The whole app: markup, styles and script |
| `countries.json`, `gov.json`, `officials.json` | Country facts, government and national officials |
| `world.json`, `geo.json`, `rivers.json` | Country outlines, main cities and capitals, rivers |
| `cities.json`, `wonders.json`, `x.js` | City and wonder summaries, wonder locations, history events |
| `religion.json` | Religious make-up by country, mostly from the CIA World Factbook |
| `riverinfo.json`, `rivers/` | River descriptions, article links and photos |
| `cities/`, `wonders/`, `people.jpg`, `flags.png` | Photo sheets, portraits and flags |
| `d/` | District data in bundles; `d/index.json` maps each country to its bundles |
| `tools/` | Scripts that built the data; see [tools/README.md](tools/README.md) |

In `d/`, `a*.json` holds regions, `b*.json` holds sub-districts and city neighbourhoods, and `i*.jpg` holds photos.

## Data credits

- Region and sub-district boundaries: [geoBoundaries](https://www.geoboundaries.org) (CC BY 4.0)
- Neighbourhood boundaries: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL)
- Rivers: [Natural Earth](https://www.naturalearthdata.com) (public domain), with some names corrected
- Places and populations: [GeoNames](https://www.geonames.org) (CC BY 4.0) and [Wikidata](https://www.wikidata.org) (CC0)
- Photos: Wikimedia Commons, listed in [PHOTO_CREDITS.md](PHOTO_CREDITS.md)

Officeholders come from Wikidata as of December 2026 and may be out of date or missing.
