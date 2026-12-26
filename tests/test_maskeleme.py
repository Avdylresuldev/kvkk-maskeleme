from types import SimpleNamespace

import pytest

from kvkk_maskeleme import Maskeleyici, MaskeliIstemci, SizintiHatasi, bul
from kvkk_maskeleme.tespit import iban_gecerli, kart_gecerli, tckn_gecerli

TCKN = "10000000146"
IBAN = "TR33 0006 1005 1978 6457 8413 26"


@pytest.mark.parametrize(
    ("fonksiyon", "dogru", "bozuk"),
    [
        (tckn_gecerli, TCKN, "10000000147"),
        (iban_gecerli, IBAN, "TR34 0006 1005 1978 6457 8413 26"),
        (kart_gecerli, "4111 1111 1111 1111", "4111 1111 1111 1112"),
    ],
)
def test_saglama(fonksiyon, dogru, bozuk):
    assert fonksiyon(dogru)
    assert not fonksiyon(bozuk)


def test_saglamasi_tutmayan_siparis_numarasina_dokunmaz():
    metin = "Sipariş numaram 12345678901."
    assert Maskeleyici().maskele(metin) == metin


def test_ayni_numaranin_farkli_yazimlari_ayni_etiketi_alir():
    m = Maskeleyici()
    assert m.maskele("0532 000 00 00 veya +90 532 000 00 00") == "[TELEFON_1] veya [TELEFON_1]"


def test_maskele_ve_geri_ac_metni_aynen_dondurur():
    m = Maskeleyici()
    metin = f"Kimlik {TCKN}, hesap {IBAN}, posta a.b@example.com."
    assert m.geri_ac(m.maskele(metin)) == metin


def test_bilinmeyen_etiket_oldugu_gibi_kalir():
    assert Maskeleyici().geri_ac("[TCKN_9]") == "[TCKN_9]"


def test_iban_icindeki_rakamlar_ayrica_sayilmaz():
    assert [b.tur for b in bul(IBAN)] == ["IBAN"]


def test_basinda_sifir_olmayan_cep_telefonu():
    assert [b.tur for b in bul("Beni 532 000 00 00 numarasından arayın")] == ["TELEFON"]


def test_bozuk_ibanin_parcasi_kart_sanilmaz():
    # İlk 16 hanesi Luhn sağlamasını geçen ama kendisi geçersiz bir IBAN.
    assert bul("TR00 4111 1111 1111 1111 1111 11") == []


def test_sizinti_kontrolu_durdurur():
    with pytest.raises(SizintiHatasi, match="TCKN"):
        Maskeleyici().sizinti_kontrol(TCKN)


class SahteClaude:
    def __init__(self, cevap):
        self.cevap, self.istekler = cevap, []
        self.messages = self

    def create(self, **istek):
        self.istekler.append(istek)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.cevap)])


def test_istemci_modele_acik_veri_gondermez():
    sahte = SahteClaude("[TCKN_1] için kayıt açıldı.")
    istemci = MaskeliIstemci(sahte)
    assert istemci.sor(f"Kimliğim {TCKN}") == f"{TCKN} için kayıt açıldı."
    istemci.sor("Teşekkürler")
    # İkinci istekte geçmiş de gider; orada da açık numara olmamalı.
    assert len(sahte.istekler[1]["messages"]) == 3
    assert TCKN not in str(sahte.istekler)
