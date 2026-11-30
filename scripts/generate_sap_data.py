#!/usr/bin/env python3
"""
SAP Sample Data Generator for P2P (Procure-to-Pay) & Inventory Simulation.
Generates realistic SAP MM/FI relational datasets using standard SAP table schemas:
- MARA / MARC (Material Master & Plant Data)
- LFA1 / LFM1 (Vendor / Business Partner Master)
- EKKO / EKPO (Purchase Order Header & Item)
- MSEG / MKPF (Material Document / Goods Movements - MIGO)
- RSEG / RBKP (Invoice Document Items & Header - MIRO)
"""

import os
import csv
import random
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# 1. Materials Data (MARA & MARC)
materials = [
    {"MATNR": "MAT-1001", "MTART": "ROH", "MAKTX": "Endustriyel Civata M12", "MEINS": "ST", "WERKS": "1000", "LGORT": "0002", "MINBE": 500, "EISBE": 200, "LABST": 1200, "STPRS": 4.50},
    {"MATNR": "MAT-1002", "MTART": "ROH", "MAKTX": "Paslanmaz Celik Sac 2mm", "MEINS": "KG", "WERKS": "1000", "LGORT": "0002", "MINBE": 2000, "EISBE": 800, "LABST": 1400, "STPRS": 32.00}, # Under Reorder Point!
    {"MATNR": "MAT-1003", "MTART": "ROH", "MAKTX": "Hidrolik Yag ISO VG 46", "MEINS": "L", "WERKS": "1000", "LGORT": "0002", "MINBE": 300, "EISBE": 100, "LABST": 90, "STPRS": 110.00},   # Critical Alert! Below Safety Stock!
    {"MATNR": "MAT-2001", "MTART": "HAWA", "MAKTX": "Fren Diski On Takim", "MEINS": "ST", "WERKS": "1000", "LGORT": "0001", "MINBE": 100, "EISBE": 30, "LABST": 220, "STPRS": 450.00},
    {"MATNR": "MAT-2002", "MTART": "HAWA", "MAKTX": "Hava Filtresi Premium", "MEINS": "ST", "WERKS": "1000", "LGORT": "0001", "MINBE": 150, "EISBE": 50, "LABST": 130, "STPRS": 125.00},  # Under Reorder Point!
    {"MATNR": "MAT-2003", "MTART": "HAWA", "MAKTX": "Sentetik Motor Yagi 5W-30", "MEINS": "L", "WERKS": "1000", "LGORT": "0001", "MINBE": 400, "EISBE": 150, "LABST": 500, "STPRS": 85.00},
    {"MATNR": "MAT-1004", "MTART": "ROH", "MAKTX": "Bakir Levha 1mm", "MEINS": "KG", "WERKS": "1000", "LGORT": "0002", "MINBE": 600, "EISBE": 200, "LABST": 650, "STPRS": 180.00},
    {"MATNR": "MAT-2004", "MTART": "HAWA", "MAKTX": "Buji Seti 4lu", "MEINS": "ST", "WERKS": "1000", "LGORT": "0001", "MINBE": 200, "EISBE": 60, "LABST": 280, "STPRS": 195.00},
]

# 2. Vendors Data (LFA1 & LFM1)
vendors = [
    {"LIFNR": "VEND-5001", "NAME1": "Anadolu Civata & Baglanti Elemanlari A.S.", "LAND1": "TR", "EKORG": "1000", "WAERS": "TRY", "ZTERM": "NT30"},
    {"LIFNR": "VEND-5002", "NAME1": "Koc Metal & Celik Sanayi Tic. Ltd.", "LAND1": "TR", "EKORG": "1000", "WAERS": "TRY", "ZTERM": "NT60"},
    {"LIFNR": "VEND-5003", "NAME1": "PetroTurk Madeni Yag Sanayi", "LAND1": "TR", "EKORG": "1000", "WAERS": "TRY", "ZTERM": "NT30"},
    {"LIFNR": "VEND-5004", "NAME1": "Bosch Otomotiv Yedek Parca A.S.", "LAND1": "DE", "EKORG": "1000", "WAERS": "EUR", "ZTERM": "NT45"},
    {"LIFNR": "VEND-5005", "NAME1": "Mann+Hummel Filtre Teknolojileri", "LAND1": "DE", "EKORG": "1000", "WAERS": "EUR", "ZTERM": "NT30"},
]

# Generate Purchase Orders (EKKO & EKPO), Goods Receipts (MSEG), and Invoices (RSEG)
base_date = datetime(2026, 10, 1)

ekko_list = []
ekpo_list = []
mseg_list = []
rseg_list = []

