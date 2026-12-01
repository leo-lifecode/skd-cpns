"""Generator TIU verbal: silogisme, penalaran induktif, analitis."""
import itertools
import math
import string
from fractions import Fraction

from .common import MINUS, dec, make_item, md_table

# =====================================================================
#  SILOGISME  (diverifikasi dengan menguji semua model himpunan)
# =====================================================================
# Satu "tipe" = keanggotaan (X,Y,Z) sebagai bitmask 3 bit. Satu model = himpunan tipe yang ada (8 bit).


def _holds(model, st):
    form, x, y = st
    present = [t for t in range(8) if model >> t & 1]
    inx = lambda t, i: bool(t >> i & 1)
    if form == "ALL":
        return all((not inx(t, x)) or inx(t, y) for t in present)
    if form == "NO":
        return all(not (inx(t, x) and inx(t, y)) for t in present)
    if form == "SOME":
        return any(inx(t, x) and inx(t, y) for t in present)
    return any(inx(t, x) and not inx(t, y) for t in present)  # SOMENOT


MODELS = range(256)


def _nonempty(m):
    """Setiap dari tiga kelompok punya minimal satu anggota."""
    return all(any((m >> t & 1) and (t >> i & 1) for t in range(8)) for i in range(3))


def _sat(prem, ne=False):
    return [m for m in MODELS if (not ne or _nonempty(m)) and all(_holds(m, p) for p in prem)]


def entails(prem, st, ne=False):
    """ne=False: logika modern (kelompok boleh kosong). ne=True: anggap tiap kelompok punya anggota."""
    sat = _sat(prem, ne)
    return bool(sat) and all(_holds(m, st) for m in sat)


def always_false(prem, st, ne=False):
    sat = _sat(prem, ne)
    return bool(sat) and not any(_holds(m, st) for m in sat)


def countermodel(prem, st, ne=False):
    cands = [m for m in _sat(prem, ne) if not _holds(m, st)]
    # utamakan model yang punya anggota bermakna, lalu yang paling sederhana
    return min(cands, key=lambda m: (bin(m >> 1).count("1") == 0, bin(m >> 1).count("1"), m))


def counter_sentence(prem, st, nm):
    m = countermodel(prem, st, ne=True)
    return "Contoh keadaan yang cocok dengan semua premis: " + model_sentence(m, nm) + ". Pada keadaan ini pernyataan tersebut salah, jadi belum tentu benar."


TEMPLATES = [
    ([("ALL", 0, 1), ("ALL", 1, 2)], ("ALL", 0, 2), "{X} seluruhnya termasuk {Y}, dan {Y} seluruhnya termasuk {Z}. Jadi {X} otomatis termasuk {Z} (rantai)."),
    ([("ALL", 0, 1), ("NO", 1, 2)], ("NO", 0, 2), "{X} seluruhnya berada di dalam {Y}, sedangkan {Y} sama sekali tidak beririsan dengan {Z}. Jadi {X} pun tidak beririsan dengan {Z}."),
    ([("NO", 0, 1), ("ALL", 2, 0)], ("NO", 2, 1), "{Z} seluruhnya termasuk {X}, dan {X} tidak beririsan dengan {Y}. Jadi {Z} tidak beririsan dengan {Y}."),
    ([("NO", 0, 1), ("ALL", 2, 1)], ("NO", 2, 0), "{Z} seluruhnya termasuk {Y}, dan {Y} tidak beririsan dengan {X}. Jadi {Z} tidak beririsan dengan {X}."),
    ([("ALL", 0, 1), ("SOME", 2, 0)], ("SOME", 2, 1), "Ada {Z} yang termasuk {X}, dan semua {X} termasuk {Y}. Jadi ada {Z} yang termasuk {Y}."),
    ([("SOME", 0, 1), ("ALL", 1, 2)], ("SOME", 0, 2), "Ada {X} yang termasuk {Y}, dan semua {Y} termasuk {Z}. Jadi ada {X} yang termasuk {Z}."),
    ([("ALL", 0, 1), ("SOMENOT", 2, 1)], ("SOMENOT", 2, 0), "Ada {Z} yang bukan {Y}. Karena semua {X} termasuk {Y}, {Z} itu pasti bukan {X}."),
    ([("NO", 0, 1), ("SOME", 2, 0)], ("SOMENOT", 2, 1), "Ada {Z} yang termasuk {X}, dan {X} tidak beririsan dengan {Y}. Jadi ada {Z} yang bukan {Y}."),
]

TRIPLES = [
    ("dokter", "orang yang teliti", "orang yang disiplin"), ("atlet", "orang yang bugar", "orang yang sehat"),
    ("siswa", "pembaca buku", "orang yang berwawasan luas"), ("pegawai", "orang yang tepat waktu", "orang yang dipercaya atasan"),
    ("penulis", "orang yang kreatif", "orang yang gemar membaca"), ("petani", "orang yang tekun", "orang yang berpenghasilan tetap"),
    ("relawan", "orang yang peduli", "orang yang dihormati warga"), ("programmer", "orang yang logis", "orang yang cermat"),
    ("pedagang", "orang yang jujur", "orang yang dipercaya pembeli"), ("guru", "orang yang sabar", "orang yang disukai murid"),
    ("peneliti", "orang yang cermat", "orang yang kritis"), ("koki", "orang yang kreatif", "orang yang gemar mencoba"),
    ("nelayan", "orang yang berani", "orang yang tangguh"), ("pengemudi", "orang yang waspada", "orang yang selamat sampai tujuan"),
    ("musisi", "orang yang peka", "orang yang ekspresif"), ("mahasiswa", "orang yang rajin", "orang yang berprestasi"),
    ("analis", "orang yang teliti", "orang yang menguasai data"), ("arsitek", "orang yang imajinatif", "orang yang dihargai klien"),
]


