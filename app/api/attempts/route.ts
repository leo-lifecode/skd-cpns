import { NextResponse } from 'next/server';
import { DURATION_MIN } from '@/lib/exam';
import { finalizeAttempt } from '@/lib/finalize';
import { selectQuestions } from '@/lib/select';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';

export const dynamic = 'force-dynamic';

/** Mulai sesi baru, atau lanjutkan sesi yang masih berjalan. */
export async function POST() {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: 'Belum masuk.' }, { status: 401 });

  const admin = createAdminClient();

  const { data: open } = await admin
    .from('attempts')
    .select('id, deadline_at')
    .eq('user_id', user.id)
    .eq('status', 'in_progress')
    .order('started_at', { ascending: false });

  for (const a of open ?? []) {
    if (new Date(a.deadline_at).getTime() > Date.now()) {
      return NextResponse.json({ id: a.id, resumed: true });
    }
    await finalizeAttempt(admin, a.id); // sesi lama yang waktunya habis dinilai dulu
  }

  const picked = await selectQuestions(admin, user.id);
  if (picked.length === 0) {
    return NextResponse.json({ error: 'Bank soal masih kosong. Jalankan npm run seed terlebih dahulu.' }, { status: 400 });
  }

  const now = Date.now();
  const { data: attempt, error } = await admin
    .from('attempts')
    .insert({
      user_id: user.id,
      started_at: new Date(now).toISOString(),
      deadline_at: new Date(now + DURATION_MIN * 60_000).toISOString(),
      repeat_count: picked.filter((p) => p.is_repeat).length,
      total_questions: picked.length,
    })
    .select('id')
    .single();
  if (error || !attempt) return NextResponse.json({ error: 'Gagal membuat sesi ujian.' }, { status: 500 });

  const rows = picked.map((p, i) => ({
    attempt_id: attempt.id,
    position: i + 1,
    question_id: p.id,
    subtest: p.subtest,
    is_repeat: p.is_repeat,
  }));
  const { error: e2 } = await admin.from('attempt_questions').insert(rows);
  if (e2) {
    await admin.from('attempts').delete().eq('id', attempt.id);
    return NextResponse.json({ error: 'Gagal menyiapkan soal.' }, { status: 500 });
  }

  return NextResponse.json({ id: attempt.id });
}
