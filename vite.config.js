import { defineConfig } from "vite";

// Relative base so the site works on GitHub project pages
// (https://user.github.io/repo/) and on a user site root.
export default defineConfig({
  base: "./",
  build: {
    outDir: "dist",
    assetsDir: "assets",
  },
});
