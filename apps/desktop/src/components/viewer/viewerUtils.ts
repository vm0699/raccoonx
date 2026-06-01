import type {
  PreviewShape,
  PreviewShapeKind,
  PrimitivePreview,
  Vector3Tuple,
} from "../../types/designOption";

const SUPPORTED_SHAPES = new Set<PreviewShapeKind>(["box", "cylinder", "sphere"]);

export type NormalizedPreview = {
  shapes: PreviewShape[];
  unsupportedCount: number;
};

export function isSupportedShape(kind: string): kind is PreviewShapeKind {
  return SUPPORTED_SHAPES.has(kind as PreviewShapeKind);
}

export function degreesToRadians(rotation: Vector3Tuple): Vector3Tuple {
  return rotation.map((value) => (value * Math.PI) / 180) as Vector3Tuple;
}

export function normalizePreviewShapes(
  preview: PrimitivePreview | null | undefined,
  compact = false,
): NormalizedPreview {
  const sourceShapes = Array.isArray(preview?.shapes) ? preview.shapes : [];
  const validShapes = sourceShapes.filter(isValidShape);
  const supportedShapes = validShapes.filter((shape) => isSupportedShape(shape.kind));
  const unsupportedCount = validShapes.length - supportedShapes.length;

  if (supportedShapes.length === 0) {
    return { shapes: [], unsupportedCount };
  }

  const maxDimension = Math.max(
    ...supportedShapes.flatMap((shape) => [...shape.size, ...shape.position.map(Math.abs)]),
    1,
  );
  const target = compact ? 2.6 : 4.2;
  const scale = target / maxDimension;
  const center = calculateCenter(supportedShapes);

  return {
    unsupportedCount,
    shapes: supportedShapes.map((shape) => ({
      ...shape,
      size: scaleTuple(shape.size, scale),
      position: scaleTuple(
        [
          shape.position[0] - center[0],
          shape.position[1] - center[1],
          shape.position[2] - center[2],
        ],
        scale,
      ),
      rotation: [...shape.rotation],
    })),
  };
}

function isValidShape(shape: PreviewShape): boolean {
  return (
    typeof shape?.kind === "string" &&
    isTuple(shape.size) &&
    isTuple(shape.position) &&
    isTuple(shape.rotation)
  );
}

function isTuple(value: unknown): value is Vector3Tuple {
  return (
    Array.isArray(value) &&
    value.length === 3 &&
    value.every((item) => typeof item === "number" && Number.isFinite(item))
  );
}

function scaleTuple(tuple: Vector3Tuple, scale: number): Vector3Tuple {
  return tuple.map((value) => value * scale) as Vector3Tuple;
}

function calculateCenter(shapes: PreviewShape[]): Vector3Tuple {
  const totals = shapes.reduce<Vector3Tuple>(
    (accumulator, shape) => [
      accumulator[0] + shape.position[0],
      accumulator[1] + shape.position[1],
      accumulator[2] + shape.position[2],
    ],
    [0, 0, 0],
  );
  return totals.map((value) => value / shapes.length) as Vector3Tuple;
}
