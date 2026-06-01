export type DfmCheck = {
  name: string;
  status: string;
  message: string;
};

export type DfmCheckResponse = {
  method: string;
  status: string;
  score: number | null;
  checks: DfmCheck[];
};
