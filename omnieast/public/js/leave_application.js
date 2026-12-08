// ISS-2026-00109: the approved vacation leave asks for its Resume Duty Request
// Back-to-back leaves share one request: the button opens the one already made for any of them.
frappe.ui.form.on("Leave Application", {
	async refresh(frm) {
		const doc = frm.doc;
		if (
			doc.docstatus !== 1 ||
			doc.status !== "Approved" ||
			doc.custom_resume_duty_request ||
			!frappe.model.can_create("Resume Duty Request")
		) {
			return;
		}

		const { message } = await frappe.call({
			method: "omnieast.omnieast.doctype.resume_duty_request.resume_duty_request.get_resume_request_for_leave",
			args: { leave_application: doc.name },
		});
		if (!message || !message.required || frm.doc.name !== doc.name) return;

		if (message.existing) {
			frm.add_custom_button(__("Open Resume Duty Request"), () => {
				frappe.set_route("Form", "Resume Duty Request", message.existing);
			});
			return;
		}

		frm.add_custom_button(__("Create Resume Duty Request"), () => {
			frappe.new_doc("Resume Duty Request", { leave_application: doc.name, employee: doc.employee });
		});
	},
});
