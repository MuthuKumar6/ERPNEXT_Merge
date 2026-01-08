# import frappe

# PARENT_DOCTYPE = "General Abs Dynamic"
# CHILD_TABLE_FIELD = "general_abs_items"

# rows = [
#     ("", "<strong>I- WORKING ABSTRACT</strong>"),
#     ("A", "The Estimated amount For the Work Executed"),
#     ("A1", "Change of Scope Work Executed"),
#     ("B", "Amount reflecting adjustment in Price (For Price Escalation)"),
#     ("B1", "Steel, Cement, Other Materials Recovery"),
#     ("C", "<span style='color:#28a745'><strong>The Total Value Of work Executed after adjusting the Price escalation</strong></span>"),

#     ("", "<strong>II- GOOD SERVICE TAX</strong>"),
#     ("D1", "SGST"),
#     ("D2", "CGST"),
#     ("D3", "IGST"),
#     ("D", "<span style='color:#28a745'><strong>TAX VALUE</strong></span>"),
#     ("E", "<span style='color:#28a745'><strong>TOTAL Value of Work Executed (Including GST)</strong></span>"),

#     ("", "<strong>OTHER TAXES</strong>"),
#     ("", "<strong>III- Other Taxes - Deducted</strong>"),
#     ("F1", "TDS"),
#     ("F2", "TDS on SGST & CGST"),
#     ("F3", "Professional Charges"),
#     ("F4", "Cess"),
#     ("F5", "Other Taxes - LWF"),
#     ("F", "<span style='color:#dc3545'><strong>TOTAL STATUTORY DEDUCTIONS</strong></span>"),

#     ("", "<strong>IV- Other Taxes - Collected</strong>"),
#     ("G1", "TCS"),
#     ("G2", "Other Taxes - LWF"),
#     ("G", "<span style='color:#28a745'><strong>TOTAL OTHER TAXES</strong></span>"),
#     ("H", "<span style='color:#28a745'><strong>Gross Total incl. of all Taxes</strong></span>"),

#     ("I", "Payment recommended for release from Basic value & __% (A)"),
#     ("J", "Mobilization of advance Payment"),

#     ("", "<strong>V- BASIC DEDUCTIONS</strong>"),
#     ("K1", "Payment Hold Basic value"),
#     ("K2", "Recovery against Mobilization advance -Basic"),
#     ("K3", "Recovery against Mobilization advance -Tax"),
#     ("K4", "Retention amount from Basic"),
#     ("K5", "Interest on the Mobilization advance"),
#     ("K6", "PF - Deductions"),
#     ("K7", "Material Issued on Deduction Basis"),
#     ("K8", "Recovery from Bills Towards Machinery Damage / Service Charges"),
#     ("K9", "Deduction from Bills for Non-Compliance with Safety / Quality Standards"),
#     ("K10", "Recovery of Material Loss from Agency Bills"),
#     ("K11", "Deduction from Bills Towards Machinery Hire Charges"),
#     ("K12", "Payment Hold - GST of Running Bills"),
#     ("K13", "Payment Hold change of scope"),
#     ("K14", "Payment Hold Price Escalation"),
#     ("K15", "Payment Deductions Against Running Bills"),
#     ("K", "<span style='color:#dc3545'><strong>TOTAL BASIC DEDUCTIONS</strong></span>"),

#     ("", "<strong>VI- RELEASES</strong>"),
#     ("L1", "Amount Release against Hold-up Amount"),
#     ("L2", "Amount Release against Running Bill Balance Amount"),
#     ("L3", "Amount Release against Material Hold Amount"),
#     ("L4", "Amount Release against Service Hold Amount"),
#     ("L5", "Amount Release against PF Hold Amount"),
#     ("L6", "Amount Release against Compliance with Safety / Quality Standards"),
#     ("L7", "Amount Release against Vendor Performance"),
#     ("L8", "Amount Release against Change of scope"),
#     ("L9", "Amount Release against GST Hold-up Amount"),
#     ("L10", "Amount Release against Price Escalation"),
#     ("L11", "Amount Release against Vendor Performance"),
#     ("L12", "Amount Release against Machinery Damage rectification by vendor"),
#     ("L13", "Amount Release against Interest recovery"),
#     ("L", "<span style='color:#28a745'><strong>Total Release</strong></span>"),
#     ("M", "<span style='color:#28a745'><strong>Net Amount</strong></span>"),
#     ("N", "<span style='color:#28a745'><strong>NET PAYABLE AMOUNT - Over all</strong></span>")
# ]

# # Create Parent document
# doc = frappe.new_doc(PARENT_DOCTYPE)

# # Append child rows
# for sino, desc in rows:
#     doc.append(CHILD_TABLE_FIELD, {
#         "sino": sino,
#         "description": desc
#     })

