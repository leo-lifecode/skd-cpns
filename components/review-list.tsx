'use client';

import { useMemo, useState } from 'react';
import { Markdown } from '@/components/markdown';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { SUBTESTS } from '@/lib/exam';
import type { ReviewItem, Subtest } from '@/lib/types';
import { cn } from '@/lib/utils';

type StatusFilter = 'semua' | 'salah' | 'ragu';

function statusOf(it: ReviewItem): { label: string; variant: 'success' | 'danger' | 'warning' } {
  if (it.subtest === 'TKP') {
    if (!it.userAnswer) return { label: 'Tidak dijawab', variant: 'danger' };
    return { label: `Skor ${it.points} dari 5`, variant: it.isCorrect ? 'success' : 'warning' };
  }
  if (!it.userAnswer) return { label: 'Tidak dijawab', variant: 'danger' };
  return it.isCorrect ? { label: 'Benar', variant: 'success' } : { label: 'Salah', variant: 'danger' };
}

export function ReviewList({ items }: { items: ReviewItem[] }) {
  const [status, setStatus] = useState<StatusFilter>('semua');
  const [subtest, setSubtest] = useState<Subtest | 'semua'>('semua');

  const shown = useMemo(
    () =>
      items.filter((it) => {
        if (subtest !== 'semua' && it.subtest !== subtest) return false;
        if (status === 'salah') return !it.isCorrect;
        if (status === 'ragu') return it.flagged;
        return true;
      }),
    [items, status, subtest],
  );

  const chip = (active: boolean) =>
    cn(
      'h-9 rounded-md border px-3 text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
      active ? 'border-primary bg-primary text-primary-foreground' : 'border-input bg-card hover:bg-accent',
    );

  return (
    <div className="mt-5">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Filter status">
        <button type="button" className={chip(status === 'semua')} onClick={() => setStatus('semua')}>Semua</button>
        <button type="button" className={chip(status === 'salah')} onClick={() => setStatus('salah')}>Perlu diperbaiki</button>
        <button type="button" className={chip(status === 'ragu')} onClick={() => setStatus('ragu')}>Ragu-ragu</button>
      </div>
      <div className="mt-2 flex flex-wrap gap-2" role="group" aria-label="Filter subtes">
        <button type="button" className={chip(subtest === 'semua')} onClick={() => setSubtest('semua')}>Semua subtes</button>
        {SUBTESTS.map((s) => (
          <button key={s} type="button" className={chip(subtest === s)} onClick={() => setSubtest(s)}>{s}</button>
        ))}
      </div>

      <p className="mt-4 text-sm text-muted-foreground">Menampilkan {shown.length} dari {items.length} soal.</p>

      <div className="mt-3 grid gap-4">
        {shown.length === 0 && (
          <p className="rounded-lg border border-dashed bg-card p-6 text-muted-foreground">Tidak ada soal untuk filter ini.</p>
        )}
        {shown.map((it) => {
          const st = statusOf(it);
          const bestKey = it.tkpScores
            ? Object.entries(it.tkpScores).sort((a, b) => b[1] - a[1])[0]?.[0]
            : null;
          return (
            <article key={it.position} className="rounded-lg border bg-card p-4 shadow-sm sm:p-6" aria-label={`Soal ${it.position}`}>
              <div className="mb-3 flex flex-wrap items-center gap-2">
                <h2 className="mr-auto text-base font-semibold">Soal nomor {it.position}</h2>
                <Badge variant="secondary">{it.subtest}</Badge>
                <span className="text-sm text-muted-foreground">{it.kategori}</span>
                <Badge variant={st.variant}>{st.label}</Badge>
                {it.isRepeat && <Badge variant="outline">Soal ulang</Badge>}
                {it.flagged && <Badge variant="warning">Ragu-ragu</Badge>}
              </div>

              <Markdown className="text-[17px]">{it.body}</Markdown>
              {it.bodySvg && <div className="my-4 flex max-w-full justify-center overflow-x-auto" dangerouslySetInnerHTML={{ __html: it.bodySvg }} />}

              <ul className="mt-4 grid gap-2">
                {it.options.map((o) => {
                  const picked = it.userAnswer === o.key;
                  const isCorrect = it.correctKey === o.key;
                  const tkpScore = it.tkpScores?.[o.key];
                  const tone = it.tkpScores
                    ? o.key === bestKey
                      ? 'border-success bg-success/10'
                      : picked
                        ? 'border-warning bg-warning/15'
                        : 'border-border'
                    : isCorrect
                      ? 'border-success bg-success/10'
                      : picked
                        ? 'border-danger bg-danger/10'
                        : 'border-border';
                  return (
                    <li key={o.key} className={cn('flex items-start gap-3 rounded-md border p-3', tone)}>
                      <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-input bg-card text-sm font-semibold">
                        {o.key}
                      </span>
                      <div className="min-w-0 flex-1 text-[16px] leading-snug">
                        {o.svg ? (
                          <span className="block max-w-full" dangerouslySetInnerHTML={{ __html: o.svg }} />
                        ) : (
                          <span className="whitespace-pre-line">{o.text}</span>
                        )}
                        <div className="mt-1 flex flex-wrap gap-1.5">
                          {picked && <Badge variant="outline">Jawabanmu</Badge>}
                          {isCorrect && <Badge variant="success">Jawaban benar</Badge>}
                          {tkpScore !== undefined && <Badge variant={o.key === bestKey ? 'success' : 'secondary'}>Skor {tkpScore}</Badge>}
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>

              <div className="mt-5 rounded-md border bg-secondary/40 p-4">
                <p className="mb-2 text-sm font-semibold">Pembahasan</p>
                <Markdown>{it.explanation}</Markdown>
              </div>
            </article>
          );
        })}
      </div>

      <div className="mt-8 flex justify-center">
        <Button variant="outline" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>Kembali ke atas</Button>
      </div>
    </div>
  );
}
