import type { AskResponse } from "../lib/types";
import { DetailsPanel } from "./DetailsPanel";

interface AnswerCardProps {
  result: AskResponse;
}

export function AnswerCard({ result }: AnswerCardProps) {
  return (
    <article className="rounded-[2rem] border border-line/80 bg-panel p-6 shadow-soft backdrop-blur-xl sm:p-7">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.22em] text-muted">
            Final Answer
          </p>
          <h2 className="mt-2 text-2xl font-semibold tracking-tight text-ink">
            Apple India response
          </h2>
        </div>

        <div className="rounded-full border border-line bg-white px-3 py-1 text-sm text-muted">
          {result.source_urls.length} source{result.source_urls.length === 1 ? "" : "s"}
        </div>
      </div>

      <div className="mt-5 rounded-[1.5rem] border border-line/80 bg-white/70 p-5">
        <p className="whitespace-pre-wrap text-base leading-8 text-ink">{result.answer}</p>
      </div>

      {result.notes.length > 0 ? (
        <div className="mt-5 rounded-[1.5rem] border border-line/80 bg-canvas/80 p-4">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted">
            Backend notes
          </p>
          <ul className="mt-2 space-y-1 text-sm leading-6 text-muted">
            {result.notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <DetailsPanel extractedData={result.extracted_data} sourceUrls={result.source_urls} />
    </article>
  );
}

