"""TIU model baru (dari rujukan SKD 2026): kecukupan data, perbandingan hasil kali, dan cerita bertahap.
Semua jawaban dihitung dengan program (aljabar linear atau pencarian menyeluruh), bukan ditebak."""
import itertools
import math
from fractions import Fraction

from .common import KEYS, MINUS, dec, idn, make_item, md_table, rp

# =====================================================================
#  KECUKUPAN DATA
# =====================================================================
DS_OPTS = [
    "Pernyataan (1) SAJA cukup, tetapi pernyataan (2) SAJA tidak cukup.",
    "Pernyataan (2) SAJA cukup, tetapi pernyataan (1) SAJA tidak cukup.",
    "Kedua pernyataan BERSAMA-SAMA cukup, tetapi masing-masing pernyataan SAJA tidak cukup.",
    "Pernyataan (1) SAJA cukup dan pernyataan (2) SAJA cukup.",
    "Kedua pernyataan tidak cukup, meskipun digunakan bersama-sama.",
]
DS_TRIK = ("> **Trik cepat:** *cukup* berarti jawabannya **pasti satu nilai atau satu jawaban (ya saja atau tidak saja)**, bukan harus ya. "
           "Uji pernyataan (1) sendirian, lalu (2) sendirian, dan baru gabungkan bila keduanya gagal. Cari satu contoh yang membuat jawaban berubah untuk membuktikan *tidak cukup*.")


def ds_letter(s1, s2, both):
    if s1 and s2:
        return "D"
    if s1:
        return "A"
    if s2:
        return "B"
    return "C" if both else "E"


def ds_item(qid, stem, st1, st2, letter, explain_rows, extra, rng_unused=None, diff=3):
    body = f"{stem}\n\nPutuskan apakah pernyataan (1) dan (2) berikut cukup untuk menjawab pertanyaan tersebut.\n\n(1) {st1}\n\n(2) {st2}"
    expl = (f"**Jawaban: {letter}**\n\n**Langkah:** uji pernyataan (1), lalu (2), lalu gabungkan bila perlu.\n\n" +
            md_table(["Yang dipakai", "Cukup?", "Alasan"], explain_rows) + (f"\n\n{extra}" if extra else "") + f"\n\n{DS_TRIK}")
    return {"id": qid, "subtest": "TIU", "kategori": "Kecukupan data", "difficulty": diff, "official_format": False, "body": body, "body_svg": None,
            "options": [{"key": k, "text": t} for k, t in zip(KEYS, DS_OPTS)], "answer": letter, "explanation": expl}


# ---- aljabar linear eksak ----
def rank(rows):
    m = [[Fraction(x) for x in r] for r in rows]
    rk = 0
    for c in range(len(m[0]) if m else 0):
        piv = next((i for i in range(rk, len(m)) if m[i][c] != 0), None)
        if piv is None:
            continue
        m[rk], m[piv] = m[piv], m[rk]
        pv = m[rk][c]
        m[rk] = [x / pv for x in m[rk]]
        for i in range(len(m)):
            if i != rk and m[i][c] != 0:
                f = m[i][c]
                m[i] = [x - f * y for x, y in zip(m[i], m[rk])]
        rk += 1
    return rk


def in_span(t, rows):
    return bool(rows) and rank(rows + [t]) == rank(rows)


def combo(t, rows):
    """Koefisien a_i sehingga t = sum a_i * rows[i] (variabel bebas = 0), atau None."""
    n, k = len(rows), len(t)
    M = [[Fraction(rows[i][j]) for i in range(n)] + [Fraction(t[j])] for j in range(k)]
    piv_cols, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, k) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(k):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        piv_cols.append(c)
        r += 1
    if any(all(M[i][c] == 0 for c in range(n)) and M[i][n] != 0 for i in range(k)):
        return None
    a = [Fraction(0)] * n
    for row, c in enumerate(piv_cols):
        a[c] = M[row][n]
    return a


def lin(c, names):
    s = ""
    for coef, nm in zip(c, names):
        if coef == 0:
            continue
        term = nm if abs(coef) == 1 else f"{abs(coef)}{nm}"
        if not s:
            s = term if coef > 0 else f"{MINUS}{term}"
        else:
            s += f" {'+' if coef > 0 else MINUS} {term}"
    return s


def dot(a, b):
    return sum(Fraction(x) * Fraction(y) for x, y in zip(a, b))


