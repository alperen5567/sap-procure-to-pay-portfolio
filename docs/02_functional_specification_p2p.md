# Fonksiyonel Tasarım: Uçtan Uca Satın Alma (P2P) ve Muhasebe Entegrasyonu

## 1. Procure-to-Pay (P2P) Süreç Akışı

Apex Endüstriyel bünyesindeki standart satın alma döngüsü 5 temel adımdan oluşur:

```
[1. İhtiyaç Talebi] ──> [2. Satın Alma Siparişi] ──> [3. Mal Kabulü] ──> [4. Lojistik Fatura] ──> [5. FI Ödeme]
       PR                        PO                        GR                      IR                   Payment
     ME51N                     ME21N                      MIGO                    MIRO                   F110
```

---

## 2. Süreç Adımları ve İşlem Kodları (T-Codes)

### Adım 1: Satın Alma Talebi (Purchase Requisition - PR)
- **T-Code:** `ME51N` | **Fiori App:** *Create Purchase Requisition*
- **Açıklama:** Üretim veya depo birimi tarafından malzeme ihtiyacı bildirilir. MRP çalıştığında (`MD01N`) otomatik PR üretilebilir.
- **Tablo:** `EBAN`

### Adım 2: Satın Alma Siparişi (Purchase Order - PO)
- **T-Code:** `ME21N` | **Fiori App:** *Manage Purchase Orders*
- **Açıklama:** PR onaylandıktan sonra satın almacı tarafından tedarikçiye resmi siparişe dönüştürülür. Belge Türü: `NB` (Standart Sipariş).
- **Onay Stratejisi (Release Strategy):** 50.000 TL üzeri siparişlerde Bölüm Müdürü ve Satın Alma Direktörü onayı zorunludur (`ME28` / `ME29N`).
- **Tablolar:** `EKKO` (Başlık), `EKPO` (Kalem).

### Adım 3: Mal Kabulü / İrsaliye Girişi (Goods Receipt - GR)
- **T-Code:** `MIGO` | **Fiori App:** *Post Goods Movement*
- **Hareket Türü (Movement Type):** **`101`** (Sipariş için Mal Girişi depoya).
- **Ters Kayıt:** **`102`** (Mal girişinin iptali).
- **Tablolar:** `MKPF` (Belge Başlığı), `MSEG` (Belge Kalemi).

#### Otomatik Muhasebe Kaydı (Automatic Account Determination - OBYC):
Mal girişi esnasında arka planda otomatik olarak FI muhasebe belgesi oluşur:
```
BORÇ: 150.01.001 - Hammadde Stok Hesabı (İşlem Anahtarı: BSX)   [+] 10.000 TL
ALACAK: 103.01.001 - GR/IR Ara Geçiş Hesabı (İşlem Anahtarı: WRX)  [-] 10.000 TL
```
> **GR/IR Hesabı:** Mal geldiğinde faturanın henüz gelmediğini gösteren geçici bir provizyon hesabıdır.

---

### Adım 4: Fatura Girişi ve Doğrulama (Invoice Receipt - IR / 3-Way Matching)
- **T-Code:** `MIRO` | **Fiori App:** *Create Supplier Invoice*
- **Açıklama:** Tedarikçiden gelen e-fatura sisteme girilir. Sistem otomatik olarak **3'lü Eşleştirme (3-Way Matching)** kontrolü uygular.
- **Tablolar:** `RBKP` (Fatura Başlık), `RSEG` (Fatura Kalem).

#### 3-Way Matching Kuralları:
1. **PO (Sipariş Miktarı & Fiyatı)**
2. **GR (İrsaliye / Fiili Depoya Giren Miktar)**
3. **IR (Fatura Miktarı & Kesilen Birim Fiyat)**

#### Tolerans Kontrolleri ve Ödeme Blokesi:
- Eğer Fatura Miktarı > Mal Giriş Miktarı ise -> Sistem faturayı kaydeder ancak otomatik **`R` (Invoice Verification)** blokesi koyar.
- Eğer Fatura Birim Fiyatı > PO Fiyatı ise (tanımlı tolerans limiti aşıldığında) -> Otomatik **`R` (Price Variance)** blokesi konur.
- Bloke edilen faturalar `MRBR` işlem kodu üzerinden incelenir ve yetkili onayıyla çözülür.

#### Otomatik Muhasebe Kaydı:
```
BORÇ: 103.01.001 - GR/IR Ara Geçiş Hesabı (İşlem Anahtarı: WRX)   [+] 10.000 TL
BORÇ: 191.01.001 - İndirilecek KDV (İşlem Anahtarı: VST - %20)      [+]  2.000 TL
ALACAK: 320.01.001 - Satıcı Cari Hesabı (İşlem Anahtarı: KBS)      [-] 12.000 TL
```
*(Eğer fatura fiyat farkı varsa, fark `PRD` işlem anahtarıyla Fiyat Farkı Gider Hesabına yansıtılır).*

---

### Adım 5: Otomatik Ödeme Programı (Automatic Payment Run)
- **T-Code:** `F110` | **Fiori App:** *Manage Automatic Payments*
- **Açıklama:** Vadesi gelen ve üzerinde bloke (`R`) bulunmayan faturalar banka transferi ile ödenir.
```
BORÇ: 320.01.001 - Satıcı Cari Hesabı                                [+] 12.000 TL
ALACAK: 102.01.001 - Banka Ticari Mevduat Hesabı                    [-] 12.000 TL
```
