import { Canvas } from "@react-three/fiber";
import type { PrimitivePreview } from "../../types/designOption";
import PreviewScene from "./PreviewScene";
import ViewerEmptyState from "./ViewerEmptyState";
import { normalizePreviewShapes } from "./viewerUtils";

type PrimitivePreviewCanvasProps = {
  compact?: boolean;
  label?: string;
  preview: PrimitivePreview | null | undefined;
};

function PrimitivePreviewCanvas({
  compact = false,
  label,
  preview,
}: PrimitivePreviewCanvasProps) {
  const normalized = normalizePreviewShapes(preview, compact);

  if (normalized.shapes.length === 0) {
    return (
      <div className={compact ? "preview-canvas compact" : "preview-canvas"}>
        <ViewerEmptyState />
      </div>
    );
  }

  return (
    <div className={compact ? "preview-canvas compact" : "preview-canvas"}>
      {label ? <div className="viewer-label">{label}</div> : null}
      {normalized.unsupportedCount > 0 ? (
        <div className="viewer-warning">Some preview shapes are unsupported in MVP1.</div>
      ) : null}
      <Canvas
        camera={{
          fov: 38,
          position: compact ? [3.6, 3, 4.2] : [5.6, 4.8, 6.2],
        }}
        dpr={[1, 1.75]}
      >
        <color args={["#fbfcfe"]} attach="background" />
        <PreviewScene compact={compact} shapes={normalized.shapes} />
      </Canvas>
    </div>
  );
}

export default PrimitivePreviewCanvas;
