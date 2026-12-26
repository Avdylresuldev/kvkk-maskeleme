"""Yapay veriyle kesinlik ve duyarlılık ölçer: python degerlendir.py

Veri rastgele üretilir (sabit tohumla). Zorlaştırmak için sağlaması bozuk
numaralar, sipariş numaraları ve fatura numaraları da metne karıştırılır.
"""

from __future__ import annotations

import random
from collections import Counter

from kvkk_maskeleme import bul
from kvkk_maskeleme.tespit import iban_gecerli, kart_gecerli, tckn_gecerli


def tckn(r: random.Random) -> str:
    d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(8)]
    d.append((sum(d[0:9:2]) * 7 - sum(d[1:8:2])) % 10)
    d.append(sum(d) % 10)
    return "".join(map(str, d))


def iban(r: random.Random) -> str:
    govde = "".join(str(r.randint(0, 9)) for _ in range(22))
    kontrol = 98 - int(govde + "292700") % 97  # T=29, R=27
    s = f"TR{kontrol:02d}{govde}"
    return s if r.random() < 0.5 else " ".join(s[i : i + 4] for i in range(0, 26, 4))


def kart(r: random.Random) -> str:
    d = [4] + [r.randint(0, 9) for _ in range(14)]
    for son in range(10):
        s = "".join(map(str, d)) + str(son)
        if kart_gecerli(s):
            return s if r.random() < 0.5 else " ".join(s[i : i + 4] for i in range(0, 16, 4))
    raise AssertionError


def telefon(r: random.Random) -> str:
    a, b, c, e = r.randint(530, 559), r.randint(0, 999), r.randint(0, 99), r.randint(0, 99)
    return r.choice(["0{} {:03d} {:02d} {:02d}", "+90 {} {:03d} {:02d} {:02d}", "0{}{:03d}{:02d}{:02d}",
                     "0({}) {:03d} {:02d} {:02d}", "{} {:03d} {:02d} {:02d}"]).format(a, b, c, e)


def bozuk(uret, gecerli, r: random.Random) -> str:
    while True:
        s = uret(r)
        i = r.randrange(5, len(s))
        if s[i].isdigit():
            s = s[:i] + str((int(s[i]) + r.randint(1, 9)) % 10) + s[i + 1 :]
            if not gecerli(s):
                return s


def ornek(r: random.Random) -> tuple[str, list[tuple[str, str]], list[str]]:
    gercek = [("TCKN", tckn(r)), ("IBAN", iban(r)), ("KART", kart(r)), ("TELEFON", telefon(r)),
              ("EPOSTA", f"kisi{r.randint(1, 999)}@example.com"),
              ("PLAKA", f"{r.randint(1, 81):02d} {r.choice(['ABC', 'KLM'])} {r.randint(100, 999)}")]
    tuzak = [bozuk(tckn, tckn_gecerli, r), bozuk(iban, iban_gecerli, r), bozuk(kart, kart_gecerli, r),
             f"FTR2026{r.randint(0, 999999999):09d}", f"{r.randint(1, 31)} OCAK 2026"]
    r.shuffle(gercek)
    gercek = gercek[: r.randint(1, 4)]
    secili = r.sample(tuzak, 2)
    parcalar = [v for _, v in gercek] + secili
    r.shuffle(parcalar)
    return "Kayıt: " + "; ".join(parcalar) + ".", gercek, secili


def olc(adet: int = 2000, tohum: int = 7) -> dict[str, tuple[int, int, int]]:
    r = random.Random(tohum)
    dogru, yanlis, kacan = Counter(), Counter(), Counter()
    for _ in range(adet):
        metin, gercek, _ = ornek(r)
        bulunan, beklenen = Counter((b.tur, b.deger) for b in bul(metin)), Counter(gercek)
        for (tur, _), n in (bulunan & beklenen).items():
            dogru[tur] += n
        for (tur, _), n in (bulunan - beklenen).items():
            yanlis[tur] += n
        for (tur, _), n in (beklenen - bulunan).items():
            kacan[tur] += n
    return {t: (dogru[t], yanlis[t], kacan[t]) for t in sorted(dogru | yanlis | kacan)}


if __name__ == "__main__":
    print(f"{'Tür':<9}{'Doğru':>7}{'Yanlış':>8}{'Kaçan':>7}{'Kesinlik':>10}{'Duyarlılık':>12}")
    for tur, (d, y, k) in olc().items():
        print(f"{tur:<9}{d:>7}{y:>8}{k:>7}{d / max(d + y, 1):>10.1%}{d / max(d + k, 1):>12.1%}")
