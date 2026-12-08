// Copyright (c) 2026, mesa_safd@hotmail.com and contributors
// For license information, please see license.txt

// Sections per Request Type are shown by depends_on in the JSON; the server checks the mandatory
// fields per type (MANDATORY in it_request.py).
frappe.ui.form.on("IT Request", {
	setup(frm) {
		frm.set_query("request_type", () => ({ filters: { enabled: 1 } }));
		frm.set_query("employee", () => ({
			filters: frm.doc.company ? { company: frm.doc.company, status: "Active" } : { status: "Active" },
		}));
		frm.set_query("copy_access_from", () => ({ filters: { status: "Active" } }));
		frm.set_query("folder_custodian", () => ({ filters: { status: "Active" } }));
		frm.set_query("employee", "shared_users", () => ({ filters: { status: "Active" } }));
		frm.set_query("asset", () => ({ filters: frm.doc.company ? { company: frm.doc.company } : {} }));
	},

	refresh(frm) {
		show_declaration(frm);
	},

	request_type(frm) {
		frm.set_value("declaration_accepted", 0);
		show_declaration(frm);
	},

	company(frm) {
		if (frm.doc.employee && frm.doc.company) {
			frappe.db.get_value("Employee", frm.doc.employee, "company").then(({ message }) => {
				if (message && message.company !== frm.doc.company) frm.set_value("employee", "");
			});
		}
	},
});

function show_declaration(frm) {
	const field = frm.get_field("declaration_text");
	if (!field) return;
	if (!frm.doc.request_type) {
		field.$wrapper.html("");
		return;
	}
	frappe.call({
		method: "omnieast.omnieast.doctype.it_request.it_request.get_declaration_text",
		args: { request_type: frm.doc.request_type },
		callback: (r) => field.$wrapper.html(r.message ? `<div class="ql-editor read-mode">${r.message}</div>` : ""),
	});
}
