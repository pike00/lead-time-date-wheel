// ============================================================================
// Construction Lead-Time Date Wheel
// ----------------------------------------------------------------------------
// A single graduated ROTOR (365-day Gregorian calendar) clicking inside a fixed
// BASE (52-week lead-time scale). Set your start date under the base's "0" index
// arrow, then read the calendar date sitting under any "+N weeks" mark.
//
// CORE INVARIANT — every angular feature is derived from day_angle(d) so the
// calendar ticks, the week detents, and the base week-scale all stay in lock-
// step. One click advances the rotor by exactly 7 day-ticks = 7 calendar days,
// so "8 weeks lead time" = 8 clicks = 56 days. (See the year-end "long week"
// note below.)
// ============================================================================

// ---- what to render -------------------------------------------------------
part  = "assembly";         // "assembly" | "rotor" | "base"
layer = "all";              // "all" | "body" | "marks"  — per-colour STL export
//   body  = structural part in filament A (disc/knob/base/pawl/detents)
//   marks = raised calendar / week scale / arrow / text in filament B
//   all   = both fused (single-colour print, or coloured preview)

// ---- overall size ---------------------------------------------------------
od            = 150;        // base outer diameter (mm) — wider rim for the week scale
base_h        = 9;          // base overall height
base_floor    = 2.5;        // base floor thickness under the rotor
rim_w         = 14.5;       // base top rim width (grows OUTWARD; rotor unchanged)
clearance     = 0.4;        // radial gap between rotor edge and base pocket

rotor_th      = 5;          // rotor disc thickness
rotor_proud   = 1.5;        // how far the rotor top sits above the base rim (grip)

pivot_dia     = 5.2;        // centre bore — Chicago-screw barrel runs as the axle
hub_dia       = 18;         // central turning knob diameter on the rotor
knob_proud    = 3.0;        // how far the knob stands above the rotor disc

// ---- calendar / week model ------------------------------------------------
total_days    = 365;        // fixed Gregorian year (leap day handled by a note)
week_step     = 7;          // days per detent click
n_weeks       = 52;         // full week detents (52*7 = 364; year-end = 8-day week)

// ---- embossed marks (raised for multi-colour printing) --------------------
emboss        = 0.6;        // height marks stand PROUD of the surface (3 layers)
mark_bite     = 0.3;        // how far marks sink INTO the body (clean union)
tick_w        = 0.7;        // tick line width

// ---- detent style ---------------------------------------------------------
detent_style = "none";       // "none" = smooth, free-spinning (no detent)
                             // "ball" = weekly spring+steel-ball (Hornberger
                             //          clicky-miter-gauge style, clicks both ways)
                             // "ratchet" = per-day printed leaf-spring teeth

// -- "ball": weekly spring-loaded steel ball into seats on the rotor edge -----
ball_dia    = 6.0;           // steel ball / BB you drop in (6 mm common)
ball_seat_r = ball_dia/2 + 0.3;  // hemispherical seat radius cut in the rotor edge
ball_engage = 1.0;           // how far the ball sits into a seat at rest
det_angle   = 180;           // bore position (deg; 9 o'clock — clear of index/caption)
bore_dia    = ball_dia + 0.5;    // spring + ball bore diameter through the rim
bore_inset  = 0.5;           // ball-tip clearance past the seat bottom

// -- "ratchet": per-DAY printed teeth (near the 0.4 mm-nozzle limit) ----------
detent_teeth   = total_days; // 365 — one detent per day
tooth_cut_r    = 0.62;       // scallop cutter radius (>half-pitch → rounded teeth)
tooth_depth    = 0.45;       // radial depth of each tooth valley
pawl_th        = 1.5;        // leaf-spring thickness (thinner = lighter click)
pawl_tip_r     = 0.50;       // pawl tip radius — nests ONE tooth valley
pawl_engage    = 0.30;       // how deep the tip rides into a valley
detent_tip_day = 44;         // day the pawl tip aligns to (clean assembly preview)

// ---- quality --------------------------------------------------------------
$fn = 96;
eps = 0.02;

// ============================================================================
// MATH  (the single source of truth for every angular position)
// ============================================================================
// 0 = Jan 1 at 12 o'clock, increasing CLOCKWISE (matches a wall calendar).
function day_angle(d) = 90 - d * 360 / total_days;

