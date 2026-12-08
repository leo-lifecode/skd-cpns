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

-- =====================================================================
-- TAHAP 3: PERINGKAT HARIAN
-- Aman dijalankan ulang. Jalankan seluruh berkas ini lagi bila kamu sudah pernah memasangnya.
-- =====================================================================

-- Jumlah soal pada sesi (hanya sesi lengkap 110 soal yang ikut peringkat).
alter table public.attempts add column if not exists total_questions int not null default 0;
update public.attempts a
   set total_questions = (select count(*) from public.attempt_questions q where q.attempt_id = a.id)
 where a.total_questions = 0;

-- Nama tampilan untuk papan peringkat.
create table if not exists public.profiles (
  user_id uuid primary key references auth.users (id) on delete cascade,
  display_name text not null,
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "profiles_read" on public.profiles;
create policy "profiles_read" on public.profiles for select to authenticated using (true);

create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (user_id, display_name)
  values (new.id, coalesce(nullif(trim(new.raw_user_meta_data ->> 'name'), ''), nullif(split_part(new.email, '@', 1), ''), 'Peserta'))
  on conflict (user_id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Isi nama untuk akun yang sudah ada.
insert into public.profiles (user_id, display_name)
select id, coalesce(nullif(trim(raw_user_meta_data ->> 'name'), ''), nullif(split_part(email, '@', 1), ''), 'Peserta')
  from auth.users
on conflict (user_id) do nothing;

-- Skor terbaik tiap pengguna pada satu hari (zona WIB), dari sesi lengkap 110 soal.
create or replace function public.daily_best(p_day date)
returns table (user_id uuid, best_score int, finished_at timestamptz)
language sql stable security definer set search_path = public as $$
  select distinct on (a.user_id) a.user_id, a.score_total, a.finished_at
    from public.attempts a
   where a.status = 'finished'
     and a.total_questions = 110
     and (a.finished_at at time zone 'Asia/Jakarta')::date = p_day
   order by a.user_id, a.score_total desc, a.finished_at asc
$$;

-- 10 teratas hari itu. Imbang dipecah oleh waktu selesai yang lebih awal.
create or replace function public.daily_leaderboard(p_day date default ((now() at time zone 'Asia/Jakarta')::date), p_limit int default 10)
returns table (peringkat bigint, user_id uuid, nama text, skor int, selesai_pada timestamptz)
language sql stable security definer set search_path = public as $$
  select row_number() over (order by b.best_score desc, b.finished_at asc),
         b.user_id, coalesce(p.display_name, 'Peserta'), b.best_score, b.finished_at
    from public.daily_best(p_day) b
    left join public.profiles p on p.user_id = b.user_id
   order by 1
   limit greatest(p_limit, 1)
$$;

-- Peringkat milik pengguna yang sedang masuk (kosong bila belum punya sesi lengkap hari itu).
create or replace function public.my_daily_rank(p_day date default ((now() at time zone 'Asia/Jakarta')::date))
returns table (peringkat bigint, skor int, peserta bigint)
language sql stable security definer set search_path = public as $$
  with ranked as (
    select row_number() over (order by b.best_score desc, b.finished_at asc) as r, b.user_id, b.best_score
      from public.daily_best(p_day) b
  )
  select r, best_score, (select count(*) from ranked)
    from ranked
   where user_id = auth.uid()
$$;

revoke all on function public.daily_best(date) from public, anon, authenticated;
revoke all on function public.daily_leaderboard(date, int) from public, anon;
revoke all on function public.my_daily_rank(date) from public, anon;
grant execute on function public.daily_leaderboard(date, int) to authenticated;
grant execute on function public.my_daily_rank(date) to authenticated;
