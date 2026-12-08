/**
 * Memasukkan bank soal (data/questions/*.json) ke Supabase.
 * Jalankan: npm run seed   (butuh .env.local berisi SUPABASE_SERVICE_ROLE_KEY)
 * Aman diulang: soal dengan id sama akan diperbarui.
 */
import fs from 'node:fs';
import path from 'node:path';
import WebSocket from 'ws';
import { config } from 'dotenv';
import { createClient } from '@supabase/supabase-js';

config({ path: '.env.local' });

// Suntikkan WebSocket ke global scope untuk kompatibilitas Node.js < 22
if (!globalThis.WebSocket) {
  (globalThis as any).WebSocket = WebSocket;
}

// ... kode seed Anda selanjutnya
const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !key) {
  console.error('NEXT_PUBLIC_SUPABASE_URL atau SUPABASE_SERVICE_ROLE_KEY belum diisi di .env.local');
  process.exit(1);
}
const admin = createClient(url, key, { auth: { persistSession: false } });

type Item = {
  id: string;
  subtest: 'TWK' | 'TIU' | 'TKP';
  kategori: string;
  difficulty?: number;
  official_format?: boolean;
  body: string;
  body_svg?: string | null;
  options: { key: string; text: string; svg?: string | null }[];
  answer?: string | null;
  tkp_scores?: Record<string, number> | null;
  explanation: string;
};

const dir = path.join(process.cwd(), 'data', 'questions');
const files = fs.readdirSync(dir).filter((f) => f.endsWith('.json')).sort();
const items: Item[] = files.flatMap((f) => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')) as Item[]);
console.log(`Membaca ${items.length} soal dari ${files.length} berkas.`);

async function main() {
  for (let i = 0; i < items.length; i += 100) {
    const chunk = items.slice(i, i + 100);

    const qRows = chunk.map((q) => ({
      id: q.id,
      subtest: q.subtest,
      kategori: q.kategori,
      body: q.body,
      body_svg: q.body_svg ?? null,
      options: q.options,
      difficulty: q.difficulty ?? 2,
      official_format: q.official_format ?? true,
    }));
    const { error: e1 } = await admin.from('questions').upsert(qRows, { onConflict: 'id' });
    if (e1) throw new Error('Gagal menyimpan soal: ' + e1.message);

    const kRows = chunk.map((q) => ({
      question_id: q.id,
      correct_key: q.subtest === 'TKP' ? null : (q.answer ?? null),
      tkp_scores: q.subtest === 'TKP' ? (q.tkp_scores ?? null) : null,
      explanation: q.explanation,
    }));
    const { error: e2 } = await admin.from('question_keys').upsert(kRows, { onConflict: 'question_id' });
    if (e2) throw new Error('Gagal menyimpan kunci: ' + e2.message);

    console.log(`  ${Math.min(i + 100, items.length)} / ${items.length}`);
  }
  console.log('Selesai.');
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
