# VisaTide design system

Direction: **"Tide chart"**. Deep navy water, a teal tide line and one coral sun, taken from the logo.
The page reads like a calm instrument panel: big honest numbers, quiet chrome, one drawn wave motif.
Built for low-end Android phones on slow connections: no web fonts, CSS inlined in every page, under 3 KB of JS on most pages.

Not based on a survey of comparable sites (no reference library was connected); it follows the existing brand and the rules below.

## Color

| Token | Value | Role |
| --- | --- | --- |
| `--navy` | #0B2545 | Header, hero, primary buttons, headings on light |
| `--navy-2` | #133C66 | Hover on navy, raised surfaces on dark |
| `--teal` | #13A89E | Brand line: waves, chart lines, bars, focus ring, accents on dark |
| `--teal-ink` | #0A7A72 | Links and small teal text on light (4.9:1 on white) |
| `--coral` | #F26B4F | The sun dot: one highlight per page (latest value, active marker) |
| `--coral-ink` | #B8432B | Coral text on light, "worse" changes |
| `--paper` | #F4F7F7 | Page background |
| `--card` | #FFFFFF | Cards, tables, inputs |
| `--mist` | #E6F2F1 | Teal-tinted fills: tags, bar tracks, row hover |
| `--ink` | #0E2236 | Body text |
| `--ink-2` | #4A6178 | Secondary text (5.9:1 on paper) |
| `--line` | #DCE5EA | Borders and table rules |
| `--frost` | #D6E4F0 | Secondary text on navy |
| `--ok` | #1F7A4D | "Better" changes, success |

No gradients except inside the logo wave. No dark mode for now.

## Typography

One family, the phone's own: `system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif` (Roboto on Android, San Francisco on iPhone). No downloads.
Numbers use tabular figures everywhere.

| Step | Size / line height | Use |
| --- | --- | --- |
| Display | clamp(32px, 6vw, 52px) / 1.06, 750, -0.025em | Page titles |
| H2 | clamp(22px, 3vw, 28px) / 1.2, 700 | Section titles |
| H3 | 19px / 1.3, 650 | Card titles |
| Figure | clamp(30px, 5vw, 40px) / 1.1, 750 | Key numbers |
| Body | 17px / 1.6 | Text, max 70ch |
| Small | 15px / 1.5 | Tables, notes |
| Micro | 13px / 1.4 | Chart labels |

## Spacing and layout

8-based: 4, 8, 12, 16, 24, 32, 48, 64. Sections: 56px desktop, 36px phone. Content width 1120px, gutter clamp(16px, 4vw, 40px).
Left-aligned throughout; nothing centred except the logo mark.

## Shape and depth

Radius: 8 (inputs, tags), 14 (cards, tables), 999 (pills). One shadow, `0 1px 2px rgba(11,37,69,.06), 0 8px 24px rgba(11,37,69,.06)`, only on the hero search panel and the sticky calculator result. Everything else uses a 1px `--line` border.

## Components

- **Header**: navy bar, inline SVG logo (light wave + coral dot), nav as a single horizontally scrollable row of pills on phones (no menu JS).
- **Hero**: navy panel, title, one-line lede, and the wave motif drawn in thin teal lines along the bottom edge with the coral sun.
- **Stat strip**: key figures in a row with hairline dividers, not identical cards.
- **Cards**: white, 14px radius, `--line` border; links in cards are whole-card tap targets ≥ 48px.
- **Buttons**: primary = navy fill, white text; secondary = white with navy border; hover darkens; focus = 3px teal ring; disabled = 50% opacity.
- **Inputs**: 48px tall, 2px border, teal border on focus.
- **Tables**: white, sticky head, zebra-free, numbers right-aligned, `content-visibility:auto` on long lists.
- **Tags**: mist pills; PNP coral tint, CEC navy tint, French violet tint.
- **Footer**: navy, three short link groups.

## Imagery and icons

No photos or icon fonts. The only illustration is the tide-line SVG (inline, under 1.5 KB). Charts are inline SVG in teal with the latest point in coral.
