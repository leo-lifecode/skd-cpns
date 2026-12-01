"""Generator TIU numerik bagian 1: deret angka dan berhitung."""
import math
from fractions import Fraction

from .common import MINUS, dec, fr, idn, make_item, md_table, signed

# =====================================================================
#  DERET ANGKA
# =====================================================================


def predictions(terms):
    """Semua keluarga pola yang cocok dengan seluruh suku, beserta tebakan suku berikutnya.
    Dipakai untuk memastikan setiap deret hanya punya satu jawaban yang masuk akal."""
    out = {}
    n = len(terms)
    d1 = [b - a for a, b in zip(terms, terms[1:])]
    if len(set(d1)) == 1:
        out["arit"] = terms[-1] + d1[0]
    if all(t != 0 for t in terms):
        rs = {Fraction(b, a) for a, b in zip(terms, terms[1:])}
        if len(rs) == 1:
            p = terms[-1] * rs.pop()
            if p.denominator == 1:
                out["geom"] = int(p)
    d2 = [b - a for a, b in zip(d1, d1[1:])]
    if len(d2) >= 2 and len(set(d2)) == 1 and d2[0] != 0:
        out["kuad"] = terms[-1] + d1[-1] + d2[0]
    if n >= 5 and all(terms[i] == terms[i - 1] + terms[i - 2] for i in range(2, n)):
        out["fib"] = terms[-1] + terms[-2]

    def arith(s):
        ds = {b - a for a, b in zip(s, s[1:])}
        return ds.pop() if len(ds) == 1 else None

    odd, even = terms[0::2], terms[1::2]
    if len(odd) >= 3 and len(even) >= 3:
        do, de = arith(odd), arith(even)
        if do is not None and de is not None:
            out["selang"] = (odd[-1] + do) if n % 2 == 0 else (even[-1] + de)
    if n >= 5 and terms[0] != 0 and terms[1] != 0:
        m = Fraction(terms[1], terms[0])
        k = terms[2] - terms[1]
        if m.denominator == 1 and m > 1:
            m = int(m)
            if all((terms[i + 1] == terms[i] * m) if i % 2 == 0 else (terms[i + 1] == terms[i] + k) for i in range(n - 1)):
                out["altop_mk"] = terms[-1] * m if (n - 1) % 2 == 0 else terms[-1] + k
        k = terms[1] - terms[0]
        m = Fraction(terms[2], terms[1])
        if m.denominator == 1 and m > 1:
            m = int(m)
            if all((terms[i + 1] == terms[i] + k) if i % 2 == 0 else (terms[i + 1] == terms[i] * m) for i in range(n - 1)):
                out["altop_km"] = terms[-1] + k if (n - 1) % 2 == 0 else terms[-1] * m
    for p, name in ((2, "kuadrat"), (3, "kubik")):
        for i0 in range(1, 8):
            c = terms[0] - i0**p
            if all(terms[j] == (i0 + j) ** p + c for j in range(n)):
                out[name] = (i0 + n) ** p + c
    return out


def _ok(terms, ans, kind):
    pr = predictions(terms)
    return kind in pr and all(v == ans for v in pr.values())


def _seq(terms):
    return ", ".join(str(t) for t in terms) + ", ..."


def d_arit(rng):
    d = rng.choice([3, 4, 5, 6, 7, 8, 9, 11, 12, 13])
    neg = rng.random() < 0.3
    step = -d if neg else d
    a = rng.randint(70, 130) if neg else rng.randint(4, 40)
    terms = [a + step * i for i in range(6)]
    ans = a + step * 6
    sg = signed(step)
    tb = md_table(["Suku"] + terms + ["?"], [["Selisih", ""] + [sg] * 5 + [f"**{sg}**"]])
    text = (
        "**Langkah:**\n1. Hitung selisih tiap dua suku yang berdekatan.\n\n" + tb +
        f"\n\n2. Selisihnya selalu {sg}, jadi ini deret aritmetika (naik atau turun dengan angka tetap).\n"
        f"3. Suku berikutnya = {terms[-1]} {sg[0]} {abs(step)} = **{ans}**.\n\n"
        f"> **Trik cepat:** kalau dua selisih pertama sama, langsung percaya pola tetap. Kamu bahkan bisa melompat: "
        f"suku ke-7 = {a} + 6 × ({idn(step)}) = {ans}."
    )
    pool = [terms[-1], ans + step, ans + 1, ans - 1, ans + 2]
    return terms, ans, "arit", text, pool, 1


