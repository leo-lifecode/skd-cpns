import type { SupabaseClient } from '@supabase/supabase-js';
import { QUOTA, REPEAT_RATIO, SUBTESTS } from './exam';
import type { Subtest } from './types';

type Candidate = { id: string; subtest: Subtest; kategori: string };
export type Picked = Candidate & { is_repeat: boolean };

function shuffle<T>(arr: T[]): T[] {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** Ambil n soal dengan memutar antar kategori supaya sebarannya merata. */
function pickBalanced<T extends { kategori: string }>(items: T[], n: number): T[] {
  if (n <= 0) return [];
  const groups = new Map<string, T[]>();
  for (const it of shuffle(items)) {
    const g = groups.get(it.kategori) ?? [];
    g.push(it);
    groups.set(it.kategori, g);
  }
  const lists = shuffle(Array.from(groups.values()));
  const out: T[] = [];
  while (out.length < n && lists.some((l) => l.length > 0)) {
    for (const l of lists) {
      if (out.length >= n) break;
      const x = l.shift();
      if (x) out.push(x);
    }
  }
  return out;
}

async function fetchAll<T>(
  build: (from: number, to: number) => PromiseLike<{ data: T[] | null; error: unknown }>,
): Promise<T[]> {
  const out: T[] = [];
  const size = 1000;
  for (let from = 0; ; from += size) {
    const { data, error } = await build(from, from + size - 1);
    if (error) throw error;
    if (!data || data.length === 0) break;
    out.push(...data);
    if (data.length < size) break;
  }
  return out;
}

/**
 * Susun daftar soal satu sesi.
 * Aturan: komposisi tetap 30/35/45. Soal yang pernah salah diprioritaskan (maks 50% per subtes),
 * sisanya soal yang belum pernah muncul. Kalau soal baru habis, soal lama dipakai ulang
 * (yang salah dulu, lalu yang benar dengan waktu muncul paling lama).
 */
export async function selectQuestions(admin: SupabaseClient, userId: string): Promise<Picked[]> {
  const bank = await fetchAll<Candidate>((a, b) =>
    admin.from('questions').select('id, subtest, kategori').order('id').range(a, b),
  );
  const stats = await fetchAll<{ question_id: string; last_result: string | null; last_seen_at: string }>((a, b) =>
    admin
      .from('user_question_stats')
      .select('question_id, last_result, last_seen_at')
      .eq('user_id', userId)
      .order('question_id')
      .range(a, b),
  );
  const statMap = new Map(stats.map((s) => [s.question_id, s]));

  const result: Picked[] = [];
  for (const st of SUBTESTS) {
    const pool = bank.filter((q) => q.subtest === st);
    const quota = Math.min(QUOTA[st], pool.length);
    const maxRepeat = Math.floor(QUOTA[st] * REPEAT_RATIO);

    const wrong = pool.filter((q) => statMap.get(q.id)?.last_result === 'wrong');
    const fresh = pool.filter((q) => !statMap.has(q.id));
    const correctOldFirst = pool
      .filter((q) => statMap.get(q.id)?.last_result === 'correct')
      .sort((x, y) => statMap.get(x.id)!.last_seen_at.localeCompare(statMap.get(y.id)!.last_seen_at));

    const picked: Picked[] = [];
    const used = new Set<string>();
    const add = (list: Candidate[], isRepeat: boolean) => {
      for (const q of list) {
        if (picked.length >= quota) return;
        if (used.has(q.id)) continue;
        used.add(q.id);
        picked.push({ ...q, is_repeat: isRepeat });
      }
    };

    add(pickBalanced(wrong, Math.min(maxRepeat, quota)), true);
    add(pickBalanced(fresh, quota - picked.length), false);
    if (picked.length < quota) add(shuffle(wrong), true); // soal baru habis: ulang soal salah lainnya
    if (picked.length < quota) add(correctOldFirst, false); // masih kurang: daur ulang soal benar terlama

    result.push(...shuffle(picked));
  }
  return result;
}
