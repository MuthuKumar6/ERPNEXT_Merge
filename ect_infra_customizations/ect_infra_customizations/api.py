import frappe
from datetime import datetime
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe import _
from frappe.model import child_table_fields, default_fields, table_fields
import json
from frappe.model.mapper import get_mapped_doc



#-------------------------------------------------------------------------------------------------


# @frappe.whitelist()
# def value_filter():
#     try:
#         # SQL query to fetch the required data
#         query = """
#             SELECT 
#             T.custom_project_code
#             FROM 
#                 `tabTask` AS T
#             INNER JOIN 
#                 `tabBudget Allocation` AS BA
#             ON 
#                 BA.code = T.custom_code
#             WHERE 
#                 BA.workflow_state = 'Authorized'
#         """
#         # Execute the query and fetch results
#         result = frappe.db.sql(query, as_dict=False)
        
#         # Extract the first column (custom_project_code) into a list
#         project_codes = [row[0] for row in result] if result else []
        
#         # Return the list
#         return project_codes
#     except Exception as e:
#         frappe.log_error(message=str(e), title="Value Filter Error")
#         return []


@frappe.whitelist()
def task_valuefilter():
    return frappe.db.get_all('Task', {"workflow_state":"Authorized"},pluck='custom_project_code')
    # resList = []
    # for each in value:
    #     if each:
    #         resList.append(each)
    # return resList



#--------------------------------------MATERIAL REQUEST-----------------------------------------------------
@frappe.whitelist()
def get_project_name(project_code):
    project_name=frappe.db.get_value('Project Setup',{'project_code':project_code},['project_name'])
    if project_name:
        return {'function':'Success','value':project_name}
    else:
        project_code_name=frappe.db.get_value('Job Register',project_code,['job_code'])
        return {'function':'Failed','value':f'Project Code <b>{ project_code_name}</b> is  <b>Not Mapped </b> in <b>Any Project Setup </b>'}
    
@frappe.whitelist()
def get_plan_startup_details(project_code,project_type,cost_type):
    job_code_id=frappe.db.get_value('Job Register',project_code,['job_code'])
    project_code_name=frappe.db.get_value('Job Register',project_code,['job_code'])
    if job_code_id:
        budget_allocation_list=frappe.db.get_all('Budget Allocation',{'code':job_code_id},['name'])
        if budget_allocation_list:
            budget_allocation_doc=frappe.get_doc('Budget Allocation',budget_allocation_list[0].name)
            if budget_allocation_doc:
                return {'function':'Success','value':budget_allocation_doc}
            else:
                return {'function':'Failed','value':f'<b>There is No Plan Startup</b> is  <b>Mapped </b> against this Project Code <b>{project_code_name} </b>'}
        else:
            return {'function':'Failed','value':f'<b>There is No Plan Startup</b> is  <b>Mapped </b> against this Project Code <b>{project_code_name} </b>'}
            
    else:
        return {'function':'Failed','value':f'<b>There is No Plan Startup</b> is  <b>Mapped </b> against this Project Code <b>{project_code_name} </b>'}
        
@frappe.whitelist()
def get_direct_indirect_cost_details(project_code,project_type,cost_type):
    project_setup_id=frappe.db.get_value('Project Setup',{'project_code':project_code},['name'])
    project_code_name=frappe.db.get_value('Job Register',project_code,['job_code'])
    if project_setup_id:
        project_setup_doc=frappe.get_doc('Project Setup',project_setup_id)
        if project_setup_doc:
            return {'function':'Success','value':project_setup_doc,'cost_type':cost_type}
        else:
            return {'function':'Failed','value':f'Project Code <b>{ project_code_name}</b> is  <b>Not Mapped </b> in <b>Any Project Setup </b>'}
    else:
        return {'function':'Failed','value':f'Project Code <b>{ project_code_name}</b> is  <b>Not Mapped </b> in <b>Any Project Setup </b>'}
    
@frappe.whitelist()
def get_request_item_details(work_type):
    working_type_ace_doc=frappe.get_doc('Working Type ACE',work_type)
    if working_type_ace_doc:
        return {'function':'Success','value':working_type_ace_doc}
    else:
        return {'function':'Failed','value':f'Working Type  <b>{work_type}</b> is  <b>Not Mapped </b> in <b>Any Working Type ACE List </b>'}
    
# @frappe.whitelist()
# def before_save_material_request(doc,method=None):
#     if doc.items:
#         for item in doc.items:
#             if item.custom_original_qty and item.qty !=item.custom_original_qty:
#                 item.custom_modified_qty=item.qty - item.custom_original_qty
#             if item.custom_original_amount and item.amount !=item.custom_original_amount:
#                 item.custom_modified_amount=item.amount - item.custom_original_amount

@frappe.whitelist()
def before_save_po_pr(doc,method=None):
    if doc.items:
        for item in doc.items:
            if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                if item.custom_original_qty != item.custom_submitted_qty:
                    item.custom_original_qty = item.custom_submitted_qty
                if item.custom_original_amount != item.custom_submitted_amount :
                    item.custom_original_amount = item.custom_submitted_amount
                if item.custom_original_rate != item.custom_submitted_rate :
                    item.custom_original_rate = item.custom_submitted_rate

@frappe.whitelist()
def on_submit_mr_po_pr(doc,method=None):
    if doc.items:
        for item in doc.items:
            if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                item.custom_submitted_qty = item.custom_modified_qty
                item.custom_submitted_amount = item.custom_modified_amount
                item.custom_submitted_rate = item.custom_modified_rate
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        doc.reload()

@frappe.whitelist()
def before_submit_mr_po_pr(doc,method=None):
    print("docs of MR", doc)
    frappe.msgprint("function call from point 1")
    if doc.items:
        for item in doc.items:
            if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                item_obj=frappe._dict({
                    "project_code":item.custom_project_code,
                    "project_type":item.custom_project_type,
                    "cost_type":item.custom_cost_type,
                })
                quantity = 0
                amount = 0
                quantity_add=None
                quantity_remove=None
                amount_addition=None
                amount_removed=None
                if item.custom_cost_family_code :
                    item_obj["cost_family_code"]=item.custom_cost_family_code
                if item.custom_cost_group_code :
                    item_obj["cost_group_code"]=item.custom_cost_group_code
                if item.custom_working_type :
                    item_obj["working_type"]=item.custom_working_type
                if item.custom_boq_no :
                    item_obj["boq_no"]=item.custom_boq_no
                # if method =="on_trash":
                #     item_obj["quantity"]=item.custom_original_qty
                #     quantity_remove="Yes"
                #     item_obj["amount"]=item.custom_original_amount
                #     amount_removed="Yes"
                # else:
                if item.custom_original_qty and item.custom_modified_qty:
                    if item.custom_original_qty != item.custom_modified_qty:
                        if item.custom_original_qty > item.custom_modified_qty:
                            quantity=item.custom_original_qty - item.custom_modified_qty
                            item_obj["quantity"]=quantity
                            quantity_remove="Yes"
                        elif item.custom_original_qty < item.custom_modified_qty:
                            quantity=item.custom_modified_qty - item.custom_original_qty
                            item_obj["quantity"]=quantity
                            quantity_add="Yes"
                if item.custom_original_amount and item.custom_modified_amount:
                    if item.custom_original_amount != item.custom_modified_amount:
                        if item.custom_original_amount > item.custom_modified_amount:
                            amount=item.custom_original_amount - item.custom_modified_amount
                            item_obj["amount"]=amount
                            amount_removed="Yes"
                        elif item.custom_original_amount < item.custom_modified_amount:
                            amount=item.custom_modified_amount - item.custom_original_amount
                            item_obj["amount"]=amount
                            amount_addition="Yes"
                # item.custom_original_qty=item.custom_modified_qty
                # item.custom_original_amount=item.custom_modified_amount
                # item.custom_original_rate=item.custom_modified_rate
                if quantity > 0 or amount > 0:
                    budget_calculations(item=item_obj,qty_add=quantity_add,qty_remove=quantity_remove,amount_add=amount_addition,amount_remove=amount_removed)
        frappe.db.commit()

@frappe.whitelist()
def on_update_after_submit_po(doc,method=None):
    from erpnext.buying.doctype.purchase_order.purchase_order import update_status
    frappe.log_error("on_update_after_submit_po", [doc.status,doc.workflow_state,doc.custom_is_budget_resent])
    try:
        # if doc.workflow_state in ["On Hold", "Closed"] :
        #     update_status(doc.workflow_state, doc.name)
        # else:
        #     update_status('Submitted', doc.name)

        if doc.items  and doc.docstatus == 1 and doc.workflow_state in ["Authorized", "Closed"]:
            budget_resent = 0
            status_value = 'Submitted'
            for item in doc.items:
                if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                    item_obj=frappe._dict({
                        "project_code":item.custom_project_code,
                        "project_type":item.custom_project_type,
                        "cost_type":item.custom_cost_type,
                    })
                    quantity = 0
                    amount = 0
                    quantity_add=None
                    quantity_remove=None
                    amount_addition=None
                    amount_removed=None
                    if item.custom_cost_family_code :
                        item_obj["cost_family_code"]=item.custom_cost_family_code
                    if item.custom_cost_group_code :
                        item_obj["cost_group_code"]=item.custom_cost_group_code
                    if item.custom_working_type :
                        item_obj["working_type"]=item.custom_working_type
                    if item.custom_boq_no :
                        item_obj["boq_no"]=item.custom_boq_no
                    
                    if item.received_qty and item.qty:
                        if item.received_qty != item.qty:
                            if item.received_qty < item.qty:
                                quantity=item.qty - item.received_qty
                                item_obj["quantity"]=quantity
                                amount = quantity * item.rate
                                item_obj["amount"]=amount

                                if doc.workflow_state == "Authorized" and doc.custom_is_budget_resent :
                                    quantity_remove="Yes"
                                    amount_removed="Yes"
                                    budget_resent = 0
                                    status_value = 'Submitted'
                                if doc.workflow_state == "Closed" and not doc.custom_is_budget_resent :
                                    quantity_add="Yes"
                                    amount_addition="Yes"
                                    budget_resent = 1
                                    status_value = 'Closed'

                    frappe.log_error("item_obj", [item_obj, quantity_add, quantity_remove, amount_addition, amount_removed])
                    if (quantity > 0 or amount > 0) and (quantity_add or quantity_remove or amount_addition or amount_removed):
                        budget_calculations(item=item_obj,qty_add=quantity_add,qty_remove=quantity_remove,amount_add=amount_addition,amount_remove=amount_removed)
            update_status(status_value, doc.name)
            frappe.db.set_value("Purchase Order",doc.name,"custom_is_budget_resent",budget_resent)
            # doc.custom_is_budget_resent = budget_resent
            frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Error in on_update_after_submit_po:", frappe.get_traceback())


@frappe.whitelist()
def before_cancel_po_pr(doc,method=None):
    if doc.items:
        if doc.doctype == "Purchase Order" and doc.custom_order_type == "Service Request" :
            before_cancel_mr_po_pr(doc,method="before_cancel")
        elif doc.doctype == "Purchase Receipt" and doc.custom_is_direct_purchase == 1 :
            before_cancel_mr_po_pr(doc,method="before_cancel")
        else:
            for item in doc.items:
                if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                    item_obj=frappe._dict({
                        "project_code":item.custom_project_code,
                        "project_type":item.custom_project_type,
                        "cost_type":item.custom_cost_type,
                    })
                    quantity = 0
                    amount = 0
                    quantity_add=None
                    quantity_remove=None
                    amount_addition=None
                    amount_removed=None
                    if item.custom_cost_family_code :
                        item_obj["cost_family_code"]=item.custom_cost_family_code
                    if item.custom_cost_group_code :
                        item_obj["cost_group_code"]=item.custom_cost_group_code
                    if item.custom_working_type :
                        item_obj["working_type"]=item.custom_working_type
                    if item.custom_boq_no :
                        item_obj["boq_no"]=item.custom_boq_no
                
                    if item.custom_original_qty and item.custom_modified_qty:
                        if item.custom_original_qty != item.custom_modified_qty:
                            if item.custom_original_qty > item.custom_modified_qty:
                                quantity=item.custom_original_qty - item.custom_modified_qty
                                item_obj["quantity"]=quantity
                                quantity_add="Yes"
                            elif item.custom_original_qty < item.custom_modified_qty:
                                quantity=item.custom_modified_qty - item.custom_original_qty
                                item_obj["quantity"]=quantity
                                quantity_remove="Yes"
                    if item.custom_original_amount and item.custom_modified_amount:
                        if item.custom_original_amount != item.custom_modified_amount:
                            if item.custom_original_amount > item.custom_modified_amount:
                                amount=item.custom_original_amount - item.custom_modified_amount
                                item_obj["amount"]=amount
                                amount_addition="Yes"
                            elif item.custom_original_amount < item.custom_modified_amount:
                                amount=item.custom_modified_amount - item.custom_original_amount
                                item_obj["amount"]=amount
                                amount_removed="Yes"
                    # item.custom_original_qty=item.custom_modified_qty
                    # item.custom_original_amount=item.custom_modified_amount
                    # item.custom_original_rate=item.custom_modified_rate
                    if quantity > 0 or amount > 0 :
                        budget_calculations(item=item_obj,qty_add=quantity_add,qty_remove=quantity_remove,amount_add=amount_addition,amount_remove=amount_removed)
            frappe.db.commit()

