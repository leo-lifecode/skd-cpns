'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ChevronLeft, ChevronRight, Clock3, Flag, ListChecks, SkipForward } from 'lucide-react';
import { Markdown } from '@/components/markdown';
import { BlockingOverlay } from '@/components/page-loading';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { SUBTESTS, SUBTEST_LABEL } from '@/lib/exam';
import type { ExamQuestion, SavedAnswer } from '@/lib/types';
import { cn } from '@/lib/utils';

type Props = {
  attemptId: string;
  deadlineAt: string;
  serverNow: string;
  userName: string;
  questions: ExamQuestion[];
  initial: Record<number, SavedAnswer>;
};

function formatClock(ms: number) {
  const total = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  return [h, m, s].map((n) => String(n).padStart(2, '0')).join(':');
}

export function ExamClient({ attemptId, deadlineAt, serverNow, userName, questions, initial }: Props) {
  const router = useRouter();
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string | null>>(() => {
    const o: Record<number, string | null> = {};
    for (const q of questions) o[q.position] = initial[q.position]?.answer ?? null;
    return o;
  });
  const [flags, setFlags] = useState<Record<number, boolean>>(() => {
    const o: Record<number, boolean> = {};
    for (const q of questions) o[q.position] = initial[q.position]?.flagged ?? false;
    return o;
  });
  const [remaining, setRemaining] = useState<number | null>(null);
  const [navOpen, setNavOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [finishing, setFinishing] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const finishedRef = useRef(false);
  const answersRef = useRef(answers);
  const flagsRef = useRef(flags);
  answersRef.current = answers;
  flagsRef.current = flags;

  // Kirim semua jawaban lokal sebagai cadangan, lalu minta server menilai.
  const finish = useCallback(async () => {
    if (finishedRef.current) return;
    finishedRef.current = true;
    setFinishing(true);
    try {
      const payload = Object.keys(answersRef.current).map((k) => ({
        position: Number(k),
        answer: answersRef.current[Number(k)] ?? null,
        flagged: flagsRef.current[Number(k)] ?? false,
      }));
      const res = await fetch(`/api/attempts/${attemptId}/finish`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answers: payload }),
      });
      if (!res.ok) throw new Error('finish');
      router.replace(`/hasil/${attemptId}`);
    } catch {
      finishedRef.current = false;
      setFinishing(false);
      setNotice('Gagal menyelesaikan ujian. Periksa koneksi lalu tekan Selesai lagi. Jawabanmu masih aman di layar ini.');
    }
  }, [attemptId, router]);

  const save = useCallback(
    async (position: number, patch: { answer?: string | null; flagged?: boolean }) => {
      try {
        const res = await fetch(`/api/attempts/${attemptId}/answer`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ position, ...patch }),
        });
        if (res.status === 409) {
          void finish();
          return;
        }
        if (!res.ok) throw new Error('save');
        setNotice(null);
      } catch {
        setNotice('Jawaban belum terkirim ke server. Periksa koneksi. Semua jawaban akan dikirim ulang saat kamu menekan Selesai.');
      }
    },
    [attemptId, finish],
  );

  // Timer berbasis waktu server (selisih jam perangkat dikoreksi).
  useEffect(() => {
    const offset = Date.parse(serverNow) - Date.now();
    const deadline = Date.parse(deadlineAt);
    const tick = () => setRemaining(Math.max(0, deadline - (Date.now() + offset)));
    tick();
    const t = setInterval(tick, 1000);
    return () => clearInterval(t);
  }, [serverNow, deadlineAt]);

  useEffect(() => {
    if (remaining === 0) void finish();
  }, [remaining, finish]);

  useEffect(() => {
    const handler = (e: BeforeUnloadEvent) => {
      if (finishedRef.current) return;
      e.preventDefault();
      e.returnValue = '';
    };
    window.addEventListener('beforeunload', handler);
    return () => window.removeEventListener('beforeunload', handler);
  }, []);

  const q = questions[index];
  if (!q) {
    return <p className="p-6">Soal tidak ditemukan. Kembali ke beranda dan mulai ulang try out.</p>;
  }

  const total = questions.length;
  const answered = questions.filter((x) => answers[x.position]).length;
  const flaggedCount = questions.filter((x) => flags[x.position]).length;
  const unanswered = total - answered;
  const lowTime = remaining !== null && remaining < 5 * 60 * 1000;

  const go = (i: number) => setIndex(Math.min(Math.max(i, 0), total - 1));

  const choose = (key: string) => {
    setAnswers((p) => ({ ...p, [q.position]: key }));
    void save(q.position, { answer: key });
  };

  const toggleFlag = () => {
    const next = !flags[q.position];
    setFlags((p) => ({ ...p, [q.position]: next }));
    void save(q.position, { flagged: next });
  };

  return (
    <div className="flex min-h-screen flex-col bg-secondary/60">
      <header className="sticky top-0 z-30 bg-primary text-primary-foreground shadow-sm">
        <div className="mx-auto flex max-w-7xl items-center gap-4 px-4 py-2">
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold">Simulasi SKD, {userName}</p>
            <p className="text-xs text-primary-foreground/85">
              Dijawab {answered}, belum {unanswered}, dari {total} soal
            </p>
          </div>
          <div className="flex items-center gap-2 rounded-md bg-white/15 px-3 py-1.5" role="timer">
            <Clock3 className="h-4 w-4" aria-hidden />
            <span className={cn('text-lg font-bold tabular-nums', lowTime && 'text-red-200')}>
              {remaining === null ? '--:--:--' : formatClock(remaining)}
            </span>
          </div>
        </div>
      </header>

      {notice && (
        <div role="alert" className="bg-warning px-4 py-2 text-center text-sm font-semibold text-warning-foreground">
          {notice}
        </div>
      )}

      <div className="mx-auto flex w-full max-w-7xl flex-1 flex-col gap-4 px-4 py-4 lg:flex-row lg:items-start">
        <div className="order-1 lg:hidden">
          <Button variant="outline" className="w-full" onClick={() => setNavOpen((v) => !v)} aria-expanded={navOpen}>
            <ListChecks className="h-4 w-4" aria-hidden />
            Daftar soal ({answered}/{total} terjawab)
          </Button>
        </div>

        <aside className={cn('order-2 lg:order-2 lg:block lg:w-80 lg:shrink-0', navOpen ? 'block' : 'hidden')} aria-label="Daftar soal">
          <div className="rounded-lg border bg-card p-4 shadow-sm lg:sticky lg:top-20">
            {SUBTESTS.map((st) => {
              const group = questions.filter((x) => x.subtest === st);
              if (group.length === 0) return null;
              return (
                <div key={st} className="mb-4">
                  <p className="mb-2 text-sm font-semibold">
                    {st}: {SUBTEST_LABEL[st]}
                  </p>
                  <div className="grid grid-cols-8 gap-1.5 sm:grid-cols-10 lg:grid-cols-5">
                    {group.map((x) => {
                      const idx = questions.indexOf(x);
                      const isAnswered = !!answers[x.position];
                      const isFlagged = flags[x.position];
                      return (
                        <button
                          key={x.position}
                          type="button"
                          onClick={() => {
                            go(idx);
                            setNavOpen(false);
                          }}
                          aria-label={`Soal ${x.position}${isAnswered ? ', sudah dijawab' : ', belum dijawab'}${isFlagged ? ', ragu-ragu' : ''}`}
                          aria-current={idx === index ? 'true' : undefined}
                          className={cn(
                            'flex h-9 items-center justify-center rounded-md text-sm font-semibold tabular-nums focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
                            isFlagged
                              ? 'bg-warning text-warning-foreground'
                              : isAnswered
                                ? 'bg-success text-success-foreground'
                                : 'bg-danger text-danger-foreground',
                            idx === index && 'ring-2 ring-primary ring-offset-2',
                          )}
                        >
                          {x.position}
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
            <ul className="mt-2 grid gap-1 border-t pt-3 text-xs text-muted-foreground">
              <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm bg-success" aria-hidden />Sudah dijawab</li>
              <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm bg-danger" aria-hidden />Belum dijawab</li>
              <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm bg-warning" aria-hidden />Ragu-ragu ({flaggedCount})</li>
            </ul>
            <Button variant="success" className="mt-4 w-full" onClick={() => setConfirmOpen(true)} disabled={finishing}>
              Selesai ujian
            </Button>
          </div>
        </aside>

        <section className="order-3 flex min-w-0 flex-1 flex-col gap-4 lg:order-1" aria-label="Soal">
          <article className="rounded-lg border bg-card p-4 shadow-sm sm:p-6">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b pb-3">
              <h1 className="text-base font-semibold">
                Soal nomor {q.position} dari {total}
              </h1>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Badge variant="secondary">{q.subtest}</Badge>
                <span>{q.kategori}</span>
              </div>
            </div>

            <Markdown className="text-[17px]">{q.body}</Markdown>
            {q.body_svg && (
              <div className="my-4 flex max-w-full justify-center overflow-x-auto" dangerouslySetInnerHTML={{ __html: q.body_svg }} />
            )}

            <div role="radiogroup" aria-label="Pilihan jawaban" className="mt-5 grid gap-2">
              {q.options.map((o) => {
                const selected = answers[q.position] === o.key;
                return (
                  <button
                    key={o.key}
                    type="button"
                    role="radio"
                    aria-checked={selected}
                    onClick={() => choose(o.key)}
                    className={cn(
                      'flex w-full items-start gap-3 rounded-md border p-3 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
                      selected ? 'border-primary bg-accent' : 'border-border bg-card hover:bg-secondary',
                    )}
                  >
                    <span
                      className={cn(
                        'mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border text-sm font-semibold',
                        selected ? 'border-primary bg-primary text-primary-foreground' : 'border-input',
                      )}
                    >
                      {o.key}
                    </span>
                    <span className="min-w-0 flex-1 pt-0.5 text-[16px] leading-snug">
                      {o.svg ? (
                        <span className="block max-w-full" dangerouslySetInnerHTML={{ __html: o.svg }} />
                      ) : (
                        <span className="whitespace-pre-line">{o.text}</span>
                      )}
                    </span>
                  </button>
                );
              })}
            </div>
          </article>

          <div className="sticky bottom-0 -mx-4 border-t bg-card/95 px-4 py-3 backdrop-blur sm:static sm:mx-0 sm:rounded-lg sm:border sm:p-3 sm:shadow-sm">
            <div className="flex flex-wrap items-center gap-2">
              <Button variant="outline" onClick={() => go(index - 1)} disabled={index === 0}>
                <ChevronLeft className="h-4 w-4" aria-hidden />
                Sebelumnya
              </Button>
              <Button variant={flags[q.position] ? 'warning' : 'outline'} onClick={toggleFlag} aria-pressed={!!flags[q.position]}>
                <Flag className="h-4 w-4" aria-hidden />
                Ragu-ragu
              </Button>
              <Button variant="outline" onClick={() => go(index + 1)} disabled={index === total - 1}>
                <SkipForward className="h-4 w-4" aria-hidden />
                Lewatkan
              </Button>
              <Button className="ml-auto" onClick={() => go(index + 1)} disabled={index === total - 1}>
                Simpan dan lanjutkan
                <ChevronRight className="h-4 w-4" aria-hidden />
              </Button>
              <Button variant="success" className="lg:hidden" onClick={() => setConfirmOpen(true)} disabled={finishing}>
                Selesai
              </Button>
            </div>
          </div>
        </section>
      </div>

      {finishing && <BlockingOverlay label="Menghitung nilaimu..." hint="Jangan tutup halaman ini. Hasil akan terbuka otomatis." />}

      {confirmOpen && (
        <div
          className="fixed inset-0 z-50 flex items-end justify-center bg-black/50 p-4 sm:items-center"
          role="dialog"
          aria-modal="true"
          aria-labelledby="konfirmasi-judul"
        >
          <div className="w-full max-w-md rounded-lg bg-card p-6 shadow-lg">
            <h2 id="konfirmasi-judul" className="text-lg font-semibold">
              Akhiri ujian sekarang?
            </h2>
            <p className="mt-2 text-sm text-muted-foreground">
              {unanswered > 0 ? `Masih ada ${unanswered} soal belum dijawab.` : 'Semua soal sudah dijawab.'}
              {flaggedCount > 0 ? ` ${flaggedCount} soal ditandai ragu-ragu.` : ''} Setelah selesai, jawaban tidak bisa diubah.
            </p>
            <div className="mt-5 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
              <Button variant="outline" onClick={() => setConfirmOpen(false)} disabled={finishing} autoFocus>
                Tidak, kembali mengerjakan
              </Button>
              <Button onClick={() => void finish()} disabled={finishing}>
                {finishing ? 'Menghitung nilai...' : 'Ya, saya sudah selesai'}
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
