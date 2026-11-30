# Canlı SAP Ortamında Nasıl Çalışılır? (Kapsamlı Rehber)

Bu rehber, daha önce canlı bir SAP sistemine girmemiş olanlar için SAP'nin arayüzlerini, komut mantığını, kurumsal proje mimarisini ve canlı sistemlere nasıl erişebileceğinizi adım adım açıklar.

---

## 1. SAP Arayüzleri: SAP GUI ve SAP Fiori

Kurumsal şirketlerde SAP iki temel arayüz üzerinden kullanılır:

### 1.1. SAP GUI (Klasik Arayüz)
- Windows ve Mac üzerinde çalışan masaüstü uygulamasıdır (SAP Logon).
- Şirket içindeki uzman kullanıcılar, analistler, danışmanlar ve muhasebeciler hız ve detaylı ekranlar sebebiyle genelde SAP GUI'yi tercih eder.
- Sol üstteki **Komut Alanı (Command Field)** üzerinden doğrudan işlem kodları (**T-Code**) yazılarak çalışılır.

### 1.2. SAP Fiori Launchpad (Modern Web Arayüzü)
- SAP S/4HANA ile gelen tarayıcı tabanlı (Chrome, Edge vb.) arayüzdür.
- İşlemler "Kutucuklar" (Tiles / Uygulamalar) şeklinde gruplanmıştır (Örn: *Create Purchase Order*, *Manage Stock*).
- Mobil cihazlardan veya tabletlerden de erişilebilir.

---

## 2. SAP GUI Navigasyonu ve Temel Komutlar

SAP GUI'de çalışırken hayat kurtaran temel komutlar (Komut Alanına yazılır):

| Komut | Anlamı ve Ne İşe Yarar? |
|---|---|
| `MM01`, `ME21N`, `MIGO` | Mevcut ekran ana menüdeyken doğrudan ilgili ekrana gider. |
| `/n` + `[T-Code]` | Mevcut işlemi kapatır ve aynı pencerede yeni T-Code'u açar (Örn: `/nME21N`). |
| `/o` + `[T-Code]` | Mevcut işlemi kapatmadan **yeni bir pencere (session)** açar (Örn: `/oMIGO`). SAP en fazla 6 açık pencereye izin verir. |
| `/n` | O anki ekrandan çıkıp SAP Easy Access ana menüsüne döner. |
| `/nex` | Tüm açık SAP oturumlarını onay sormadan anında kapatır ve sistemden çıkar. |
| `F1` Tuşu | Seçili olan herhangi bir alanın **Teknik Bilgisini** (Tablo adı, Alan adı - Field Name) gösterir. |
| `F4` Tuşu | Arama Yardımı (Search Help / F4 Help) açar; malzeme, satıcı, depo kodu aramak için kullanılır. |

---

## 3. Kurumsal Hayatta SAP Sistem Mimarisi (3-System Landscape)

Gerçek şirketlerde değişiklikler doğrudan canlı sistemde **asla** yapılmaz. Sistemler 3 katmandan oluşur:

```
[DEV - Geliştirme] ──────Transport Request (TR)──────> [QAS - Test / Kalite] ──────Transport Request (TR)──────> [PRD - Canlı Sistem]
(Uyarlama: SPRO)                                         (UAT Testleri Yapılır)                                    (Son Kullanıcı & Gerçek Veri)
```

1. **DEV (Development):** Danışmanlar ve analistler sistem ayarlarını (`SPRO` ekranından) burada yapar. Her ayar bir **Transport Request (TR)** numarasına kaydedilir.
2. **QAS (Quality Assurance / Test):** DEV'deki TR'ler test sistemine taşınır (`STMS` ile). Burada anahtar kullanıcılar (Key Users) test senaryolarını çalıştırır.
3. **PRD (Production - Canlı):** Testi başarıyla geçen değişiklikler canlı sisteme taşınır ve gerçek işlemler bu sistemde yürütülür.

---

## 4. Canlı SAP Ortamına Nasıl Erişebilirsiniz? (Eğitim & Pratik Seçenekleri)

Canlı pratik yapmak istediğinizde kullanabileceğiniz yöntemler:

1. **SAP S/4HANA Cloud Trial (Resmi & Ücretsiz):**
   - SAP'nin web sitesinden kaydolarak 14-30 günlük ücretsiz Fiori arayüzlü sandbox ortamı edinebilirsiniz.
   - [SAP S/4HANA Cloud Trial](https://www.sap.com/products/erp/s4hana/trial.html) adresinden kayıt olunabilir.
2. **SAP BTP (Business Technology Platform) Free Tier:**
   - SAP'nin bulut platformunda ücretsiz geliştirici hesabı açıp SAP Fiori ve entegrasyon servislerini inceleyebilirsiniz.
3. **Eğitim Sunucuları (Sandbox / IDES Erişimi):**
   - Canlı SAP GUI erişimi (T-Code yazabileceğiniz ECC veya S/4HANA ortamı) için öğrenci odaklı düşük maliyetli aylık sunucu kiralama hizmetleri mevcuttur (örn. *Michael Management*, *ERP Training Server* sağlayıcıları).
4. **Şirket Staj veya Junior Pozisyonları:**
   - Bir şirkete girdiğinizde size bir kullanıcı adı (`SAP User ID`) ve yetki profili verilir. Bu profildeki roller (`PFCG`) hangi T-Code'lara girebileceğinizi belirler.

---

## 5. Mülakatlarda Öne Çıkmanızı Sağlayacak İpuçları

Bir mülakatta "SAP biliyorum" dediğinizde şu sorulara hazırlıklı olmalısınız:
- **"Bir satın alma siparişinden faturaya kadar hangi T-Code'ları kullanırsınız?"**
  - *Cevap:* İhtiyaç için `ME51N`, Sipariş için `ME21N`, Mal kabulü için `MIGO` (Hareket türü `101`), Fatura doğrulaması için `MIRO` ve ödeme için `F110`.
- **"Mal girişi yapıldığında muhasebede ne olur?"**
  - *Cevap:* Stok Hesabı Borçlanır (`BSX`), faturanın henüz gelmediğini belirten `WRX` (GR/IR ara hesabı) alacaklanır.
- **"Fatura ile sipariş fiyatı uyuşmazsa ne olur?"**
  - *Cevap:* Sistem tolerans limitine bakar. Eğer limit aşıldıysa faturayı kaydeder ancak otomatik `R` ödeme blokesi koyar. `MRBR` ile incelenip onaylanmadan `F110` ödemeyi gerçekleştirmez.
