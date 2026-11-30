# SAP Tabanlı Stok ve Satın Alma Yönetimi (SAP MM & P2P Portfolio)

[![SAP S/4HANA](https://img.shields.io/badge/SAP-S%2F4HANA-0FAAFF.svg)](https://www.sap.com)
[![Module MM](https://img.shields.io/badge/Module-MM%20%28Materials%20Management%29-green.svg)]()
[![Process P2P](https://img.shields.io/badge/Process-Procure--to--Pay-orange.svg)]()
[![Python Audit](https://img.shields.io/badge/Python-3.9%2B-blue.svg)]()
[![License MIT](https://img.shields.io/badge/License-MIT-lightgrey.svg)]()

Bu depo, **SAP Malzeme Yönetimi (MM - Materials Management)** ve **Uçtan Uca Satın Alma (Procure-to-Pay / P2P)** süreçlerini fonksiyonel gereksinimler, standart SAP veri modelleri, test senaryoları ve otomatik denetim motoru ile simüle eden profesyonel bir portföy projesidir.

---

## 🎯 Projenin Amacı ve İş Değeri

- **Uçtan Uca Süreç Yönetimi:** Satın alma talebinden (`ME51N`) fatura doğrulamasına (`MIRO`) ve otomatik ödemeye (`F110`) kadar olan süreci kurgulamak.
- **3-Way Matching (3'lü Eşleştirme):** Satın Alma Siparişi (PO), Depo Kabul İrsaliyesi (GR) ve Tedarikçi Faturası (IR) arasındaki miktar ve fiyat tutarsızlıklarını denetleyerek hatalı ödemeleri engellemek.
- **Envanter ve MRP Optimizasyonu:** Malzeme emniyet stoku ve yeniden sipariş noktalarını takip ederek tedarik darboğazlarını önceden tespit etmek.
- **Canlı SAP Hazırlığı:** SAP GUI, T-Code mantığı, kurumsal mimari (DEV-QAS-PRD) ve Fiori arayüz dinamiklerini pratik seviyede belgelemek.

---

## 🔄 Süreç Akış Şeması (P2P Workflow)

```mermaid
flowchart LR
    A["Talebin Açılması<br/>(PR - ME51N)"] --> B["Sipariş Onayı<br/>(PO - ME21N)"]
    B --> C["Mal Kabulü<br/>(GR / MIGO - Mvt 101)"]
    C --> D["Fatura Doğrulama<br/>(IR / MIRO - 3-Way Match)"]
    D -->|Tolerans Aşımı Varsa| E["Ödeme Blokesi 'R'<br/>(MRBR İnceleme)"]
    D -->|Mutabakat Sağlandıysa| F["FI Ödeme İşlemi<br/>(F110)"]
```

---

## 📁 Proje Dizin Yapısı

```bash
sap/
├── README.md                                  # Ana proje vitrini ve kullanım kılavuzu
├── docs/
│   ├── 01_business_blueprint.md               # İş Mimarisi, Şirket Yapısı ve Ana Veri Tasarımı
│   ├── 02_functional_specification_p2p.md     # P2P Fonksiyonel Tasarım & Muhasebe Kayıtları (OBYC)
│   ├── 03_test_cases_uat.md                   # UAT Test Matrisi (Happy Path & Bloke Senaryoları)
│   └── 04_live_sap_guide.md                   # Canlı SAP'de Çalışma Rehberi (GUI, Fiori, TR mantığı)
├── data/
│   ├── MARA_materials.csv                     # Malzeme Ana Verisi (Malzeme Türü, Emniyet Stoku vb.)
│   ├── LFA1_vendors.csv                       # Satıcı / İş Ortağı (BP) Verileri
│   ├── EKKO_purchase_orders_header.csv        # Satın Alma Sipariş Başlıkları
│   ├── EKPO_purchase_orders_item.csv          # Satın Alma Sipariş Kalemleri
│   ├── MSEG_goods_movements.csv               # Mal Girişleri (MIGO - Hareket Türü 101)
│   └── RSEG_invoice_items.csv                 # Tedarikçi Fatura Kalemleri (MIRO)
├── scripts/
│   ├── generate_sap_data.py                   # Standart SAP veri tablolarını üreten script
│   └── p2p_analytics_and_audit.py             # 3-Way Matching ve Stok Denetim Motoru
└── reports/
    └── p2p_audit_summary.md                   # Otomatik üretilen P2P mutabakat ve stok raporu
```

---

## 🛠️ Standart SAP Tabloları ve Veri Modeli

Projede kullanılan veri mimarisi standart SAP ERP / S/4HANA tablolarına birebir uygundur:

| Tablo | Açıklama | Projedeki Kullanımı |
|---|---|---|
| **MARA / MARC** | General Material Data / Plant Data | Malzeme kodları, emniyet stoku, değerleme sınıfı |
| **LFA1 / LFM1** | Vendor Master / Purchasing Data | Tedarikçi bilgileri, para birimi, ödeme vadeleri |
| **EKKO** | Purchasing Document Header | Satın alma sipariş belge numarası, satıcı, tarih |
| **EKPO** | Purchasing Document Item | Sipariş edilen malzeme, miktar, net fiyat, teslimat yeri |
| **MKPF / MSEG**| Material Document Header & Item | Mal kabul belgeleri, hareket türleri (101, 102), miktar |
| **RBKP / RSEG**| Incoming Invoice Header & Item | Fatura numarası, fatura edilen miktar ve tutarlar |

---

## 🚀 Çalıştırma ve Denetim Simülasyonu

Proje verilerini üretmek ve 3-Way Matching denetimini çalıştırmak için:

```bash
# 1. SAP ilişkisel tablolarını üretin
python3 scripts/generate_sap_data.py

# 2. 3-Way Matching denetim motorunu ve stok kontrolünü çalıştırın
python3 scripts/p2p_analytics_and_audit.py
```

### Örnek Denetim Çıktısı:

```text
======================================================================
      SAP P2P AUDIT & 3-WAY MATCHING SYSTEM RESULTS
======================================================================
PO 4500000001 | MAT-1001 | PO:1000.0 GR:1000.0 IR:1000.0 | [PASS] Ready for FI Payment Clearing (F110 Onayli)
PO 4500000003 | MAT-1003 | PO:200.0 GR:200.0 IR:200.0   | [BLOCKED] SAP Payment Block 'R' (Fiyat Farki)
PO 4500000004 | MAT-2001 | PO:50.0 GR:40.0 IR:50.0       | [BLOCKED] SAP Payment Block 'R' (Miktar Hatasi)
PO 4500000005 | MAT-2002 | PO:100.0 GR:100.0 IR:0.0      | [PASS] Awaiting Invoice (MIRO bekliyor)

----------------------------------------------------------------------
      INVENTORY & MRP REORDER ALERTS
----------------------------------------------------------------------
[REORDER_TRIGGERED] MAT-1002 - Paslanmaz Celik Sac 2mm: Current 1400.0 (Safety: 800.0, Reorder: 2000.0)
[CRITICAL_DEFICIT] MAT-1003 - Hidrolik Yag ISO VG 46: Current 90.0 (Safety: 100.0, Reorder: 300.0)
```

---

## 💼 CV & LinkedIn İçin Örnek Proje Özeti

> **SAP MM & Lojistik Süreç Analizi: Uçtan Uca Stok ve Satın Alma (P2P) Yönetimi**
> - **Süreç Tasarımı:** Malzeme İhtiyaç Planlamasından (`ME51N`) Sipariş (`ME21N`), Mal Girişi (`MIGO - 101`) ve Lojistik Fatura Doğrulamasına (`MIRO`) kadar tüm P2P döngüsünü tasarladı.
> - **3-Way Matching & Risk Kontrolü:** Sipariş, irsaliye ve fatura verileri arasındaki fiyat ve miktar sapmalarını analiz ederek SAP'de otomatik ödeme blokesi (`R` blokesi) mekanizmalarını modelledi.
> - **Envanter ve Muhasebe Entegrasyonu:** Mal girişi ve fatura aşamalarında Stok (`BSX`), Fatura Provizyonu (`WRX`) ve Satıcı Cari (`KBS`) hesap entegrasyonlarını belgeledi; emniyet stoku seviyeleri için yeniden sipariş kontrollerini kurdu.
> - **Teknolojiler & Araçlar:** SAP S/4HANA MM, SAP GUI, Fiori, OBYC Entegrasyonu, Python Veri Analitiği.

---

## 📚 Detaylı Dokümantasyon Bağlantıları

- [01 - Business Blueprint & Organizasyon Yapısı](file:///Users/alperenyapici/Downloads/sap/docs/01_business_blueprint.md)
- [02 - Fonksiyonel Tasarım & Muhasebe Entegrasyonu](file:///Users/alperenyapici/Downloads/sap/docs/02_functional_specification_p2p.md)
- [03 - UAT Test Senaryoları Matrisi](file:///Users/alperenyapici/Downloads/sap/docs/03_test_cases_uat.md)
- [04 - Canlı SAP Sisteminde Çalışma Rehberi](file:///Users/alperenyapici/Downloads/sap/docs/04_live_sap_guide.md)
