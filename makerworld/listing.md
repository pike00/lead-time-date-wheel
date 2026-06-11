# MakerWorld listing — Construction Lead-Time Date Wheel

> Paste-ready. The fields below map onto the MakerWorld upload form
> (Model Name / Summary / Description / Tags / License / Print settings).
> The Description block is MakerWorld-flavoured Markdown — paste it whole.

---

## Model Name

Construction Lead-Time Date Wheel — a clicking calendar slide-rule

## Summary (short, ~1 line shown under the title)

Spin one dial to turn "8 weeks lead time" into an exact arrival date. A printed
date calculator: a 365-day calendar rotor inside a 52-week lead-time scale.

## Tags

`calendar` `slide-rule` `date-calculator` `tool` `construction` `office`
`desk-toy` `parametric` `openscad` `multicolor` `lead-time` `volvelle`

## Category

Tools / Gadgets (Office or Tools)

## License (recommended)

**CC BY 4.0** — original parametric design; attribution keeps remix history clean.
(Pick CC BY-NC if you'd rather block commercial reuse. Inspired by, not copied
from, the OTIS "Date Calculator Double Wheel" — an original single-rotor rework,
so no upstream license to honour.)

---

## Description (paste this whole block)

A physical, spin-to-read **date calculator** for project lead times. One
graduated **rotor** carrying a full 365-day calendar turns inside a fixed
**base** carrying a 52-week scale. Line your start date up with the index arrow,
read the finish date under the week you need. No phone, no spreadsheet — it sits
on the desk and you flick it.

It started as a construction / procurement tool ("steel is 14 weeks out — what
date does that land on?") but it's the same answer for any lead time: shipping
ETAs, brew/ferment/cure dates, "this contract auto-renews 8 weeks from signing,"
crop days-to-harvest. Anywhere you turn *a number of weeks* into *a calendar
date*.

### How you use it

**Forward — start date → finish date (the usual direction):**
1. Spin the rotor until your **order / start date** lines up with the fixed
   index arrow at 12 o'clock.
2. Read the date now sitting under the **week mark** for your lead time.
   Lead time 8 weeks → read the date under `8`. That's your arrival date.

**Backward — deadline → latest order date:**
1. Put your **required-by date** under the arrow.
2. Count *back* N weeks to find the **latest date you can still place the order**
   and make it.

### Why the date math is actually exact

This isn't a print-and-hope dial. Every angular feature — each day tick, each
week number, the index arrow — is generated from a single function in the
OpenSCAD source:

```
day_angle(d) = 90 − d × 360 / 365      // day 0 = Jan 1 at top, running clockwise
```

Because the week marks live at `day_angle(7 × week)` and the calendar ticks live
at `day_angle(day)`, week mark *N* is **guaranteed** to land on the same angle as
calendar day *7N*. So "N weeks" is exactly 7N days on the dial — the geometry
can't drift the way a hand-drawn wheel does.

**The year-end "long week".** 52 × 7 = 364, but the year is 365, so one closure
interval straddling Dec 31 / Jan 1 spans 8 days instead of 7 (51 weeks of 7 + 1
of 8). It only affects the *spacing you read* near New Year; every other week is a
clean 7-day step.

**Leap years.** The rim is a fixed 365-day calendar, so Feb 29 has no tick. Any
lead time that **crosses Feb 29 reads one day short** — there's a small `LEAP +1`
reminder engraved by late February. (Deliberate: one clean calendar beats two
crowded overlapping scales on the rim.)

### Three feels — pick when you slice

The default STLs spin **freely and smoothly**. The source also carries two
optional click mechanisms (switch with `detent_style` if you build from source):

- **Free-spinning** *(default, what's printed here)* — smooth edge, set it and
  leave it.
- **Ball detent — one click per week.** A 6 mm steel ball + small spring in a
  radial bore drops into 52 seats on the rotor edge: a crisp click every week,
  self-centering, clicks both ways (the Marius Hornberger "clicky miter gauge"
  trick on a wheel). Needs a little hardware — see BOM.
- **Ratchet — one click per day.** 365 fine printed teeth and a leaf-spring
  pawl, no hardware. Lighter feel, near the 0.4 mm-nozzle limit, fussier to dial
  in.

### Two-colour printing (the marks pop)

All the marks — day ticks, month names, week numbers, arrow, captions — are
**embossed**, standing 0.6 mm (3 layers) proud of the dial face, so they print in
a second filament with **no purge-tower drama** — the colour change is just the
top ~3 layers. Each part ships as a **body** STL (filament A) + a **marks** STL
(filament B) sharing one origin, so they auto-align.

In Bambu Studio / OrcaSlicer / PrusaSlicer:
1. Import `rotor-body.stl`, right-click → **Add part / Load as part**, add
   `rotor-marks.stl` to the **same object** (shared origin → aligns itself).
2. Assign filament A to the body, filament B to the marks.
3. Repeat for `base-body.stl` + `base-marks.stl`.

Single-colour? Use `rotor.stl` + `base.stl` instead — marks are fused in, still
fully readable.

### Parts & hardware (BOM)

| Item | Qty | Notes |
|------|-----|-------|
| Rotor (calendar) | 1 | `rotor-body` + `rotor-marks`, or mono `rotor.stl` |
| Base (week scale) | 1 | `base-body` + `base-marks`, or mono `base.stl` |
| **Pivot — M4 Chicago screw / binding post** (~5 mm barrel) | 1 | the axle; rotor turns on the barrel, seats on the pocket floor. M4 screw + washer + nylon-lock nut also works |
| *(ball detent only)* 6 mm steel ball / BB | 1 | optional |
| *(ball detent only)* small compression spring + M6/M8 set screw or printed plug | 1 | optional — preloads the ball |

### Print settings (recommended starting point)

| Setting | Value |
|---------|-------|
| Material | PLA or PETG |
| Layer height | 0.2 mm |
| Walls / perimeters | 3 |
| Infill | 15–20 % |
| Supports | **none** — both parts print flat, face up |
| Orientation | as modelled: rotor knob up, base pocket up |
| Marks | embossed 0.6 mm → 2nd filament on the top 3 layers |

Size: base ~150 mm OD, rotor ~120 mm — desk-reference scale. Centre bore 5.2 mm
for the pivot. The wide base rim gives the week numbers, the tick dashes, and the
outer edge each their own clear band.

### Files in this upload

- `rotor-body.stl` + `rotor-marks.stl` — two-colour rotor (calendar)
- `base-body.stl` + `base-marks.stl` — two-colour base (week scale)
- `rotor.stl` + `base.stl` — single-colour combined versions

Parametric OpenSCAD source (tweak diameter, add the detents, change the captions)
lives in the project repo — happy to share on request.

*Inspired by the OTIS "Date Calculator Double Wheel" (item OTIS-172), reworked
as a single rotor + fixed base with the optional printed click the OTIS doesn't
have.*

---

## Cover & gallery images (in /tmp/makerworld-leadwheel/images)

1. `assembly-top.png`  ← **set as cover** (clean top-down, scales readable)
2. `assembly-hero.png` — 3/4 hero view
3. `rotor-top.png` — rotor (calendar) alone
4. `base-top.png` — base (week scale) alone
5. `detent-section.png` — ball-detent cross-section (for the optional-variant note)

> These are OpenSCAD renders, not photos of a print — honest signal that this is
> a design upload. Swap in real print photos once you've run one.
