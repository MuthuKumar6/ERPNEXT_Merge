# import frappe

# @frappe.whitelist()
# def revise_purchase_order(purchase_order):
#     """
#     This function copies purchase_order value into custom_custom_purchase_order
#     in all Purchase Receipt Items linked with that Purchase Order.
#     """
#     # Fetch all Purchase Receipts linked to the given Purchase Order
#     purchase_receipt_items = frappe.get_all(
#         "Purchase Receipt Item",
#         filters={"purchase_order": purchase_order},
#         # fields=["name", "parent"]
#         fields=["name", "purchase_order", "purchase_order_item"]

#     )

#     for item in purchase_receipt_items:
#         # Update the custom field in each matching record
#         # frappe.db.set_value(
#         #     "Purchase Receipt Item",
#         #     item["name"],
#         #     "custom_custom_purchase_order",
#         #     purchase_order
#         # )
#         frappe.db.set_value(
#             "Purchase Receipt Item",
#             item["name"],
#             {
#                 "custom_custom_purchase_order": item["purchase_order"],
#                 "custom_custom_purchase_order_item": item["purchase_order_item"]
#             }
#         )
#         frappe.db.set_value(
#             "Purchase Receipt Item",
#             item["name"],
#             "purchase_order",
#             ""
#         )
#         frappe.db.set_value(
#             "Purchase Receipt Item",
#             item["name"],
#             "purchase_order_item",
#             ""
#         )
        

#     frappe.db.commit()
#     return {"status": "success"}




# Version 01


# import frappe

# @frappe.whitelist()
# def revise_purchase_order(purchase_order):
#     """
#     Copies 'purchase_order' → 'custom_custom_purchase_order'
#     and 'purchase_order_item' → 'custom_custom_purchase_order_item',
#     then clears original fields for all related Purchase Receipt Items.
#     """
#     purchase_receipt_items = frappe.get_all(
#         "Purchase Receipt Item",
#         filters={"purchase_order": purchase_order},
#         fields=["name", "purchase_order", "purchase_order_item"]
#     )

#     for item in purchase_receipt_items:
#         # Combine all updates in one call
#         frappe.db.set_value(
#             "Purchase Receipt Item",
#             item["name"],
#             {
#                 "custom_custom_purchase_order": item["purchase_order"],
#                 "custom_custom_purchase_order_item": item["purchase_order_item"],
#                 "purchase_order": "",
#                 "purchase_order_item": ""
#             }
#         )
#         frappe.db.set_value(
#             "Purchase Order Item",
#             item["purchase_order_item"],
#             {
#                 "custom_purchase_receipt_item": item["name"],
#                 "custom_purchase_receipt": item["parent"],
#             }
#         )

#     frappe.db.commit()
#     return {"status": "success", "count": len(purchase_receipt_items)}


#version 2

import frappe

@frappe.whitelist()
def revise_purchase_order(purchase_order):
    """
    Copies 'purchase_order' → 'custom_custom_purchase_order'
    and 'purchase_order_item' → 'custom_custom_purchase_order_item',
    clears originals, links Purchase Receipt → Purchase Order Item,
    then cancels the Purchase Order automatically.
    """
    # Fetch all related Purchase Receipt Items
    purchase_receipt_items = frappe.get_all(
        "Purchase Receipt Item",
        filters={"purchase_order": purchase_order},
        fields=["name", "parent", "purchase_order", "purchase_order_item"]
    )

    for item in purchase_receipt_items:
        # Move purchase_order and purchase_order_item to custom fields, clear originals
        frappe.db.set_value(
            "Purchase Receipt Item",
            item["name"],
            {
                "custom_custom_purchase_order": item["purchase_order"],
                "custom_custom_purchase_order_item": item["purchase_order_item"],
                "purchase_order": "",
                "purchase_order_item": ""
            }
        )

        # Also store reverse link in Purchase Order Item (optional)
        if item.get("purchase_order_item"):
            frappe.db.set_value(
                "Purchase Order Item",
                item["purchase_order_item"],
                {
                    "custom_purchase_receipt_item": item["name"],
                    "custom_purchase_receipt": item["parent"],
                }
            )

    # Cancel the Purchase Order automatically
    po_doc = frappe.get_doc("Purchase Order", purchase_order)
    if po_doc.docstatus == 1:
        po_doc.cancel()

    frappe.db.commit()
    return {"status": "success", "count": len(purchase_receipt_items)}


# def relink_purchase_receipts_after_amend(doc, method):
#     if doc.amended_from:
#         old_po = doc.amended_from

#         receipt_items = frappe.get_all(
#             "Purchase Receipt Item",
#             filters={"custom_custom_purchase_order": old_po},
#             fields=["name", "custom_custom_purchase_order_item"]
#         )

