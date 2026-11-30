# Business Blueprint (BBP): SAP MM Stok ve Satın Alma Yönetimi

## 1. Proje Özeti ve Kapsam
Bu doküman, hayali bir üretim ve dağıtım şirketi olan **"Apex Endüstriyel Çözümler A.Ş."** için **SAP S/4HANA Malzeme Yönetimi (MM - Materials Management)** ve **Tedarikten Ödemeye (Procure-to-Pay / P2P)** süreçlerinin iş analizi ve uyarlama (customizing) tasarımını içerir.

Projenin temel amacı:
- Satın alma talebinden fatura ödemesine kadar olan döngüyü standartlaştırmak.
- Envanter maliyetlerini optimize ederek emniyet stoku kırılımlarını önlemek.
- **3-Way Matching (3'lü Eşleştirme)** kontrolü ile hatalı ve mükerrer tedarikçi ödemelerinin önüne geçmektir.

---

## 2. Organizasyon Yapısı (Enterprise Structure)

SAP sisteminde tanımlanan organizasyonel birimler ve hiyerarşi:

```
[İstemci / Client: 800]
       │
       └── [Şirket Kodu / Company Code: 1000 - Apex TR A.Ş.]
                  │
                  ├── [Üretim & Dağıtım Tesisi / Plant: 1000 - İstanbul Fabrika]
                  │          ├── [Depo Yeri / Storage Location: 0001 - Ticari Mallar Deposu]
                  │          └── [Depo Yeri / Storage Location: 0002 - Hammadde & Sarf Deposu]
                  │
                  └── [Satın Alma Organizasyonu / Purchasing Org: 1000]
                             └── [Satın Alma Grubu / Purchasing Group: 001 - Mekanik & Sarf]
```

| Organizasyon Birimi | Kod | Açıklama |
|---|---|---|
| **Client (İstemci)** | `800` | Geliştirme ve uyarlama istemcisi |
| **Company Code (Şirket Kodu)** | `1000` | Bağımsız bilanço ve gelir tablosu üreten yasal tüzel kişilik |
| **Plant (Üretim/Lojistik Tesisi)** | `1000` | Malzeme planlama ve stok değerlemesinin yapıldığı ana fabrika |
| **Storage Location (Depo Yeri)** | `0001` | Ticari ve sevk edilebilir mallar |
| **Storage Location (Depo Yeri)** | `0002` | Hammadde, yarı mamul ve sarf malzemeleri |
| **Purchasing Org (Satın Alma Org.)**| `1000` | Tedarikçi sözleşmelerini ve fiyatlarını yöneten merkezi satın alma |
| **Purchasing Group (Satın Alma Grubu)**| `001` | Operasyonel satın almacı / ekip |

---

## 3. Ana Veri Mimarisi (Master Data Architecture)

### 3.1. Malzeme Ana Verisi (Material Master - MM01 / MM02 / MM03)
SAP'de malzemeler türlerine göre farklı muhasebe ve planlama davranışlarına sahiptir:

1. **ROH (Raw Materials - Hammaddeler):**
   - Satın alınır, doğrudan satılmaz.
   - Değerleme Sınıfı (Valuation Class): `3000` (Hammadde Stok Hesabı: `150.01.001`).
   - Fiyat Kontrolü: **S (Standard Price)** veya **V (Moving Average Price)**.
2. **HAWA (Trading Goods - Ticari Mallar):**
   - Satın alınır ve üzerinde değişiklik yapılmadan satılır.
   - Değerleme Sınıfı (Valuation Class): `3100` (Ticari Mallar Stok Hesabı: `153.01.001`).
   - Fiyat Kontrolü: **V (Hareketli Ortalama Fiyat)**.

### 3.2. İş Ortağı / Satıcı Ana Verisi (Business Partner - BP)
SAP S/4HANA ile birlikte eski `XK01/MK01` ekranları yerini merkezi **BP (Business Partner)** mimarisine bırakmıştır.
- **BP Rolü `FLVN00` (FI Vendor):** Muhasebe şirketi (`1000`) bazında Mutabakat Hesabı (Reconciliation Account `320.01.001 - Satıcılar`) tanımlanır.
- **BP Rolü `FLVN01` (Purchasing Vendor):** Satın alma organizasyonu (`1000`) bazında para birimi (TRY/EUR), ödeme vadeleri (`NT30`, `NT60`) ve sipariş para birimi belirlenir.

### 3.3. Satın Alma Bilgi Kaydı (Purchasing Info Record - PIR - ME11)
Belirli bir malzeme ve tedarikçi arasındaki net fiyat, teslimat süresi (Planned Delivery Time) ve tolerans limitlerini saklar.
