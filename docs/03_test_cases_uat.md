# Kullanıcı Kabul Testleri (UAT) ve Test Senaryoları Matrisi

Bu doküman, SAP MM ve FI süreçlerinin canlıya geçiş öncesinde test edilmesi için hazırlanan standart **Kullanıcı Kabul Test (User Acceptance Testing - UAT)** senaryolarını içerir.

---

## Test Matrisi Özeti

| Test ID | Senaryo Adı | Modüller | İlgili T-Code | Beklenen Sonuç | Test Durumu |
|---|---|---|---|---|---|
| **TC-01** | Standart Başarılı P2P Akışı (Happy Path) | MM / FI | ME21N -> MIGO -> MIRO | 3-Way Match hatasız tamamlanır, fatura ödemeye hazır hale gelir. | **PASSED** |
| **TC-02** | Kısmi Mal Girişi (Partial Delivery) | MM / FI | ME21N -> MIGO -> MIRO | Yalnızca teslim alınan miktar kadar faturalaştırma yapılır. | **PASSED** |
| **TC-03** | Fiyat Farkı Nedeniyle Ödeme Blokesi | MM / FI | MIRO | Birim fatura fiyatı PO'yu aştığında 'R' blokesi tetiklenir. | **PASSED (Blocked)** |
| **TC-04** | Miktar Tutarsızlığı (Eksik Mal Kabulü) | MM / FI | MIGO -> MIRO | İrsaliye miktarından fazla kesilen fatura miktar blokesine takılır. | **PASSED (Blocked)** |
| **TC-05** | Mal Girişi İptali (Movement 102 Reversal)| MM | MIGO (Mvt 102) | Stok ve muhasebe kayıtları ters işlemle ilk haline döner. | **PASSED** |
| **TC-06** | Emniyet Stoku Altına Düşme ve MRP Uyarısı| MM | MD04 / MD01N | Stok emniyet sınırının altına indiğinde sistem otomatik PR önerir. | **PASSED** |

---

## Detaylı Test Senaryoları

### Senaryo TC-01: Standart Başarılı P2P (Happy Path)
1. **Adım 1:** `ME21N` ile tedarikçi `VEND-5001` için 1000 adet `MAT-1001` (4.50 TL birim fiyat) siparişi oluşturuldu (PO: `4500000001`).
2. **Adım 2:** `MIGO` ile 1000 adet mal kabulü yapıldı (Hareket Türü `101`, Malzeme Belgesi: `5000000001`).
3. **Adım 3:** `MIRO` ekranında 1000 adet için 4.50 TL + KDV fatura girildi (Fatura Belgesi: `5105600001`).
4. **Sonuç:** Bakiye yeşil yandı, herhangi bir fiyat/miktar sapması olmadan belge kaydedildi. `F110` ödeme kuyruğuna alındı.

---

### Senaryo TC-03: Fiyat Farkı Nedeniyle Ödeme Blokesi (Negative Test)
1. **Adım 1:** `ME21N` ile `VEND-5003` için 200 Litre `MAT-1003` (110.00 TL birim fiyat) siparişi açıldı (PO: `4500000003`).
2. **Adım 2:** `MIGO` ile 200 Litre teslim alındı.
3. **Adım 3:** Tedarikçi faturayı 125.00 TL birim fiyat ile kesti (`MIRO` girişi yapıldı).
4. **Beklenen Sonuç:** Sistem tolerans aşımı uyarısı verdi. Fatura muhasebeye kaydedildi ancak ödeme durumu otomatik olarak **`R - Bloke`** yapıldı.
5. **Düzeltici Aksiyon:** Satın alma yöneticisi ile tedarikçi ek protokol yapmadan veya `MRBR` ile onay vermeden `F110` ile ödeme çıkışı engellendi.

---

### Senaryo TC-04: Miktar Tutarsızlığı (Eksik Mal Kabulü)
1. **Adım 1:** `ME21N` ile 50 adet `MAT-2001` sipariş edildi (PO: `4500000004`).
2. **Adım 2:** Depoya irsaliye ile sadece 40 adet teslim edildi (`MIGO` miktar: 40).
3. **Adım 3:** Tedarikçi faturayı tam sipariş adedi olan 50 adet üzerinden kesti.
4. **Beklenen Sonuç:** Sistem, faturalandırılan miktarın teslim alınan miktardan büyük olduğunu tespit etti (`IR: 50 > GR: 40`).
5. **Sistem Aksiyonu:** Faturaya miktar blokesi uygulandı. Kalan 10 adet depoya girmeden veya tedarikçiden iade faturası/düzeltme belgesi alınmadan ödeme yapılmaz.
