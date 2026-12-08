#!/usr/bin/env python3
"""Membangun bank soal TIU ke data/questions/tiu-*.json.

Contoh:
  python3 tools/generate_tiu.py                # seed 2026, jumlah standar (sekitar 140 soal)
  python3 tools/generate_tiu.py --scale 2      # kira-kira dua kali lipat soal
  python3 tools/generate_tiu.py --seed 7       # variasi soal berbeda

Setiap soal dihitung dari aturan lalu diverifikasi kode (lihat docstring tiap modul di tools/gen/).
Setelah generate, jalankan: npm run validate && npm run seed
"""
import argparse
import json
import sys
from pathlib import Path
import random

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gen.figural import gen_analogi, gen_matriks, gen_serial  # noqa: E402
from gen.numerik_a import gen_berhitung, gen_deret  # noqa: E402
from gen.numerik_b import gen_cerita, gen_kuantitatif  # noqa: E402
from gen.tiu_ext import gen_cerita_lanjut, gen_kali_setara, gen_kecukupan  # noqa: E402
from gen.verbal import (gen_analitis, gen_induktif_angka, gen_induktif_kesimpulan, gen_induktif_sandi, gen_silogisme)  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "questions"

BASE = dict(kecukupan=24, kali=12, cerita2=12, deret=16, hitung=12, kuant=16, cerita=16, silogisme=16, sandi=4, angka=4, analitis=12, serial=14, analogi=12, matriks=14)


def write(name, items):
    path = OUT / name
    path.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"  {name}: {len(items)} soal")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--scale", type=int, default=1)
    a = ap.parse_args()
    n = {k: v * a.scale for k, v in BASE.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    R = lambda name: random.Random(f"{a.seed}-{name}")  # aliran acak terpisah per jenis soal

    numerik = gen_deret(R("deret"), n["deret"]) + gen_berhitung(R("hitung"), n["hitung"]) + gen_kuantitatif(R("kuant"), n["kuant"]) + gen_cerita(R("cerita"), n["cerita"]) + gen_kali_setara(R("kali"), n["kali"]) + gen_cerita_lanjut(R("ceritalanjut"), n["cerita2"])
    kecukupan = gen_kecukupan(R("kecukupan"), n["kecukupan"])
    ik = gen_induktif_kesimpulan(R("kesimpulan"), 1)
    verbal = (gen_silogisme(R("silogisme"), n["silogisme"]) + ik + gen_induktif_sandi(R("sandi"), n["sandi"], 1 + len(ik)) +
              gen_induktif_angka(R("angka"), n["angka"], 1 + len(ik) + n["sandi"]) + gen_analitis(R("analitis"), n["analitis"]))
    figural = gen_serial(R("serial"), n["serial"]) + gen_analogi(R("analogi"), n["analogi"]) + gen_matriks(R("matriks"), n["matriks"])

    allitems = numerik + kecukupan + verbal + figural
    ids = [i["id"] for i in allitems]
    assert len(ids) == len(set(ids)), "id ganda"
    bodies = {}
    for it in allitems:
        key = (it["body"], it["body_svg"], tuple(o["text"] for o in it["options"]))
        assert key not in bodies, f"soal ganda: {it['id']} sama dengan {bodies[key]}"
        bodies[key] = it["id"]

    print("Menulis ke", OUT)
    write("tiu-numerik.json", numerik)
    write("tiu-kecukupan.json", kecukupan)
    write("tiu-verbal.json", verbal)
    write("tiu-figural.json", figural)
    print(f"Total TIU: {len(allitems)} soal")


if __name__ == "__main__":
    main()
