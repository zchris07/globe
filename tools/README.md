# Data tools

The scripts that built the data in this repo. The app doesn't need them to run.

## districts/

Builds everything in `d/`. Needs Python 3, Node, `curl` and `xz`.

```bash
cd tools/districts
pip install -r requirements.txt
npm install
./build.sh
```

`build.sh` unpacks `cache.tar.xz` (the processed boundaries, Wikidata answers and photos) and rebuilds `d/` from it
offline, in about 20 seconds. It replaces everything in `d/`.

To get fresher data, run `build.sh` once to unpack the cache, then delete the part you want to refresh and run its step.
The download steps skip files that already exist.

| Step | Writes | What it does |
|---|---|---|
| `fetch.py 1 2 3` | `raw/`, `gn/` | Downloads boundaries and places |
| `wd.py` | `wd/` | Regions and their officeholders, from Wikidata |
| `process.py [FRA ...]` | `st/`, `info/` | Matches and simplifies the boundaries |
| `match3.py` | `match2.json` | Finds Wikidata entries for regions that didn't match |
| `wdcity.py`, `cityov.py 0`, `citybuild.py` | `wdc/`, `ovc/`, `cst/` | City neighbourhoods |
| `finalize.py` | `need/` | Lists the photos needed |
| `photos.py` | `imgc/` | Downloads the photos, slowly, because Wikimedia limits requests |
| `sheets.py` | `rev/` | Makes contact sheets of new photos to look through |

A photo is used only once its path is in `rev/reviewed.json`. After looking through the sheets, add the paths from
`rev/index.json` there, and put any you don't want in `imgreject.json`. Then run `build.sh`.

Only the offline rebuild has been tested from this folder. The download steps ran when the data was first
made, but have not been rerun since they were moved here.

## app/

The scripts and collected text behind the other files: country facts, government, officials, cities, capitals and
wonders. They are kept for reference and won't run as they are, because their downloaded sources aren't included. The
exception is `rel/`, which has everything it needs: edit `overrides.txt` or `notes.txt` and run `python3 build.py`.
