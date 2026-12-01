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
