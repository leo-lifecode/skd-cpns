"""Fungsi bersama generator soal. Semua keluaran dibuat deterministik lewat random.Random(seed)."""
from fractions import Fraction

KEYS = "ABCDE"
MINUS = "\u2212"  # tanda minus yang benar (−)


def idn(n) -> str:
    """Bilangan bulat dengan pemisah ribuan titik (gaya Indonesia)."""
    n = int(n)
    s = f"{abs(n):,}".replace(",", ".")
    return (MINUS if n < 0 else "") + s


def rp(n) -> str:
    return "Rp" + idn(n)


def dec(x, nd: int = 2) -> str:
    """Angka (int/Fraction/float) dengan koma desimal."""
    x = Fraction(x).limit_denominator(10**6)
    if x.denominator == 1:
        return idn(x)
    s = f"{float(x):.{nd}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",").replace("-", MINUS)


def fr(f) -> str:
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def signed(n) -> str:
    return ("+" if n >= 0 else MINUS) + str(abs(n))


def md_table(header, rows) -> str:
    out = ["| " + " | ".join(str(h) for h in header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def _fill_distractors(correct: str, pool: list[str]) -> list[str]:
    seen, out = {correct}, []
    for d in pool:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def make_item(qid, kategori, body, correct, pool, explain, rng, difficulty=2, official=True, body_svg=None):
    """Item pilihan teks. `pool` = kandidat pengecoh (urut prioritas). `explain(L)` menerima dict teks->huruf
    dan mengembalikan pembahasan (tanpa baris 'Jawaban')."""
    dist = _fill_distractors(correct, pool)
    if len(dist) < 4:
        raise ValueError(f"{qid}: pengecoh kurang ({len(dist)})")
    texts = [correct] + dist[:4]
    rng.shuffle(texts)
    L = {t: KEYS[i] for i, t in enumerate(texts)}
    ans = L[correct]
    return {
        "id": qid,
        "subtest": "TIU",
        "kategori": kategori,
        "difficulty": difficulty,
        "official_format": official,
        "body": body,
        "body_svg": body_svg,
        "options": [{"key": KEYS[i], "text": t} for i, t in enumerate(texts)],
        "answer": ans,
        "explanation": f"**Jawaban: {ans}**\n\n" + explain(L).strip(),
    }


def make_svg_item(qid, kategori, body, body_svg, correct_svg, correct_desc, distractors, explain, rng, difficulty=2):
    """Item pilihan gambar. distractors = list of (svg, deskripsi). explain(ans_letter, letters_by_desc)."""
    opts = [(correct_svg, correct_desc, True)] + [(s, d, False) for s, d in distractors[:4]]
    if len(opts) < 5:
        raise ValueError(f"{qid}: pengecoh gambar kurang")
    rng.shuffle(opts)
    options = []
    ans = None
    letters = {}
    for i, (svg, desc, ok) in enumerate(opts):
        k = KEYS[i]
        options.append({"key": k, "text": f"Gambar {k}: {desc}", "svg": svg})
        letters[desc] = k
        if ok:
            ans = k
    return {
        "id": qid,
        "subtest": "TIU",
        "kategori": kategori,
        "difficulty": difficulty,
        "official_format": True,
        "body": body,
        "body_svg": body_svg,
        "options": options,
        "answer": ans,
        "explanation": f"**Jawaban: {ans}**\n\n" + explain(ans, letters).strip(),
    }
