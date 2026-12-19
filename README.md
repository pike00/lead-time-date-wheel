---
title: "Construction Lead-Time Date Wheel"
description: "A physical, clicking date calculator for projecting construction lead times."
date: 2026-06-02
version: v2.5
tags: [tool]
material: PETG / PLA
print: { layer_height: 0.2mm, infill: 20%, supports: false }
license: CC-BY-NC-4.0
showcase: false
source: private
---

# Construction Lead-Time Date Wheel

A physical, clicking **date calculator** for projecting construction lead times.
A single graduated **rotor** carrying a 365-day Gregorian calendar clicks inside
a fixed **base** carrying a 52-week lead-time scale. Set your start date under
the base's `0` index arrow, then read the calendar date sitting under any
`+N weeks` mark.

The rotor spins **freely** (no detent) by default. Two optional detents are
available via `detent_style` in [src/leadwheel.scad](src/leadwheel.scad):
- `"none"` *(default)* — smooth edge, free-spinning. The printed STLs use this.
- `"ball"` — a spring-loaded **steel ball** into 52 rotor-edge seats: one crisp
  **click per week**, the [Marius Hornberger "clicky miter gauge"](https://www.youtube.com/watch?v=YOsN6KvRlOs)
  detent on a wheel (needs a 6 mm ball + spring + set screw).
- `"ratchet"` — 365 fine printed teeth + a leaf-spring pawl: a **click per day**,
  no hardware, lighter feel, fussier to print.

Inspired by the OTIS "Date Calculator Double Wheel" (item OTIS-172), reworked as
a **single rotor + fixed base** with a printed **detent/click mechanism** the
OTIS lacks.

![first print: white body, espresso-brown embossed marks, held in hand](images/first-print.jpg)

![assembly render](images/render-assembly-hero.png)

## How you use it

**Forward (most common) — order date → arrival date:**
1. Spin the rotor until your **order/start date** lines up with the fixed `0`
   arrow at 12 o'clock.
2. Read the date now sitting under the **`+N weeks`** mark for your lead time.
   That's the arrival date. (e.g. lead time 8 weeks → read the date under `8`.)

**Backward — required-by date → latest order date:**
1. Put your **required-by date** under the `0` arrow.
2. The lead-time marks run the other way too — count *back* N weeks to find the
   **latest date you can place the order** and still make it.

Lead time of 8 weeks → read the date under the `8` mark. The week marks sit at
exact 7-day intervals, so the date math is exact — see the invariant below. (Add
the optional ball detent for a tactile click per week.)

## The geometry that makes the math correct

Every angular feature — day ticks, week detents, the base week-scale — is derived
from a single function in [src/leadwheel.scad](src/leadwheel.scad):

```
function day_angle(d) = 90 - d * 360 / 365;   // 0 = Jan 1 at top, clockwise
```

Every angular feature comes from this one function: the week marks at
`day_angle(7w)`, the calendar ticks at `day_angle(d)`, the **ball seats at
`day_angle(7w)`** (ball mode) and the **ratchet teeth at `day_angle(d)`** (ratchet
mode). So week mark `w` is *guaranteed* to sit at the same angle as calendar day
`7w`, a ball-click lands exactly on a week mark, and "N weeks lead time" is N
ball-clicks = 7N days, exactly.

### The year-end "long week" (a reading detail, not a click detail)

52 weeks × 7 days = **364**, but the year is **365**, so the week scale has one
8-day closure interval straddling Dec 31 / Jan 1 (51 weeks of 7 days + 1 of 8).
This only affects the **week-scale spacing you read**. The ball seats follow the
same week positions, and the ratchet teeth are 365 perfectly uniform 1-day steps
— either way there's no odd extra click hidden anywhere.

### Leap years

The rim is a fixed 365-day calendar, so Feb 29 has no tick. Any lead time that
**crosses Feb 29 in a leap year is 1 day longer** than the wheel reads. A
`LEAP +1` reminder is engraved by late February. (This was the deliberate choice
over cluttering the rim with a second leap-year scale.)

## Multi-colour printing (embossed marks)

All marks — day ticks, month names, week scale, index arrow, captions — are
**embossed**: they stand `emboss` (0.6 mm, 3 layers at 0.2 mm) **proud** of the
surface so they can print in a second filament. Each part is split into a
**body** (filament A) and a **marks** layer (filament B) at shared coordinates:

```
just build      # -> export/{rotor,base}-{body,marks}.stl   (per-colour)
just build-mono # -> export/rotor.stl, export/base.stl       (single colour)
```

**Slicer workflow (Bambu Studio / OrcaSlicer / PrusaSlicer):**
1. Import `rotor-body.stl`, then right-click → **Add part / Load as part** and
   add `rotor-marks.stl` to the *same object* (they share the origin, so they
   align automatically).
2. Assign filament A to the body part, filament B to the marks part.
3. Repeat for `base-body.stl` + `base-marks.stl`.

Because the marks sit on top of a flat surface, the second filament only prints
in the top ~3 layers — no purge tower drama, minimal waste. (A height-based
colour change won't work cleanly here because the knob also rises above the dial
top; the separate-STL method keeps the knob in filament A.)

## Parts & hardware

| Part | Files | Notes |
|------|------|-------|
| Rotor (calendar) | `rotor-body.stl` + `rotor-marks.stl` | 365-day rim, turning knob, smooth edge (optional ball seats / teeth) |
| Base (week scale) | `base-body.stl` + `base-marks.stl` | 52-week rim scale, `0` arrow (optional ball bore / pawl) |
| Single-colour | `rotor.stl`, `base.stl` | body+marks fused (`just build-mono`) — see note |

*Detent hardware (ball mode):* one **6 mm steel ball/BB** + a small **compression
spring** + a way to preload it (tap the outer bore M6/M8 for a **set screw**, or
press in a printed plug). Insert spring then ball from the outer rim edge.

> The per-colour STLs are all clean 2-manifolds. The fused single-colour
> `rotor.stl` trips CGAL's manifold check (coplanar overlapping ticks form
> T-junctions) — harmless, every slicer auto-repairs it on import. For the best
> result use the per-colour STLs.

