#!/usr/bin/env python3
"""
SAP P2P Analytics & 3-Way Matching Audit Engine.
Simulates SAP MM/FI core audit logic:
1. 3-Way Matching Verification (PO - GR - IR)
   - Flags SAP Tolerance deviations (Price Variance, Quantity Variance, Unbilled GR/IR).
   - Generates simulated SAP Payment Block indicators (Block 'R').
2. Inventory Health & Safety Stock Alerts (MRP Reorder Analysis)
3. Outputs structured audit results for Portfolios and Reports.
"""

import os
import csv
import json
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

def load_csv(filename):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, mode="r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def run_3way_matching_audit():
    ekko = {r["EBELN"]: r for r in load_csv("EKKO_purchase_orders_header.csv")}
    ekpo = load_csv("EKPO_purchase_orders_item.csv")
    mseg = load_csv("MSEG_goods_movements.csv")
    rseg = load_csv("RSEG_invoice_items.csv")
    vendors = {v["LIFNR"]: v["NAME1"] for v in load_csv("LFA1_vendors.csv")}

    # Aggregate Goods Receipts by (PO, Item)
    gr_agg = defaultdict(float)
    for gr in mseg:
        if gr["BWART"] == "101":
            key = (gr["EBELN"], gr["EBELP"])
            gr_agg[key] += float(gr["MENGE"])

    # Aggregate Invoice Receipts by (PO, Item)
    ir_agg = defaultdict(lambda: {"qty": 0.0, "amount": 0.0, "notes": []})
    for ir in rseg:
        key = (ir["EBELN"], ir["EBELP"])
        ir_agg[key]["qty"] += float(ir["MENGE"])
        ir_agg[key]["amount"] += float(ir["WRBTR"])
        if ir.get("SCENARIO_NOTE"):
            ir_agg[key]["notes"].append(ir["SCENARIO_NOTE"])

    audit_results = []
    
    # Audit each PO Item
    for item in ekpo:
        ebeln = item["EBELN"]
        ebelp = item["EBELP"]
        matnr = item["MATNR"]
        po_qty = float(item["MENGE"])
        po_netpr = float(item["NETPR"])
        po_header = ekko.get(ebeln, {})
        lifnr = po_header.get("LIFNR", "")
        vendor_name = vendors.get(lifnr, "Unknown")
        currency = po_header.get("WAERS", "TRY")

        key = (ebeln, ebelp)
        gr_qty = gr_agg.get(key, 0.0)
        ir_info = ir_agg.get(key, {"qty": 0.0, "amount": 0.0, "notes": []})
        ir_qty = ir_info["qty"]
        ir_amount = ir_info["amount"]

        # Calculate Effective Invoiced Unit Price
        ir_unit_price = round(ir_amount / ir_qty, 2) if ir_qty > 0 else 0.0
        
        # 3-Way Match Audit Logic (Simulating SAP MIRO tolerance check & FI clearing)
        status = "UNKNOWN"
        sap_action = "NONE"
        variance_reason = ""
        payment_block = False

        if gr_qty == 0 and ir_qty == 0:
            status = "OPEN_PO"
            sap_action = "Awaiting Delivery (MIGO bekliyor)"
            variance_reason = "Henuz mal girisi yapilmadi."
        elif gr_qty > 0 and ir_qty == 0:
            status = "GR_IR_OPEN_BALANCE"
            sap_action = "Awaiting Invoice (MIRO bekliyor)"
            variance_reason = f"Mal depoya alindi ({gr_qty} {item['MEINS']}), tedarikci faturasi henuz girilmedi."
        elif ir_qty > 0:
            # Check price variance tolerance (allow 0.5% tolerance)
            price_diff = ir_unit_price - po_netpr
            price_variance_pct = (price_diff / po_netpr) * 100 if po_netpr > 0 else 0

            # Check quantity discrepancy between GR and IR
            if ir_qty > gr_qty:
                status = "QUANTITY_VARIANCE_BLOCKED"
                payment_block = True
                sap_action = "SAP Payment Block 'R' (Miktar Hatasi)"
                variance_reason = f"Fatura edilen miktar ({ir_qty}), teslim alinan maldan ({gr_qty}) fazla! Odeme bloke edildi."
            elif price_variance_pct > 0.5:
                status = "PRICE_VARIANCE_BLOCKED"
                payment_block = True
                sap_action = "SAP Payment Block 'R' (Fiyat Farki)"
                variance_reason = f"Birim fatura fiyati ({ir_unit_price} {currency}), siparis fiyatindan ({po_netpr} {currency}) yuksek! (+%{price_variance_pct:.1f})"
            elif abs(price_diff) <= 0.5 and (gr_qty >= ir_qty):
                status = "MATCH_APPROVED"
                payment_block = False
                sap_action = "Ready for FI Payment Clearing (F110 Onayli)"
                variance_reason = "3-Way Match basarili. Miktar ve tutarlar mutabik."
            else:
                status = "REVIEW_REQUIRED"
                sap_action = "Manual Review Required"
                variance_reason = "Detayli kontrol gerekli."

        audit_results.append({
            "EBELN": ebeln,
            "EBELP": ebelp,
            "MATNR": matnr,
            "VENDOR": vendor_name,
            "PO_QTY": po_qty,
            "PO_NETPR": po_netpr,
            "GR_QTY": gr_qty,
            "IR_QTY": ir_qty,
            "IR_UNIT_PR": ir_unit_price,
            "CURRENCY": currency,
            "STATUS": status,
            "PAYMENT_BLOCK": payment_block,
            "SAP_ACTION": sap_action,
            "VARIANCE_REASON": variance_reason
        })

    return audit_results

