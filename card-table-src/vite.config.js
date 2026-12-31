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
      // the game itself, and the asset close-ups used by puzzle-test.html
      input: { game: 'index.html', inspect: 'src/inspect.js' },
      preserveEntrySignatures: 'strict',
      output: {
        entryFileNames: '[name].js',
        chunkFileNames: 'shared.js',
        assetFileNames: 'game[extname]',
      },
    },
  },
});
