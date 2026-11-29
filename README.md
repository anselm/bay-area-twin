# Bay Layers

[Live scene](https://anselm.github.io/bay-area-twin/) · [Backdrop widget](https://anselm.github.io/bay-area-twin/?backdrop=1) · [Embed examples](https://anselm.github.io/bay-area-twin/embed.html)

![Bay Layers animated backdrop](media/bay-layers-backdrop.gif)

A visual exercise in imagining what a whole-systems model might consist of, using four layers of San Francisco Bay: earth and seabed, natural forces, living systems, and the built world. It illuminates a possibility and asks if, and how, connecting these systems could be useful. The shared view is a starting point for that inquiry; the relationships and models still need to be investigated.

## Practical directions

[Use cases and regional portability](docs/UTILITY-AND-PORTABILITY.md) describes twelve grounded applications and the evidence/models they would require. [Location event API](docs/EVENTS.md) documents externally supplied, temporary location pulses.

The default camera mixes close bridge passages and city observation with broader landscape views. It opens near Treasure Island, flies through the Bay Bridge, lingers beside Transamerica, passes through Golden Gate and looks back at the city. A changing landscape destination follows before the next close journey. Default speed is **2**, half the previous setting. The authored bridge flight remains available with `camera=tour` (about 55 seconds at speed 2). Existing embeds with an explicit `speed=4` retain that override; remove it or change it to 2.

Sparse red aviation-style beacons are **illustrative**, not a surveyed lamp inventory. No events appear automatically: the host supplies them through `bay-layers:event` or `window.bayLayers.showEvent()`.

## Development notes

Read the [devlog](devlog/README.md) for a short, retrospective account of the prototype, static-data decisions, regional coverage, embedding and camera choreography.

## Run

No installation or API key is required. Three.js 0.180.0 and OrbitControls are vendored with the upstream MIT license.

```sh
npm run dev
```

Open http://127.0.0.1:4177. Any ordinary static server can serve `dist/`.

## Explore

- Drag to orbit, scroll/pinch to zoom, right-drag to pan. Zoom now reaches bridge-detail scale; orbit can also reveal the undersides of layers.
- Select a layer to emphasize it; select again to show the full stack.
- Use separation or Bring together to assemble the systems onto shared geography.
- Scrub the day/night cycle or pause motion. Space pauses when focus is outside a control; number keys 1–4 select layers; Escape clears layer focus.
- Behind the layers describes sources and the distinction between mapped and illustrated systems.
- `?backdrop=1` hides the interface and retains motion and place annotations, with a 30 fps cap. `?embed=1` provides a compact interactive header. `embed.html` gives an iframe example.
- Reduced-motion preference starts paused with orbit off; the user can start it explicitly.

## Data and honesty

`dist/assets/sources.json` is the source manifest. Every mapped layer is read from the [esimv1 data warehouse](https://data.earthlight.cloud), which holds this slice as the place `san-francisco-bay`; `scripts/warehouse.py` lists the six products and their dates. The NOAA F32 elevation/bathymetry grid is real, with historical and mixed-datum sources, resampled to 513×513. The terrain mesh uses 129×129 vertices. Its vertical scale is intentionally exaggerated.

The buildings are OpenStreetMap outlines over the whole slice, 316,000 of them, each with one height and a note of where it came from: San Francisco's 2010 lidar survey of the footprint of like size at the same place, the map's own height or storey tag (also where the survey is plainly older than the building, as with towers finished since 2010), Microsoft's estimate, or a guess from neighbouring buildings or from the building's kind and size. The page draws 23,850 of them: in the city the tallest of each thousandth-of-a-degree cell and then the tallest of the rest up to 14,000, and outside it the tallest of each coarser cell (9,850). Of those drawn, 13,217 carry a surveyed height and 8,445 Microsoft's estimate. They are footprint extrusions, not photogrammetric facades, and a sample, not a census. Bridge towers and anchorages mapped as buildings are left out because the page draws its own bridges.

Roads are OpenStreetMap centrelines of the classes residential and above, 28,653 over the slice. The 8,000 street-tree points come from a 73,384-tree copy of the city's inventory last edited in 2018, a historical snapshot. They are taken as runs of forty consecutive tree numbers, about every ninth run, so that stretches of tree-lined street show as lines. SF park vegetation sketches, animal tracks, utility routes, vehicle movement, solar changes, wind and currents are illustrative, not live observations or calibrated forecasts. Golden Gate/Bay Bridge and landmark silhouettes are geographically positioned but artistically constructed.

This is a visual explanation of a twin's component systems, not an operational predictive Bay Area twin. Data provenance remains available within the interface rather than being implied by realistic motion.

## Architecture

- Buildless ES modules, Three.js WebGL2, merged building/line geometries, batched particles, shared coordinates and deterministic procedural sketches.
- All geographic data and geometry are bundled snapshots; no runtime map API, analytics, or external CDN calls. Compressed geometry loads in parallel; the terrain appears before the city finishes assembling. Rendering pauses offscreen and in hidden tabs.
- `dist/main.js`: scene, geographic transforms, render batches, motion and controls.
- `dist/style.css`: wide hero, mobile and compact embed layouts.
- `scripts/warehouse.py`: the six warehouse products the model reads, each at a fixed date, and the reader that checks each against the checksum in its catalogue entry.
- `scripts/prepare-from-warehouse.py`: buildings and roads. Python's standard library only.
- `scripts/prepare-data.py`: the elevation grid, streams, Marin vegetation and street trees. Needs Pillow and NumPy.

Three.js was chosen to keep iteration focused on the composition, data and interaction. It can also support a later WebGPU renderer. Moving this custom GLSL-free scene to the WebGPU/TSL material stack would still require compatibility testing. Raw WebGPU is not currently justified by measured performance needs; it remains an option if compute-heavy model coupling becomes central.

## Useful next passes

1. Broader spatial building coverage and more carefully modeled landmarks.
2. Real regional canopy/landcover instead of forest sketches; current tree data where available.
3. Observed weather and tide snapshots, each with timestamps and uncertainty.
4. A small explicit intervention with a documented model and feedback path.
5. Profiling on target embedded/mobile devices before choosing a WebGPU migration or tiled streaming strategy.

## Life in the layers

The built layer includes brighter moving city headlights, two-way bridge traffic, three quiet sailboats, and a schematic twin-bore BART crossing with moving trains. Selecting the built layer emphasizes the crossing and reveals its label. The living layer includes an occasional whale silhouette and a short surface ripple/spout. These motions are intentionally expressive rather than time-realistic. They pause with the shared playback control. The BART alignment/depth is approximate and animal movement is not tracking data.

## Static data preparation

Visitors fetch only files from this site. The data warehouse is contacted only when deliberately rebuilding the prepared assets; development and deployment do not refetch anything. This repository asks no other service for data.

```sh
# Cut every mapped layer from the warehouse and prebuild packed city geometry and terrain contours (Python, Pillow and NumPy required).
npm run data:prepare
# Or only the buildings and roads (needs no Python packages).
npm run data:built
# Or rebuild geometry alone from the existing prepared data.
npm run prepare:geometry
```

Commit the prepared `dist/assets/` files with the site. Raw downloads are cached under `scripts/cache/` and excluded from source control. The browser uses gzip assets with native decompression, with uncompressed equivalents for older browsers. Data are historical samples, not live feeds. The backdrop's wind, traffic, fog, animals and day/night cycle are illustrative. Decorative building lights fade with the day/night cycle.

## Hydrography

`scripts/prepare-data.py` takes the streams from the warehouse's copy of EPA's NHDPlus V2 flowlines (`water/nhdplus-v2`) and keeps the 75 reaches typed stream or river, smaller streams included. The cyan channels follow the terrain in the earth layer. Medium-resolution mapped channels include intermittent streams and are not live flow measurements. Ocean grid lines and the survey-block walls are deliberately faint to let channels and coastlines carry the geography.

## Regional living and built coverage

`scripts/prepare-data.py` rasterises the Marin Fine Scale Vegetation Map's patches (`landcover/marin-fine-scale-vegetation` in the warehouse; CC BY 4.0, Tamalpais Lands Collaborative and Golden Gate National Parks Conservancy, via the state wildlife agency) to a 512-cell grid. The 2018 landscape classification and 2019 LiDAR mean stand heights distinguish forest, shrub and herbaceous patches. Dots sample mapped polygons, not individual tree positions. SF street trees remain a separate historical point inventory; SF park sketches remain illustrative.

`python3 scripts/prepare-from-warehouse.py` reads the slice's buildings and roads from the data warehouse (`buildings/massing/san-francisco-bay/2026-11-29` and `roads/osm/san-francisco-bay/2026-11-28`). Run `npm run prepare:geometry` afterward. A product there is never changed once made, so the same addresses give the same assets; to take a newer map, change a date in `scripts/warehouse.py` to a newer product. Major routes receive greater brightness. © OpenStreetMap contributors, ODbL 1.0; heights also from the City and County of San Francisco and Microsoft's Global ML Building Footprints. The frame includes only western Oakland/Berkeley, not those entire cities. Everything remains static at runtime.

## Develop and push updates

```sh
git clone https://github.com/anselm/bay-area-twin.git
cd bay-area-twin
npm run dev
# Edit, then check and publish source updates:
npm run check
git add .
git commit -m "Describe the change"
git push origin main
```

Prepared files in `dist/` are tracked: a fresh clone needs no dependency installation, data download or build. Raw downloads, local environment files and caches are ignored. The current maintainer checkout may use a `github` remote instead of `origin`; in that case use `git push github main`. GitHub Pages redeploys automatically after pushes to `main`.

The `.openai/hosting.json` file records an additional existing Sites deployment; it contains an identifier, not credentials, and GitHub Pages does not use it. Three.js retains its upstream MIT license. Dataset rights are separate: preserve source provenance and OpenStreetMap's ODbL attribution. This repository does not yet assign a license to the project's own code.

## Enable GitHub Pages

In GitHub repository **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions**. The included `.github/workflows/pages.yml` publishes `dist/` on pushes to `main`; it never contacts NOAA, ArcGIS or Overpass. For the suggested repository, the default project URL will be:

`https://anselm.github.io/bay-area-twin/`

Run the workflow manually from Actions if the first push happened before Pages was enabled. A custom domain can change the resulting URL; GitHub's Pages settings show the actual published address.

## Use as a wiki backdrop

Use the **Pages URL**, not a github.com source link or raw.githubusercontent.com URL. On the wiki page:

```html
<section class="twin-hero">
  <iframe
    class="twin-backdrop"
    src="https://anselm.github.io/bay-area-twin/?backdrop=1"
    title="Animated layered landscape of San Francisco Bay"
  ></iframe>
  <div class="twin-copy"><h1>Digital twins</h1><p>Your article introduction…</p></div>
</section>
<style>
.twin-hero { position: relative; isolation: isolate; min-height: 520px; background: #071019; }
.twin-backdrop { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; pointer-events: auto; z-index: -1; }
.twin-copy { position: relative; padding: 4rem; max-width: 40rem; color: white; }
</style>
```

`?backdrop=1` hides controls and retains annotations, uses a 30 fps cap, honors reduced-motion preferences, and pauses rendering when the iframe is offscreen or the tab is hidden. Backdrop mode now permits drag, zoom and pan by default. The default landscape exploration starts immediately and resumes smoothly 12 seconds after interaction. The wrapper above keeps the landscape interactive wherever article copy does not cover it. For a purely decorative version, add `interactive=0`, `pointer-events:none`, `aria-hidden="true"` and `tabindex="-1"`. For an interactive widget use the ordinary URL (or `?embed=1` for compact controls), remove `aria-hidden`, `tabindex` and `pointer-events: none`. `?transparent=1` can be combined with backdrop mode to let the host page's background show through.

An iframe isolates the scene's styles and Three.js from the wiki. Updating the Pages deployment updates every embedding page. For a stable article edition, use a separately hosted versioned copy. Alternatively copy `dist/` into your wiki's public assets under `bay-area-twin/` and change the iframe URL to `/bay-area-twin/?backdrop=1`; preserve the folder layout and attribution. No npm package or Git submodule is required.

Until 27 November 2026 the buildings and roads were fetched by this repository's own scripts from Overpass and from ArcGIS mirrors of municipal and OpenStreetMap data (a 20,000-footprint sample of the city, a partial street sample), and until 28 November the elevation, streams, vegetation and trees from NOAA, EPA and ArcGIS services. Those scripts are gone; the git history has them. The warehouse now does that fetching once, for this model and for others.

## Notes for agents embedding this widget

The top-left wordmark links to **digitaltwins.wiki** in a new tab and remains visible in backdrop mode, including transparent backgrounds. Keep iframe/wrapper pointer events enabled if visitors should be able to follow it. A host overlay or `pointer-events:none` on the iframe prevents clicks; for purely decorative iframes, provide an equivalent visible link on the host page.


- Prefer an iframe using `https://anselm.github.io/bay-area-twin/?backdrop=1`. Do not fetch JavaScript from raw GitHub URLs or inject this scene's styles into the host page.
- Use `&transparent=1` if the host background should show through. Plain backdrop mode has its own dark background. Give the iframe a real height; width alone will not size it correctly. Wide headers around 16:9 or 2:1 work well.
- For decorative backgrounds, set `aria-hidden="true"`, `tabindex="-1"`, and `pointer-events:none`; put article content above the iframe. Use the accessible interactive view separately if visitors need to explore or read provenance.
- No cross-origin fetch permission is needed to display an iframe. A host content security policy must allow `https://anselm.github.io` in `frame-src`. Same-origin policy prevents directly manipulating the widget DOM from another site. Use the documented `bay-layers:configure` postMessage API below to control the widget from its parent page.
- The complete deployable unit is `dist/`. If self-hosting, copy all of it, keeping paths relative and directory structure intact. Serve via HTTP(S), not `file://`. Three.js is vendored; geographic files are prepared snapshots with no runtime third-party API calls.
- Keep mapped data and illustrated motion clearly described. This is an explanatory scene, not an operational predictive twin. Preserve data-source links and OpenStreetMap attribution in the embedding page or an accessible credits link when backdrop mode hides the interface.
- Respect reduced motion and offer a static image fallback when appropriate. `media/bay-layers-backdrop.gif` is promotional media, not a reduced-motion fallback, because it animates too.
- For modifications, edit source files and run `npm run check`. Refresh geographic data only deliberately; commit prepared assets rather than raw download caches. GitHub Pages deploys `dist/` without a data fetch or build step.
- To update an embedding wiki, change only its iframe URL and wrapper CSS. Avoid copying the entire rendering implementation into the wiki unless self-hosting is an explicit requirement.

## Promotional media

- `media/bay-layers-backdrop.gif`: 11.4-second promotional descent from a middle-distance Bay overview through the Bay Bridge toward San Francisco. 560 × 315, 20 fps, 13.3 MB (decimal), looping with a short dissolve.
- `media/bay-layers-backdrop-mobile.gif`: the complete same flight at 360 × 203, 15 fps, 4.4 MB (decimal), for smaller uploads.
- `media/bay-layers-backdrop.mp4`: the same 11.4-second shot at 1280 × 720, H.264, 30 fps. Prefer this version when sharpness and smooth motion matter most.

Refreshed October 18, 2026. These are deliberately paced promotional shots, using the scene's authored bridge path with a continuous descent rather than recording a distant observation hold. Frames were advanced at fixed 1/30-second simulation steps to avoid capture-timing stutter. The GIFs trade resolution/palette for smoother motion within upload budgets; the video retains the full capture resolution.

The GIF is embedded at the top of this README. The live widget remains interactive and continuously rendered; the GIF is a promotional recording. Mapped geometry is historical/sampled and motion is illustrative. When sharing independently, retain a source credit such as “Bay Layers by Anselm Hook · NOAA / Marin vegetation map partners / municipal data / © OpenStreetMap contributors.”

## Embedding options and parent controls

Use the [embed configurator](https://anselm.github.io/bay-area-twin/embed.html) to preview a page color, transparency, camera and interaction and copy the exact iframe markup.

| Query option | Behavior |
| --- | --- |
| `backdrop=1` | Hide interface, keep place labels; mouse/touch interaction enabled by default. |
| `bg=transparent` | Fully transparent HTML/canvas; removes the dark vignette and distance fog. `transparent=1` remains an alias. |
| `bg=132c3d` | Solid six-digit hex background matching your page. Omit `#` in URLs, or encode it as `%23`. Distance fog matches the chosen color. |
| `camera=orbit` | Automatic slow orbit, as an alternative to the optional bridge tour. |
| `camera=explore` | Default: close Bay Bridge/city/Golden Gate passages interspersed with changing landscape destinations. At speed 2, linger for 8–12 seconds; close passages use a slower authored path, and broad transitions take at least 22 seconds. |
| `camera=tour` | Optional: a looping spline flight (about 55 seconds at the default speed) from Treasure Island through the Bay Bridge into SF, around Transamerica, out through Golden Gate and back over the Bay, with subtle turn banking. |
| `speed=2` | Camera speed multiplier, 0.25–12; default 2. A tour takes 110 ÷ speed seconds: `speed=1` is the original pace, `speed=6` takes about 18 seconds. Applies to orbit too; does not change traffic or the day/night cycle. |
| `camera=static` | No automatic camera movement; animated life still runs. |
| `interactive=0` | Disable mouse/touch model controls. Default is `1`; parent wrapper pointer events must also be enabled for interaction. |
| `parentOrigin=https%3A%2F%2Fyour-wiki.example` | Optional restriction on the embedding parent's control messages. |

Interactive transparent example (ensure that overlapping host content does not cover the entire iframe):

```html
<iframe
  id="bay-twin"
  src="https://anselm.github.io/bay-area-twin/?backdrop=1&amp;bg=transparent&amp;camera=explore"
  title="Explore the layered landscape of San Francisco Bay"
  style="width:100%;aspect-ratio:16/9;min-height:420px;border:0;background:transparent"
></iframe>
```

For a passive backdrop under article copy, add `interactive=0`, `aria-hidden="true"`, `tabindex="-1"` and `pointer-events:none`. That intentionally makes direct model control impossible; use parent controls when needed. For interactive embeds, remove those settings. Transparency reveals the host background; it does not recolor the luminous geometry for light themes.

The parent page can configure the widget without reaching across the iframe boundary. Send only to the widget's exact origin. Wait for `bay-layers:ready` before the initial configuration (use the same configuration again when replacing/reloading an iframe):

```js
const widget = document.querySelector('#bay-twin');
const widgetOrigin = new URL(widget.src).origin;
function configureBay(options) {
  widget.contentWindow.postMessage({type: 'bay-layers:configure', ...options}, widgetOrigin);
}
window.addEventListener('message', event => {
  if (event.source !== widget.contentWindow || event.origin !== widgetOrigin) return;
  if (event.data?.type === 'bay-layers:ready') {
    configureBay({background: 'transparent', camera: 'explore', interactive: true});
  }
});
// Call from your page's buttons:
// configureBay({playing: false});
// configureBay({camera: 'tour', speed: 6, playing: true});
// configureBay({camera: 'static'});
// configureBay({background: '#132c3d'});
// configureBay({separation: 0.82, focus: -1, reset: true});
```

Supported fields: `speed` (numeric, 0.25–12), `background` (transparent or six-digit hex), `camera` (explore/orbit/tour/static), `playing` and `interactive` (booleans), `separation` (0–1), `focus` (-1 for all layers, 0–3 for one layer), and `reset:true`. Messages are accepted only from the immediate embedding parent; add `parentOrigin` for a stricter origin allowlist. No arbitrary code or external data URLs are accepted. Reduced motion starts playback paused; a visitor-triggered Play action may explicitly resume it.

### Automatic camera choreography

The optional `camera=tour` preserves the earlier bridge journey; default `camera=explore` now favors broad landscape observation. In tour mode, it starts as soon as the terrain renders, follows a closed centripetal spline through points of interest, and gently banks into turns (capped below 4 degrees). The route mixes wide views with close centerline passes through the simplified Bay Bridge and Golden Gate towers, moving with the built layer when separation changes. Mouse/touch interaction takes over immediately; after 12 seconds idle, the tour blends back from the visitor's chosen view without a cut. Reduced motion still starts paused. Existing embeds explicitly specifying `camera=orbit` or `camera=static` retain that choice; remove that parameter or use `camera=tour` to adopt the tour. Host controls sending `playing:false` must also be removed or resumed for autoplay.

Historical note: the camera initially moved to `speed=4`; the current default is `speed=2` for a more majestic pace. Use the URL parameter or parent message `{type: "bay-layers:configure", speed: 6}` to adjust it. Speed changes preserve tour progress and the idle takeover behavior.

### Bridge fly-throughs

The tour now descends into the built layer and follows both bridge centerlines between the stylized tower crossbars, then returns to wider landscape views. Close passes tighten camera following so smoothing does not cut across the bridge line. The camera near plane is 0.02 scene units and manual minimum orbit distance is 0.4 (previously 85), allowing visitors to explore details after taking over. These are artistic fly-throughs of simplified geometry, not navigation-grade collision simulation.

### A continuous journey, with a separate gaze

The current route enters westbound through the Bay Bridge after observing Treasure Island, cruises into SF, circles the modeled Transamerica Pyramid, follows the waterfront through Golden Gate, then climbs out and sweeps its gaze back toward the city before closing the loop over the Bay. Flight position and observation targets are authored as separate closed splines. A damped, rate-limited camera orientation prevents abrupt angle reversals when a target passes nearby; at default speed, observation turns are capped at 75 degrees per second. Manual takeover and idle resumption preserve the current viewing direction. The opening view now starts on this route. This supersedes the earlier disconnected landmark circuit.

Pages automatically versions the entry JS/CSS URLs from their content hashes to avoid stale camera code in cached embeds. For other static hosts, run `npm run prepare:release` before uploading `dist/`; this only rewrites local asset URLs and never fetches data.
