import type { PreviewShape } from "../../types/designOption";
import { degreesToRadians } from "./viewerUtils";

type PrimitiveShapeProps = {
  shape: PreviewShape;
};

function PrimitiveShape({ shape }: PrimitiveShapeProps) {
  const rotation = degreesToRadians(shape.rotation);
  const color = colorForRole(shape.role);

  if (shape.kind === "box") {
    return (
      <mesh position={shape.position} rotation={rotation}>
        <boxGeometry args={shape.size} />
        <meshStandardMaterial color={color} roughness={0.55} metalness={0.08} />
      </mesh>
    );
  }

  if (shape.kind === "cylinder") {
    const radius = Math.max((shape.size[0] + shape.size[1]) / 4, 0.04);
    const height = Math.max(shape.size[2], 0.04);
    return (
      <mesh position={shape.position} rotation={rotation}>
        <cylinderGeometry args={[radius, radius, height, 36]} />
        <meshStandardMaterial color={color} roughness={0.55} metalness={0.08} />
      </mesh>
    );
  }

  if (shape.kind === "sphere") {
    const radius = Math.max((shape.size[0] + shape.size[1] + shape.size[2]) / 6, 0.04);
    return (
      <mesh position={shape.position} rotation={rotation}>
        <sphereGeometry args={[radius, 32, 16]} />
        <meshStandardMaterial color={color} roughness={0.55} metalness={0.08} />
      </mesh>
    );
  }

  return null;
}

function colorForRole(role: string): string {
  const normalized = role.toLowerCase();
  if (normalized.includes("base")) {
    return "#475569";
  }
  if (normalized.includes("support") || normalized.includes("back")) {
    return "#2563eb";
  }
  if (normalized.includes("lip") || normalized.includes("slot")) {
    return "#0f766e";
  }
  return "#64748b";
}

export default PrimitiveShape;
