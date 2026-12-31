import { defineConfig } from 'vite';

// The live site is served straight from the repo, so the finished game is
// built into ../card-table/ and committed. Fixed file names mean a rebuild
// replaces the old files instead of piling up new ones.
export default defineConfig({
  base: './', // works under /Puzzle_Game/card-table/
  build: {
    outDir: '../card-table',
    emptyOutDir: false, // never delete anything in the repo
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        entryFileNames: 'game.js',
        chunkFileNames: 'game-[name].js',
        assetFileNames: 'game[extname]',
      },
    },
  },
});
