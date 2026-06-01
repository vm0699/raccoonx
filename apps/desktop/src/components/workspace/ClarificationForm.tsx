import { useState } from "react";
import type {
  ClarificationAnswer,
  ClarificationQuestion,
} from "../../types/clarification";
import Button from "../ui/Button";
import Card from "../ui/Card";

type ClarificationFormProps = {
  isSubmitting: boolean;
  onSubmit: (answers: ClarificationAnswer[]) => void;
  questions: ClarificationQuestion[];
};

function ClarificationForm({
  isSubmitting,
  onSubmit,
  questions,
}: ClarificationFormProps) {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);

  const updateAnswer = (questionId: string, value: string) => {
    setAnswers((current) => ({ ...current, [questionId]: value }));
  };

  const handleSubmit = () => {
    const missingRequired = questions.filter(
      (question) => question.required && !answers[question.id]?.trim(),
    );
    if (missingRequired.length > 0) {
      setError("Answer all required clarification questions.");
      return;
    }
    setError(null);
    onSubmit(
      questions.map((question) => ({
        question_id: question.id,
        answer: answers[question.id] ?? "",
      })),
    );
  };

  return (
    <Card className="clarification-card">
      <div className="section-heading">
        <span className="section-kicker">Clarification</span>
        <h2>Answer CAD questions</h2>
      </div>
      <div className="clarification-form">
        {questions.map((question) => (
          <label className="clarification-field" key={question.id}>
            <span>
              {question.question}
              {question.required ? " *" : ""}
            </span>
            {question.helper_text ? <small>{question.helper_text}</small> : null}
            {question.type === "choice" ? (
              <select
                onChange={(event) => updateAnswer(question.id, event.target.value)}
                value={answers[question.id] ?? ""}
              >
                <option value="">Select an option</option>
                {question.options.map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </select>
            ) : (
              <input
                onChange={(event) => updateAnswer(question.id, event.target.value)}
                type={question.type === "number" ? "number" : "text"}
                value={answers[question.id] ?? ""}
              />
            )}
          </label>
        ))}
      </div>
      {error ? <div className="error-message">{error}</div> : null}
      <Button disabled={isSubmitting} onClick={handleSubmit}>
        {isSubmitting ? "Saving Answers..." : "Submit Answers"}
      </Button>
    </Card>
  );
}

export default ClarificationForm;