days_in_month = [31,28,31,30,31,30,31,31,30,31,30,31];
month_names   = ["JAN","FEB","MAR","APR","MAY","JUN",
                 "JUL","AUG","SEP","OCT","NOV","DEC"];

// cumulative day index at the START of month m (0-based): Jan->0, Feb->31, ...
function month_start(m) = m <= 0 ? 0 : month_start(m-1) + days_in_month[m-1];

// radii (derived)
base_r    = od/2;
pocket_r  = base_r - rim_w;          // inner pocket wall radius
rotor_r   = pocket_r - clearance;    // rotor outer radius

// calendar band (on the rotor, just inside its edge)
cal_r_out = rotor_r - 1.5;

// week band (base rim), laid out in separated sub-bands so numbers and ticks
// never collide. From the edge inward:
//   margin -> minor ticks -> long ticks (these reach in under the numbers) ->
//   numbers -> caption ring -> pocket wall
wk_edge_margin = 3.0;                       // clear ring at the very outer edge
wk_tk_out   = base_r - wk_edge_margin;      // outer end of every tick
wk_tk_minor = wk_tk_out - 2.0;              // minor (weekly) tick inner end
wk_tk_long  = wk_tk_out - 7.5;              // 4-week long tick inner end
wk_num_r    = wk_tk_out - 5.2;             // week-number centre (over the long ticks)
wk_cap_r    = pocket_r + 1.7;               // caption on its own inner ring

rotor_top = base_floor + rotor_th;   // z of the rotor top face

// ============================================================================
// PRIMITIVES
// ============================================================================

// a RAISED radial tick at a given day index, standing emboss proud of z_top.
// z_top defaults to the rotor's OWN top face (rotor_th); base calls pass base_h.
// The mark dips eps into the body so a union/separate-STL stays watertight.
module tick(day, r_in, r_out, w=tick_w, z_top=rotor_th) {
    a = day_angle(day);
    rotate([0,0,a])
        translate([(r_in+r_out)/2, 0, z_top + (emboss-mark_bite)/2])
            cube([r_out - r_in, w, emboss + mark_bite], center=true);
}

// RAISED text placed tangentially at a day index & radius
module ring_text(day, r, s, str, z_top=rotor_th, flip=false) {
    a = day_angle(day);
    rotate([0,0, a - 90 + (flip?180:0)])
        translate([0, flip?-r:r, z_top - mark_bite])
            linear_extrude(emboss + mark_bite)
                text(str, size=s, halign="center", valign="center",
                     font="Liberation Sans:style=Bold");
}

// an OVERSIZED copy of a ring_text glyph, tall enough to cut clean through ticks
// — used to carve a clearance halo so dashes pass BEHIND the numbers.
module ring_text_halo(day, r, s, str, z_top, grow=0.7) {
    a = day_angle(day);
    rotate([0,0, a - 90])
        translate([0, r, z_top - mark_bite - eps])
            linear_extrude(emboss + mark_bite + 2*eps)
                offset(r=grow)
                    text(str, size=s, halign="center", valign="center",
                         font="Liberation Sans:style=Bold");
}

// ============================================================================
// ROTOR  (the moving 365-day calendar disc)
// ============================================================================
module rotor_marks() {
    // every-day short ticks
    for (d = [0:total_days-1])
        tick(d, cal_r_out - 2.0, cal_r_out);
    // every-5-day medium ticks
    for (d = [0:total_days-1]) if (d % 5 == 0)
        tick(d, cal_r_out - 3.6, cal_r_out, w=tick_w*1.2);
    // month-boundary long ticks + names
    for (m = [0:11]) {
        ms = month_start(m);
        tick(ms, cal_r_out - 6.5, cal_r_out, w=tick_w*1.6);
        mid = ms + days_in_month[m]/2;
        ring_text(mid, cal_r_out - 9.5, 4.2, month_names[m]);
    }
    // leap-year reminder near late February
    ring_text(month_start(1)+24, cal_r_out - 15, 2.4, "LEAP +1");
    // index notch at Jan-1, pointing from the knob out to the date band
    tick(0, hub_dia/2, hub_dia/2 + 4, w=1.0);
}

