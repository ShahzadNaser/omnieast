"""Account Restriction on the local copy of Omni East data.

Run:  bench --site omnieast.local run-tests --module omnieast.permissions.test_account_restriction
Users, role, rule and accounts are created inside the test transaction and rolled back at the end.
"""

import time

import frappe
from frappe.tests import IntegrationTestCase

from omnieast.permissions import account_restriction as ar

TAG = "ACR Test"
RESTRICTED_USER = "acr-restricted@example.com"
CONTROL_USER = "acr-control@example.com"
ROLE = f"{TAG} Hide Salaries"
BASE_ROLES = ["Accounts User"]


def salary_groups():
	return frappe.get_all("Account", filters={"account_number": "61100"}, pluck="name")


class TestAccountRestriction(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		frappe.get_doc({"doctype": "Role", "role_name": ROLE, "desk_access": 1}).insert(
			ignore_if_duplicate=True
		)
		for email, extra in ((RESTRICTED_USER, [ROLE]), (CONTROL_USER, [])):
			if not frappe.db.exists("User", email):
				frappe.get_doc(
					{
						"doctype": "User",
						"email": email,
						"first_name": email.split("@")[0],
						"send_welcome_email": 0,
						"roles": [{"role": r} for r in BASE_ROLES + extra],
					}
				).insert(ignore_permissions=True)

		cls.groups = salary_groups()
		assert len(cls.groups) == 2, cls.groups
		cls.rule = frappe.get_doc(
			{
				"doctype": "Account Restriction",
				"title": f"{TAG} Salaries & Benefits",
				"enabled": 1,
				"include_child_accounts": 1,
				"accounts": [{"account": g} for g in cls.groups],
				"roles": [{"role": ROLE}],
			}
		).insert(ignore_permissions=True)
		cls.hidden = set(ar.get_hidden_accounts(RESTRICTED_USER))

		gle = frappe.qb.DocType("GL Entry")
		rows = (
			frappe.qb.from_(gle)
			.select(gle.voucher_type, gle.voucher_no)
			.where(gle.account.isin(list(cls.hidden)))
			.where(gle.is_cancelled == 0)
			.distinct()
		).run(as_dict=True)
		cls.posted_salary_je = [r.voucher_no for r in rows if r.voucher_type == "Journal Entry"]
		# every Journal Entry with a salary line, drafts and cancelled ones included
		cls.salary_je = frappe.get_all(
			"Journal Entry Account",
			filters={"account": ["in", list(cls.hidden)]},
			pluck="parent",
			distinct=True,
		)
		cls.salary_pi = [r.voucher_no for r in rows if r.voucher_type == "Purchase Invoice"]
		cls.salary_pr = frappe.get_all(
			"Payment Request Item",
			filters={"account": ["in", list(cls.hidden)]},
			pluck="parent",
			distinct=True,
		)

	@classmethod
	def tearDownClass(cls):
		frappe.set_user("Administrator")
		super().tearDownClass()

	def as_user(self, user, func, *args, **kwargs):
		frappe.set_user(user)
		try:
			return func(*args, **kwargs)
		finally:
			frappe.set_user("Administrator")

	def visible(self, user, doctype, names):
		return self.as_user(
			user,
			frappe.get_list,
			doctype,
			filters={"name": ["in", list(names)]},
			pluck="name",
			limit_page_length=0,
		)

	# --- rule ---------------------------------------------------------------------------------------------

	def test_01_rule_expands_children(self):
		self.assertEqual(len(self.hidden), 2 + 2 * 24)  # the two groups and their 24 + 24 sub-accounts
		self.assertEqual(ar.get_hidden_accounts(CONTROL_USER), ())
		self.assertEqual(ar.get_hidden_accounts("Administrator"), ())
		print(
			f"\nRULE hides {len(self.hidden)} accounts; data: {len(self.salary_je)} JEs with salary lines "
			f"({len(self.posted_salary_je)} posted), {len(self.salary_pi)} PIs, {len(self.salary_pr)} PRs"
		)

	def test_02_protected_roles_refused(self):
		doc = frappe.copy_doc(self.rule)
		doc.title = f"{TAG} bad"
		doc.set("roles", [{"role": "System Manager"}])
		self.assertRaises(frappe.ValidationError, doc.insert)
		frappe.clear_last_message()

	# --- accounts -----------------------------------------------------------------------------------------

	def test_03_account_list_and_search(self):
		restricted = self.visible(RESTRICTED_USER, "Account", self.hidden)
		control = self.visible(CONTROL_USER, "Account", self.hidden)
		print(f"\nACCOUNT list: restricted {len(restricted)}, control {len(control)} of {len(self.hidden)}")
		self.assertEqual(restricted, [])
		self.assertEqual(len(control), len(self.hidden))

		from erpnext.controllers.queries import get_account_list
		from frappe.desk.search import search_link

		for user, expected_empty in ((RESTRICTED_USER, True), (CONTROL_USER, False)):
			frappe.set_user(user)
			try:
				found = search_link("Account", "Basic Salaries", page_length=50)
				listed = get_account_list("Account", "Basic Salaries", "name", 0, 50, {})
			finally:
				frappe.set_user("Administrator")
			names = {r["value"] for r in found} | {r[0] for r in listed}
			hits = names & self.hidden
			print(f"SEARCH 'Basic Salaries' as {user}: {len(hits)} hidden account(s) offered")
			self.assertEqual(not hits, expected_empty)

	def test_04_account_tree(self):
		from erpnext.accounts.utils import get_children

		for group in self.groups:
			parent, company = frappe.db.get_value("Account", group, ["parent_account", "company"])
			restricted = self.as_user(RESTRICTED_USER, get_children, "Account", parent, company)
			control = self.as_user(CONTROL_USER, get_children, "Account", parent, company)
			print(f"\nTREE under {parent}: restricted {len(restricted)} nodes, control {len(control)} nodes")
			self.assertNotIn(group, [n["value"] for n in restricted])
			self.assertIn(group, [n["value"] for n in control])

	# --- documents ----------------------------------------------------------------------------------------

	def test_05_journal_entries(self):
		restricted = self.visible(RESTRICTED_USER, "Journal Entry", self.salary_je)
		control = self.visible(CONTROL_USER, "Journal Entry", self.salary_je)
		print(
			f"\nJE list: restricted {len(restricted)}, control {len(control)} of {len(self.salary_je)} salary JEs"
		)
		self.assertEqual(restricted, [])
		self.assertEqual(len(control), len(self.salary_je))

		total_restricted = self.as_user(RESTRICTED_USER, frappe.db.count, "Journal Entry")
		total_control = frappe.db.count("Journal Entry")
		count_restricted = self.as_user(
			RESTRICTED_USER, lambda: len(frappe.get_list("Journal Entry", pluck="name", limit_page_length=0))
		)
		count_control = self.as_user(
			CONTROL_USER, lambda: len(frappe.get_list("Journal Entry", pluck="name", limit_page_length=0))
		)
		print(
			f"JE count: restricted {count_restricted}, control {count_control} (table {total_control}, {total_restricted})"
		)
		self.assertEqual(count_control - count_restricted, len(self.salary_je))

	def test_06_open_by_url(self):
		salary = frappe.get_doc("Journal Entry", self.posted_salary_je[0])
		other = frappe.get_all(
			"Journal Entry",
			filters={"name": ["not in", self.salary_je], "docstatus": 1},
			pluck="name",
			limit=1,
		)[0]
		self.assertFalse(frappe.has_permission("Journal Entry", "read", doc=salary, user=RESTRICTED_USER))
		self.assertFalse(frappe.has_permission("Journal Entry", "print", doc=salary, user=RESTRICTED_USER))
		self.assertTrue(frappe.has_permission("Journal Entry", "read", doc=salary, user=CONTROL_USER))
		self.assertTrue(frappe.has_permission("Journal Entry", "read", doc=other, user=RESTRICTED_USER))
		self.assertFalse(
			frappe.has_permission("Account", "read", doc=sorted(self.hidden)[0], user=RESTRICTED_USER)
		)

		# the API path used by the form (frappe.desk.form.load.getdoc)
		from frappe.desk.form.load import getdoc

		frappe.set_user(RESTRICTED_USER)
		try:
			self.assertRaises(frappe.PermissionError, getdoc, "Journal Entry", salary.name)
		finally:
			frappe.set_user("Administrator")
			frappe.clear_last_message()
		print(
			f"\nOPEN {salary.name}: restricted denied (read, print, getdoc); control allowed; {other} (no salary) allowed"
		)

	def test_07_gl_entry_whole_voucher(self):
		voucher = self.posted_salary_je[0]
		lines = frappe.get_all("GL Entry", filters={"voucher_no": voucher}, fields=["name", "account"])
		other_side = [line for line in lines if line.account not in self.hidden]
		restricted = self.visible(RESTRICTED_USER, "GL Entry", [line.name for line in lines])
		control = self.visible(CONTROL_USER, "GL Entry", [line.name for line in lines])
		print(
			f"\nGL {voucher}: {len(lines)} lines ({len(other_side)} not salary); restricted sees {len(restricted)}, control {len(control)}"
		)
		self.assertEqual(restricted, [])
		self.assertEqual(len(control), len(lines))
		self.assertTrue(other_side)  # the bank / payable side is hidden too
		self.assertFalse(
			frappe.has_permission("GL Entry", "read", doc=other_side[0].name, user=RESTRICTED_USER)
		)

	def test_08_purchase_invoice_and_payment_request(self):
		for doctype, names in (("Purchase Invoice", self.salary_pi), ("Payment Request", self.salary_pr)):
			restricted = self.visible(RESTRICTED_USER, doctype, names)
			control = self.visible(CONTROL_USER, doctype, names)
			print(
				f"\n{doctype}: restricted {len(restricted)}, control {len(control)} of {len(names)} with salary lines"
			)
			self.assertEqual(restricted, [])
			self.assertTrue(control)

	def test_09_payment_entry_and_cash_payment_voucher(self):
		# lists run with the condition (no salary data on this copy)
		for doctype in ("Payment Entry", "Cash Payment Voucher"):
			self.as_user(RESTRICTED_USER, frappe.get_list, doctype, limit_page_length=5)
			print(
				f"\n{doctype} condition: {ar.get_permission_query_conditions(RESTRICTED_USER, doctype)[:160]}…"
			)

		pe = frappe.new_doc("Payment Entry")
		pe.paid_to = sorted(self.hidden)[1]
		self.assertFalse(ar.has_permission(pe, "read", RESTRICTED_USER))
		cpv = frappe.new_doc("Cash Payment Voucher")
		cpv.append("cash_payment_voucher_account", {"ledger_account": sorted(self.hidden)[1]})
		self.assertFalse(ar.has_permission(cpv, "read", RESTRICTED_USER))
		self.assertTrue(ar.has_permission(cpv, "read", CONTROL_USER))

	def test_10_report_builder_and_export_path(self):
		"""List view, Report Builder (with child columns) and export all go through reportview."""
		from frappe.desk.reportview import execute

		for user in (RESTRICTED_USER, CONTROL_USER):
			frappe.set_user(user)
			try:
				rows = execute(
					"Journal Entry",
					fields=["`tabJournal Entry`.`name`", "`tabJournal Entry Account`.`account`"],
					filters=[["Journal Entry Account", "account", "in", list(self.hidden)]],
					limit_page_length=0,
				)
			finally:
				frappe.set_user("Administrator")
			print(f"\nREPORT BUILDER JE + account lines on hidden accounts, as {user}: {len(rows)} rows")
			if user == RESTRICTED_USER:
				self.assertEqual(rows, [])
			else:
				self.assertTrue(rows)

	def test_11_new_sub_account_hidden_at_once(self):
		group = self.groups[0]
		company = frappe.db.get_value("Account", group, "company")
		account = frappe.get_doc(
			{
				"doctype": "Account",
				"account_name": f"{TAG} New Allowance",
				"account_number": "61199",
				"parent_account": group,
				"company": company,
				"is_group": 0,
			}
		).insert(ignore_permissions=True)
		self.assertIn(account.name, ar.get_hidden_accounts(RESTRICTED_USER))
		self.assertEqual(self.visible(RESTRICTED_USER, "Account", [account.name]), [])
		print(f"\nNEW sub-account {account.name}: hidden at once")

	def test_12_timing(self):
		def gl_count():
			return len(frappe.get_list("GL Entry", pluck="name", limit_page_length=0))

		results = {}
		for user in (CONTROL_USER, RESTRICTED_USER):
			start = time.perf_counter()
			count = self.as_user(user, gl_count)
			results[user] = (count, time.perf_counter() - start)
		print(
			"\nTIMING GL Entry full list: "
			+ ", ".join(f"{u.split('@')[0]} {c} rows in {s * 1000:.0f} ms" for u, (c, s) in results.items())
		)

	def test_13_role_removed_and_rule_disabled(self):
		user = frappe.get_doc("User", RESTRICTED_USER)
		user.remove_roles(ROLE)
		frappe.clear_cache(user=RESTRICTED_USER)
		self.assertEqual(ar.get_hidden_accounts(RESTRICTED_USER), ())
		self.assertEqual(
			len(self.visible(RESTRICTED_USER, "Journal Entry", self.salary_je)), len(self.salary_je)
		)
		user.add_roles(ROLE)
		frappe.clear_cache(user=RESTRICTED_USER)
		self.assertTrue(ar.get_hidden_accounts(RESTRICTED_USER))

		rule = frappe.get_doc("Account Restriction", self.rule.name)
		rule.enabled = 0
		rule.save(ignore_permissions=True)
		self.assertEqual(ar.get_hidden_accounts(RESTRICTED_USER), ())
		rule.enabled = 1
		rule.save(ignore_permissions=True)
		self.assertTrue(ar.get_hidden_accounts(RESTRICTED_USER))
		print("\nROLE removed / rule disabled: everything visible again; restored")

	def test_14_masters_unaffected(self):
		for doctype in ("Company", "Mode of Payment", "Supplier"):
			restricted = self.as_user(
				RESTRICTED_USER, frappe.get_list, doctype, pluck="name", limit_page_length=0
			)
			control = self.as_user(CONTROL_USER, frappe.get_list, doctype, pluck="name", limit_page_length=0)
			self.assertEqual(sorted(restricted), sorted(control))
		print("\nMASTERS Company / Mode of Payment / Supplier: same for both users")

	def test_15_except_accounts(self):
		group = self.groups[0]
		lft, rgt = frappe.db.get_value("Account", group, ["lft", "rgt"])
		children = frappe.get_all(
			"Account",
			filters={"lft": [">", lft], "rgt": ["<", rgt], "is_group": 0},
			pluck="name",
			order_by="lft",
		)
		self.assertTrue(len(children) >= 2, children)
		excepted, still_hidden = children[0], children[1]

		rule = frappe.get_doc("Account Restriction", self.rule.name)
		rule.append("except_accounts", {"account": excepted})
		rule.save(ignore_permissions=True)
		try:
			hidden = set(ar.get_hidden_accounts(RESTRICTED_USER))
			self.assertNotIn(excepted, hidden)
			self.assertIn(still_hidden, hidden)
			self.assertIn(group, hidden)
			self.assertEqual(self.visible(RESTRICTED_USER, "Account", [excepted]), [excepted])
			self.assertEqual(self.visible(RESTRICTED_USER, "Account", [still_hidden]), [])

			# an invoice row on the excepted account is allowed; one on a hidden sibling is not
			def pi(account):
				return frappe.get_doc(
					{"doctype": "Purchase Invoice", "items": [{"item_code": "x", "expense_account": account}]}
				)

			self.assertTrue(ar.has_permission(pi(excepted), "create", RESTRICTED_USER))
			self.assertFalse(ar.has_permission(pi(still_hidden), "create", RESTRICTED_USER))

			# Journal Entries that post only to the excepted account become visible
			only_excepted = [
				je
				for je in frappe.get_all(
					"Journal Entry Account", filters={"account": excepted}, pluck="parent", distinct=True
				)
				if not frappe.db.exists(
					"Journal Entry Account",
					{"parent": je, "account": ["in", list(hidden)]},
				)
			]
			if only_excepted:
				self.assertEqual(
					sorted(self.visible(RESTRICTED_USER, "Journal Entry", only_excepted)), sorted(only_excepted)
				)
			print(f"\nEXCEPT {excepted}: visible ({len(only_excepted)} JE); {still_hidden} still hidden")

			# an Except account outside the rule is refused
			outside = frappe.get_all("Account", filters={"lft": ["<", lft], "is_group": 0}, pluck="name", limit=1)
			rule.append("except_accounts", {"account": outside[0]})
			self.assertRaises(frappe.ValidationError, rule.save, ignore_permissions=True)
		finally:
			rule = frappe.get_doc("Account Restriction", self.rule.name)
			rule.set("except_accounts", [])
			rule.save(ignore_permissions=True)
		self.assertIn(excepted, ar.get_hidden_accounts(RESTRICTED_USER))
