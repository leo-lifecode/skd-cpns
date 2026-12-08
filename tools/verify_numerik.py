#!/usr/bin/env python3
"""Pemeriksa independen: membaca TEKS soal dari data/questions/tiu-*.json, menghitung ulang jawabannya,
lalu membandingkan dengan kunci. Menangkap kesalahan tampilan/rumus yang lolos dari generator.
Jalankan: python3 tools/verify_numerik.py"""
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen.numerik_a import predictions  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data" / "questions"
MINUS = "\u2212"
SUPMAP = {c: str(i) for i, c in enumerate("⁰¹²³⁴⁵⁶⁷⁸⁹")}


def ans_text(it):
    return next(o["text"] for o in it["options"] if o["key"] == it["answer"])


def num(s):
    return Fraction(s.replace(".", "").replace(",", ".").replace(MINUS, "-"))


def fmt_frac(f):
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def value_of(expr):
    """Nilai satu data perbandingan kuantitatif. Mengembalikan (Fraction | float)."""
    expr = expr.strip()
    m = re.fullmatch(r"(\d+)% dari (\d+)", expr)
    if m:
        return Fraction(int(m[1]) * int(m[2]), 100)
    m = re.fullmatch(r"(\d+)/(\d+) dari (\d+)", expr)
    if m:
        return Fraction(int(m[1]) * int(m[3]), int(m[2]))
    m = re.fullmatch(r"([\d,]+) × (\d+)", expr)
    if m:
        return num(m[1]) * int(m[2])
    m = re.fullmatch(r"(\d+)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", expr)
    if m:
        return Fraction(int(m[1]) ** int("".join(SUPMAP[c] for c in m[2])))
    m = re.fullmatch(r"√(\d+)", expr)
    if m:
        return math.sqrt(int(m[1]))
    m = re.fullmatch(r"(\d+)/(\d+)", expr)
    if m:
        return Fraction(int(m[1]), int(m[2]))
    m = re.fullmatch(r"\d+", expr)
    if m:
        return Fraction(int(expr))
    raise ValueError("ekspresi tak dikenal: " + expr)


bad, checked = [], {}


def check(kind, it, ok, info=""):
    checked[kind] = checked.get(kind, 0) + 1
    if not ok:
        bad.append(f"[{it['id']}] {info}")


