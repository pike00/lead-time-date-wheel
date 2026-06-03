# Lead-time date wheel — build / render recipes
# OpenSCAD 2021.01 on PATH. Override the binary with OPENSCAD=/path/to/AppImage.

openscad := env_var_or_default("OPENSCAD", "openscad")
# Headless host (no X display): xvfb-run gives OpenSCAD a GL context for PNGs.
render   := env_var_or_default("RENDER", "xvfb-run -a " + openscad)
src      := "src/leadwheel.scad"
img      := "--imgsize=1600,1200 --colorscheme=Tomorrow --projection=perspective --viewall"

default:
    @just --list

# Export per-colour STLs for multi-material printing (body = filament A,
# marks = filament B). Load body+marks together in the slicer at shared
# coordinates and assign two filaments. STL needs no GL.
build:
    {{openscad}} -D 'part="rotor"' -D 'layer="body"'  -o export/rotor-body.stl  {{src}}
    {{openscad}} -D 'part="rotor"' -D 'layer="marks"' -o export/rotor-marks.stl {{src}}
    {{openscad}} -D 'part="base"'  -D 'layer="body"'  -o export/base-body.stl   {{src}}
    {{openscad}} -D 'part="base"'  -D 'layer="marks"' -o export/base-marks.stl  {{src}}

# Also export single-colour combined parts (body+marks fused)
build-mono:
    {{openscad}} -D 'part="rotor"' -o export/rotor.stl {{src}}
    {{openscad}} -D 'part="base"'  -o export/base.stl  {{src}}

# Everything
build-all: build build-mono

# Re-render the committed preview PNGs
preview:
    {{render}} -o images/assembly-hero.png {{img}} --camera=0,-150,210,0,0,0 {{src}} --render
    {{render}} -o images/rotor-top.png     {{img}} --camera=0,0,260,0,0,0 -D 'part="rotor"' {{src}} --render
    {{render}} -o images/base-top.png      {{img}} --camera=0,0,260,0,0,0 -D 'part="base"'  {{src}} --render

# Remove generated meshes (PNGs are committed)
clean:
    rm -f export/*.stl