def null_vec(S, t):
    """Vektor v dengan r.v = 0 untuk semua persamaan r di S, tetapi t.v != 0 (bukti bahwa nilai t bisa berbeda)."""
    for v in itertools.product(range(-7, 8), repeat=3):
        if all(dot(r, v) == 0 for r in S) and dot(t, v) != 0:
            return list(v)
    for r1, r2 in itertools.combinations(S, 2):  # cadangan eksak: hasil kali silang dua persamaan bebas
        cr = [r1[1] * r2[2] - r1[2] * r2[1], r1[2] * r2[0] - r1[0] * r2[2], r1[0] * r2[1] - r1[1] * r2[0]]
        if any(cr) and dot(t, cr) != 0:
            g = math.gcd(*[abs(int(x)) for x in cr if x != 0])
            return [int(x) // g for x in cr]
    raise RuntimeError("tidak menemukan contoh tandingan")


def rvec(rng):
    while True:
        v = [rng.randint(-3, 3) for _ in range(3)]
        if any(v):
            return v


def parallel(u, v):
    return rank([u, v]) == 1


def ds_value(rng, want, qid):
    names = rng.choice([("x", "y", "z"), ("a", "b", "c"), ("p", "q", "r")])
    for _ in range(5000):
        sol = [rng.randint(1, 9) for _ in range(3)]
        t = rvec(rng)
        if sum(1 for x in t if x) < 2:
            continue
        r1, r2 = rvec(rng), rvec(rng)

        def sufficient_rows(rng_):
            lam = rng.choice([1, 2, 3, -1])
            if rng.random() < 0.5:
                return [[lam * x for x in t]]
            ra = rvec(rng)
            return [ra, [x - y for x, y in zip(t, ra)]]
        if want in "ABD":
            S1 = sufficient_rows(rng) if want in "AD" else [r1]
            S2 = sufficient_rows(rng) if want in "BD" else [r2]
        elif want == "C":
            al, be = rng.choice([1, 2, -1]), rng.choice([1, 2, -1])
            r2 = [al * x + be * y for x, y in zip(r1, rvec(rng))] if False else r2
            t = [al * x + be * y for x, y in zip(r1, r2)]
            if not any(t) or parallel(t, r1) or parallel(t, r2) or parallel(r1, r2):
                continue
            S1, S2 = [r1], [r2]
        else:
            S1, S2 = [r1], [r2]
        if any(not any(r) for S in (S1, S2) for r in S):
            continue
        s1, s2, both = in_span(t, S1), in_span(t, S2), in_span(t, S1 + S2)
        if ds_letter(s1, s2, both) != want:
            continue
        break
    else:
        raise RuntimeError("gagal ds_value " + want)
    k = lambda r: dot(r, sol)
    eq = lambda r: f"{lin(r, names)} = {idn(k(r))}"
    st = [" dan ".join(eq(r) for r in S) for S in (S1, S2)]
    expr = lin(t, names)
    stem = f"Diketahui {names[0]}, {names[1]}, dan {names[2]} adalah bilangan real. Berapakah nilai {expr}?"
    val = dot(t, sol)

    def why(S, ok):
        if ok:
            a = combo(t, S)
            parts = " + ".join(f"{dec(ai)} × ({lin(r, names)})" for ai, r in zip(a, S) if ai != 0)
            nums = " + ".join(f"{dec(ai)} × {idn(k(r))}" for ai, r in zip(a, S) if ai != 0)
            return f"{expr} dapat dibentuk dari persamaan yang diberikan: {parts}. Nilainya {nums} = **{idn(val)}**."
        v = null_vec(S, t)
        alt = [s + d for s, d in zip(sol, v)]
        return (f"({', '.join(map(idn, sol))}) dan ({', '.join(map(idn, alt))}) sama-sama memenuhi, tetapi {expr} bernilai {idn(val)} dan {idn(dot(t, alt))}. Nilainya bisa berbeda.")
    rows = [["Pernyataan (1)", "Ya" if s1 else "Tidak", why(S1, s1)], ["Pernyataan (2)", "Ya" if s2 else "Tidak", why(S2, s2)]]
    if want in "ABD":
        rows.append(["Keduanya", "Ya", "Sudah cukup karena salah satu pernyataan sudah cukup."])
    else:
        rows.append(["Keduanya", "Ya" if both else "Tidak", why(S1 + S2, both)])
    return ds_item(qid, stem, st[0], st[1], want, rows, "")


# ---- ya/tidak dengan pencarian menyeluruh ----
GRID = [Fraction(k, 2) for k in range(1, 121)]
PAIRS = [(a, b) for a in GRID for b in GRID]


def _fmt(v):
    return dec(v)


def ds_yesno(rng, want, qid):
    for _ in range(4000):
        A0, B0 = rng.randint(3, 40), rng.randint(3, 40)
        if A0 == B0:
            continue
        cands = []
        if A0 > B0:
            d = A0 - B0
            cands += [(f"A = B + {d}", lambda A, B, d=d: A == B + d), ("A lebih besar dari B", lambda A, B: A > B)]
        else:
            d = B0 - A0
            cands += [(f"B = A + {d}", lambda A, B, d=d: B == A + d), ("B lebih besar dari A", lambda A, B: B > A)]
        s, p = A0 + B0, A0 * B0
        cands += [(f"A + B = {s}", lambda A, B, s=s: A + B == s), (f"A × B = {p}", lambda A, B, p=p: A * B == p),
                  (f"rata-rata A dan B adalah {_fmt(Fraction(s, 2))}", lambda A, B, s=s: A + B == s)]
        if A0 % B0 == 0:
            k = A0 // B0
            cands.append((f"A = {k}B", lambda A, B, k=k: A == k * B))
        c1, c2 = rng.randint(1, max(1, A0 - 1)), A0 + rng.randint(1, 6)
        c3, c4 = rng.randint(1, max(1, B0 - 1)), B0 + rng.randint(1, 6)
        cands += [(f"A lebih dari {c1}", lambda A, B, c=c1: A > c), (f"A kurang dari {c2}", lambda A, B, c=c2: A < c),
                  (f"B lebih dari {c3}", lambda A, B, c=c3: B > c), (f"B kurang dari {c4}", lambda A, B, c=c4: B < c)]
        qs = [("Apakah A lebih besar dari B?", lambda A, B: A > B), (f"Apakah A lebih besar dari 2B?", lambda A, B: A > 2 * B),
              (f"Apakah A + B lebih dari {s + rng.choice([-6, -3, 3, 6])}?", None), (f"Apakah A × B lebih dari {p + rng.choice([-30, -10, 10, 30])}?", None),
              ("Apakah A sama dengan B?", lambda A, B: A == B)]
        qtext, qf = rng.choice(qs)
        if qf is None:
            thr = int(qtext.split("dari ")[1].rstrip("?"))
            qf = (lambda A, B, thr=thr: A + B > thr) if "A + B" in qtext else (lambda A, B, thr=thr: A * B > thr)
        (t1, f1), (t2, f2) = rng.sample(cands, 2)
        sets = [[(A, B) for A, B in PAIRS if f1(A, B)], [(A, B) for A, B in PAIRS if f2(A, B)], [(A, B) for A, B in PAIRS if f1(A, B) and f2(A, B)]]
        if not sets[2]:
            continue
        suff = [len({qf(A, B) for A, B in S}) == 1 for S in sets]
        if ds_letter(*suff) != want:
            continue
        break
    else:
        raise RuntimeError("gagal ds_yesno " + want)

    def ex(S, truth):
        ints = [p_ for p_ in S if p_[0].denominator == 1 and p_[1].denominator == 1 and qf(*p_) == truth]
        pick = (ints or [p_ for p_ in S if qf(*p_) == truth])[0]
        return f"(A, B) = ({_fmt(pick[0])}, {_fmt(pick[1])})"

    def why(S, ok):
        if ok:
            tv = qf(*S[0])
            return f"Semua pasangan A dan B yang memenuhi memberi jawaban yang sama: **{'ya' if tv else 'tidak'}**. Contoh: {ex(S, tv)}."
        return f"Ada pasangan yang memberi jawaban *ya*, yaitu {ex(S, True)}, dan ada yang memberi *tidak*, yaitu {ex(S, False)}. Jawabannya tidak pasti."
    rows = [["Pernyataan (1)", "Ya" if suff[0] else "Tidak", why(sets[0], suff[0])], ["Pernyataan (2)", "Ya" if suff[1] else "Tidak", why(sets[1], suff[1])]]
    rows.append(["Keduanya", "Ya" if suff[2] else "Tidak", "Sudah cukup karena salah satu pernyataan sudah cukup." if want in "ABD" else why(sets[2], suff[2])])
    stem = f"A dan B adalah bilangan positif. {qtext}"
    return ds_item(qid, stem, t1, t2, want, rows, "")


# ---- proporsi berbalik nilai ----
GX = [Fraction(k, 2) for k in range(1, 201)]


def ds_prop(rng, want, qid):
    for _ in range(6000):
        w1, d1 = rng.choice([4, 5, 6, 8, 9, 10, 12]), rng.choice([6, 8, 9, 10, 12, 15])
        K = w1 * d1
        divs = [x for x in range(1, K + 1) if K % x == 0 and x != w1]
        x0 = rng.choice(divs)
        y0 = Fraction(K, x0)
        c = []
        c.append((f"x = {x0}", lambda x, y, v=x0: x == v))
        c.append((f"x lebih dari {math.floor(x0) - rng.randint(1, max(1, x0 - 1)) if x0 > 1 else 0}", None))
        c.append((f"x kurang dari {x0 + rng.randint(1, 8)}", None))
        c.append((f"y kurang dari {math.ceil(y0) + rng.randint(1, 5)}", None))
        c.append((f"x + y = {_fmt(x0 + y0)}", lambda x, y, s=x0 + y0: x + y == s))
        if x0 % w1 == 0:
            c.append((f"x = {x0 // w1} × {w1}", lambda x, y, v=x0: x == v))
        if x0 > y0:
            c.append((f"x {MINUS} y = {_fmt(x0 - y0)}", lambda x, y, d=x0 - y0: x - y == d))
        c.append((f"x lebih banyak dari {w1}" if x0 > w1 else f"x lebih sedikit dari {w1}", (lambda x, y: x > w1) if x0 > w1 else (lambda x, y: x < w1)))
        built = []
        for text, f in c:
            if f is None:
                m = text.split()
                v = int(m[-1])
                f = (lambda x, y, v=v: x > v) if "lebih dari" in text else ((lambda x, y, v=v: x < v) if "x kurang" in text else (lambda x, y, v=v: y < v))
            built.append((text, f))
        (t1, f1), (t2, f2) = rng.sample(built, 2)
        pts = [(x, Fraction(K) / x) for x in GX]
        sets = [[p for p in pts if f1(*p)], [p for p in pts if f2(*p)], [p for p in pts if f1(*p) and f2(*p)]]
        if not sets[2]:
            continue
        suff = [len({y for _, y in S}) == 1 for S in sets]
        if ds_letter(*suff) != want:
            continue
        break
    else:
        raise RuntimeError("gagal ds_prop " + want)

    def why(S, ok):
        if ok:
            return f"Satu-satunya kemungkinan: x = {_fmt(S[0][0])}, sehingga y = {w1} × {d1} ÷ {_fmt(S[0][0])} = **{_fmt(S[0][1])}**."
        a, b = S[0], S[-1]
        return (f"Masih ada lebih dari satu kemungkinan, misalnya x = {_fmt(a[0])} (y = {_fmt(a[1])}) dan x = {_fmt(b[0])} (y = {_fmt(b[1])}). Nilai y tidak pasti.")
    rows = [["Pernyataan (1)", "Ya" if suff[0] else "Tidak", why(sets[0], suff[0])], ["Pernyataan (2)", "Ya" if suff[1] else "Tidak", why(sets[1], suff[1])]]
    rows.append(["Keduanya", "Ya" if suff[2] else "Tidak", "Sudah cukup karena salah satu pernyataan sudah cukup." if want in "ABD" else why(sets[2], suff[2])])
    stem = (f"Tim A terdiri dari {w1} orang dan menyelesaikan suatu pekerjaan dalam {d1} jam. Tim B menyelesaikan pekerjaan yang sama dengan x orang dalam y jam. "
            f"Setiap orang bekerja dengan laju yang sama dan tetap. Berapakah nilai y?")
    extra = f"Hubungan dasarnya: banyak orang × jam = {w1} × {d1} = {w1 * d1}, jadi y = {w1 * d1} ÷ x (makin banyak orang, makin singkat waktunya)."
    return ds_item(qid, stem, t1, t2, want, rows, extra)


def gen_kecukupan(rng, n_items, start=1):
    plan = []
    kinds = [("value", ds_value, 10), ("yesno", ds_yesno, 8), ("prop", ds_prop, 6)]
    for _, fn, cnt in kinds:
        k = cnt * max(1, n_items // 24)
        plan += [(fn, "ABCDE"[i % 5]) for i in range(k)]
    rng.shuffle(plan)
    items = []
    for fn, want in plan:
        items.append(fn(rng, want, f"tiu-kecukupan-{start + len(items):03d}"))
    bodies = set()
    out = []
    for it in items:
        if it["body"] not in bodies:
            bodies.add(it["body"])
            out.append(it)
    return out


# =====================================================================
#  PERBANDINGAN HASIL KALI (pasangan yang jumlahnya sama)
# =====================================================================
KONTEKS = [
    ("kursi", "baris", "kursi tiap baris", "Panitia menata kursi pada beberapa susunan. Setiap susunan ditulis (jumlah baris × jumlah kursi tiap baris)."),
    ("butir telur", "kotak", "butir tiap kotak", "Sebuah toko mengemas telur dalam beberapa pola. Setiap pola ditulis (jumlah kotak × jumlah butir tiap kotak)."),
    ("pohon", "baris", "pohon tiap baris", "Dinas pertamanan menanam pohon dalam beberapa pola. Setiap pola ditulis (jumlah baris × jumlah pohon tiap baris)."),
    ("ubin", "baris", "ubin tiap baris", "Seorang tukang memasang ubin dengan beberapa pola. Setiap pola ditulis (jumlah baris × jumlah ubin tiap baris)."),
    ("buku", "rak", "buku tiap rak", "Sebuah perpustakaan menata buku dalam beberapa pola. Setiap pola ditulis (jumlah rak × jumlah buku tiap rak)."),
]


def gen_kali_setara(rng, n_items, start=1):
    items, seen = [], set()
    for i in range(n_items):
        noun, unit, per, intro = KONTEKS[i % len(KONTEKS)]
        for _ in range(500):
            x, y, z, w = (rng.randint(2, 9) for _ in range(4))
            a, b, c, d = x * y, z * w, x * z, y * w
            if not (10 <= min(a, b, c, d) and max(a, b, c, d) <= 99) or {a, b} == {c, d} or len({a, b, c, d}) < 4:
                continue
            good = ((a, b), (c, d))
            opts = [good]
            tries = 0
            while len(opts) < 5 and tries < 500:
                tries += 1
                p = list(rng.choice([good[0], good[1]]) + rng.choice([good[0], good[1]]))
                # pengecoh: ubah satu faktor sedikit sehingga hasil kali berbeda tipis
                j = rng.randrange(4)
                p[j] += rng.choice([-2, -1, 1, 2])
                if min(p) < 10 or max(p) > 99:
                    continue
                cand = ((p[0], p[1]), (p[2], p[3]))
                if p[0] * p[1] == p[2] * p[3] or cand in opts or cand[::-1] in opts:
                    continue
                if abs(p[0] * p[1] - p[2] * p[3]) / max(p[0] * p[1], p[2] * p[3]) > 0.12:
                    continue
                opts.append(cand)
            if len(opts) < 5 or (a, b, c, d) in seen:
                continue
            seen.add((a, b, c, d))
            break
        else:
            raise RuntimeError("gagal kali_setara")
        texts = [f"{p[0][0]} × {p[0][1]} dan {p[1][0]} × {p[1][1]}" for p in opts]
        correct = texts[0]
        eqs = [p[0][0] * p[0][1] == p[1][0] * p[1][1] for p in opts]
        assert eqs == [True, False, False, False, False]
        body = f"{intro} Pasangan susunan manakah yang menghasilkan jumlah {noun} yang sama?"
        gc = math.gcd

        def explain(L, opts=opts, texts=texts, a=a, b=b, c=c, d=d):
            rows = []
            for t, p in sorted(zip(texts, opts), key=lambda tp: L[tp[0]]):
                l, r = p[0][0] * p[0][1], p[1][0] * p[1][1]
                rows.append([L[t], f"{p[0][0]} × {p[0][1]} = {l}", f"{p[1][0]} × {p[1][1]} = {r}", "Sama" if l == r else f"Beda {abs(l - r)}"])
            g1 = gc(a, c)
            fr1 = f"{a // g1}/{c // g1}"
            g2 = gc(d, b)
            fr2 = f"{d // g2}/{b // g2}"
            return ("**Langkah:** hitung kedua hasil kali pada tiap opsi lalu bandingkan.\n\n" + md_table(["Opsi", "Susunan kiri", "Susunan kanan", "Selisih"], rows) +
                    f"\n\n> **Trik cepat (tanpa mengalikan semuanya):** a × b = c × d berarti a ÷ c = d ÷ b. Untuk pasangan yang benar: {a} ÷ {c} = {fr1} dan {d} ÷ {b} = {fr2}, hasilnya sama. "
                    "Pada pasangan lain pecahannya berbeda. Boleh juga menguraikan ke faktor prima: kedua sisi harus memuat faktor yang sama. Hati-hati, pengecohnya sengaja dibuat selisih tipis sehingga perkiraan kasar tidak cukup.")
        items.append(make_item(f"tiu-kali-{start + i:03d}", "Perbandingan kuantitatif", body, correct, texts[1:], explain, rng, difficulty=3))
    return items


# =====================================================================
#  CERITA BERTAHAP (lebih sulit)
# =====================================================================

def c_sewa(rng):
    for _ in range(300):
        M = rng.choice([350000, 450000, 600000, 700000, 850000, 900000])
        F = rng.choice([200000, 300000, 500000, 750000])
        m1, m2 = rng.choice([(6, 4), (12, 9), (8, 5), (10, 7), (6, 3)])
        if m1 != m2:
            break
    P1, P2 = F + M * m1, F + M * m2
    obj = rng.choice(["sebuah ruko", "sebuah kios", "sebuah ruang kantor bersama"])
    body = (f"Biaya sewa {obj} selama {m1} bulan adalah {rp(P1)}, sudah termasuk biaya administrasi tetap {rp(F)} yang hanya dibayar satu kali. "
            f"Dengan tarif bulanan yang sama, biaya sewa selama {m2} bulan adalah ....")
    naive = Fraction(P1 * m2, m1)
    pool = [rp(M * m2), rp(P1 - (m1 - m2) * M - F) if P1 - (m1 - m2) * M - F > 0 else rp(P2 + M), rp(P2 + M), rp(P2 - M)]
    if naive.denominator == 1:
        pool.insert(0, rp(int(naive)))
    else:
        pool.insert(0, rp(round(naive / 1000) * 1000))
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [["Pisahkan biaya tetap", f"{rp(P1)} {MINUS} {rp(F)}", rp(M * m1)], ["Tarif per bulan", f"{rp(M * m1)} ÷ {m1}", rp(M)],
                                                   [f"Sewa {m2} bulan", f"{rp(M)} × {m2}", rp(M * m2)], ["Tambahkan biaya tetap", f"{rp(M * m2)} + {rp(F)}", f"**{rp(P2)}**"]])
    text = ("**Langkah:** biaya tetap tidak ikut berubah saat lama sewa berubah, jadi pisahkan dulu.\n\n" + tb +
            f"\n\n> **Trik cepat:** jangan langsung membandingkan {m2}/{m1} dari total. Kalau ada biaya tetap, kurangi dulu, hitung bagian yang berubah, lalu tambahkan lagi. "
            f"Cara salah ({m2}/{m1} × {rp(P1)}) akan memberi {rp(int(naive)) if naive.denominator == 1 else 'angka lain'}.")
    return body, rp(P2), pool, text


def c_pakan(rng):
    for _ in range(500):
        n1, d1 = rng.choice([20, 24, 30, 36, 40, 48]), rng.choice([12, 15, 18, 20, 24, 30])
        t = rng.randint(3, d1 - 4)
        dn = rng.choice([4, 6, 8, 10, 12])
        sell = rng.random() < 0.5
        n2 = n1 - dn if sell else n1 + dn
        if n2 <= 0:
            continue
        rem = n1 * (d1 - t)
        if rem % n2 == 0 and rem // n2 != d1 - t:
            break
    days = rem // n2
    # simulasi harian sebagai pemeriksa
    stock = n1 * d1
    stock -= n1 * t
    sim = 0
    while stock >= n2:
        stock -= n2
        sim += 1
    assert sim == days and stock == 0
    kata = "dijual" if sell else "ditambahkan ke kandang"
    body = (f"Persediaan pakan di sebuah peternakan cukup untuk {n1} ekor kambing selama {d1} hari. Setelah {t} hari, {dn} ekor kambing {kata}. "
            f"Sisa pakan akan cukup untuk seluruh kambing selama ... hari berikutnya.")
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [["Total pakan (ekor × hari)", f"{n1} × {d1}", n1 * d1], [f"Terpakai {t} hari pertama", f"{n1} × {t}", n1 * t],
                                                   ["Sisa pakan", f"{n1 * d1} {MINUS} {n1 * t}", rem], ["Jumlah kambing sekarang", f"{n1} {'−' if sell else '+'} {dn}", n2],
                                                   ["Lama sisa pakan", f"{rem} ÷ {n2}", f"**{days} hari**"]])
    text = ("**Langkah:** ukur pakan dalam satuan *ekor-hari* supaya perubahan jumlah kambing mudah dihitung.\n\n" + tb +
            f"\n\n> **Trik cepat:** jangan hanya mengurangi hari ({d1} {MINUS} {t} = {d1 - t}). Jumlah kambing berubah, jadi lama pakan ikut berubah. Gunakan total ekor-hari lalu bagi dengan jumlah ekor yang baru.")
    pool = [f"{d1 - t} hari", f"{Fraction(n1 * d1, n2)} hari" if (n1 * d1) % n2 == 0 else f"{dec(Fraction(n1 * d1, n2))} hari", f"{days + 2} hari", f"{days - 2} hari", f"{days + 4} hari"]
    return body, f"{days} hari", [p for p in pool if not p.startswith("-")], text


