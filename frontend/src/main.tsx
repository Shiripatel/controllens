import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Theme } from "@astryxdesign/core/theme";
import App from "./App";

// Order matters: Astryx reset -> Astryx component styles -> theme tokens -> ControlLens
// styles last, so the existing look stays on top of anything Astryx sets globally.
import "./layers.css";
import "@astryxdesign/core/reset.css";
import "@astryxdesign/core/astryx.css";
import "@astryxdesign/theme-neutral/theme.css";
import { controllensTheme } from "./controllens-theme";
import "./styles.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <Theme theme={controllensTheme}>
      <App />
    </Theme>
  </StrictMode>,
);
