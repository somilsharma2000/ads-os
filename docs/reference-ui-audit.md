# Reference UI Deep Audit — Pinterest Pin (Modern Music App Dashboard)

Date: 31 Dec 2026 · Image inspected directly: 736×1106 px portrait panel.
User verdict on previous build: REJECTED — not like reference, oversized at 100% zoom, texture/shining missing. This audit is the rebuild checklist.

## Measured proportions (from image pixels, estimated by eye + colour sampling)
- Whole UI is ONE rounded panel floating on a textured blue-grey field; outer radius ≈28px at 736px wide (≈3.8% of width).
- Sidebar: ≈135px / 736px = **18.3% of width**, full height, radius ≈26px, dark slate gradient sampled #2c425a (top) → #21354d / #1a293e (bottom premium card). Inner top highlight line, soft outer shadow.
- Main area ≈81.7%: topbar, hero, 4 KPI, 2 chart cards, 2 content cards, bottom banner. Gutters ≈14–16px at 736px wide (≈2% of width), consistent everywhere.
- Hero card: width ≈560px, height ≈175px (ratio ≈3.2:1), dark slate #3c5468–#576e7e, subtle horizontal brushed texture, radius ≈20px, shelf-like bottom edge shadow.
- KPI cards: 4 equal, each ≈128×170px (portrait-ish 0.75:1), radius ≈20px, pastel fills sampled: aqua #64a9ae→lighter top, blue-grey #a9c3d4, icy #c3dcea with frost texture, lavender #9a9cc4. Icon tile top-left ≈40px clay square, label 13px, number ≈26px bold, sub 11px.
- Chart/content cards: radius ≈20px, fill slightly lighter than background (#aebfca family), frosted.
- Bottom banner: pill-ish wide card radius ≈22px, teal pill button right.

## Typography scale (relative to 736px width)
- Page heading "Dashboard" ≈27px (3.7% width), bold, white with soft emboss shadow.
- Hero headline ≈19px, support 13px. Card titles ≈14px semibold dark slate.
- KPI number ≈26px, label 13px medium, sub 11px.
- Nav label 13px, icon ≈20px. Search placeholder 12px.
- KEY LESSON: at laptop 1280px the reference density means base ≈13–14px, heading ≈21–22px, KPI number ≈23–24px — NOT 15px base / 27px heading / 32px KPI (previous build = oversized at 100%).

## Texture / shining (the rejected gap)
- Background: blue-grey #93a9b6–#a9bdc8 with fine grain/noise + vignette darkening at edges. Not flat.
- Every card: top inner highlight (inset 0 1px 0 rgba(255,255,255,.65)), soft drop shadow below, slight inner bottom shade — claymorphism "puffy" edge.
- Icon tiles & buttons: glossy gradient (light top → saturated bottom), inset highlight + drop shadow = 3D clay.
- Sidebar nav icons embossed (light top edge), active item = pale pill #c9d8e2 with dark text + teal icon, raised shadow.
- Search pill: inset shadow (pressed-in), pale fill #adbdca.
- Teal buttons: pill radius, gradient #2f8f96→#1f6f7a, white text, glossy top highlight.
- Avatar: circular, ring highlight, raised.

## Palette (sampled)
Sidebar #2c425a→#1e3049 · bg #98acb7 · card #aebfca · hero #43596b · teal #1f7a82 · aqua KPI #7fc4c2 · blue KPI #a9c3d4 · icy KPI #c3dcea · lavender KPI #a8a9d4 · ink #1d2c3c · muted #3d5266.

## Adaptation rules for Ads OS (not a copy)
- Laptop-first: sidebar 216px at 1280 (≈17%, close to 18.3%), shell padding 14px, gaps 14px, content max 1180px.
- Compact density: base 13.5px, h1 21px, KPI 23px, card padding 16px, nav row 40px, buttons 40px pill.
- Keep: English, minimal, no fake buttons/charts, real data only, data key adsos-v1, all views/functions.
- Phone: separate simplified bottom-bar design (secondary).
- Contrast: dark ink on pastel/light cards; pale text only on dark sidebar/hero.

## QA checklist (checker must verify each)
1. Sidebar ≈17–18% at 1280, dark slate gradient + inner highlight + radius ≥24.
2. Textured (noise) background, not flat colour.
3. Cards have inset top highlight + soft shadow + radius 18–22.
4. KPI pastel 4 colours + clay icon tiles.
5. Active nav = pale pill, dark text.
6. Search = inset pill. Buttons = glossy teal pills.
7. Scale: h1 ≤22px, KPI number ≤24px, base ≤14px (not oversized at 100%).
8. Hero dark textured card, compact height.
9. Screenshot at 1280×800 compared side-by-side with this audit.
