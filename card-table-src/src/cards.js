// ─────────────────────────────────────────────────────────────────────────
//  ALL THE CARDS LIVE HERE. Add a card by adding a block to one of the lists;
//  the table makes room for it by itself.
//
//  PUZZLE CARDS - pick a type, then fill in its settings:
//    type: 'chest'   opens for one given        needs: '<given id>'
//    type: 'beam'    light must hit a crystal   crystal: [x, z]  (table position)
//    type: 'scale'   both sides must be equal   leftSide: [1, 1, 1]
//
//  GIVEN CARDS - pick a model:
//    model: 'key'    model: 'mirror'    model: 'weight'
//    weight: how heavy it is if it is put on a scale
//    decoy: true     just a note for us; the player is never told
// ─────────────────────────────────────────────────────────────────────────

export const puzzles = [
  {
    id: 'chest',
    title: 'The Locked Chest',
    type: 'chest',
    needs: 'key',
    hint: 'Locked tight. Something must fit that keyhole.',
    solved: 'Click! The chest swings open.',
  },
  {
    id: 'beam',
    title: 'The Lost Light',
    type: 'beam',
    crystal: [-0.55, -1.35],
    hint: 'The light flies straight past the crystal. Can you bend it?',
    solved: 'The crystal drinks the light and wakes up.',
  },
  {
    id: 'scale',
    title: 'The Uneven Scale',
    type: 'scale',
    leftSide: [1, 1, 1],
    hint: 'One side is too heavy. Make both sides equal.',
    solved: 'Perfectly balanced.',
  },
];

export const givens = [
  { id: 'weight4', title: 'Iron Weight', model: 'weight', weight: 4, color: '#59616b', clue: 'An iron weight, marked 4.', decoy: true },
  { id: 'mirror', title: 'Hand Mirror', model: 'mirror', weight: 2, clue: 'A mirror on a stand. Light bounces off it.' },
  { id: 'key', title: 'Brass Key', model: 'key', weight: 1, clue: 'A brass key. It must open something.' },
  { id: 'weight3', title: 'Bronze Weight', model: 'weight', weight: 3, color: '#a8652f', clue: 'A bronze weight, marked 3.' },
];
