import type { ExtractedPage } from "../lib/types";

interface DetailsPanelProps {
  extractedData: ExtractedPage[];
  sourceUrls: string[];
}

export function DetailsPanel({ extractedData, sourceUrls }: DetailsPanelProps) {
  return (
    <details className="group mt-6 rounded-[1.5rem] border border-line/80 bg-white/60">
      <summary className="cursor-pointer list-none px-5 py-4 text-sm font-semibold text-ink">
        <span className="inline-flex items-center gap-2">
          Structured extraction details
          <span className="text-xs font-medium text-muted transition group-open:rotate-45">+</span>
        </span>
      </summary>

      <div className="border-t border-line/80 px-5 py-5">
        <div className="mb-6">
          <p className="text-xs font-semibold uppercase tracking-[0.22em] text-muted">
            Source URLs
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {sourceUrls.map((url) => (
              <a
                key={url}
                className="rounded-full border border-line bg-white px-3 py-1.5 text-sm text-ink transition hover:border-ink/20"
                href={url}
                rel="noreferrer"
                target="_blank"
              >
                {new URL(url).pathname}
              </a>
            ))}
          </div>
        </div>

        <div className="space-y-4">
          {extractedData.map((page) => (
            <section
              key={page.url}
              className="rounded-[1.25rem] border border-line/70 bg-white/70 p-4"
            >
              <div className="mb-4">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted">
                  {page.page_type} page
                </p>
                <p className="mt-1 text-sm text-muted">{page.page_title ?? page.url}</p>
                {page.source_summary ? (
                  <p className="mt-2 text-sm leading-6 text-muted">{page.source_summary}</p>
                ) : null}
              </div>

              <div className="space-y-4">
                {page.products.map((product) => (
                  <article
                    key={`${page.url}-${product.product_name}`}
                    className="rounded-[1.1rem] border border-line/70 bg-canvas/60 p-4"
                  >
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                      <div>
                        <h3 className="text-lg font-semibold text-ink">{product.product_name}</h3>
                        <p className="text-sm text-muted">{product.product_family}</p>
                      </div>
                      <div className="rounded-full border border-line bg-white px-3 py-1 text-sm font-medium text-ink">
                        {product.visible_starting_price ?? "Starting price not found"}
                      </div>
                    </div>

                    {product.visible_configuration_options.length > 0 ? (
                      <div className="mt-4">
                        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted">
                          Visible configuration options
                        </p>
                        <ul className="mt-3 space-y-2 text-sm leading-6 text-ink">
                          {product.visible_configuration_options.map((option) => (
                            <li key={option} className="rounded-2xl bg-white/70 px-3 py-2">
                              {option}
                            </li>
                          ))}
                        </ul>
                      </div>
                    ) : null}

                    {product.notes.length > 0 ? (
                      <div className="mt-4">
                        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted">
                          Notes
                        </p>
                        <ul className="mt-2 space-y-1 text-sm leading-6 text-muted">
                          {product.notes.map((note) => (
                            <li key={note}>{note}</li>
                          ))}
                        </ul>
                      </div>
                    ) : null}
                  </article>
                ))}
              </div>

              {page.missing_fields.length > 0 ? (
                <p className="mt-4 text-sm text-muted">
                  Missing fields: {page.missing_fields.join(", ")}
                </p>
              ) : null}
            </section>
          ))}
        </div>
      </div>
    </details>
  );
}

