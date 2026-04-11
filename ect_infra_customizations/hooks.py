from . import __version__ as app_version

app_name = "ect_infra_customizations"
app_title = "Ect Infra Customizations"
app_publisher = "tridots"
app_description = "Ect Infra"
app_email = "tridots@123"
app_license = "MIT"

required_apps = [
    "frappe>=15.0.0,<16.0.0",
    "erpnext>=15.0.0,<16.0.0"
]


# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ect_infra_customizations/css/ect_infra_customizations.css"
# app_include_js = "/assets/ect_infra_customizations/js/ect_infra_customizations.js"

# include js, css files in header of web template
# web_include_css = "/assets/ect_infra_customizations/css/ect_infra_customizations.css"
# web_include_js = "/assets/ect_infra_customizations/js/ect_infra_customizations.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ect_infra_customizations/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Project":"public/js/project.js",
    "Task":"public/js/task.js",
    "Material Request":"public/js/material_request.js",
    "Request for Quotation":"public/js/request_for_quotation.js",
    "Supplier Quotation" : "public/js/supplier_quotation.js",
    "Quotation" : "public/js/quotation.js",
    "Purchase Order":"public/js/purchase_order.js",
    "Purchase Receipt":"public/js/purchase_receipt.js",
    "Purchase Invoice": "public/js/purchase_invoice.js",
    "Item":"public/js/item.js",
    "Job Applicant":"public/js/job_applicant.js",
    "Sales Invoice" : "public/js/sales_invoice.js",
    "Employee" : "public/js/employee.js",
    "Goal" : "public/js/goal.js",
    "Appraisal Cycle" : "public/js/appraisal_cycle.js",
    "Appraisal" : "public/js/appraisal.js",
    "Asset Movement" : "public/js/asset_movement.js",
    "Supplier" : "public/js/supplier.js",
    "Stock Entry" : "public/js/stock_entry.js",
    "Cost Center": "public/js/cost_center.js",
    "Attendance": "public/js/attendance.js",
    
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

fixtures = [
    {
        "doctype": "Custom Field",
    },
    {
        "doctype": "Property Setter",
    },
  
    {
        "doctype": "Custom DocPerm",
    },
    {
        "doctype": "Print Format", "filters": {"module" : "ECT Infra Customizations"}
    },
    {
        "doctype": "Workflow State",
        "filters": [
            ["name", "in", [
                "Closed",
                "Amendment",
                "Active",
                "Approved By Business Head",
                "Approved By Accounts Head",
                "Pending Approval By HR Manager",
                "Pending Approval By HR User",
                "Approved III",
                "Cancelled",
                "Resend",
                "Pending Approval By Business Head",
                "Pending Approval By Operation Head",
                "Pending Approval By Project Manager",
                "Pending Approval By Leave Approver",
                "Approved II",
                "Authorized",
                "Resent",
                "Waiting For Approval",
                "Draft",
                "Rejected",
                "Approved",
                "Pending"
            ]]
        ]
    },
    {
        "doctype": "Workflow Action Master",
        "filters": [
            ["name", "in", [
                "Re-open",
                "Close",
                "Amend",
                "Submit",
                "Awaiting for Approval",
                "Cancel",
                "Update",
                "Send For Business Head Approval",
                "Send For Operation Head Approval",
                "Send For Project Manager Approval",
                "Send For Leave Approval",
                "Resend",
                "Send For Approval",
                "Review",
                "Reject",
                "Approve"
            ]]
        ]
    },
    {
        "doctype": "Workflow",
        "filters": [
            ["name", "in", [
                "Job Applicant Approval",
                "Leave Application Approval",
                "Cost Family Division",
                "Job Profile Approval",
                "Job MIS Approval",
                "Job Warehouse Approval",
                "Business Unit Approval",
                "Business Group Approval",
                "Plan Startup Approval",
                "Vendor",
                "Budget Allocation",
                "BOQ",
                "Project Setup",
                "Project ACE",
                "JCR",
                "Revised Budget Sales",
                "Bill Creation",
                "Store Management",
                "Schedule of Invoicing",
                "Schedule of Milestone Events Approval",
                "S3 Schedule Of Plant  Machinery Requirement",
                "S4 Schedule Of Staff",
                "S5 Schedule Of Labour Requirement",
                "S6 Schedule Of Material Requirement",
                "Schedule of Specialized Agencies",
                "S8 Schedule Direct Cost",
                "S9 Schedule Of Indirect Cost",
                "S0 Daily",
                "order",
                "Cost Package",
                "Cost Group",
                "Cost Family Approval",
                "Material Code Creation",
                "Service Code Creation",
                "Client Bill Approval",
                "Holiday List",
                "Employee Background Verification",
                "Payment Request",
                "Payment Entry",
                "Request For Quotation",
                "Purchase Request",
                "Supplier Quotation"
            ]]
        ]
    }
]


# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "ect_infra_customizations.utils.jinja_methods",
#	"filters": "ect_infra_customizations.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ect_infra_customizations.install.before_install"
# after_install = "ect_infra_customizations.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "ect_infra_customizations.uninstall.before_uninstall"
# after_uninstall = "ect_infra_customizations.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ect_infra_customizations.utils.before_app_install"
# after_app_install = "ect_infra_customizations.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ect_infra_customizations.utils.before_app_uninstall"
# after_app_uninstall = "ect_infra_customizations.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ect_infra_customizations.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Job Profile": "ect_infra_customizations.permissions.job_function_filter",
    "Cost Family": "ect_infra_customizations.permissions.costfamily_function_filter",
    "Cost Family Division": "ect_infra_customizations.permissions.costfamily_division_function_filter",
    "Cost Package": "ect_infra_customizations.permissions.cost_package_function_filter",
    "Cost Group": "ect_infra_customizations.permissions.cost_group_function_filter",
    "Material Code Creation": "ect_infra_customizations.permissions.materialcode_function_filter",
    "Service Code Creation": "ect_infra_customizations.permissions.servicecode_function_filter",
    
     
     
    "Job MIS": "ect_infra_customizations.permissions.jobmis_function_filter",
    "Job Warehouse": "ect_infra_customizations.permissions.jobwarehouse_function_filter",
    "Business Group": "ect_infra_customizations.permissions.business_group_function_filter",
    "Business Unit": "ect_infra_customizations.permissions.business_unit_function_filter",
    
    # "Cost Family": "ect_infra_customizations.permissions.costfamily_function_filter",
    # "Cost Family Division": "ect_infra_customizations.permissions.costfamily_division_function_filter",
    # "Cost Package": "ect_infra_customizations.permissions.costpackage_function_filter",
    # "Cost Group": "ect_infra_customizations.permissions.costgroup_function_filter", 
    
    "Project": "ect_infra_customizations.permissions.project_function_filter",
    "Budget Allocation": "ect_infra_customizations.permissions.budget_allocation_function_filter",
    "Task": "ect_infra_customizations.permissions.task_function_filter",
    "Project Setup": "ect_infra_customizations.permissions.project_setup_function_filter",
    "Project ACE": "ect_infra_customizations.permissions.project_ace_function_filter",
    
    "Supplier": "ect_infra_customizations.permissions.supplier_function_filter",
    
    "Request for Quotation" : "ect_infra_customizations.permissions.rfq_function_filter",
    "Supplier Quotation" : "ect_infra_customizations.permissions.sq_function_filter",
    "Material Request" : "ect_infra_customizations.permissions.request_function_filter",
    "Purchase Order": "ect_infra_customizations.permissions.order_function_filter",
   
    "Revise Budget Sales": "ect_infra_customizations.permissions.revisebudget_sales_function_filter",
    "Revised Budget": "ect_infra_customizations.permissions.revisebudget_function_filter",
    
    "Purchase Invoice": "ect_infra_customizations.permissions.purchase_invoice_function_filter",
    
    "Sales Invoice": "ect_infra_customizations.permissions.sales_invoice_function_filter",
    
    "Schedule of Invoicing": "ect_infra_customizations.permissions.invoicing_function_filter",
    "Schedule of Milestone Events": "ect_infra_customizations.permissions.milestone_events_function_filter",
    "S3 Schedule Of Plant  Machinery Requirement": "ect_infra_customizations.permissions.plant_machinery_function_filter",
    "S4 Schedule Of Staff": "ect_infra_customizations.permissions.schedule_staff_function_filter",
    "S5 Schedule Of Labour Requirement": "ect_infra_customizations.permissions.labour_requirement_function_filter",
    "S6 Schedule Of Material Requirement": "ect_infra_customizations.permissions.material_requirement_function_filter",
    "Schedule of Specialized Agencies": "ect_infra_customizations.permissions.specialized_agencics_function_filter",
    "S8 Schedule Direct Cost": "ect_infra_customizations.permissions.direct_cost_function_filter",
    "S9 Schedule Of Indirect Cost": "ect_infra_customizations.permissions.indirect_cost_function_filter",
    "S0 Daily": "ect_infra_customizations.permissions.daily_function_filter",
    "S0 Baseline": "ect_infra_customizations.permissions.baseline_function_filter",
}

