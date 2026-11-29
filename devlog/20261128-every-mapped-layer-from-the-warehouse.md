# Every mapped layer from the warehouse, and corrected tower heights

November 28, 2026

Anselm, on the two things the previous entry left undone: "Fix those last two points". Done by Claude (Fable 5.2) in the esimv1 session on canada1.

**Choice.** The warehouse gained four products for this slice: NOAA's elevation and sea-floor grid, EPA's NHDPlus streams, the Marin fine scale vegetation map and the 2018 copy of the city's street trees. `scripts/warehouse.py` now lists the six products the model reads, each at a fixed date, and checks each against its catalogue checksum. `prepare-data.py` cuts the ground, streams, vegetation and trees from them; the four fetch scripts are removed. This repository asks no service but the warehouse for data.

**What changed on the page.**

- Elevation: nothing. The warehouse holds the same bytes this model fetched, and `elevation.f32` is byte for byte as before.
- Streams: the same 75 reaches, with coordinates rounded to five decimals (under 0.7 m from before).
- Vegetation: the same 15,075 patches; 33,487 display cells where there were 33,471.
- Trees: still 8,000, now drawn from all 73,384 trees in the copy rather than the first 8,000 the service returned. They are taken as runs of forty consecutive tree numbers, about every ninth run. An even one-in-nine sample was tried first and looked like haze; a run is a stretch of one street, which keeps the lines of trees the page had, now over the whole city (1,370 cells of about 200 m where there were 820).
- Buildings: the corrected product of 29 November. The warehouse had given a wide low building the height of a tower standing on it (the two-storey Golden Gateway Garage carried 115.7 m and is now 8.3 m), and had trusted the city's 2010 lidar for towers built since (Salesforce Tower read 0.2 m and is now 326 m from the map's tag; the Transamerica Pyramid 67.8 m, now 260 m). 13,217 of the 23,850 buildings drawn carry a surveyed height.

**Tradeoff.** Rebuilding any layer now needs the warehouse to be reachable, or a copy of its store named in `ESIM_DATA_STORE`. The prepared assets stay in git, so the site itself depends on nothing.

**Evidence.** Old and new assets compared file by file as above; the page compared with the published one by screenshot.
