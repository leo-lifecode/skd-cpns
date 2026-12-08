# Latihan SKD

Simulasi try out SKD CPNS: 110 soal dalam 100 menit (TWK 30, TIU 35, TKP 45), tampilan bergaya CAT,
penilaian otomatis, review dengan pembahasan dan trik hitung cepat, serta riwayat try out.
Soal yang pernah salah muncul lagi di try out berikutnya, soal yang benar tidak.

Stack: Next.js 14 (App Router) + TypeScript + Tailwind CSS + komponen gaya shadcn/ui + Supabase (Auth dan Postgres).

> Ini simulasi buatan sendiri. Bukan soal resmi dan tidak berafiliasi dengan BKN.
> Nilai minimal mengacu KepmenPANRB 674/2026 untuk formasi umum: TWK 65, TIU 80, TKP 166.

## Menjalankan

1. **Buat project Supabase** di supabase.com.
2. **Buat tabel:** buka SQL Editor, tempel isi `supabase/schema.sql`, lalu Run.
3. **Auth:** Authentication > Providers > Email. Matikan *Confirm email* supaya daftar langsung masuk (opsional).
4. **Isi kunci:** salin `.env.example` menjadi `.env.local`, isi dari Project Settings > API.
   `SUPABASE_SERVICE_ROLE_KEY` (atau *secret key*) bersifat rahasia. Jangan di-commit dan jangan diberi awalan `NEXT_PUBLIC_`.
5. **Pasang dan jalankan:**
   ```bash
   npm install
   npm run validate   # periksa bank soal (butuh Python 3)
   npm run seed       # masukkan soal ke Supabase
   npm run dev        # buka http://localhost:3000
   ```

## Kirim ke GitHub

```bash
git init
git add .
git commit -m "Latihan SKD: versi awal"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```

`.gitignore` sudah mengecualikan `.env.local`. Cek dengan `git status` bahwa file itu tidak ikut.

## Deploy (opsional)

Impor repo ke Vercel, lalu isi tiga variabel dari `.env.example` di Project Settings > Environment Variables.

## Cara kerja singkat

- **Kunci jawaban tidak pernah dikirim ke browser.** Tabel `question_keys` tanpa policy RLS, hanya dibaca server
  dengan service role. Penilaian dilakukan di server saat selesai. Kunci dan pembahasan baru terbuka di halaman review.
- **Timer berbasis server.** Batas waktu disimpan di `attempts.deadline_at`. Jawaban tersimpan otomatis tiap dipilih,
  sesi bisa dilanjutkan setelah refresh, dan ujian otomatis dinilai saat waktu habis.
- **Aturan pengulangan soal** (`lib/select.ts`, konstanta di `lib/exam.ts`): komposisi tetap 30/35/45.
  Soal yang pernah salah diprioritaskan (maksimal 50% per subtes), sisanya soal yang belum pernah muncul.
  Kalau soal baru habis, soal lama dipakai ulang. Di TKP, skor di bawah 4 dihitung perlu diulang.

## Menambah soal

Taruh berkas `.json` baru di `data/questions/` (susunan sama seperti `contoh.json`), lalu `npm run validate` dan `npm run seed`.

```jsonc
{
  "id": "tiu-deret-001",          // unik
  "subtest": "TIU",               // TWK | TIU | TKP
  "kategori": "Deret angka",
  "difficulty": 2,                // 1-3
  "body": "Soal (boleh Markdown, termasuk tabel)",
  "body_svg": null,               // gambar soal berupa string <svg>, opsional
  "options": [{ "key": "A", "text": "..." }, "... sampai E"],
  "answer": "C",                  // TWK/TIU
  "tkp_scores": null,             // TKP: {"A":5,"B":4,"C":3,"D":2,"E":1}
  "explanation": "**Jawaban: C**\n\n**Langkah:** ...\n\n> **Trik cepat:** ..."
}
```

Validator memeriksa antara lain: kunci ada di opsi, huruf kunci di pembahasan sama dengan `answer`, TKP memakai skor 1-5
tepat sekali, tidak ada soal ganda, dan SVG valid. Pembahasan TWK/TIU harus diawali `**Jawaban: X**`,
TKP diawali `**Jawaban terbaik: X**`.

> Isi `body_svg` dan `svg` ditampilkan apa adanya. Jangan impor SVG dari sumber yang tidak kamu percaya.

## Bank soal TIU (tahap 2)

`data/questions/tiu-*.json` berisi sekitar 140 soal TIU yang dibuat generator di `tools/gen/`. Komposisinya mengikuti materi TIU di
KepmenPANRB 674/2026 (jumlah per jenis soal adalah usulan, bukan angka resmi):

| Kelompok | Jenis soal | Jumlah |
|---|---|---|
| Numerik | Deret angka 16, berhitung 12, perbandingan kuantitatif (2 sampai 3 data) 16, soal cerita 16 | 60 |
| Verbal | Silogisme 16, penalaran induktif 14, analitis 12 | 42 |
| Figural | Serial gambar 14, analogi gambar 12, penalaran matriks 14 | 40 |

