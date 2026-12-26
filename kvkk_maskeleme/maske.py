"""Bulunan verileri geri çevrilebilir etiketlerle değiştirir."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from .tespit import bul


class SizintiHatasi(RuntimeError):
    """Dışarı gidecek metinde maskelenmemiş veri kaldı."""


def _sade(tur: str, deger: str) -> str:
    """Aynı numaranın farklı yazımları aynı etiketi alsın."""
    if tur == "EPOSTA":
        return deger.lower()
    sade = re.sub(r"[\s().-]", "", deger).upper()
    if tur == "TELEFON":
        return sade.removeprefix("+90").removeprefix("0")
    return sade


@dataclass
class Maskeleyici:
    """Bir konuşma boyunca aynı değere hep aynı etiketi verir.

    Eşleme tablosu yalnızca bellekte durur; diske ya da modele gitmez.
    """

    _etiket: dict[tuple[str, str], str] = field(default_factory=dict)
    _asil: dict[str, str] = field(default_factory=dict)
    _sayac: Counter[str] = field(default_factory=Counter)

    def maskele(self, metin: str) -> str:
        parcalar, son = [], 0
        for b in bul(metin):
            anahtar = (b.tur, _sade(b.tur, b.deger))
            if anahtar not in self._etiket:
                self._sayac[b.tur] += 1
                etiket = f"[{b.tur}_{self._sayac[b.tur]}]"
                self._etiket[anahtar] = etiket
                self._asil[etiket] = b.deger
            parcalar += [metin[son : b.baslangic], self._etiket[anahtar]]
            son = b.bitis
        return "".join(parcalar) + metin[son:]

    def geri_ac(self, metin: str) -> str:
        return re.sub(r"\[[A-Z]+_\d+\]", lambda m: self._asil.get(m.group(), m.group()), metin)

    def sizinti_kontrol(self, metin: str) -> None:
        """Gönderimden hemen önceki son kapı."""
        kalan = {b.tur for b in bul(metin)}
        if kalan:
            raise SizintiHatasi(f"Maskelenmemiş veri: {', '.join(sorted(kalan))}")
