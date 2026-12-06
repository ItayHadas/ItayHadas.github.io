module.exports = {
  content: ["_site/**/*.html", "_site/**/*.js"],
  css: ["_site/assets/css/*.css"],
  output: "_site/assets/css/",
  skippedContentGlobs: ["_site/assets/**/*.html"],
  // classes injected at runtime by the Dimensions badge script (not present in the built HTML)
  safelist: { greedy: [/__dimensions_/] },
};