def stmt_text(st, nm):
    form, x, y = st
    X, Y = nm[x], nm[y]
    return {"ALL": f"Semua {X} adalah {Y}", "NO": f"Tidak ada {X} yang merupakan {Y}", "SOME": f"Sebagian {X} adalah {Y}", "SOMENOT": f"Sebagian {X} bukan {Y}"}[form]


def model_sentence(m, nm):
    parts = []
    for t in range(1, 8):
        if m >> t & 1:
            ins = [nm[i] for i in range(3) if t >> i & 1]
            outs = [nm[i] for i in range(3) if not t >> i & 1]
            if len(ins) == 1:
                s = f"ada yang hanya termasuk {ins[0]}"
            else:
                s = "ada yang termasuk " + ", ".join(ins[:-1]) + " sekaligus " + ins[-1]
            if outs:
                s += ", tetapi bukan " + " maupun ".join(outs)
            parts.append(s)
    return "; ".join(parts)


def gen_silogisme(rng, n_items, start=1):
    items = []
    triples = TRIPLES[:]
    rng.shuffle(triples)
    for i in range(n_items):
        prem_t, concl, reason = TEMPLATES[i % len(TEMPLATES)]
        prem = list(prem_t)
        order = list(range(len(prem)))
        if rng.random() < 0.5:
            order.reverse()
        prem_shown = [prem[j] for j in order]
        tr = triples[i % len(triples)]
        perm = rng.sample(range(3), 3)
        nm = [tr[perm[0]], tr[perm[1]], tr[perm[2]]]
        assert entails(prem, concl), (prem, concl)
        statements = [(f, x, y) for f in ("ALL", "NO", "SOME", "SOMENOT") for x in range(3) for y in range(3) if x != y]
        bad = [s for s in statements if s not in prem and not entails(prem, s, ne=True)]
        xz = [s for s in bad if {s[1], s[2]} == {0, 2}]
        other = [s for s in bad if {s[1], s[2]} != {0, 2}]
        rng.shuffle(xz)
        rng.shuffle(other)
        wrong = (xz[:3] + other)[:4]
        if len(wrong) < 4:
            wrong += xz[3:][: 4 - len(wrong)]
        assert len(wrong) == 4 and all(not entails(prem, w, ne=True) for w in wrong)
        body = ("Perhatikan premis-premis berikut.\n\n" + "\n".join(f"{k + 1}. {stmt_text(p, nm)}." for k, p in enumerate(prem_shown)) +
                "\n\nKesimpulan yang pasti benar adalah ....")
        correct_text = stmt_text(concl, nm)
        pool = [stmt_text(w, nm) for w in wrong]

        def explain(L, prem=prem, prem_shown=prem_shown, concl=concl, nm=nm, wrong=wrong, correct_text=correct_text, reason=reason):
            rows = []
            all_opts = [(correct_text, concl, True)] + [(stmt_text(w, nm), w, False) for w in wrong]
            for txt, st, ok in sorted(all_opts, key=lambda o: L[o[0]]):
                if ok:
                    rows.append([L[txt], "Pasti benar", reason.format(X=nm[0], Y=nm[1], Z=nm[2])])
                elif always_false(prem, st, ne=True):
                    rows.append([L[txt], "Pasti salah", "Bertentangan dengan premis."])
                else:
                    rows.append([L[txt], "Belum tentu", counter_sentence(prem, st, nm)])
            return (
                "**Langkah:**\n1. Ringkas premis:\n" + "\n".join(f"   - {stmt_text(p, nm)}." for p in prem_shown) +
                f"\n2. Gabungkan kedua premis: {reason.format(X=nm[0], Y=nm[1], Z=nm[2])}\n3. Uji setiap pilihan (anggap tiap kelompok punya anggota):\n\n" + md_table(["Opsi", "Status", "Alasan"], rows) +
                "\n\n> **Trik cepat:** gambar lingkaran untuk tiap kelompok. Kata *semua* dan *tidak ada* menjamin hubungan penuh, sedangkan *sebagian* hanya menjamin ada irisan. "
                "Jebakan paling umum adalah membalik arah (semua A adalah B tidak berarti semua B adalah A)."
            )
        items.append(make_item(f"tiu-silogisme-{start + i:03d}", "Silogisme", body, correct_text, pool, explain, rng, difficulty=2))
    return items


# =====================================================================
#  PENALARAN INDUKTIF
# =====================================================================