#         for item in receipt_items:
#             frappe.db.set_value(
#                 "Purchase Receipt Item",
#                 item["name"],
#                 {
#                     "purchase_order": doc.name,
#                     "purchase_order_item": item["custom_custom_purchase_order_item"]
#                 }
#             )

#         frappe.db.commit()
#         frappe.msgprint(f"Re-linked {len(receipt_items)} Purchase Receipt Items to {doc.name}")


# Before checking validation for order and receipt
# def relink_purchase_receipts_after_amend(doc, method):
#     if not doc.amended_from:
#         return

#     old_po = doc.amended_from

#     # Fetch all Purchase Receipt Items linked to old Purchase Order
#     receipt_items = frappe.get_all(
#         "Purchase Receipt Item",
#         filters={"custom_custom_purchase_order": old_po},
#         fields=["name", "custom_custom_purchase_order_item"]
#     )

#     # Fetch the child items of the new Purchase Order
#     new_po_items = frappe.get_all(
#         "Purchase Order Item",
#         filters={"parent": doc.name},
#         fields=["name", "idx"]
#     )

#     # Fetch the child items of the old Purchase Order (to map idx)
#     old_po_items = frappe.get_all(
#         "Purchase Order Item",
#         filters={"parent": old_po},
#         fields=["name", "idx"]
#     )

#     # Create a mapping of idx → new item name for the new PO
#     idx_to_new_item = {item["idx"]: item["name"] for item in new_po_items}

#     # Create a mapping of old_item_name → idx from the old PO
#     old_item_to_idx = {item["name"]: item["idx"] for item in old_po_items}
    
#     updated_count = 0

#     # Now update each Purchase Receipt Item
#     for r_item in receipt_items:
#         old_item_name = r_item["custom_custom_purchase_order_item"]
#         item_idx = old_item_to_idx.get(old_item_name)
#         new_item_name = idx_to_new_item.get(item_idx)

#         if new_item_name:
#             frappe.db.set_value(
#                 "Purchase Receipt Item",
#                 r_item["name"],
#                 {
#                     "purchase_order": doc.name,
#                     "purchase_order_item": new_item_name,
#                     "custom_custom_purchase_order": doc.name,
#                     "custom_custom_purchase_order_item": new_item_name
#                 }
#             )
#             updated_count += 1


#     frappe.db.commit()
#     frappe.msgprint(f"Re-linked {updated_count} Purchase Receipt Items to amended Purchase Order {doc.name}")


#After Validation check

# def relink_purchase_receipts_after_amend(doc, method):
#     if not doc.amended_from:
#         return

#     old_po = doc.amended_from

#     # Fetch all Purchase Receipt Items linked to old Purchase Order
#     receipt_items = frappe.get_all(
#         "Purchase Receipt Item",
#         filters={"custom_custom_purchase_order": old_po},
#         fields=["name", "custom_custom_purchase_order_item", "qty", "parent"]
#     )

#     # Fetch new PO items (to map idx and quantities)
#     new_po_items = frappe.get_all(
#         "Purchase Order Item",
#         filters={"parent": doc.name},
#         fields=["name", "idx", "qty"]
#     )

#     # Fetch old PO items (to map old → new)
#     old_po_items = frappe.get_all(
#         "Purchase Order Item",
#         filters={"parent": old_po},
#         fields=["name", "idx", "qty"]
#     )

#     # Build mappings
#     idx_to_new_item = {item["idx"]: item for item in new_po_items}
#     old_item_to_idx = {item["name"]: item["idx"] for item in old_po_items}
#     old_item_qty_map = {item["name"]: item["qty"] for item in old_po_items}

#     updated_count = 0
#     errors = []

#     for r_item in receipt_items:
#         old_item_name = r_item["custom_custom_purchase_order_item"]
#         item_idx = old_item_to_idx.get(old_item_name)
#         new_item = idx_to_new_item.get(item_idx)

#         if not new_item:
#             errors.append(f"No matching item found in amended Purchase Order for {old_item_name}")
#             continue

#         # ✅ Quantity validation
#         po_qty = new_item["qty"]
#         receipt_qty = r_item["qty"]

#         if receipt_qty > po_qty:
#             # errors.append(
#             #     f"Qty Mismatch: Receipt ({receipt_qty}) > Order ({po_qty}) "
#             #     f"for item linked to Purchase Receipt {r_item['parent']}"
#             # )
#             frappe.msgprint("Receipt Qty Is More That Order")
#             frappe.validate = False
#             return
#             #continue  # skip this record

#         # ✅ Update fields if valid
#         frappe.db.set_value(
#             "Purchase Receipt Item",
#             r_item["name"],
#             {
#                 "purchase_order": doc.name,
#                 "purchase_order_item": new_item["name"],
#                 "custom_custom_purchase_order": doc.name,
#                 "custom_custom_purchase_order_item": new_item["name"]
#             }
#         )
#         updated_count += 1

