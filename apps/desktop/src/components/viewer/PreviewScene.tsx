import { Grid, OrbitControls } from "@react-three/drei";
import type { PreviewShape } from "../../types/designOption";
import PrimitiveShape from "./PrimitiveShape";

type PreviewSceneProps = {
  compact?: boolean;
  shapes: PreviewShape[];
};

function PreviewScene({ compact = false, shapes }: PreviewSceneProps) {
  return (
    <>
      <ambientLight intensity={0.75} />
      <directionalLight intensity={1.1} position={[4, 5, 6]} />
      <directionalLight intensity={0.35} position={[-4, 3, -5]} />
      <group>
        {shapes.map((shape, index) => (
          <PrimitiveShape key={`${shape.role}-${index}`} shape={shape} />
        ))}
      </group>
      <Grid
        args={[compact ? 5 : 8, compact ? 5 : 8]}
        cellColor="#d7dde7"
        cellSize={0.5}
        fadeDistance={compact ? 8 : 12}
        fadeStrength={1}
        sectionColor="#c3cad6"
        sectionSize={2}
      />
      <OrbitControls
        enableDamping
        enablePan={!compact}
        enableZoom={!compact}
        makeDefault
        maxDistance={compact ? 8 : 12}
        minDistance={2}
      />
    </>
  );
}

export default PreviewScene;