@frappe.whitelist()
def on_trash_mr_po_pr(doc,method=None):
    # doc=frappe.get_doc("Material Request",docname)
    if doc.docstatus == 0:
        conditions = check_on_trash_condition(doc)
        if conditions["function"] == "Success":
            if doc.items:
                for item in doc.items:
                    if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                        item_obj=frappe._dict({
                            "project_code":item.custom_project_code,
                            "project_type":item.custom_project_type,
                            "cost_type":item.custom_cost_type,
                        }) 
                        quantity_add=None
                        quantity_remove=None
                        amount_addition=None
                        amount_removed=None
                        if item.custom_cost_family_code :
                            item_obj["cost_family_code"]=item.custom_cost_family_code
                        if item.custom_cost_group_code :
                            item_obj["cost_group_code"]=item.custom_cost_group_code
                        if item.custom_working_type :
                            item_obj["working_type"]=item.custom_working_type
                        if item.custom_boq_no :
                            item_obj["boq_no"]=item.custom_boq_no                                                                                             
                        # if method == "on_trash":
                        #     remaining_qty=item.custom_original_qty
                        #     remaining_amount= item.custom_original_amount
                        # if method == "before_cancel":
                        #     remaining_qty=item.qty
                        #     remaining_amount= item.amount
                        # remaining_qty=item.qty
                        # remaining_amount= item.amount
                        
                        remaining_qty=item.custom_original_qty
                        remaining_amount= item.custom_original_amount
                        if remaining_qty>0:
                            item_obj["quantity"]=remaining_qty
                            quantity_remove="Yes"
                        item_obj["amount"]=remaining_amount
                        amount_removed="Yes"
                        if remaining_qty > 0 or remaining_amount > 0:
                            budget_calculations(item=item_obj,qty_add=quantity_add,qty_remove=quantity_remove,amount_add=amount_addition,amount_remove=amount_removed)
                # doc.custom_is_budget_resent=1
                # doc.flags.ignore_mandatory=True
                # doc.flags.ignore_links=True
                # doc.save(ignore_permissions=True)
                # frappe.db.commit()

@frappe.whitelist()
def check_on_trash_condition(doc):
    if doc.doctype == "Material Request":
        return {"function":"Success"}
    if doc.doctype == "Purchase Order" and doc.custom_order_type == "Service Request":
        return {"function":"Success"}
    if doc.doctype == "Purchase Receipt" and doc.custom_is_direct_purchase == 1:
        return {"function":"Success"}
    return {"function":"Failed"}

@frappe.whitelist()
def before_cancel_mr_po_pr(doc,method=None):
    # doc=frappe.get_doc("Material Request",docname)
    if doc.items:
        for item in doc.items:
            if item.custom_project_code and item.custom_project_type and item.custom_cost_type:
                item_obj=frappe._dict({
                    "project_code":item.custom_project_code,
                    "project_type":item.custom_project_type,
                    "cost_type":item.custom_cost_type,
                }) 
                quantity_add=None   
                quantity_remove=None
                amount_addition=None
                amount_removed=None
                if item.custom_cost_family_code :
                    item_obj["cost_family_code"]=item.custom_cost_family_code
                if item.custom_cost_group_code :
                    item_obj["cost_group_code"]=item.custom_cost_group_code
                if item.custom_working_type :
                    item_obj["working_type"]=item.custom_working_type
                if item.custom_boq_no :
                    item_obj["boq_no"]=item.custom_boq_no                                                                                             
                # if method == "on_trash":
                #     remaining_qty=item.custom_original_qty
                #     remaining_amount= item.custom_original_amount
                # if method == "before_cancel":
                #     remaining_qty=item.qty
                #     remaining_amount= item.amount
                remaining_qty=item.qty
                remaining_amount= item.amount
                
                if remaining_qty>0:
                    item_obj["quantity"]=remaining_qty
                    quantity_remove="Yes"
                item_obj["amount"]=remaining_amount
                amount_removed="Yes"
                if remaining_qty > 0 or remaining_amount > 0 :
                    budget_calculations(item=item_obj,qty_add=quantity_add,qty_remove=quantity_remove,amount_add=amount_addition,amount_remove=amount_removed)
        # doc.custom_is_budget_resent=1
        # doc.flags.ignore_mandatory=True
        # doc.flags.ignore_links=True
        # doc.save(ignore_permissions=True)
        # frappe.db.commit()
        

#-----------------------------------------------------------------------------------------------------------
@frappe.whitelist()
def parse_str_to_obj(item=None, qty_add=None, qty_remove=None, amount_add=None, amount_remove=None):
    item = json.loads(item)
    item = frappe._dict(item)
    frappe.log_error("item",[type(item),item])
    budget_calculations(item=item, qty_add=qty_add, qty_remove=qty_remove, amount_add=amount_add, amount_remove=amount_remove)

@frappe.whitelist()
def budget_calculations(item=None, qty_add=None, qty_remove=None, amount_add=None, amount_remove=None):
    # item=json.loads(item)
    job_code=frappe.db.get_value("Job Register",item.project_code,['job_code'])
    frappe.log_error("job_code",job_code)
    if not job_code:
        frappe.db.rollback()
        frappe.throw(f"<b>Job Register is Not Created for Project Code {item.project_code}.</b>")
    if item.project_type=='PROJECT ACE':
            project_ace_id=frappe.db.get_value('Project ACE',{'code':job_code},['name'])
            if not project_ace_id:
                frappe.db.rollback()
                frappe.throw(f"<b>Revise Budget Sale is Not Created for Project Code {job_code} for Project ACE.</b>")
            else:
                if not frappe.db.exists('Revise Budget Sales',{'project_code':project_ace_id}):
                    frappe.db.rollback()
                    frappe.throw(f"<b>Revise Budget Sale is Not Created for Project Code {job_code} for Project ACE.</b>")
                else:
                    project_ace_budget_calculations(item,project_ace_id,job_code,qty_add,qty_remove,amount_add,amount_remove)
            
    if item.project_type=='PLAN STARTUP':
        project_id=frappe.db.get_value("Project",{'custom_project_code':item.project_code},['name'])
        if not project_id:
            frappe.db.rollback()
            frappe.throw(f"<b>Project is Not Created Against Budget Allocation for Project Code {job_code} for Plan Startup.</b>")
        else:
            if not frappe.db.exists('Budget Allocation',{'custom_project_code':project_id}):
                frappe.db.rollback()
                frappe.throw(f"<b>Budget is Not Allocated for Project Code {job_code} for Plan Startup.</b>")
            else:
                plan_startup_budget_calculations(item,project_id,job_code,qty_add,qty_remove,amount_add,amount_remove)
        frappe.db.commit()          

def plan_startup_budget_calculations(item,project_id,job_code,qty_add=None,qty_remove=None,amount_add=None,amount_remove=None):
    budget_allocation_id=frappe.db.get_value('Budget Allocation',{'custom_project_code':project_id},['name'])
    budget_allocation_doc=frappe.get_doc('Budget Allocation',budget_allocation_id)
    if item.cost_type=="DC":
        if budget_allocation_doc.direct_cost_detail:
            for direct in budget_allocation_doc.direct_cost_detail:
                if direct.cost_family_name==item.cost_family_code:
                    #Quantity
                    if qty_add=="Yes":
                        direct.utilized_quantity=direct.utilized_quantity + item.quantity
                    elif qty_remove=="Yes":
                        direct.utilized_quantity=direct.utilized_quantity - item.quantity
                    #Amount
                    if amount_add=="Yes":
                        total_utilized_amount=direct.utilized_amount+item.amount
                        if total_utilized_amount > direct.sanctioned_amount:
                            frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Plan Startup Direct Cost against Cost Family {item.cost_family_code}.</b>")
                        direct.utilized_amount=total_utilized_amount
                        direct.balance_amount=direct.balance_amount-item.amount
                    elif amount_remove=="Yes":
                        direct.balance_amount=direct.balance_amount+item.amount
                        total_utilized_amount=direct.utilized_amount-item.amount
                        direct.utilized_amount=total_utilized_amount
                    break
                   
    if item.cost_type=="IDC":
        if budget_allocation_doc.indirect_cost_detail:
            for indirect in budget_allocation_doc.indirect_cost_detail:
                if indirect.cost_family_name==item.cost_family_code:
                    #Quantity
                    if qty_add=="Yes":
                        indirect.utilized_quantity=indirect.utilized_quantity + item.quantity
                    elif qty_remove=="Yes":
                        indirect.utilized_quantity=indirect.utilized_quantity - item.quantity
                    #Amount
                    if amount_add=="Yes":
                        total_utilized_amount=indirect.utilized_amount+item.amount
                        if total_utilized_amount > indirect.sanctioned_amount:
                            frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Plan Startup Indirect Cost against Cost Family {item.cost_family_code}.</b>")
                        indirect.utilized_amount=indirect.utilized_amount+item.amount
                        indirect.balance_amount=indirect.balance_amount-item.amount
                    elif amount_remove=="Yes":
                        # total_utilized_amount=indirect.utilized_amount-item.amount
                        indirect.balance_amount=indirect.balance_amount+item.amount
                        indirect.utilized_amount=indirect.utilized_amount-item.amount
                    break
    if qty_add=="Yes" or qty_remove=="Yes" or amount_remove=="Yes" or amount_add=="Yes":
        budget_allocation_doc.flags.ignore_mandatory=True
        budget_allocation_doc.flags.ignore_links=True
        budget_allocation_doc.save(ignore_permissions=True)
        frappe.db.commit()
    

def project_ace_budget_calculations(item,project_ace_id,job_code,qty_add=None,qty_remove=None,amount_add=None,amount_remove=None):
    revise_budget_sales_id=frappe.db.get_value('Revise Budget Sales',{'project_code':project_ace_id},['name'])
    revise_budget_sales_doc=frappe.get_doc('Revise Budget Sales',revise_budget_sales_id)
    if item.cost_type=="DC":
        if revise_budget_sales_doc.revise_budget_detail:
            for direct in revise_budget_sales_doc.revise_budget_detail:
                if direct.cost_group_code==item.cost_group_code and direct.boq_no == item.boq_no and direct.working_type == item.working_type:
                    #Quantity
                    if qty_add=="Yes":
                        direct.utilized_quantity = direct.utilized_quantity + item.quantity
                    elif qty_remove=="Yes":
                        direct.utilized_quantity =direct.utilized_quantity - item.quantity
                    #Amount
                    if amount_add=="Yes":
                        total_utilized_amount=direct.utilized_amount+item.amount
                        # actual_amount=direct.total+direct.ace_amount
                        if direct.total<=0:
                            if total_utilized_amount > direct.ace_amount:
                                frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Project ACE Direct Cost against Cost Group Code {item.cost_group_code}.</b>")
                        else:
                            if total_utilized_amount > direct.total:
                                frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Project ACE Direct Cost against Cost Group Code {item.cost_group_code}.</b>")
                        direct.utilized_amount=total_utilized_amount
                        direct.balance_amount=direct.balance_amount-item.amount
                    elif amount_remove=="Yes":
                        total_utilized_amount=direct.utilized_amount-item.amount
                        direct.balance_amount=direct.balance_amount+item.amount
                        actual_amount=direct.total+direct.ace_amount
                        direct.utilized_amount=total_utilized_amount
                    break
                    
    if item.cost_type=="IDC":
        if revise_budget_sales_doc.indirect_cost:
            for indirect in revise_budget_sales_doc.indirect_cost:
                if indirect.cost_group==item.cost_group_code and indirect.cost_family_code == item.cost_family_code:
                    #Quantity
                    if qty_add=="Yes":
                        indirect.utilized_quantity =indirect.utilized_quantity + item.quantity
                    elif qty_remove=="Yes":
                        indirect.utilized_quantity=indirect.utilized_quantity - item.quantity
                    #Amount
                    if amount_add=="Yes":
                        total_utilized_amount=indirect.utilized_amount+item.amount
                        if indirect.revise_amount<=0:
                            if total_utilized_amount > indirect.budget:
                                frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Project ACE Indirect Cost against Cost Group Code {item.cost_group_code}.</b>")
                        else:
                            if total_utilized_amount > indirect.revise_amount:
                                frappe.throw(f"<b>Budget is Exceeding for Project Code {job_code} in Project ACE Indirect Cost against Cost Group Code {item.cost_group_code}.</b>")
                        indirect.utilized_amount=total_utilized_amount
                        indirect.balance_amount=indirect.balance_amount-item.amount
                    if amount_remove=="Yes":
                        total_utilized_amount=indirect.utilized_amount-item.amount
                        indirect.balance_amount=indirect.balance_amount+item.amount
                        indirect.utilized_amount=total_utilized_amount
                    break
    if qty_add=="Yes" or qty_remove=="Yes" or amount_remove=="Yes" or amount_add=="Yes":
        revise_budget_sales_doc.flags.ignore_mandatory=True
        revise_budget_sales_doc.flags.ignore_links=True
        revise_budget_sales_doc.save(ignore_permissions=True)
        frappe.db.commit()

