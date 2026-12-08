#!/usr/bin/env python3
"""Validasi bank soal sebelum di-seed. Jalankan: npm run validate

Memeriksa: struktur, kunci jawaban, konsistensi kunci dengan pembahasan,
duplikasi soal, SVG yang valid, dan sebaran huruf jawaban.
Keluar dengan kode 1 jika ada kesalahan.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "questions"
KEYS = ["A", "B", "C", "D", "E"]
SUBTESTS = {"TWK", "TIU", "TKP"}

errors: list[str] = []
warnings: list[str] = []


def err(qid: str, msg: str) -> None:
    errors.append(f"[{qid}] {msg}")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def main() -> int:
    files = sorted(DATA.glob("*.json"))
    if not files:
        print("Tidak ada berkas di data/questions/")
        return 1

    items = []
    for f in files:
        try:
            part = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"{f.name}: JSON tidak valid: {e}")
            return 1
        for it in part:
            it["_file"] = f.name
        items.extend(part)

    seen_ids: set[str] = set()
    seen_bodies: dict[str, str] = {}
    letter_count: dict[str, Counter] = defaultdict(Counter)
    per_cat: dict[tuple[str, str], int] = Counter()

    for it in items:
        qid = it.get("id", "<tanpa id>")
        if qid in seen_ids:
            err(qid, "id duplikat")
        seen_ids.add(qid)

        st = it.get("subtest")
        if st not in SUBTESTS:
            err(qid, f"subtest tidak valid: {st}")
            continue
        for field in ("kategori", "body", "options", "explanation"):
            if not it.get(field):
                err(qid, f"field '{field}' kosong")
        per_cat[(st, it.get("kategori", "?"))] += 1

        if it.get("difficulty", 2) not in (1, 2, 3):
            err(qid, "difficulty harus 1, 2, atau 3")

        opts = it.get("options", [])
        keys = [o.get("key") for o in opts]
        if keys != KEYS:
            err(qid, f"opsi harus tepat A-E berurutan, ditemukan {keys}")
            continue
        texts = [re.sub(r"\s+", " ", o.get("text", "").strip()) for o in opts if not o.get("svg")]  # peka huruf besar-kecil
        if len(texts) != len(set(texts)):
            err(qid, "ada opsi dengan teks sama")
        for o in opts:
            if not o.get("text") and not o.get("svg"):
                err(qid, f"opsi {o.get('key')} kosong")

        body_key = (norm(it.get("body", "")), tuple(norm(o.get("text", "")) for o in opts))
        if body_key in seen_bodies and not it.get("body_svg"):
            err(qid, f"soal dan opsi sama dengan {seen_bodies[body_key]}")
        seen_bodies.setdefault(body_key, qid)

        for label, svg in [("body_svg", it.get("body_svg"))] + [(f"opsi {o['key']}", o.get("svg")) for o in opts]:
            if svg:
                try:
                    root = ET.fromstring(svg)
                    if not root.tag.endswith("svg"):
                        err(qid, f"{label} bukan elemen <svg>")
                except ET.ParseError as e:
                    err(qid, f"{label} bukan XML valid: {e}")

        expl = it.get("explanation", "")
        if st == "TKP":
            sc = it.get("tkp_scores")
            if it.get("answer"):
                err(qid, "TKP tidak boleh punya 'answer'")
            if not isinstance(sc, dict) or sorted(sc.keys()) != KEYS:
                err(qid, "tkp_scores harus memuat A-E")
                continue
            if sorted(sc.values()) != [1, 2, 3, 4, 5]:
                err(qid, f"tkp_scores harus memakai skor 1-5 masing-masing sekali, ditemukan {sorted(sc.values())}")
                continue
            best = max(sc, key=sc.get)
            m = re.search(r"\*\*Jawaban terbaik:\s*([A-E])", expl)
            if not m:
                err(qid, "pembahasan TKP harus diawali '**Jawaban terbaik: X**'")
            elif m.group(1) != best:
                err(qid, f"pembahasan menyebut {m.group(1)} tetapi skor 5 ada di {best}")
        else:
            ans = it.get("answer")
            if ans not in KEYS:
                err(qid, f"answer tidak valid: {ans}")
                continue
            if it.get("tkp_scores"):
                err(qid, f"{st} tidak boleh punya tkp_scores")
            m = re.search(r"\*\*Jawaban:\s*([A-E])", expl)
            if not m:
                err(qid, "pembahasan harus diawali '**Jawaban: X**'")
            elif m.group(1) != ans:
                err(qid, f"pembahasan menyebut {m.group(1)} tetapi answer={ans}")
            letter_count[st][ans] += 1

    for st, c in letter_count.items():
        total = sum(c.values())
        if total >= 20:
            top, n = c.most_common(1)[0]
            if n / total > 0.32:
                warnings.append(f"{st}: huruf {top} terlalu sering jadi kunci ({n}/{total}). Acak ulang posisi kunci.")

    # Bias panjang opsi: kunci yang hampir selalu opsi terpanjang bisa diakali peserta.
    for st in ("TWK", "TKP"):
        pool_ = [i for i in items if i.get("subtest") == st and "options" in i]
        if len(pool_) >= 20:
            hit = 0
            for i in pool_:
                lens = {o["key"]: len(o.get("text", "")) for o in i["options"]}
                if st == "TWK":
                    key = i.get("answer")
                else:
                    sc = i.get("tkp_scores") or {}
                    key = max(sc, key=sc.get) if sc else None
                hit += max(lens, key=lens.get) == key
            share = hit / len(pool_)
            if share > 0.6:
                warnings.append(f"{st}: kunci adalah opsi terpanjang pada {share:.0%} soal. Peserta bisa mengakali dengan memilih opsi terpanjang. Seimbangkan panjang opsi pada soal baru.")

    by_st = Counter(it.get("subtest") for it in items)
    print(f"Total {len(items)} soal  |  TWK {by_st['TWK']}  TIU {by_st['TIU']}  TKP {by_st['TKP']}")
    for (st, cat), n in sorted(per_cat.items()):
        print(f"  {st:4} {cat}: {n}")
    for w in warnings:
        print("PERINGATAN:", w)
    if errors:
        print(f"\n{len(errors)} KESALAHAN:")
        for e in errors:
            print(" -", e)
        return 1
    print("\nBank soal valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