// per-day detent teeth: 365 symmetric scallops cut into the rotor edge.
// Symmetric (cylinder-cut) so the pawl clicks turning EITHER direction —
// a one-way ratchet would lock you out of setting the wheel backwards.
module rotor_teeth() {
    for (d = [0:detent_teeth-1])
        rotate([0,0, day_angle(d)])
            translate([rotor_r + tooth_cut_r - tooth_depth, 0, rotor_th/2])
                cylinder(h=rotor_th+1, r=tooth_cut_r, center=true, $fn=12);
}

// "ball" detent: 52 hemispherical seats in the rotor edge (one per week). The
// spring-loaded ball in the base drops into each → a crisp click both directions.
module rotor_ball_seats() {
    for (w = [0:n_weeks-1])
        rotate([0,0, day_angle(w*week_step)])
            translate([rotor_r, 0, rotor_th/2])
                sphere(r=ball_seat_r, $fn=24);
}

// dispatch the rotor's detent geometry by style ("none" → smooth edge)
module rotor_detent() {
    if      (detent_style == "ratchet") rotor_teeth();
    else if (detent_style == "ball")    rotor_ball_seats();
}

// structural disc + knob in filament A (NO marks)
module rotor_body() {
    knob_h = rotor_th + knob_proud;
    difference() {
        union() {
            cylinder(h=rotor_th, r=rotor_r);        // disc
            cylinder(h=knob_h,   r=hub_dia/2);      // central turning knob
        }
        // axle bore through knob + disc (Chicago-screw barrel)
        translate([0,0,-eps]) cylinder(h=knob_h+2*eps, d=pivot_dia);
        // screw-head counterbore on the knob top
        translate([0,0,knob_h-1.6]) cylinder(h=1.6+eps, d=pivot_dia+4);
        // detent geometry on the edge (per-day teeth OR weekly ball seats)
        rotor_detent();
    }
}

module rotor() { rotor_body(); rotor_marks(); }

// ============================================================================
// BASE  (fixed dish + week scale + cantilever pawl)
// ============================================================================
wk_num_size = 4.0;   // week-number glyph size

// the printed week numbers 4,8,...,52 (in front)
module week_numbers() {
    for (w = [4:4:n_weeks]) if (w*week_step < total_days)
        ring_text(w*week_step, wk_num_r, wk_num_size, str(w), z_top=base_h);
}
// expanded copies used to clear the ticks behind each number
module week_number_halos() {
    for (w = [4:4:n_weeks]) if (w*week_step < total_days)
        ring_text_halo(w*week_step, wk_num_r, wk_num_size, str(w),
                       z_top=base_h, grow=0.7);
}

module base_week_marks() {
    z = base_h;  // top of the rim
    // ticks — with the number footprints carved out so dashes pass BEHIND them
    difference() {
        union() {
            for (w = [0:n_weeks-1])                     // minor weekly ticks (outer)
                tick(w*week_step, wk_tk_minor, wk_tk_out, z_top=z);
            for (w = [0:4:n_weeks]) if (w*week_step < total_days)
                tick(w*week_step, wk_tk_long, wk_tk_out, w=tick_w*1.7, z_top=z);
        }
        week_number_halos();
    }
    week_numbers();   // numbers sit on top, in their own clear gap
    // caption on its own inner ring, clear of every tick
    ring_text(total_days*0.5, wk_cap_r, 3.2, "WEEKS", z_top=z);
}

// fixed index arrow pointing inward at week 0 (12 o'clock)
module index_arrow() {
    a = day_angle(0);
    rotate([0,0,a])
        translate([wk_tk_out + 1.6, 0, base_h - mark_bite])  // sits in the edge margin
            linear_extrude(emboss + mark_bite)
                polygon([[-3.0,0],[1.8,2.0],[1.8,-2.0]]);    // tip points INWARD at scale
}

// 2D ring sector between radii r1<r2 over [a_start,a_end] degrees
module ring_sector(r1, r2, a_start, a_end, steps=28) {
    out = [for (i=[0:steps]) let(a=a_start+(a_end-a_start)*i/steps)
              [r2*cos(a), r2*sin(a)]];
    inn = [for (i=[steps:-1:0]) let(a=a_start+(a_end-a_start)*i/steps)
              [r1*cos(a), r1*sin(a)]];
    polygon(concat(out, inn));
}

