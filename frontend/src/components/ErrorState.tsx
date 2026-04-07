interface ErrorStateProps {
  message: string;
}

export function ErrorState({ message }: ErrorStateProps) {
  return (
    <div className="rounded-[2rem] border border-red-200 bg-white/80 p-6 shadow-soft backdrop-blur-xl">
      <p className="text-xs font-semibold uppercase tracking-[0.22em] text-red-500">
        Request Error
      </p>
      <p className="mt-3 text-base leading-7 text-ink">{message}</p>
    </div>
  );
}

