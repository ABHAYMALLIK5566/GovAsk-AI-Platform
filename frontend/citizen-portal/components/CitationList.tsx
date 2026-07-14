import { ChatResponse } from "@/lib/api";
import { Badge } from "@/components/ui";

export function CitationList({ sources }: { sources: ChatResponse["sources"] }) {
  if (!sources || sources.length === 0) return null;
  return (
    <div className="mt-3 border-t border-gray-100 pt-3 dark:border-gray-800">
      <p className="mb-2 text-xs font-medium uppercase tracking-wide text-gray-400">Sources</p>
      <ul className="space-y-1.5">
        {sources.map((s, i) => (
          <li key={`${s.document_id}-${i}`} className="flex items-start gap-2 text-xs text-gray-600 dark:text-gray-400">
            <span className="mt-0.5 rounded bg-gray-100 px-1.5 py-0.5 font-mono text-[10px] text-gray-500 dark:bg-gray-800 dark:text-gray-400">
              {i + 1}
            </span>
            <span className="flex-1">
              {s.title || `Document #${s.document_id}`}
              {s.office && <span className="text-gray-400"> · {s.office}</span>}
              {typeof s.similarity === "number" && (
                <span className="text-gray-400"> · match {(s.similarity * 100).toFixed(0)}%</span>
              )}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function ConfidenceBadge({ confidence, verified }: { confidence: number; verified: boolean }) {
  if (!verified) return <Badge tone="amber">Could not be verified</Badge>;
  if (confidence >= 0.7) return <Badge tone="green">High confidence</Badge>;
  return <Badge tone="amber">Moderate confidence</Badge>;
}
