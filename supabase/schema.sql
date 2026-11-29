-- Jalankan seluruh file ini di Supabase: SQL Editor > New query > Run.
-- Aman dijalankan ulang (memakai IF NOT EXISTS / DROP POLICY IF EXISTS).

create extension if not exists "pgcrypto";

-- ============ BANK SOAL ============
create table if not exists public.questions (
  id text primary key,
  subtest text not null check (subtest in ('TWK', 'TIU', 'TKP')),
  kategori text not null,
  body text not null,
  body_svg text,
  options jsonb not null,
  difficulty smallint not null default 2 check (difficulty between 1 and 3),
  official_format boolean not null default true,
  created_at timestamptz not null default now()
);
create index if not exists questions_subtest_idx on public.questions (subtest);

-- Kunci jawaban + pembahasan dipisah supaya TIDAK bisa dibaca dari browser.
create table if not exists public.question_keys (
  question_id text primary key references public.questions (id) on delete cascade,
  correct_key text,         -- TWK/TIU: 'A'..'E'
  tkp_scores jsonb,         -- TKP: {"A":5,"B":4,...}
  explanation text not null,
  check ((correct_key is not null) <> (tkp_scores is not null))
);

-- ============ SESI UJIAN ============
create table if not exists public.attempts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  started_at timestamptz not null default now(),
  deadline_at timestamptz not null,
  finished_at timestamptz,
  status text not null default 'in_progress' check (status in ('in_progress', 'finished')),
  score_twk int,
  score_tiu int,
  score_tkp int,
  score_total int,
  passed boolean,
  repeat_count int not null default 0
);
create index if not exists attempts_user_idx on public.attempts (user_id, started_at desc);

create table if not exists public.attempt_questions (
  attempt_id uuid not null references public.attempts (id) on delete cascade,
  position int not null,
  question_id text not null references public.questions (id),
  subtest text not null,
  answer_key text,
  flagged boolean not null default false,
  is_repeat boolean not null default false,
  points int,
  is_correct boolean,
  primary key (attempt_id, position)
);

-- Riwayat per soal per pengguna: dasar aturan "soal salah diulang, soal benar tidak".
create table if not exists public.user_question_stats (
  user_id uuid not null references auth.users (id) on delete cascade,
  question_id text not null references public.questions (id) on delete cascade,
  times_seen int not null default 0,
  last_result text check (last_result in ('correct', 'wrong')),
  last_points int,
  last_seen_at timestamptz not null default now(),
  primary key (user_id, question_id)
);

-- ============ KEAMANAN (RLS) ============
alter table public.questions enable row level security;
alter table public.question_keys enable row level security;
alter table public.attempts enable row level security;
alter table public.attempt_questions enable row level security;
alter table public.user_question_stats enable row level security;

-- question_keys: sengaja TANPA policy => hanya service role (server) yang bisa baca.
revoke all on public.question_keys from anon, authenticated;

drop policy if exists "questions_read" on public.questions;
create policy "questions_read" on public.questions
  for select to authenticated using (true);

drop policy if exists "attempts_read_own" on public.attempts;
create policy "attempts_read_own" on public.attempts
  for select to authenticated using (user_id = auth.uid());

drop policy if exists "attempt_questions_read_own" on public.attempt_questions;
create policy "attempt_questions_read_own" on public.attempt_questions
  for select to authenticated using (
    exists (select 1 from public.attempts a where a.id = attempt_id and a.user_id = auth.uid())
  );

drop policy if exists "stats_read_own" on public.user_question_stats;
create policy "stats_read_own" on public.user_question_stats
  for select to authenticated using (user_id = auth.uid());

-- Semua penulisan (mulai ujian, simpan jawaban, nilai) dilakukan di server
-- dengan service role, jadi tidak ada policy insert/update untuk pengguna.