po_scenarios = [
    # PO 1: Clean perfect 3-way match
    {"po": "4500000001", "lifnr": "VEND-5001", "matnr": "MAT-1001", "qty": 1000, "netpr": 4.50, "gr_qty": 1000, "ir_qty": 1000, "ir_price": 4.50, "desc": "Tam Eslesme"},
    # PO 2: Partial delivery, matched invoice
    {"po": "4500000002", "lifnr": "VEND-5002", "matnr": "MAT-1002", "qty": 1500, "netpr": 32.00, "gr_qty": 1000, "ir_qty": 1000, "ir_price": 32.00, "desc": "Kismi Mal Girisi ve Eslesen Fatura"},
    # PO 3: Price variance discrepancy (Invoice price higher than PO!) -> Variance Block
    {"po": "4500000003", "lifnr": "VEND-5003", "matnr": "MAT-1003", "qty": 200, "netpr": 110.00, "gr_qty": 200, "ir_qty": 200, "ir_price": 125.00, "desc": "Fiyat Tutarsizligi (Fatura Fazla)"},
    # PO 4: Quantity variance discrepancy (Invoiced for 50, but GR is only 40!) -> Quantity Block
    {"po": "4500000004", "lifnr": "VEND-5004", "matnr": "MAT-2001", "qty": 50, "netpr": 450.00, "gr_qty": 40, "ir_qty": 50, "ir_price": 450.00, "desc": "Miktar Tutarsizligi (GR Eksik, Fatura Tam Kesilmis)"},
    # PO 5: Goods Received, Invoice Pending (GR/IR Open Balance)
    {"po": "4500000005", "lifnr": "VEND-5005", "matnr": "MAT-2002", "qty": 100, "netpr": 125.00, "gr_qty": 100, "ir_qty": 0, "ir_price": 0.00, "desc": "Mal Kabul Edildi, Fatura Bekleniyor (GR/IR Acik)"},
    # PO 6: Ordered, but No Goods Receipt yet (Open PO)
    {"po": "4500000006", "lifnr": "VEND-5001", "matnr": "MAT-1001", "qty": 500, "netpr": 4.50, "gr_qty": 0, "ir_qty": 0, "ir_price": 0.00, "desc": "Acik Siparis (Teslimat Bekleniyor)"},
    # PO 7: Clean match
    {"po": "4500000007", "lifnr": "VEND-5003", "matnr": "MAT-2003", "qty": 300, "netpr": 85.00, "gr_qty": 300, "ir_qty": 300, "ir_price": 85.00, "desc": "Tam Eslesme"},
    # PO 8: Minor price variance within standard tolerance (e.g. 180 -> 180.50)
    {"po": "4500000008", "lifnr": "VEND-5002", "matnr": "MAT-1004", "qty": 200, "netpr": 180.00, "gr_qty": 200, "ir_qty": 200, "ir_price": 180.50, "desc": "Tolerans Ici Fiyat Farki"},
]

mat_doc_num = 5000000001
inv_doc_num = 5105600001

for idx, sc in enumerate(po_scenarios):
    po_date = base_date + timedelta(days=idx*3)
    po_date_str = po_date.strftime("%Y-%m-%d")
    
    # Header EKKO
    currency = "TRY" if sc["lifnr"] in ["VEND-5001", "VEND-5002", "VEND-5003"] else "EUR"
    total_val = round(sc["qty"] * sc["netpr"], 2)
    ekko_list.append({
        "EBELN": sc["po"],
        "BUKRS": "1000",
        "BSART": "NB",
        "LIFNR": sc["lifnr"],
        "EKORG": "1000",
        "EKGRP": "001",
        "WAERS": currency,
        "AEDAT": po_date_str,
        "RLWRT": total_val
    })
    
    # Item EKPO
    ekpo_list.append({
        "EBELN": sc["po"],
        "EBELP": "00010",
        "MATNR": sc["matnr"],
        "WERKS": "1000",
        "LGORT": "0001" if "200" in sc["matnr"] else "0002",
        "MENGE": sc["qty"],
        "MEINS": "ST" if "MAT-1001" in sc["matnr"] or "200" in sc["matnr"] else ("KG" if "1002" in sc["matnr"] or "1004" in sc["matnr"] else "L"),
        "NETPR": sc["netpr"],
        "PEINH": 1,
        "NETWR": total_val
    })
    
    # Goods Receipt (MSEG / MKPF) if gr_qty > 0
    if sc["gr_qty"] > 0:
        gr_date = po_date + timedelta(days=4)
        mseg_list.append({
            "MBLNR": str(mat_doc_num),
            "MJAHR": "2026",
            "ZEILE": "0001",
            "BWART": "101",
            "MATNR": sc["matnr"],
            "WERKS": "1000",
            "LGORT": "0001" if "200" in sc["matnr"] else "0002",
            "EBELN": sc["po"],
            "EBELP": "00010",
            "MENGE": sc["gr_qty"],
            "DMBTR": round(sc["gr_qty"] * sc["netpr"], 2),
            "BUDAT": gr_date.strftime("%Y-%m-%d"),
            "BKTXT": f"PO {sc['po']} Irsaliye Girisi"
        })
        mat_doc_num += 1
        
    # Invoice Receipt (RSEG / RBKP) if ir_qty > 0
    if sc["ir_qty"] > 0:
        inv_date = po_date + timedelta(days=7)
        rseg_list.append({
            "BELNR": str(inv_doc_num),
            "GJAHR": "2026",
            "BUZEI": "0001",
            "EBELN": sc["po"],
            "EBELP": "00010",
            "MATNR": sc["matnr"],
            "MENGE": sc["ir_qty"],
            "WRBTR": round(sc["ir_qty"] * sc["ir_price"], 2),
            "BUDAT": inv_date.strftime("%Y-%m-%d"),
            "LIFNR": sc["lifnr"],
            "WAERS": currency,
            "SCENARIO_NOTE": sc["desc"]
        })
        inv_doc_num += 1

# Write CSV files
def write_csv(filename, fieldnames, data):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"Successfully wrote {len(data)} rows to {filepath}")

if __name__ == "__main__":
    write_csv("MARA_materials.csv", list(materials[0].keys()), materials)
    write_csv("LFA1_vendors.csv", list(vendors[0].keys()), vendors)
    write_csv("EKKO_purchase_orders_header.csv", list(ekko_list[0].keys()), ekko_list)
    write_csv("EKPO_purchase_orders_item.csv", list(ekpo_list[0].keys()), ekpo_list)
    write_csv("MSEG_goods_movements.csv", list(mseg_list[0].keys()), mseg_list)
    write_csv("RSEG_invoice_items.csv", list(rseg_list[0].keys()), rseg_list)
    print("\nAll SAP sample datasets generated successfully!")
