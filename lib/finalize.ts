import type { SupabaseClient } from '@supabase/supabase-js';
import { PASSING, TKP_REPEAT_BELOW, scoreAnswer } from './exam';
import type { Subtest } from './types';

/** Menilai satu sesi di server. Aman dipanggil berulang (idempoten). */
export async function finalizeAttempt(admin: SupabaseClient, attemptId: string) {
  const { data: attempt, error: aerr } = await admin.from('attempts').select('*').eq('id', attemptId).single();
  if (aerr || !attempt) throw new Error('Sesi ujian tidak ditemukan.');
  if (attempt.status === 'finished') return attempt;

  const { data: rows, error: rerr } = await admin.from('attempt_questions').select('*').eq('attempt_id', attemptId);
  if (rerr || !rows) throw new Error('Gagal membaca jawaban.');

  const ids = rows.map((r) => r.question_id as string);
  const { data: keys, error: kerr } = await admin.from('question_keys').select('*').in('question_id', ids);
  if (kerr || !keys) throw new Error('Gagal membaca kunci jawaban.');
  const keyMap = new Map(keys.map((k) => [k.question_id as string, k]));

  const totals: Record<Subtest, number> = { TWK: 0, TIU: 0, TKP: 0 };
  const scored = rows.map((r) => {
    const st = r.subtest as Subtest;
    const points = scoreAnswer(st, r.answer_key, keyMap.get(r.question_id));
    // TWK/TIU benar = 5 poin. TKP dianggap "tercapai" bila skor >= 4.
    const isCorrect = st === 'TKP' ? points >= TKP_REPEAT_BELOW : points === 5;
    totals[st] += points;
    return { ...r, points, is_correct: isCorrect };
  });

  for (let i = 0; i < scored.length; i += 100) {
    const chunk = scored.slice(i, i + 100).map((r) => ({
      attempt_id: r.attempt_id,
      position: r.position,
      question_id: r.question_id,
      subtest: r.subtest,
      answer_key: r.answer_key,
      flagged: r.flagged,
      is_repeat: r.is_repeat,
      points: r.points,
      is_correct: r.is_correct,
    }));
    const { error } = await admin.from('attempt_questions').upsert(chunk, { onConflict: 'attempt_id,position' });
    if (error) throw new Error('Gagal menyimpan nilai per soal.');
  }

  const total = totals.TWK + totals.TIU + totals.TKP;
  const passed = totals.TWK >= PASSING.TWK && totals.TIU >= PASSING.TIU && totals.TKP >= PASSING.TKP;
  const nowIso = new Date().toISOString();

  const { data: updated } = await admin
    .from('attempts')
    .update({
      status: 'finished',
      finished_at: nowIso,
      score_twk: totals.TWK,
      score_tiu: totals.TIU,
      score_tkp: totals.TKP,
      score_total: total,
      passed,
    })
    .eq('id', attemptId)
    .eq('status', 'in_progress')
    .select()
    .maybeSingle();

  if (!updated) {
    // Proses lain sudah menyelesaikannya lebih dulu.
    const { data: again } = await admin.from('attempts').select('*').eq('id', attemptId).single();
    return again;
  }

  // Perbarui riwayat per soal (dasar pemilihan soal try out berikutnya).
  const { data: existing } = await admin
    .from('user_question_stats')
    .select('question_id, times_seen')
    .eq('user_id', attempt.user_id)
    .in('question_id', ids);
  const seen = new Map((existing ?? []).map((s) => [s.question_id as string, s.times_seen as number]));
  const statRows = scored.map((r) => ({
    user_id: attempt.user_id,
    question_id: r.question_id,
    times_seen: (seen.get(r.question_id) ?? 0) + 1,
    last_result: r.is_correct ? 'correct' : 'wrong',
    last_points: r.points,
    last_seen_at: nowIso,
  }));
  await admin.from('user_question_stats').upsert(statRows, { onConflict: 'user_id,question_id' });

  return updated;
}