def c_terhenti(rng):
    for _ in range(2000):
        w, d = rng.choice([6, 8, 10, 12, 15, 20]), rng.choice([12, 15, 18, 20, 24, 30])
        t, s = rng.randint(3, d // 2), rng.randint(2, 6)
        leave = rng.choice([0, 0, 2])
        left_time = d - t - s
        if left_time <= 0 or w - leave <= 0:
            continue
        rem = w * (d - t)
        need = Fraction(rem, left_time)
        add = need - (w - leave)
        if need.denominator == 1 and add > 0:
            break
    need, add = int(need), int(add)
    # pemeriksa: simulasi hari demi hari
    done = w * t
    total = w * d
    days = 0
    while done < total and days < 1000:
        done += need
        days += 1
    assert days == left_time
    ext = f" Pada saat dilanjutkan, {leave} orang pekerja tidak dapat kembali." if leave else ""
    body = (f"Sebuah proyek direncanakan selesai oleh {w} pekerja dalam {d} hari. Setelah {t} hari bekerja, proyek terhenti selama {s} hari karena cuaca buruk.{ext} "
            "Agar proyek tetap selesai tepat waktu, jumlah pekerja yang harus ditambahkan adalah ... orang.")
    rows = [["Total pekerjaan (orang × hari)", f"{w} × {d}", w * d], [f"Sudah dikerjakan {t} hari", f"{w} × {t}", w * t], ["Sisa pekerjaan", f"{w * d} {MINUS} {w * t}", rem],
            ["Waktu tersisa", f"{d} {MINUS} {t} {MINUS} {s}", f"{left_time} hari"], ["Pekerja yang dibutuhkan", f"{rem} ÷ {left_time}", need]]
    if leave:
        rows.append(["Pekerja yang tersedia", f"{w} {MINUS} {leave}", w - leave])
    rows.append(["**Tambahan**", f"{need} {MINUS} {w - leave}", f"**{add} orang**"])
    text = ("**Langkah:** hitung sisa pekerjaan dalam satuan *orang-hari*, lalu bagi dengan waktu yang tersisa setelah terhenti.\n\n" + md_table(["Langkah", "Hitungan", "Hasil"], rows) +
            f"\n\n> **Trik cepat:** hari berhenti mengurangi waktu, bukan pekerjaan. Jadi sisa pekerjaan tetap {rem} orang-hari, sedangkan waktunya menyusut menjadi {left_time} hari. Jangan lupa mengurangi hasilnya dengan pekerja yang sudah ada.")
    pool = [str(need), str(add + leave), str(add + 2), str(max(1, add - 2)), str(Fraction(w * s, 1) // 1)]
    return body, f"{add} orang", [f"{p} orang" for p in pool], text


def c_dua_tahap(rng):
    for _ in range(3000):
        w, t = rng.choice([4, 6, 8, 10, 12]), rng.choice([3, 4, 5, 6])
        p, q = rng.choice([(1, 3), (2, 5), (3, 8), (1, 4), (2, 7), (3, 10)])
        r = rng.randint(2, 6)
        rate = Fraction(p, q) / (w * t)
        need = Fraction(q - p, q) / (rate * r)
        if need.denominator == 1 and need != w and need > 0:
            break
    need = int(need)
    body = (f"{w} pekerja menyelesaikan {p}/{q} bagian suatu pekerjaan dalam {t} hari. Sisa pekerjaan harus selesai dalam {r} hari berikutnya dengan laju kerja tiap pekerja yang sama. "
            "Jumlah pekerja yang dibutuhkan pada tahap kedua adalah ... orang.")
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [["Pekerjaan tahap 1 (orang-hari)", f"{w} × {t}", f"{w * t} orang-hari untuk {p}/{q} bagian"],
                                                   ["Seluruh pekerjaan", f"{w * t} ÷ ({p}/{q})", f"{Fraction(w * t * q, p)} orang-hari"],
                                                   ["Sisa pekerjaan", f"{Fraction(w * t * q, p)} × {q - p}/{q}", f"{Fraction(w * t * (q - p), p)} orang-hari"],
                                                   ["Pekerja tahap 2", f"{Fraction(w * t * (q - p), p)} ÷ {r}", f"**{need} orang**"]])
    text = ("**Langkah:** ubah semuanya ke *orang-hari*. Dari tahap pertama kita tahu berapa orang-hari yang setara dengan sebagian pekerjaan.\n\n" + tb +
            "\n\n> **Trik cepat:** kalau pekerjaan dinyatakan dalam pecahan, cari dulu nilai 1 bagian utuh dalam orang-hari, lalu kalikan dengan pecahan sisanya.")
    pool = [w, need + 2, max(1, need - 2), Fraction(w * (q - p) * t, p * r * 1) // 1 + 1, w + r]
    return body, f"{need} orang", [f"{x} orang" for x in pool], text


def c_jam(rng):
    for _ in range(3000):
        w1, h1, d1 = rng.choice([6, 8, 10, 12]), rng.choice([6, 8]), rng.choice([12, 15, 18, 20])
        w2, h2 = rng.choice([4, 5, 9, 10, 12, 15, 16]), rng.choice([4, 5, 6, 8, 10])
        d2 = Fraction(w1 * h1 * d1, w2 * h2)
        if d2.denominator == 1 and d2 != d1:
            break
    d2 = int(d2)
    body = (f"Sebuah pabrik dapat menyelesaikan satu pesanan dengan {w1} pekerja yang bekerja {h1} jam per hari dalam {d1} hari. "
            f"Jika pesanan yang sama dikerjakan {w2} pekerja dengan {h2} jam per hari, pesanan selesai dalam ... hari.")
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [["Total jam kerja orang", f"{w1} × {h1} × {d1}", w1 * h1 * d1], ["Jam kerja orang per hari yang baru", f"{w2} × {h2}", w2 * h2], ["Lama pengerjaan", f"{w1 * h1 * d1} ÷ {w2 * h2}", f"**{d2} hari**"]])
    text = ("**Langkah:** semua faktor (orang, jam per hari, hari) saling berbalik nilai, jadi hasil kali ketiganya tetap.\n\n" + tb +
            "\n\n> **Trik cepat:** jangan hanya membandingkan jumlah pekerja. Jam kerja per hari juga berubah. Hitung total *jam kerja orang* lalu bagi dengan kapasitas baru per hari.")
    pool = [Fraction(w1 * d1, w2), Fraction(w1 * h1 * d1, w2 * h1), d2 + 2, max(1, d2 - 2), d2 + 4]
    return body, f"{d2} hari", [f"{dec(x)} hari" for x in pool], text


def gen_cerita_lanjut(rng, n_items, start=1):
    fns = [c_sewa, c_sewa, c_pakan, c_pakan, c_pakan, c_terhenti, c_terhenti, c_terhenti, c_dua_tahap, c_dua_tahap, c_jam, c_jam]
    plan = (fns * (n_items // len(fns) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    for fn in plan:
        for _ in range(100):
            body, ans, pool, text = fn(rng)
            if body not in seen:
                seen.add(body)
                break
        items.append(make_item(f"tiu-ceritalanjut-{start + len(items):03d}", "Soal cerita", body, ans, pool, lambda L, text=text: text, rng, difficulty=3))
    return items