KESIMPULAN = [
    dict(
        obs="Selama tiga bulan berturut-turut, kantor layanan di Kecamatan A, B, dan C yang menambah satu loket pada jam makan siang mencatat antrean yang lebih pendek pada jam tersebut dibandingkan bulan sebelumnya.",
        scope="tiga kantor layanan, tiga bulan, antrean jam makan siang",
        ok=("Penambahan loket pada jam makan siang cenderung memperpendek antrean di kantor layanan sejenis.", "Sebatas data dan memakai kata kecenderungan."),
        bad=[("Semua kantor layanan pasti bebas antrean jika loketnya ditambah.", "Terlalu mutlak: kata semua dan pasti melampaui tiga kantor."),
             ("Antrean memendek sepenuhnya karena loket tambahan, bukan faktor lain.", "Melompat ke satu sebab; data tidak menyingkirkan faktor lain."),
             ("Warga lebih suka mengurus layanan pada jam makan siang.", "Di luar data: soal tidak membahas preferensi warga."),
             ("Kantor di Kecamatan A, B, dan C menambah satu loket.", "Hanya mengulang fakta, bukan generalisasi.")],
    ),
    dict(
        obs="Empat pegawai yang memperbarui kata sandi setiap tiga bulan tidak pernah mengalami akun diretas selama dua tahun. Dua pegawai yang tidak pernah memperbarui kata sandi masing-masing mengalami satu kali peretasan akun.",
        scope="enam pegawai, dua tahun, perbandingan dua kelompok",
        ok=("Pembaruan kata sandi berkala kemungkinan berkaitan dengan lebih rendahnya risiko peretasan akun.", "Hanya menyatakan keterkaitan yang mungkin, sesuai jumlah data yang kecil."),
        bad=[("Akun yang kata sandinya diperbarui berkala tidak mungkin diretas.", "Terlalu mutlak: tidak mungkin tidak didukung enam pegawai."),
             ("Semua peretasan terjadi karena kata sandi lama.", "Melompat ke satu sebab untuk semua kasus."),
             ("Pegawai yang tidak memperbarui kata sandi pasti akan diretas.", "Terlalu mutlak dan memprediksi di luar data."),
             ("Dua pegawai mengalami peretasan akun.", "Hanya mengulang sebagian fakta.")],
    ),
    dict(
        obs="Petani di tiga desa mencoba pupuk organik X pada sebagian lahannya. Di ketiga desa itu, petak yang diberi pupuk X menghasilkan panen 10 sampai 15 persen lebih banyak daripada petak tanpa pupuk X yang tanahnya serupa.",
        scope="tiga desa, petak dengan tanah serupa",
        ok=("Pupuk X kemungkinan meningkatkan hasil panen pada lahan dengan kondisi tanah serupa.", "Terbatas pada kondisi serupa dan memakai kata kemungkinan."),
        bad=[("Pupuk X meningkatkan hasil panen semua jenis tanaman di seluruh Indonesia.", "Terlalu luas: data hanya dari tiga desa dan kondisi tertentu."),
             ("Petak tanpa pupuk X pasti gagal panen.", "Melebih-lebihkan: data hanya menunjukkan panen lebih rendah."),
             ("Petani lebih suka memakai pupuk organik daripada pupuk kimia.", "Di luar data: tidak ada informasi preferensi petani."),
             ("Petak berpupuk X di tiga desa menghasilkan panen lebih banyak.", "Hanya mengulang fakta.")],
    ),
    dict(
        obs="Dalam survei terhadap 200 siswa, siswa yang membaca minimal 30 menit setiap hari memiliki rata-rata nilai Bahasa Indonesia yang lebih tinggi daripada siswa yang membaca kurang dari itu.",
        scope="200 siswa, survei, rata-rata kelompok",
        ok=("Ada kecenderungan hubungan antara kebiasaan membaca harian dan nilai Bahasa Indonesia pada siswa yang disurvei.", "Menyebut hubungan, bukan sebab, dan sebatas yang disurvei."),
        bad=[("Membaca 30 menit sehari menjamin nilai Bahasa Indonesia tinggi.", "Terlalu mutlak: rata-rata kelompok tidak menjamin tiap individu."),
             ("Nilai tinggi membuat siswa gemar membaca.", "Membalik sebab-akibat tanpa dasar."),
             ("Siswa yang tidak membaca pasti gagal pada pelajaran lain.", "Di luar data: soal hanya membahas Bahasa Indonesia."),
             ("Sebanyak 200 siswa mengikuti survei.", "Hanya mengulang fakta.")],
    ),
    dict(
        obs="Pada lima hari Senin terakhir, bus rute 12 tiba di terminal dengan keterlambatan lebih dari 10 menit. Pada hari-hari lain di pekan yang sama, bus rute 12 tiba tepat waktu.",
        scope="satu rute, lima pekan terakhir",
        ok=("Keterlambatan bus rute 12 tampaknya lebih sering terjadi pada hari Senin.", "Sebatas satu rute dan periode yang diamati, dengan kata tampaknya."),
        bad=[("Bus rute 12 selalu terlambat setiap hari Senin sepanjang tahun.", "Terlalu mutlak: hanya lima pekan yang diamati."),
             ("Semua bus di kota ini terlambat pada hari Senin.", "Terlalu luas: data hanya satu rute."),
             ("Keterlambatan disebabkan oleh kemacetan di sekitar pasar pada hari Senin.", "Menyebut sebab yang tidak ada di data."),
             ("Bus rute 12 tidak pernah terlambat pada hari selain Senin.", "Melampaui data: hanya satu pekan pembanding per hari.")],
    ),
    dict(
        obs="Dari tiga angkatan pelatihan analisis data, peserta yang berlatih mandiri minimal lima jam per minggu lulus uji akhir dengan nilai lebih tinggi daripada peserta yang berlatih kurang dari itu.",
        scope="tiga angkatan pelatihan, perbandingan dua kelompok",
        ok=("Waktu latihan mandiri yang lebih banyak cenderung diikuti hasil uji akhir yang lebih baik.", "Menyatakan kecenderungan dan tidak mengklaim sebab pasti."),
        bad=[("Setiap peserta yang berlatih lima jam per minggu pasti lulus dengan nilai tinggi.", "Terlalu mutlak: perbedaan rata-rata tidak berlaku untuk tiap orang."),
             ("Pelatihan analisis data hanya berhasil bagi peserta yang rajin.", "Melampaui data: tidak ada informasi tentang peserta lain atau keberhasilan lain."),
             ("Peserta yang berlatih kurang dari lima jam tidak akan lulus.", "Bertentangan dengan data yang hanya menyebut nilai lebih rendah."),
             ("Ada tiga angkatan pelatihan analisis data.", "Hanya mengulang fakta.")],
    ),
]