def run_inventory_health_check():
    materials = load_csv("MARA_materials.csv")
    alerts = []
    
    for mat in materials:
        matnr = mat["MATNR"]
        desc = mat["MAKTX"]
        current_stock = float(mat["LABST"])
        reorder_point = float(mat["MINBE"])
        safety_stock = float(mat["EISBE"])
        uom = mat["MEINS"]
        
        status = "HEALTHY"
        recommendation = "Normal Stok Seviyesi"
        
        if current_stock < safety_stock:
            status = "CRITICAL_DEFICIT"
            shortage = safety_stock - current_stock
            recommendation = f"Kritik Guvenlik Stoku Asimi! Acil {reorder_point - current_stock} {uom} Siparis Talebi (ME51N) acilmalidir."
        elif current_stock < reorder_point:
            status = "REORDER_TRIGGERED"
            recommendation = f"Yeniden Siparis Seviyesi Altinda! Planli {reorder_point - current_stock} {uom} PR olusturulmali (MRP Planlama)."
            
        alerts.append({
            "MATNR": matnr,
            "MAKTX": desc,
            "CURRENT_STOCK": current_stock,
            "SAFETY_STOCK": safety_stock,
            "REORDER_POINT": reorder_point,
            "UOM": uom,
            "STATUS": status,
            "RECOMMENDATION": recommendation
        })
        
    return alerts

def generate_markdown_report(matching_results, inventory_results):
    report_path = os.path.join(REPORTS_DIR, "p2p_audit_summary.md")
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# SAP MM & FI: Procure-to-Pay (P2P) ve Stok Denetim Raporu\n\n")
        f.write(f"*Raporlama Tarihi: 2026-11-30 | Sistem: SAP S/4HANA Simülasyonu*\n\n")
        f.write("Bu rapor, SAP MM ve FI modülleri arasındaki entegrasyonu, **3-Way Matching (Sipariş - Mal Girişi - Fatura Eşleştirmesi)** kontrollerini ve **Malzeme İhtiyaç Planlaması (MRP)** stok durumunu analiz eder.\n\n")
        
        f.write("## 1. 3-Way Matching Denetimi (PO - GR - IR Mutabakatı)\n\n")
        f.write("| Satın Alma No | Malzeme | Tedarikçi | Sipariş (PO) | Mal Girişi (GR) | Fatura (IR) | Birim Fiyat | Durum | SAP Sistem Aksiyonu |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for r in matching_results:
            status_badge = "🟢 ONAY" if r["STATUS"] == "MATCH_APPROVED" else ("🔴 BLOKE" if r["PAYMENT_BLOCK"] else "🟡 BEKLEMEDE")
            f.write(f"| {r['EBELN']} | {r['MATNR']} | {r['VENDOR'][:18]}... | {r['PO_QTY']} | {r['GR_QTY']} | {r['IR_QTY']} | {r['IR_UNIT_PR'] or r['PO_NETPR']} {r['CURRENCY']} | {status_badge} | {r['SAP_ACTION']} |\n")
        
        f.write("\n### Tespit Edilen Tutarsızlıklar ve Risk Analizi\n\n")
        for r in matching_results:
            if r["STATUS"] in ["PRICE_VARIANCE_BLOCKED", "QUANTITY_VARIANCE_BLOCKED", "GR_IR_OPEN_BALANCE"]:
                f.write(f"- **PO `{r['EBELN']}` ({r['MATNR']}):** {r['VARIANCE_REASON']} -> **Aksiyon:** `{r['SAP_ACTION']}`\n")
                
        f.write("\n---\n\n")
        f.write("## 2. Envanter Sağlığı ve MRP Stok Uyarısı\n\n")
        f.write("| Malzeme Kodu | Açıklama | Mevcut Stok | Emniyet Stoku | Sipariş Noktası | Durum | Öneri / MRP Aksiyonu |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for inv in inventory_results:
            badge = "🟢 Normal" if inv["STATUS"] == "HEALTHY" else ("🔴 KRİTİK" if inv["STATUS"] == "CRITICAL_DEFICIT" else "🟡 SİPARİŞ VER")
            f.write(f"| {inv['MATNR']} | {inv['MAKTX']} | {inv['CURRENT_STOCK']} {inv['UOM']} | {inv['SAFETY_STOCK']} | {inv['REORDER_POINT']} | {badge} | {inv['RECOMMENDATION']} |\n")

        f.write("\n\n---\n*Rapor `scripts/p2p_analytics_and_audit.py` tarafından otomatik üretilmiştir.*")
        
    print(f"Audit report generated: {report_path}")

def print_terminal_summary(matching_results, inventory_results):
    print("\n" + "="*70)
    print("      SAP P2P AUDIT & 3-WAY MATCHING SYSTEM RESULTS")
    print("="*70)
    for r in matching_results:
        block_str = "[BLOCKED]" if r["PAYMENT_BLOCK"] else "[PASS]"
        print(f"PO {r['EBELN']} | {r['MATNR']} | PO:{r['PO_QTY']} GR:{r['GR_QTY']} IR:{r['IR_QTY']} | {block_str} {r['SAP_ACTION']}")
    
    print("\n" + "-"*70)
    print("      INVENTORY & MRP REORDER ALERTS")
    print("-"*70)
    for inv in inventory_results:
        if inv["STATUS"] != "HEALTHY":
            print(f"[{inv['STATUS']}] {inv['MATNR']} - {inv['MAKTX']}: Current {inv['CURRENT_STOCK']} (Safety: {inv['SAFETY_STOCK']}, Reorder: {inv['REORDER_POINT']})")
    print("="*70 + "\n")

if __name__ == "__main__":
    matching_res = run_3way_matching_audit()
    inventory_res = run_inventory_health_check()
    generate_markdown_report(matching_res, inventory_res)
    print_terminal_summary(matching_res, inventory_res)
