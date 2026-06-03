# Construction Lead-Time Date Wheel

A physical, clicking **date calculator** for projecting construction lead times.
A single graduated **rotor** carrying a 365-day Gregorian calendar clicks inside
a fixed **base** carrying a 52-week lead-time scale. Set your start date under
the base's `0` index arrow, then read the calendar date sitting under any
`+N weeks` mark — one detent click advances exactly one week.

Inspired by the OTIS "Date Calculator Double Wheel" (item OTIS-172), reworked as
a **single rotor + fixed base** with a printed **detent/click mechanism** the
OTIS lacks.

![assembly](images/assembly-hero.png)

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

Each click = **1 week = 7 calendar days**, so "8 weeks" is 8 clicks = 56 days,
and the date math is exact (see the invariant below).

## The geometry that makes the math correct

Every angular feature — day ticks, week detents, the base week-scale — is derived
from a single function in [src/leadwheel.scad](src/leadwheel.scad):

```
function day_angle(d) = 90 - d * 360 / 365;   // 0 = Jan 1 at top, clockwise
```

Because the week marks live at `day_angle(7w)` and the calendar ticks at
`day_angle(d)`, week mark `w` is *guaranteed* to sit at the same angle as
calendar day `7w`. The detent teeth are at the same 7-day pitch, so one click
moves the rotor by exactly 7 day-ticks = 7 calendar days. "N weeks lead time"
is therefore N clicks = 7N days, exactly.

### The year-end "long week" (by design, not a bug)

52 weeks × 7 days = **364**, but the year is **365**. To keep every click equal
to exactly 7 days, 51 of the 52 detent gaps span 7 days and **one** spans 8 days
— the closure week straddling the Dec 31 / Jan 1 boundary. The alternative (52
perfectly uniform 6.923° detents) would make each click 7.02 days and break the
arithmetic, so correctness wins over uniform click-feel. You only feel the
slightly longer click once per revolution, at year-end.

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
| Rotor (calendar) | `rotor-body.stl` + `rotor-marks.stl` | 365-day rim, central turning knob, 52 detent notches |
| Base (week scale) | `base-body.stl` + `base-marks.stl` | 52-week rim scale, `0` index arrow, cantilever pawl |
| Single-colour | `rotor.stl`, `base.stl` | body+marks fused (`just build-mono`) — see note |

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
- **Click:** a printed cantilever leaf-spring pawl on the base drops a nub into
  the rotor's 52 edge notches. **This is the part most likely to need tuning** —
  see below.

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
openscad -D 'notch_depth=1.2' -D 'pawl_nub=1.3' -D 'part="base"' -D 'layer="body"' -o export/base-body.stl src/leadwheel.scad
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

## Status / known tuning items (v1.2, WIP)

- [x] **Embossed marks** — converted deboss → raised, split body/marks for
  2-filament printing (`v1.2`).
- [ ] **Detent feel** — `notch_depth`, `notch_w`, `pawl_th`, `pawl_nub`,
  `pawl_sweep` need a real print to dial in click force vs. reliability.
- [ ] **Text orientation** — month/week labels are tangential and read
  upside-down on the bottom half (normal for a rotating dial you spin to read;
  could switch to a flip-on-bottom-half scheme if preferred).
- [ ] **Date numerals** — only month names + 5-day ticks for now; OTIS-style
  day numbers (5,10,15,20,25,end) could be added at the cost of render time.
- [ ] **Reading gap** — date band (rotor) and week band (base) are at adjacent
  radii across the rotor/base seam; a printed cursor line could bridge them.
- [ ] **Knob grip** — currently a smooth 18 mm knob standing ~1.5 mm proud;
  knurling/flutes would help spinning it.
- [ ] Verify a physical print: detent, fit/clearance, and assembly with the
  chosen pivot screw.

## Versioning

Tagged per the `~/3d-prints` convention: whole-number `v1`/`v2` for printable
checkpoints, `v1.1`/`v1.2` for WIP. Latest revision is `v1.2` (embossed,
multi-colour).
