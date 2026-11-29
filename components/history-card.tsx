import Link from 'next/link';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { MAX_SCORE, PASSING } from '@/lib/exam';
import { formatDateId } from '@/lib/utils';

type Attempt = {
  id: string;
  started_at: string;
  deadline_at: string;
  status: string;
  score_twk: number | null;
  score_tiu: number | null;
  score_tkp: number | null;
  score_total: number | null;
  passed: boolean | null;
  repeat_count: number;
};

export function HistoryCard({ attempt: a }: { attempt: Attempt }) {
  const expired = new Date(a.deadline_at).getTime() <= Date.now();
  const active = a.status === 'in_progress' && !expired;
  const href = active ? `/tryout/${a.id}` : `/hasil/${a.id}`;
  const finished = a.status === 'finished';

  return (
    <div className="flex flex-col gap-4 rounded-lg border bg-card p-4 shadow-sm sm:flex-row sm:items-center sm:justify-between">
      <Link href={href} className="min-w-0 flex-1 rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
        <p className="text-sm text-muted-foreground">{formatDateId(a.started_at)}</p>
        {finished ? (
          <>
            <p className="mt-1 text-3xl font-bold tabular-nums">
              {a.score_total}
              <span className="ml-1 text-base font-normal text-muted-foreground">
                dari {MAX_SCORE.TWK + MAX_SCORE.TIU + MAX_SCORE.TKP}
              </span>
            </p>
            <div className="mt-2 flex flex-wrap gap-2 text-sm">
              <Badge variant={(a.score_twk ?? 0) >= PASSING.TWK ? 'success' : 'danger'}>TWK {a.score_twk}</Badge>
              <Badge variant={(a.score_tiu ?? 0) >= PASSING.TIU ? 'success' : 'danger'}>TIU {a.score_tiu}</Badge>
              <Badge variant={(a.score_tkp ?? 0) >= PASSING.TKP ? 'success' : 'danger'}>TKP {a.score_tkp}</Badge>
              {a.repeat_count > 0 && <Badge variant="outline">{a.repeat_count} soal ulang</Badge>}
            </div>
          </>
        ) : (
          <p className="mt-1 text-lg font-semibold">{active ? 'Sedang berlangsung' : 'Waktu habis, nilai belum dihitung'}</p>
        )}
      </Link>
      <div className="flex flex-wrap items-center gap-2 sm:justify-end">
        {finished && <Badge variant={a.passed ? 'success' : 'danger'}>{a.passed ? 'Lolos' : 'Belum lolos'}</Badge>}
        {finished ? (
          <Button asChild variant="outline">
            <Link href={`/review/${a.id}`}>Review soal</Link>
          </Button>
        ) : (
          <Button asChild>
            <Link href={href}>{active ? 'Lanjutkan' : 'Lihat nilai'}</Link>
          </Button>
        )}
      </div>
    </div>
  );
}
