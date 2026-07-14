"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ChatResponse } from "@/lib/api";
import { CitationList, ConfidenceBadge } from "@/components/CitationList";
import { Badge } from "@/components/ui";

export function UserBubble({ text }: { text: string }) {
  return (
    <div className="flex justify-end">
      <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-brand-600 px-4 py-2.5 text-sm text-white">{text}</div>
    </div>
  );
}

export function AssistantStructuredBubble({ response }: { response: ChatResponse }) {
  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] rounded-2xl rounded-tl-sm border border-gray-200 bg-white px-4 py-3 text-sm dark:border-gray-800 dark:bg-gray-900">
        <div className="mb-2 flex flex-wrap items-center gap-2">
          {response.department && <Badge tone="gray">{response.department}</Badge>}
          <ConfidenceBadge confidence={response.confidence} verified={response.verified} />
        </div>

        <div className="prose-citizen">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{response.summary}</ReactMarkdown>
        </div>

        {response.verified && (
          <dl className="mt-3 grid grid-cols-1 gap-x-4 gap-y-1.5 text-xs sm:grid-cols-2">
            {response.office && <Field label="Office" value={response.office} />}
            {response.law && <Field label="Law" value={response.law} />}
            {response.rule && <Field label="Rule / Section" value={response.rule} />}
            {response.government_fee && <Field label="Fee" value={response.government_fee} />}
            {response.timeline && <Field label="Timeline" value={response.timeline} />}
            {response.contact && <Field label="Contact" value={response.contact} />}
          </dl>
        )}

        {response.procedure && response.procedure.length > 0 && (
          <div className="mt-3">
            <p className="mb-1 text-xs font-medium uppercase tracking-wide text-gray-400">Procedure</p>
            <ol className="list-decimal space-y-1 pl-4 text-sm">
              {response.procedure.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
          </div>
        )}

        {response.required_documents && response.required_documents.length > 0 && (
          <div className="mt-3">
            <p className="mb-1 text-xs font-medium uppercase tracking-wide text-gray-400">Required documents</p>
            <ul className="list-disc space-y-1 pl-4 text-sm">
              {response.required_documents.map((doc, i) => (
                <li key={i}>{doc}</li>
              ))}
            </ul>
          </div>
        )}

        {response.notes && <p className="mt-3 text-xs italic text-gray-500 dark:text-gray-400">{response.notes}</p>}

        <CitationList sources={response.sources} />

        <div className="mt-3 flex gap-2">
          <button
            onClick={() => navigator.clipboard.writeText(response.summary)}
            className="text-xs text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
          >
            Copy
          </button>
          <button onClick={() => window.print()} className="text-xs text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
            Print
          </button>
        </div>
      </div>
    </div>
  );
}

export function AssistantHistoryBubble({ text, confidence }: { text: string; confidence: number | null }) {
  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] rounded-2xl rounded-tl-sm border border-gray-200 bg-white px-4 py-3 text-sm dark:border-gray-800 dark:bg-gray-900">
        {confidence !== null && (
          <div className="mb-2">
            <ConfidenceBadge confidence={confidence} verified={confidence >= 0.35} />
          </div>
        )}
        <div className="prose-citizen">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-gray-400">{label}</dt>
      <dd className="font-medium">{value}</dd>
    </div>
  );
}
