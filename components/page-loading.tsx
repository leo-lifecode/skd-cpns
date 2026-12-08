import { Loader2 } from 'lucide-react';

/** Tampilan sementara saat halaman server sedang disiapkan (dipakai oleh berkas loading.tsx). */
export function PageLoading({ label = 'Memuat halaman...', hint }: { label?: string; hint?: string }) {
  return (
    <div className="mx-auto flex min-h-[70vh] max-w-md flex-col items-center justify-center gap-4 px-6 text-center" role="status" aria-live="polite">
      <Loader2 className="h-10 w-10 animate-spin text-primary" aria-hidden />
      <p className="text-base font-semibold">{label}</p>
      {hint ? <p className="text-sm text-muted-foreground">{hint}</p> : null}
      <div className="mt-2 w-full space-y-3" aria-hidden>
        <div className="h-4 w-full animate-pulse rounded bg-secondary" />
        <div className="h-4 w-5/6 animate-pulse rounded bg-secondary" />
        <div className="h-4 w-2/3 animate-pulse rounded bg-secondary" />
      </div>
    </div>
  );
}

/** Lapisan layar penuh untuk proses yang sedang berjalan (mulai ujian, menilai). */
export function BlockingOverlay({ label, hint }: { label: string; hint?: string }) {
  return (
    <div className="fixed inset-0 z-[70] flex flex-col items-center justify-center gap-3 bg-background/90 px-6 text-center backdrop-blur-sm" role="status" aria-live="assertive">
      <Loader2 className="h-12 w-12 animate-spin text-primary" aria-hidden />
      <p className="text-lg font-semibold">{label}</p>
      {hint ? <p className="max-w-sm text-sm text-muted-foreground">{hint}</p> : null}
    </div>
  );
}