for f in sorted(DATA.glob("tiu-*.json")):
    for it in json.loads(f.read_text(encoding="utf-8")):
        body, a = it["body"], ans_text(it)
        k = it["kategori"]
        if k == "Deret angka":
            terms = [int(x) for x in re.search(r"deret berikut: (.*), \.\.\.$", body)[1].split(", ")]
            pr = predictions(terms)
            check("deret", it, len(pr) >= 1 and {str(v) for v in pr.values()} == {a}, f"prediksi {pr} vs kunci {a}")
        elif k == "Berhitung":
            b = body.replace("Hasil dari ", "").replace(" adalah ....", "")
            m = re.fullmatch(r"(\d+)% dari (\d+) ([+−]) (\d+)% dari (\d+)", b)
            if m:
                v1, v2 = Fraction(int(m[1]) * int(m[2]), 100), Fraction(int(m[4]) * int(m[5]), 100)
                r = v1 + v2 if m[3] == "+" else v1 - v2
                check("hitung", it, str(int(r)) == a, f"{b} = {r} vs {a}")
                continue
            m = re.fullmatch(r"(\d+)/(\d+) ([+−]) (\d+)/(\d+) ([+−]) (\d+)/(\d+)", b)
            if m:
                f1, f2, f3 = Fraction(int(m[1]), int(m[2])), Fraction(int(m[4]), int(m[5])), Fraction(int(m[7]), int(m[8]))
                r = f1 + (f2 if m[3] == "+" else -f2) + (f3 if m[6] == "+" else -f3)
                check("hitung", it, fmt_frac(r) == a, f"{b} = {fmt_frac(r)} vs {a}")
                continue
            m = re.fullmatch(r"(\d+) × (\d+)", b)
            if m:
                check("hitung", it, str(int(m[1]) * int(m[2])) == a, f"{b} vs {a}")
                continue
            m = re.fullmatch(r"(\d+)²", b)
            if m:
                check("hitung", it, str(int(m[1]) ** 2) == a, f"{b} vs {a}")
                continue
            m = re.fullmatch(r"(\d+) \+ (\d+) × (\d+) − (\d+) ÷ (\d+)", b)
            if m:
                x, y, z, d, e = map(int, m.groups())
                check("hitung", it, str(x + y * z - d // e) == a and d % e == 0, f"{b} vs {a}")
                continue
            m = re.fullmatch(r"(\d+) × \((\d+) \+ (\d+)\) − (\d+) ÷ (\d+)", b)
            if m:
                x, y, z, d, e = map(int, m.groups())
                check("hitung", it, str(x * (y + z) - d // e) == a and d % e == 0, f"{b} vs {a}")
                continue
            m = re.fullmatch(r"√(\d+) \+ ∛(\d+)", b)
            if m:
                r = round(math.sqrt(int(m[1]))) + round(int(m[2]) ** (1 / 3))
                ok = round(math.sqrt(int(m[1]))) ** 2 == int(m[1]) and round(int(m[2]) ** (1 / 3)) ** 3 == int(m[2]) and str(r) == a
                check("hitung", it, ok, f"{b} vs {a}")
                continue
            check("hitung", it, False, "pola berhitung tak dikenali: " + b)

        elif "Pasangan susunan manakah" in body:
            eqs = []
            for o in it["options"]:
                m = re.fullmatch(r"(\d+) × (\d+) dan (\d+) × (\d+)", o["text"])
                x1, x2, x3, x4 = map(int, m.groups())
                eqs.append((o["key"], x1 * x2 == x3 * x4))
            check("kali-setara", it, [kk for kk, e_ in eqs if e_] == [it["answer"]], f"opsi yang sama hasilnya: {[kk for kk, e_ in eqs if e_]}")
        elif k == "Perbandingan kuantitatif":
            data = dict(re.findall(r"^- ([PQR]) = (.*)$", body, re.M))
            if "Urutan dari yang terbesar" in body:
                vals = {n: value_of(e) for n, e in data.items()}
                order = " > ".join(sorted(vals, key=lambda n: -float(vals[n])))
                check("kuant-urut", it, order == a, f"urutan {order} vs {a}")
            elif "Pernyataan yang benar mengenai P dan Q" in body:
                P, Q = value_of(data["P"]), value_of(data["Q"])
                rel = "P lebih besar dari Q" if P > Q else ("P lebih kecil dari Q" if P < Q else "P sama dengan Q")
                diff_ok = True
                for o in it["options"]:
                    m = re.fullmatch(r"Selisih P dan Q adalah ([\d,.]+)", o["text"])
                    if m and isinstance(P, Fraction) and isinstance(Q, Fraction) and abs(P - Q) == num(m[1]):
                        diff_ok = False  # pengecoh selisih tidak boleh benar
                check("kuant-dua", it, rel == a and diff_ok, f"{rel} vs {a}")
            elif "tiga data" in body:
                p, q, r = (int(value_of(data[n])) for n in "PQR")
                t = a.replace("P", str(p)).replace("Q", str(q)).replace("R", str(r)).replace("2" + str(p), f"2*{p}").replace("2" + str(q), f"2*{q}").replace("−", "-")
                lhs, rhs = t.split(" = ")
                check("kuant-tiga", it, eval(lhs) == eval(rhs), f"{a} => {t}")
                others_true = 0
                for o in it["options"]:
                    if o["key"] == it["answer"]:
                        continue
                    t2 = o["text"].replace("P", str(p)).replace("Q", str(q)).replace("R", str(r)).replace("2" + str(p), f"2*{p}").replace("2" + str(q), f"2*{q}").replace("−", "-")
                    l2, r2 = t2.split(" = ")
                    others_true += eval(l2) == eval(r2)
                check("kuant-tiga-unik", it, others_true == 0, "ada opsi lain yang juga benar")
            elif "Skema" in body and "rumah" in body:
                mm = re.search(r"Rp(\d+) juta", body)
                N = int(mm[1])
                sa = re.search(r"Skema A:\*\* tanpa diskon, uang muka (\d+)% dari harga, lalu angsuran Rp([\d,]+) juta per bulan selama (\d+) bulan", body)
                sb = re.search(r"Skema B:\*\* diskon (\d+)% dari harga, uang muka (\d+)% dari harga setelah diskon, lalu angsuran Rp([\d,]+) juta per bulan selama (\d+) bulan", body)
                totA = Fraction(int(sa[1]) * N, 100) + num(sa[2]) * int(sa[3])
                priceB = N - Fraction(int(sb[1]) * N, 100)
                totB = Fraction(int(sb[2])) * priceB / 100 + num(sb[3]) * int(sb[4])
                d = totA - totB
                true_txt = f"Skema {'A' if d > 0 else 'B'} lebih mahal Rp{str(abs(d)).replace('.', ',') if abs(d).denominator != 1 else abs(d)} juta"
                good = []
                for o in it["options"]:
                    m = re.fullmatch(r"Skema ([AB]) lebih mahal Rp([\d,]+) juta", o["text"])
                    if m and m[1] == ("A" if d > 0 else "B") and num(m[2]) == abs(d):
                        good.append(o["key"])
                check("kuant-skema", it, good == [it["answer"]], f"benar menurut hitung ulang: {good}, kunci {it['answer']}")


        elif k == "Kecukupan data":
            from gen.tiu_ext import in_span

            stm = [re.search(rf"^\({i}\) (.*)$", body, re.M)[1] for i in (1, 2)]
            letter = lambda s1, s2, b: "D" if s1 and s2 else ("A" if s1 else ("B" if s2 else ("C" if b else "E")))
            m = re.search(r"Diketahui (\w), (\w), dan (\w) adalah bilangan real\. Berapakah nilai (.+)\?", body)
            if m:
                names = m.groups()[:3]

                def vec(expr):
                    v_ = [Fraction(0)] * 3
                    for sg, co, nm in re.findall(r"([+−-]?)\s*(\d*)([a-z])", expr.replace(" ", "")):
                        v_[names.index(nm)] += (-1 if sg in ("−", "-") else 1) * int(co or 1)
                    return v_
                t = vec(m[4])
                rows = [[vec(eq.split(" = ")[0]) for eq in s.split(" dan ")] for s in stm]
                s1, s2, b = in_span(t, rows[0]), in_span(t, rows[1]), in_span(t, rows[0] + rows[1])
                check("ds-nilai", it, letter(s1, s2, b) == it["answer"], f"hitung ulang {letter(s1, s2, b)} vs kunci {it['answer']}")
                continue
            m = re.search(r"A dan B adalah bilangan positif\. Apakah (.+)\?", body)
            if m:
                grid = [Fraction(i, 2) for i in range(1, 121)]
                pairs = [(a_, b_) for a_ in grid for b_ in grid]
                q = m[1]

                def pred(t):
                    t = t.strip()
                    M = re.fullmatch
                    if M(r"A = B \+ (\d+)", t): d = int(M(r"A = B \+ (\d+)", t)[1]); return lambda A, B: A == B + d
                    if M(r"B = A \+ (\d+)", t): d = int(M(r"B = A \+ (\d+)", t)[1]); return lambda A, B: B == A + d
                    if t == "A lebih besar dari B": return lambda A, B: A > B
                    if t == "B lebih besar dari A": return lambda A, B: B > A
                    if t == "A sama dengan B": return lambda A, B: A == B
                    if t == "A lebih besar dari 2B": return lambda A, B: A > 2 * B
                    x = M(r"A \+ B = (\d+)", t)
                    if x: s_ = int(x[1]); return lambda A, B: A + B == s_
                    x = M(r"A × B = (\d+)", t)
                    if x: p_ = int(x[1]); return lambda A, B: A * B == p_
                    x = M(r"rata-rata A dan B adalah ([\d,]+)", t)
                    if x: s_ = num(x[1]) * 2; return lambda A, B: A + B == s_
                    x = M(r"A = (\d+)B", t)
                    if x: k_ = int(x[1]); return lambda A, B: A == k_ * B
                    x = M(r"A \+ B lebih dari (\d+)", t)
                    if x: c_ = int(x[1]); return lambda A, B: A + B > c_
                    x = M(r"A × B lebih dari (\d+)", t)
                    if x: c_ = int(x[1]); return lambda A, B: A * B > c_
                    x = M(r"([AB]) (lebih dari|kurang dari) (\d+)", t)
                    if x:
                        c_ = int(x[3]); gt = x[2] == "lebih dari"
                        return (lambda A, B: (A if x[1] == "A" else B) > c_) if gt else (lambda A, B: (A if x[1] == "A" else B) < c_)
                    raise ValueError("pernyataan tak dikenal: " + t)
                qf = pred(q)
                f1, f2 = pred(stm[0]), pred(stm[1])
                sets = [[p_ for p_ in pairs if f1(*p_)], [p_ for p_ in pairs if f2(*p_)], [p_ for p_ in pairs if f1(*p_) and f2(*p_)]]
                suff = [len({qf(*p_) for p_ in S}) == 1 and len(S) > 0 for S in sets]
                check("ds-yatidak", it, bool(sets[2]) and letter(*suff) == it["answer"], f"hitung ulang {letter(*suff)} vs kunci {it['answer']}")
                continue
            m = re.search(r"Tim A terdiri dari (\d+) orang .* dalam (\d+) jam", body)
            if m:
                w1, d1 = int(m[1]), int(m[2])
                K = w1 * d1
                pts = [(Fraction(i, 2), Fraction(K) / Fraction(i, 2)) for i in range(1, 201)]

                def predt(t):
                    M = re.fullmatch
                    x = M(r"x = (\d+)", t)
                    if x: v_ = int(x[1]); return lambda X, Y: X == v_
                    x = M(rf"x = (\d+) × {w1}", t)
                    if x: v_ = int(x[1]) * w1; return lambda X, Y: X == v_
                    x = M(r"x lebih dari (\d+)", t)
                    if x: v_ = int(x[1]); return lambda X, Y: X > v_
                    x = M(r"x kurang dari (\d+)", t)
                    if x: v_ = int(x[1]); return lambda X, Y: X < v_
                    x = M(r"y kurang dari (\d+)", t)
                    if x: v_ = int(x[1]); return lambda X, Y: Y < v_
                    x = M(r"x \+ y = ([\d,]+)", t)
                    if x: v_ = num(x[1]); return lambda X, Y: X + Y == v_
                    x = M(rf"x {MINUS} y = ([\d,]+)", t)
                    if x: v_ = num(x[1]); return lambda X, Y: X - Y == v_
                    if t == f"x lebih banyak dari {w1}": return lambda X, Y: X > w1
                    if t == f"x lebih sedikit dari {w1}": return lambda X, Y: X < w1
                    raise ValueError("pernyataan tak dikenal: " + t)
                f1, f2 = predt(stm[0]), predt(stm[1])
                sets = [[p_ for p_ in pts if f1(*p_)], [p_ for p_ in pts if f2(*p_)], [p_ for p_ in pts if f1(*p_) and f2(*p_)]]
                suff = [len({y for _, y in S}) == 1 and len(S) > 0 for S in sets]
                check("ds-proporsi", it, bool(sets[2]) and letter(*suff) == it["answer"], f"hitung ulang {letter(*suff)} vs kunci {it['answer']}")
                continue
            check("ds", it, False, "pola kecukupan data tak dikenali")
        elif k == "Soal cerita":
            def anum():
                m = re.match(r"(?:Rp)?([\d.,\u2212-]+)", a)
                return num(m[1])
            m = re.search(r"Jarak kota A dan kota B adalah (\d+) km.*?kecepatan (\d+) km/jam.*?kecepatan (\d+) km/jam", body, re.S)
            if m:
                D, v1, v2 = map(int, m.groups())
                check("cerita", it, Fraction(D, v1 + v2) == anum(), f"bertemu {Fraction(D, v1 + v2)} vs {a}")
                continue
            m = re.search(r"kecepatan (\d+) km/jam\. (\d+) jam kemudian, Ari menyusul.*?kecepatan (\d+) km/jam", body)
            if m:
                vs, h, vf = map(int, m.groups())
                check("cerita", it, Fraction(vs * h, vf - vs) == anum(), f"menyusul vs {a}")
                continue
            m = re.search(r"kecepatan rata-rata (\d+) km/jam, lalu pulang.*?kecepatan rata-rata (\d+) km/jam", body)
            if m:
                v1, v2 = map(int, m.groups())
                L = 1000
                check("cerita", it, Fraction(2 * L, Fraction(L, v1) + Fraction(L, v2)) == anum(), f"rata pergi-pulang vs {a}")
                continue
            m = re.search(r"mengecat sebuah rumah dalam (\d+) hari.*?dalam (\d+) hari", body)
            if m:
                x, y = map(int, m.groups())
                check("cerita", it, 1 / (Fraction(1, x) + Fraction(1, y)) == anum(), f"kerja bersama vs {a}")
                continue
            m = re.search(r"mengisi bak kosong hingga penuh dalam (\d+) jam.*?hingga kosong dalam (\d+) jam", body)
            if m:
                x, y = map(int, m.groups())
                check("cerita", it, 1 / (Fraction(1, x) - Fraction(1, y)) == anum(), f"isi-kuras vs {a}")
                continue
            m = re.search(r"Umur ayah sekarang (\d+) kali umur anaknya\. (\d+) tahun lagi, umur ayah menjadi (\d+) kali", body)
            if m:
                kk, t, mm = map(int, m.groups())
                c = Fraction((mm - 1) * t, kk - mm)
                want = kk * c if "Umur ayah sekarang adalah" in body else c + t
                check("cerita", it, c.denominator == 1 and want == anum(), f"umur vs {a}")
                continue
            m = re.search(r"Berapa liter larutan .+? (\d+)% yang harus dicampur dengan (\d+) liter larutan .+? (\d+)% agar diperoleh larutan .+? (\d+)%", body)
            if m:
                c2, V1, c1, c = map(int, m.groups())
                V2 = Fraction(V1 * (c - c1), c2 - c)
                check("cerita", it, Fraction(V1 * c1 + V2 * c2, V1 + V2) == c and V2 == anum(), f"campuran vs {a}")
                continue
            m = re.search(r"sebesar (\d+)% untuk menentukan harga label.*?diskon (\d+)% dari harga label", body, re.S)
            if m:
                mk, d = map(int, m.groups())
                net = (Fraction(100 + mk, 100) * Fraction(100 - d, 100) - 1) * 100
                good = [o["key"] for o in it["options"] if (o["text"].startswith("impas") and net == 0) or
                        (o["text"].startswith("untung") and net > 0 and num(re.search(r"([\d,]+)%", o["text"])[1]) == net) or
                        (o["text"].startswith("rugi") and net < 0 and num(re.search(r"([\d,]+)%", o["text"])[1]) == -net)]
                check("cerita", it, good == [it["answer"]], f"untung/rugi benar={good}")
                continue
            m = re.search(r"Harga beli sebuah barang Rp([\d.]+)\..*?kenaikan (\d+)%.*?diskon (\d+)%", body, re.S)
            if m:
                C, mk, d = int(m[1].replace(".", "")), int(m[2]), int(m[3])
                check("cerita", it, Fraction(C * (100 + mk) * (100 - d), 10000) == anum(), f"harga jual vs {a}")
                continue
            m = re.search(r"Kelas A terdiri dari (\d+) siswa dengan nilai rata-rata (\d+), sedangkan kelas B terdiri dari (\d+) siswa dengan nilai rata-rata (\d+)", body)
            if m:
                n1, r1, n2, r2 = map(int, m.groups())
                check("cerita", it, Fraction(n1 * r1 + n2 * r2, n1 + n2) == anum(), f"rata gabungan vs {a}")
                continue
            m = re.search(r"diselesaikan oleh (\d+) pekerja dalam (\d+) hari\. Jika proyek yang sama dikerjakan (\d+) pekerja", body)
            if m:
                w1, d1, w2 = map(int, m.groups())
                check("cerita", it, Fraction(w1 * d1, w2) == anum(), f"berbalik nilai vs {a}")
                continue

            m = re.search(r"selama (\d+) bulan adalah Rp([\d.]+), sudah termasuk biaya administrasi tetap Rp([\d.]+).*?selama (\d+) bulan adalah", body)
            if m:
                m1, P1, F, m2 = int(m[1]), int(m[2].replace(".", "")), int(m[3].replace(".", "")), int(m[4])
                M_ = Fraction(P1 - F, m1)
                check("cerita-sewa", it, F + M_ * m2 == anum(), f"sewa vs {a}")
                continue
            m = re.search(r"cukup untuk (\d+) ekor kambing selama (\d+) hari\. Setelah (\d+) hari, (\d+) ekor kambing (dijual|ditambahkan ke kandang)", body)
            if m:
                n1, d1, t_, dn = (int(m[i]) for i in (1, 2, 3, 4))
                n2 = n1 - dn if m[5] == "dijual" else n1 + dn
                check("cerita-pakan", it, Fraction(n1 * (d1 - t_), n2) == anum(), f"pakan vs {a}")
                continue
            m = re.search(r"selesai oleh (\d+) pekerja dalam (\d+) hari\. Setelah (\d+) hari bekerja, proyek terhenti selama (\d+) hari karena cuaca buruk\.(?: Pada saat dilanjutkan, (\d+) orang pekerja tidak dapat kembali\.)?", body)
            if m:
                w_, d_, t_, s_ = (int(m[i]) for i in (1, 2, 3, 4))
                lv = int(m[5] or 0)
                need = Fraction(w_ * (d_ - t_), d_ - t_ - s_)
                check("cerita-terhenti", it, need - (w_ - lv) == anum() and need.denominator == 1, f"terhenti vs {a}")
                continue
            m = re.search(r"(\d+) pekerja menyelesaikan (\d+)/(\d+) bagian suatu pekerjaan dalam (\d+) hari\. Sisa pekerjaan harus selesai dalam (\d+) hari berikutnya", body)
            if m:
                w_, p_, q_, t_, r_ = (int(m[i]) for i in range(1, 6))
                rate = Fraction(p_, q_) / (w_ * t_)
                check("cerita-dua-tahap", it, Fraction(q_ - p_, q_) / (rate * r_) == anum(), f"dua tahap vs {a}")
                continue
            m = re.search(r"dengan (\d+) pekerja yang bekerja (\d+) jam per hari dalam (\d+) hari\..*?dikerjakan (\d+) pekerja dengan (\d+) jam per hari", body)
            if m:
                w1, h1, d1, w2, h2 = (int(m[i]) for i in range(1, 6))
                check("cerita-jam", it, Fraction(w1 * h1 * d1, w2 * h2) == anum(), f"jam kerja vs {a}")
                continue
            check("cerita", it, False, "pola cerita tak dikenali")
        elif k == "Silogisme":
            from gen.verbal import entails

            pats = [("ALL", r"Semua (.+) adalah (.+)"), ("NO", r"Tidak ada (.+) yang merupakan (.+)"), ("SOME", r"Sebagian (.+) adalah (.+)"), ("SOMENOT", r"Sebagian (.+) bukan (.+)")]
            phrases = []

            def parse(line):
                line = line.strip().rstrip(".")
                for form, rx in pats:
                    m = re.fullmatch(rx, line)
                    if m:
                        idx = []
                        for g in m.groups():
                            if g not in phrases:
                                phrases.append(g)
                            idx.append(phrases.index(g))
                        return (form, idx[0], idx[1])
                raise ValueError(line)
            prem = [parse(re.sub(r"^\d+\. ", "", ln)) for ln in body.splitlines() if re.match(r"^\d+\. ", ln)]
            opts = {o["key"]: parse(o["text"]) for o in it["options"]}
            ent_modern = [kk for kk, st in opts.items() if entails(prem, st)]
            ent_ne = [kk for kk, st in opts.items() if entails(prem, st, ne=True)]
            ok = ent_modern == [it["answer"]] and ent_ne == [it["answer"]] and len(phrases) == 3
            check("silogisme", it, ok, f"benar (logika modern)={ent_modern}, benar (kelompok tak kosong)={ent_ne}, kunci={it['answer']}")
        elif k == "Penalaran induktif" and body.startswith("Dalam sebuah sandi"):
            from gen.verbal import RULES, enc

            m = re.search(r"kata (\w+) ditulis (\S+) dan kata (\w+) ditulis (\S+)\. Dengan aturan yang sama, kata (\w+) ditulis", body)
            w1, e1, w2, e2, w3 = m.groups()
            fit = [r for r in RULES if enc(r, w1) == e1 and enc(r, w2) == e2]
            check("sandi", it, len(fit) == 1 and enc(fit[0], w3) == a, f"aturan cocok={fit}, hasil={[enc(r, w3) for r in fit]} vs {a}")
        elif k == "Penalaran induktif" and "pasangan bilangan" in body:
            from gen.verbal import FAM

            rows = [ln for ln in body.splitlines() if re.match(r"^\| \d+ \| \d+ \| ", ln)]
            known = [tuple(int(x) for x in re.findall(r"\d+", ln)) for ln in rows if "?" not in ln]
            tgt = [tuple(int(x) for x in re.findall(r"\d+", ln)) for ln in rows if "?" in ln][0][:2]
            fit = [(n, f) for n, f in FAM if all(f(x, y) == z for x, y, z in known)]
            check("angka", it, len(fit) == 1 and str(fit[0][1](*tgt)) == a, f"aturan cocok={[n for n, _ in fit]}")

print("Diperiksa:", checked)
if bad:
    print(f"\n{len(bad)} KETIDAKCOCOKAN:")
    for b in bad:
        print(" -", b)
    sys.exit(1)
print("Semua jawaban yang dapat dihitung ulang cocok dengan kunci.")
