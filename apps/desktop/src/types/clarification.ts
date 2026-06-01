export type ClarificationQuestion = {
  id: string;
  question: string;
  type: "text" | "number" | "choice";
  required: boolean;
  helper_text: string;
  options: string[];
};

export type ClarificationAnswer = {
  question_id: string;
  answer: string;
};

export type ClarificationGenerateResponse = {
  clarification: {
    project_id: string;
    status: string;
    questions: ClarificationQuestion[];
  };
};

export type ClarificationAnswersResponse = {
  clarification: {
    project_id: string;
    status: string;
    answer_count: number;
  };
};
