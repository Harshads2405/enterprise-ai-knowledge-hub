import type { Citation } from "@/lib/api/conversations";

type CitationListProps = {
  sources: Citation[];
};

export default function CitationList({
  sources,
}: CitationListProps) {
  if (sources.length === 0) {
    return null;
  }

  return (
    <div className="message-sources">
      <p className="sources-title">Sources</p>

      {sources.map((source, index) => (
        <div
          key={`${source.document_id}-${source.chunk_id ?? index}`}
          className="source-item"
        >
          <div className="source-item-header">
            <span className="source-item-title">
              {source.document_title ??
                source.source_name ??
                `Document ${source.document_id}`}
            </span>

            {source.page !== undefined &&
              source.page !== null && (
                <small>Page {source.page}</small>
              )}
          </div>

          <span className="source-item-context">
            Verified knowledge-base source
          </span>
        </div>
      ))}
    </div>
  );
}
