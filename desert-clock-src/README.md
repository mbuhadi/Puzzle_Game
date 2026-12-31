# Desert Clock (p2p1 in 3D)

Blender source for `../desert-clock/`. The camera is fixed, so Blender draws the hallway once
as one very wide picture, with the lanterns bright and dim. The game is always sideways. Only the
hands, their shadow and the lantern flicker are live, in `../desert-clock/clock.js`.

The puzzle's answer and rules are at the top of `clock.js` and match `buildClockSet` in `puzzles_curated.html`.

To redraw it (Python 3.13):

    pip install bpy numpy pillow
    python3 sky.py
    python3 scene.py 80 1 out/room final
    python3 export.py

Quick look: `python3 scene.py 32 .5 look.png`. `out/desert-clock.blend` opens in Blender.
`cinzel.ttf` is the Cinzel font (SIL Open Font License).
