import { useState } from "react";
import { AnswerCard } from "./components/AnswerCard";
import { ErrorState } from "./components/ErrorState";
import { LoadingState } from "./components/LoadingState";
import { QueryInput } from "./components/QueryInput";
import { ApiError, askAppleConsultant } from "./lib/api";
import type { AskResponse } from "./lib/types";

function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<AskResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // V1 keeps state local and explicit. That makes the frontend easy to inspect
  // and avoids hiding important request flow behind unnecessary abstractions.
  const handleSubmit = async () => {
    const trimmedQuestion = question.trim();
    if (!trimmedQuestion) {
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await askAppleConsultant(trimmedQuestion);
      setResult(response);
    } catch (submissionError) {
      if (submissionError instanceof ApiError) {
        setError(submissionError.message);
      } else {
        setError("Something unexpected happened while talking to the backend.");
      }
      setResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setQuestion("");
    setResult(null);
    setError(null);
    setIsLoading(false);
  };

  return (
    <div className="min-h-screen px-4 py-8 text-ink sm:px-6 lg:px-8">
      <div className="mx-auto max-w-5xl">
        <header className="mx-auto max-w-3xl text-center">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-muted">
            Local AI Agent Prototype
          </p>
          <h1 className="mt-4 text-4xl font-semibold tracking-tight text-ink sm:text-5xl">
            Ask Apple India product questions with a narrow, grounded local agent.
          </h1>
          <p className="mx-auto mt-5 max-w-2xl text-base leading-8 text-muted sm:text-lg">
            A production-minded V1 using Strands for orchestration, LM Studio for the local model,
            and curated Apple India buy pages for source-grounded answers.
          </p>
        </header>

        <main className="mx-auto mt-10 max-w-4xl space-y-6">
          <QueryInput
            question={question}
            isLoading={isLoading}
            onQuestionChange={setQuestion}
            onSubmit={handleSubmit}
            onReset={handleReset}
          />

          {isLoading ? <LoadingState /> : null}
          {!isLoading && error ? <ErrorState message={error} /> : null}
          {!isLoading && result ? <AnswerCard result={result} /> : null}
        </main>
      </div>
    </div>
  );
}

export default App;

