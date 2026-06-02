# Lead-time date wheel — build / render recipes
# OpenSCAD 2021.01 on PATH. Override the binary with OPENSCAD=/path/to/AppImage.

openscad := env_var_or_default("OPENSCAD", "openscad")
# Headless host (no X display): xvfb-run gives OpenSCAD a GL context for PNGs.
render   := env_var_or_default("RENDER", "xvfb-run -a " + openscad)
src      := "src/leadwheel.scad"
img      := "--imgsize=1600,1200 --colorscheme=Tomorrow --projection=perspective --viewall"

default:
    @just --list

# Export the two printable parts (STL needs no GL)
build:
    {{openscad}} -D 'part="rotor"' -o export/rotor.stl {{src}}
    {{openscad}} -D 'part="base"'  -o export/base.stl  {{src}}

# Export every part (alias for build here)
build-all: build

# Re-render the committed preview PNGs
preview:
    {{render}} -o images/assembly-hero.png {{img}} --camera=0,-150,210,0,0,0 {{src}} --render
    {{render}} -o images/rotor-top.png     {{img}} --camera=0,0,260,0,0,0 -D 'part="rotor"' {{src}} --render
    {{render}} -o images/base-top.png      {{img}} --camera=0,0,260,0,0,0 -D 'part="base"'  {{src}} --render

# Remove generated meshes (PNGs are committed)
clean:
    rm -f export/*.stl