def d_geom(rng):
    r = rng.choice([2, 3, 4])
    a = rng.choice([1, 2]) if r == 4 else rng.choice([1, 2, 3, 4, 5])
    terms = [a * r**i for i in range(5)]
    ans = a * r**5
    tb = md_table(["Suku"] + terms + ["?"], [["Dibagi suku sebelumnya", ""] + [str(r)] * 4 + [f"**{r}**"]])
    text = (
        "**Langkah:**\n1. Angkanya naik cepat, jadi coba bagi tiap suku dengan suku sebelumnya.\n\n" + tb +
        f"\n\n2. Hasil baginya selalu {r}, artinya deret ini dikalikan {r} terus-menerus (deret geometri).\n"
        f"3. Suku berikutnya = {terms[-1]} × {r} = **{ans}**.\n\n"
        "> **Trik cepat:** kalau selisih antarsuku ikut membesar sangat cepat (mis. 4, 12, 36, ...), curigai perkalian, "
        "bukan penjumlahan."
    )
    pool = [terms[-1] + (terms[-1] - terms[-2]), terms[-1] * (r + 1), ans - r, ans + r, ans + a]
    return terms, ans, "geom", text, pool, 1


def d_kuad(rng):
    D2 = rng.choice([1, 2, 3, 4, 6])
    d0 = rng.randint(1, 7)
    s = rng.randint(1, 15)
    diffs = [d0 + i * D2 for i in range(6)]
    terms = [s]
    for i in range(5):
        terms.append(terms[-1] + diffs[i])
    ans = terms[-1] + diffs[5]
    tb = md_table(
        ["Suku"] + terms + ["?"],
        [["Naik", ""] + diffs[:5] + [f"**{diffs[5]}**"], ["Naik lagi", "", ""] + [D2] * 4 + [f"**{D2}**"]],
    )
    text = (
        "**Langkah:**\n1. Hitung selisih antarsuku. Ternyata selisihnya tidak tetap, tetapi berubah.\n"
        "2. Hitung lagi selisih dari selisih itu.\n\n" + tb +
        f"\n\n3. Selisih tingkat dua selalu {D2}, jadi selisih berikutnya = {diffs[4]} + {D2} = {diffs[5]}.\n"
        f"4. Suku berikutnya = {terms[-1]} + {diffs[5]} = **{ans}**.\n\n"
        "> **Trik cepat:** kalau selisihnya berubah dengan teratur, jangan berhenti di satu tingkat. "
        "Hitung selisih dari selisih sampai ketemu angka yang tetap."
    )
    pool = [terms[-1] + diffs[4], ans + D2, ans + 1, ans - 1, ans - D2]
    return terms, ans, "kuad", text, pool, 2


def d_selang(rng):
    d1 = rng.choice([2, 3, 4, 5, 6])
    d2 = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    a = rng.randint(2, 20)
    b = rng.randint(30, 60) if d2 < 0 else rng.randint(5, 30)
    odd = [a + d1 * i for i in range(4)]
    even = [b + d2 * i for i in range(4)]
    terms = [odd[0], even[0], odd[1], even[1], odd[2], even[2], odd[3]]
    ans = even[3]
    tb = md_table(
        ["Deret", "Suku-sukunya", "Selisih"],
        [
            ["Posisi ganjil (ke-1, 3, 5, 7)", ", ".join(map(str, odd)), signed(d1)],
            ["Posisi genap (ke-2, 4, 6, 8)", ", ".join(map(str, even[:3])) + ", **?**", signed(d2)],
        ],
    )
    text = (
        "**Langkah:**\n1. Angkanya tidak punya pola tunggal, jadi pisahkan suku di posisi ganjil dan genap.\n\n" + tb +
        f"\n\n2. Suku ke-8 berada di posisi genap, sehingga mengikuti deret genap: {even[2]} {signed(d2)[0]} {abs(d2)} = **{ans}**."
        "\n\n> **Trik cepat:** kalau angka naik-turun bergantian atau selisihnya acak-acakan, langsung coba pisahkan "
        "dua deret yang berselang-seling."
    )
    pool = [odd[3] + d1, even[2], ans + abs(d2), ans - abs(d2), terms[-1] + (terms[-1] - terms[-2])]
    return terms, ans, "selang", text, pool, 2