#---------------------------------------PURCHASE ORDER-----------------------------------------------------

@frappe.whitelist()
def get_supplier_shipping_details(shipping_address):
    address_doc = frappe.get_doc("Address",shipping_address)
    address_details = f"""
        {address_doc.address_line1}<br>
        {address_doc.address_line2}<br>
        {address_doc.city}<br><br>
        {address_doc.gst_state},State Code {address_doc.gst_state_number}<br>
    """
    address_details  += f"PIN Code:{address_doc.pincode}<br>" if address_doc.pincode else "PIN Code:<br>"
    address_details  += f"{address_doc.country}<br><br>" if address_doc.country else "<br>"
    address_details  += f"GSTIN: {address_doc.gstin}" if address_doc.gstin else "GSTIN:"
    gstin = address_doc.gstin if address_doc.gstin else ""
    gst_category = address_doc.gst_category if address_doc.gst_category else ""
    return {"address_details":address_details,"gstin":gstin,"gst_category":gst_category}

@frappe.whitelist()
def get_service_work_details(project_code,request_type):
    job_mis_id=frappe.db.get_value('Job MIS',{'job_request_no':project_code},['name'])
    job_mis_doc=frappe.get_doc('Job MIS',job_mis_id)
    if job_mis_doc:
        return {'function':'Success','value':job_mis_doc}
    
@frappe.whitelist()
def before_submit_cancel_po(doc,method=None):
    frappe.log_error("method",method)
    if doc.items:
        for purchase in doc.items:
            if purchase.material_request:
                material_request_doc=frappe.get_doc("Material Request",purchase.material_request)
                if material_request_doc.items:
                    for material in material_request_doc.items:
                        if material.item_code== purchase.item_code and material.custom_cost_family_code== purchase.custom_cost_family_code:
                            if method=="on_submit":
                                amount=material.custom_utilized_amount+purchase.amount
                                if amount > material.custom_modified_amount:
                                    exceed_amount=amount-material.custom_modified_amount
                                    frappe.db.rollback()
                                    frappe.throw(f"Budget Amount is <b>Exceed</b> Against Material Request <b>{purchase.material_request}</b>.Actual Budget Amount is <b>{material.custom_modified_amount}</b>.But amount <b>{exceed_amount} more than</b> the Actual Budget Amount")
                                material.custom_utilized_amount=amount
                                material.custom_utilized_qty=material.custom_utilized_qty+purchase.qty
                            if method=="before_cancel":
                                material.custom_utilized_amount=material.custom_utilized_amount-purchase.amount
                                material.custom_utilized_qty=material.custom_utilized_qty-purchase.qty
                            material_request_doc.save(ignore_permissions=True)
        frappe.db.commit()

#----------------------------------PURCHASE RECEIPT----------------------------------------------------------------------------


#-----------------------------------------------------------------------------------------------------
frappe.whitelist()
def update_address_links(doc, method=None):
    if doc.custom_doctype == "Job Profile":
        if doc.links:
            for row in doc.links:
                if row.link_doctype == doc.custom_doctype and row.link_name == doc.custom_docname:
                    return
        # if doc.__islocal:
        #     return
        doc.append("links",{
            "link_doctype":doc.custom_doctype,
            "link_name":doc.custom_docname,
        })




# @frappe.whitelist()
# def create_userpermission():
#      var roles = ["Approval Manager", "Approval Manager II", "Approval Manager III"];
# console.log("User Roles:", frappe.user_roles);
#  var hasRole = roles.some(role => frappe.user_roles.includes(role));
#  console.log("Has Role:", hasRole);

#  if (hasRole) {

@frappe.whitelist()
def createUserPermission(doc,method=None):
    # roleList = frappe.db.get_list('Has Role',
    #                               filters={
    #                                   "parent":doc.name,
    #                                   "parenttype":"User"
    #                               },
    #                               pluck='role')
    
    approverRoleList = frappe.db.get_all('Has Role',
                                        filters={
                                            'parent':'Approver',
                                            'parenttype':'Role Profile'
                                            },
                                            pluck='role')
    createPermission = 0
    for approverRole in approverRoleList:
        if frappe.db.exists('Has Role',{'parent':doc.name,'parenttype':'User','role':approverRole}):
        # if approverRole in roleList:
            createPermission = 1
            break

    if createPermission:
        workflowStateList = ['Waiting For Approval','Approved','Approved II','Authorized']
        for each in workflowStateList:
            if not frappe.db.exists('User Permission',{'user':doc.name,'allow':'Workflow State','for_value':each}):
                permDoc = frappe.get_doc(
                                    {
                                        'doctype':'User Permission',
                                        'user':doc.name,
                                        'allow':'Workflow State',
                                        'for_value': each,
                                        'apply_to_all_doctypes': 1
                                    })
                permDoc.insert()
    else:
        workflowStateList = ['Waiting For Approval','Approved','Approved II','Authorized']
        for each in workflowStateList:
            if frappe.db.exists('User Permission',{'user':doc.name,'allow':'Workflow State','for_value':each}):
                docName = frappe.db.get_value('User Permission',{'user':doc.name,'allow':'Workflow State','for_value':each},'name')
                frappe.delete_doc('User Permission', docName)


# if user != doc.owner:
#     return ""
# else:
#     return None


@frappe.whitelist()
def set_sanction_amount(project=None, sanction=None):
    
    frappe.log_error("Project", project)
    frappe.log_error("amount",sanction)
    
    project_doc = frappe.get_doc('Project', project)
    child = project_doc.append("custom_plan_startup_detail", {})
    child.sanctioned_amount=1
    child.balance_amount = sanction
    child.save()
    frappe.db.commit()
    frappe.log_error("amount",child)
    return child




@frappe.whitelist()
def value_filter_project():
    value = frappe.db.get_all('Project', pluck='custom_project_code')
    resList = []
    for each in value:
        if each:
            resList.append(each)
    return resList

# @frappe.whitelist()
# def task_valuefilter():
#     value = frappe.db.get_all('Task', pluck='custom_project_code')
#     resList = []
#     for each in value:
#         if each:
#             resList.append(each)
#     return resList



@frappe.whitelist(allow_guest=True)
def get_BudgetName(docname):
    doc = frappe.get_last_doc('Budget Allocation', filters={
        'project_name': docname
    },)

    return doc




@frappe.whitelist(allow_guest=True)
def create_budgetAllocation(source_name):
    doclist = get_mapped_doc(
        "Project",
        source_name, 
        
        {
            "Project": {
                "doctype": "Budget Allocation"
                
            
            },
            "Plan Startup Details": {
                "doctype": "Plan Startup Details"
            },
        
        }
    )
    return doclist





@frappe.whitelist(allow_guest=True)
def Create_ProjectRegister(docname=None, creator=None, jobcode=None,date=None):
    try:
        exists_job = frappe.db.exists({"doctype": "Project Management Register", "project_startup_request_no": docname})
        frappe.log_error(exists_job)
        
        if not exists_job:
            plan_register = frappe.new_doc('Project Management Register')
            plan_register.project_startup_request_no = docname
            plan_register.type = "Plan Startup"
            plan_register.creator_name= creator
            plan_register.job_code = jobcode
            plan_register.request_date = date 
            plan_register.insert()
            frappe.db.commit()
        else:
            update_plan = frappe.get_doc('Project Management Register', {'name': docname})
            update_plan.project_startup_request_no = docname
            update_plan.type = "Plan Startup"
            update_plan.creator_name= creator
            update_plan.job_code = jobcode
            update_plan.request_date = date 
            update_plan.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating project Register: {}".format(str(e)))
        frappe.throw("An error occurred while creating Project Management Register.")






@frappe.whitelist(allow_guest=True)
def set_State(docname):
    frappe.log_error(docname)
    project_registers = frappe.get_doc("Project Management Register",docname)
    if project_registers:
        project_registers.status="Request For Approval"
        project_registers.save()
        frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_Approved(docname):
    
    project_registers = frappe.get_doc("Project Management Register",docname)
    if project_registers:
        project_registers.status="Authorized"
        project_registers.save()
        frappe.db.commit()
        
@frappe.whitelist(allow_guest=True)
def set_Rejected(docname):

    project_registers = frappe.get_doc("Project Management Register",docname)
    if project_registers:
        project_registers.status="Rejected"
        project_registers.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_Resent(docname):

    project_registers = frappe.get_doc("Project Management Register",docname)
    if project_registers:
        project_registers.status="Resend"
        project_registers.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def Create_ProjectRegisterBoq(creator=None, jobcode=None, project=None):
    try:
        exists_job = frappe.db.exists({"doctype": "BOQ Register", "request_no": project})
        frappe.log_error(exists_job)
        
        if not exists_job:
            boq = frappe.new_doc('BOQ Register')
            boq.request_no = project
            boq.type = "BOQ"
            boq.creator_name= creator
            boq.job_code = jobcode
            boq.insert()
            frappe.db.commit()
        else:
            update_boq = frappe.get_doc('BOQ Register', {'name': project})
            update_boq.request_no = project
            update_boq.type = "BOQ"
            update_boq.creator_name= creator
            update_boq.job_code = jobcode
            update_boq.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating project Register: {}".format(str(e)))
        frappe.throw("An error occurred while creating BOQ Register.")






@frappe.whitelist(allow_guest=True)
def set_StateBoq(project):

    project_registers = frappe.get_doc("BOQ Register",project)
    if project_registers:
        project_registers.status="Request For Approval"
        project_registers.save()
        frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_ApprovedBoq(project):
    
    project_registers = frappe.get_doc("BOQ Register",project)
    if project_registers:
        project_registers.status="Authorized"
        project_registers.save()
        frappe.db.commit()
        
@frappe.whitelist(allow_guest=True)
def set_RejectedBoq(project):

    project_registers = frappe.get_doc("BOQ Register",project)
    if project_registers:
        project_registers.status="Rejected"
        project_registers.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_ResentBoq(project):

    project_registers = frappe.get_doc("BOQ Register",project)
    if project_registers:
        project_registers.status="Resend"
        project_registers.save()
        frappe.db.commit()

#-----------------------------PURCHASE INVOICE--------------------------------------------------------


# @frappe.whitelist(allow_guest=True)
# def payment_abstract_invoice(invoice):
#     sql_query = """
#         SELECT
#             SUM(PA.total_value_upto_this_bill) AS total
#         FROM
#             `tabPayment Abstract` AS PA
#         INNER JOIN
#             `tabPurchase Invoice` AS PI
#         ON
#             PI.name = PA.parent
#         WHERE
#             PI.custom_work_order_list_invoice = %(invoice)s
#         GROUP BY
#             PA.idx
#         ORDER BY
#            PA.idx    
#     """
#     results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
#     frappe.log_error("res1", results)
#     return results

@frappe.whitelist(allow_guest=True)
def previous_payment_invoice(invoice):
    sql_query = """
        SELECT
            PA.total_value_upto_this_bill AS total
        FROM
            `tabPurchase Invoice Payment Abstract` AS PA
        INNER JOIN
            `tabPurchase Invoice` AS PI
        ON
            PI.name = PA.parent
        WHERE
            PI.custom_work_order_list_invoice = %(invoice)s
        GROUP BY
            PA.idx
        ORDER BY
            PA.idx,
            PI.creation ASC; 
    """
    results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
    frappe.log_error("res2", results)
    return results