def gen_induktif_kesimpulan(rng, start=1):
    items = []
    for i, d in enumerate(KESIMPULAN):
        body = f"Perhatikan informasi berikut.\n\n{d['obs']}\n\nKesimpulan induktif yang paling kuat berdasarkan informasi tersebut adalah ...."
        ok_text = d["ok"][0]
        reasons = {d["ok"][0]: d["ok"][1]}
        reasons.update({t: r for t, r in d["bad"]})

        def explain(L, d=d, reasons=reasons):
            rows = [[L[t], t, reasons[t]] for t in sorted(reasons, key=lambda t: L[t])]
            return (
                f"**Langkah:**\n1. Tandai cakupan data: {d['scope']}.\n"
                "2. Kesimpulan induktif ditarik dari contoh yang terbatas, jadi yang paling kuat adalah yang tidak melampaui cakupan itu dan tidak memakai kata mutlak.\n\n" +
                md_table(["Opsi", "Pernyataan", "Penilaian"], [[a, b, c] for a, b, c in rows]) +
                "\n\n> **Trik cepat:** curigai kata *semua*, *selalu*, *pasti*, *tidak pernah*, dan *menjamin*. Data terbatas jarang cukup untuk itu. "
                "Pilihan yang memakai kata *cenderung*, *kemungkinan*, atau *tampaknya* dan tetap di dalam cakupan data biasanya yang terkuat."
            )
        items.append(make_item(f"tiu-induktif-{start + i:03d}", "Penalaran induktif", body, ok_text, [t for t, _ in d["bad"]], explain, rng, difficulty=2))
    return items


# ---- sandi huruf ----
WORDS = ["MEJA", "BUKU", "PENA", "KAMI", "DATA", "SURAT", "BATAS", "KOTA", "JALAN", "RUMAH", "PASAR", "TIMUR", "LAUT", "SAWAH", "KERJA", "PAGI", "LAYAR", "BERKAS"]
RULES = [("shift", 1), ("shift", 2), ("shift", 3), ("shift", -1), ("shift", -2), ("rev",), ("pos",), ("swap",)]


def enc(rule, w):
    if rule[0] == "shift":
        return "".join(chr((ord(c) - 65 + rule[1]) % 26 + 65) for c in w)
    if rule[0] == "rev":
        return w[::-1]
    if rule[0] == "pos":
        return "-".join(str(ord(c) - 64) for c in w)
    s = list(w)
    for i in range(0, len(s) - 1, 2):
        s[i], s[i + 1] = s[i + 1], s[i]
    return "".join(s)


def rule_name(rule):
    if rule[0] == "shift":
        k = rule[1]
        return f"setiap huruf digeser {abs(k)} huruf ke {'depan' if k > 0 else 'belakang'} dalam alfabet"
    return {"rev": "kata ditulis terbalik", "pos": "setiap huruf diganti nomor urutnya dalam alfabet (A = 1, B = 2, dan seterusnya)", "swap": "huruf-huruf ditukar berpasangan (huruf ke-1 dengan ke-2, ke-3 dengan ke-4, dan seterusnya)"}[rule[0]]


def rule_trick(rule):
    return {"shift": "bandingkan huruf pertama dulu (misalnya M menjadi N berarti +1). Kalau semua huruf bergeser sama, aturannya pergeseran.",
            "rev": "kalau kode memuat huruf yang sama dengan kata aslinya tetapi urutannya terbalik, aturannya terbalik.",
            "pos": "hafalkan tonggak: E = 5, J = 10, O = 15, T = 20, Y = 25. Dari situ nomor huruf lain bisa dihitung maju atau mundur.",
            "swap": "kalau kode memuat huruf yang sama tetapi bertukar tempat berpasangan, aturannya tukar pasangan."}[rule[0]]


