# Copyright (c) 2026, mesa_safd@hotmail.com and contributors
# For license information, please see license.txt

"""IT Request: one submittable form for every IT request (New User, Email ID, Telephone, CCTV...).
Field rules live in the DocType (it_request.json): depends_on (which section a Request Type shows),
mandatory_depends_on and read_only_depends_on. Frappe 14 checks mandatory_depends_on only in the
form, so validate_mandatory_depends_on evaluates the same JSON conditions on the server (API and
data import included). Only rules a field property cannot express are in code: at least one box
ticked, the declaration accepted, the visitor period and time order.

Workflow, roles, user permissions, print format and notifications are set up on each site, not in
the app. For the workflow conditions, validate copies the approval levels of the request's company
from its IT Request Type (need_* flags) and sets is_isd and needs_edit_rights.
"""

import re

import frappe
from frappe import _
from frappe.model import no_value_fields, table_fields
from frappe.model.document import Document
from frappe.utils import cint, date_diff, get_time

# Request Type -> checkboxes of which at least one must be ticked
AT_LEAST_ONE = {
	"Telephone Access": ["ext_access", "local_access", "national_access", "mobile_call_access", "isd_access"],
	"CCTV Request": ["cctv_live_view", "cctv_remote_playback", "cctv_recorded_video"],
	"Door Access": ["id_card_access", "door_password_access"],
}

# Request Types whose declaration must be accepted
DECLARATION_TYPES = ("New User", "Email ID Request", "Visitor Network Access", "Work From Home")

APPROVAL_FLAGS = ("need_dept_head", "need_hr_manager", "need_it_manager", "need_director_it", "need_md", "need_ceo")


