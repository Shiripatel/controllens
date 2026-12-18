/**
 * ControlLens theme: Astryx neutral, re-pointed at the ControlLens brand.
 * Keeps the existing green accent, Inter body text and 14px base so Astryx
 * components sit beside the hand-written CSS without a visible seam.
 */
import { defineTheme } from "@astryxdesign/core/theme";
import { neutralTheme } from "@astryxdesign/theme-neutral/built";

const SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif";

export const controllensTheme = defineTheme({
  name: "controllens",
  extends: neutralTheme,
  // [light, dark] — light is the existing --accent; dark is a lifted version of it.
  color: { accent: ["#0f5c4d", "#4fb79b"] },
  typography: {
    scale: { base: 14, ratio: 1.2 },
    body: { family: "Inter", fallbacks: SANS },
    heading: { family: "Inter", fallbacks: SANS },
    code: { family: "IBM Plex Mono", fallbacks: "ui-monospace, monospace" },
  },
  radius: { base: 6, multiplier: 1 },
});
