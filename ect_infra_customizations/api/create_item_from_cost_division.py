# import frappe

# def create_item_from_cost_division(doc, method):
#     """
#     Create or update a single Item entry when a Cost Family Division is saved.
#     """

#     try:
#         # Basic field references
#         material_code = doc.cost_family_sub_division_name
#         final_output = doc.final_output

#         if not material_code:
#             frappe.msgprint("⚠️ Material code (cost_family_sub_division_name) is missing.")
#             return

#         # Check if Item already exists by custom_material_code
#         existing_item = frappe.db.exists("Item", {"custom_material_code": material_code})

#         if existing_item:
#             frappe.msgprint("already exists")
#             # Update existing Item
#             item_doc = frappe.get_doc("Item", existing_item)
#             item_doc.custom_tittle = final_output
#             item_doc.description = final_output
#             item_doc.gst_hsn_code = "9998"
#             item_doc.item_group = "BOQ Item"
#             item_doc.save(ignore_permissions=True)
#             frappe.msgprint(f"🔄 Updated existing Item: {material_code}")

#         else:
#             # Create a new Item
#             new_item = frappe.get_doc({
#                 "doctype": "Item",
#                 "custom_material_code": material_code,
#                 "item_name": material_code,
#                 "item_group": "BOQ Item",  # Default
#                 "gst_hsn_code": "9998",    # Default
#                 "custom_tittle": final_output,
#                 "description": final_output,
#                 "is_stock_item": 1
#             })
#             new_item.insert(ignore_permissions=True)
#             frappe.msgprint(f"✅ Created new Item: {material_code}")

#         frappe.db.commit()

#     except Exception as e:
#         frappe.log_error(frappe.get_traceback(), "Error in create_item_on_save")
#         frappe.throw(f"❌ Error while creating Item: {e}")


# import frappe

# def create_item_from_cost_division(doc, method):
#     """
#     Create or update a single Item entry when Cost Family Division is saved.
#     Only checks for uniqueness based on custom_material_code.
#     """

#     try:
#         material_code = doc.cost_family_sub_division_name
#         final_output = doc.final_output

#         if not material_code:
#             frappe.msgprint("⚠️ Missing Cost Family Sub Division Name (Material Code).")
#             return

#         # Default static values
#         default_hsn = "9998"
#         default_item_group = "BOQ Item"
#         default_uom = "Nos"

#         # Check if Item already exists by custom_material_code
#         existing_item = frappe.db.exists("Item", {"custom_material_code": material_code})

#         if existing_item:
#             # Update existing Item
#             item_doc = frappe.get_doc("Item", existing_item)
#             item_doc.custom_tittle = final_output
#             item_doc.description = final_output
#             item_doc.save(ignore_permissions=True)
#             frappe.msgprint(f"🔄 Updated existing Item: {material_code}")
#         else:
#             # Create new Item
#             new_item = frappe.get_doc({
#                 "doctype": "Item",
#                 "custom_material_code": material_code,
#                 "item_name": material_code,
#                 "item_group": default_item_group,
#                 "gst_hsn_code": default_hsn,
#                 "custom_tittle": final_output,
#                 "description": final_output,
#                 "is_stock_item": 1,
#                 "stock_uom": default_uom
#             })
#             new_item.insert(ignore_permissions=True)
#             frappe.msgprint(f"✅ Created new Item: {material_code}")

#         frappe.db.commit()

#     except Exception as e:
#         frappe.log_error(frappe.get_traceback(), "Error in create_item_on_save")
#         frappe.throw(f"❌ Error while creating Item: {e}")



import frappe

def create_item_from_cost_division(self, method):
    """
    Always create a new Item entry every time a Cost Family Division is saved.
    No uniqueness or existence checks.
    """
    frappe.msgprint("funct calling")

    material_code = self.cost_family_sub_division_name
    final_output = self.final_output

    # Default static values
    default_hsn = "999800"
    default_item_group = "BOQ Item" 

    # Insert new Item directly
    # new_item = frappe.new_doc({
    #     "doctype": "Item",
    #     "custom_material_code": material_code,
    #     "item_name": material_code,
    #     "item_group": default_item_group,
    #     "gst_hsn_code": default_hsn,
    #     "custom_tittle": final_output,
    #     "description": final_output
    # })
    # new_item.save(ignore_permissions=True)
    item = frappe.new_doc('Item')
    #item.custom_material_code = material_code,
    frappe.msgprint(self.name)
    item.item_code = self.name    
    item.item_name = material_code
    item.item_group = default_item_group
    item.gst_hsn_code = default_hsn
    item.custom_tittle = final_output
    item.description = final_output
    item.save()
    frappe.db.commit()

    frappe.msgprint(f"✅ New Item created: {material_code}")
    
    
    # item = frappe.new_doc("Item")
    # item.custom_material_code =name
    # item.item_group = "Material Group"
    # item.is_stock_item = 1
    # item.item_code = name
    # item.gst_hsn_code = hsn
    # item.custom_tittle= final_output
    # item.description= final_output
    # item.stock_uom= uom
    
    # item.insert(ignore_mandatory=True)
    # frappe.db.commit()




# import frappe

# @frappe.whitelist()
# def create_items_from_all_cost_divisions():
#     """
#     Fetch all Cost Family Division records and create Item entries for each.
#     Skips items that already exist or have invalid link references.
#     """

#     # Default static values
#     default_hsn = "999800"
#     default_item_group = "BOQ Item"

#     # Fetch all Cost Family Divisions
#     divisions = frappe.get_all(
#         "Cost Family Division",
#         fields=[
#             "name",
#             "cost_family_sub_division_name",
#             "final_output"
#         ]
#     )

#     created_items = []
#     skipped_items = []
#     failed_items = []

#     for div in divisions:
#         material_code = div.get("cost_family_sub_division_name")
#         final_output = div.get("final_output") or ""
#         cost_division_name = div.get("name")

#         # Skip if no sub division name
#         if not material_code:
#             frappe.logger().warning(f"Skipping {cost_division_name} — no material code found.")
#             continue

#         # Skip if Item already exists
#         if frappe.db.exists("Item", material_code):
#             skipped_items.append(material_code)
#             continue

#         try:
#             # Create new Item document
#             item = frappe.new_doc("Item")
#             item.item_code = material_code
#             item.item_name = material_code
#             item.item_group = default_item_group
#             item.gst_hsn_code = default_hsn

#             # ✅ Safely handle custom_material_code Link issue
#             if frappe.db.exists("Material Code", material_code):
#                 item.custom_material_code = material_code
#             else:
#                 # If the link does not exist, skip linking to avoid LinkValidationError
#                 item.custom_material_code = ""

#             item.custom_tittle = final_output
#             item.description = final_output

#             # Save Item ignoring permission checks
#             item.insert(ignore_permissions=True)
#             created_items.append(material_code)

#         except Exception as e:
#             frappe.log_error(
#                 message=f"Error creating item for {material_code}: {str(e)}",
#                 title="Item Creation Error"
#             )
#             failed_items.append({"code": material_code, "error": str(e)})

#     # Commit changes after all insertions
#     frappe.db.commit()

#     # Show a summary message
#     msg = f"""
#     ✅ Items created: {len(created_items)}  
#     ⚠️ Skipped (already exist): {len(skipped_items)}  
#     ❌ Failed: {len(failed_items)}
#     """
#     frappe.msgprint(msg)

#     return {
#         "created_items": created_items,
#         "skipped_items": skipped_items,
#         "failed_items": failed_items
#     }
