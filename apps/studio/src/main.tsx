import React, { Suspense, lazy } from "react";
import ReactDOM from "react-dom/client";
import "./styles.css";
import { App } from "./App";

const DesignPreviewApp = lazy(() =>
  import("./preview/DesignPreviewApp").then((m) => ({ default: m.DesignPreviewApp }))
);

const isDesignPreview = new URLSearchParams(window.location.search).has("preview");

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    {isDesignPreview ? (
      <Suspense fallback={<div style={{ padding: 24 }}>Loading Creator Engine Design Preview...</div>}>
        <DesignPreviewApp />
      </Suspense>
    ) : (
      <App />
    )}
  </React.StrictMode>
);
