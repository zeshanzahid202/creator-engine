import React, { useEffect, useState } from "react";
import { Group, Panel, Separator } from "react-resizable-panels";

/**
 * Collapsible, resizable 3-column studio workspace dock backed by `react-resizable-panels` (MIT).
 * Automatically stacks cleanly on narrower viewports (< 1080px).
 */
export function StudioThreeColumnDock({
  left,
  center,
  right,
  leftSize = "24%",
  rightSize = "26%",
}: {
  left: React.ReactNode;
  center: React.ReactNode;
  right: React.ReactNode;
  leftSize?: string;
  rightSize?: string;
}): React.ReactElement {
  const [isWide, setIsWide] = useState(() => (typeof window === "undefined" ? true : window.innerWidth >= 1080));

  useEffect(() => {
    const onResize = () => setIsWide(window.innerWidth >= 1080);
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  if (!isWide) {
    return (
      <div className="ce-canvas-layout">
        {left}
        {center}
        {right}
      </div>
    );
  }

  return (
    <Group orientation="horizontal" style={{ alignItems: "stretch" }}>
      <Panel defaultSize={leftSize} minSize="16%" collapsible>
        {left}
      </Panel>
      <Separator className="ce-resize-handle" />
      <Panel minSize="38%">
        {center}
      </Panel>
      <Separator className="ce-resize-handle" />
      <Panel defaultSize={rightSize} minSize="18%" collapsible>
        {right}
      </Panel>
    </Group>
  );
}
