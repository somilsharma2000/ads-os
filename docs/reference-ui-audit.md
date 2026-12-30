# Reference UI Deep Audit — Pinterest Pin (Modern Music App Dashboard)

Date: 31 Dec 2026 · Reference image downloaded and inspected directly: 736×1106 px.
User verdicts so far: previous builds REJECTED — not like reference, oversized at
100% zoom, texture/shining missing, dead side gutters, sidebar void, orphan text.
This audit was re-measured part by part, then rechecked for its own errors
(see "Recheck" at the end). It is the rebuild + QA checklist.

## Part-by-part measurements (image pixels, colour sampled with PIL)

### Whole panel / background
- One rounded panel fills almost the whole frame; outer margin ≈14–18px at
  736px wide (≈2.2%), outer radius ≈28px. The panel FILLS the screen — there
  are no dead side gutters. Lesson: app shell must be full-width on laptop,
  small even padding, never a centred max-width column.
- Background sampled: #9eb2be (top) → #90a6b3 (gutter) — blue-grey, visibly
  grainy/frosted with vignette. Grain is clearly visible at 100%, not a
  5%-alpha whisper. Lesson: two-tone noise (light + dark) at visible alpha.

### Sidebar (≈135px / 736px = 18.3% width, full height, radius ≈26px)
- Fill sampled #30465e (top) → #1f3449 (plain mid) → #1c2d40 (bottom card).
  Inner top highlight, soft outer shadow, slight grain.
