# AlertStory — Architecture and design

## Product architecture

- **Prototype runtime:** Static multipage website. No backend, account store, or external dataset transfer is present in this MVP.
- **Frontend:** Semantic HTML documents per page, one shared CSS system, and vanilla JavaScript modules. `app.js` owns page rendering and interactions; `engine.mjs` contains deterministic CSV parsing, normalization, correlation, evidence construction, and risk scoring, with no DOM dependency.
- **State:** Built-in demo data is deterministic. Uploaded CSVs are parsed locally in the browser and retained in `localStorage` so navigation does not lose analysis. Users may clear the local dataset from Upload. Do not claim secure deletion or production confidentiality.
- **Charts:** Chart.js loads from its public CDN for dashboards and analytics; charts summarize current demo/upload records, not detector accuracy.
- **Future integration seam:** `api.js` documents proposed `/api/...` endpoints for FastAPI. It makes no requests until a backend is configured; uploads and analysis remain client-side.
- **Testing:** Node's built-in runner covers valid and malformed CSVs, deterministic correlation, score bounds/thresholds, evidence, and timeline ordering.

## Page routes
`/`, `/login.html`, `/dashboard.html`, `/incidents.html`, `/incident.html?id=<incident-id>`, `/timeline.html?id=<incident-id>`, `/upload.html`, `/analytics.html`, `/help.html`, and `/privacy.html`. Routes are mirrored in `manus-routes.json`.

## Visual direction: editorial grid console
The supplied reference shows a restrained light canvas, hairline modular grid, framed content, oversized geometric display typography, compact mono labels, and orange action accents. AlertStory adapts that visual language for analyst work: editorial, precise, and evidence-forward rather than imitating the portfolio content itself.

**Design Movement:** Swiss/editorial grid meets a high-contrast security operations workbench.

**Core Principles:** (1) Put incident priority and the next useful action first. (2) Use color semantically and sparingly. (3) Keep evidence inspectable and linked to observed records. (4) Make dense navigation and data legible across desktop and mobile.

**Color Philosophy:** A warm paper-gray surface and black typography mirror the reference's calm canvas and thin rules. AlertStory orange anchors actions and focus; red, amber, and green retain severity/status meaning. Data tables use strong contrast over pale surfaces.

**Layout Paradigm:** A narrow, horizontal global header sits above a fine-lined editorial workbench. Dashboard metrics and evidence panels align on shared rule lines; tables remain full width. At small sizes, navigation wraps into an accessible horizontal rail.

**Signature Elements:** An orange-bracket “A” signal mark; precision hairlines and grid intersections; oversized monospaced/technical page titles with compact mono metadata.

**Interaction Philosophy:** Every prominent control has a useful outcome. Search/filter/sort update visible incidents; rows open stable incident pages; upload reports validation and processing counts; evidence and score factors expose their source. Confirm destructive clearing and reset only local demo state.

**Animation:** Restrained 140–220ms transitions for focus and route content; no distracting movement; honor `prefers-reduced-motion`.

**Typography System:** System sans-serif for readable interface prose; monospace labels/numerals for scores, timestamps, IPs, IDs, and section headings. Oversized, tightly tracked uppercase display type appears sparingly in page titles and the landing hero.

**Brand Essence:** “Turn alert noise into an investigation you can explain.” Personality: composed, precise, evidence-led.

**Brand Voice:** Headlines are direct; controls state what happens; explanations distinguish observation from inference. Example: “Four signals. One incident worth investigating.” “Risk score is a prioritization aid, not a probability of attack.”

**Wordmark & Logo:** Custom square signal glyph with a clipped orange leading bracket and a white “A” monogram, paired with the AlertStory wordmark. In the light theme the mark remains white/orange against its dark field.

**Signature Brand Color:** Signal orange `#f36b22`.

## Implementation constraints
Keep HTML, CSS, JS, tests, and docs separate, with no framework. Do not encode credentials or treat demo login as authentication. Use only parsed-record evidence in incident explanations; label-derived evidence must be identified as such. Avoid claims of production accuracy, live monitoring, or an API connection.