def gen_induktif_sandi(rng, n_items, start=1):
    items = []
    seen = set()
    for i in range(n_items):
        for _ in range(500):
            rule = RULES[(i * 3 + rng.randint(0, 7)) % len(RULES)]
            w1, w2, w3 = rng.sample(WORDS, 3)
            if len({len(w1), len(w2)}) == 0:
                continue
            consistent = [r for r in RULES if enc(r, w1) == enc(rule, w1) and enc(r, w2) == enc(rule, w2)]
            outs = {enc(r, w3) for r in RULES}
            if consistent == [rule] and len(outs) >= 5 and (w1, w2, w3) not in seen:
                seen.add((w1, w2, w3))
                break
        e1, e2, e3 = enc(rule, w1), enc(rule, w2), enc(rule, w3)
        body = f"Dalam sebuah sandi, kata {w1} ditulis {e1} dan kata {w2} ditulis {e2}. Dengan aturan yang sama, kata {w3} ditulis ...."
        pool = [enc(r, w3) for r in RULES if r != rule]

        def explain(L, rule=rule, w1=w1, e1=e1, w3=w3, e3=e3, e2=e2, w2=w2):
            if rule[0] in ("shift", "pos"):
                ex = md_table(["Huruf"] + list(w1), [["Kode"] + (e1.split("-") if rule[0] == "pos" else list(e1))])
                ap = md_table(["Huruf"] + list(w3), [["Kode"] + (e3.split("-") if rule[0] == "pos" else list(e3))])
            else:
                ex = f"{w1} → {e1}"
                ap = f"{w3} → {e3}"
            return (
                f"**Langkah:**\n1. Bandingkan kata dengan kodenya.\n\n{ex}\n\n2. Aturannya: {rule_name(rule)}. Cek dengan contoh kedua: {w2} → {e2}, cocok.\n3. Terapkan ke {w3}:\n\n{ap}\n\nJadi kodenya **{e3}**.\n\n"
                f"> **Trik cepat:** {rule_trick(rule)} Selalu uji dugaan pada contoh kedua sebelum menerapkannya."
            )
        items.append(make_item(f"tiu-induktif-{start + i:03d}", "Penalaran induktif", body, e3, pool, explain, rng, difficulty=2))
    return items


# ---- pasangan angka ----
FAM = [
    ("a² + b²", lambda a, b: a * a + b * b), ("a × b + a", lambda a, b: a * b + a), ("a × b + b", lambda a, b: a * b + b),
    ("(a + b) × a", lambda a, b: (a + b) * a), ("2a + 3b", lambda a, b: 2 * a + 3 * b), ("a × b + a + b", lambda a, b: a * b + a + b),
    ("(a − b)² + a", lambda a, b: (a - b) ** 2 + a), ("a² − b", lambda a, b: a * a - b), ("3a − b", lambda a, b: 3 * a - b), ("a × (b + 2)", lambda a, b: a * (b + 2)),
]


def gen_induktif_angka(rng, n_items, start=1):
    items = []
    used = set()
    for i in range(n_items):
        for _ in range(2000):
            ri = rng.randrange(len(FAM))
            pairs = rng.sample([(a, b) for a in range(2, 10) for b in range(2, 10) if a != b], 4)
            *ex, tgt = pairs
            name, fn = FAM[ri]
            fit = [j for j, (_, f) in enumerate(FAM) if all(f(a, b) == fn(a, b) for a, b in ex)]
            others = {FAM[j][1](*tgt) for j in range(len(FAM)) if j != ri}
            if fit == [ri] and len(others - {fn(*tgt)}) >= 4 and (ri, tuple(ex), tgt) not in used:
                used.add((ri, tuple(ex), tgt))
                break
        rows = [[a, b, fn(a, b)] for a, b in ex] + [[tgt[0], tgt[1], "?"]]
        body = "Perhatikan pola pasangan bilangan berikut.\n\n" + md_table(["a", "b", "Hasil"], rows) + "\n\nNilai yang menggantikan tanda tanya adalah ...."
        ans = fn(*tgt)
        pool = [str(v) for v in sorted(others - {ans})]
        rng.shuffle(pool)

        def explain(L, name=name, fn=fn, ex=ex, tgt=tgt, ans=ans):
            check = [[a, b, f"{name.replace('a', str(a)).replace('b', str(b))}", fn(a, b)] for a, b in ex]
            # penggantian huruf sederhana aman karena rumus hanya memuat a dan b sebagai variabel
            return (
                "**Langkah:**\n1. Coba operasi sederhana pada baris pertama, lalu uji pada baris lain. Dugaan yang gagal dibuang.\n"
                f"2. Aturan yang cocok untuk ketiga baris: **{name}**.\n\n" + md_table(["a", "b", "Perhitungan", "Hasil"], check) +
                f"\n\n3. Terapkan ke a = {tgt[0]}, b = {tgt[1]}: {name.replace('a', str(tgt[0])).replace('b', str(tgt[1]))} = **{ans}**.\n\n"
                "> **Trik cepat:** perhatikan seberapa cepat hasilnya naik. Kalau naiknya cepat sekali, curigai kuadrat atau perkalian. "
                "Kalau naiknya pelan dan teratur, curigai penjumlahan kelipatan."
            )
        items.append(make_item(f"tiu-induktif-{start + i:03d}", "Penalaran induktif", body, str(ans), pool, explain, rng, difficulty=3))
    return items


# =====================================================================
#  ANALITIS  (diverifikasi dengan brute force semua susunan)
# =====================================================================

NAMES = ["Ani", "Budi", "Citra", "Dedi", "Eka", "Fajar", "Gita", "Hadi", "Intan", "Joko", "Kiki", "Lina", "Maya", "Nanda"]
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
DAYS7 = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