# @frappe.whitelist(allow_guest=True)
# def get_workorder_data(invoice):
#     sql_query = """
#         SELECT
#             SOD.work_order_no,  
#             SOD.rfq_no,
#             SOD.description,
#             SOD.uom,
#             SOD.sac_code,
#             SOD.quantity,
#             SOD.basic_rate,
#             SOD.basic_amount,
#             SOD.gst,
#             SOD.gst_amount,
#             SOD.total_value
#         FROM 
#             `tabService Order Detail` AS SOD
#         INNER JOIN
#             `tabPurchase Order` AS PO
#         ON 
#             PO.name = SOD.parent 
#         WHERE 
#             PO.name = %(invoice)s
#         ORDER BY
#             SOD.idx
#     """
#     results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
#     frappe.log_error("res", results)
#     return results

@frappe.whitelist(allow_guest=True)
def get_previous_billqty(invoice):
    sql_query = """
        SELECT
            SUM(PII.qty) AS total_quantity,
            SUM(PII.amount) AS total_basic_amount,
            PI.name
        FROM
            `tabPurchase Invoice Item` AS PII
        INNER JOIN
            `tabPurchase Invoice` AS PI
        ON
            PI.name = PII.parent
        WHERE
            PI.custom_work_order_list_invoice = %(invoice)s
        ORDER BY
            PI.creation DESC
        LIMIT 1;
    """
    results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
    # frappe.log_error(results, "SQL Query Results")  
    return results


# @frappe.whitelist(allow_guest=True)
# def get_previous_billno(invoice):
#     sql_query = """
#         SELECT
#         PI.name,
#         PI.custom_work_order_list_invoice,
#         BA.basic_amount
#         FROM
#             `tabInvoice Bill Abstract` AS BA
#         INNER JOIN
#             `tabPurchase Invoice` AS PI
#         ON
#             PI.name = BA.parent
#         WHERE
#             PI.custom_work_order_list_invoice = %(invoice)s
#     """
#     results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
#     frappe.log_error("res", results)
#     return results




@frappe.whitelist(allow_guest=True)
def create_billregister(docname=None, creator=None):
    try:
        exists_job = frappe.db.exists({"doctype": "Bill Creation Register", "docname": docname})
        frappe.log_error(exists_job)
        
        if not exists_job:
            bill_register = frappe.new_doc('Bill Creation Register')
            bill_register.docname = docname
            bill_register.type = "Bill Creation"
            bill_register.creator_name= creator
            bill_register.insert()
            frappe.db.commit()
        else:
            update_bill = frappe.get_doc('Bill Creation Register', {'docname': docname})
            update_bill.docname = docname
            update_bill.type = "Bill Creation"
            update_bill.creator_name= creator
            update_bill.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating Bill Register: {}".format(str(e)))
        frappe.throw("An error occurred while creating Bill Register.")


@frappe.whitelist(allow_guest=True)
def set_Statebill(docname):
    frappe.log_error(docname)
    bill_register = frappe.get_doc("Bill Creation Register",docname)
    if bill_register:
        bill_register.status="Request For Approval"
        bill_register.save()
        frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_Approvedbill(docname):
    
    bill_register = frappe.get_doc("Bill Creation Register",docname)
    if bill_register:
        bill_register.status="Authorized"
        bill_register.save()
        frappe.db.commit()
        
@frappe.whitelist(allow_guest=True)
def set_Rejectedbill(docname):

    bill_register = frappe.get_doc("Bill Creation Register",docname)
    if bill_register:
        bill_register.status="Rejected"
        bill_register.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_Resentbill(docname):

    bill_register = frappe.get_doc("Bill Creation Register",docname)
    if bill_register:
        bill_register.status="Resend"
        bill_register.save()
        frappe.db.commit()


@frappe.whitelist()
def get_measurement_details(doc):
    purchase_invoice = json.loads(doc)
    purchase_invoice_doc = frappe.get_doc("Purchase Invoice", purchase_invoice['name'])
    if not purchase_invoice_doc or not purchase_invoice_doc.items:
        return []

    measurement_list = []
    seen = set()

    for purchase in purchase_invoice_doc.items:
        if not purchase.custom_project_code:
            continue

        # Helper to add unique measurement
        def add_measurement(obj):
            key = tuple(sorted(obj.items()))
            if key not in seen:
                measurement_list.append(obj)
                seen.add(key)

        if purchase.custom_project_type == "PROJECT ACE":
            project_setup = frappe.db.get_value("Project Setup", {"project_code": purchase.custom_project_code}, 'name')
            if not project_setup:
                continue
            project_setup_doc = frappe.get_doc("Project Setup", project_setup)
            if purchase.custom_cost_type == "DC":
                for project in project_setup_doc.project_details:
                    if project.boq_no == purchase.custom_boq_no and project.budgeting_to == purchase.custom_working_type:
                        obj = {
                            "boq_no": project.boq_no,
                            "boq_short_name": project.boq_name,
                            "cost_family_code": project.cost_family_codename,
                            "cost_package_code": project.cost_package_codes,
                            "cost_group_code": project.cost_group_codes,
                            "descriptions": project.short_specification,
                            "uom": project.unit,
                            "quantity": project.quantity
                        }
                        add_measurement(obj)
            elif purchase.custom_cost_type == "IDC":
                for project in project_setup_doc.indirect_cost_detail:
                    obj = {
                        "cost_family_code": project.cost_family_code,
                        "cost_package_code": project.cost_package,
                        "cost_group_code": project.cost_group,
                        "uom": project.unit
                    }
                    add_measurement(obj)

        elif purchase.custom_project_type == "PLAN STARTUP":
            budget_allocation = frappe.db.get_value("Budget Allocation", {"custom_project_code": purchase.custom_project_code}, 'name')
            if not budget_allocation:
                continue
            budget_allocation_doc = frappe.get_doc("Budget Allocation", budget_allocation)
            if purchase.custom_cost_type == "DC":
                for project in budget_allocation_doc.direct_cost_detail:
                    obj = {"cost_family_code": project.cost_family_name}
                    add_measurement(obj)
            elif purchase.custom_cost_type == "IDC":
                for project in budget_allocation_doc.indirect_cost_detail:
                    obj = {"cost_family_code": project.cost_family_name}
                    add_measurement(obj)

    if measurement_list:
        purchase_invoice_doc.set("custom_purchase_invoice_measurement_entry", [])
        for item in measurement_list:
            new_row = purchase_invoice_doc.append("custom_purchase_invoice_measurement_entry", {})
            for key, value in item.items():
                setattr(new_row, key, value)
        purchase_invoice_doc.save(ignore_permissions=True)
     
"""
@frappe.whitelist()
def get_measurement_details_test(doc):
    purchase_invoice=json.loads(doc)
    purchase_invoice_doc=frappe.get_doc("Purchase Invoice",purchase_invoice['name'])
    if purchase_invoice_doc:
        if purchase_invoice_doc.items:
            measurement_list=[]
            for purchase in purchase_invoice_doc.items:
                if purchase.custom_project_code:
                    if purchase.custom_project_type=="PROJECT ACE":
                        project_setup=frappe.db.get_value("Project Setup",{"project_code":purchase.custom_project_code},['name'])
                        if project_setup:
                            project_setup_doc=frappe.get_doc("Project Setup",project_setup)
                            if project_setup_doc:
                                if purchase.custom_cost_type=="DC" :
                                    for project in project_setup_doc.project_details:
                                        if project.boq_no== purchase.custom_boq_no and project.budgeting_to== purchase.custom_working_type:
                                            if measurement_list:
                                                measurement_count=0
                                                for item in measurement_list:
                                                    if item["cost_family_code"]==project.cost_family_codename and item["cost_package_code"]==project.cost_package_codes and item["cost_group_code"]==project.cost_group_codes:
                                                        measurement_count+=1
                                                        break
                                                if measurement_count==0:
                                                    measurement_obj={}
                                                    measurement_obj["boq_no"]=project.boq_no
                                                    measurement_obj["boq_short_name"]=project.boq_name
                                                    measurement_obj["cost_family_code"]=project.cost_family_codename
                                                    measurement_obj["cost_package_code"]=project.cost_package_codes
                                                    measurement_obj["cost_group_code"]=project.cost_group_codes
                                                    measurement_obj["descriptions"]=project.short_specification
                                                    measurement_obj["uom"]=project.unit
                                                    measurement_obj["quantity"]=project.quantity
                                                    measurement_list.append(measurement_obj)
                                            else:
                                                measurement_obj={}
                                                measurement_obj["boq_no"]=project.boq_no
                                                measurement_obj["boq_short_name"]=project.boq_name
                                                measurement_obj["cost_family_code"]=project.cost_family_codename
                                                measurement_obj["cost_package_code"]=project.cost_package_codes
                                                measurement_obj["cost_group_code"]=project.cost_group_codes
                                                measurement_obj["descriptions"]=project.short_specification
                                                measurement_obj["uom"]=project.unit
                                                measurement_obj["quantity"]=project.quantity
                                                measurement_list.append(measurement_obj)
                                if purchase.custom_cost_type=="IDC" :
                                    for project in project_setup_doc.indirect_cost_detail:
                                        if measurement_list:
                                            measurement_count=0
                                            for item in measurement_list:
                                                if item["cost_family_code"]==project.cost_family_code and item["cost_package_code"]==project.cost_package and item["cost_group_code"]==project.cost_group:
                                                    measurement_count+=1
                                                    break
                                            if measurement_count==0:
                                                measurement_obj={}
                                                measurement_obj["cost_family_code"]=project.cost_family_code
                                                measurement_obj["cost_package_code"]=project.cost_package
                                                measurement_obj["cost_group_code"]=project.cost_group
                                                measurement_obj["uom"]=project.unit
                                                measurement_list.append(measurement_obj)
                                        else:
                                            measurement_obj={}
                                            measurement_obj["cost_family_code"]=project.cost_family_code
                                            measurement_obj["cost_package_code"]=project.cost_package
                                            measurement_obj["cost_group_code"]=project.cost_group
                                            measurement_obj["uom"]=project.unit
                                            measurement_list.append(measurement_obj)
                    
                    if purchase.custom_project_type=="PLAN STARTUP":
                        budget_allocation=frappe.db.get_value("Budget Allocation",{"custom_project_code":purchase.custom_project_code},['name'])
                        if budget_allocation:
                            budget_allocation_doc=frappe.get_doc("Budget Allocation",budget_allocation)
                            if budget_allocation_doc:
                                if purchase.custom_cost_type=="DC" :
                                    for project in budget_allocation_doc.direct_cost_detail:
                                        if measurement_list:
                                            measurement_count=0
                                            for item in measurement_list:
                                                if item["cost_family_code"]==project.cost_family_name:
                                                    measurement_count+=1
                                                    break
                                            if measurement_count==0:
                                                measurement_obj={}
                                                measurement_obj["cost_family_code"]=project.cost_family_name
                                                measurement_list.append(measurement_obj)
                                        else:
                                            measurement_obj={}
                                            measurement_obj["cost_family_code"]=project.cost_family_name
                                            measurement_list.append(measurement_obj)
                                if purchase.custom_cost_type=="IDC" :
                                    for project in budget_allocation_doc.indirect_cost_detail:
                                        if measurement_list:
                                            measurement_count=0
                                            for item in measurement_list:
                                                if item["cost_family_code"]==project.cost_family_name:
                                                    measurement_count+=1
                                                    break
                                            if measurement_count==0:
                                                measurement_obj={}
                                                measurement_obj["cost_family_code"]=project.cost_family_name
                                                measurement_list.append(measurement_obj)
                                        else:
                                            measurement_obj={}
                                            measurement_obj["cost_family_code"]=project.cost_family_name
                                            measurement_list.append(measurement_obj)
            if measurement_list:
                purchase_invoice_doc.custom_purchase_invoice_measurement_entry=[]
                for item in measurement_list:
                    new_row=purchase_invoice_doc.append("custom_purchase_invoice_measurement_entry",{})
                    if 'boq_no' in  item.keys():
                        new_row.boq_no=item['boq_no']
                    if 'boq_short_name'in item.keys():
                        new_row.boq_short_name=item['boq_short_name']
                    if 'cost_family_code' in item.keys():
                        new_row.cost_family_code=item['cost_family_code']
                    if 'cost_group_code' in item.keys():
                        new_row.cost_group_code=item['cost_group_code']
                    if 'cost_package_code' in item.keys():
                        new_row.cost_package_code=item['cost_package_code']
                    if 'descriptions' in item.keys():
                        new_row.descriptions=item['descriptions']
                    if 'quantity' in item.keys():
                        new_row.quantity=item['quantity']
                    if 'uom' in item.keys():
                        new_row.uom=item['uom']
                    if 'descriptions' in item.keys():
                        new_row.descriptions=item['descriptions']
            purchase_invoice_doc.save(ignore_permissions=True)
            frappe.db.commit()
            return measurement_list
"""
        
