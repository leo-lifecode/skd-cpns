import { Trophy } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

export type BoardRow = { peringkat: number; user_id: string; nama: string; skor: number; selesai_pada: string };
export type MyRank = { peringkat: number; skor: number; peserta: number } | null;

const MEDAL = [
  'bg-warning text-warning-foreground', // 1
  'bg-secondary text-secondary-foreground ring-1 ring-input', // 2
  'bg-accent text-accent-foreground ring-1 ring-primary/30', // 3
];

export function Leaderboard({
  rows,
  me,
  myRank,
  dayLabel,
  unavailable,
}: {
  rows: BoardRow[];
  me: string;
  myRank: MyRank;
  dayLabel: string;
  unavailable?: boolean;
}) {
  const inTop = rows.some((r) => r.user_id === me);
  return (
    <section aria-labelledby="peringkat" className="rounded-lg border bg-card p-4 shadow-sm sm:p-5">
      <div className="flex items-center gap-2">
        <Trophy className="h-5 w-5 text-primary" aria-hidden />
        <h2 id="peringkat" className="text-lg font-bold">
          Peringkat hari ini
        </h2>
      </div>
      <p className="mt-1 text-xs text-muted-foreground">{dayLabel}, WIB</p>

      {unavailable ? (
        <p className="mt-4 rounded-md border border-dashed p-4 text-sm text-muted-foreground">
          Peringkat belum aktif. Jalankan ulang <code className="rounded bg-secondary px-1">supabase/schema.sql</code> di Supabase SQL Editor.
        </p>
      ) : rows.length === 0 ? (
        <p className="mt-4 rounded-md border border-dashed p-4 text-sm text-muted-foreground">
          Belum ada yang menyelesaikan try out lengkap 110 soal hari ini. Jadilah yang pertama di papan ini.
        </p>
      ) : (
        <ol className="mt-3 divide-y">
          {rows.map((r) => {
            const mine = r.user_id === me;
            return (
              <li key={r.user_id} className={cn('flex items-center gap-3 py-2.5', mine && '-mx-2 rounded-md bg-accent px-2')}>
                <span
                  className={cn(
                    'flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-bold tabular-nums',
                    r.peringkat <= 3 ? MEDAL[r.peringkat - 1] : 'bg-secondary text-muted-foreground',
                  )}
                  aria-label={`Peringkat ${r.peringkat}`}
                >
                  {r.peringkat}
                </span>
                <span className="min-w-0 flex-1 truncate font-semibold">
                  {r.nama}
                  {mine && (
                    <Badge variant="default" className="ml-2 align-middle">
                      Kamu
                    </Badge>
                  )}
                </span>
                <span className="text-lg font-bold tabular-nums">{r.skor}</span>
              </li>
            );
          })}
        </ol>
      )}

      {!unavailable && !inTop && myRank && (
        <p className="mt-3 rounded-md bg-accent px-3 py-2 text-sm">
          Peringkatmu hari ini <span className="font-bold">#{myRank.peringkat}</span> dari {myRank.peserta} peserta, dengan skor{' '}
          <span className="font-bold tabular-nums">{myRank.skor}</span>.
        </p>
      )}
      {!unavailable && !inTop && !myRank && rows.length > 0 && (
        <p className="mt-3 text-sm text-muted-foreground">Kamu belum punya try out lengkap hari ini.</p>
      )}

      <p className="mt-3 text-xs text-muted-foreground">
        Dihitung dari skor tertinggi try out lengkap 110 soal yang selesai hari ini. Imbang dipecah oleh waktu selesai tercepat. Nama yang kamu isi saat daftar tampil
        untuk sesama peserta.
      </p>
    </section>
  );
}
