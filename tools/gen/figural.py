"""Generator TIU figural (SVG): serial gambar, analogi gambar, penalaran matriks.
Kunci dihitung dari aturan, dan pengecoh dibuat dengan mengubah atribut yang bisa dilihat."""
import itertools
import math

from .common import make_svg_item, md_table

STROKE = "#14213D"
LINE = "#9AA7B8"
FILLC = {"putih": "#FFFFFF", "abu": "#B7C0CF", "hitam": "#14213D"}
FILL_ORDER = ["putih", "abu", "hitam"]
SHAPES = ["lingkaran", "persegi", "segitiga", "belah ketupat", "segilima"]
DIRS = {0: "atas", 45: "serong kanan atas", 90: "kanan", 135: "serong kanan bawah", 180: "bawah", 225: "serong kiri bawah", 270: "kiri", 315: "serong kiri atas"}
POS = {1: [(50, 50)], 2: [(32, 50), (68, 50)], 3: [(50, 29), (30, 69), (70, 69)], 4: [(30, 30), (70, 30), (30, 70), (70, 70)]}
RAD = {1: 26, 2: 16, 3: 14, 4: 14}
CORNERS = [(30, 30), (70, 30), (70, 70), (30, 70), (50, 50)]
CORNER_NAME = ["kiri atas", "kanan atas", "kanan bawah", "kiri bawah", "tengah"]


def S(shape, fill, n=1, rot=0):
    if shape in ("lingkaran", "segilima"):
        rot = 0
    if shape in ("persegi", "belah ketupat"):
        rot = 0
    return {"k": "s", "shape": shape, "fill": fill, "n": n, "rot": rot % 360}


def DOTS(mask):
    return {"k": "d", "mask": frozenset(mask)}


def CORNER(pos):
    return {"k": "c", "pos": pos}


def vkey(c):
    if c["k"] == "s":
        return ("s", c["shape"], c["fill"], c["n"], c["rot"])
    if c["k"] == "d":
        return ("d", c["mask"])
    return ("c", c["pos"])


def desc(c):
    if c["k"] == "s":
        t = f"{c['shape']} {c['fill']}"
        if c["n"] > 1:
            t = f"{c['n']} {t}"
        if c["shape"] in ("segitiga", "panah"):
            t += f", menghadap {DIRS[c['rot']]}"
        return t
    if c["k"] == "d":
        return "titik di posisi " + ", ".join(str(i + 1) for i in sorted(c["mask"]))
    return "titik di " + CORNER_NAME[c["pos"]]


def _pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def piece(shape, cx, cy, r, fill, rot):
    f = f'fill="{FILLC[fill]}" stroke="{STROKE}" stroke-width="2.5" stroke-linejoin="round"'
    tr = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    if shape == "lingkaran":
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" {f}/>'
    if shape == "persegi":
        return f'<rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" {f}/>'
    if shape == "segitiga":
        pts = [(cx, cy - r), (cx + 0.95 * r, cy + 0.75 * r), (cx - 0.95 * r, cy + 0.75 * r)]
    elif shape == "belah ketupat":
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    elif shape == "segilima":
        pts = [(cx + r * math.cos(math.radians(-90 + 72 * i)), cy + r * math.sin(math.radians(-90 + 72 * i))) for i in range(5)]
    else:  # panah
        pts = [(cx, cy - r), (cx + 0.7 * r, cy), (cx + 0.25 * r, cy), (cx + 0.25 * r, cy + r), (cx - 0.25 * r, cy + r), (cx - 0.25 * r, cy), (cx - 0.7 * r, cy)]
    return f'<polygon points="{_pts(pts)}" {f}{tr}/>'


