# Family Tree (p1p1 in 3D)

Blender source for `../family-tree/`: names on rocks, carried from the table to the stands of a painting.
The camera is fixed, so Blender draws the room once, in a flat cartoon look. The rocks and their shadows are
live 3D, in `../family-tree/tree.js`. The answer is at the top of that file and matches `TREE_CORRECT` in
`puzzles_curated.html`.

- **Change the painting's background:** replace `../family-tree/background.webp`. Nothing has to be redrawn.
- **Move stands, or change their colour or the faded background's strength:** edit `layout.json`, then redraw.

To redraw it (Python 3.13, and Node with Playwright for the Arabic lettering):

    pip install bpy numpy pillow imageio
    node textures.js
    mkdir -p out && python3 p1.py 1 out/room.png room
    python3 export.py

Quick look: `python3 p1.py .5 look.png start` (or `carry`).
`scene.py` and `camel.py` are the Desert Clock's room, reused. `lalezar.ttf` is the Lalezar font (SIL Open Font License).