@frappe.whitelist()
def create_sales_order(doc,customer):
    purchase_invoice=json.loads(doc)
    sales_order=frappe.get_doc({"doctype":"Sales Order"})
    sales_order.company=frappe.defaults.get_user_default("Company")
    sales_order.transaction_date=frappe.utils.today()
    sales_order.order_type='Sales'
    sales_order.customer=customer
    sales_order.custom_project_order_type=purchase_invoice['custom_order_type']
    sales_order.custom_ref_doctype='Purchase Invoice'
    sales_order.custom_ref_id=purchase_invoice['name']
    sales_order.custom_project_code=purchase_invoice['custom_project_code']
    sales_order.custom_project_name=purchase_invoice['custom_project_name']
    #Payment Abstract
    if "custom_purchase_invoice_payment_abstract" in purchase_invoice.keys():
        if len(purchase_invoice['custom_purchase_invoice_payment_abstract'])>0:
            for item in purchase_invoice['custom_purchase_invoice_payment_abstract']:
                new_row=sales_order.append("custom_purchase_invoice_payment_abstract",{})
                if "current_bill" in item.keys():
                    new_row.current_bill=item['current_bill']
                if "description" in item.keys():
                    new_row.description=item['description']
                if "percentage" in item.keys():
                    new_row.percentage=item['percentage']
                if "previous_bill" in item.keys():
                    new_row.previous_bill=item['previous_bill']
                if "remarks" in item.keys():
                    new_row.remarks=item['remarks']
                if "sino" in item.keys():
                    new_row.sino=item['sino']
                if "total_value_upto_this_bill" in item.keys():
                    new_row.total_value_upto_this_bill=item['total_value_upto_this_bill']
    #Bill Creation Details
    if "custom_bill_creation_details" in purchase_invoice.keys():
        if len(purchase_invoice['custom_bill_creation_details'])>0:
            for item in purchase_invoice['custom_bill_creation_details']:
                new_row=sales_order.append("custom_bill_creation_details",{})
                if "bill_amount" in item.keys():
                    new_row.bill_amount=item['bill_amount']
                if "bill_no" in item.keys():
                    new_row.bill_no=item['bill_no']
                if "bill_period_from" in item.keys():
                    new_row.bill_period_from=item['bill_period_from']
                if "bill_period_to" in item.keys():
                    new_row.bill_period_to=item['bill_period_to']
                if "vendor_invoice_amount" in item.keys():
                    new_row.vendor_invoice_amount=item['vendor_invoice_amount']
                if "vendor_invoice_no" in item.keys():
                    new_row.vendor_invoice_no=item['vendor_invoice_no']
                if "work_order_no" in item.keys():
                    new_row.work_order_no=item['work_order_no']

    #Measurement Entry
    if "custom_purchase_invoice_measurement_entry" in purchase_invoice.keys():
        if len(purchase_invoice['custom_purchase_invoice_measurement_entry'])>0:
            for item in purchase_invoice['custom_purchase_invoice_measurement_entry']:
                new_row=sales_order.append("custom_purchase_invoice_measurement_entry",{})
                if "boq_no" in item.keys():
                    new_row.boq_no=item['boq_no']
                if "boq_short_name" in item.keys():
                    new_row.boq_short_name=item['boq_short_name']
                if "cost_family_code" in item.keys():
                    new_row.cost_family_code=item['cost_family_code']
                if "cost_group_code" in item.keys():
                    new_row.cost_group_code=item['cost_group_code']
                if "cost_package_code" in item.keys():
                    new_row.cost_package_code=item['cost_package_code']
                if "nos" in item.keys():
                    new_row.nos=item['nos']
                if "quantity" in item.keys():
                    new_row.quantity=item['quantity']
                if "uom" in item.keys():
                    new_row.uom=item['uom']
                if "total_qty" in item.keys():
                    new_row.total_qty=item['total_qty']
                if "descriptions" in item.keys():
                    new_row.descriptions=item['descriptions']
                if "length" in item.keys():
                    new_row.length=item['length']
                if "breath" in item.keys():
                    new_row.breath=item['breath']
                if "depth" in item.keys():
                    new_row.depth=item['depth']
    for item in purchase_invoice["items"]:
        new_row=sales_order.append("items",{})
        new_row.item_code=item["item_code"]
        new_row.qty=item["qty"]
        new_row.custom_project_type=item["custom_project_type"]
        new_row.custom_reference_doctype="Request Creation"
        new_row.custom_reference_id=item['custom_reference_id']
        if "custom_request_type" in item.keys():
            new_row.custom_request_type=item["custom_request_type"]
        if "custom_boq_no"in item.keys():
            new_row.custom_boq_no=item["custom_boq_no"]
        if "custom_working_type" in item.keys():
            new_row.custom_working_type=item["custom_working_type"]
        if "custom_cost_group_code" in item.keys():
            new_row.custom_cost_group_code=item["custom_cost_group_code"]
        new_row.delivery_date=frappe.utils.today()
        new_row.custom_cost_family_code=item["custom_cost_family_code"]
        new_row.custom_project_code=item["custom_project_code"]
        new_row.custom_cost_type=item["custom_cost_type"]
    if 'custom_reference_items' in purchase_invoice.keys():
        for reference in purchase_invoice["custom_reference_items"]:
            new_row=sales_order.append("custom_reference_items",{})
            new_row.item_code=item["item_code"]
            new_row.item_name=item["item_name"]
            new_row.qty=item["qty"]

    sales_order.insert(
        ignore_permissions=True, # ignore write permissions during insert
        ignore_links=True, # ignore Link validation in the document
        ignore_if_duplicate=True, # dont insert if DuplicateEntryError is thrown
        ignore_mandatory=True 
    )
    frappe.db.commit()
    return {"function":"Success","value":f"<b>Material Request is Created</b>","so_id":sales_order.name,'doctype':'Sales Order'}

#-----------------------------------------------------------------------------------------------------

# /// material Request ////

@frappe.whitelist(allow_guest=True)
def create_porequest_register(docname=None, creator=None):
    try:
        exists_job = frappe.db.exists({"doctype": "PO Request Register", "docname": docname})
        
        
        if not exists_job:
            po_request = frappe.new_doc('PO Request Register')
            po_request.docname = docname
            po_request.type = "Bill Creation"
            po_request.creator_name= creator
            po_request.insert()
            frappe.db.commit()
        else:
            update_po = frappe.get_doc('PO Request Register', {'docname': docname})
            update_po.docname = docname
            update_po.type = "Bill Creation"
            update_po.creator_name= creator
            update_po.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating PO Request Register: {}".format(str(e)))
        frappe.throw("An error occurred while creating PO Request Register.")


# @frappe.whitelist(allow_guest=True)
# def set_state_porequest(docname):

#     po_request = frappe.get_doc("PO Request Register",docname)
#     if po_request:
#         po_request.status="Request For Approval"
#         po_request.save()
#         frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_approved_porequest(docname):
    frappe.log_error("po",docname)
    po_request = frappe.get_doc("PO Request Register", docname)
    if po_request:
        po_request.status = "Authorized"
        po_request.save()
        frappe.db.commit()

        
@frappe.whitelist(allow_guest=True)
def set_rejected_porequest(docname):

    po_request = frappe.get_doc("PO Request Register",docname)
    if po_request:
        po_request.status="Rejected"
        po_request.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_resent_porequest(docname):

    po_request = frappe.get_doc("PO Request Register",docname)
    if po_request:
        po_request.status="Resend"
        po_request.save()
        frappe.db.commit()






# ////Purchase Order///



@frappe.whitelist(allow_guest=True)
def create_order_register(docname=None, creator=None):
    try:
        exists_job = frappe.db.exists({"doctype": "PO Order Register", "docname": docname})
        frappe.log_error(exists_job)
        
        if not exists_job:
            bill_register = frappe.new_doc('PO Order Register')
            bill_register.docname = docname
            bill_register.type = "Bill Creation"
            bill_register.creator_name= creator
            bill_register.insert()
            frappe.db.commit()
        else:
            update_bill = frappe.get_doc('PO Order Register', {'docname': docname})
            update_bill.docname = docname
            update_bill.type = "Bill Creation"
            update_bill.creator_name= creator
            update_bill.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating Bill Register: {}".format(str(e)))
        frappe.throw("An error occurred while creating Bill Register.")


# @frappe.whitelist(allow_guest=True)
# def set_state_order(docname):
#     frappe.log_error(docname)
#     bill_register = frappe.get_doc("PO Order Register",docname)
#     if bill_register:
#         bill_register.status="Request For Approval"
#         bill_register.save()
#         frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_approved_order(docname):
    
    bill_register = frappe.get_doc("PO Order Register",docname)
    if bill_register:
        bill_register.status="Authorized"
        bill_register.save()
        frappe.db.commit()
        
@frappe.whitelist(allow_guest=True)
def set_rejected_order(docname):

    bill_register = frappe.get_doc("PO Order Register",docname)
    if bill_register:
        bill_register.status="Rejected"
        bill_register.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_resent_order(docname):

    bill_register = frappe.get_doc("PO Order Register",docname)
    if bill_register:
        bill_register.status="Resend"
        bill_register.save()
        frappe.db.commit()































@frappe.whitelist()
def purchase_order_validations(rate=None,code=None):
    material_doc=frappe.get_doc("Material Code Creation",code)
    first_value=material_doc.from_price
    last_price=material_doc.last_price
    condition_value=0
    if float(first_value)<= float(rate) and float(last_price)>= float(rate):
        frappe.log_error(rate)
        condition_value+=1
        frappe.log_error(condition_value)
    if condition_value == 0:
        frappe.throw(
                    ("Rate {0} should be in between of {1} {2}.").format(
                        rate,first_value,last_price
                    )
                )
    return first_value




# //material Request direct//
# @frappe.whitelist()
# def total_amount_direct(job_code=None):
#     try:
#         exists_job = frappe.db.exists({"doctype": "S8 Schedule Direct Cost", "job": job_code})
#         frappe.log_error(exists_job)

    
#         achieved_data = frappe.db.sql("""
#             SELECT 
#                 SUM(MRI.qty * MRI.rate) AS Achieved,
#                 MONTHNAME(MRI.schedule_date) AS month
#             FROM 
#                 `tabMaterial Request Item` AS MRI
#             INNER JOIN
#                 `tabMaterial Request` AS MR    
#             ON
#                 MR.name = MRI.parent 
#             WHERE
#                 MR.custom_project_code = %(job_code)s AND MRI.custom_cost_type = 'DC'
#             GROUP BY
#                 MONTHNAME(MRI.schedule_date)
#         """, {"job_code": job_code}, as_dict=True)

#         if not exists_job:
#             direct_cost = frappe.new_doc('S8 Schedule Direct Cost')
#             direct_cost.job = job_code

#             for data in achieved_data:
#                 child = direct_cost.append("s8_schedule_direct_cost_detail", {})
#                 child.month = data['month']
#                 child.material_request_achieved = data['Achieved']

#             direct_cost.insert()
#         else:
#             update_direct_cost = frappe.get_doc('S8 Schedule Direct Cost', {'job': job_code})
#             update_direct_cost.job = job_code

    
#             update_direct_cost.s8_schedule_direct_cost_detail = []

#             for data in achieved_data:
#                 child = update_direct_cost.append("s8_schedule_direct_cost_detail", {})
#                 child.month = data['month']
#                 child.material_request_achieved = data['Achieved']

#             update_direct_cost.save()

#         frappe.db.commit()
#         return True

#     except Exception as e:
#         frappe.log_error("Error creating Direct Amount: {}".format(str(e)))
#         frappe.throw("An error occurred while creating Direct Amount.")
        
        
        
        
@frappe.whitelist()
def total_direct_purchase(job_code=None):
    achieved_data = frappe.db.sql("""
        SELECT 
            SUM(POI.base_amount) AS Achieved,
            MONTHNAME(POI.schedule_date) AS month
        FROM 
            `tabPurchase Order Item` AS POI
        INNER JOIN
            `tabPurchase Order` AS PO  
        ON
            PO.name = POI.parent 
        WHERE
            PO.custom_project_code = %(job_code)s AND POI.custom_cost_type = 'DC'
        GROUP BY
            MONTHNAME(POI.schedule_date)
    """, {"job_code": job_code}, as_dict=True)
    frappe.log_error("job_code",job_code)
    s8_schedule_direct_cost_id=frappe.db.get_value('S8 Schedule Direct Cost', {'job': job_code},["name"])
    if s8_schedule_direct_cost_id:
        update_direct_cost = frappe.get_doc('S8 Schedule Direct Cost', s8_schedule_direct_cost_id)

        for data in achieved_data:
            child = next((row for row in update_direct_cost.s8_schedule_direct_cost_detail if row.month == data['month']), None)
            if child:
                child.purchase_order_achieved = data['Achieved']
            else:
                child = update_direct_cost.append("s8_schedule_direct_cost_detail", {})
                child.month = data['month']
                child.purchase_order_achieved = data['Achieved']

        update_direct_cost.save()
        frappe.db.commit()
        return True