- Top: large circular avatar (≈86px, ring highlight, raised), greeting under it.
- Nav: 7 items, icon ≈20px + label 13px, rows generously spaced (≈52px pitch),
  active item = pale pill (sampled #94afbb family) with dark text + teal icon,
  raised clay shadow. Inactive icons embossed (light top edge).
- Bottom: darker inset premium card (crown, title, line, glossy teal pill
  button). NO empty void — avatar + spaced nav + bottom card fill the height.
  Lesson: 6 nav items alone leave a void; add a real "Today snapshot" card
  (live numbers) + quick action above the status card, and space nav rows.

### Top toolbar
- Heading "Dashboard" ≈27px bold, white embossed (3.7% of width).
- Search: long pale pill (sampled #899aa5), inset/pressed shadow, icon left,
  placeholder 12px. It takes the middle space — not cramped.
- Right: circular bell (badge) + teal profile circle, raised clay.
  Lesson: heading left, search flexes in middle, date/profile right with air.

### Hero card (≈560×175px, ratio ≈3.2:1, radius ≈20px)
- Dark slate sampled #475e6e–#5e7483, horizontal brushed texture, shelf-like
  bottom edge. Headline ≈19px, support 13px, glossy teal pill CTA.
- Lesson: compact height, one headline + one line + one number/action.
  Do not repeat status copy that already lives elsewhere.

### KPI cards (4 equal, each ≈128×170px portrait, radius ≈20px)
- Pastel but RICH, not washed: aqua body sampled #81b3ba, lavender body
  #727a9f, icy/blue-grey between. Top of each card lighter (gloss gradient).
- Clay icon tile top-left ≈40px square, raised, glossy. Label 13px medium,
  number ≈26px bold, sub 11px. Content fills the card — tile, then label/
  number/sub grouped low. No tiny icon floating in empty space.
  Lesson: tile ≥42px, icon ≥22px, min-height with label group pushed down,
  deeper pastel stops (dark ink still ≥4.5:1 — verify each stop).

### Chart / content cards (radius ≈20px)
- Fill slightly lighter than background, frosted grain, clay edge
  (inset top highlight + inner bottom shade + soft drop shadow).
- Bar chart bars fully rounded, glossy; donut thick with legend dots.
- List rows: thumbnail, title, sub, circular teal action right.
- Lesson: empty states must be solid clay inset panels — dashed placeholder
  boxes break the clay language and look unfinished.

### Bottom banner
- Wide pill-ish card radius ≈22px, small mascot left, two lines, glossy teal
  pill button right. One message only.

### Type scale (relative to 736px)
- Heading 27px (3.7%), hero headline 19px, card title 14px semibold,
  KPI number 26px, label 13px, sub 11px, nav 13px.
- At laptop 1280–1920 the panel is WIDER, so density stays compact:
  base 13.5px, h1 21–22px, KPI number 23–26px. Bigger screen = more air and
  wider cards, not bigger fonts.

### Texture / shining recipe
- Grain: fine noise over background, sidebar, hero, cards, KPIs.
- Every card: inset 0 1px 0 rgba(255,255,255,.65) top highlight,
  inset bottom shade, soft drop shadow = puffy clay edge.
- Buttons/tiles: glossy gradient (light top → saturated bottom) + highlight.
- Search/inputs: inset shadow (pressed in). Active nav: pale raised pill.

## Live-screenshot defects (owner laptop) → fix map
1. Stray "Search leads" orphan text top-left → remove visually-hidden label
   element (it rendered), use aria-label on the input.
2. Huge dead side gutters (centred 1410px shell) → full-width shell,
   padding 18px, no max-width. Sidebar 232px flush in the grid.
3. Sidebar empty void in middle → spaced nav rows (46px) + real Today
   snapshot card (spend / good leads / bookings, live) + Add lead button
   above the status card.
4. Duplicated empty/status copy → status said ONCE (sidebar card); remove
   KPI source line, hero status repeat, footer manual-entry repeat;
   distinct empty-state texts per card.
5. KPI empty space, tiny icons → tile 44px / icon 22px, min-height 138px,
   label group anchored low.
6. Dashed placeholder boxes → solid clay inset empty panels.
7. Budget track looks like disabled input → 16px track, darker inset groove,
   glossy fill, 0 / 70 / 90 / Cap tick labels under it.
8. Header cluster cramped → search flexes (max 520px), date as clay pill,
   profile separated, 18px gaps.
9. Repeated status noise → see 4.
10. Washed pastel, invisible grain → deeper pastel stops sampled above,
    two-tone grain at visible alpha on every surface.

## Adaptation rules (not a copy)
- English, minimal, premium, no fake buttons/charts/trends; real data only;
  data key adsos-v1; all views/functions kept. Phone = separate design.
- Contrast: dark ink on pastel; pale text only on dark sidebar/hero.

## Recheck (audit checked against itself)
- Sidebar 135/736 = 18.3% ✓. At 1280, 232px = 18.1% ✓ (216px was 16.9% —
  slightly narrow vs reference; corrected to 232px).
- KPI number 26px at 736 wide; scaling by width to 1280 would give 45px —
  WRONG for laptop (reference is a portrait panel). Compact 23–26px kept ✓.
- Sampled KPI body colours are mid-tones; white text on them would fail
  contrast — dark ink #16242f on the lightest stop verified in QA ✓.
- Grain alpha: previous .05 white-only was invisible in screenshot;
  raised + dark grain added; must still not hurt text contrast ✓.
- Full-width shell vs reference outer margin 2.2%: 18px padding at 1280 =
  1.4%, at 1920 = 0.9% — acceptable, panel fills screen like reference ✓.

## QA checklist (checker must verify each)
1. Shell full-width: no max-width, no dead gutters at 1920.
2. Sidebar 232px, dark slate gradient + grain + highlight, radius ≥24,
   no void (snapshot + status cards present, live numbers).
3. Visible two-tone grain on background/cards/KPIs.
4. KPI: richer pastel, tile 44px, min-height, label group low.
5. No dashed borders anywhere. No orphan "Search leads" label element.
6. Status copy appears once (sidebar); hero/footer do not repeat it.
7. Budget bar: 16px groove + tick labels, colours ok/alert/stop.
8. Header: search flexes, date pill, profile separated.
9. Buttons consistent height (42px, small 40px), glossy teal pills.
10. Tests pass; data key unchanged; phone bottom-bar design intact.

## Deep visual audit 31 Dec 2026 (user reference 543x796 + owner screenshot)
Reference measured: outer margin ~1.5% frame; sidebar ~110/543=20% portrait (adapted 224px laptop, not stretched);
avatar ~13% width circle + greeting; nav rows ~6% height, filled clay icons, active pale pill only;
bottom premium card crown+teal pill; toolbar embossed title, inset search pill, bell+profile circles;
hero character left / text centre / plant right / teal pill; KPI pastel aqua/blue/ice/lavender (sampled
bg #a3b6c2, sidebar #3c5067, hero #44596a, KPI #548b86/#7f999f/#9ebac3/#606687), clay tile, label/number/sub;
chart card vertical rounded bars + donut legend; list thumbnails + circular play; banner star + pill.
Portrait->laptop adaptation: keep density/proportions, cap shell 1440px, do not stretch cards full-bleed.
Mistakes found in ours: copied music icons (note/heart/clock/flame), no hero character/plant, no crown/star,
letter avatar, no donut, horizontal bars only, recent leads no thumb/call circle, gold favicon off-palette,
visible sidebar scrollbar, KPI/hero too wide-empty at 100%, approval input+button oversized full-width,
manual card cramped, sparse header. Fixes: ads icons wallet/users/calendar/target, SVG operator+plant+crown+star,
donut from real hot/warm/cold, thumb+call circle, compact density (14px gaps, KPI 116px, shell 1440),
hidden scrollbar, primary button auto width, bell button to approvals, greeting.

Frontend domain deconstruction: visual language (clay slate/teal/pastel), motion (card entrance stagger,
hover lift, nav slide, button shine sweep, view rise; reduced-motion kills all), graphics/icons/illustration
(SVG operator/plant/crown/star, ads icon set), typography (13.5 base, 22 h1, 25 KPI, tabular nums),
color system (sampled reference palette, contrast-checked ink), spacing grid (14px gaps, 1440 shell),
texture/shine (two-tone grain, inset highlight, glossy pills), interaction states (hover/focus-visible/
press scale, input focus ring), transitions (view/card/bar/donut), micro-interactions (bell, call circle,
badge), loading/empty (honest empty states, no fake skeleton data), accessibility (labels, aria, 40px+ targets),
responsive (laptop sidebar / phone bottom bar, art hidden small), performance (single file, no external requests).

## New reference 31 Dec 2026 — monochrome glass (user: use this one)
Image 736x552 downloaded/inspected/PIL-sampled: shell #d3d3d3 dominant,
white #ffffff cards/sidebar, black #000000 anchors/active pill/circular
icon buttons, greys #d8d8d8-#f4f4f4. Layout: frosted rounded shell,
white sidebar card (~17% width) black active pill, large black heading,
date line, segmented Day/Week/Month/Year, overlapping black circle +
white pill search/bell, white cards radius ~24-28 soft shadow, black
silk/liquid panels, pill rows, thin line sparkline, airy negative space.
Adaptation: shell blur 18px radius 38, sidebar 212px white, h1 36px,
segmented Overview/Leads/Reports (real view switch, aria-pressed synced),
black-circle search icon overlapping white pill, black bell, hero/banner/
status = black silk (layered radial + repeating-radial waves), KPI white
cards black circular tiles, lead rows grey pills, donut monochrome
#111/#8a8a8a/#d4d4d4, 7-day lead sparkline from real lead dates.
Contrast fix vs reference: secondary #4b4b4b on white, focus 3px black,
semantic red/amber/green kept only for status. Motion: 250ms cubic-bezier
hover lift, view rise, button press; reduced-motion kills all.
Phone separate: shell full-bleed, bottom bar white/black active.
