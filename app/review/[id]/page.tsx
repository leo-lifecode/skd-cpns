import Link from 'next/link';
import { notFound, redirect } from 'next/navigation';
import { ReviewList } from '@/components/review-list';
import { Button } from '@/components/ui/button';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';
import type { ReviewItem, Subtest } from '@/lib/types';

export const dynamic = 'force-dynamic';

export default async function ReviewPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect('/login');

  // RLS memastikan hanya pemilik sesi yang bisa membaca baris ini.
  const { data: attempt } = await supabase.from('attempts').select('id, status').eq('id', params.id).maybeSingle();
  if (!attempt) notFound();
  if (attempt.status !== 'finished') redirect(`/hasil/${attempt.id}`);

  const { data: rows } = await supabase.from('attempt_questions').select('*').eq('attempt_id', attempt.id).order('position');
  const aq = rows ?? [];
  const ids = aq.map((r) => r.question_id as string);

  const { data: qs } = await supabase.from('questions').select('*').in('id', ids);
  // Kunci dan pembahasan hanya dibuka setelah sesi selesai, lewat service role.
  const { data: keys } = await createAdminClient().from('question_keys').select('*').in('question_id', ids);

  const qMap = new Map((qs ?? []).map((q) => [q.id as string, q]));
  const kMap = new Map((keys ?? []).map((k) => [k.question_id as string, k]));

  const items: ReviewItem[] = aq
    .map((r) => {
      const q = qMap.get(r.question_id);
      const k = kMap.get(r.question_id);
      if (!q || !k) return null;
      return {
        position: r.position as number,
        subtest: r.subtest as Subtest,
        kategori: q.kategori as string,
        body: q.body as string,
        bodySvg: (q.body_svg as string | null) ?? null,
        options: q.options,
        userAnswer: (r.answer_key as string | null) ?? null,
        flagged: !!r.flagged,
        isRepeat: !!r.is_repeat,
        points: (r.points as number | null) ?? 0,
        isCorrect: !!r.is_correct,
        correctKey: (k.correct_key as string | null) ?? null,
        tkpScores: (k.tkp_scores as Record<string, number> | null) ?? null,
        explanation: k.explanation as string,
      } as ReviewItem;
    })
    .filter((x): x is ReviewItem => x !== null);

  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Review soal</h1>
        <div className="flex gap-2">
          <Button asChild variant="outline" size="sm">
            <Link href={`/hasil/${attempt.id}`}>Lihat nilai</Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link href="/">Beranda</Link>
          </Button>
        </div>
      </div>
      <ReviewList items={items} />
    </main>
  );
}
