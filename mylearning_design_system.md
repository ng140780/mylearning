---
name: "MyLearning — Academic SaaS Design System"
description: "A clean, light-first educational SaaS design system combining Coursera-grade learning clarity, Notion-like information hierarchy, and modern university structure."
---

## Overview

MyLearning is a personal university learning platform built for focused, distraction-free academic study and self-directed skill pathways. The visual language pairs crisp white canvases and subtle neutral grey surfaces with deep navy typography (`#0B1C30`) and authoritative royal blue accents (`#1D4ED8` / `#0037B0`). The aesthetic is **Academic Modern SaaS**: structured, information-rich without clutter, and calm under long study sessions.

## Colors

The palette is strictly light-first: pure white primary surfaces (`#FFFFFF`) and subtle cool-slate containers (`#F8FAFC`, `#F1F5F9`) keep reading and video lessons effortless on the eyes, while dark navy text (`#0B1C30`) ensures crisp legibility. Royal blue (`#1D4ED8` and `#0037B0`) signals primary actions, active navigation, and current progress. Semantic teal (`#006A61`), amber (`#904D00`), and crimson (`#BA1A1A`) are reserved strictly for completion, due-soon warnings, and errors.

```yaml
colors:
  primary: "#0037B0"
  on-primary: "#FFFFFF"
  primary-container: "#1D4ED8"
  on-primary-container: "#FFFFFF"
  primary-tint: "#EFF4FF"
  on-primary-tint: "#002682"
  secondary: "#1E293B"
  on-secondary: "#FFFFFF"
  secondary-container: "#E2E8F0"
  on-secondary-container: "#1E293B"
  tertiary: "#006A61"
  on-tertiary: "#FFFFFF"
  tertiary-container: "#E0F2F1"
  on-tertiary-container: "#003732"
  warning: "#904D00"
  on-warning: "#FFFFFF"
  warning-container: "#FFEDE3"
  on-warning-container: "#4D2600"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
  error-container: "#FFDAD6"
  on-error-container: "#690005"
  background: "#F8FAFC"
  on-background: "#0B1C30"
  surface: "#FFFFFF"
  surface-dim: "#E2E8F0"
  surface-bright: "#FFFFFF"
  surface-container-lowest: "#FFFFFF"
  surface-container-low: "#F8FAFC"
  surface-container: "#F1F5F9"
  surface-container-high: "#E2E8F0"
  surface-container-highest: "#CBD5E1"
  on-surface: "#0B1C30"
  surface-variant: "#F1F5F9"
  on-surface-variant: "#475569"
  outline: "#64748B"
  outline-variant: "#CBD5E1"
  inverse-surface: "#0B1C30"
  inverse-on-surface: "#F8FAFC"
```

## Typography

MyLearning uses **Red Hat Display** for headings and page titles, **Commissioner** for UI controls, body copy, and long-form reading lessons, and **Red Hat Mono** for code blocks, credit counts, and tabular metrics. Every numeric progress percentage, duration, and grade uses `tabular-nums` so tables and progress bars align cleanly.

```yaml
typography:
  display-lg:
    fontFamily: "Red Hat Display"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Red Hat Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Red Hat Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Red Hat Display"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.15px
  headline-sm:
    fontFamily: "Red Hat Display"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 26px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.1px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.2px
  mono-md:
    fontFamily: "Red Hat Mono"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Red Hat Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

The application uses a **Persistent Collapsible Sidebar Shell** on desktop (`1280px`+, sidebar `256px` expanded / `72px` collapsed) with a sticky `64px` top bar containing breadcrumbs, global search, notifications, and user profile. On tablet and mobile, the sidebar collapses into a slide-over drawer triggered from the top bar. Main content sits inside a `1200px` max-width fluid container with a strict `4px`/`8px` spacing grid.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **tonal surface layering** and **hairline 1px borders** (`outline-variant` `#CBD5E1` or `surface-container-high` `#E2E8F0`) rather than heavy drop shadows. Cards sit on `#FFFFFF` (`surface`) over a `#F8FAFC` (`background`) canvas with subtle `1px` borders; interactive hover states shift border contrast or lift with an ultra-soft ambient shadow. Modals and dropdowns use a clean `1px` border with a diffused elevation shadow.

## Shapes

Corners are crisp and modern SaaS: `8px` (`DEFAULT`) for buttons, inputs, and sidebar nav items; `12px` (`md`) for standard cards and panels; `16px` (`lg`) for feature banners, video player frames, and modals; and `9999px` (`full`) for status pills, progress bars, and avatars.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Transitions are crisp and unobtrusive. Hover and focus state changes settle in `120ms`, while accordion expansions and sidebar collapse transitions complete in `200ms` with smooth deceleration. Nothing bounces or loops.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Clear, encouraging, academic yet approachable. Never patronizing or overly casual.
- **Capitalisation:** Sentence case for all headings, navigation labels, buttons, and table headers (e.g., "Continue learning", "Introduction to Web Development").
- **Terminology:** Keep **Course** (independent reusable learning unit), **Learning Pathway** (goal-oriented sequence of courses), and **Academic Programme** (structured degree/qualification hierarchy) strictly distinct.
- **Action labels:** Verb-first ("Resume lesson", "Mark as completed", "Submit assignment", "Add unit").
- **Formatting:** Use `tabular-nums` for percentages (`68%`), durations (`4h 20m`), credits (`15 credits`), and dates (`14 Jan 2027`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
