"""Komut satırı: python -m kvkk_maskeleme dosya.txt  (dosya yoksa stdin okunur)"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .maske import Maskeleyici
from .tespit import bul

ORNEK = (
    "Merhaba, ben Deniz. TC kimlik numaram 10000000146, telefonum 0532 000 00 00.\n"
    "İadeyi TR33 0006 1005 1978 6457 8413 26 numaralı hesaba yapabilir misiniz?\n"
    "Sipariş numaram 12345678901, e-postam deniz@example.com."
)


def main() -> None:
    p = argparse.ArgumentParser(description="Metindeki kişisel verileri maskeler.")
    p.add_argument("dosya", nargs="?", help="okunacak metin dosyası")
    p.add_argument("--demo", action="store_true", help="hazır örnekle çalıştır")
    a = p.parse_args()
    if a.demo:
        metin = ORNEK
    elif a.dosya:
        metin = Path(a.dosya).read_text(encoding="utf-8")
    else:
        metin = sys.stdin.read()

    if a.demo:
        print("ASIL METİN\n" + metin + "\n\nMODELE GİDEN METİN")
    print(Maskeleyici().maskele(metin))
    if a.demo:
        print("\nBULUNANLAR")
        for b in bul(metin):
            print(f"  {b.tur:<8} {b.deger}")
        print("\nSipariş numarası da 11 haneli ama TCKN sağlamasını geçmediği için maskelenmedi.")


if __name__ == "__main__":
    main()
