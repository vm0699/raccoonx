export type AllowedOperationsResponse = {
  operations: string[];
};

export type ValidationIssue = {
  field: string;
  message: string;
};

export type CadPlanValidationResponse = {
  valid: boolean;
  errors: ValidationIssue[];
  warnings: ValidationIssue[];
  saved: boolean;
};
