---
name: EdgeLab
description: "A field atlas for inspecting saved football forecast evidence."
colors:
  paper: "#f2efe6"
  surface: "#faf8f2"
  ink: "#203746"
  muted-ink: "#53666a"
  rule: "#c5cec5"
  sage: "#42665b"
  rust: "#a34e35"
  focus-rust: "#97412c"
  caution-rule: "#b97b63"
  table-header: "#e8e6dc"
typography:
  display:
    fontFamily: "Barlow, sans-serif"
    fontSize: "clamp(2rem, 4.8vw, 3.1rem)"
    fontWeight: 700
    lineHeight: 0.98
    letterSpacing: "-0.045em"
  headline:
    fontFamily: "Barlow, sans-serif"
    fontSize: "clamp(1.35rem, 2.4vw, 1.7rem)"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.025em"
  title:
    fontFamily: "Barlow, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Barlow, sans-serif"
    fontSize: "0.88rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Barlow, sans-serif"
    fontSize: "0.7rem"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.065em"
  compact-count-label:
    fontFamily: "Barlow, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.035em"
  compact-count-detail:
    fontFamily: "Barlow, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  status: "0.15rem"
  control: "0.2rem"
  panel: "0.18rem"
  indicator: "50%"
spacing:
  xs: "0.25rem"
  sm: "0.5rem"
  md: "0.75rem"
  lg: "1rem"
  xl: "1.5rem"
components:
  tab:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.muted-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0.48rem 0.86rem"
    height: "2.55rem"
  tab-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.surface}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0.48rem 0.86rem"
    height: "2.55rem"
  period-choice:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0.25rem 0.8rem"
    height: "2.45rem"
  period-choice-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.surface}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "0.25rem 0.8rem"
    height: "2.45rem"
  note:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.panel}"
    padding: "0.7rem 0.85rem"
  fixture:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.panel}"
    padding: "0.8rem 1rem"
---

# Design System: EdgeLab

## Overview

**Creative North Star: “Season Field Atlas”**

EdgeLab presents saved historical football forecasts as research evidence that can be inspected, compared, and qualified. The visual language pairs warm field-paper surfaces with deep blue-green ink; sage carries a restrained model accent and rust marks baseline comparisons, held-out test emphasis, and caution. Barlow supplies a compact, legible voice across the dashboard and its charts.

The layout keeps evaluation context, counts, navigation, and results close together. Thin rules and lightly tinted surfaces provide structure without decorative depth. Controls remain native and keyboard accessible, while tables, charts, and fixture details prioritize aligned labels and tabular values. Research-first presentation is a durable product commitment: keep validation and held-out evidence visibly distinct and avoid promotional or betting cues.

**Key Characteristics:**
- Warm paper and pale panel surfaces, anchored by deep ink.
- Compact evidence hierarchy with exact values and nearby qualifications.
- Sage and rust are restrained semantic accents, not decoration.
- Five persistent dashboard tabs and responsive, keyboard-accessible controls.

## Colors

The palette is a warm, low-chroma paper-and-ink foundation with sage and rust reserved for evidence cues and model identity.

### Primary
- **Field Sage**: Used for the Poisson model series and Streamlit's primary accent. Keep it secondary in area to paper and ink.

### Secondary
- **Archive Rust**: Marks the baseline series, the held-out period underline, and caution details. It should remain a small, meaningful accent.

### Neutral
- **Field Paper**: Main application background.
- **Soft Paper**: Panels, chart plots, and standard note surfaces.
- **Deep Ink**: Main text, selected tabs, and the Elo series.
- **Muted Ink**: Supporting copy, labels, and chart reference lines.
- **Rule Grey**: Thin dividers, borders, and chart grid lines.
- **Focus Rust**: High-contrast outline for keyboard focus.
- **Caution Rule**: Boundary for caution notes.
- **Table Wash**: Streamlit dataframe header surface.

**The Evidence Accent Rule.** Use sage and rust to identify model series or mark meaningful evidence states; do not distribute them as decoration.

## Typography

**Display Font:** Barlow (with sans-serif fallback)
**Body Font:** Barlow (with sans-serif fallback)
**Label/Mono Font:** Barlow with tabular numerals for measurements and scores.

**Character:** Barlow is direct and compact, with a heavier wordmark and quieter supporting text. Use one family throughout; let weight, size, spacing, and ink color establish hierarchy.

