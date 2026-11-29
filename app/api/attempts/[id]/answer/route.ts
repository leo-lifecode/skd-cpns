import { NextResponse } from 'next/server';
import { createAdminClient } from '@/lib/supabase/admin';
import { createClient } from '@/lib/supabase/server';

export const dynamic = 'force-dynamic';

const GRACE_MS = 5_000;

/** Simpan satu jawaban dan/atau tanda ragu-ragu. */
export async function POST(req: Request, { params }: { params: { id: string } }) {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: 'Belum masuk.' }, { status: 401 });

  const body = await req.json().catch(() => null);
  const position = Number(body?.position);
  if (!body || !Number.isInteger(position) || position < 1) {
    return NextResponse.json({ error: 'Data tidak valid.' }, { status: 400 });
  }

  const patch: Record<string, unknown> = {};
  if ('answer' in body) {
    const a = body.answer;
    if (a !== null && !/^[A-E]$/.test(String(a))) return NextResponse.json({ error: 'Jawaban tidak valid.' }, { status: 400 });
    patch.answer_key = a;
  }
  if (typeof body.flagged === 'boolean') patch.flagged = body.flagged;
  if (Object.keys(patch).length === 0) return NextResponse.json({ error: 'Tidak ada perubahan.' }, { status: 400 });

  const admin = createAdminClient();
  const { data: attempt } = await admin
    .from('attempts')
    .select('id, user_id, status, deadline_at')
    .eq('id', params.id)
    .maybeSingle();
  if (!attempt || attempt.user_id !== user.id) return NextResponse.json({ error: 'Sesi tidak ditemukan.' }, { status: 404 });
  if (attempt.status !== 'in_progress' || Date.now() > new Date(attempt.deadline_at).getTime() + GRACE_MS) {
    return NextResponse.json({ error: 'Waktu ujian sudah habis.' }, { status: 409 });
  }

  const { error } = await admin.from('attempt_questions').update(patch).eq('attempt_id', params.id).eq('position', position);
  if (error) return NextResponse.json({ error: 'Gagal menyimpan.' }, { status: 500 });
  return NextResponse.json({ ok: true });
}
