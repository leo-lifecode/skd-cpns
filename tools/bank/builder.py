"""Pembuat berkas soal TWK dan TKP dari data tulisan tangan.

Format TWK (tuple): (soal, benar, [4 pengecoh], alasan_benar, [4 alasan_pengecoh], trik)
Format TKP (tuple): (skenario, [(opsi, skor, alasan) x5], cara_menilai, trik)
Posisi kunci diacak seimbang. Pembahasan per opsi dibuat otomatis mengikuti huruf hasil acak.
"""
import json
import random
from pathlib import Path

KEYS = "ABCDE"
SLUG = {
    "Nasionalisme": "nasionalisme", "Integritas": "integritas", "Bela negara": "bela", "Empat konsensus kebangsaan": "konsensus", "Bahasa Indonesia": "bahasa",
    "Pelayanan publik": "pelayanan", "Jejaring kerja": "jejaring", "Sosial budaya": "sosbud", "Adaptasi teknologi informasi dan komunikasi": "tik",
    "Profesionalisme": "profesional", "Anti radikalisme": "antiradikal",
}


def _positions(n, rng):
    base = [i % 5 for i in range(n)]
    rng.shuffle(base)
    return base


def build_twk(kategori, rows, rng, start=1, difficulty=3):
    out = []
    pos = _positions(len(rows), rng)
    for i, (row, p) in enumerate(zip(rows, pos)):
        q, ok, bad, why, wb, trik = row
        assert len(bad) == 4 and len(wb) == 4, q[:50]
        pairs = list(zip(bad, wb))
        rng.shuffle(pairs)
        slots = [None] * 5
        slots[p] = (ok, None)
        it = iter(pairs)
        for j in range(5):
            if slots[j] is None:
                slots[j] = next(it)
        ans = KEYS[p]
        trs = [[KEYS[j], slots[j][1]] for j in range(5) if j != p]
        table = "| Opsi | Alasan |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in trs)
        expl = f"**Jawaban: {ans}**\n\n**Kenapa paling tepat:** {why}\n\n**Kenapa pilihan lain kurang tepat?**\n\n{table}"
        if trik:
            expl += f"\n\n> **Trik cepat:** {trik}"
        out.append({"id": f"twk-{SLUG[kategori]}-{start + i:03d}", "subtest": "TWK", "kategori": kategori, "difficulty": difficulty, "official_format": True,
                    "body": q, "body_svg": None, "options": [{"key": KEYS[j], "text": slots[j][0]} for j in range(5)], "answer": ans, "explanation": expl})
    return out


def build_tkp(kategori, rows, rng, start=1, difficulty=3, default_trik=None):
    out = []
    pos = _positions(len(rows), rng)
    for i, (row, p) in enumerate(zip(rows, pos)):
        q, opts, how, trik = row
        trik = trik or default_trik
        assert sorted(s for _, s, _ in opts) == [1, 2, 3, 4, 5], q[:50]
        best = next(o for o in opts if o[1] == 5)
        rest = [o for o in opts if o[1] != 5]
        rng.shuffle(rest)
        slots = [None] * 5
        slots[p] = best
        it = iter(rest)
        for j in range(5):
            if slots[j] is None:
                slots[j] = next(it)
        scores = {KEYS[j]: slots[j][1] for j in range(5)}
        table = "| Opsi | Skor | Alasan |\n|---|---|---|\n" + "\n".join(f"| {KEYS[j]} | {slots[j][1]} | {slots[j][2]} |" for j in range(5))
        expl = f"**Jawaban terbaik: {KEYS[p]}**\n\n**Cara menilai:** {how}\n\n{table}"
        if trik:
            expl += f"\n\n> **Trik cepat:** {trik}"
        out.append({"id": f"tkp-{SLUG[kategori]}-{start + i:03d}", "subtest": "TKP", "kategori": kategori, "difficulty": difficulty, "official_format": True,
                    "body": q, "body_svg": None, "options": [{"key": KEYS[j], "text": slots[j][0]} for j in range(5)], "tkp_scores": scores, "explanation": expl})
    return out
