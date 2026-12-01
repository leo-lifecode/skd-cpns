"""Generator TIU numerik bagian 2: perbandingan kuantitatif (2-3 data) dan soal cerita."""
import itertools
import math
from fractions import Fraction

from .common import MINUS, dec, fr, idn, make_item, md_table, rp

SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")

# =====================================================================
#  PERBANDINGAN KUANTITATIF
# =====================================================================


class V:
    """Satu data: teks soal, nilai (Fraction bila eksak, float bila akar), cara mengubahnya."""

    def __init__(self, text, value, how, shown=None):
        self.text, self.value, self.how = text, value, how
        self.exact = isinstance(value, Fraction)
        self.f = float(value)
        self.shown = shown if shown is not None else dec(value, 3)


def cmp(a: V, b: V):
    if a.exact and b.exact:
        return (a.value > b.value) - (a.value < b.value)
    if abs(a.f - b.f) < 1e-6:
        return None
    return 1 if a.f > b.f else -1


def e_pct(rng):
    p = rng.choice([10, 12, 15, 20, 25, 30, 35, 40, 45, 60, 75, 80])
    n = rng.choice([40, 50, 60, 80, 120, 150, 160, 200, 240, 250, 300, 360, 400])
    v = Fraction(p * n, 100)
    return V(f"{p}% dari {n}", v, f"{p}/100 × {n}")