FRAMES = {
    "kursi": dict(
        intro="Lima orang duduk berjajar pada lima kursi bernomor 1 sampai 5 dari kiri ke kanan.",
        pos=lambda k: str(k + 1), posname=lambda k: f"kursi nomor {k + 1}", short=lambda k: str(k + 1),
        abs=lambda p, k: f"{p} duduk di kursi nomor {k + 1}.", left=lambda p, q: f"{p} duduk tepat di sebelah kiri {q}.",
        adj=lambda p, q: f"{p} dan {q} duduk bersebelahan.", before=lambda p, q: f"{p} duduk lebih ke kiri daripada {q}.",
        gap1=lambda p, q: f"Di antara {p} dan {q} duduk tepat satu orang.", notadj=lambda p, q: f"{p} dan {q} tidak duduk bersebelahan.",
        who=lambda k: f"Siapa yang duduk di kursi nomor {k + 1}?", where=lambda p: f"{p} duduk di kursi nomor ....", opt=lambda k: f"Kursi nomor {k + 1}",
    ),
    "antre": dict(
        intro="Lima orang berdiri mengantre di depan sebuah loket, diurutkan dari urutan ke-1 (paling depan) sampai urutan ke-5 (paling belakang).",
        pos=lambda k: str(k + 1), posname=lambda k: f"urutan ke-{k + 1}", short=lambda k: str(k + 1),
        abs=lambda p, k: f"{p} berada di urutan ke-{k + 1}.", left=lambda p, q: f"{p} berdiri tepat di depan {q}.",
        adj=lambda p, q: f"{p} dan {q} berdiri berurutan.", before=lambda p, q: f"{p} berdiri lebih depan daripada {q}.",
        gap1=lambda p, q: f"Di antara {p} dan {q} berdiri tepat satu orang.", notadj=lambda p, q: f"{p} dan {q} tidak berdiri berurutan.",
        who=lambda k: f"Siapa yang berada di urutan ke-{k + 1}?", where=lambda p: f"{p} berada di urutan ke ....", opt=lambda k: f"Urutan ke-{k + 1}",
    ),
    "jadwal": dict(
        intro="Lima orang bertugas piket secara bergantian, masing-masing satu hari, dari Senin sampai Jumat dalam satu pekan.",
        pos=lambda k: DAYS[k], posname=lambda k: f"hari {DAYS[k]}", short=lambda k: DAYS[k][:3],
        abs=lambda p, k: f"{p} bertugas pada hari {DAYS[k]}.", left=lambda p, q: f"{p} bertugas sehari sebelum {q}.",
        adj=lambda p, q: f"{p} dan {q} bertugas pada hari yang berurutan.", before=lambda p, q: f"{p} bertugas lebih awal daripada {q}.",
        gap1=lambda p, q: f"Di antara hari tugas {p} dan {q} terdapat tepat satu hari.", notadj=lambda p, q: f"{p} dan {q} tidak bertugas pada hari yang berurutan.",
        who=lambda k: f"Siapa yang bertugas pada hari {DAYS[k]}?", where=lambda p: f"{p} bertugas pada hari ....", opt=lambda k: DAYS[k],
    ),
}


def _holds_lin(c, pos):
    t = c[0]
    if t == "abs":
        return pos[c[1]] == c[2]
    p, q = pos[c[1]], pos[c[2]]
    return {"left": p + 1 == q, "adj": abs(p - q) == 1, "before": p < q, "gap1": abs(p - q) == 2, "notadj": abs(p - q) != 1}[t]


def _lin_constraints(n=5):
    cs = [("abs", p, k) for p in range(n) for k in range(n)]
    for p in range(n):
        for q in range(n):
            if p != q:
                cs += [("left", p, q), ("before", p, q)]
                if p < q:
                    cs += [("adj", p, q), ("gap1", p, q), ("notadj", p, q)]
    return cs


def _cand_table(persons, perms_by_step, label, header_steps):
    rows = []
    for i, name in enumerate(persons):
        cells = []
        for perms in perms_by_step:
            s = sorted({pos[i] for pos in perms})
            cells.append("semua" if len(s) == len(persons) else ", ".join(label(k) for k in s))
        rows.append([name] + cells)
    return md_table(["Orang"] + header_steps, rows)


