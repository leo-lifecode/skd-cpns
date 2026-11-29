import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { cn } from '@/lib/utils';

/**
 * Renderer Markdown untuk soal dan pembahasan (mendukung tabel).
 * Blockquote dipakai sebagai kotak "Trik cepat".
 */
export function Markdown({ children, className }: { children: string; className?: string }) {
  return (
    <div className={cn('text-[16px] leading-relaxed', className)}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          p: ({ node, ...props }) => <p className="my-2 first:mt-0 last:mb-0" {...props} />,
          strong: ({ node, ...props }) => <strong className="font-semibold" {...props} />,
          ol: ({ node, ...props }) => <ol className="my-2 list-decimal space-y-1 pl-6" {...props} />,
          ul: ({ node, ...props }) => <ul className="my-2 list-disc space-y-1 pl-6" {...props} />,
          code: ({ node, ...props }) => <code className="rounded bg-secondary px-1 py-0.5 text-[0.92em]" {...props} />,
          blockquote: ({ node, ...props }) => (
            <blockquote className="my-3 rounded-md border-l-4 border-primary bg-accent px-4 py-3 text-[15px] [&>p]:my-1" {...props} />
          ),
          table: ({ node, ...props }) => (
            <div className="my-3 overflow-x-auto rounded-md border bg-card">
              <table className="w-full border-collapse text-sm" {...props} />
            </div>
          ),
          th: ({ node, ...props }) => <th className="border-b bg-secondary px-3 py-2 text-left font-semibold" {...props} />,
          td: ({ node, ...props }) => <td className="border-b px-3 py-2 align-top last:border-r-0" {...props} />,
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}