- **Diameter:** ~150 mm (base OD; rotor ~120 mm). Desk reference size. The base
  rim is intentionally wide so the week numbers, tick dashes, and outer edge each
  get their own clear band.
- **Pivot:** an **M4 Chicago screw / binding post** (~5 mm barrel) through the
  aligned 5.2 mm centre bores is the axle — the rotor turns on the barrel and
  seats flat on the pocket floor. An M4 machine screw + washer + nylon-lock nut
  also works (recess the head in the knob-top counterbore, nut underneath).
- **Click — ball (optional, per week):** a radial bore in the base rim holds the
  spring + steel ball, pushing inward into the rotor's 52 edge seats. Self-
  centering, clicks both directions, click force tuned with the set screw.
  Knobs: `ball_dia`, `ball_seat_r`, `ball_engage`, `bore_dia`, `det_angle`.

  ![ball detent cross-section: steel ball seated in the rotor edge, held by the base bore](images/detent-section.png)

- **Click — ratchet (per day):** `-D detent_style=ratchet`. A printed leaf-spring
  pawl presses into 365 fine edge teeth (one per day), no hardware, lighter feel.
  At ~1 mm pitch it's near the 0.4 mm-nozzle limit and **needs tuning**. Knobs:
  `tooth_depth`, `pawl_th`, `pawl_tip_r`, `pawl_engage`, `pawl_sweep`.

## Build / render

OpenSCAD 2021.01 on PATH. Source of truth is [src/leadwheel.scad](src/leadwheel.scad);
everything in `export/` and `images/` is regenerable.

```
just build      # per-colour STLs: {rotor,base}-{body,marks}.stl
just build-mono # single-colour combined: rotor.stl, base.stl
just preview    # re-render the PNGs (headless: uses xvfb-run)
just clean      # remove generated STLs
```

Render a single part/layer or override a parameter (`part` × `layer`):

```
openscad -D 'part="rotor"' -D 'layer="marks"' -o export/rotor-marks.stl src/leadwheel.scad
openscad -D 'emboss=0.8' -D 'part="base"' -D 'layer="marks"' -o export/base-marks.stl src/leadwheel.scad
openscad -D 'tooth_depth=0.6' -D 'pawl_th=1.3' -D 'part="rotor"' -D 'layer="body"' -o export/rotor-body.stl src/leadwheel.scad
```

## Print settings (starting point — not yet verified on a print)

| Setting | Value |
|---------|-------|
| Material | PLA or PETG |
| Layer height | 0.2 mm |
| Walls / perimeters | 3 |
| Infill | 15–20% |
| Supports | none (both parts print flat, face up) |
| Orientation | as modelled — rotor knob up, base pocket up |
| Marks | embossed 0.6 mm — print in a 2nd filament (see above) |

The embossed marks print face-up with no overhang, so the colour change is just
the top 3 layers. Single-colour prints still work via `just build-mono`.

## Status (v2)

- [x] **Embossed marks** — raised, split body/marks for 2-filament printing (`v1.2`).
- [x] **Outer week scale** — wider rim, edge margin, numbers/dashes separated,
  dashes carved behind numbers (`v1.3`).
- [x] **Detents (optional)** — per-day ratchet (`v1.4`) + weekly Hornberger-style
  ball detent (`v1.5`), both kept switchable via `detent_style`.
- [x] **First print build** — caption simplified to **WEEKS**, detent removed
  (free-spinning), STLs exported (`v2`).
- [ ] **Text orientation** — month/week labels are tangential and read
  upside-down on the bottom half (normal for a rotating dial you spin to read;
  could switch to a flip-on-bottom-half scheme if preferred).
- [ ] **Date numerals** — only month names + 5-day ticks for now; OTIS-style
  day numbers (5,10,15,20,25,end) could be added at the cost of render time.
- [ ] **Reading gap** — date band (rotor) and week band (base) are at adjacent
  radii across the rotor/base seam; a printed cursor line could bridge them.
- [ ] **Knob grip** — currently a smooth 18 mm knob standing ~1.5 mm proud;
  knurling/flutes would help spinning it.
- [x] **First print** — free-spinning version printed and assembled (white body,
  espresso marks); see [images/first-print.jpg](images/first-print.jpg).
- [ ] Verify on the print: detent feel (not yet printed), fit/clearance, and the
  date math against a known "start date + N weeks" case.

## Versioning

Tagged per the `~/3d-prints` convention: whole-number `v1`/`v2` for printable
checkpoints, `v1.1`/`v1.2` for WIP. Latest revision is `v2` (WEEKS caption,
detent removed for the first print; detents kept switchable in source).
