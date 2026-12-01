/* Art uploaded on the Artist Studio page (artist.html) — rewritten by that
   page through the GitHub API, so don't hand-edit it. Maps a chunk id
   (p11g1…) to the artist's uploads for it, newest last:
   { content: [ { src, w, h, name, at } … ], thumbnail: [ … ] }.
   The files are puzzle_images/art-<chunk>-content-….* and …-thumb-….*;
   the Puzzle Directory picks one of each for the game. */
const ARTIST_UPLOADS = {};