Soal dibuat dengan aturan, lalu diperiksa kode:

- **Deret:** setiap deret diuji oleh beberapa "penebak pola"; hanya yang menghasilkan satu jawaban yang dipakai.
- **Silogisme:** kunci dan pengecoh diuji ke semua model himpunan yang mungkin. Hanya satu opsi yang pasti benar.
- **Analitis:** semua susunan (120 atau 720) dicoba, dan soal hanya dipakai bila jawabannya tunggal.
- **Figural:** gambar SVG dibuat dari aturan; pengecoh berbeda dari kunci pada atribut yang bisa dilihat.
- `npm run verify` membaca ulang TEKS soal dari JSON, menghitung jawabannya dengan program terpisah, lalu membandingkan dengan kunci.

```bash
npm run gen:tiu                              # buat ulang (seed 2026)
python3 tools/generate_tiu.py --scale 2      # kira-kira dua kali lipat soal
python3 tools/generate_tiu.py --seed 7       # variasi soal lain
npm run validate && npm run verify && npm run seed
```

Soal penalaran induktif jenis "kesimpulan paling kuat" (6 soal) ditulis tangan di `tools/gen/verbal.py` (`KESIMPULAN`). Tambah entri di sana untuk soal baru.
Halaman hasil memberi catatan bila suatu subtes belum memiliki cukup soal.

## Bank soal TWK dan TKP (tahap 3)

`data/questions/twk.json` (61 soal) dan `tkp.json` (90 soal) dibuat dari data tulisan tangan di `tools/bank/` mengikuti definisi aspek di KepmenPANRB 674/2026.
Dengan TIU yang sudah ada, satu sesi lengkap 110 soal (TWK 30, TIU 35, TKP 45) tersedia, dan dua sesi pertama tidak mengulang soal TWK dan TKP.

| Subtes | Aspek (jumlah soal) |
|---|---|
| TWK | Nasionalisme 12, Integritas 12, Bela negara 12, Empat konsensus kebangsaan 12, Bahasa Indonesia 13 |
| TKP | Pelayanan publik 15, Jejaring kerja 15, Sosial budaya 15, Adaptasi TIK 15, Profesionalisme 15, Anti radikalisme 15 |

- TWK berbentuk skenario dengan semua opsi terdengar wajar, dan pembahasan menjelaskan tiap pengecoh. Rujukan pasal UUD 1945 diperiksa dari naskah resmi.
- TKP memakai skor 1 sampai 5 yang berbeda di tiap opsi. Skor adalah penilaian penyusun berdasarkan sikap melayani, kejujuran, kepatuhan aturan, dan kolaborasi. Itu bukan kunci resmi.
- **Keterbatasan yang diketahui:** kunci TWK adalah opsi terpanjang pada sekitar 79% soal, dan skor 5 TKP adalah opsi terpanjang pada hampir semua soal. Jangan memakai panjang opsi sebagai strategi. `npm run validate` menampilkan peringatan ini. Soal baru sebaiknya menyeimbangkan panjang opsi.

```bash
python3 tools/build_bank.py        # buat ulang twk.json dan tkp.json dari tools/bank/*.py
npm run validate && npm run seed
```

## Peringkat harian dan pembaruan basis data

Beranda menampilkan 10 peringkat teratas hari ini (zona WIB). Dihitung dari skor tertinggi try out lengkap 110 soal yang selesai pada hari itu; imbang dipecah oleh waktu selesai tercepat.
Fitur ini butuh tabel profil nama dan fungsi SQL baru, jadi **jalankan ulang seluruh `supabase/schema.sql`** di SQL Editor (aman diulang). Sesi lama otomatis ikut dihitung bila jumlah soalnya 110.
Nama yang diisi saat daftar tampil kepada sesama peserta.

## Loading

Tombol Masuk, Daftar, dan Keluar menampilkan spinner saat memproses. Tiap rute punya `loading.tsx`, tombol navigasi memakai `NavButton` dengan spinner sampai halaman terbuka, dan layar penuh menampilkan proses saat memulai ujian dan menghitung nilai.

## Struktur

```
app/               halaman: / (beranda), /login, /daftar, /tryout/[id], /hasil/[id], /review/[id], /api/attempts
components/        UI (ui/ = gaya shadcn), exam-client (layar ujian), review-list
lib/               exam.ts (aturan), select.ts (pilih soal), finalize.ts (penilaian), supabase/
supabase/          schema.sql
data/questions/    bank soal (JSON)
scripts/ tools/    seed.ts, validate_bank.py
```

## Catatan

- Dibuat untuk Next.js 14 dan `@supabase/ssr` 0.5. Kalau meng-upgrade ke Next 15, `cookies()` menjadi async
  sehingga `lib/supabase/server.ts` perlu disesuaikan.
- `next build` menjalankan lint dan pengecekan tipe. Kalau ada pesan galat saat build pertama, kirim ke pengembang
  untuk diperbaiki.
