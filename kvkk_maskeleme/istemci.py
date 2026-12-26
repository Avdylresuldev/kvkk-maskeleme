"""Claude API'sinin önüne konan ince katman: gidenleri maskeler, geleni geri açar."""

from __future__ import annotations

import os
from typing import Any

from .maske import Maskeleyici

VARSAYILAN_MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")


class MaskeliIstemci:
    def __init__(self, istemci: Any = None, model: str = VARSAYILAN_MODEL):
        if istemci is None:
            import anthropic  # yalnızca gerçek çağrı yapılacaksa gerekir

            istemci = anthropic.Anthropic()
        self._istemci = istemci
        self._model = model
        self._mesajlar: list[dict[str, Any]] = []
        self.maskeleyici = Maskeleyici()

    def sor(self, metin: str, sistem: str = "Türkçe, kısa ve net cevap ver.") -> str:
        maskeli = self.maskeleyici.maskele(metin)
        maskeli_sistem = self.maskeleyici.maskele(sistem)
        self.maskeleyici.sizinti_kontrol(maskeli + "\n" + maskeli_sistem)

        mesajlar = [*self._mesajlar, {"role": "user", "content": maskeli}]
        yanit = self._istemci.messages.create(
            model=self._model,
            max_tokens=1024,
            system=maskeli_sistem
            + "\nKöşeli parantezli etiketler ([TCKN_1] gibi) gizlenmiş verilerdir; aynen koru.",
            messages=mesajlar,
        )
        cevap = "".join(b.text for b in yanit.content if b.type == "text")
        self._mesajlar = [*mesajlar, {"role": "assistant", "content": cevap}]
        return self.maskeleyici.geri_ac(cevap)
