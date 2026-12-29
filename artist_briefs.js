/* What the artist should make for each given / problem — written in the
   Puzzle Directory ("For the artist" under each one) through the GitHub API,
   so don't hand-edit it. Maps a chunk id (p11g1…) to its description.
   Inspiration pictures for it are in puzzle_pictures.js under "<chunk>-inspo-content"
   (for the content art) and "<chunk>-inspo-thumb" (for the thumbnail). */
const ARTIST_BRIEFS = {
 "p10g1": "هني لا تسوي شي",
 "p10p1": "a box with three dials on it. each dial goes from 1-12. each dial has a symbol at the center of it. (theme:بيت عربي قديم + صحراء)",
 "p11g1": "number 4 hidden in a painting in the background of the courtyard(حوش). بيت عربي - فكر في بيت امي صفية",
 "p11g2": "number 2 hidden in a painting in the background of the courtyard(حوش). بيت عربي - فكر في بيت امي صفية",
 "p11g3": "number 9 hidden in a painting in the background of the courtyard(حوش). بيت عربي - فكر في بيت امي صفية",
 "p11g4": "number 8 hidden in a painting in the background of the courtyard(حوش). بيت عربي - فكر في بيت امي صفية",
 "p12p1": "for the thumbnail: isometric view of the board. doesn't have to be detailed or precise. it's main purpose is just to show that 'here we're going to interact with a board'\n\ncontent: precise top down view of the board. this is the part i will tell AI to make interactable so that placing the pieces according to some logic will solve the puzzle.",
 "p13g1": "content: a close up of the box opened with a note inside\nthumbnail: an open box from afar.",
 "p13g2": "the pic should contain two lanterns, the rest of the stuff in the scene are not important but should be within the same theme. the puzzle will be shown through lanterns flickering on and off you draw them while their on.\n\nthumbnail should be the same thing from afar.",
 "p13p1": "thumbnail should be the same box from afar.",
 "p16g1": "The box opened and containing a letter inside."
};
