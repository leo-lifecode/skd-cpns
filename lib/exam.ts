import type { Subtest } from './types';

export const SUBTESTS: Subtest[] = ['TWK', 'TIU', 'TKP'];

// Susunan SKD CPNS: 30 TWK + 35 TIU + 45 TKP = 110 soal dalam 100 menit.
export const QUOTA: Record<Subtest, number> = { TWK: 30, TIU: 35, TKP: 45 };
export const TOTAL_QUESTIONS = 110;
export const DURATION_MIN = 100;

// Nilai ambang batas formasi umum (KepmenPANRB 674/2026).
export const PASSING: Record<Subtest, number> = { TWK: 65, TIU: 80, TKP: 166 };
export const MAX_SCORE: Record<Subtest, number> = { TWK: 150, TIU: 175, TKP: 225 };

// Aturan pengulangan soal.
export const REPEAT_RATIO = 0.5; // maksimal 50% soal per subtes berasal dari soal yang pernah salah
export const TKP_REPEAT_BELOW = 4; // skor TKP di bawah 4 dianggap perlu diulang

export const SUBTEST_LABEL: Record<Subtest, string> = {
  TWK: 'Tes Wawasan Kebangsaan',
  TIU: 'Tes Intelegensi Umum',
  TKP: 'Tes Karakteristik Pribadi',
};

export type AnswerKey = {
  correct_key: string | null;
  tkp_scores: Record<string, number> | null;
} | undefined;

export function scoreAnswer(subtest: Subtest, answer: string | null, key: AnswerKey): number {
  if (!answer || !key) return 0;
  if (subtest === 'TKP') return key.tkp_scores?.[answer] ?? 0;
  return key.correct_key === answer ? 5 : 0;
}
