import { NextResponse } from 'next/server';
import { finalizeAttempt } from '@/lib/finalize';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';

export const dynamic = 'force-dynamic';

const FINISH_GRACE_MS = 30_000;

type Incoming = { position: number; answer: string | null; flagged: boolean };

/** Akhiri ujian dan hitung nilai di server. Klien boleh mengirim ulang semua jawaban sebagai cadangan. */
export async function POST(req: Request, { params }: { params: { id: string } }) {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: 'Belum masuk.' }, { status: 401 });

  const admin = createAdminClient();
  const { data: attempt } = await admin
    .from('attempts')
    .select('id, user_id, status, deadline_at')
    .eq('id', params.id)
    .maybeSingle();
  if (!attempt || attempt.user_id !== user.id) return NextResponse.json({ error: 'Sesi tidak ditemukan.' }, { status: 404 });
  if (attempt.status === 'finished') return NextResponse.json({ ok: true });

  const body = await req.json().catch(() => null);
  const withinGrace = Date.now() <= new Date(attempt.deadline_at).getTime() + FINISH_GRACE_MS;
  if (withinGrace && Array.isArray(body?.answers)) {
    const items = (body.answers as Incoming[]).filter(
      (x) =>
        Number.isInteger(x?.position) &&
        x.position >= 1 &&
        (x.answer === null || /^[A-E]$/.test(String(x.answer))) &&
        typeof x.flagged === 'boolean' &&
        (x.answer !== null || x.flagged),
    );
    await Promise.all(
      items.map((x) =>
        admin
          .from('attempt_questions')
          .update({ answer_key: x.answer, flagged: x.flagged })
          .eq('attempt_id', params.id)
          .eq('position', x.position),
      ),
    );
  }

  try {
    await finalizeAttempt(admin, params.id);
  } catch {
    return NextResponse.json({ error: 'Gagal menghitung nilai.' }, { status: 500 });
  }
  return NextResponse.json({ ok: true });
}
