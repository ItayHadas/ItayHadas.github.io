// Check if the user is on a Mac and update the shortcut key for search accordingly
document.addEventListener("DOMContentLoaded", () => {
  const isMac = navigator.platform.toUpperCase().indexOf("MAC") >= 0;
  const shortcutLabel = document.getElementById("search-shortcut-label");
  if (shortcutLabel && isMac) {
    shortcutLabel.textContent = "\u2318 k";
  }
});