# doc.insert()
# frappe.db.commit()

# print(f"Inserted document: {doc.name}")




import frappe

def execute():
    PARENT_DOCTYPE = "General Abs Dynamic"
    CHILD_TABLE_FIELD = "general_abs_items"

    rows = [
    ("", "<strong>I- WORKING ABSTRACT</strong>"),
    ("A", "The Estimated amount For the Work Executed"),
    ("A1", "Change of Scope Work Executed"),
    ("B", "Amount reflecting adjustment in Price (For Price Escalation)"),
    ("B1", "Steel, Cement, Other Materials Recovery"),
    ("C", "<span style='color:#28a745'><strong>The Total Value Of work Executed after adjusting the Price escalation</strong></span>"),

    ("", "<strong>II- GOOD SERVICE TAX</strong>"),
    ("D1", "SGST"),
    ("D2", "CGST"),
    ("D3", "IGST"),
    ("D", "<span style='color:#28a745'><strong>TAX VALUE</strong></span>"),
    ("E", "<span style='color:#28a745'><strong>TOTAL Value of Work Executed (Including GST)</strong></span>"),

    ("", "<strong>OTHER TAXES</strong>"),
    ("", "<strong>III- Other Taxes - Deducted</strong>"),
    ("F1", "TDS"),
    ("F2", "TDS on SGST & CGST"),
    ("F3", "Professional Charges"),
    ("F4", "Cess"),
    ("F5", "Other Taxes - LWF"),
    ("F", "<span style='color:#dc3545'><strong>TOTAL STATUTORY DEDUCTIONS</strong></span>"),

    ("", "<strong>IV- Other Taxes - Collected</strong>"),
    ("G1", "TCS"),
    ("G2", "Other Taxes - LWF"),
    ("G", "<span style='color:#28a745'><strong>TOTAL OTHER TAXES</strong></span>"),
    ("H", "<span style='color:#28a745'><strong>Gross Total incl. of all Taxes</strong></span>"),

    ("I", "Payment recommended for release from Basic value & __% (A)"),
    ("J", "Mobilization of advance Payment"),

    ("", "<strong>V- BASIC DEDUCTIONS</strong>"),
    ("K1", "Payment Hold Basic value"),
    ("K2", "Recovery against Mobilization advance -Basic"),
    ("K3", "Recovery against Mobilization advance -Tax"),
    ("K4", "Retention amount from Basic"),
    ("K5", "Interest on the Mobilization advance"),
    ("K6", "PF - Deductions"),
    ("K7", "Material Issued on Deduction Basis"),
    ("K8", "Recovery from Bills Towards Machinery Damage / Service Charges"),
    ("K9", "Deduction from Bills for Non-Compliance with Safety / Quality Standards"),
    ("K10", "Recovery of Material Loss from Agency Bills"),
    ("K11", "Deduction from Bills Towards Machinery Hire Charges"),
    ("K12", "Payment Hold - GST of Running Bills"),
    ("K13", "Payment Hold change of scope"),
    ("K14", "Payment Hold Price Escalation"),
    ("K15", "Payment Deductions Against Running Bills"),
    ("K", "<span style='color:#dc3545'><strong>TOTAL BASIC DEDUCTIONS</strong></span>"),

    ("", "<strong>VI- RELEASES</strong>"),
    ("L1", "Amount Release against Hold-up Amount"),
    ("L2", "Amount Release against Running Bill Balance Amount"),
    ("L3", "Amount Release against Material Hold Amount"),
    ("L4", "Amount Release against Service Hold Amount"),
    ("L5", "Amount Release against PF Hold Amount"),
    ("L6", "Amount Release against Compliance with Safety / Quality Standards"),
    ("L7", "Amount Release against Vendor Performance"),
    ("L8", "Amount Release against Change of scope"),
    ("L9", "Amount Release against GST Hold-up Amount"),
    ("L10", "Amount Release against Price Escalation"),
    ("L11", "Amount Release against Vendor Performance"),
    ("L12", "Amount Release against Machinery Damage rectification by vendor"),
    ("L13", "Amount Release against Interest recovery"),
    ("L", "<span style='color:#28a745'><strong>Total Release</strong></span>"),
    ("M", "<span style='color:#28a745'><strong>Net Amount</strong></span>"),
    ("N", "<span style='color:#28a745'><strong>NET PAYABLE AMOUNT - Over all</strong></span>")
]

    doc = frappe.new_doc(PARENT_DOCTYPE)

    for sino, desc in rows:
        doc.append(CHILD_TABLE_FIELD, {
            "sino": sino,
            "description": desc
        })

    doc.insert()
    frappe.db.commit()

    return doc.name