#--------------sales invoice-------------------------#

@frappe.whitelist(allow_guest=True)
def create_client_bill_register(docname=None, creator=None):
    try:
        exists_job = frappe.db.exists({"doctype": "Client Bill Register", "docname": docname})
        frappe.log_error(exists_job)
        
        if not exists_job:
            bill_register = frappe.new_doc('Client Bill Register')
            bill_register.docname = docname
            bill_register.type = "Client Bill"
            bill_register.creator_name= creator
            bill_register.insert()
            frappe.db.commit()
        else:
            update_bill = frappe.get_doc('Client Bill Register', {'docname': docname})
            update_bill.docname = docname
            update_bill.type = "Client Bill"
            update_bill.creator_name= creator
            update_bill.save()
            frappe.db.commit()

        return True

    except Exception as e:
        frappe.log_error("Error creating Client Bill Register: {}".format(str(e)))
        # frappe.throw("An error occurred while creating Bill Register.")


# @frappe.whitelist(allow_guest=True)
# def set_state_order(docname):
#     frappe.log_error(docname)
#     bill_register = frappe.get_doc("Client Bill Register",docname)
#     if bill_register:
#         bill_register.status="Request For Approval"
#         bill_register.save()
#         frappe.db.commit()
        
        
@frappe.whitelist(allow_guest=True)
def set_approved_client_bill(docname):
    bill_register = frappe.get_doc("Client Bill Register",docname)
    if bill_register:
        bill_register.status="Authorized"
        bill_register.save()
        frappe.db.commit()
        
@frappe.whitelist(allow_guest=True)
def set_rejected_client_bill(docname):
    bill_register = frappe.get_doc("Client Bill Register",docname)
    if bill_register:
        bill_register.status="Rejected"
        bill_register.save()
        frappe.db.commit()

@frappe.whitelist(allow_guest=True)
def set_resent_client_bill(docname):
    bill_register = frappe.get_doc("Client Bill Register",docname)
    if bill_register:
        bill_register.status="Resend"
        bill_register.save()
        frappe.db.commit()
#--------------------------------------employee DOB-----------------


@frappe.whitelist()
def calculate_age(doc, method=None):
    if doc.date_of_birth:
    
        DOB = frappe.utils.getdate(doc.date_of_birth)
        frappe.log_error("DOB", DOB)
        currentDate = datetime.now()
        age = currentDate.year - DOB.year
        frappe.log_error("age", age)

        month_difference = currentDate.month - DOB.month
        day_difference = currentDate.day - DOB.day
        frappe.log_error("day", day_difference)

        if month_difference < 0 or (month_difference == 0 and day_difference < 0):
            age -= 1
            frappe.logger().debug(f"Age in years: {age}")
        doc.custom_age = age



@frappe.whitelist()
def calculate_age_month():
    employee_list = frappe.db.get_all("Employee", pluck='name')
    for employee in employee_list: 
        doc = frappe.get_doc("Employee", employee)
        if doc.date_of_birth:
        
            DOB = frappe.utils.getdate(doc.date_of_birth)
            frappe.log_error("DOB", DOB)
            currentDate = datetime.now()
            age = currentDate.year - DOB.year
            frappe.log_error("age", age)

            month_difference = currentDate.month - DOB.month
            day_difference = currentDate.day - DOB.day
            frappe.log_error("day", day_difference)

            if month_difference < 0 or (month_difference == 0 and day_difference < 0):
                age -= 1
                frappe.logger().debug(f"Age in years: {age}")
            doc.custom_age = age

# @frappe.whitelist()
# def calculate_age(doc, method=None):
#     if doc.date_of_birth:
    
#         DOB = datetime.strptime(doc.date_of_birth, '%Y-%m-%d')
#         currentDate = datetime.now()
#         age = currentDate.year - DOB.year

#         month_difference = currentDate.month - DOB.month
#         day_difference = currentDate.day - DOB.day

#         if month_difference < 0 or (month_difference == 0 and day_difference < 0):
#             age -= 1
#             frappe.logger().debug(f"Age in years: {age}")
#         doc.custom_age = age


# --------------------------HR Apparaisal-------------------------

@frappe.whitelist()
def appraisal_table_update(doc, method):
    frappe.log_error("start","123")
    overall_goal_list = frappe.db.get_all("Goal", filters={"employee":doc.employee, "appraisal_cycle":doc.appraisal_cycle, "custom_status_of_type":"Approved"}, fields=['name', 'kra', 'custom_type', 'progress', 'custom_status_of_type', 'appraisal_cycle'])
    kra_list = {}
    overall_total_score = 0
    frappe.log_error("Overall Goals List", overall_goal_list)
    for goal in overall_goal_list:
        if goal["kra"] not in kra_list:
            kra_list[goal["kra"]] = {"count":1,"Progress":[goal["progress"]], "goal_completion":goal["progress"]}
        else:
            kra_list[goal["kra"]]['count'] = kra_list[goal["kra"]]['count'] + 1
            kra_list[goal["kra"]]['progress'].append(goal["progress"])
            kra_list[goal["kra"]]['goal_completion'] = sum(kra_list[goal["kra"]]['progress'])/kra_list[goal["kra"]]['count']
    frappe.log_error("KRA List", kra_list)
    for row in doc.appraisal_kra:
        for kra in kra_list:
            if row.kra == kra:
                row.goal_completion = kra_list[row.kra]['goal_completion']
                row.goal_score = kra_list[row.kra]['goal_completion']*row.per_weightage/100
                overall_total_score += row.goal_score
    
    frappe.log_error("Overall Total Score", overall_total_score)
    frappe.log_error("Total Score", overall_total_score/100*5)
    doc.goal_score_percentage = overall_total_score
    doc.total_score = overall_total_score/100*5 
    
@frappe.whitelist()
def appraisal(doc, method=None):

    # doc = frappe.get_doc("Appraisal", doc)
    doc.custom_self_vs_goals = []
    for kra in doc.appraisal_kra:
        new_kra = doc.append("custom_self_vs_goals", {})
        new_kra.kra = kra.kra
        new_kra.per_weightage = kra.per_weightage



# @frappe.whitelist()
# def avg_calculate(kra=None):
#     score = frappe.db.sql("""
#             SELECT
#                 AVG(G.progress) AS avg
#             FROM
#                 `tabGoal` AS G
#             WHERE
#                 G.kra = %(kra)s
#             GROUP BY
#                 G.kra
#             ORDER BY
#                 G.creation     
#         """, {'kra': kra}, as_dict=True)
    
#     if score:
#         avg_value = score[0].get('avg')
    
#         return avg_value
#     else:
    
#         return None





@frappe.whitelist()
def goal_update(employee=None, cycle=None, kra=None, avg=None):
    score = frappe.db.sql("""
            SELECT
                AVG(G.progress) AS avg
            FROM
                `tabGoal` AS G
            WHERE
                G.kra = %(kra)s
            GROUP BY
                G.kra
            ORDER BY
                G.creation     
        """, {'kra': kra}, as_dict=True)

    avg_value = score[0].get('avg')
    frappe.log_error("avg", avg_value)
    
    goals = frappe.db.sql("""
        SELECT 
            A.name,
            A.employee_name,
            A.appraisal_cycle,
            AK.kra,
            AK.per_weightage
        FROM 
            `tabAppraisal` AS A
        INNER JOIN
            `tabAppraisal KRA` AS AK
        ON
            AK.parent = A.name
        WHERE
            A.employee_name = %(employee)s AND A.appraisal_cycle = %(cycle)s AND AK.kra = %(kra)s
    """, {"employee": employee, "cycle": cycle, "kra": kra}, as_dict=True)
    frappe.log_error("goals", goals)
    if not goals:
        frappe.throw(_("No matching goals found"))

    goal_name = goals[0]["name"]
    per_weightage = float(goals[0]["per_weightage"])
    
    goal = frappe.get_doc("Appraisal", goal_name)
    frappe.log_error("goal", goal)

    cumulative_score = 0

    for child_goal in goal.custom_self_vs_goals:
        if child_goal.kra == kra:
            child_goal.goal_completion = avg_value
            child_goal.goal_score = (per_weightage * float(avg_value)) / 100
            cumulative_score += child_goal.goal_score
            break
        else:
            frappe.throw(_("KRA not found in the goals"))

    goal.custom_goal_score = cumulative_score
    custom_total_score = (cumulative_score / 100) * 5
    goal.custom_total_score = custom_total_score
    frappe.log_error("score" , custom_total_score)


    goal.save()
    frappe.db.commit()

    return goals


# ------------------------------------------Asset-----------------------------------------


# @frappe.whitelist()
# def asset_movement(asset=None):
#     cost_center = frappe.get_value('Asset', asset, 'cost_center')
#     frappe.log_error("Cost Center", cost_center)
#     return cost_center

@frappe.whitelist()
def asset_movement_from_costcenter(doc, method=None):
    asset_names = []
    
    for child_item in doc.assets:
        asset = child_item.asset
        frappe.log_error(f"Processing asset: {asset}", "Asset Movement Log")
        
 
        asset_details = frappe.db.sql("""
            SELECT 
                A.name,
                A.cost_center
            FROM 
                `tabAsset` AS A
            WHERE
                A.name = %(asset)s
        """, {"asset": asset}, as_dict=True)
        
        if asset_details:
            asset_names.append(asset_details[0])
            frappe.log_error(f"Retrieved asset details: {asset_details}", "Asset Movement Log")
            
            for asset_detail in asset_details:
                for child in doc.assets:
                    if child.asset == asset_detail.name:
                        child.custom_from_cost_center = asset_detail.cost_center
                        frappe.log_error(f"Updated asset {child.asset} with cost center {asset_detail.cost_center}", "Asset Movement Log")
                        
    frappe.log_error(f"Asset names processed: {asset_names}", "Asset Movement Log")
    return "success"



@frappe.whitelist()
def asset_movement_to_costcenter(doc, method=None):
   
    for child_item in doc.assets:
        asset = child_item.asset
        location = child_item.target_location
        frappe.log_error("assetl", asset)
        frappe.log_error("location", location)
        cost_center = child_item.custom_to_cost_center
        frappe.log_error("costcenter", cost_center)
        asset_doc = frappe.get_doc("Asset", asset)
        frappe.log_error("doc", asset_doc)
        asset_doc.cost_center = cost_center
        asset_doc.location = location
        frappe.log_error("doc.cc", asset_doc.cost_center)
        asset_doc.save()
        frappe.db.commit()

        
         
         
         # asset_doc.location = location
         # location  = asset_doc.location
        # frappe.log_error("location", location)
      


# -----------------------------------------------------get contract Date in profile-------------

@frappe.whitelist()
def getcontract_date (jobprofile):
    contract_date =frappe.db.get_value('Job Profile', jobprofile, ['contract_date'])
    frappe.log_error("Contract", contract_date)
    return contract_date


# --------------------------------------------------Bill Creations -----------------------------------------
# ----------------------workorder value----------

@frappe.whitelist()
def work_order_value (work_order):
    work_ordervalue =frappe.db.get_value('Purchase Order',work_order, ['grand_total'])
    frappe.log_error("Value", work_ordervalue)
    return work_ordervalue  
        
# --------------------------------Previous workorder-------------------------

@frappe.whitelist(allow_guest=True)
def get_previous_billno(invoice):
    sql_query = """
        SELECT
        PI.name,
        PI.custom_work_order_list_invoice,
        PI.grand_total,
        PI.custom_vendor_invoice_no,
        PI.custom_vendor_invoice_amount,
        PO.custom_order_period_start_date,
        PO.custom_order_period_end_date

    FROM
        `tabPurchase Invoice` AS PI
    INNER JOIN
        `tabPurchase Order` AS PO
    WHERE
       PO.name = PI.custom_work_order_list_invoice AND PI.custom_work_order_list_invoice =  %(invoice)s
    """
    results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
    frappe.log_error("res", results)
    if results:
        return results
    else:
        return 0


#----------------------------------------PO getjobmis--------------------------------------
@frappe.whitelist(allow_guest=True)
def getjobmis(project_code):
    sql_query = """
        SELECT
            JM.gst_state,
            JM.gstin,
            JM.pan_no,
            JM.company_name
        FROM
            `tabJob MIS` AS JM
        WHERE
            JM.job_code = %(project_code)s
    """
    results = frappe.db.sql(sql_query, {'project_code': project_code}, as_dict=True)
   
    return results
