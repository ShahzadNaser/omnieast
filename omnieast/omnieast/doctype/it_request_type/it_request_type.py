# Copyright (c) 2026, mesa_safd@hotmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class ITRequestType(Document):
	def validate(self):
		seen = set()
		for row in self.companies:
			if row.company in seen:
				frappe.throw(_("Company {0} is listed twice.").format(row.company))
			seen.add(row.company)