class ITRequest(Document):
	def validate(self):
		self.validate_request_type()
		self.clear_hidden_fields()
		self.validate_employee_company()
		self.validate_mandatory_depends_on()
		self.validate_type_checks()
		self.validate_type_rules()
		self.set_workflow_flags()
		self.validate_it_processing()

	def validate_request_type(self):
		if not cint(frappe.db.get_value("IT Request Type", self.request_type, "enabled")):
			frappe.throw(_("Request Type {0} is not enabled.").format(frappe.bold(self.request_type)))

	def clear_hidden_fields(self):
		"""Empty every field the form hides for this record, by the DocType's own depends_on (the field's,
		and its section's): the fields of another Request Type, or Other User Detail when the email
		user is not Other. A user who switches the type keeps no stale values in the record or print."""
		section_condition = ""
		for df in self.meta.fields:
			if df.fieldtype in ("Section Break", "Tab Break"):
				section_condition = df.depends_on or ""
				continue
			if df.fieldtype in no_value_fields and df.fieldtype not in table_fields:
				continue
			visible = all(self.condition_true(c) for c in (section_condition, df.depends_on) if c)
			if visible or not self.get(df.fieldname):
				continue
			if df.fieldtype in table_fields:
				self.set(df.fieldname, [])
			else:
				self.set(df.fieldname, 0 if df.fieldtype in ("Check", "Int", "Float", "Currency", "Percent") else None)

	def condition_true(self, condition):
		"""A depends_on / mandatory_depends_on condition ("eval:..." as written for the form) on this record."""
		condition = (condition or "").strip()
		if not condition:
			return True
		if condition.startswith("eval:"):
			return bool(frappe.safe_eval(js_to_python(condition[5:]), None, {"doc": self}))
		return bool(self.get(condition))  # depends_on can also be a plain fieldname

	def validate_employee_company(self):
		employee = frappe.db.get_value("Employee", self.employee, ["company", "status"], as_dict=True) or {}
		# only when the employee is chosen: an open request whose employee leaves later can still be approved
		if (self.is_new() or self.has_value_changed("employee")) and employee.get("status") != "Active":
			frappe.throw(_("Employee {0} is not Active.").format(self.employee))
		company = employee.get("company")
		if company and company != self.company:
			frappe.throw(_("Employee {0} belongs to company {1}, not {2}.").format(
				self.employee, company, self.company))

	def validate_mandatory_depends_on(self):
		"""The DocType's mandatory_depends_on, on the server (the form checks it only in the browser)."""
		missing = []
		for df in self.meta.fields:
			if not df.mandatory_depends_on or self.get(df.fieldname):
				continue
			if self.condition_true(df.mandatory_depends_on):
				missing.append(_(df.label))
		if missing:
			frappe.throw(_("Mandatory for {0}: {1}").format(
				frappe.bold(self.request_type), ", ".join(missing)), title=_("Missing Fields"))

	def validate_type_checks(self):
		boxes = AT_LEAST_ONE.get(self.request_type)
		if boxes and not any(cint(self.get(b)) for b in boxes):
			frappe.throw(_("{0}: tick at least one of {1}").format(frappe.bold(self.request_type),
				", ".join(_(self.meta.get_label(b)) for b in boxes)))

		if self.request_type in DECLARATION_TYPES and not cint(self.declaration_accepted):
			frappe.throw(_("Please accept the declaration."))

	def validate_type_rules(self):
		if self.request_type == "Visitor Network Access" and self.access_from_date and self.access_to_date:
			days = date_diff(self.access_to_date, self.access_from_date)
			if days < 0:
				frappe.throw(_("Access To Date cannot be before Access From Date."))
			max_days = cint(frappe.db.get_single_value("IT Request Settings", "visitor_max_days")) or 7
			if days > max_days:
				frappe.throw(_("Visitor network access can be given for at most {0} days.").format(max_days))
			if self.access_from_time and self.access_to_time and days == 0 \
					and get_time(self.access_to_time) <= get_time(self.access_from_time):
				frappe.throw(_("Access To Time must be after Access From Time."))

		if self.request_type == "CCTV Request" and self.playback_from_time and self.playback_to_time \
				and get_time(self.playback_to_time) <= get_time(self.playback_from_time):
			frappe.throw(_("Playback To Time must be after Playback From Time."))

		if self.request_type == "Shared Folder Access":
			for row in self.shared_users:
				if not (row.read_access or row.edit_delete_access):
					frappe.throw(_("Shared Users row {0}: tick Read Access or Edit / Delete Access.").format(row.idx))

	def set_workflow_flags(self):
		"""Hidden flags for the workflow conditions configured on each site."""
		self.is_isd = 1 if self.request_type == "Telephone Access" and cint(self.isd_access) else 0
		self.needs_edit_rights = 1 if self.request_type == "Shared Folder Access" and any(
			cint(r.edit_delete_access) for r in self.shared_users) else 0

		levels = frappe.db.get_value("IT Request Type Company",
			{"parent": self.request_type, "parenttype": "IT Request Type", "company": self.company},
			list(APPROVAL_FLAGS), as_dict=True) or {}
		for flag in APPROVAL_FLAGS:
			self.set(flag, cint(levels.get(flag)))

	def validate_it_processing(self):
		"""Processed By and Processed On before the request is Completed (workflow state on the site)."""
		if self.get("workflow_state") == "Completed" and not (self.processed_by and self.processed_on):
			frappe.throw(_("Set Processed By and Processed On (IT Department Use Only) before completing the request."))


def js_to_python(expression):
	"""A depends_on condition as written for the form (JavaScript: &&, ||, !) as Python, for
	frappe.safe_eval. Enough for the simple conditions of this DocType."""
	expression = expression.replace("&&", " and ").replace("||", " or ")
	return re.sub(r"!(?!=)", " not ", expression)


@frappe.whitelist()
def get_declaration_text(request_type):
	"""The declaration shown on the form for this Request Type, from IT Request Settings."""
	if request_type not in DECLARATION_TYPES:
		return ""
	frappe.has_permission("IT Request", "read", throw=True)
	field = "email_declaration_text" if request_type == "Email ID Request" else "undertaking_text"
	return frappe.db.get_single_value("IT Request Settings", field) or ""