# -----------------------------------------------Get Supplier detail Wo
@frappe.whitelist(allow_guest=True)
def get_supplier(project_code=None):
    suppliers = frappe.db.get_all(
        "Purchase Order",
        filters={"custom_project_code": project_code, "custom_order_type": "Service Request"},
        fields=["supplier"],pluck='supplier'
    )
    return suppliers
# -----------------------------------------------

@frappe.whitelist(allow_guest=True)
def get_workorderlist(project_code=None, supplier= None):
    name = frappe.db.get_all(
        "Purchase Order",
        filters={"custom_project_code": project_code, "custom_order_type": "Service Request", "supplier": supplier},
        fields=["name"],pluck='name'
    )
    return name
# --------------------------------------------------------workorer item
@frappe.whitelist(allow_guest=True)
def get_workorder_item(invoice=None):
    sql_query = """
   SELECT
  
    POI.item_code,
    POI.item_name,
    POI.description,
    POI.uom,
    POI.gst_hsn_code,
    POI.qty,
    POI.rate,
    POI.amount,
    POI.custom_request_type,
    POI.custom_project_type,
    POI.custom_boq_no,
    POI.custom_reference_doctype,
    POI.custom_reference_id,
    POI.custom_cost_family_code,
    POI.custom_cost_package_code,
    POI.custom_cost_group_code,
    POI.custom_project_code,
    POI.custom_cost_type,
    POI.custom_working_type,
    POI.description,
    POI.image,
    POI.conversion_factor,
    POI.stock_qty,
    POI.expense_account,
    POI.price_list_rate,
    POI.base_price_list_rate,
    POI.margin_type,
    POI.margin_rate_or_amount,
    POI.rate_with_margin,
    POI.discount_percentage,
    POI.discount_amount,
    POI.item_tax_template,
    POI.gst_treatment,
    POI.base_rate,
    POI.base_amount,
    POI.pricing_rules

FROM
    `tabPurchase Order` AS PO
INNER JOIN
    `tabPurchase Order Item` AS POI
ON        
    POI.parent = PO.name
WHERE
   PO.name = %(invoice)s
    """
    results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
    frappe.log_error("res", results)
    return results

@frappe.whitelist(allow_guest=True)
def get_previous_work_order_amount(invoice=None):
    if not invoice:
        frappe.throw(_("Invoice is required"))

    sql_query = """
        SELECT
            POI.item_code,
            POI.item_name,
            POI.description,
            POI.uom,
            POI.gst_hsn_code,
            POI.qty,
            POI.rate,
            POI.amount,
            PO.name
            
          
        FROM
            `tabPurchase Order` AS PO
        INNER JOIN
            `tabPurchase Order Item` AS POI
        ON        
            POI.parent = PO.name
        WHERE
            PO.name = %(invoice)s
    """

    results = frappe.db.sql(sql_query, {'invoice': invoice}, as_dict=True)
    frappe.log_error("Previous Work Order Result", str(results))
    return results

    
    
    
    
# ---------------------------------------------------------------Sales invoice--------------------------


@frappe.whitelist()
def get_boq_details(boq=None):
    sql_query = """
    SELECT
        PSD.boq_type,
        PSD.boq_name,
        PSD.cost_family_codename,
        PSD.boq_no,
        PSD.items,
        PSD.short_specification,
        PSD.units,
        PSD.quantityi,
        PSD.sales_ratei,
        PSD.sales_amount_basic_i,
        PSD.gsti,
        PSD.gst_ratei,
        PSD.net_amounti,
        PSD.name
    FROM
       `tabProject Setup Details` AS PSD
    INNER JOIN
        `tabTask` AS T
    ON 
      T.name = PSD.parent
    WHERE
      T.name = %(boq)s
    ORDER BY
      PSD.idx  
    """
    result = frappe.db.sql(sql_query, {'boq': boq}, as_dict=True)
    return result
# ---------------------------------------getPreviousdata
@frappe.whitelist(allow_guest=True)
def get_previous_client_bill(boq):
    sql_query = """
        SELECT
        SI.name,
        SI.custom_boq_list,
        SI.grand_total,
        SI.custom_client_invoice_no,
        SI.custom_client_invoice_amount
    FROM
        `tabSales Invoice` AS SI
    WHERE
        SI.custom_boq_list = %(boq)s
    """
    results = frappe.db.sql(sql_query, {'boq': boq}, as_dict=True)
    frappe.log_error("res", results)
    if results:
        return results
    else:
        return 0
# ---------------------------------------------Previous amount
@frappe.whitelist(allow_guest=True)
def previous_bill_amount(boq):
    sql_query = """
        SELECT
            PA.total_value_upto_this_bill AS total
        FROM
            `tabPurchase Invoice Payment Abstract` AS PA
        INNER JOIN
            `tabSales Invoice` AS SI
        ON
            SI.name = PA.parent
        WHERE
            SI.custom_boq_list = %(boq)s
        GROUP BY
            PA.idx
        ORDER BY
            PA.idx,
            SI.creation ASC; 
    """
    results = frappe.db.sql(sql_query, {'boq': boq}, as_dict=True)
    frappe.log_error("res2", results)
    return results



# -------------------------------------------------------stock entry-------DC-------------


@frappe.whitelist(allow_guest=True)
def delivery_note_data(source_name):
    doclist = get_mapped_doc(   
        "Stock Entry",
        source_name, 
        {
            "Stock Entry": {
                "doctype": "Delivery Note",
                "field_map": {
                    "name": "custom_stock_entry_list",
                },
            },
         
              "Stock Entry Detail": {
                "doctype": "Delivery Note Item",
                  "field_map": {
                    "s_warehouse": "warehouse",
                    "t_warehouse": "target_warehouse"
                 
                }
              },
        }
    )
    return doclist
# -------------------------------------------------PO-----------
@frappe.whitelist(allow_guest=True)
def get_project_code(project):
    value = frappe.db.get_value("Project", {"name": project}, "custom_project_code")
    frappe.log_error("value", value)
    return value

@frappe.whitelist(allow_guest=True)
def get_project_type(code):
    value = frappe.db.get_value("Job MIS", {"job_code": code}, "project_type")
    frappe.log_error("value", value)
    return value

# ----------------------------------------------------

@frappe.whitelist()
def item_supplier_update(doc, method=None):
    # Ensure that this function runs only for Service Request custom_order_type
    if doc.custom_order_type == "Service Request":
        if not doc.items or not doc.supplier:
            frappe.log_error(title="Missing Parameters", message="Item or supplier parameter is missing.")
            return

        for item in doc.items:
            item_code = item.item_code

            query = """
                SELECT DISTINCT
                    PO.supplier,
                    PO.supplier_name
                FROM
                    `tabPurchase Order` AS PO
                INNER JOIN
                    `tabPurchase Order Item` AS POI
                ON
                    POI.parent = PO.name
                WHERE
                    POI.item_code = %(item_code)s
                    AND PO.custom_order_type = "Service Request"
            """
            
            res = frappe.db.sql(query, {"item_code": item_code}, as_dict=True)
            
            if res:
                item_doc = frappe.get_doc("Item", item_code)
                frappe.log_error(title="Item Document", message=f"{item_doc}")
                
                if item_doc:
                    # Clear existing supplier_items
                    item_doc.set('supplier_items', [])
                    
                    supplier_det = []
                    
                    for record in res:
                        supplier_detail = item_doc.append("supplier_items", {})
                        supplier_detail.supplier = record.get("supplier")
                        supplier_det.append(record.get("supplier_name"))
                    
                    # Create a comma-separated string of supplier names
                    supplier_det_str = ", ".join(supplier_det)
                    frappe.log_error(message=supplier_det_str, title="Supplier Details String")
                    
                    # Update custom_supplier_detail field
                    item_doc.custom_supplier_detail = supplier_det_str
                    item_doc.save()

    return True


@frappe.whitelist()
def get_item():
    item = frappe.db.get_all(
        "Item",
        filters={"custom_is_boq_item": "1"},
        fields=["name","item_name"],
        order_by="creation DESC",
        limit=1
    )
    return item

             
        
        
        
        # # Fetch the item document based on item_code
        # item_doc = frappe.get_doc("Item", item_code)
        # if item_doc: 
        #     # Initialize a list to store supplier details
        #     sup = []

        #     # Check if supplier details already exist for the supplier
        #     supplier_exists = False
        #     for supplier_detail in item_doc.supplier_items:
        #         if supplier_detail.supplier == supplier:
        #             supplier_exists = True
        #             break

        #     # If the supplier doesn't exist, append it
        #     if not supplier_exists:
        #         supplier_details = item_doc.append("supplier_items", {})
        #         supplier_details.supplier = supplier
        #         item_doc.save()
        #         frappe.msgprint(f"Supplier details updated for item {item_code}")



       
        
        
        
        
        
        

        # sql_query = """
        #     SELECT
        #         PII.rate,
        #         PII.item_code
        #     FROM
        #         `tabPurchase Invoice Item` AS PII
        #     INNER JOIN  
        #         `tabPurchase Invoice` AS PI
        #     ON
        #         PI.name = PII.parent
        #     WHERE
        #         PI.supplier = %(supplier)s AND PII.item_code = %(item_code)s
        #     ORDER BY
        #         PI.creation DESC
            
        # """

        # try:
        #     results = frappe.db.sql(sql_query, {"supplier": supplier, "item_code": item_code}, as_dict=True)
        #     frappe.log_error(title="Last Purchase Rate Query Result for Item {}".format(item_code), message=results)

        #     if results:
        #         last_purchase_rate = results[0].get('rate')
        #         if last_purchase_rate is None:
        #             frappe.log_error(title="Missing Rate", message="Rate is missing for item code {}".format(item_code))
        #         else:
        #             for child in doc.get("items"):
        #                 if child.item_code == item_code:
        #                     child.custom_last_purchase_rate = last_purchase_rate
        #                     frappe.log_error(title="Rate Updated", message="Updated last purchase rate for item code {}".format(item_code))
        #     else:
        #         frappe.log_error(title="No Results", message="No purchase rate found for item code {}".format(item_code))
        # except Exception as e:
        
        #     frappe.log_error(title="SQL Error", message=str(e))
        
        
        
        
@frappe.whitelist()
def uom_modified():
    query = """
        SELECT
            MCC.class_07_unit,
            MCC.material_code_generate
        FROM
            `tabMaterial Code Creation` AS MCC
        INNER JOIN
            `tabBin` AS B
        ON
            B.item_code = MCC.material_code_generate
    """

    results = frappe.db.sql(query, as_dict=True)
    updated_count = 0

    for row in results:
        item_code = row.get("material_code_generate")
        class_07_unit = row.get("class_07_unit")

        bins = frappe.get_all("Bin", filters={"item_code": item_code}, pluck="name")
        for bin_name in bins:
            frappe.db.set_value("Bin", bin_name, "stock_uom", class_07_unit)
            updated_count += 1

    return f"Updated stock_uom for {updated_count} Bin record(s)."

# @frappe.whitelist()
# def get_employee_detail(type=None):
#     if not type:
#         return "Type is required."

#     employee_settings = frappe.get_single("Employee Settings")
#     detail = employee_settings.employee_detail or []

#     series = None

    
#     for row in detail:
#         if row.type == type:
#             frappe.log_error("Matched Row", str(row))
#             series = row.naming_series
#             break

#     if not series:
#         return f"No naming series found for type '{type}'"

#     employee_list = frappe.get_list("Employee",
#         filters={"custom_type": type},
#         fields=["name"],
#         order_by="creation desc",
#         limit=1
#     )

#     if employee_list:
#         last_series = employee_list[0]["name"]
#         frappe.log_error("Last Series", last_series)
#         try:
#             last_number = int(last_series.split("-")[-1])
#         except ValueError:
#             return "Invalid last employee naming format."