def d_fib(rng):
    a, b = rng.randint(1, 5), rng.randint(2, 7)
    terms = [a, b]
    while len(terms) < 6:
        terms.append(terms[-1] + terms[-2])
    ans = terms[-1] + terms[-2]
    lines = "\n".join(f"- {terms[i-2]} + {terms[i-1]} = {terms[i]}" for i in range(2, 6))
    text = (
        "**Langkah:**\n1. Selisihnya tidak beraturan, jadi coba jumlahkan dua suku berurutan.\n\n" + lines +
        f"\n\n2. Tiap suku ternyata jumlah dua suku sebelumnya. Suku berikutnya = {terms[-2]} + {terms[-1]} = **{ans}**.\n\n"
        "> **Trik cepat:** kalau tiga suku pertama memenuhi suku3 = suku1 + suku2, curigai pola Fibonacci. "
        "Cukup uji satu atau dua suku lagi."
    )
    pool = [terms[-1] + (terms[-1] - terms[-2]), ans + 1, ans - 1, terms[-1] * 2, ans + terms[-2]]
    return terms, ans, "fib", text, pool, 2


def d_altop(rng):
    m = rng.choice([2, 3])
    k = rng.randint(1, 9)
    s = rng.randint(1, 6)
    order = rng.choice(["mk", "km"])
    terms = [s]
    ops = []
    for i in range(6):
        mult = (order == "mk") == (i % 2 == 0)
        ops.append(("×", m) if mult else ("+", k))
        terms.append(terms[-1] * m if mult else terms[-1] + k)
    ans = terms[-1]
    terms = terms[:-1]
    lines = "\n".join(f"- {terms[i]} {ops[i][0]} {ops[i][1]} = {terms[i+1]}" for i in range(5))
    nxt = ops[5]
    wrong_op = terms[-1] + k if nxt[0] == "×" else terms[-1] * m
    text = (
        "**Langkah:**\n1. Selisihnya tidak tetap dan rasionya juga tidak tetap, jadi coba dua operasi yang bergantian.\n\n" + lines +
        f"\n\n2. Polanya bergantian: kali {m}, lalu tambah {k} (atau sebaliknya). Operasi berikutnya adalah {nxt[0]} {nxt[1]}.\n"
        f"3. {terms[-1]} {nxt[0]} {nxt[1]} = **{ans}**.\n\n"
        "> **Trik cepat:** kalau ada perkalian dan penambahan yang bergantian, tuliskan operasi di antara dua suku. "
        "Dua operasi pertama biasanya cukup untuk menebak pola."
    )
    pool = [wrong_op, ans + 1, ans - 1, terms[-1] * m + k, terms[-1] + 2 * k]
    return terms, ans, "altop_" + order, text, pool, 3


def d_pangkat(rng, p):
    while True:
        c = rng.randint(-3, 9)
        i0 = rng.choice([1, 2, 3])
        terms = [(i0 + j) ** p + c for j in range(5)]
        if terms[0] > 0:
            break
    ans = (i0 + 5) ** p + c
    ns = [i0 + j for j in range(6)]
    lab = "n²" if p == 2 else "n³"
    cs = f"+ {c}" if c >= 0 else f"{MINUS} {abs(c)}"
    tb = md_table(
        ["n"] + ns,
        [[lab] + [n**p for n in ns], ["Suku"] + terms + [f"**{ans}**"]],
    )
    text = (
        f"**Langkah:**\n1. Suku-sukunya dekat dengan bilangan {'kuadrat' if p == 2 else 'kubik'}, jadi bandingkan dengan {lab}.\n\n" + tb +
        f"\n\n2. Setiap suku = {lab} {cs}. Untuk n = {ns[-1]}: {ns[-1]**p} {cs.replace('+ ', '+ ').replace(MINUS + ' ', MINUS + ' ')} = **{ans}**.\n\n"
        f"> **Trik cepat:** hafalkan {'kuadrat 1 sampai 15' if p == 2 else 'kubik 1 sampai 10'}. "
        "Begitu melihat angka seperti ini, bandingkan dulu dengan daftar itu sebelum menghitung selisih."
    )
    pool = [terms[-1], (i0 + 6) ** p + c, ans + 1, ans - 1, (i0 + 5) ** p + c + 2]
    return terms, ans, "kuadrat" if p == 2 else "kubik", text, pool, 2


