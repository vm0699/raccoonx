export type PreviewShapeKind = "box" | "cylinder" | "sphere";

export type Vector3Tuple = [number, number, number];

export type PreviewShape = {
  kind: PreviewShapeKind | string;
  role: string;
  size: Vector3Tuple;
  position: Vector3Tuple;
  rotation: Vector3Tuple;
};

export type PrimitivePreview = {
  type: "primitive_composition";
  shapes: PreviewShape[];
};

export type DesignOption = {
  id: string;
  name: string;
  description: string;
  style: string;
  estimated_parameters: Record<string, number | string | boolean>;
  pros: string[];
  cons: string[];
  preview?: PrimitivePreview;
  cad_intent: {
    object_type: string;
    manufacturing_method: string;
    important_features: string[];
  };
};

export type DesignOptionsResponse = {
  options: DesignOption[];
};

export type DesignOptionsReadResponse = {
  options: DesignOption[];
  selected_option: DesignOption | null;
};

export type DesignOptionSelectResponse = {
  selected_option: {
    id: string;
    name: string;
  };
  next_step: string;
};
