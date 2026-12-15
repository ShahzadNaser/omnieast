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
		// IT Team (write on the IT Department Use Only fields) can assign or reassign an approved request
		if (frm.doc.docstatus === 1 && frm.perm[1] && frm.perm[1].write) {
			frm.add_custom_button(frm.doc.assigned_to ? __("Reassign") : __("Assign IT Member"), () =>
				pick_it_member(frm, (user) =>
					frappe
						.call({
							method: `${METHOD_PATH}.set_assignee`,
							args: { name: frm.doc.name, user },
							freeze: true,
						})
						.then(() => frm.reload_doc())
				)
			);
		}
	},

	// The IT Manager picks the IT Team member on the action that leads to
	// IT Request Settings > Assign On Workflow State.
	before_workflow_action(frm) {
		return frappe
			.call({
				method: `${METHOD_PATH}.get_assign_dialog_data`,
				args: { name: frm.doc.name, action: frm.selected_workflow_action },
			})
			.then(({ message }) => {
				if (!message || !message.ask) return;
				frappe.dom.unfreeze(); // the workflow freezes the page before this event
				return new Promise((resolve, reject) => {
					pick_it_member(
						frm,
						(user) =>
							frappe
								.call({
									method: `${METHOD_PATH}.set_assignee`,
									args: { name: frm.doc.name, user },
								})
								.then(() => {
									frm.doc.assigned_to = user;
									frappe.dom.freeze();
									resolve();
								}, reject),
						reject,
						message.users
					);
				});
			});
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

const METHOD_PATH = "omnieast.omnieast.doctype.it_request.it_request";

// Dialog to choose an IT Team member; calls on_pick(user), or on_cancel() if closed without choosing.
function pick_it_member(frm, on_pick, on_cancel, users) {
	const show = (users) => {
		if (!users.length) {
			frappe.msgprint(__("No enabled user has the IT Team role (IT Request Settings)."));
			on_cancel && on_cancel();
			return;
		}
		let picked = false;
		const d = new frappe.ui.Dialog({
			title: __("Assign to IT Team Member"),
			fields: [
				{
					fieldname: "user",
					fieldtype: "Select",
					label: __("IT Team Member"),
					reqd: 1,
					options: users.map((u) => ({ value: u.name, label: u.full_name || u.name })),
					default: frm.doc.assigned_to || "",
				},
			],
			primary_action_label: __("Assign"),
			primary_action(values) {
				picked = true;
				d.hide();
				on_pick(values.user);
			},
		});
		d.onhide = () => !picked && on_cancel && on_cancel();
		d.show();
	};
	if (users) return show(users);
	frappe.call({ method: `${METHOD_PATH}.get_it_team_members` }).then(({ message }) => show(message || []));
}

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