def cell_inner(c):
    if c["k"] == "s":
        return "".join(piece(c["shape"], x, y, RAD[c["n"]], c["fill"], c["rot"]) for x, y in POS[c["n"]])
    if c["k"] == "d":
        out = []
        for i in range(9):
            x, y = 25 + 25 * (i % 3), 25 + 25 * (i // 3)
            out.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{STROKE}"/>' if i in c["mask"] else f'<circle cx="{x}" cy="{y}" r="2.5" fill="#D5DBE6"/>')
        return "".join(out)
    x, y = CORNERS[c["pos"]]
    return f'<rect x="18" y="18" width="64" height="64" fill="none" stroke="{STROKE}" stroke-width="2.5"/><circle cx="{x}" cy="{y}" r="8" fill="{STROKE}"/>'


def cell_g(c, x, y, unknown=False):
    if unknown:
        return (f'<g transform="translate({x} {y})"><rect x="1" y="1" width="98" height="98" rx="4" fill="#F3F6FB" stroke="{STROKE}" stroke-width="2" stroke-dasharray="6 5"/>'
                f'<text x="50" y="52" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" font-size="46" font-weight="700" fill="{STROKE}">?</text></g>')
    return f'<g transform="translate({x} {y})"><rect x="1" y="1" width="98" height="98" rx="4" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>{cell_inner(c)}</g>'


def svg_wrap(w, h, inner, label, maxw=None):
    style = f' style="max-width:{maxw or w}px;width:100%;height:auto"'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"{style}>{inner}</svg>'


def option_svg(c):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="84" height="84" role="img" aria-label="{desc(c)}">{cell_g(c, 0, 0)}</svg>'


def serial_svg(cells, label):
    inner = "".join(cell_g(c, i * 108, 0) for i, c in enumerate(cells)) + cell_g(None, len(cells) * 108, 0, unknown=True)
    w = (len(cells) + 1) * 108 - 8
    return svg_wrap(w, 100, inner, label, maxw=w)


def matrix_svg(rows, label):
    n = len(rows)
    inner = ""
    for r in range(n):
        for c in range(n):
            cell = rows[r][c]
            inner += cell_g(cell, c * 108, r * 108, unknown=(r == n - 1 and c == n - 1))
    w = n * 108 - 8
    return svg_wrap(w, w, inner, label, maxw=w if n == 3 else 230)


def analogi_svg(a, b, c, label):
    t = lambda x, s: f'<text x="{x}" y="52" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" font-size="34" font-weight="700" fill="{STROKE}">{s}</text>'
    inner = cell_g(a, 0, 0) + t(110, ":") + cell_g(b, 120, 0) + t(240, "::") + cell_g(c, 260, 0) + t(370, ":") + cell_g(None, 380, 0, unknown=True)
    return svg_wrap(480, 100, inner, label, maxw=480)


# ---------------------------------------------------------------- pengecoh
def attr_values(c, rot_set, shape_set):
    if c["k"] != "s":
        return []
    out = []
    for f in FILL_ORDER:
        if f != c["fill"]:
            out.append(("fill", S(c["shape"], f, c["n"], c["rot"])))
    for sh in shape_set:
        if sh != c["shape"]:
            out.append(("shape", S(sh, c["fill"], c["n"], c["rot"] if sh in ("segitiga", "panah") else 0)))
    for n in range(1, 5):
        if n != c["n"]:
            out.append(("n", S(c["shape"], c["fill"], n, c["rot"])))
    if c["shape"] in ("segitiga", "panah"):
        for r in rot_set:
            if r != c["rot"]:
                out.append(("rot", S(c["shape"], c["fill"], c["n"], r)))
    return out


def pick_distractors(correct, rng, rot_set=(0, 90, 180, 270), shape_set=SHAPES, extra=()):
    """Pengecoh: kandidat khusus (extra) dulu, lalu perubahan satu atribut, lalu dua atribut."""
    seen = {vkey(correct)}
    out = []

    def add(cell):
        k = vkey(cell)
        if k not in seen and len(out) < 4:
            seen.add(k)
            out.append(cell)

    for e in extra:
        add(e)
    singles = attr_values(correct, rot_set, shape_set)
    rng.shuffle(singles)
    for _, cl in singles[:6]:
        add(cl)
    pairs = []
    for (a1, c1), (a2, c2) in itertools.combinations(singles, 2):
        if a1 != a2:
            merged = dict(c1)
            for key in ("fill", "shape", "n", "rot"):
                if c1[key] != correct[key]:
                    merged[key] = c1[key]
                if c2[key] != correct[key]:
                    merged[key] = c2[key]
            pairs.append(S(merged["shape"], merged["fill"], merged["n"], merged["rot"]))
    rng.shuffle(pairs)
    for cl in pairs:
        add(cl)
    if len(out) < 4:
        raise RuntimeError("pengecoh figural kurang")
    return out


def why_wrong(correct, other):
    if correct["k"] == "d":
        extra = sorted(other["mask"] - correct["mask"])
        miss = sorted(correct["mask"] - other["mask"])
        bits = []
        if extra:
            bits.append("kelebihan titik di posisi " + ", ".join(str(i + 1) for i in extra))
        if miss:
            bits.append("kekurangan titik di posisi " + ", ".join(str(i + 1) for i in miss))
        return "; ".join(bits)
    if correct["k"] == "c":
        return f"titik seharusnya di {CORNER_NAME[correct['pos']]}"
    bits = []
    if other["fill"] != correct["fill"]:
        bits.append(f"isi seharusnya {correct['fill']}")
    if other["shape"] != correct["shape"]:
        bits.append(f"bentuk seharusnya {correct['shape']}")
    if other["n"] != correct["n"]:
        bits.append(f"jumlah seharusnya {correct['n']}")
    if other["rot"] != correct["rot"] and correct["shape"] in ("segitiga", "panah"):
        bits.append(f"arah seharusnya {DIRS[correct['rot']]}")
    return "; ".join(bits)


def build(qid, kategori, body, body_svg, correct, distractors, steps_md, trick, rng, difficulty=2, table=None):
    opts = [(option_svg(d), desc(d)) for d in distractors]

    def explain(ans, letters):
        rows = [[letters[desc(d)], why_wrong(correct, d)] for d in sorted(distractors, key=lambda d: letters[desc(d)])]
        return (
            "**Langkah:**\n" + steps_md + ("\n\n" + table if table else "") + f"\n\nJawaban yang melengkapi: **{desc(correct)}**.\n\n**Kenapa pilihan lain salah?**\n\n" +
            md_table(["Opsi", "Kesalahannya"], rows) + f"\n\n> **Trik cepat:** {trick}"
        )
    return make_svg_item(qid, kategori, body, body_svg, option_svg(correct), desc(correct), opts, explain, rng, difficulty)


# ---------------------------------------------------------------- SERIAL
def serial_rot(rng):
    shape = rng.choice(["segitiga", "panah"])
    step = rng.choice([90, -90, 45] if shape == "panah" else [90, -90])
    r0 = rng.choice(range(0, 360, 90))
    fill = rng.choice(FILL_ORDER)
    cells = [S(shape, fill, 1, r0 + step * i) for i in range(5)]
    cells, nxt = cells[:4], cells[4]
    sd = "searah jarum jam" if step > 0 else "berlawanan arah jarum jam"
    steps = (f"1. Perhatikan apa yang berubah dari gambar ke gambar. Bentuk, isi, dan jumlah tetap; yang berubah hanya arah {shape}.\n"
             f"2. Arahnya: {', '.join(DIRS[c['rot']] for c in cells)}. Tiap langkah berputar {abs(step)}° {sd}.\n3. Langkah berikutnya: {DIRS[nxt['rot']]}.")
    trick = "ubah soal menjadi satu pertanyaan: *atribut mana yang berubah?* Kalau hanya arah yang berubah, cukup hitung besar putaran per langkah lalu lanjutkan satu langkah lagi."
    extra = [S(shape, fill, 1, nxt["rot"] + step), S(shape, fill, 1, cells[-1]["rot"]), S(shape, fill, 1, nxt["rot"] + 180)]
    return cells, nxt, steps, trick, dict(rot_set=range(0, 360, 90 if shape == "segitiga" else 45), shape_set=[shape], extra=extra), 2


def serial_fill(rng):
    shape = rng.choice(SHAPES)
    order = rng.sample(FILL_ORDER, 3)
    off = rng.randrange(3)
    seq = [order[(off + i) % 3] for i in range(6)]
    cells = [S(shape, f) for f in seq[:5]]
    nxt = S(shape, seq[5])
    steps = (f"1. Bentuk ({shape}), jumlah, dan arah tetap. Yang berubah hanya isi (warna).\n2. Isinya berurutan: {', '.join(seq[:5])}, lalu berulang tiap 3 gambar ({', '.join(order)}).\n"
             f"3. Gambar ke-6 sama dengan gambar ke-3: isi **{seq[5]}**.")
    trick = "pola yang berulang tiap 3 gambar berarti gambar ke-n sama dengan gambar ke-(n − 3). Cukup lompat tiga gambar ke belakang."
    return cells, nxt, steps, trick, dict(), 1


def serial_shape(rng):
    shapes = rng.sample(["lingkaran", "persegi", "segitiga", "belah ketupat", "segilima"], 3)
    fills = rng.sample(["putih", "hitam", "abu"], 2)
    seq = [(shapes[i % 3], fills[i % 2]) for i in range(6)]
    cells = [S(*seq[i]) for i in range(5)]
    nxt = S(*seq[5])
    steps = (f"1. Dua atribut berubah sekaligus: bentuk berputar tiap 3 gambar ({', '.join(shapes)}) dan isi bergantian tiap 2 gambar ({fills[0]}, {fills[1]}).\n"
             f"2. Gambar ke-6: bentuk ke-6 → {seq[5][0]} (posisi ke-3 dalam siklus bentuk), isi ke-6 → {seq[5][1]} (posisi genap dalam siklus isi).")
    trick = "kalau dua atribut berubah, pisahkan: telusuri bentuk saja, lalu isi saja. Siklus yang berbeda panjang (3 dan 2) baru sama setelah 6 gambar."
    return cells, nxt, steps, trick, dict(), 2


def serial_corner(rng):
    step = rng.choice([1, 3])
    p0 = rng.randrange(4)
    pos = [(p0 + step * i) % 4 for i in range(5)]
    cells = [CORNER(p) for p in pos[:4]]
    nxt = CORNER(pos[4])
    sd = "searah jarum jam" if step == 1 else "berlawanan arah jarum jam"
    steps = (f"1. Titik berpindah antar sudut persegi. Urutan posisinya: {', '.join(CORNER_NAME[p] for p in pos[:4])}.\n"
             f"2. Titik berpindah satu sudut tiap langkah {sd}, jadi berikutnya di **{CORNER_NAME[pos[4]]}**.")
    trick = "beri nomor sudut 1 sampai 4 searah jarum jam, lalu catat perpindahannya sebagai angka (mis. 1, 2, 3, 4). Pola angka lebih mudah dilihat daripada pola gambar."
    return cells, nxt, steps, trick, dict(), 1


def serial_rotfill(rng):
    step = rng.choice([90, -90])
    r0 = rng.choice(range(0, 360, 90))
    fills = rng.sample(["putih", "hitam", "abu"], 2)
    cells = [S("segitiga", fills[i % 2], 1, r0 + step * i) for i in range(5)]
    nxt = S("segitiga", fills[5 % 2], 1, r0 + step * 5)
    cells = cells[:5]
    steps = (f"1. Dua atribut berubah bersamaan: arah segitiga berputar {abs(step)}° tiap langkah ({'searah' if step > 0 else 'berlawanan arah'} jarum jam) dan isi bergantian {fills[0]}, {fills[1]}.\n"
             f"2. Gambar ke-6: arah {DIRS[nxt['rot']]}, isi {nxt['fill']}.")
    trick = "tulis dua daftar singkat, satu untuk arah dan satu untuk isi, lalu lanjutkan masing-masing satu langkah."
    extra = [S("segitiga", nxt["fill"], 1, nxt["rot"] + 180), S("segitiga", fills[0 if nxt["fill"] == fills[1] else 1], 1, nxt["rot"])]
    return cells, nxt, steps, trick, dict(shape_set=["segitiga"], extra=extra), 3


SERIAL_PLAN = ["rot"] * 3 + ["fill"] * 3 + ["shape"] * 3 + ["corner"] * 3 + ["rotfill"] * 2


def gen_serial(rng, n_items, start=1):
    fn = {"rot": serial_rot, "fill": serial_fill, "shape": serial_shape, "corner": serial_corner, "rotfill": serial_rotfill}
    plan = (SERIAL_PLAN * (n_items // len(SERIAL_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    for t in plan:
        for _ in range(100):
            cells, nxt, steps, trick, kw, diff = fn[t](rng)
            sig = tuple(vkey(c) for c in cells)
            if sig in seen:
                continue
            seen.add(sig)
            break
        if nxt["k"] == "c":
            dist = [CORNER(p) for p in range(5) if p != nxt["pos"]]
        else:
            dist = pick_distractors(nxt, rng, **kw)
        label = "Deret gambar: " + "; ".join(desc(c) for c in cells) + "; lalu satu gambar yang hilang"
        body = "Perhatikan deret gambar berikut. Gambar manakah yang menggantikan tanda tanya (?)"
        items.append(build(f"tiu-serial-{start + len(items):03d}", "Serial gambar", body, serial_svg(cells, label), nxt, dist, steps, trick, rng, diff))
    return items


# ---------------------------------------------------------------- ANALOGI
ROT_SHAPES = ["segitiga", "panah"]


def op_rot(k):
    def f(c):
        return S(c["shape"], c["fill"], c["n"], c["rot"] + k)
    return f, f"diputar {abs(k)}° {'searah' if k > 0 else 'berlawanan arah'} jarum jam", "rot"


def op_invert():
    m = {"putih": "hitam", "hitam": "putih", "abu": "abu"}

    def f(c):
        return S(c["shape"], m[c["fill"]], c["n"], c["rot"])
    return f, "isinya dibalik (putih menjadi hitam, hitam menjadi putih)", "fill"


def op_add():
    def f(c):
        return S(c["shape"], c["fill"], c["n"] + 1, c["rot"])
    return f, "jumlahnya bertambah satu", "n"


NEXT = {"lingkaran": "persegi", "persegi": "segitiga", "segitiga": "belah ketupat", "belah ketupat": "segilima", "segilima": "lingkaran"}


def op_shape():
    def f(c):
        sh = NEXT[c["shape"]]
        return S(sh, c["fill"], c["n"], 0)
    return f, "bentuknya berganti ke bentuk berikutnya (lingkaran → persegi → segitiga → belah ketupat → segilima → lingkaran)", "shape"


def gen_analogi(rng, n_items, start=1):
    plan_ops = [["rot"], ["rot"], ["invert"], ["invert"], ["add"], ["add"], ["shape"], ["shape"], ["rot", "invert"], ["rot", "invert"], ["add", "invert"], ["add", "invert"]]
    plan = (plan_ops * (n_items // len(plan_ops) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    for ops in plan:
        for _ in range(300):
            fns = []
            for o in ops:
                if o == "rot":
                    fns.append(op_rot(rng.choice([90, -90, 180])))
                elif o == "invert":
                    fns.append(op_invert())
                elif o == "add":
                    fns.append(op_add())
                else:
                    fns.append(op_shape())
            need_rot = any(x[2] == "rot" for x in fns)
            need_fillbw = any(x[2] == "fill" for x in fns)
            shapes = ROT_SHAPES if need_rot else SHAPES
            fills = ["putih", "hitam"] if need_fillbw else FILL_ORDER

            def rand_cell():
                sh = rng.choice(shapes)
                return S(sh, rng.choice(fills), rng.randint(1, 2) if any(x[2] == "n" for x in fns) else rng.choice([1, 1, 2]), rng.choice([0, 90, 180, 270]) if sh in ROT_SHAPES else 0)
            a, c = rand_cell(), rand_cell()
            if vkey(a) == vkey(c) or a["shape"] == c["shape"] and a["fill"] == c["fill"] and a["n"] == c["n"]:
                continue
            ap = lambda cell: _apply(fns, cell)
            b, d = ap(a), ap(c)
            if d["n"] > 4 or b["n"] > 4 or vkey(a) == vkey(b):
                continue
            sig = (vkey(a), vkey(c), tuple(x[2] for x in fns))
            if sig in seen:
                continue
            seen.add(sig)
            break
        else:
            raise RuntimeError("gagal analogi")
        # pengecoh khusus: c tanpa perubahan, dan hanya sebagian operasi
        extra = [c]
        if len(fns) > 1:
            extra += [fns[0][0](c), fns[1][0](c)]
        rot_set = range(0, 360, 90)
        dist = pick_distractors(d, rng, rot_set=rot_set, shape_set=shapes, extra=extra)
        label = f"Analogi gambar: {desc(a)} berbanding {desc(b)}, sama seperti {desc(c)} berbanding satu gambar yang hilang"
        names = " dan ".join(x[1] for x in fns)
        steps = (f"1. Bandingkan gambar pertama dengan gambar kedua: **{desc(a)}** menjadi **{desc(b)}**. Perubahannya: {names}.\n"
                 f"2. Terapkan perubahan yang sama pada gambar ketiga: **{desc(c)}** → **{desc(d)}**.")
        trick = "ubah analogi menjadi satu kalimat perubahan (*A berubah menjadi B karena ...*), lalu terapkan kalimat itu persis ke gambar ketiga. Kalau ada dua perubahan, terapkan keduanya."
        body = "Perhatikan analogi gambar berikut. Gambar manakah yang menggantikan tanda tanya (?)"
        items.append(build(f"tiu-analogi-{start + len(items):03d}", "Analogi gambar", body, analogi_svg(a, b, c, label), d, dist, steps, trick, rng, 2 if len(fns) == 1 else 3))
    return items


def _apply(fns, cell):
    for f, _, _ in fns:
        cell = f(cell)
    return cell


# ---------------------------------------------------------------- MATRIKS
def cell_row_table(rows, with_unknown=True):
    n = len(rows)
    out = []
    for r in range(n):
        out.append([f"Baris {r + 1}"] + [("?" if (with_unknown and r == n - 1 and c == n - 1) else desc(rows[r][c])) for c in range(n)])
    return md_table([""] + [f"Kolom {c + 1}" for c in range(n)], out)


def m_latin(rng):
    shapes = rng.sample(SHAPES, 3)
    fills = rng.sample(FILL_ORDER, 3)
    rows = [[S(shapes[(r + c) % 3], fills[r]) for c in range(3)] for r in range(3)]
    steps = ("1. Periksa bentuk: setiap baris dan setiap kolom memuat ketiga bentuk sekali saja (tidak ada yang berulang).\n"
             f"2. Periksa isi: dalam satu baris isinya sama. Baris 1 {fills[0]}, baris 2 {fills[1]}, baris 3 {fills[2]}.\n"
             f"3. Sel kosong ada di baris 3, jadi isinya **{fills[2]}**. Bentuk yang belum muncul di baris 3 dan kolom 3 adalah **{rows[2][2]['shape']}**.")
    trick = "periksa satu atribut dalam satu waktu. Untuk pola kotak Latin (tiap baris dan kolom berisi semua unsur sekali), cukup cari unsur yang belum muncul."
    return rows, steps, trick, dict(shape_set=shapes), 2


def m_count(rng):
    shapes = rng.sample(SHAPES, 3)
    fills = rng.sample(FILL_ORDER, 3)
    rows = [[S(shapes[r], fills[(r + c) % 3], c + 1) for c in range(3)] for r in range(3)]
    steps = ("1. Periksa jumlah: bertambah 1 setiap kolom (1, 2, 3).\n"
             f"2. Periksa bentuk: tetap dalam satu baris (baris 3 = {shapes[2]}).\n"
             f"3. Periksa isi: tiap baris dan kolom memuat ketiga isi sekali saja. Di baris 3 sudah ada {rows[2][0]['fill']} dan {rows[2][1]['fill']}, jadi sel kosong **{rows[2][2]['fill']}**.\n"
             "4. Sel kosong: 3 buah.")
    trick = "kalau tiga atribut berubah, buat tiga baris catatan kecil (jumlah, bentuk, isi). Masing-masing biasanya punya aturan sendiri yang sederhana."
    return rows, steps, trick, dict(shape_set=shapes), 3


def m_rot(rng):
    shape = rng.choice(ROT_SHAPES)
    step = rng.choice([90, 270])
    r0 = rng.choice([0, 90, 180, 270])
    fill = rng.choice(FILL_ORDER)
    rows = [[S(shape, fill, r + 1, r0 + step * c) for c in range(3)] for r in range(3)]
    sd = "searah jarum jam" if step == 90 else "berlawanan arah jarum jam"
    steps = (f"1. Periksa arah: tiap kolom berputar 90° {sd}. Baris 3 dimulai menghadap {DIRS[rows[2][0]['rot']]}, lalu {DIRS[rows[2][1]['rot']]}, jadi sel kosong menghadap **{DIRS[rows[2][2]['rot']]}**.\n"
             "2. Periksa jumlah: baris 1 satu buah, baris 2 dua buah, baris 3 tiga buah.")
    trick = "pisahkan perubahan antar kolom (arah) dan antar baris (jumlah). Sering kali satu atribut mengikuti baris dan atribut lain mengikuti kolom."
    return rows, steps, trick, dict(shape_set=[shape]), 3


def m_dots(rng):
    rules = {
        "xor": (lambda a, b: a ^ b, "titik di kolom 3 = titik yang muncul di **tepat salah satu** dari kolom 1 dan kolom 2 (kalau muncul di keduanya, hilang)"),
        "and": (lambda a, b: a & b, "titik di kolom 3 = titik yang muncul di **kedua** kolom 1 dan kolom 2"),
        "or": (lambda a, b: a | b, "titik di kolom 3 = semua titik yang muncul di kolom 1 **atau** kolom 2"),
        "sub": (lambda a, b: a - b, "titik di kolom 3 = titik kolom 1 yang **tidak** ada di kolom 2"),
    }
    for _ in range(3000):
        name = rng.choice(list(rules))
        fn = rules[name][0]
        data = []
        for _r in range(3):
            A = set(rng.sample(range(9), rng.randint(3, 5)))
            B = set(rng.sample(range(9), rng.randint(3, 5)))
            data.append((A, B, fn(A, B)))
        if any(not t[2] for t in data) or len({frozenset(t[2]) for t in data}) < 3:
            continue
        fits = [k for k, (f, _) in rules.items() if all(f(A, B) == C for A, B, C in data[:2])]
        if fits != [name]:
            continue
        A, B, C = data[2]
        others = [rules[k][0](A, B) for k in rules if k != name]
        wrong = [o for o in others if o and o != C]
        if len({frozenset(w) for w in wrong}) < 2:
            continue
        break
    else:
        raise RuntimeError("gagal matriks titik")
    rows = [[DOTS(A), DOTS(B), DOTS(C)] for A, B, C in data]
    A, B, C = data[2]
    pos_rows = [[f"posisi {p + 1}", "ada" if p in A else "tidak", "ada" if p in B else "tidak", "ada" if p in C else "tidak"] for p in sorted(A | B)]
    steps = (f"1. Posisi titik diberi nomor 1 sampai 9, dibaca dari kiri ke kanan lalu atas ke bawah (baris atas 1-2-3, tengah 4-5-6, bawah 7-8-9).\n"
             f"2. Aturan yang cocok untuk baris 1 dan 2: {rules[name][1]}.\n3. Terapkan ke baris 3:")
    table = md_table(["Posisi", "Kolom 1", "Kolom 2", "Kolom 3 (hasil)"], pos_rows)
    trick = "bandingkan dua kolom pertama titik demi titik. Cari tahu: apakah titik yang muncul di keduanya hilang (gabungan eksklusif), tetap (gabungan), atau satu-satunya yang bertahan (irisan)?"
    extra = [DOTS(w) for w in wrong]
    return rows, steps, trick, dict(extra=extra, dots=True), 3, table


def m_ortho(rng):
    shapes = rng.sample(SHAPES, 3)
    fills = rng.sample(FILL_ORDER, 3)
    rows = [[S(shapes[(r + c) % 3], fills[(r + 2 * c) % 3]) for c in range(3)] for r in range(3)]
    steps = ("1. Periksa bentuk: tiap baris dan kolom memuat ketiga bentuk tepat sekali.\n"
             "2. Periksa isi: tiap baris dan kolom juga memuat ketiga isi tepat sekali.\n"
             f"3. Di baris 3 sudah ada {desc(rows[2][0])} dan {desc(rows[2][1])}; di kolom 3 sudah ada {desc(rows[0][2])} dan {desc(rows[1][2])}. "
             f"Yang belum muncul: bentuk **{rows[2][2]['shape']}** dan isi **{rows[2][2]['fill']}**.")
    trick = "dua aturan kotak Latin berjalan bersamaan. Selesaikan satu atribut dulu (bentuk), baru atribut kedua (isi)."
    return rows, steps, trick, dict(shape_set=shapes), 3


def m_two(rng):
    while True:
        ops = rng.sample(["invert", "add", "rot", "shape"], 2)
        if not {"rot", "shape"} <= set(ops):
            break
    mk = {"invert": op_invert, "add": op_add, "rot": lambda: op_rot(90), "shape": op_shape}
    T, Sx = mk[ops[0]](), mk[ops[1]]()
    need_rot = "rot" in ops
    shapes = ROT_SHAPES if need_rot else SHAPES
    for _ in range(200):
        sh = rng.choice(shapes)
        a = S(sh, rng.choice(["putih", "hitam"]), rng.randint(1, 2), rng.choice([0, 90, 180, 270]) if sh in ROT_SHAPES else 0)
        tr, bl = T[0](a), Sx[0](a)
        br = Sx[0](tr)
        if len({vkey(a), vkey(tr), vkey(bl), vkey(br)}) == 4 and br["n"] <= 4:
            break
    rows = [[a, tr], [bl, br]]
    steps = (f"1. Baca perubahan antar kolom (kiri ke kanan): {T[1]}.\n2. Baca perubahan antar baris (atas ke bawah): {Sx[1]}.\n"
             f"3. Sel kosong berada di baris kedua dan kolom kedua, jadi menerima **kedua perubahan sekaligus**: {desc(br)}.")
    trick = "pada matriks 2×2, satu arah panah menunjukkan satu jenis perubahan. Sel di pojok yang berseberangan dengan sel awal selalu menerima dua perubahan."
    extra = [bl, tr, a]
    return rows, steps, trick, dict(extra=extra, rot_set=range(0, 360, 90), shape_set=shapes), 2


MATRIX_PLAN = ["latin"] * 2 + ["count"] * 2 + ["rot"] * 2 + ["dots"] * 3 + ["ortho"] * 2 + ["two"] * 3


def gen_matriks(rng, n_items, start=1):
    fn = {"latin": m_latin, "count": m_count, "rot": m_rot, "dots": m_dots, "ortho": m_ortho, "two": m_two}
    plan = (MATRIX_PLAN * (n_items // len(MATRIX_PLAN) + 1))[:n_items]
    rng.shuffle(plan)
    items, seen = [], set()
    for t in plan:
        for _ in range(100):
            res = fn[t](rng)
            rows, steps, trick, kw, diff = res[:5]
            table = res[5] if len(res) > 5 else cell_row_table(rows)
            sig = tuple(vkey(c) for row in rows for c in row)
            if sig in seen:
                continue
            seen.add(sig)
            break
        n = len(rows)
        correct = rows[-1][-1]
        extra = kw.get("extra", ())
        if correct["k"] == "d":
            dist = []
            seenk = {vkey(correct)}
            for e in extra:
                if vkey(e) not in seenk and len(dist) < 4:
                    seenk.add(vkey(e))
                    dist.append(e)
            tries = 0
            while len(dist) < 4 and tries < 200:
                tries += 1
                m = set(correct["mask"])
                p = rng.randrange(9)
                m ^= {p}
                if rng.random() < 0.4:
                    m ^= {rng.randrange(9)}
                e = DOTS(m)
                if m and vkey(e) not in seenk:
                    seenk.add(vkey(e))
                    dist.append(e)
        else:
            dist = pick_distractors(correct, rng, **{k: v for k, v in kw.items() if k in ("rot_set", "shape_set", "extra")})
        label = f"Matriks gambar {n} kali {n}; sel kanan bawah kosong. " + " ".join(f"Baris {r + 1}: " + ", ".join(desc(c) for c in rows[r][: (n if r < n - 1 else n - 1)]) + "." for r in range(n))
        body = f"Perhatikan matriks gambar {n}×{n} berikut. Gambar manakah yang mengisi sel kosong (?)"
        items.append(build(f"tiu-matriks-{start + len(items):03d}", "Penalaran matriks", body, matrix_svg(rows, label), correct, dist, steps, trick, rng, diff, table=table))
    return items
