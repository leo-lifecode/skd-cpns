import { redirect } from 'next/navigation';
import { LogOut } from 'lucide-react';
import { logout } from '@/app/auth-actions';
import { HistoryCard } from '@/components/history-card';
import { Leaderboard, type BoardRow, type MyRank } from '@/components/leaderboard';
import { StartButton } from '@/components/start-button';
import { SubmitButton } from '@/components/submit-button';
import { PASSING, QUOTA, DURATION_MIN, TOTAL_QUESTIONS } from '@/lib/exam';
import { createClient } from '@/lib/supabase/server';

export const dynamic = 'force-dynamic';

export default async function HomePage() {
  const supabase = createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect('/login');

  const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Jakarta' }).format(new Date()); // YYYY-MM-DD (WIB)
  const dayLabel = new Intl.DateTimeFormat('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Jakarta' }).format(new Date());

  const [attemptsRes, boardRes, mineRes] = await Promise.all([
    supabase.from('attempts').select('*').order('started_at', { ascending: false }).limit(30),
    supabase.rpc('daily_leaderboard', { p_day: today, p_limit: 10 }),
    supabase.rpc('my_daily_rank', { p_day: today }),
  ]);

  const list = attemptsRes.data ?? [];
  const board = (boardRes.data ?? []) as BoardRow[];
  const myRank = ((mineRes.data ?? [])[0] ?? null) as MyRank;
  const boardUnavailable = !!boardRes.error;

  const hasActive = list.some((a) => a.status === 'in_progress' && new Date(a.deadline_at).getTime() > Date.now());
  const name = (user.user_metadata?.name as string | undefined) || user.email;

  const parts = [
    { label: 'TWK', count: QUOTA.TWK, min: PASSING.TWK },
    { label: 'TIU', count: QUOTA.TIU, min: PASSING.TIU },
    { label: 'TKP', count: QUOTA.TKP, min: PASSING.TKP },
  ];

  return (
    <div className="min-h-screen">
      <header className="border-b bg-card">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
          <span className="text-lg font-bold text-primary">Latihan SKD</span>
          <div className="flex min-w-0 items-center gap-3 text-sm">
            <span className="hidden truncate text-muted-foreground sm:inline">{name}</span>
            <form action={logout}>
              <SubmitButton variant="outline" size="sm" pendingText="Keluar...">
                <LogOut className="h-4 w-4" aria-hidden />
                Keluar
              </SubmitButton>
            </form>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8">
        <section className="rounded-lg border bg-card p-5 shadow-sm sm:p-8">
          <h1 className="text-2xl font-bold sm:text-3xl">Siap mengerjakan try out SKD?</h1>
          <p className="mt-2 max-w-xl text-muted-foreground">
            {TOTAL_QUESTIONS} soal dalam {DURATION_MIN} menit, disusun mengikuti SKD CPNS 2026. Soal yang pernah salah akan muncul lagi
            di try out berikutnya.
          </p>
          <dl className="mt-5 grid gap-3 sm:grid-cols-3">
            {parts.map((p) => (
              <div key={p.label} className="rounded-md border bg-secondary/50 px-4 py-3">
                <dt className="text-sm text-muted-foreground">
                  {p.label}, {p.count} soal
                </dt>
                <dd className="text-lg font-semibold">Nilai minimal {p.min}</dd>
              </div>
            ))}
          </dl>
          <div className="mt-6">
            <StartButton resume={hasActive} />
          </div>
        </section>

        <div className="mt-10 grid gap-8 lg:grid-cols-[1fr_360px] lg:items-start">
          <section aria-labelledby="riwayat" className="order-2 lg:order-1">
            <h2 id="riwayat" className="text-xl font-bold">
              Riwayat try out
            </h2>
            {list.length === 0 ? (
              <p className="mt-3 rounded-lg border border-dashed bg-card p-6 text-muted-foreground">
                Belum ada riwayat. Tekan Ayo mulai try out untuk mengerjakan yang pertama.
              </p>
            ) : (
              <div className="mt-4 grid gap-3">
                {list.map((a) => (
                  <HistoryCard key={a.id} attempt={a} />
                ))}
              </div>
            )}
          </section>

          <div className="order-1 lg:sticky lg:top-6 lg:order-2">
            <Leaderboard rows={board} me={user.id} myRank={myRank} dayLabel={dayLabel} unavailable={boardUnavailable} />
          </div>
        </div>

        <p className="mt-10 text-xs text-muted-foreground">
          Simulasi buatan sendiri, bukan soal resmi dan tidak berafiliasi dengan BKN. Batas nilai mengacu KepmenPANRB 674/2026 untuk formasi
          umum.
        </p>
      </main>
    </div>
  );
}
