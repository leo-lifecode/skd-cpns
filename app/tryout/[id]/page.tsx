import { notFound, redirect } from 'next/navigation';
import { ExamClient } from '@/components/exam-client';
import { finalizeAttempt } from '@/lib/finalize';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';
import type { ExamQuestion, SavedAnswer, Subtest } from '@/lib/types';

export const dynamic = 'force-dynamic';

export default async function TryoutPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect('/login');

  const { data: attempt } = await supabase.from('attempts').select('*').eq('id', params.id).maybeSingle();
  if (!attempt) notFound();

  if (attempt.status === 'finished') redirect(`/hasil/${attempt.id}`);
  if (new Date(attempt.deadline_at).getTime() <= Date.now()) {
    await finalizeAttempt(createAdminClient(), attempt.id);
    redirect(`/hasil/${attempt.id}`);
  }

  const { data: rows } = await supabase
    .from('attempt_questions')
    .select('position, question_id, subtest, answer_key, flagged')
    .eq('attempt_id', attempt.id)
    .order('position');
  const aq = rows ?? [];

  const { data: qs } = await supabase
    .from('questions')
    .select('id, subtest, kategori, body, body_svg, options')
    .in(
      'id',
      aq.map((r) => r.question_id),
    );
  const byId = new Map((qs ?? []).map((q) => [q.id as string, q]));

  const questions: ExamQuestion[] = aq
    .map((r) => {
      const q = byId.get(r.question_id);
      if (!q) return null;
      return {
        position: r.position as number,
        id: q.id as string,
        subtest: q.subtest as Subtest,
        kategori: q.kategori as string,
        body: q.body as string,
        body_svg: (q.body_svg as string | null) ?? null,
        options: q.options,
      } as ExamQuestion;
    })
    .filter((q): q is ExamQuestion => q !== null);

  const initial: Record<number, SavedAnswer> = {};
  for (const r of aq) initial[r.position as number] = { answer: r.answer_key ?? null, flagged: !!r.flagged };

  const userName = (user.user_metadata?.name as string | undefined) || user.email || 'Peserta';

  return (
    <ExamClient
      attemptId={attempt.id}
      deadlineAt={attempt.deadline_at}
      serverNow={new Date().toISOString()}
      userName={userName}
      questions={questions}
      initial={initial}
    />
  );
}