### Hierarchy
- **Display** (700, clamp 2rem–3.1rem, 0.98 line-height, -0.045em): EdgeLab wordmark; scales with viewport width.
- **Headline** (600, clamp 1.35rem–1.7rem, 1.2 line-height): Evaluation period title.
- **Title** (600, 1.25rem, -0.02em): Section and chart titles.
- **Body** (400, 0.88rem, 1.5 line-height): Supporting explanation and notes; allow long explanations to span the wide dashboard while keeping each paragraph concise.
- **Label** (600, 0.7rem, 0.065em tracking): Compact statistic labels and small data headings.

**The Single-Family Rule.** Use Barlow for interface text and Plotly labels; use tabular numerals wherever numeric values need comparison.

## Layout

The dashboard uses Streamlit's wide page layout and a compact evidence-first flow: masthead, period controls, selected-period context, counts, then five tabs for Scoreboard, Calibration, Fixture explorer, Research explorer, and Methodology. Within views, paired chart and table columns use a wider chart area; filters and details use balanced columns. Thin horizontal rules separate sections and statistics.

At widths from 701px through 900px, the Scoreboard comparison chart and score table stack into full-width rows within their comparison group. At widths up to 700px, the masthead stacks, count summaries reflow from three columns to two with the final count on its own row, and model rows become single-column. Count labels and details use 0.75rem text in this compact layout. The count block is exposed as a named group for assistive technology. Tabs stay on one line and scroll horizontally instead of wrapping. Radio choices can wrap. Keep values and their descriptions close; retain the same order of evaluation context before detailed evidence.

## Elevation & Depth

The interface is flat at rest. It uses no box shadows. Surface color, fine borders, spacing, and ink contrast distinguish the page, panels, and controls. Chart plot backgrounds use the soft-paper surface against the field-paper chart canvas.

**The Flat Surface Rule.** Establish hierarchy with tonal layering and rules; do not add shadow elevation to ordinary cards or controls.

## Shapes

Forms are nearly square and quiet. Status tags use a very slight corner (0.15rem), controls use 0.2rem, and panels and fixture blocks use 0.18rem. Borders are thin and low contrast. The only circular shape is the small sage status indicator. Keep corners consistent and avoid pill silhouettes for ordinary controls.

## Components

### Tabs
The main navigation is a compact native Streamlit tablist. Tabs are muted and transparent at rest, gain a soft-paper hover surface, and use a deep-ink fill with soft-paper text when selected. They have a 2.55rem minimum height and remain horizontally scrollable on narrow screens. `:focus-visible` uses a 2px rust outline with 2px offset.

### Period selector
The validation and held-out choices are a native horizontal radio group styled as two-state controls. Unselected options use a soft-paper fill, rule border, and muted ink. The selected option uses deep ink and soft-paper text. The group wraps on narrow screens, and keyboard focus remains visibly outlined in rust.

### Notes
Information and caution notes use a soft-paper fill, fine rule border, slight corners, and compact body copy. Caution changes the border to the caution tone and uses deep ink for its text. Keep qualifications adjacent to the values they explain.

### Count summary
The three-column summary is grouped with the accessible name “Evaluation counts.” On compact screens, the last count moves to a full-width row; labels and details use the compact count typography token. Values remain tabular.

### Cards / Containers
Panels use soft-paper surfaces, fine rule borders, slight corners, and compact internal padding. No shadow is used. Fixture detail blocks use the same treatment; their score is rust, with actual result and date shown as quieter supporting text.

### Data and charts
Use aligned labels and tabular numerals. Model identity is consistent across charts: baseline in rust, Elo in deep ink, and Poisson in sage. Charts use the warm page background, soft-paper plotting area, muted grid lines, and Barlow labels. Carry the model identity through labels and marks so color is not the only cue.

## Do's and Don'ts

### Do:
- **Do** keep the warm paper, deep ink, sage, and rust roles consistent.
- **Do** place validation or held-out context before detailed scores and keep limitations beside the evidence they qualify.
- **Do** use tabular numerals for counts, probabilities, and metric values.
- **Do** preserve visible keyboard focus and reduced-motion behavior.
- **Do** keep the five-tab navigation scrollable on narrow screens and allow radio choices to wrap.

### Don't:
- **Don't** imply live forecasting, betting utility, or stronger evidence than saved results support.
- **Don't** use sage or rust as broad decorative fills.
- **Don't** add shadows or rounded pill controls to the flat, compact visual language.
- **Don't** use color alone to distinguish model evidence.
