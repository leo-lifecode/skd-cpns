export type Subtest = 'TWK' | 'TIU' | 'TKP';

export type Option = { key: string; text: string; svg?: string | null };

export type ExamQuestion = {
  position: number;
  id: string;
  subtest: Subtest;
  kategori: string;
  body: string;
  body_svg: string | null;
  options: Option[];
};

export type SavedAnswer = { answer: string | null; flagged: boolean };

export type ReviewItem = {
  position: number;
  subtest: Subtest;
  kategori: string;
  body: string;
  bodySvg: string | null;
  options: Option[];
  userAnswer: string | null;
  flagged: boolean;
  isRepeat: boolean;
  points: number;
  isCorrect: boolean;
  correctKey: string | null;
  tkpScores: Record<string, number> | null;
  explanation: string;
};
