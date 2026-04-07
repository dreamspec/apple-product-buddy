import { FormEvent, KeyboardEvent } from "react";

interface QueryInputProps {
  question: string;
  isLoading: boolean;
  onQuestionChange: (value: string) => void;
  onSubmit: () => void;
  onReset: () => void;
}

export function QueryInput({
  question,
  isLoading,
  onQuestionChange,
  onSubmit,
  onReset,
}: QueryInputProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onSubmit();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      onSubmit();
    }
  };

  return (
    <form
      className="rounded-[2rem] border border-line/80 bg-panel p-5 shadow-soft backdrop-blur-xl sm:p-7"
      onSubmit={handleSubmit}
    >
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.22em] text-muted">
            Apple India Consultant
          </p>
          <p className="mt-1 text-sm text-muted">
            Ask one narrow, source-grounded question about Apple India products.
          </p>
        </div>
      </div>

      <label className="sr-only" htmlFor="question">
        Apple India question
      </label>
      <textarea
        id="question"
        className="min-h-32 w-full resize-none rounded-[1.5rem] border border-line/80 bg-white/70 px-5 py-4 text-base leading-7 text-ink outline-none transition focus:border-ink/25 focus:ring-2 focus:ring-black/5"
        placeholder='Try "What is the starting price of Mac Studio on Apple India?"'
        value={question}
        onChange={(event) => onQuestionChange(event.target.value)}
        onKeyDown={handleKeyDown}
        disabled={isLoading}
      />

      <div className="mt-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-muted">
          The backend fetches curated Apple India pages and sends only compact extracted data to the model.
        </p>

        <div className="flex items-center gap-3">
          <button
            type="button"
            className="rounded-full border border-line bg-white/75 px-4 py-2 text-sm font-medium text-ink transition hover:bg-white disabled:cursor-not-allowed disabled:opacity-50"
            onClick={onReset}
            disabled={isLoading && !question}
          >
            Reset
          </button>
          <button
            type="submit"
            className="rounded-full bg-ink px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-black disabled:cursor-not-allowed disabled:opacity-60"
            disabled={isLoading || !question.trim()}
          >
            {isLoading ? "Asking..." : "Ask"}
          </button>
        </div>
      </div>
    </form>
  );
}