DERET_PLAN = ["arit"] * 2 + ["geom"] * 2 + ["kuad"] * 3 + ["selang"] * 3 + ["fib"] * 2 + ["altop"] * 2 + ["kuadrat", "kubik"]


def gen_deret(rng, n_items, start=1):
    plan = (DERET_PLAN * (n_items // len(DERET_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    for t in plan:
        for _ in range(300):
            if t == "arit":
                terms, ans, kind, text, pool, diff = d_arit(rng)
            elif t == "geom":
                terms, ans, kind, text, pool, diff = d_geom(rng)
            elif t == "kuad":
                terms, ans, kind, text, pool, diff = d_kuad(rng)
            elif t == "selang":
                terms, ans, kind, text, pool, diff = d_selang(rng)
            elif t == "fib":
                terms, ans, kind, text, pool, diff = d_fib(rng)
            elif t == "altop":
                terms, ans, kind, text, pool, diff = d_altop(rng)
            elif t == "kuadrat":
                terms, ans, kind, text, pool, diff = d_pangkat(rng, 2)
            else:
                terms, ans, kind, text, pool, diff = d_pangkat(rng, 3)
            key = tuple(terms)
            if key in seen or not _ok(terms, ans, kind):
                continue
            seen.add(key)
            break
        else:
            raise RuntimeError("gagal membuat deret " + t)
        body = f"Tentukan angka berikutnya dari deret berikut: {_seq(terms)}"
        qid = f"tiu-deret-{start + len(items):03d}"
        pool = list(pool) + [ans + k for k in (2, -2, 3, -3, 5, -5, 10, -10, 12, -12)]
        pool = [x for x in pool if x > 0 or ans <= 0]
        items.append(make_item(qid, "Deret angka", body, str(ans), [str(x) for x in pool], lambda L, text=text: text, rng, difficulty=diff))
    return items


# =====================================================================
#  BERHITUNG
# =====================================================================

def _persen_cara(p, n, v):
    parts = f"{p // 10} × {n // 10}"
    if p % 10 == 5:
        parts += f" + {n // 20}"
    base = f"{p // 10} × 10%" + (" + 5%" if p % 10 == 5 else "")
    return f"{p}% = {base} → {parts} = {v}"


def b_persen(rng, minus):
    nums = [40, 60, 80, 120, 160, 200, 240, 300, 360, 400, 480]
    ps = [5, 10, 15, 20, 25, 30, 35, 40, 45, 60, 75]
    while True:
        p1, p2 = rng.sample(ps, 2)
        n1, n2 = rng.choice(nums), rng.choice(nums)
        v1, v2 = p1 * n1 // 100, p2 * n2 // 100
        if p1 * n1 % 100 or p2 * n2 % 100 or v1 == v2:
            continue
        if minus and v1 < v2:
            p1, p2, n1, n2, v1, v2 = p2, p1, n2, n1, v2, v1
        break
    ans = v1 - v2 if minus else v1 + v2
    sym = MINUS if minus else "+"
    body = f"Hasil dari {p1}% dari {n1} {sym} {p2}% dari {n2} adalah ...."
    tb = md_table(["Bagian", "Cara cepat (10% = geser koma, 5% = setengahnya)", "Hasil"],
                  [[f"{p1}% dari {n1}", _persen_cara(p1, n1, v1), v1], [f"{p2}% dari {n2}", _persen_cara(p2, n2, v2), v2]])
    text = (
        "**Langkah:**\n1. Hitung masing-masing persen dulu, lalu gabungkan.\n\n" + tb +
        f"\n\n2. {v1} {sym} {v2} = **{ans}**.\n\n"
        "> **Trik cepat:** 10% dari suatu bilangan cukup menggeser koma satu angka ke kiri. "
        "5% adalah setengah dari 10%, dan 1% menggeser dua angka. Semua persen kelipatan 5 bisa dirakit dari dua potongan itu."
    )
    wrong_mix = (p1 + p2) * (n1 + n2) // 100 if not minus else (p1 - p2) * (n1 - n2) // 100
    pool = [v1 - v2 if not minus else v1 + v2, wrong_mix, ans + 10, ans - 10, ans * 10]
    return body, str(ans), [str(x) for x in pool], text, 1


def b_pecahan(rng):
    dens = [2, 3, 4, 6, 8, 12]
    while True:
        bs = [rng.choice(dens) for _ in range(3)]
        if len(set(bs)) < 3:
            continue
        a = [rng.randint(1, b - 1) for b in bs]
        s1 = rng.choice([1, -1])
        coefs = [1, s1, -s1]
        fracs = [Fraction(x, y) for x, y in zip(a, bs)]
        total = sum(c * f for c, f in zip(coefs, fracs))
        L = math.lcm(*bs)
        if total <= 0 or total.denominator > 12 or L > 24 or total == 1:
            continue
        break
    sym = {1: "+", -1: MINUS}
    expr = f"{a[0]}/{bs[0]} {sym[coefs[1]]} {a[1]}/{bs[1]} {sym[coefs[2]]} {a[2]}/{bs[2]}"
    body = f"Hasil dari {expr} adalah ...."
    rows = []
    nums = []
    for c, x, y in zip(coefs, a, bs):
        top = x * (L // y)
        nums.append(c * top)
        rows.append([f"{sym[c]} {x}/{y}", f"{L} ÷ {y} = {L // y}, lalu {x} × {L // y}", f"{top}/{L}"])
    tb = md_table(["Pecahan", "Disamakan penyebutnya (KPK = " + str(L) + ")", "Menjadi"], rows)
    sum_expr = " ".join(f"{sym[c]} {abs(n)}" for c, n in zip(coefs, nums)).lstrip("+ ").strip()
    ans = fr(total)
    text = (
        f"**Langkah:**\n1. Samakan penyebut dengan KPK dari {', '.join(map(str, bs))}, yaitu {L}.\n\n" + tb +
        f"\n\n2. Jumlahkan pembilangnya: {sum_expr} = {sum(nums)}, jadi hasilnya {sum(nums)}/{L}.\n"
        f"3. Sederhanakan: **{ans}**.\n\n"
        "> **Trik cepat:** mulai dari penyebut terbesar. Kelipatannya sering sudah mencakup penyebut yang lain "
        "(12 habis dibagi 2, 3, 4, dan 6), jadi KPK langsung ketemu tanpa faktorisasi."
    )
    naive_den = sum(coefs[i] * bs[i] for i in range(3))
    naive = None
    top = sum(c * x for c, x in zip(coefs, a))
    if naive_den > 0:
        naive = fr(Fraction(top, naive_den))
    pool = [naive or fr(total + Fraction(1, L)), fr(total + Fraction(1, L)), fr(total - Fraction(1, L)) if total > Fraction(1, L) else fr(total + Fraction(2, L)),
            fr(total + Fraction(2, L)), fr(total * 2), fr(total + Fraction(3, L)), fr(total + Fraction(1, 2)), fr(total + Fraction(1, 3))]
    return body, ans, pool, text, 2


def b_near100(rng):
    a = rng.choice([96, 97, 98, 99])
    b = rng.randint(7, 19)
    s = 100 - a
    ans = a * b
    body = f"Hasil dari {a} × {b} adalah ...."
    tb = md_table(["Langkah", "Hitungan", "Hasil"],
                  [[f"Ubah {a}", f"100 {MINUS} {s}", ""], ["Kalikan 100 dulu", f"100 × {b}", 100 * b],
                   [f"Kurangi {s} × {b}", f"{s} × {b}", s * b], ["Selisihnya", f"{100 * b} {MINUS} {s * b}", f"**{ans}**"]])
    text = (
        "**Langkah:**\n\n" + tb +
        f"\n\n> **Trik cepat:** bilangan dekat 100 lebih mudah dikerjakan sebagai (100 {MINUS} selisih). "
        f"Jadi {a} × {b} = ({100} × {b}) {MINUS} ({s} × {b}) = {ans}. Cara yang sama berlaku untuk 99, 98, bahkan 101 atau 102 (tinggal ditambah)."
    )
    pool = [100 * b - s, ans + 10, ans - 10, ans + b, ans - b]
    return body, str(ans), [str(x) for x in pool], text, 1


def b_square5(rng):
    n = rng.choice([15, 25, 35, 45, 55, 65, 75, 85, 95])
    t = n // 10
    ans = n * n
    body = f"Hasil dari {n}² adalah ...."
    tb = md_table(["Langkah", "Hitungan", "Hasil"],
                  [["Angka puluhan", f"{t}", t], ["Kalikan dengan angka berikutnya", f"{t} × {t + 1}", t * (t + 1)],
                   ["Tulis 25 di belakangnya", f"{t * (t + 1)} lalu 25", f"**{ans}**"]])
    text = (
        "**Langkah:**\n\n" + tb +
        f"\n\n> **Trik cepat:** bilangan berakhiran 5 dikuadratkan dengan rumus (puluhan × (puluhan + 1)) lalu tempelkan 25. "
        f"Untuk {n}²: {t} × {t + 1} = {t * (t + 1)}, tempel 25 menjadi {ans}. Cek: {n} × {n} = {ans}."
    )
    pool = [t * t * 100 + 25, ans + 100, ans - 100, ans + 50, ans - 50]
    return body, str(ans), [str(x) for x in pool], text, 1


def b_times11(rng):
    carry = rng.random() < 0.5
    while True:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        if (a + b >= 10) == carry:
            break
    x = 10 * a + b
    ans = x * 11
    body = f"Hasil dari {x} × 11 adalah ...."
    mid = a + b
    tb = md_table(["Angka depan", "Jumlah dua angka", "Angka belakang"], [[a, f"{a} + {b} = {mid}", b]])
    if carry:
        how = f"Jumlah dua angka = {mid} lebih dari 9, jadi angka 1-nya dibawa ke depan: {a}+1 = {a + 1}, tulis {mid - 10}, lalu {b}. Hasil: {ans}."
    else:
        how = f"Tulis berurutan: {a}, {mid}, {b} menjadi {ans}."
    text = (
        "**Langkah:**\n\n" + tb + f"\n\n{how}\n\n"
        "> **Trik cepat:** untuk bilangan dua angka × 11, pisahkan kedua angkanya lalu selipkan jumlahnya di tengah. "
        "Kalau jumlahnya 10 atau lebih, bawa angka puluhannya ke angka depan."
    )
    pool = [int(f"{a}{mid}{b}") if carry else ans + 10, ans + 10, ans - 10, ans + 11, ans - 11, ans + 1]
    return body, str(ans), [str(p) for p in pool], text, 1


def b_times25(rng):
    n = rng.choice(range(24, 100, 4))
    ans = n * 25
    body = f"Hasil dari {n} × 25 adalah ...."
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [[f"Bagi {n} dengan 4", f"{n} ÷ 4", n // 4], ["Kalikan 100", f"{n // 4} × 100", f"**{ans}**"]])
    text = (
        "**Langkah:**\n\n" + tb +
        "\n\n> **Trik cepat:** 25 = 100 ÷ 4. Jadi mengalikan dengan 25 sama dengan membagi 4 lalu mengalikan 100. "
        "Cara serupa: × 5 = bagi 2 lalu × 10, dan × 50 = bagi 2 lalu × 100."
    )
    pool = [(n // 2) * 100, ans + 25, ans - 25, ans + 100, ans - 100]
    return body, str(ans), [str(p) for p in pool], text, 1


def b_campur(rng, kurung):
    while True:
        a = rng.randint(10, 60)
        b, c = rng.randint(3, 9), rng.randint(3, 9)
        e = rng.choice([2, 3, 4, 5, 6])
        d = e * rng.randint(3, 12)
        if kurung:
            val = a * (b + c) - d // e
            if val > 0 and b != c:
                break
        else:
            val = a + b * c - d // e
            if val > 0:
                break
    if kurung:
        expr = f"{a} × ({b} + {c}) {MINUS} {d} ÷ {e}"
        rows = [["Kurung dulu", f"{b} + {c}", b + c], ["Kali dan bagi (dari kiri)", f"{a} × {b + c} dan {d} ÷ {e}", f"{a * (b + c)} dan {d // e}"],
                ["Kurangi", f"{a * (b + c)} {MINUS} {d // e}", f"**{val}**"]]
        wrong1 = a * b + c - d // e
        wrong2 = Fraction(a * (b + c) - d, e)
    else:
        expr = f"{a} + {b} × {c} {MINUS} {d} ÷ {e}"
        rows = [["Kali dan bagi dulu", f"{b} × {c} dan {d} ÷ {e}", f"{b * c} dan {d // e}"], ["Lalu tambah dan kurang", f"{a} + {b * c} {MINUS} {d // e}", f"**{val}**"]]
        wrong1 = (a + b) * c - d // e
        wrong2 = Fraction((a + b) * c - d, e)
    body = f"Hasil dari {expr} adalah ...."
    text = (
        "**Langkah:** ikuti urutan operasi.\n\n" + md_table(["Tahap", "Hitungan", "Hasil"], rows) +
        "\n\n> **Trik cepat:** urutannya kurung, lalu × dan ÷ dari kiri ke kanan, baru + dan {m}. "
        "Kesalahan paling umum adalah menghitung dari kiri ke kanan tanpa memedulikan urutan itu.".replace("{m}", MINUS)
    )
    pool = [dec(wrong2), str(wrong1), str(val + 10), str(val - 10), str(val + 1)]
    return body, str(val), pool, text, 2


def b_akar(rng):
    while True:
        x = rng.randint(23, 39)
        if x % 10 not in (0, 5):
            break
    y = rng.randint(3, 9)
    N, M = x * x, y**3
    u = x % 10
    comp = 10 - u
    t = x // 10
    alt = t * 10 + comp
    mid = (t * 10 + 5) ** 2
    pick = "lebih besar" if N > mid else "lebih kecil"
    big = max(u, comp)
    small = min(u, comp)
    chosen = big if N > mid else small
    assert t * 10 + chosen == x
    body = f"Hasil dari √{N} + ∛{M} adalah ...."
    tb = md_table(["Angka terakhir bilangan kuadrat", "Angka terakhir akarnya"],
                  [["1", "1 atau 9"], ["4", "2 atau 8"], ["5", "5"], ["6", "4 atau 6"], ["9", "3 atau 7"], ["0", "0"]])
    text = (
        f"**Langkah:**\n1. Cari √{N}. {t * 10}² = {(t * 10) ** 2} dan {(t + 1) * 10}² = {((t + 1) * 10) ** 2}, jadi akarnya di antara {t * 10} dan {(t + 1) * 10}, puluhannya {t}.\n"
        f"2. {N} berakhiran {N % 10}, sehingga angka terakhir akarnya {small} atau {big}.\n\n" + tb +
        f"\n\n3. Tentukan dengan pembanding {t * 10 + 5}² = {mid}. {N} {'>' if N > mid else '<'} {mid}, jadi pilih yang {pick}: {t * 10 + chosen}. Jadi √{N} = {x}.\n"
        f"4. ∛{M} = {y} karena {y}³ = {M}.\n5. Jumlah: {x} + {y} = **{x + y}**.\n\n"
        "> **Trik cepat:** akar kuadrat bilangan 3 atau 4 angka bisa ditebak dari dua hal, yaitu puluhan (apit dengan kuadrat kelipatan 10) dan satuan (lihat angka terakhir). "
        "Hafalkan juga kubik 1 sampai 10: 1, 8, 27, 64, 125, 216, 343, 512, 729, 1.000."
    )
    pool = [t * 10 + comp + y, x + y - 1, x + y + 1, x + y + 10, x + y - 10]
    return body, str(x + y), [str(p) for p in pool], text, 2


BERHITUNG_PLAN = ["persen_plus", "persen_min", "persen_plus", "pecahan", "pecahan", "near100", "square5", "times11", "times25", "campur", "campur_k", "akar"]


def gen_berhitung(rng, n_items, start=1):
    plan = (BERHITUNG_PLAN * (n_items // len(BERHITUNG_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    fn = {
        "persen_plus": lambda: b_persen(rng, False), "persen_min": lambda: b_persen(rng, True), "pecahan": lambda: b_pecahan(rng),
        "near100": lambda: b_near100(rng), "square5": lambda: b_square5(rng), "times11": lambda: b_times11(rng),
        "times25": lambda: b_times25(rng), "campur": lambda: b_campur(rng, False), "campur_k": lambda: b_campur(rng, True), "akar": lambda: b_akar(rng),
    }
    for t in plan:
        for _ in range(300):
            body, ans, pool, text, diff = fn[t]()
            if body not in seen:
                seen.add(body)
                break
        else:
            raise RuntimeError("gagal membuat berhitung " + t)
        qid = f"tiu-hitung-{start + len(items):03d}"
        if ans.lstrip(MINUS).isdigit():
            a_int = int(ans.replace(MINUS, "-"))
            pool = list(pool) + [str(a_int + k) for k in (2, -2, 3, -3, 5, -5, 10, -10, 20, -20) if a_int + k > 0]
        items.append(make_item(qid, "Berhitung", body, ans, pool, lambda L, text=text: text, rng, difficulty=diff))
    return items