#     frappe.db.commit()

#     # ✅ Display summary message
#     if errors:
#         frappe.msgprint(
#             f"⚠️ {len(errors)} items skipped due to validation errors:<br>"
#             + "<br>".join(errors)
#         )
#     frappe.msgprint(f"✅ Successfully re-linked {updated_count} Purchase Receipt Items to {doc.name}")





def relink_purchase_receipts_after_amend(doc, method):
    if not doc.amended_from:
        return

    old_po = doc.amended_from

    # Fetch all Purchase Receipt Items linked to old Purchase Order
    receipt_items = frappe.get_all(
        "Purchase Receipt Item",
        filters={"custom_custom_purchase_order": old_po},
        fields=["name", "custom_custom_purchase_order_item", "qty", "parent"]
    )

    # Fetch new and old Purchase Order Items
    new_po_items = frappe.get_all(
        "Purchase Order Item",
        filters={"parent": doc.name},
        fields=["name", "idx", "qty"]
    )

    old_po_items = frappe.get_all(
        "Purchase Order Item",
        filters={"parent": old_po},
        fields=["name", "idx", "qty"]
    )

    # Mapping: idx → new item, old item name → idx
    idx_to_new_item = {item["idx"]: item for item in new_po_items}
    old_item_to_idx = {item["name"]: item["idx"] for item in old_po_items}

    # --- 🔒 STRICT VALIDATION BEFORE ANY UPDATE ---
    for r_item in receipt_items:
        old_item_name = r_item["custom_custom_purchase_order_item"]
        item_idx = old_item_to_idx.get(old_item_name)
        new_item = idx_to_new_item.get(item_idx)

        # 1️⃣ Check if matching item exists in amended PO
        if not new_item:
            frappe.throw(
                f"❌ Matching item not found in amended Purchase Order for old item <b>{old_item_name}</b>.<br>"
                f"Please verify your amended Purchase Order structure."
            )

        # 2️⃣ Validate quantity
        po_qty = new_item["qty"]
        receipt_qty = r_item["qty"]

        if receipt_qty > po_qty:
            frappe.throw(
                f"❌ Quantity Mismatch Detected:<br>"
                f"In Purchase Receipt <b>{r_item['parent']}</b>, "
                f"item linked to <b>{old_item_name}</b> has Qty <b>{receipt_qty}</b>, "
                f"but amended Purchase Order allows only <b>{po_qty}</b>.<br><br>"
                f"Please correct the quantities before proceeding."
            )

    # --- ✅ If all validations passed, perform the updates ---
    updated_count = 0
    for r_item in receipt_items:
        old_item_name = r_item["custom_custom_purchase_order_item"]
        item_idx = old_item_to_idx.get(old_item_name)
        new_item = idx_to_new_item.get(item_idx)

        frappe.db.set_value(
            "Purchase Receipt Item",
            r_item["name"],
            {
                "purchase_order": doc.name,
                "purchase_order_item": new_item["name"],
                "custom_custom_purchase_order": doc.name,
                "custom_custom_purchase_order_item": new_item["name"]
            }
        )
        updated_count += 1

    frappe.db.commit()
    frappe.msgprint(f"✅ Successfully re-linked {updated_count} Purchase Receipt Items to amended Purchase Order {doc.name}")




def validate_invoice_qty_vs_po(doc, method):
    """
    Strictly validates that Purchase Invoice item quantities exactly match
    their corresponding Purchase Order item quantities.
    Stops the process immediately if mismatches are found.
    """

    if not doc.items:
        return

    errors = []

    for item in doc.items:
        print("item", item)
        print("doc.items", doc.purchase_order, doc.purchase_order_item)
        if not item.purchase_order or not item.purchase_order_item:
            continue  # Skip items not linked to PO

        # Fetch PO Item details
        po_item = frappe.db.get_value(
            "Purchase Order Item",
            item.purchase_order_item,
            ["qty", "parent"],
            as_dict=True
        )

        if not po_item:
            errors.append(
                f"❌ Purchase Order Item not found for Invoice Item <b>{item.item_code}</b>."
            )
            continue

        po_qty = float(po_item.qty)
        inv_qty = float(item.qty)

        # Check if qty is same
        if inv_qty != po_qty:
            errors.append(
                f"❌ Qty mismatch for Item <b>{item.item_code}</b>:<br>"
                f"Purchase Order (<b>{po_item.parent}</b>) Qty = <b>{po_qty}</b>, "
                f"but Invoice Qty = <b>{inv_qty}</b>."
            )

    # If any mismatches → stop process completely
    if errors:
        frappe.throw(
            "Quantity mismatch detected between Purchase Order and Purchase Invoice:<br><br>"
            + "<br>".join(errors)
        )
