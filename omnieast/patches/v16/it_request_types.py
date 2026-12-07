"""IT Request (6 Dec 2026): the 15 request types, as IT Request Type records.

Created disabled: each site enables only the types its companies use, and adds their approval
levels per company. A type that already exists is left as it is.
"""

import frappe

REQUEST_TYPES = (
	"New User", "Email ID Request", "Telephone Access", "IT Service Request", "CCTV Request",
	"Data Recovery", "Door Access", "Shared Folder Access", "Visitor Network Access",
	"Call Center Recording", "Work From Home", "IT Gadget Request", "IT Gadget Transfer",
	"JawaPlus Service", "JawaPlus Price Update",
)


def execute():
	frappe.reload_doc("omnieast", "doctype", "it_request_type_company")
	frappe.reload_doc("omnieast", "doctype", "it_request_type")
	for name in REQUEST_TYPES:
		if frappe.db.exists("IT Request Type", name):
			continue
		frappe.get_doc({"doctype": "IT Request Type", "request_type_name": name, "enabled": 1}).insert(
			ignore_permissions=True)
