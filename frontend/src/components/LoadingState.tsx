export function LoadingState() {
  return (
    <div className="rounded-[2rem] border border-line/80 bg-panel p-6 shadow-soft backdrop-blur-xl">
      <p className="text-xs font-semibold uppercase tracking-[0.22em] text-muted">
        Working
      </p>
      <div className="mt-4 space-y-3 animate-pulse">
        <div className="h-4 w-5/6 rounded-full bg-black/8" />
        <div className="h-4 w-4/6 rounded-full bg-black/8" />
        <div className="h-4 w-3/6 rounded-full bg-black/8" />
      </div>
      <p className="mt-4 text-sm text-muted">
        The agent is choosing an Apple India page, extracting structured data, and drafting the final answer.
      </p>
    </div>
  );
}