def gen_analitis_linear(rng, frame, start=1, idx=0):
    F = FRAMES[frame]
    allperms = list(itertools.permutations(range(5)))
    all_c = _lin_constraints()
    for _ in range(3000):
        persons = rng.sample(NAMES, 5)
        truth = rng.choice(allperms)
        kind = rng.choice(["who", "where"])
        if kind == "who":
            k = rng.randrange(5)
            asked = lambda pos, k=k: pos.index(k)
            trivial = lambda c, k=k: c[0] == "abs" and c[2] == k
            ans_val = truth.index(k)
        else:
            p = rng.randrange(5)
            asked = lambda pos, p=p: pos[p]
            trivial = lambda c, p=p: c[0] == "abs" and c[1] == p
            ans_val = truth[p]
        pool = [c for c in all_c if _holds_lin(c, truth) and not trivial(c)]
        rng.shuffle(pool)
        chosen, cur = [], allperms
        for c in pool:
            nxt = [pos for pos in cur if _holds_lin(c, pos)]
            if len(nxt) == len(cur):
                continue
            chosen.append(c)
            cur = nxt
            if len({asked(pos) for pos in cur}) == 1:
                break
        else:
            continue
        for j in reversed(range(len(chosen))):
            test = chosen[:j] + chosen[j + 1:]
            sub = [pos for pos in allperms if all(_holds_lin(c, pos) for c in test)]
            if len({asked(pos) for pos in sub}) == 1:
                chosen = test
        if 4 <= len(chosen) <= 6:
            break
    else:
        raise RuntimeError("gagal membuat analitis linear")
    # urutkan: petunjuk posisi pasti lebih dulu
    chosen.sort(key=lambda c: (c[0] != "abs", rng.random()))
    clues = []
    for c in chosen:
        fn = F[c[0]]
        clues.append(fn(persons[c[1]], c[2]) if c[0] == "abs" else fn(persons[c[1]], persons[c[2]]))
    if kind == "who":
        q = F["who"](k)
        ans = persons[ans_val]
        pool_opts = persons[:]
        right_text = ans
    else:
        q = F["where"](persons[p])
        ans = F["opt"](ans_val)
        pool_opts = [F["opt"](j) for j in range(5)]
    body = F["intro"] + " Nama kelimanya adalah " + ", ".join(persons[:-1]) + ", dan " + persons[-1] + ".\n\n" + "\n".join(f"{i + 1}. {c}" for i, c in enumerate(clues)) + f"\n\n{q}"
    steps, cur = [allperms], allperms
    for c in chosen:
        cur = [pos for pos in cur if _holds_lin(c, pos)]
        steps.append(cur)
    table = _cand_table(persons, steps, F["short"], ["Awal"] + [f"Petunjuk {i + 1}" for i in range(len(chosen))])
    final = sorted({asked(pos) for pos in cur})
    assert len(final) == 1 and final[0] == ans_val
    if kind == "who":
        concl = f"Setelah semua petunjuk, hanya **{ans}** yang cocok di {F['posname'](k)}."
    else:
        concl = f"Setelah semua petunjuk, {persons[p]} hanya bisa berada di **{F['posname'](ans_val)}**."

    def explain(L):
        return (
            "**Langkah:** catat kemungkinan posisi setiap orang, lalu persempit dengan tiap petunjuk. Tabel ini menunjukkan sisa kemungkinan setelah petunjuk ke-1, ke-2, dan seterusnya "
            "(angka yang tertulis adalah posisi yang masih mungkin).\n\n" + table + f"\n\n{concl}\n\n"
            "> **Trik cepat:** kerjakan petunjuk yang menyebut posisi pasti lebih dulu, lalu petunjuk yang paling mengikat (tepat di sebelah, berdampingan), dan terakhir yang longgar "
            "(tidak bersebelahan, lebih kiri atau lebih depan). Coret kemungkinan di tabel setiap kali ada petunjuk baru."
        )
    return make_item(f"tiu-analitis-{start:03d}", "Analitis", body, ans, [x for x in pool_opts if x != ans], explain, rng, difficulty=3)


def _circ_holds(c, pos):
    t = c[0]
    if t == "abs":
        return pos[c[1]] == c[2]
    p, q = pos[c[1]], pos[c[2]]
    d = (q - p) % 6
    return {"adj": d in (1, 5), "opp": d == 3, "notadj": d not in (1, 5), "next": d == 1}[t]


def gen_analitis_melingkar(rng, start=1):
    allperms = list(itertools.permutations(range(6)))
    cs = [("abs", p, k) for p in range(6) for k in range(6)]
    for p in range(6):
        for q in range(6):
            if p != q:
                cs.append(("next", p, q))
                if p < q:
                    cs += [("adj", p, q), ("opp", p, q), ("notadj", p, q)]
    for _ in range(3000):
        persons = rng.sample(NAMES, 6)
        truth = rng.choice(allperms)
        kind = rng.choice(["who", "where"])
        if kind == "who":
            k = rng.randrange(6)
            asked = lambda pos, k=k: pos.index(k)
            trivial = lambda c, k=k: c[0] == "abs" and c[2] == k
            ans_val = truth.index(k)
        else:
            p = rng.randrange(6)
            asked = lambda pos, p=p: pos[p]
            trivial = lambda c, p=p: c[0] == "abs" and c[1] == p
            ans_val = truth[p]
        pool = [c for c in cs if _circ_holds(c, truth) and not trivial(c)]
        rng.shuffle(pool)
        chosen, cur = [], allperms
        for c in pool:
            nxt = [pos for pos in cur if _circ_holds(c, pos)]
            if len(nxt) == len(cur):
                continue
            chosen.append(c)
            cur = nxt
            if len({asked(pos) for pos in cur}) == 1:
                break
        else:
            continue
        for j in reversed(range(len(chosen))):
            test = chosen[:j] + chosen[j + 1:]
            sub = [pos for pos in allperms if all(_circ_holds(c, pos) for c in test)]
            if len({asked(pos) for pos in sub}) == 1:
                chosen = test
        if 4 <= len(chosen) <= 6 and any(c[0] == "abs" for c in chosen):
            break
    else:
        raise RuntimeError("gagal membuat analitis melingkar")
    chosen.sort(key=lambda c: (c[0] != "abs", rng.random()))
    phr = {
        "abs": lambda c: f"{persons[c[1]]} duduk di kursi nomor {c[2] + 1}.",
        "adj": lambda c: f"{persons[c[1]]} dan {persons[c[2]]} duduk bersebelahan.",
        "opp": lambda c: f"{persons[c[1]]} duduk berhadapan dengan {persons[c[2]]}.",
        "notadj": lambda c: f"{persons[c[1]]} dan {persons[c[2]]} tidak duduk bersebelahan.",
        "next": lambda c: f"{persons[c[2]]} duduk tepat setelah {persons[c[1]]} searah jarum jam.",
    }
    clues = [phr[c[0]](c) for c in chosen]
    if kind == "who":
        q = f"Siapa yang duduk di kursi nomor {k + 1}?"
        ans, opts = persons[ans_val], persons[:]
    else:
        q = f"{persons[p]} duduk di kursi nomor ...."
        ans, opts = f"Kursi nomor {ans_val + 1}", [f"Kursi nomor {j + 1}" for j in range(6)]
    body = ("Enam orang duduk mengelilingi sebuah meja bundar dengan enam kursi bernomor 1 sampai 6 yang disusun searah jarum jam (kursi 6 bersebelahan dengan kursi 1). "
            "Nama keenamnya adalah " + ", ".join(persons[:-1]) + ", dan " + persons[-1] + ".\n\n" + "\n".join(f"{i + 1}. {c}" for i, c in enumerate(clues)) + f"\n\n{q}")
    steps, cur = [allperms], allperms
    for c in chosen:
        cur = [pos for pos in cur if _circ_holds(c, pos)]
        steps.append(cur)
    table = _cand_table(persons, steps, lambda k: str(k + 1), ["Awal"] + [f"Petunjuk {i + 1}" for i in range(len(chosen))])
    assert len({asked(pos) for pos in cur}) == 1
    concl = f"Hanya **{ans}** yang cocok." if kind == "who" else f"{persons[p]} hanya bisa duduk di **kursi nomor {ans_val + 1}**."

    def explain(L):
        return (
            "**Langkah:** catat kursi yang masih mungkin untuk tiap orang, lalu persempit dengan setiap petunjuk (angka = nomor kursi yang masih mungkin).\n\n" + table + f"\n\n{concl}\n\n"
            "> **Trik cepat:** pada meja bundar, kunci dulu satu orang di kursi tertentu supaya putarannya tidak ambigu. "
            "Kursi yang berhadapan selalu berselisih 3 nomor (1 dengan 4, 2 dengan 5, 3 dengan 6), dan kursi 6 bersebelahan dengan kursi 1."
        )
    return make_item(f"tiu-analitis-{start:03d}", "Analitis", body, ans, [x for x in opts if x != ans], explain, rng, difficulty=3)