#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
#	"*": {
#		"on_update": "method",
#		"on_cancel": "method",
#		"on_trash": "method"
#	}
# }
doc_events = {
    "Address":{
        "before_save":"ect_infra_customizations.ect_infra_customizations.api.update_address_links"
    },
      "User": {
        "on_update": "ect_infra_customizations.ect_infra_customizations.api.createUserPermission"
    },
    # "Material Code Creation":{
    #     "on_update":"price_update"
    # }
    "Employee":{
        "validate" : "ect_infra_customizations.ect_infra_customizations.api.calculate_age",
        "before_insert" : "ect_infra_customizations.ect_infra_customizations.api.get_employee_detail",
    },
    "Appraisal":{
        "before_save" : "ect_infra_customizations.ect_infra_customizations.api.appraisal_table_update",  
        "before_insert" : "ect_infra_customizations.ect_infra_customizations.api.appraisal"  
    },
#    "Work Name Main": { 
#        "before_save" : "ect_infra_customizations.ect_infra_customizations.doctype.work_name_main.work_name_main.generate_next_code_alphabetic"
#    },
    "Asset Movement":{
       "before_save"  : "ect_infra_customizations.ect_infra_customizations.api.asset_movement_from_costcenter",
       "before_submit" : "ect_infra_customizations.ect_infra_customizations.api.asset_movement_to_costcenter"
    },
    "Material Request":{
        "before_submit"  : "ect_infra_customizations.ect_infra_customizations.api.before_submit_mr_po_pr",
        "on_submit"  : "ect_infra_customizations.ect_infra_customizations.api.on_submit_mr_po_pr",
        "on_trash"  : "ect_infra_customizations.ect_infra_customizations.api.on_trash_mr_po_pr",
        "before_cancel"  : "ect_infra_customizations.ect_infra_customizations.api.before_cancel_mr_po_pr",
    },
    "Purchase Order":{
        "before_save"  : "ect_infra_customizations.ect_infra_customizations.api.before_save_po_pr",
        "on_update_after_submit"  : ["ect_infra_customizations.ect_infra_customizations.api.on_update_after_submit_po"],
        "before_submit"  : ["ect_infra_customizations.ect_infra_customizations.api.before_submit_mr_po_pr","ect_infra_customizations.ect_infra_customizations.api.item_supplier_update", "ect_infra_customizations.api.revise_purchase_order.relink_purchase_receipts_after_amend"],
        "on_submit"  : ["ect_infra_customizations.ect_infra_customizations.api.on_submit_mr_po_pr"],
        "on_trash"  : "ect_infra_customizations.ect_infra_customizations.api.on_trash_mr_po_pr",
        "before_cancel"  : "ect_infra_customizations.ect_infra_customizations.api.before_cancel_po_pr"
    },
    "Purchase Receipt":{
        "before_save"  : "ect_infra_customizations.ect_infra_customizations.api.before_save_po_pr",
        # "before_submit"  : "ect_infra_customizations.ect_infra_customizations.api.before_submit_mr_po_pr",
        "on_submit"  : "ect_infra_customizations.ect_infra_customizations.api.on_submit_mr_po_pr",
        "on_trash"  : "ect_infra_customizations.ect_infra_customizations.api.on_trash_mr_po_pr",
        "before_cancel"  : "ect_infra_customizations.ect_infra_customizations.api.before_cancel_po_pr"
    },
     "Purchase Invoice":{
        "before_save"  : "ect_infra_customizations.ect_infra_customizations.api.before_insert_validation",
        "before_submit"  : "ect_infra_customizations.ect_infra_customizations.api.before_insert_validation",
        "validate": "ect_infra_customizations.api.revise_purchase_order.validate_invoice_qty_vs_po"
    },
     "Cost Family Division":{
         "on_submit":"ect_infra_customizations.api.create_item_from_cost_division.create_item_from_cost_division"
     }

}

# Scheduled Tasks
# ---------------

scheduler_events = {
#	"all": [
#		"ect_infra_customizations.tasks.all"
#	],
#	"daily": [
#		"ect_infra_customizations.tasks.daily"
#	],
#	"hourly": [
#		"ect_infra_customizations.tasks.hourly"
#	],
#	"weekly": [
#		"ect_infra_customizations.tasks.weekly"
#	],
	"monthly": [
		"ect_infra_customizations.ect_infra_customizations.api.calculate_age_month"
	],
}

# Testing
# -------

# before_tests = "ect_infra_customizations.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "ect_infra_customizations.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "ect_infra_customizations.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

ignore_links_on_delete = ['Stock Ledger Entry','Item','Request Creation','Material Request','Request For Quotation','Supplier Quotation','Quotation','Purchase Order','Purchase Receipt','Purchase Invoice','Sales Order','Sales Invoice']

# Request Events
# ----------------
# before_request = ["ect_infra_customizations.utils.before_request"]
# after_request = ["ect_infra_customizations.utils.after_request"]

# Job Events
# ----------
# before_job = ["ect_infra_customizations.utils.before_job"]
# after_job = ["ect_infra_customizations.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
#	"ect_infra_customizations.auth.validate"
# ]
