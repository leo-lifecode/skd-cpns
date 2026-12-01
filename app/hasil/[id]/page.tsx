import Link from 'next/link';
import { notFound, redirect } from 'next/navigation';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { MAX_SCORE, PASSING, QUOTA, SUBTESTS, SUBTEST_LABEL } from '@/lib/exam';
import { finalizeAttempt } from '@/lib/finalize';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';
import type { Subtest } from '@/lib/types';
import { cn, formatDateId } from '@/lib/utils';

export const dynamic = 'force-dynamic';

export default async function HasilPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect('/login');

  const { data: attempt } = await supabase.from('attempts').select('*').eq('id', params.id).maybeSingle();
  if (!attempt) notFound();

  if (attempt.status !== 'finished') {
    if (new Date(attempt.deadline_at).getTime() <= Date.now()) {
      await finalizeAttempt(createAdminClient(), attempt.id);
      redirect(`/hasil/${attempt.id}`);
    }
    redirect(`/tryout/${attempt.id}`);
  }

  const { data: rows } = await supabase
    .from('attempt_questions')
    .select('subtest, answer_key, is_correct')
    .eq('attempt_id', attempt.id);
  const all = rows ?? [];

  const scoreOf: Record<Subtest, number> = {
    TWK: attempt.score_twk ?? 0,
    TIU: attempt.score_tiu ?? 0,
    TKP: attempt.score_tkp ?? 0,
  };
  const failed = SUBTESTS.filter((s) => scoreOf[s] < PASSING[s]);
  const incomplete = SUBTESTS.filter((s) => all.filter((r) => r.subtest === s).length < QUOTA[s]);
  const maxTotal = MAX_SCORE.TWK + MAX_SCORE.TIU + MAX_SCORE.TKP;
  const minutes =
    attempt.finished_at ? Math.max(1, Math.round((Date.parse(attempt.finished_at) - Date.parse(attempt.started_at)) / 60000)) : null;

  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <Card>
        <CardHeader>
          <CardDescription>{formatDateId(attempt.started_at)}</CardDescription>
          <CardTitle className="text-xl">Hasil try out</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap items-end justify-between gap-3">
            <p className="text-5xl font-bold tabular-nums">
              {attempt.score_total}
              <span className="ml-2 text-lg font-normal text-muted-foreground">dari {maxTotal}</span>
            </p>
            <Badge variant={attempt.passed ? 'success' : 'danger'} className="px-3 py-1 text-sm">
              {attempt.passed ? 'Lolos passing grade' : 'Belum lolos passing grade'}
            </Badge>
          </div>
          <p className="mt-3 text-sm text-muted-foreground">
            {attempt.passed
              ? 'Ketiga subtes memenuhi nilai minimal formasi umum.'
              : `Belum memenuhi nilai minimal pada ${failed.join(', ')}. Lolos berarti ketiga subtes sama-sama mencapai batasnya.`}
            {minutes !== null && ` Waktu pengerjaan ${minutes} menit.`}
            {attempt.repeat_count > 0 && ` ${attempt.repeat_count} soal berasal dari soal yang pernah salah.`}
          </p>
        </CardContent>
      </Card>

      {incomplete.length > 0 && (
        <p role="note" className="mt-4 rounded-md border border-warning/60 bg-warning/15 px-4 py-3 text-sm">
          Bank soal {incomplete.join(', ')} belum lengkap, sehingga sesi ini memuat kurang dari susunan SKD penuh untuk subtes tersebut. Nilai dan status lolos
          belum mencerminkan SKD sebenarnya sampai bank soalnya terisi.
        </p>
      )}

      <h2 className="mb-3 mt-8 text-lg font-bold">Rincian per subtes</h2>
      <div className="grid gap-3 sm:grid-cols-3">
        {SUBTESTS.map((st) => {
          const group = all.filter((r) => r.subtest === st);
          const answered = group.filter((r) => r.answer_key).length;
          const correct = group.filter((r) => r.is_correct).length;
          const score = scoreOf[st];
          const min = PASSING[st];
          const max = MAX_SCORE[st];
          const ok = score >= min;
          const diff = Math.abs(score - min);
          return (
            <Card key={st}>
              <CardHeader className="pb-3">
                <CardDescription>{SUBTEST_LABEL[st]}</CardDescription>
                <CardTitle className="flex items-baseline gap-2">
                  <span>{st}</span>
                  <Badge variant={ok ? 'success' : 'danger'}>{ok ? 'Tercapai' : 'Belum'}</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold tabular-nums">
                  {score}
                  <span className="ml-1 text-sm font-normal text-muted-foreground">/ {max}</span>
                </p>
                <div
                  className="relative mt-3 h-2.5 rounded-full bg-secondary"
                  role="img"
                  aria-label={`Nilai ${score} dari ${max}, batas lolos ${min}`}
                >
                  <div
                    className={cn('h-full rounded-full', ok ? 'bg-success' : 'bg-danger')}
                    style={{ width: `${Math.min(100, (score / max) * 100)}%` }}
                  />
                  <div className="absolute -top-1 w-0.5 bg-foreground" style={{ left: `${(min / max) * 100}%`, height: '18px' }} />
                </div>
                <p className="mt-2 text-sm">
                  Nilai minimal <span className="font-semibold">{min}</span>
                </p>
                <p className={cn('text-sm', ok ? 'text-success' : 'text-danger')}>
                  {ok ? `Lebih ${diff} poin dari batas` : `Kurang ${diff} poin dari batas`}
                </p>
                {group.length < QUOTA[st] && (
                  <p className="mt-2 text-xs text-warning-foreground/80">Hanya {group.length} dari {QUOTA[st]} soal tersedia.</p>
                )}
                <p className="mt-2 text-sm text-muted-foreground">
                  {st === 'TKP'
                    ? `${answered} dari ${group.length} soal dijawab`
                    : `${correct} dari ${group.length} soal benar (minimal ${min / 5})`}
                </p>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="mt-8 flex flex-col-reverse gap-3 sm:flex-row sm:justify-between">
        <Button asChild variant="outline" size="lg">
          <Link href="/">Kembali</Link>
        </Button>
        <Button asChild size="lg">
          <Link href={`/review/${attempt.id}`}>Review soal</Link>
        </Button>
      </div>
    </main>
  );
}
