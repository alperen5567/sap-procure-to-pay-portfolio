# SAP MM & FI: Procure-to-Pay (P2P) ve Stok Denetim Raporu

*Raporlama Tarihi: 2026-11-30 | Sistem: SAP S/4HANA Simülasyonu*

Bu rapor, SAP MM ve FI modülleri arasındaki entegrasyonu, **3-Way Matching (Sipariş - Mal Girişi - Fatura Eşleştirmesi)** kontrollerini ve **Malzeme İhtiyaç Planlaması (MRP)** stok durumunu analiz eder.

## 1. 3-Way Matching Denetimi (PO - GR - IR Mutabakatı)

| Satın Alma No | Malzeme | Tedarikçi | Sipariş (PO) | Mal Girişi (GR) | Fatura (IR) | Birim Fiyat | Durum | SAP Sistem Aksiyonu |
|---|---|---|---|---|---|---|---|---|
| 4500000001 | MAT-1001 | Anadolu Civata & B... | 1000.0 | 1000.0 | 1000.0 | 4.5 TRY | 🟢 ONAY | Ready for FI Payment Clearing (F110 Onayli) |
| 4500000002 | MAT-1002 | Koc Metal & Celik ... | 1500.0 | 1000.0 | 1000.0 | 32.0 TRY | 🟢 ONAY | Ready for FI Payment Clearing (F110 Onayli) |
| 4500000003 | MAT-1003 | PetroTurk Madeni Y... | 200.0 | 200.0 | 200.0 | 125.0 TRY | 🔴 BLOKE | SAP Payment Block 'R' (Fiyat Farki) |
| 4500000004 | MAT-2001 | Bosch Otomotiv Yed... | 50.0 | 40.0 | 50.0 | 450.0 EUR | 🔴 BLOKE | SAP Payment Block 'R' (Miktar Hatasi) |
| 4500000005 | MAT-2002 | Mann+Hummel Filtre... | 100.0 | 100.0 | 0.0 | 125.0 EUR | 🟡 BEKLEMEDE | Awaiting Invoice (MIRO bekliyor) |
| 4500000006 | MAT-1001 | Anadolu Civata & B... | 500.0 | 0.0 | 0.0 | 4.5 TRY | 🟡 BEKLEMEDE | Awaiting Delivery (MIGO bekliyor) |
| 4500000007 | MAT-2003 | PetroTurk Madeni Y... | 300.0 | 300.0 | 300.0 | 85.0 TRY | 🟢 ONAY | Ready for FI Payment Clearing (F110 Onayli) |
| 4500000008 | MAT-1004 | Koc Metal & Celik ... | 200.0 | 200.0 | 200.0 | 180.5 TRY | 🟢 ONAY | Ready for FI Payment Clearing (F110 Onayli) |

### Tespit Edilen Tutarsızlıklar ve Risk Analizi

- **PO `4500000003` (MAT-1003):** Birim fatura fiyati (125.0 TRY), siparis fiyatindan (110.0 TRY) yuksek! (+%13.6) -> **Aksiyon:** `SAP Payment Block 'R' (Fiyat Farki)`
- **PO `4500000004` (MAT-2001):** Fatura edilen miktar (50.0), teslim alinan maldan (40.0) fazla! Odeme bloke edildi. -> **Aksiyon:** `SAP Payment Block 'R' (Miktar Hatasi)`
- **PO `4500000005` (MAT-2002):** Mal depoya alindi (100.0 ST), tedarikci faturasi henuz girilmedi. -> **Aksiyon:** `Awaiting Invoice (MIRO bekliyor)`

---

## 2. Envanter Sağlığı ve MRP Stok Uyarısı

| Malzeme Kodu | Açıklama | Mevcut Stok | Emniyet Stoku | Sipariş Noktası | Durum | Öneri / MRP Aksiyonu |
|---|---|---|---|---|---|---|
| MAT-1001 | Endustriyel Civata M12 | 1200.0 ST | 200.0 | 500.0 | 🟢 Normal | Normal Stok Seviyesi |
| MAT-1002 | Paslanmaz Celik Sac 2mm | 1400.0 KG | 800.0 | 2000.0 | 🟡 SİPARİŞ VER | Yeniden Siparis Seviyesi Altinda! Planli 600.0 KG PR olusturulmali (MRP Planlama). |
| MAT-1003 | Hidrolik Yag ISO VG 46 | 90.0 L | 100.0 | 300.0 | 🔴 KRİTİK | Kritik Guvenlik Stoku Asimi! Acil 210.0 L Siparis Talebi (ME51N) acilmalidir. |
| MAT-2001 | Fren Diski On Takim | 220.0 ST | 30.0 | 100.0 | 🟢 Normal | Normal Stok Seviyesi |
| MAT-2002 | Hava Filtresi Premium | 130.0 ST | 50.0 | 150.0 | 🟡 SİPARİŞ VER | Yeniden Siparis Seviyesi Altinda! Planli 20.0 ST PR olusturulmali (MRP Planlama). |
| MAT-2003 | Sentetik Motor Yagi 5W-30 | 500.0 L | 150.0 | 400.0 | 🟢 Normal | Normal Stok Seviyesi |
| MAT-1004 | Bakir Levha 1mm | 650.0 KG | 200.0 | 600.0 | 🟢 Normal | Normal Stok Seviyesi |
| MAT-2004 | Buji Seti 4lu | 280.0 ST | 60.0 | 200.0 | 🟢 Normal | Normal Stok Seviyesi |


---
*Rapor `scripts/p2p_analytics_and_audit.py` tarafından otomatik üretilmiştir.*