# Lumière Australia — Official Website (`lumiereau`)

Official bilingual (English default + `/zh/` Chinese mirror) static website for **Lumière Australia**, a Melbourne-based consultancy for consumer and lifestyle brands across Australia and Asia.

---

## 1. Architecture & Outputs

Running `python3 build.py` (zero external dependencies) generates two synchronized deliverables from a single content & design source:

1. **`dist/` — Production & Preview Multi-Page Static Site (Netlify-ready)**
   - **English (default)**: `/`, `/about/`, `/services/`, `/selected-work/`, `/selected-work/<brand>/`, `/contact/`
   - **Chinese (`/zh/` mirror)**: `/zh/`, `/zh/about/`, `/zh/services/`, `/zh/selected-work/`, `/zh/selected-work/<brand>/`, `/zh/contact/`
   - Every page includes independent `<title>`, `<meta name="description">`, `<link rel="canonical">`, mutual `hreflang` (`en`, `zh-Hans`, `x-default`), Open Graph tags, plus `dist/sitemap.xml` and `dist/robots.txt`.
   - Page-level `English / 中文` switcher stays on the corresponding page (never resets to Home).
2. **`Lumiere-Preview.html` (and `lumiere-australia-handoff/lumiere-australia.html`) — Single-File Offline Preview**
   - Self-contained single HTML file with inlined unmodified SVG wordmarks (`1.svg` / `2.svg`) and optimized atmospheric imagery for zero-server local review (`file://`).

---

## 2. Visual & Interactive Design Highlights

- **Original Unmodified SVG Wordmarks**: Uses original `assets/logo-black.svg` (`1.svg`) on light surfaces and `assets/logo-white.svg` (`2.svg`) on dark surfaces via CSS aspect-ratio framing—zero glyph alteration or stretching.
- **01 & 03 · Dual-State Floating → Full-Width Navigation**: Unobstructed full-bleed hero at the top of Home; scrolling reveals a frosted floating capsule navigation bar that smoothly expands into a pinned full-width top bar (and reverses on scroll-up).
- **02 · Full-Screen Atmosphere Hero Carousel**: Edge-to-edge atmospheric carousel with minimal editorial lockup, slide progress controls, and pause/play support (`prefers-reduced-motion` aware).
- **03 · Editorial Brand Intro Transition**: Bold geometric left thesis paired with fine serif lead copy, generous whitespace, and direct paths to Services, Selected Work, and Contact.
- **04 · Interactive Keyword Backdrop & Process Hover Cards**: Underlined core capabilities cross-fade full-screen imagery on hover/focus/tap; About's 4-stage `How we work` grid reveals bordered editorial explanations on hover/focus.
- **05 · Scroll-Illuminated Service Outcomes**: Outcome sentences progressively illuminate on scroll and connect directly to the four core service pillars.
- **06 · Selected Work Quadrant Grid**: Interactive 5-brand quadrant grid with hover visual reveal and 4-quadrant project framework pages (`Context → Challenge → Strategy → Execution`), paired with the three core brief breakdowns (zero fabricated metrics or quotes).
- **07 · Contact Cinema Stage & Honest Dual-Mode Form**: Live 60fps studio chiaroscuro light-and-silk canvas stage with centered display typography, black `CONTACT` button + pink arrow, and honest form handling (local `.txt` brief validation/download while inbox routing is pending verification; ready for instant endpoint or Netlify Forms activation).
- **08 · Dark Editorial Footer with Sibling Linked-Dimming**: Deep obsidian footer with white SVG wordmark, two navigation groups featuring sibling linked-dimming on hover, and a `Work with us` white capsule morphing on hover.

---

## 3. Local Development & Pre-Launch Configuration

```bash
# Rebuild dist/ and single-file previews
python3 build.py

# Preview multi-page clean URLs locally
python3 -m http.server 8080 --directory dist
```

All launch switches live in [`launch-config.json`](./launch-config.json):

| Field | Default (`preview`) | Production Cutover Value |
|---|---|---|
| `site_url` | `"https://lumiereaustralia.com.au"` | Confirm canonical root vs `www` |
| `allow_indexing` | `false` (`noindex,nofollow`) | Set `true` after DNS & QA sign-off |
| `public_enquiry_email` | `null` | Set verified mailbox (e.g. `"contact@lumiereaustralia.com.au"`) after MX/Workspace test |
| `form_mode` | `"preview_download"` | Set `"netlify_forms"` (with `"netlify_forms": true`) or `"endpoint"` |
| `show_authorized_brands` | `true` | Toggle authorized brand grid on Home & Selected Work |
