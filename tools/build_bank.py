#!/usr/bin/env python3
"""Membangun data/questions/twk.json dan tkp.json dari data tulisan tangan di tools/bank/.

  python3 tools/build_bank.py            # seed 2026
  python3 tools/build_bank.py --seed 7   # susunan huruf kunci yang berbeda

Untuk menambah soal: tambahkan tuple baru ke ROWS pada berkas aspek terkait, lalu jalankan skrip ini,
kemudian npm run validate dan npm run seed. Format tuple dijelaskan di tools/bank/builder.py.
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bank import (tkp_antiradikal, tkp_jejaring, tkp_pelayanan, tkp_profesional, tkp_sosbud, tkp_tik,  # noqa: E402
                  twk_bahasa, twk_bela, twk_integritas, twk_konsensus, twk_nasionalisme)
from bank.builder import build_tkp, build_twk  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "questions"
TWK = [twk_nasionalisme, twk_integritas, twk_bela, twk_konsensus, twk_bahasa]
TKP = [tkp_pelayanan, tkp_jejaring, tkp_sosbud, tkp_tik, tkp_profesional, tkp_antiradikal]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    twk, tkp = [], []
    for m in TWK:
        twk += build_twk(m.K, m.ROWS, random.Random(f"{a.seed}-{m.K}"))
    for m in TKP:
        tkp += build_tkp(m.K, m.ROWS, random.Random(f"{a.seed}-{m.K}"), default_trik=getattr(m, "TRIK", None))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "twk.json").write_text(json.dumps(twk, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (OUT / "tkp.json").write_text(json.dumps(tkp, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"twk.json: {len(twk)} soal  |  tkp.json: {len(tkp)} soal")


if __name__ == "__main__":
    main()