def e_fracof(rng):
    a, b = rng.choice([(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (1, 5), (2, 5), (3, 5), (4, 5), (1, 6), (5, 6), (3, 8), (5, 8), (7, 8)])
    n = b * rng.randint(4, 40)
    return V(f"{a}/{b} dari {n}", Fraction(a * n, b), f"{n} ÷ {b} × {a}")


def e_dec(rng):
    d = rng.choice([Fraction(1, 5), Fraction(1, 4), Fraction(7, 20), Fraction(2, 5), Fraction(9, 20), Fraction(3, 5), Fraction(3, 4), Fraction(6, 5), Fraction(3, 2)])
    n = rng.choice([20, 40, 60, 80, 120, 160, 200, 240])
    return V(f"{dec(d)} × {n}", d * n, f"{dec(d)} × {n}")


def e_pow(rng):
    b, k = rng.choice([(2, 7), (2, 8), (2, 9), (2, 10), (3, 4), (3, 5), (3, 6), (4, 4), (4, 5), (5, 3), (5, 4), (6, 3), (10, 3), (7, 3), (9, 3)])
    return V(f"{b}{str(k).translate(SUP)}", Fraction(b**k), f"{b}{str(k).translate(SUP)} = {' × '.join([str(b)] * min(k, 4))}{' ...' if k > 4 else ''} = {b**k}")


def e_sqrt(rng):
    n = rng.choice([40, 45, 50, 60, 70, 75, 80, 90, 150, 200, 300])
    lo = math.isqrt(n)
    return V(f"√{n}", math.sqrt(n), f"{lo}² = {lo * lo} dan {lo + 1}² = {(lo + 1) ** 2}", f"≈ {dec(round(math.sqrt(n), 2), 2)}")


def e_frac(rng):
    b = rng.choice([7, 9, 11, 12, 13, 15, 16, 17])
    a = rng.randint(2, b - 2)
    return V(f"{a}/{b}", Fraction(a, b), f"{a} ÷ {b}")


ALL_E = [e_pct, e_fracof, e_dec, e_pow, e_sqrt, e_frac]


def _fmt_data(vs, names="PQR"):
    return "\n".join(f"- {names[i]} = {v.text}" for i, v in enumerate(vs))


def _tbl(vs, names="PQR"):
    return md_table(["Data", "Cara mengubahnya", "Nilai"], [[f"{names[i]} = {v.text}", v.how, f"**{v.shown}**"] for i, v in enumerate(vs)])


def _sup_kind(vs):
    if any(v.text.startswith("√") for v in vs):
        return "Untuk akar yang tidak bulat, apit dengan dua kuadrat bilangan bulat terdekat lalu bandingkan."
    if any(v.text[-1] in "⁰¹²³⁴⁵⁶⁷⁸⁹" for v in vs):
        return "Untuk bilangan berpangkat, hitung nilainya langsung lalu bandingkan."
    if any("/" in v.text and "dari" not in v.text for v in vs):
        return "Untuk pecahan yang dibandingkan langsung, pakai perkalian silang (a/b lawan c/d, bandingkan a×d dengan b×c)."
    return "Ubah semua data ke bentuk yang sama (bilangan biasa atau desimal), baru bandingkan."


def q_order(rng):
    for _ in range(500):
        gens = rng.sample(ALL_E, 3)
        vs = [g(rng) for g in gens]
        fs = sorted(v.f for v in vs)
        if min(b - a for a, b in zip(fs, fs[1:])) < 0.05 or fs[-1] / max(fs[0], 1e-9) > 6:
            continue
        if any(cmp(a, b) in (None, 0) for a, b in itertools.combinations(vs, 2)):
            continue
        break
    names = "PQR"
    order = sorted(range(3), key=lambda i: -vs[i].f)
    ans = " > ".join(names[i] for i in order)
    perms = [" > ".join(p) for p in itertools.permutations(names)]
    body = f"Perhatikan data berikut.\n\n{_fmt_data(vs)}\n\nUrutan dari yang terbesar ke yang terkecil adalah ...."
    text = (
        "**Langkah:**\n1. Ubah tiap data menjadi bentuk yang mudah dibandingkan.\n\n" + _tbl(vs) +
        f"\n\n2. Urutkan dari yang terbesar: {ans}.\n\n> **Trik cepat:** {_sup_kind(vs)}"
    )
    pool = [p for p in perms if p != ans]
    rng.shuffle(pool)
    return "Perbandingan kuantitatif", body, ans, pool, text, 2


def q_two(rng):
    want = rng.choice([1, -1, 0, 1, -1])
    for _ in range(4000):
        a, b = rng.sample(ALL_E, 2)
        P, Q = a(rng), b(rng)
        c = cmp(P, Q)
        if c is None or c != want:
            continue
        if want != 0 and abs(P.f - Q.f) / max(P.f, Q.f) > 0.4:
            continue
        break
    else:
        return q_two(rng)
    diff = abs(P.value - Q.value) if (P.exact and Q.exact) else None
    rel = {1: "P lebih besar dari Q", -1: "P lebih kecil dari Q", 0: "P sama dengan Q"}
    ans = rel[want]
    wrong_diff = (diff + rng.choice([1, 2, 5])) if diff is not None else Fraction(rng.choice([1, 2, 3]))
    pool = [rel[k] for k in (1, -1, 0) if k != want] + [f"Selisih P dan Q adalah {dec(wrong_diff)}", "P dan Q tidak dapat dibandingkan"]
    body = f"Perhatikan dua nilai berikut.\n\n{_fmt_data([P, Q])}\n\nPernyataan yang benar mengenai P dan Q adalah ...."
    extra = f" Selisihnya {dec(diff)}." if diff is not None and want != 0 else ""
    text = (
        "**Langkah:**\n1. Ubah kedua data ke bentuk yang sama.\n\n" + _tbl([P, Q]) +
        f"\n\n2. {P.shown} dibandingkan {Q.shown}, sehingga **{ans}**.{extra}\n\n> **Trik cepat:** {_sup_kind([P, Q])}"
    )
    return "Perbandingan kuantitatif", body, ans, pool, text, 2


def _int_expr(rng):
    while True:
        e = rng.choice([e_pct, e_fracof])(rng)
        if e.value.denominator == 1 and 8 <= e.value <= 150:
            return e


def q_three(rng):
    for _ in range(2000):
        P, Q = _int_expr(rng), _int_expr(rng)
        p, q = int(P.value), int(Q.value)
        if p == q:
            continue
        rel = rng.choice(["sum", "diff", "double"])
        if rel == "sum":
            r = p + q
        elif rel == "diff":
            r = abs(p - q)
        else:
            r = 2 * p
        if r < 5 or r > 300 or r in (p, q):
            continue
        break
    R = V(f"{r}", Fraction(r), "sudah berupa bilangan biasa")
    names = {"P": p, "Q": q, "R": r}
    stmts = {
        "P + Q = R": p + q == r, "P − Q = R": p - q == r, "Q − P = R": q - p == r,
        "R − P = Q": r - p == q, "R − Q = P": r - q == p, "2P = R": 2 * p == r, "2Q = R": 2 * q == r, "P + R = Q": p + r == q, "Q + R = P": q + r == p,
    }
    true = [s for s, ok in stmts.items() if ok]
    false = [s for s, ok in stmts.items() if not ok]
    ans = rng.choice(true)
    others = [s for s in false]
    rng.shuffle(others)
    pool = others
    # semua pernyataan benar yang lain tidak boleh muncul sebagai opsi (dijamin: pool hanya berisi yang salah)
    body = f"Perhatikan tiga data berikut.\n\n{_fmt_data([P, Q, R])}\n\nHubungan yang benar antara P, Q, dan R adalah ...."
    text = (
        "**Langkah:**\n1. Hitung dulu P dan Q.\n\n" + _tbl([P, Q, R]) +
        f"\n\n2. Uji tiap pernyataan dengan angka: P = {p}, Q = {q}, R = {r}. Yang cocok: **{ans}** (karena {ans.replace('P', str(p)).replace('Q', str(q)).replace('R', str(r))}).\n\n"
        "> **Trik cepat:** setelah semua data jadi bilangan biasa, ujilah pernyataan satu per satu dengan angka, jangan menebak dari bentuk soalnya."
    )
    return "Perbandingan kuantitatif", body, ans, pool, text, 2


def q_skema(rng):
    for _ in range(5000):
        N = rng.choice([300, 400, 500, 600])
        pa, pb = rng.choice([10, 15, 20, 25, 30]), rng.choice([10, 15, 20, 25, 30, 35, 40])
        x = rng.choice([5, 10, 15, 20])
        ma, ka = rng.choice([4, 5, 6, 8, 10]), rng.choice([36, 48, 60])
        mb, kb = rng.choice([4, 5, 6, 8, 10]), rng.choice([36, 48, 60])
        if ka == kb and ma == mb:
            continue
        dpA = Fraction(pa * N, 100)
        priceB = N - Fraction(x * N, 100)
        dpB = Fraction(pb) * priceB / 100
        totA = dpA + Fraction(ma * ka, 10)
        totB = dpB + Fraction(mb * kb, 10)
        d = totA - totB
        if d == 0 or (d * 2).denominator != 1 or abs(d) < 5 or abs(d) > 120:
            continue
        break
    # angsuran dalam juta: ma/10 juta per bulan -> tampilkan sebagai ratusan ribu
    mA, mB = Fraction(ma, 10), Fraction(mb, 10)
    disp = lambda v: dec(v)
    body = (
        f"Harga sebuah rumah adalah Rp{N} juta. Dua skema pembayaran ditawarkan:\n\n"
        f"- **Skema A:** tanpa diskon, uang muka {pa}% dari harga, lalu angsuran Rp{disp(mA)} juta per bulan selama {ka} bulan.\n"
        f"- **Skema B:** diskon {x}% dari harga, uang muka {pb}% dari harga setelah diskon, lalu angsuran Rp{disp(mB)} juta per bulan selama {kb} bulan.\n\n"
        "Pernyataan yang benar mengenai total pembayaran kedua skema adalah ...."
    )
    more = "A" if d > 0 else "B"
    less = "B" if d > 0 else "A"
    ad = abs(d)
    ans = f"Skema {more} lebih mahal Rp{disp(ad)} juta"
    mist_dp = abs(dpA - dpB)
    mist_ins = abs(mA * ka - mB * kb)
    cand = [mist_dp, mist_ins, ad + 10, ad - 5 if ad > 5 else ad + 15, ad * 2]
    wrong_mag = next(c for c in cand if c != ad and c > 0)
    pool = [f"Skema {less} lebih mahal Rp{disp(ad)} juta", f"Skema {more} lebih mahal Rp{disp(wrong_mag)} juta", f"Skema {less} lebih mahal Rp{disp(wrong_mag)} juta", "Kedua skema membayar sama besar"]
    tb = md_table(
        ["Komponen (juta rupiah)", "Skema A", "Skema B"],
        [["Harga yang dipakai", N, f"{N} {MINUS} {disp(Fraction(x * N, 100))} = {disp(priceB)}"],
         ["Uang muka", f"{pa}% × {N} = {disp(dpA)}", f"{pb}% × {disp(priceB)} = {disp(dpB)}"],
         ["Total angsuran", f"{disp(mA)} × {ka} = {disp(mA * ka)}", f"{disp(mB)} × {kb} = {disp(mB * kb)}"],
         ["**Total bayar**", f"**{disp(totA)}**", f"**{disp(totB)}**"]],
    )
    text = (
        "**Langkah:**\n1. Hitung tiap skema: harga yang dipakai, uang muka, lalu total angsuran.\n\n" + tb +
        f"\n\n2. Selisih = {disp(max(totA, totB))} {MINUS} {disp(min(totA, totB))} = **{disp(ad)} juta**, skema {more} lebih mahal.\n\n"
        "> **Trik cepat:** pada soal dengan banyak angka, buat tabel kecil per skema. Jebakan umum adalah membandingkan hanya uang muka atau hanya angsuran, "
        "padahal yang ditanya total keduanya. Uang muka skema B dihitung dari harga setelah diskon."
    )
    return "Perbandingan kuantitatif", body, ans, pool, text, 3


KUANT_PLAN = ["order"] * 5 + ["two"] * 5 + ["three"] * 3 + ["skema"] * 3


def gen_kuantitatif(rng, n_items, start=1):
    plan = (KUANT_PLAN * (n_items // len(KUANT_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    fn = {"order": q_order, "two": q_two, "three": q_three, "skema": q_skema}
    items, seen = [], set()
    for t in plan:
        for _ in range(200):
            kat, body, ans, pool, text, diff = fn[t](rng)
            if body not in seen:
                seen.add(body)
                break
        else:
            raise RuntimeError("gagal membuat kuantitatif " + t)
        qid = f"tiu-kuant-{start + len(items):03d}"
        items.append(make_item(qid, kat, body, ans, pool, lambda L, text=text: text, rng, difficulty=diff))
    return items


# =====================================================================
#  SOAL CERITA
# =====================================================================

def _padn(nums, ans, unit):
    out = list(nums) + [ans + k for k in (1, -1, 2, -2, 3, -3, 5, -5)]
    return [f"{dec(x)} {unit}" for x in out if x > 0]


def c_bertemu(rng):
    v1, v2, t = rng.choice(range(40, 75, 5)), rng.choice(range(30, 65, 5)), rng.randint(2, 5)
    D = (v1 + v2) * t
    assert v1 * t + v2 * t == D
    body = (f"Jarak kota A dan kota B adalah {D} km. Pak Rudi berangkat dari kota A menuju kota B dengan kecepatan {v1} km/jam. "
            f"Pada saat yang sama, Pak Sandi berangkat dari kota B menuju kota A dengan kecepatan {v2} km/jam. Keduanya bertemu setelah ... jam.")
    tb = md_table(["Besaran", "Hitungan", "Hasil"], [["Kecepatan gabungan (berlawanan arah dijumlahkan)", f"{v1} + {v2}", v1 + v2], ["Waktu bertemu", f"{D} ÷ {v1 + v2}", f"**{t} jam**"]])
    text = ("**Langkah:**\n\n" + tb + f"\n\nCek: {v1} × {t} + {v2} × {t} = {v1 * t} + {v2 * t} = {D} km. Cocok dengan jarak kedua kota.\n\n"
            "> **Trik cepat:** dua kendaraan yang saling berhadapan seperti satu kendaraan dengan kecepatan gabungan. "
            "Berlawanan arah, jumlahkan kecepatan. Searah (menyusul), kurangkan.")
    pool = [Fraction(D, v1), Fraction(D, v2), t + 1, t - 1, Fraction(D, abs(v1 - v2)) if v1 != v2 else t + 2]
    return "Soal cerita", body, f"{t} jam", [f"{dec(x)} jam" for x in pool if x > 0] + _padn([], t, "jam"), text, 1


def c_menyusul(rng):
    for _ in range(200):
        vs, g, h = rng.choice([30, 40, 50]), rng.choice([10, 20]), rng.choice([1, 2])
        if (vs * h) % g == 0:
            break
    vf = vs + g
    t = vs * h // g
    assert vs * (t + h) == vf * t
    body = (f"Dimas naik motor dengan kecepatan {vs} km/jam. {h} jam kemudian, Ari menyusul dari tempat yang sama dengan kecepatan {vf} km/jam. "
            "Ari menyusul Dimas setelah ... jam sejak Ari berangkat.")
    tb = md_table(["Besaran", "Hitungan", "Hasil"], [["Jarak Dimas saat Ari berangkat", f"{vs} × {h}", f"{vs * h} km"], ["Selisih kecepatan (searah dikurangkan)", f"{vf} {MINUS} {vs}", f"{g} km/jam"],
                                                    ["Waktu menyusul", f"{vs * h} ÷ {g}", f"**{t} jam**"]])
    text = ("**Langkah:**\n\n" + tb + f"\n\nCek: Dimas menempuh {vs} × {t + h} = {vs * (t + h)} km, Ari menempuh {vf} × {t} = {vf * t} km. Sama, jadi benar.\n\n"
            "> **Trik cepat:** menyusul berarti mengejar jarak awal dengan selisih kecepatan. Waktu = jarak awal ÷ (kecepatan cepat − kecepatan lambat).")
    pool = [Fraction(vs * h, vs + vf), t + h, h, Fraction(vs * h, vf)]
    return "Soal cerita", body, f"{t} jam", [f"{dec(x)} jam" for x in pool if x > 0] + _padn([], t, "jam"), text, 2


def c_rata_pp(rng):
    v1, v2 = rng.choice([(40, 60), (30, 60), (20, 30), (60, 90), (45, 90), (36, 60)])
    avg = Fraction(2 * v1 * v2, v1 + v2)
    L = math.lcm(v1, v2)
    assert avg.denominator == 1 and Fraction(2 * L, Fraction(L, v1) + Fraction(L, v2)) == avg
    avg = int(avg)
    body = (f"Bu Sinta mengendarai mobil dari rumah ke kantor dengan kecepatan rata-rata {v1} km/jam, lalu pulang lewat jalan yang sama dengan kecepatan rata-rata {v2} km/jam. "
            "Kecepatan rata-rata seluruh perjalanan adalah ... km/jam.")
    tb = md_table(["", "Jarak", "Waktu"], [[f"Pergi ({v1} km/jam)", f"{L} km", f"{L} ÷ {v1} = {dec(Fraction(L, v1))} jam"], [f"Pulang ({v2} km/jam)", f"{L} km", f"{L} ÷ {v2} = {dec(Fraction(L, v2))} jam"],
                                   ["**Total**", f"**{2 * L} km**", f"**{dec(Fraction(L, v1) + Fraction(L, v2))} jam**"]])
    text = (f"**Langkah:**\n1. Misalkan jarak sekali jalan = {L} km (kelipatan {v1} dan {v2} supaya waktunya bulat).\n\n" + tb +
            f"\n\n2. Kecepatan rata-rata = jarak total ÷ waktu total = {2 * L} ÷ {dec(Fraction(L, v1) + Fraction(L, v2))} = **{avg} km/jam**.\n\n"
            f"> **Trik cepat:** jangan rata-ratakan kecepatannya ({dec(Fraction(v1 + v2, 2))} adalah jebakan). Pakai rumus pergi-pulang: 2 × v₁ × v₂ ÷ (v₁ + v₂) = 2 × {v1} × {v2} ÷ {v1 + v2} = {avg}.")
    pool = [Fraction(v1 + v2, 2), Fraction(v1 * v2, v1 + v2), avg + 2, avg - 2, avg + 5]
    return "Soal cerita", body, f"{avg} km/jam", [f"{dec(x)} km/jam" for x in pool if x > 0], text, 2


def c_kerja(rng):
    ta, tb_ = rng.choice([(12, 6), (10, 15), (20, 30), (12, 24), (15, 30), (18, 9), (40, 60), (30, 20)])
    t = Fraction(ta * tb_, ta + tb_)
    assert t.denominator == 1 and Fraction(1, ta) + Fraction(1, tb_) == Fraction(1, int(t))
    t = int(t)
    body = (f"Pak Ali dapat mengecat sebuah rumah dalam {ta} hari, sedangkan Pak Budi dapat menyelesaikannya dalam {tb_} hari. "
            "Jika keduanya mengecat bersama-sama, rumah itu selesai dalam ... hari.")
    L = math.lcm(ta, tb_)
    tb = md_table(["Orang", "Waktu sendiri", f"Bagian per hari (anggap rumah = {L} bagian)"], [["Pak Ali", f"{ta} hari", f"{L} ÷ {ta} = {L // ta}"], ["Pak Budi", f"{tb_} hari", f"{L} ÷ {tb_} = {L // tb_}"],
                                                                                       ["**Bersama**", "", f"**{L // ta + L // tb_}** bagian per hari"]])
    text = ("**Langkah:**\n\n" + tb + f"\n\nWaktu bersama = {L} ÷ {L // ta + L // tb_} = **{t} hari**.\n\n"
            f"> **Trik cepat:** untuk dua orang, waktu bersama = (waktu₁ × waktu₂) ÷ (waktu₁ + waktu₂) = {ta} × {tb_} ÷ {ta + tb_} = {t}. "
            "Waktu bersama selalu lebih singkat dari waktu orang yang tercepat.")
    pool = [Fraction(ta + tb_, 2), min(ta, tb_), ta + tb_, t + 1, t - 1, t + 2]
    return "Soal cerita", body, f"{t} hari", [f"{dec(x)} hari" for x in pool if x > 0], text, 2


def c_isi_kuras(rng):
    ta, tb_ = rng.choice([(6, 12), (10, 15), (4, 12), (15, 30), (12, 36), (20, 30)])
    t = Fraction(ta * tb_, tb_ - ta)
    assert t.denominator == 1 and Fraction(1, ta) - Fraction(1, tb_) == Fraction(1, int(t))
    t = int(t)
    body = (f"Keran A dapat mengisi bak kosong hingga penuh dalam {ta} jam. Lubang B dapat menguras bak penuh hingga kosong dalam {tb_} jam. "
            "Jika bak kosong, lalu keran A dan lubang B dibuka bersamaan, bak akan penuh setelah ... jam.")
    L = math.lcm(ta, tb_)
    tb = md_table(["Saluran", "Pengaruh", f"Per jam (bak = {L} bagian)"], [["Keran A", "mengisi (+)", f"+{L // ta}"], ["Lubang B", "menguras (−)", f"{MINUS}{L // tb_}"],
                                                                         ["**Bersih**", "", f"**+{L // ta - L // tb_}** bagian per jam"]])
    text = ("**Langkah:**\n\n" + tb + f"\n\nWaktu penuh = {L} ÷ {L // ta - L // tb_} = **{t} jam**.\n\n"
            "> **Trik cepat:** keran yang mengisi dihitung positif dan yang menguras negatif. Bagian per jam saling mengurangi, bukan menjumlah.")
    pool = [Fraction(ta * tb_, ta + tb_), tb_ - ta, ta + tb_, t + 2, t - 2 if t > 2 else t + 4]
    return "Soal cerita", body, f"{t} jam", [f"{dec(x)} jam" for x in pool if x > 0], text, 3


def c_umur(rng, ask):
    for _ in range(500):
        k, m, t = rng.choice([3, 4, 5]), rng.choice([2, 3]), rng.randint(3, 10)
        if k <= m or ((m - 1) * t) % (k - m):
            continue
        c = (m - 1) * t // (k - m)
        if c >= 5:
            break
    assert k * c + t == m * (c + t)
    f = k * c
    body = f"Umur ayah sekarang {k} kali umur anaknya. {t} tahun lagi, umur ayah menjadi {m} kali umur anaknya. "
    if ask == "ayah":
        body += "Umur ayah sekarang adalah ... tahun."
        ans, pool = f, [c, c + t, f + t, (k - 1) * c, m * (c + t) + t]
    else:
        body += f"Umur anak {t} tahun lagi adalah ... tahun."
        ans, pool = c + t, [c, f, f + t, c + 2 * t, c - 2]
    tb = md_table(["", "Sekarang", f"{t} tahun lagi"], [["Anak", f"x = {c}", f"x + {t} = {c + t}"], ["Ayah", f"{k}x = {f}", f"{k}x + {t} = {f + t}"]])
    text = (f"**Langkah:**\n1. Misalkan umur anak sekarang = x, maka umur ayah = {k}x.\n"
            f"2. {t} tahun lagi: ayah {k}x + {t}, anak x + {t}. Menurut soal: {k}x + {t} = {m}(x + {t}).\n"
            f"3. {k}x + {t} = {m}x + {m * t}, sehingga {k - m}x = {m * t - t}, jadi x = {c}.\n\n" + tb +
            f"\n\nCek: {f + t} ÷ {c + t} = {m}. Cocok. Jawaban yang diminta: **{ans} tahun**.\n\n"
            f"> **Trik cepat:** selisih umur tidak pernah berubah. Selisihnya {k - 1}x sekarang, dan {m - 1}(x + {t}) {t} tahun lagi. "
            f"Samakan keduanya: {k - 1}x = {m - 1}(x + {t}) lalu cari x.")
    return "Soal cerita", body, f"{ans} tahun", [f"{x} tahun" for x in pool if x > 0] + _padn([], ans, "tahun"), text, 3


def c_campuran(rng):
    for _ in range(500):
        c1, c2, c = rng.choice([(20, 50, 40), (10, 40, 30), (30, 60, 50), (25, 75, 50), (20, 60, 30), (10, 50, 20), (15, 45, 35), (20, 80, 50)])
        V1 = rng.choice([10, 15, 20, 24, 30, 40])
        V2 = Fraction(V1 * (c - c1), c2 - c)
        if V2.denominator == 1 and V2 != V1:
            break
    V2 = int(V2)
    assert Fraction(V1 * c1 + V2 * c2, V1 + V2) == c
    zat = rng.choice(["garam", "gula", "asam cuka"])
    body = f"Berapa liter larutan {zat} {c2}% yang harus dicampur dengan {V1} liter larutan {zat} {c1}% agar diperoleh larutan {zat} {c}%?"
    tb = md_table(["Larutan", "Kadar", "Selisih dengan kadar akhir"], [[f"{c1}%", c1, f"{c2} {MINUS} {c} = {c2 - c}"], [f"{c2}%", c2, f"{c} {MINUS} {c1} = {c - c1}"]])
    g = math.gcd(c2 - c, c - c1)
    text = ("**Langkah (garis salib):**\n\n" + tb +
            f"\n\nPerbandingan volume larutan {c1}% : {c2}% = {c2 - c} : {c - c1} = {(c2 - c) // g} : {(c - c1) // g}.\n"
            f"Larutan {c1}% ada {V1} liter, sehingga tiap 1 bagian = {dec(Fraction(V1 * g, c2 - c))} liter. Larutan {c2}% = {(c - c1) // g} × {dec(Fraction(V1 * g, c2 - c))} = **{V2} liter**.\n\n"
            f"Cek: ({V1} × {c1} + {V2} × {c2}) ÷ {V1 + V2} = {V1 * c1 + V2 * c2} ÷ {V1 + V2} = {c}%.\n\n"
            "> **Trik cepat:** kadar akhir selalu berada di antara dua kadar awal, dan lebih dekat ke larutan yang volumenya lebih banyak. "
            "Garis salib membantu: selisih ke seberang itulah perbandingan volumenya.")
    pool = [Fraction(V1 * (c2 - c), c - c1), V1, V1 + V2, V2 + 5, V2 - 5, V2 * 2]
    return "Soal cerita", body, f"{V2} liter", [f"{dec(x)} liter" for x in pool if x > 0], text, 3


def c_untung(rng, mode):
    m, d = rng.choice([(25, 20), (20, 10), (30, 20), (40, 25), (50, 40), (20, 25), (25, 10), (10, 10)])
    net = (Fraction(100 + m, 100) * Fraction(100 - d, 100) - 1) * 100
    if mode == "persen":
        label = "impas (tidak untung dan tidak rugi)" if net == 0 else (f"untung {dec(net)}%" if net > 0 else f"rugi {dec(-net)}%")
        body = (f"Seorang pedagang menaikkan harga beli barang sebesar {m}% untuk menentukan harga label. Karena sepi pembeli, barang dijual dengan diskon {d}% dari harga label. "
                "Hasil penjualan barang tersebut adalah ....")
        naive = m - d
        pool = ["impas (tidak untung dan tidak rugi)", f"untung {naive}%" if naive > 0 else f"rugi {abs(naive)}%", f"untung {m}%", f"rugi {d}%", f"untung {dec(abs(net))}%" if net < 0 else f"rugi {dec(abs(net))}%"]
        lbl_v = Fraction(100 + m)
        sell = lbl_v * (100 - d) / 100
        tb = md_table(["Tahap", "Hitungan", "Hasil"], [["Harga beli (dimisalkan)", "", 100], ["Harga label", f"100 × {100 + m}%", dec(lbl_v)], ["Harga jual", f"{dec(lbl_v)} × {100 - d}%", dec(sell)], ["Selisih dengan harga beli", f"{dec(sell)} {MINUS} 100", f"**{dec(sell - 100)}**"]])
        text = ("**Langkah:**\n\n" + tb + f"\n\nHasilnya **{label}**.\n\n"
                f"> **Trik cepat:** kenaikan dan diskon tidak boleh dikurangkan begitu saja ({m}% {MINUS} {d}% = {m - d}% adalah jebakan) karena dasarnya berbeda. "
                f"Kalikan faktornya: {Fraction(100 + m, 100)} × {Fraction(100 - d, 100)} = {dec(Fraction(100 + m, 100) * Fraction(100 - d, 100), 4)}.")
        return "Soal cerita", body, label, pool, text, 3
    C = rng.choice([200000, 250000, 400000, 500000])
    sell = Fraction(C * (100 + m) * (100 - d), 10000)
    assert sell.denominator == 1
    sell = int(sell)
    body = (f"Harga beli sebuah barang {rp(C)}. Pedagang memasang harga label dengan kenaikan {m}% dari harga beli, lalu memberi diskon {d}% dari harga label. "
            "Harga jual barang tersebut adalah ....")
    lab = C * (100 + m) // 100
    tb = md_table(["Tahap", "Hitungan", "Hasil"], [["Harga label", f"{rp(C)} × {100 + m}%", rp(lab)], ["Harga jual", f"{rp(lab)} × {100 - d}%", f"**{rp(sell)}**"]])
    text = ("**Langkah:**\n\n" + tb +
            f"\n\n> **Trik cepat:** satu kali kalikan faktor gabungan: {rp(C)} × {dec(Fraction(100 + m, 100))} × {dec(Fraction(100 - d, 100))} = {rp(sell)}. "
            "Diskon selalu dihitung dari harga label, bukan dari harga beli.")
    pool = [C * (100 + m - d) // 100, lab, C * (100 - d) // 100, sell + 10000, sell - 10000, sell + 5000]
    return "Soal cerita", body, rp(sell), [rp(x) for x in pool if x > 0], text, 2


def c_gabungan(rng):
    for _ in range(2000):
        n1, n2 = rng.choice([10, 15, 20, 25]), rng.choice([15, 20, 30, 40])
        r1, r2 = rng.randint(60, 90), rng.randint(60, 90)
        if n1 != n2 and r1 != r2 and (n1 * r1 + n2 * r2) % (n1 + n2) == 0:
            break
    avg = (n1 * r1 + n2 * r2) // (n1 + n2)
    body = (f"Kelas A terdiri dari {n1} siswa dengan nilai rata-rata {r1}, sedangkan kelas B terdiri dari {n2} siswa dengan nilai rata-rata {r2}. "
            "Nilai rata-rata gabungan kedua kelas adalah ....")
    tb = md_table(["Kelas", "Jumlah siswa", "Rata-rata", "Jumlah nilai"], [["A", n1, r1, n1 * r1], ["B", n2, r2, n2 * r2], ["**Gabungan**", f"**{n1 + n2}**", f"**{avg}**", f"**{n1 * r1 + n2 * r2}**"]])
    text = ("**Langkah:**\n\n" + tb + f"\n\nRata-rata gabungan = {n1 * r1 + n2 * r2} ÷ {n1 + n2} = **{avg}**.\n\n"
            "> **Trik cepat:** rata-rata gabungan selalu lebih dekat ke kelas yang siswanya lebih banyak. "
            f"Itu sebabnya merata-ratakan dua rata-rata begitu saja ({dec(Fraction(r1 + r2, 2))}) keliru, kecuali jumlah siswanya sama.")
    pool = [Fraction(r1 + r2, 2), avg + 1, avg - 1, avg + 2, avg - 2]
    return "Soal cerita", body, dec(avg), [dec(x) for x in pool], text, 2


def c_berbalik(rng):
    w1, d1, w2 = rng.choice([(12, 15, 9), (8, 18, 12), (10, 24, 15), (6, 20, 8), (15, 16, 10), (9, 20, 12)])
    d2 = Fraction(w1 * d1, w2)
    assert d2.denominator == 1
    d2 = int(d2)
    body = f"Sebuah proyek dapat diselesaikan oleh {w1} pekerja dalam {d1} hari. Jika proyek yang sama dikerjakan {w2} pekerja dengan kemampuan yang sama, proyek selesai dalam ... hari."
    tb = md_table(["Langkah", "Hitungan", "Hasil"], [[f"Total pekerjaan (pekerja × hari)", f"{w1} × {d1}", f"{w1 * d1} hari-orang"], [f"Dibagi {w2} pekerja", f"{w1 * d1} ÷ {w2}", f"**{d2} hari**"]])
    text = ("**Langkah:**\n\n" + tb + "\n\n> **Trik cepat:** pekerja lebih sedikit berarti hari lebih banyak, jadi ini perbandingan berbalik nilai. "
            "Hasil kali pekerja × hari selalu tetap, jadi cukup bagi totalnya dengan jumlah pekerja baru.")
    pool = [Fraction(w2 * d1, w1), d1 + (w1 - w2), d1 - (w1 - w2), d2 + 2, d2 - 2, d1]
    return "Soal cerita", body, f"{d2} hari", [f"{dec(x)} hari" for x in pool if x > 0], text, 2


CERITA_PLAN = ["bertemu"] * 2 + ["menyusul", "ratapp", "ratapp", "kerja", "kerja", "kuras", "umur_ayah", "umur_anak", "camp", "camp", "untung_p", "untung_r", "gab", "berbalik"]


def gen_cerita(rng, n_items, start=1):
    plan = (CERITA_PLAN * (n_items // len(CERITA_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    fn = {"bertemu": c_bertemu, "menyusul": c_menyusul, "ratapp": c_rata_pp, "kerja": c_kerja, "kuras": c_isi_kuras,
          "umur_ayah": lambda r: c_umur(r, "ayah"), "umur_anak": lambda r: c_umur(r, "anak"), "camp": c_campuran,
          "untung_p": lambda r: c_untung(r, "persen"), "untung_r": lambda r: c_untung(r, "rupiah"), "gab": c_gabungan, "berbalik": c_berbalik}
    items, seen = [], set()
    for t in plan:
        for _ in range(300):
            kat, body, ans, pool, text, diff = fn[t](rng)
            if body not in seen:
                seen.add(body)
                break
        else:
            raise RuntimeError("gagal membuat cerita " + t)
        qid = f"tiu-cerita-{start + len(items):03d}"
        items.append(make_item(qid, kat, body, ans, pool, lambda L, text=text: text, rng, difficulty=diff))
    return items
