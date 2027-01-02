# Desert Clock (p2p1 in 3D)

Blender source for `../desert-clock/`. The camera is fixed, so Blender draws the hallway once
as one very wide picture, in a flat cartoon look: lanterns bright, lanterns dim, and the win state.
The game is always sideways. Only the hands, their shadow, the flicker and the fade to the win
picture are live, in `../desert-clock/clock.js`.

`scene.py` models everything (and can draw the earlier realistic look); `cartoon.py` draws it as a cartoon.

The puzzle's answer and rules are at the top of `clock.js` and match `buildClockSet` in `puzzles_curated.html`.

To redraw it (Python 3.13):

    pip install bpy numpy pillow imageio
    python3 sky.py
    python3 cartoon.py 1 out/room.png final
    python3 export.py

Quick look: `python3 cartoon.py .5 look.png`.
`cinzel.ttf` is the Cinzel font (SIL Open Font License); `cinzel-numerals.ttf` is its digits with overlaps removed.
