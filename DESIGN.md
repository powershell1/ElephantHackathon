# Design

A warm field-research-journal system: an earthy, tactile surface carrying crisp,
exact data. Warmth comes from the surface, clay accent, and serif display — never
from a cream-default body. Built with Next.js (App Router) + Tailwind CSS v4.

## Theme

Light, warm, grounded. The scene: a researcher at a worn wooden desk in a field
camp, reviewing elephant photos in a leather-cornered logbook by warm afternoon
light. Surface is muted khaki-stone paper; ink is near-black forest green; the one
warm action color is terracotta clay. Committed-but-restrained color strategy: the
surface and type carry the mood, a single clay accent carries every action.

## Color

OKLCH. Tokens defined in `app/globals.css` under `@theme`.

| Token            | OKLCH                   | Role |
|------------------|-------------------------|------|
| `--color-canvas` | `oklch(0.903 0.022 96)` | App background (warm khaki-stone, paper-grain overlay) |
| `--color-surface`| `oklch(0.945 0.015 96)` | Raised panels / insets |
| `--color-sunk`   | `oklch(0.872 0.026 92)` | Wells, upload dropzone, image stage |
| `--color-ink`    | `oklch(0.268 0.028 152)`| Primary text (near-black forest) |
| `--color-muted`  | `oklch(0.438 0.030 140)`| Secondary text — verified ≥4.5:1 on canvas |
| `--color-line`   | `oklch(0.812 0.022 100)`| Hairline borders |
| `--color-forest` | `oklch(0.448 0.098 158)`| Brand / primary; headings flourish, enrolled state |
| `--color-clay`   | `oklch(0.562 0.142 44)` | Accent: actions, selected box, score fill, best match |
| `--color-clay-ink`|`oklch(0.392 0.130 42)` | Clay text on light (for AA on chips) |

Detection box: clay stroke + soft outer glow; **selected** box brighter/heavier.
Enrolled chips use forest; the active/best match uses clay.

Contrast: `--ink` on `--canvas` ≈ 10:1; `--muted` on `--canvas` ≈ 5.4:1. Clay
text uses `--clay-ink` when on light surfaces to hold AA.

## Typography

Pair on a contrast axis (serif display + humanist sans + mono numerals), loaded
via `next/font/google`.

- **Display / headings — Fraunces** (variable serif, optical, literary character). `text-wrap: balance` on h1–h3. Hero clamp max ≤ 5rem.
- **Body / UI — Inter** (humanist sans). Body line-length capped 65–75ch.
- **Numerals / scores — JetBrains Mono.** All similarity scores, dimensions, counts — the instrument readout.

Letter-spacing on display ≥ -0.02em. Weights: Fraunces 400/600, Inter 400/500/600.

## Layout

- Single-screen workspace, no scrolling battle. Two-column on desktop: **image stage** (left, larger) + **action/results rail** (right). Stacks to one column under ~900px.
- A slim **enrolled gallery strip** along the bottom (horizontal scroll), always visible so the user sees the growing reference set.
- Generous, varied spacing (Tailwind scale, rhythm not uniform). Flexbox for the rail, CSS grid only for the gallery thumbnails (`auto-fit, minmax(96px,1fr)`).
- No cards-for-everything; panels are defined by surface + hairline, not boxes-in-boxes. No nested cards.

## Components

- **UploadDropzone** — sunk well, dashed clay hint on drag-over, clear single CTA.
- **ImageStage / ImageCanvas** — image with absolutely-positioned box overlays positioned as % of natural size (recomputed on load/resize) so they stay aligned responsively.
- **ElephantBox** — focusable `<button>`; rest = clay hairline + faint glow, hover = brighter, selected = heavy clay + label tag. Confidence shown in mono.
- **ActionPanel** — on select, slides into the rail: two unambiguous actions, *Add label* / *Search matches*.
- **MatchResults** — ranked rows: thumbnail + label + **ScoreMeter** (mono score). Best match emphasized with clay.
- **ScoreMeter** — horizontal fill bar, width = score, clay fill, mono value at end.
- **GalleryStrip** — enrolled thumbnails with labels; empty state when nothing enrolled.
- **EmptyState / states** — no-elephants-detected, empty-gallery-on-search, loading (model warming), error.

## Motion

Intentional, with reduced-motion alternatives throughout.

- Detection boxes: **staggered** scale(0.96→1)+fade reveal as results land (each box in sequence, not one uniform reflex). Ease-out-expo.
- ScoreMeter: width fills from 0 → score on mount, ease-out-expo (~600ms).
- ActionPanel + MatchResults: slide(8px)+fade in.
- Enrolled thumb: pops into the strip on successful enroll.
- `@media (prefers-reduced-motion: reduce)`: all of the above become instant or a plain crossfade; meters render at final width immediately.

## Bans honored

No side-stripe borders, no gradient text, no decorative glassmorphism, no
hero-metric template, no identical card grid, no per-section uppercase eyebrows or
`01/02` markers, no text overflow (heading copy tested at each breakpoint).