def gen_analitis_hari(rng, start=1):
    OFF = {"kemarin": -1, "hari ini": 0, "besok": 1, "lusa": 2, "dua hari lalu": -2}
    for _ in range(3000):
        today = rng.randrange(7)
        pool = []
        for lab, off in OFF.items():
            if lab == "hari ini":
                continue
            cand = [d for d in range(7) if (today + off) % 7 != d]
            for _k in range(2):
                size = rng.choice([2, 3])
                pool.append((lab, tuple(sorted(rng.sample(cand, size)))))
        rng.shuffle(pool)
        chosen, cur = [], set(range(7))
        for lab, days in pool:
            nxt = {t for t in cur if all((t + OFF[lab]) % 7 != d for d in days)}
            if nxt == cur:
                continue
            chosen.append((lab, days))
            cur = nxt
            if len(cur) == 1:
                break
        if len(cur) != 1 or cur != {today}:
            continue
        for j in reversed(range(len(chosen))):
            test = chosen[:j] + chosen[j + 1:]
            s = {t for t in range(7) if all((t + OFF[lab]) % 7 != d for lab, days in test for d in days)}
            if len(s) == 1:
                chosen = test
        if len(chosen) >= 3:
            break
    else:
        raise RuntimeError("gagal membuat analitis hari")

    def names(days):
        n = [DAYS7[d] for d in days]
        return n[0] + " atau " + n[1] if len(n) == 2 else ", ".join(n[:-1]) + ", atau " + n[-1]
    clues = [f"{lab.capitalize()} bukan hari {names(days)}." for lab, days in chosen]
    body = "Perhatikan informasi berikut.\n\n" + "\n".join(f"{i + 1}. {c}" for i, c in enumerate(clues)) + "\n\nHari ini adalah hari ...."
    steps, cur = [], set(range(7))
    rows = [["Awal", "semua hari"]]
    for i, (lab, days) in enumerate(chosen):
        banned = sorted({(d - OFF[lab]) % 7 for d in days})
        cur = {t for t in cur if t not in banned}
        rows.append([f"{lab.capitalize()} bukan {names(days).replace(', atau ', '/').replace(', ', '/')}", f"hari ini bukan {', '.join(DAYS7[b] for b in banned)}. Sisa: {', '.join(DAYS7[t] for t in sorted(cur))}"])
    assert cur == {today}
    ans = DAYS7[today]
    pool_opts = [DAYS7[d] for d in range(7) if d != today]
    rng.shuffle(pool_opts)

    def explain(L):
        return (
            "**Langkah:** ubah setiap pernyataan menjadi larangan untuk *hari ini*, lalu coret dari daftar tujuh hari.\n\n" + md_table(["Pernyataan", "Akibatnya untuk hari ini"], rows) +
            f"\n\nSisa satu hari: **{ans}**.\n\n"
            "> **Trik cepat:** *kemarin bukan Senin* berarti hari ini bukan Selasa (geser maju satu hari), *besok bukan Selasa* berarti hari ini bukan Senin (geser mundur satu hari). "
            "Geser dulu semuanya ke acuan yang sama (hari ini), baru coret."
        )
    return make_item(f"tiu-analitis-{start:03d}", "Analitis", body, ans, pool_opts, explain, rng, difficulty=3)


def gen_analitis(rng, n_items, start=1):
    plan = (["kursi", "kursi", "antre", "jadwal", "melingkar", "melingkar", "melingkar", "melingkar", "hari", "hari", "hari", "hari"] * 3)[:n_items]
    rng.shuffle(plan)
    items = []
    for i, t in enumerate(plan):
        sid = start + i
        if t in FRAMES:
            it = gen_analitis_linear(rng, t, sid)
        elif t == "melingkar":
            it = gen_analitis_melingkar(rng, sid)
        else:
            it = gen_analitis_hari(rng, sid)
        items.append(it)
    return items
