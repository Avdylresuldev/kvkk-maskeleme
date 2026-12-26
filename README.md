# KVKK Maskeleme

Metni bir dil modeline göndermeden önce TC kimlik no, IBAN, kart, telefon, e-posta ve plaka bilgisini gizler; cevap gelince yerine koyar. Bağımlılığı yok.

*Masks Turkish personal data (national ID, IBAN, card, phone, email, plate) before text reaches an LLM and restores it in the reply. No dependencies.*

![Demo çıktısı](docs/demo.png)

## Çalıştır

```bash
python -m kvkk_maskeleme --demo
echo "Beni 0532 000 00 00 numarasından arayın" | python -m kvkk_maskeleme
```

Kod içinde:

```python
from kvkk_maskeleme import MaskeliIstemci

istemci = MaskeliIstemci()          # ANTHROPIC_API_KEY ve anthropic paketi gerekir
print(istemci.sor("Kimliğim 10000000146, kaydımı bulur musun?"))
# Modele giden: "Kimliğim [TCKN_1], kaydımı bulur musun?"
```

## Tasarım kararları

- **Biçim yetmez, sağlama da tutmalı.** 11 haneli her sayı TC kimlik no değildir. TCKN, IBAN (mod 97) ve kart (Luhn) algoritmayla doğrulanır; sipariş numarası boş yere gizlenmez.
- **Aynı kişiye aynı etiket.** `0532 000 00 00` ile `+90 532 000 00 00` aynı etiketi alır, model konuşmayı takip edebilir.
- **Son kapı.** Göndermeden hemen önce metin bir kez daha taranır, açık veri kaldıysa istek gitmez.
- **Eşleme tablosu dışarı çıkmaz.** Yalnızca bellekte durur.

## Ölçüm

`python degerlendir.py` 2000 yapay kayıt üretir, içine sağlaması bozuk numaralar ve fatura numaraları karıştırır.

| | İlk ölçüm | Düzeltmeden sonra |
| --- | --- | --- |
| Telefon duyarlılığı | %76,9 | %100 |
| Kart kesinliği | %88,7 | %100 |
| TCKN, IBAN, e-posta, plaka | %100 | %100 |

İlk ölçüm iki hata gösterdi: başında 0 olmayan telefonlar kaçıyordu ve bozuk bir IBAN'ın içindeki 16 hane kart sanılıyordu. İkisi için de test eklendi.

## Sınırlar

- **Ad, soyad ve adres gizlenmez.** Bunlar kuralla güvenilir biçimde bulunamaz, ayrı bir model gerekir. Tek başına KVKK uyumu sağlamaz.
- Yapay veride %100, gerçek metinde %100 demek değildir.
- Rastgele 11 haneli bir sayının sağlamayı şans eseri tutturma ihtimali yaklaşık yüzde birdir.

## Test

```bash
pip install pytest && pytest
```

[sigorta-hasar-asistani](https://github.com/Avdylresuldev/sigorta-hasar-asistani) bu kodun bir kopyasını kullanır.