#         next_number = last_number + 1
#     else:
#         next_number = 1
#     frappe.log_error("Next Number", next_number)
#     new_series = f"{series}-{next_number:03d}"
#     frappe.log_error("New Series", new_series)
#     return new_series

    
@frappe.whitelist()
def get_employee_detail(doc, method=None):
    type = doc.custom_type
    if not type:
        return "Type is required."

    employee_settings = frappe.get_single("Employee Settings")
    detail = employee_settings.employee_detail or []

    series_format = None

    for row in detail:
        if row.type == type:
            frappe.log_error("Matched Row", str(row))
            series_format = row.naming_series
            break

    if not series_format:
        return f"No naming series format found for type '{type}'"

    
    import re
    match = re.match(r"^(.*?)(#+)$", series_format)
    if not match:
        return f"Invalid naming series format: '{series_format}'"

    prefix = match.group(1)
    hash_count = len(match.group(2))

    like_pattern = f"{prefix}%"
    employee_list = frappe.get_list("Employee",
        filters={"custom_type": type, "name": ["like", like_pattern]},
        fields=["name"],
        order_by="creation desc",
        limit=1
    )

    if employee_list:
        last_series = employee_list[0]["name"]
        frappe.log_error("Last Series", last_series)
        try:
            last_number = int(re.sub(f"^{re.escape(prefix)}", "", last_series))
        except ValueError:
            return "Invalid format in last employee name."

        next_number = last_number + 1
    else:
        next_number = 1

    new_series = f"{prefix}{next_number:0{hash_count}d}"
    frappe.log_error("New Series", new_series)
    doc.employee_number = new_series
    return new_series
    
    
    

@frappe.whitelist()
def before_insert_validation(doc, method=None):
    if doc.custom_retention_percentage and doc.total:
        retention_percentage = float(doc.custom_retention_percentage)
        total_amount = float(doc.total)

        retention_amount = (retention_percentage / 100) * total_amount
        retention_amt_total = total_amount - retention_amount
 
        
        doc.total = retention_amt_total
        doc.grand_total = retention_amt_total
        doc.outstanding_amount = retention_amt_total
        doc.rounded_total = retention_amt_total
        # doc.net_total = retention_amt_total


        # # Manual debug/error logging (optional)
        # frappe.log_error(
        #     title="Retention Calculation Log",
        #     message=f"""
        #     Retention logic executed:
        #     Original Total: {total_amount}
        #     Retention %: {retention_percentage}
        #     Retention Amount: {retention_amount}
        #     New Total After Retention: {retention_amt_total}
        #     """
        # )



# ____________________________________________________Attendance

# @frappe.whitelist()
# def late_comming(doc, method=None):
#     annual_allocation = []
#    attend_list = frappe.db.get_all("Attendance", filters={"employee": doc.employee, 
#                                                           })
#    leave_policy_assignment = frappe.db.get_doc("Leave Policy Assignment",
#                                                filters={"employee": doc.employee,}, fields=["name", "leave_policy"],
#                                                order_by="creation desc",limit =1)
#     if not leave_policy_assignment:
#         frappe.throw(_("Leave Policy Assignment not found for employee {0}").format(doc.employee))
#         else:
#         leave_policy_assignment = leave_policy_assignment[0]
#         frappe.log_error("Leave Policy Assignment", str(leave_policy_assignment))
#         leave_policy = leave_policy_assignment.leave_policy
#         leave_policy_doc = frappe.get_doc("Leave Policy", leave_policy)
#         frappe.log_error("Leave Policy", str(leave_policy_doc))
#         leave_policy_child = leave_policy_doc.leave_policy_details
#         settings = frappe.get_single ("Employee Settings")
#         type = settings.leave_type
#         for i in type 
#             for  i in leave_policy_child:
#                 if i.leave_type == type:
#                     annual_allocation.append({
                    
#                         "annual_allocation": i.annual_allocation
#                     })
#         frappe.log_error("Annual Allocation", str(annual_allocation))
    
#    assign_ment = frappe_get_doc({"Shift Assignment", doc.employee}, fields= ["shift_type"])   
#    shift_type =  frappe.get_doc("Shift Type", assign_ment.shift_type) 
#    if shift_type.enable_entry_grace_period == 1
#       start_time = shift_type.start_time
#       grace_time = shift_type.late_entry_grace_period

#    else:
#         start_time = shift_type.start_time
#         grace_time = 0
#         frappe.log_error("Start Time", str(start_time))
        
#    emp_checkin_list = frappe.get_all("Employee Checkin", filters:{"log_type": "IN"}fields ="time")
#     for checkin in emp_checkin_list:
#           checkin_time = checkin.time
#           if checkin_time > start_time + grace_time:
#                 late_entry = frappe.get_doc({
#                        attend_list = frappe.db.get_all("Attendance", filters={"employee": doc.employee, 
#                     ATTENDENACE_LIST. LEAVE_TYPE: "casual Leave",
#                     attendence_status :"Half Day"
                
#                 frappe.db.commit()
#                 frappe.log_error("Late Entry Created", str(late_entry))
   
   
    
    

# from datetime import timedelta

# @frappe.whitelist()
# def late_coming(doc, method=None):
#     employee = doc.employee

#     # 1. Get Leave Policy Assignment
#     leave_policy_assignment = frappe.db.get_all(
#         "Leave Policy Assignment",
#         filters={"employee": employee},
#         fields=["name", "leave_policy"],
#         order_by="creation desc",
#         limit=1
#     )

#     if not leave_policy_assignment:
#         frappe.throw(_("Leave Policy Assignment not found for employee {0}").format(employee))

#     leave_policy_name = leave_policy_assignment[0]["leave_policy"]

#     # 2. Get Leave Type from Settings
#     settings = frappe.get_single("Employee Settings")
#     leave_type_to_use = settings.leave_type 

#     # 3. Get Leave Policy Details
#     leave_policy_doc = frappe.get_doc("Leave Policy", leave_policy_name)
#     annual_allocation = 0
#     for policy in leave_policy_doc.leave_policy_details:
#         if policy.leave_type == leave_type_to_use:
#             annual_allocation = policy.annual_allocation

#     # 4. Get total leaves taken in current quarter
#     from frappe.utils import get_quarter_start, get_quarter_end, nowdate
#     start_date = get_quarter_start(nowdate())
#     end_date = get_quarter_end(nowdate())

#     leave_count = frappe.db.count("Leave Application", {
#         "employee": employee,
#         "leave_type": leave_type_to_use,
#         "from_date": ["between", [start_date, end_date]],
#         "docstatus": 1  # Approved
#     })

#     # 5. Get Shift Start Time and Grace Time
#     shift_assignment = frappe.get_all("Shift Assignment", filters={"employee": employee}, fields=["shift_type"], order_by="creation desc", limit=1)
#     if not shift_assignment:
#         frappe.throw(_("Shift Assignment not found for employee {0}").format(employee))

#     shift_type_doc = frappe.get_doc("Shift Type", shift_assignment[0]["shift_type"])
#     shift_start = shift_type_doc.start_time
#     grace_period = shift_type_doc.late_entry_grace_period if shift_type_doc.enable_entry_grace_period else 0

#     # 6. Get Check-ins and Count Lates
#     from frappe.utils import get_first_day, get_last_day
#     first_day = get_first_day(nowdate())
#     last_day = get_last_day(nowdate())

#     checkins = frappe.get_all(
#         "Employee Checkin",
#         filters={
#             "employee": employee,
#             "log_type": "IN",
#             "time": ["between", [first_day, last_day]]
#         },
#         fields=["time"]
#     )

#     late_count = 0
#     for c in checkins:
#         checkin_time = c.time.time()
#         # if check-in is beyond shift start + grace
#         if checkin_time > (shift_start + timedelta(minutes=grace_period)):
#             late_count += 1

#     # 7. Process deduction or leave based on conditions
#     if late_count >= 3:
#         if leave_count >= annual_allocation:
#             # Deduct half-day salary
#             # Add deduction entry (custom logic or Salary Component)
#             frappe.log_error("Late Deduction", f"Half-day salary deduction applied for {employee} due to {late_count} late days.")
#         else:
#             # Create half-day Leave Application
#             leave = frappe.get_doc({
#                 "doctype": "Leave Application",
#                 "employee": employee,
#                 "leave_type": leave_type_to_use,
#                 "from_date": nowdate(),
#                 "to_date": nowdate(),               "half_day": 1,
#                 "half_day_date": nowdate(),
#                 "leave_approver": frappe.db.get_value("Employee", employee, "leave_approver"),
#                 "company": frappe.db.get_value("Employee", employee, "company"),
#                 "status": "Approved"
#             })
#             leave.insert()
#             leave.submit()
#             frappe.log_error("Leave Adjusted", f"Half-day leave applied for {employee} due to {late_count} late days.")
# from datetime import timedelta
# import frappe
# from frappe.utils import (
#     nowdate, get_first_day, get_last_day,
#     get_quarter_start, get_quarter_end
# )
# from frappe import _

# @frappe.whitelist()
# def late_coming(doc, method=None):
#     employee = doc.employee

#     # 1. Get settings
#     settings = frappe.get_single("Employee Settings")
#     leave_types_to_use = frappe.parse_json(settings.leave_type)
#     late_coming_days_configured = cint(settings.late_coming_days_configured)

#     # 2. Get shift assignment
#     shift_assignment = frappe.get_all(
#         "Shift Assignment",
#         filters={"employee": employee},
#         fields=["shift_type"],
#         order_by="creation desc",
#         limit=1
#     )
#     if not shift_assignment:
#         frappe.throw(_("Shift Assignment not found for employee {0}").format(employee))

#     shift_type_doc = frappe.get_doc("Shift Type", shift_assignment[0]["shift_type"])
#     shift_start = shift_type_doc.start_time
#     grace_period = shift_type_doc.late_entry_grace_period if shift_type_doc.enable_entry_grace_period else 0

#     # 3. Get quarter and month range
#     quarter_start = get_quarter_start(nowdate())
#     quarter_end = get_quarter_end(nowdate())
#     first_day = get_first_day(nowdate())
#     last_day = get_last_day(nowdate())

#     # 4. Get total leave allocation for quarter
#     total_allocated = 0
#     for lt in leave_types_to_use:
#         allocated = frappe.db.sql("""
#             SELECT SUM(total_leaves_allocated)
#             FROM `tabLeave Allocation`
#             WHERE
#                 employee = %s AND
#                 leave_type = %s AND
#                 from_date <= %s AND
#                 to_date >= %s AND
#                 docstatus = 1
#         """, (employee, lt, quarter_end, quarter_start))[0][0] or 0
#         total_allocated += allocated

#     # Monthly allocation (quarter is 3 months)
#     monthly_allocation = total_allocated / 3 if total_allocated else 0

#     # 5. Get monthly leave usage
#     monthly_leave_taken = 0
#     for lt in leave_types_to_use:
#         count = frappe.db.sql("""
#             SELECT COUNT(*) FROM `tabLeave Application`
#             WHERE
#                 employee = %s AND
#                 leave_type = %s AND
#                 from_date BETWEEN %s AND %s AND
#                 docstatus = 1
#         """, (employee, lt, first_day, last_day))[0][0] or 0
#         monthly_leave_taken += count

#     # 6. Get check-ins and identify late days
#     checkins = frappe.get_all(
#         "Employee Checkin",
#         filters={
#             "employee": employee,
#             "log_type": "IN",
#             "time": ["between", [first_day, last_day]]
#         },
#         fields=["time"]
#     )

#     late_dates = []
#     for c in checkins:
#         checkin_time = c.time.time()
#         if checkin_time > (shift_start + timedelta(minutes=grace_period)):
#             late_dates.append(c.time.date())

#     # 7. Group late dates into 10-day windows and track half-day needs
#     late_dates.sort()
#     processed_dates = set()
#     chunks = []

#     for i in range(len(late_dates)):
#         window_start = late_dates[i]
#         window_end = window_start + timedelta(days=9)
#         window_lates = [
#             d for d in late_dates
#             if window_start <= d <= window_end and d not in processed_dates
#         ]
#         if len(window_lates) >= late_coming_days_configured:
#             group = window_lates[:late_coming_days_configured]
#             chunks.append(group)
#             processed_dates.update(group)

#     # 8. Create Half Day Attendance or skip if leave is available
#     for group in chunks:
#         attendance_date = group[0]  # Or use group[-1] if you prefer the latest date

#         # Check if attendance already exists
#         if frappe.db.exists("Attendance", {
#             "employee": employee,
#             "attendance_date": attendance_date,
#             "docstatus": 1
#         }):
#             continue

#         if monthly_leave_taken >= monthly_allocation:
#             # No leave left — mark Half Day in Attendance
#             attendance = frappe.get_doc({
#                 "doctype": "Attendance",
#                 "employee": employee,
#                 "attendance_date": attendance_date,
#                 "status": "Half Day",
#                 "company": frappe.db.get_value("Employee", employee, "company")
#             })
#             attendance.insert()
#             attendance.submit()
#             frappe.log_error("Half-day Attendance",
#                              f"Half-day attendance marked for {employee} on {attendance_date} due to repeated late coming.")
#         else:
#             frappe.log_error("Leave Available",
#                              f"{employee} came late {late_coming_days_configured} times, but monthly leave balance is still available.")

    
               
       
