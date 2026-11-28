# Buildings and roads from the data warehouse

November 27, 2026

Anselm asked that this model use the data service: "Fetch revise and push Bay Area model to use data service". The work was done by Claude (Fable 5.2) in the esimv1 session on canada1, which also built the warehouse products for this slice earlier the same day.

**Motivation.** The model fetched its own buildings and roads four ways: a 20,000-footprint sample of the city from an ArcGIS mirror, a partial street sample from another, and OpenStreetMap roads and footprints through Overpass with an Esri mirror as fallback. The esimv1 data warehouse (https://data.earthlight.cloud, github.com/anselm/esimv1-data) now holds the same slice as the place `san-francisco-bay`, and other models read the same products.

**Choice.** `scripts/prepare-from-warehouse.py` reads two products at fixed addresses, `buildings/massing/san-francisco-bay/2026-11-28` and `roads/osm/san-francisco-bay/2026-11-28`, checks each against the checksum in its catalogue entry, and writes `buildings.json`, `streets.json`, `regional.json` and their entries in `sources.json` in the formats the page already read. The three regional fetch scripts are removed; `fetch-features.py` and `prepare-data.py` keep only the street trees and the elevation grid. The page's code changed in one sentence of text.

**What changed on the page.**

- Buildings drawn: 23,850 (was 16,575). In the city, the tallest of each thousandth-of-a-degree cell, then the tallest of the rest up to the old budget of 14,000; outside it, the tallest of each coarser cell, 9,850 (was 6,592, because OpenStreetMap's coverage in the product is fuller than the mirror's sample was).
- The city's buildings now come from all 177,000 of the city's surveyed footprints rather than a 20,000 sample, so the selection covers the whole city. Outlines are OpenStreetMap's; 13,295 of those drawn carry the city's lidar height.
- Outside the city a building without a tagged height has Microsoft's estimate or a guess from its neighbours, where it had a flat 6.2 m.
- Streets: 14,854 centrelines in the city (was a 12,000-segment partial sample), 28,653 roads over the slice (was 27,540).
- Bridge towers and anchorages mapped as buildings are skipped; the page draws its own bridges.

**Tradeoff.** The packed city mesh is 2.47 MB gzipped (was 2.08), the edges 1.57 MB (was 1.31), the city's streets 0.52 MB (was 0.22). Building identifiers are now OpenStreetMap way ids, not the city's building ids.

**Evidence.** Running the trimmed `fetch-data.py`, `fetch-features.py` and `prepare-data.py` from an empty cache gave `elevation.f32` and `trees.json` byte for byte as committed. The page was compared with the published one by screenshot (embed, backdrop and full page).

**Not done.** Elevation and bathymetry, streams, the Marin vegetation and the street trees are still fetched by this repository's scripts: the warehouse has no product for them yet. One fault seen in the warehouse product, not corrected here: a low building beside a tower can take the tower's surveyed height when their footprints overlap (the two-storey Golden Gateway Garage carries 115.7 m).