// --- cantilever pawl geometry (shared by the beam-leaving cuts and the nub) --
pawl_a0    = day_angle(0) + 6;          // anchored (fixed) end, just CCW of index
pawl_sweep = 52;                        // longer tongue → softer leaf for fine teeth
pawl_a1    = pawl_a0 - pawl_sweep;       // free tip end
beam_r_in  = pocket_r + 0.1;            // tongue inner face, near the pocket wall
beam_r_out = beam_r_in + pawl_th;        // outboard face
rim_z0     = base_floor;                 // tongue lives in the rim above the floor

// relief cuts that free the tongue: an outboard slot along its length plus a
// radial kerf at the free tip. The tongue stays joined to the rim only at a0.
module pawl_relief() {
    h = base_h - rim_z0 + eps;
    translate([0,0,rim_z0]) {
        linear_extrude(h)                     // outboard slot
            ring_sector(beam_r_out, beam_r_out+1.4, pawl_a1-3, pawl_a0-3);
        linear_extrude(h)                     // tip kerf (full radial slot)
            ring_sector(pocket_r, beam_r_out+1.4, pawl_a1-3, pawl_a1);
    }
}

// vertical tip on the tongue that nests a single tooth valley (line contact up
// the full tooth height). Aligned to a day so the assembly preview seats cleanly.
module pawl_nub_solid() {
    rotate([0,0, day_angle(detent_tip_day)])
        translate([rotor_r + pawl_tip_r - pawl_engage, 0, rim_z0])
            cylinder(h=base_h - rim_z0, r=pawl_tip_r);
}

// "ball" detent: a radial bore through the rim holding spring + steel ball,
// pushing inward into the rotor's edge seats. Tap the outer end M-size for a
// set screw (tunes click force) or plug it; insert spring then ball from outside.
detent_z = base_floor + rotor_th/2;          // ball axis at rotor mid-height
module ball_detent_bore() {
    r_in  = rotor_r - ball_engage - bore_inset;  // ball tip reaches into the seat
    r_out = base_r + 1;                          // open at the outer edge
    rotate([0,0, det_angle])
        translate([r_in, 0, detent_z])
            rotate([0,90,0])
                cylinder(h=r_out - r_in, r=bore_dia/2);
}
// the inserted steel ball, shown only in the assembly preview (not printed)
module steel_ball() {
    rotate([0,0, det_angle])
        translate([rotor_r + ball_dia/2 - ball_engage, 0, detent_z])
            sphere(r=ball_dia/2, $fn=32);
}

// structural dish in filament A (NO marks). Detent hardware depends on style:
//   "ratchet" → printed leaf-spring pawl   |   "ball" → radial spring+ball bore
module base_body() {
    union() {
        difference() {
            cylinder(h=base_h, r=base_r);                       // body
            translate([0,0,base_floor])
                cylinder(h=base_h, r=pocket_r);                 // rotor pocket
            translate([0,0,-eps]) cylinder(h=base_h+1, d=pivot_dia); // pivot bore
            translate([0,0,-eps]) cylinder(h=2.0, d=pivot_dia+5);    // head recess
            if (detent_style == "ratchet") pawl_relief();       // free the tongue
            if (detent_style == "ball")    ball_detent_bore();  // spring+ball bore
        }
        if (detent_style == "ratchet") pawl_nub_solid();        // printed detent nub
    }
}
// NOTE: no central boss — the rotor seats flat on the pocket floor and pivots
// on a Chicago screw / M4 binding post through the aligned centre bores.

// raised week scale + arrow + caption in filament B
module base_marks() {
    base_week_marks();
    index_arrow();
}

module base() { base_body(); base_marks(); }

// ============================================================================
// ASSEMBLY
// ============================================================================
module assembly() {
    color("Teal")  base_body();
    color("Gold")  base_marks();
    translate([0,0, base_floor]) {
        color("LightSeaGreen") rotor_body();
        color("Gold")          rotor_marks();
    }
    if (detent_style == "ball") color("Silver") steel_ball();   // inserted hardware
}

// ---- render selector (part × layer) ---------------------------------------
section = false;   // true → cut the y<0 half away to expose internal hardware

module output() {
    if      (part == "rotor" && layer == "body")  rotor_body();
    else if (part == "rotor" && layer == "marks") rotor_marks();
    else if (part == "rotor")                     rotor();
    else if (part == "base"  && layer == "body")  base_body();
    else if (part == "base"  && layer == "marks") base_marks();
    else if (part == "base")                      base();
    else                                          assembly();
}

if (section)
    intersection() { output(); translate([-200,-400,-200]) cube([400,400,400]); }
else
    output();
