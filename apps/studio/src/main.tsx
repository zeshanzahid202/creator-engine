import React, { Suspense, lazy } from "react";
import ReactDOM from "react-dom/client";
import "./styles.css";
import { App } from "./App";

const DesignPreviewApp = lazy(() =>
  import("./preview/DesignPreviewApp").then((m) => ({ default: m.DesignPreviewApp }))
);
const PrototypesApp = lazy(() =>
  import("./prototypes/PrototypesApp").then((m) => ({ default: m.PrototypesApp }))
);
const Atelier2Shell = lazy(() =>
  import("./atelier2/Atelier2Shell").then((m) => ({ default: m.Atelier2Shell }))
);

const params = new URLSearchParams(window.location.search);
const isDesignPreview = params.has("preview");
const protoVal = (params.get("prototypes") || "").toLowerCase();
const isAtelier2 = params.has("atelier2") || protoVal.startsWith("atelier");
const isPrototypes = params.has("prototypes") && !isAtelier2;

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    {isAtelier2 ? (
      <Suspense fallback={<div style={{ padding: 24 }}>Loading ATELIER 2.0 Showcase...</div>}>
        <Atelier2Shell />
      </Suspense>
    ) : isPrototypes ? (
      <Suspense fallback={<div style={{ padding: 24 }}>Loading Creator Engine Visual Directions...</div>}>
        <PrototypesApp />
      </Suspense>
    ) : isDesignPreview ? (
      <Suspense fallback={<div style={{ padding: 24 }}>Loading Creator Engine Design Preview...</div>}>
        <DesignPreviewApp />
      </Suspense>
    ) : (
      <App />
    )}
  </React.StrictMode>
);
