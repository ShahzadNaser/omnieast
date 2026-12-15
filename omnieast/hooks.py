app_name = "omnieast"
app_title = "Omnieast"
app_publisher = "Shahzad Naser"
app_description = "Support customization for ERPNext"
app_email = "shahzadnaser1122@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "omnieast",
# 		"logo": "/assets/omnieast/logo.png",
# 		"title": "Omnieast",
# 		"route": "/omnieast",
# 		"has_permission": "omnieast.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = ["omni_theme.bundle.css", "omni_key_fields.bundle.css", "omni_desk_icons.bundle.css", "pop_ups.bundle.css", "search_box.bundle.css", "workspace_look.bundle.css"]
app_include_js = ["phone_rows.bundle.js", "help_link.bundle.js", "breadcrumbs.bundle.js", "desk_nav.bundle.js","riyal_fix.bundle.js", "list_layout_no_autoswitch.bundle.js", "workspace_look.bundle.js"]
# app_include_js = "/assets/omnieast/js/omnieast.js"

# include js, css files in header of web template
# web_include_css = "/assets/omnieast/css/omnieast.css"
# web_include_js = "/assets/omnieast/js/omnieast.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "omnieast/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Payment Request": "public/js/payment_request.js",
    #Project / Cost Center mandatory for Omni East, Cost Center follows the Project
    "Journal Entry": ["public/js/project_cost_center.js", "public/js/journal_entry.js"],
    "Purchase Invoice": ["public/js/project_cost_center.js", "public/js/purchase_invoice.js", "public/js/asset_usage_purchase.js"],
    "Payment Entry": ["public/js/project_cost_center.js", "public/js/payment_entry.js"],
    "Asset": ["public/js/project_cost_center.js", "public/js/asset.js"],
    # ISS-2026-00184: Asset Usage (Office / Project) on fixed-asset purchase rows
    "Purchase Receipt": "public/js/asset_usage_purchase.js",
    # ISS-2026-00109: "Create Resume Duty Request" on the approved leave
    "Leave Application": "public/js/leave_application.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
doctype_tree_js = {"Cost Center": "public/js/cost_center_tree.js"}  # hide the top company line in the tree
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "omnieast/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "omnieast.utils.jinja_methods",
# 	"filters": "omnieast.utils.jinja_filters"
# }

# Boot
# ----

# companies / exemptions for the Project / Cost Center form scripts
extend_bootinfo = [
    "omnieast.overrides.project_mandatory.extend_bootinfo",
    # ISS-2026-00184: Asset Usage switch for the form scripts
    "omnieast.assets.asset.extend_bootinfo",
]

# Installation
# ------------

# before_install = "omnieast.install.before_install"
# after_install = "omnieast.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "omnieast.uninstall.before_uninstall"
# after_uninstall = "omnieast.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "omnieast.utils.before_app_install"
# after_app_install = "omnieast.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "omnieast.utils.before_app_uninstall"
# after_app_uninstall = "omnieast.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "omnieast.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# Account Restriction (Desk): hide accounts, and every entry posted to them, from users of some roles.
# To cover another doctype, add it here; its Account fields are found automatically.
_ACCOUNT_RESTRICTED_DOCTYPES = (
    "Account",
    "GL Entry",
    "Journal Entry",
    "Payment Entry",
    "Purchase Invoice",
    "Cash Payment Voucher",
    "Payment Request",
)

# ISS-2026-00109: employees see only their own Resume Duty Requests, whatever their User Permissions are
permission_query_conditions = {
    "Resume Duty Request": "omnieast.omnieast.doctype.resume_duty_request.resume_duty_request.get_permission_query_conditions",
    # IT Team sees all IT Requests; others their own, as department manager or as assignee
    "IT Request": "omnieast.omnieast.doctype.it_request.it_request.get_permission_query_conditions",
    **{
        doctype: "omnieast.permissions.account_restriction.get_permission_query_conditions"
        for doctype in _ACCOUNT_RESTRICTED_DOCTYPES
    },
}

has_permission = {
    "Resume Duty Request": "omnieast.omnieast.doctype.resume_duty_request.resume_duty_request.has_permission",
    "IT Request": "omnieast.omnieast.doctype.it_request.it_request.has_permission",
    **{
        doctype: "omnieast.permissions.account_restriction.has_permission"
        for doctype in _ACCOUNT_RESTRICTED_DOCTYPES
    },
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
    # live leave balance: a balance adjustment or days paid out move next year's carry-over
    "Leave Adjustment": {
        "on_submit": "omnieast.leave.live_balance.after_balance_document",
        "on_cancel": "omnieast.leave.live_balance.after_balance_document",
    },
    "Leave Encashment": {
        "on_submit": "omnieast.leave.live_balance.after_balance_document",
        "on_cancel": "omnieast.leave.live_balance.after_balance_document",
    },
    "Leave Application": {
        # ISS-2026-00130: weekend inside leave, switched on in HR Settings > Leaves
        "before_validate": "omnieast.overrides.weekend_leave.before_validate",
        "validate": [
            "omnieast.overrides.weekend_leave.validate",
            # Annual Leave: weekends count, public holidays do not
            "omnieast.overrides.annual_leave_days.validate",
        ],
        "on_submit": [
            # Business Trip days count as Present (the Business Travel Request is retired: CPV is made from the leave)
            "omnieast.overrides.business_trip_attendance.mark_present",
            "omnieast.overrides.weekend_leave.on_submit",
            "omnieast.overrides.annual_leave_days.on_submit",
        ],
    },
    "HR Settings": {
        "validate": "omnieast.overrides.weekend_leave.validate_hr_settings",
    },
    #fetch blank Project / Cost Center from the linked document, then both are mandatory on save
    "Journal Entry": {
        "before_validate": "omnieast.overrides.journal_entry.before_validate",
        "validate": "omnieast.overrides.project_mandatory.validate_journal_entry",
        "on_submit": "omnieast.overrides.journal_entry.on_submit",
        "on_cancel": "omnieast.overrides.journal_entry.on_cancel",
    },
    "Purchase Invoice": {
        "before_validate": [
            "omnieast.overrides.purchase_invoice.before_validate",
            # ISS-2026-00184: blank fixed-asset rows take the header Asset Usage
            "omnieast.assets.purchase.fill_row_usage",
        ],
        "validate": [
            "omnieast.overrides.project_mandatory.validate_purchase_invoice",
            # ISS-2026-00184: Project rows debit the Project row's Fixed Asset / CWIP account
            "omnieast.assets.purchase.validate_purchase",
        ],
    },
    "Purchase Receipt": {
        "before_validate": "omnieast.assets.purchase.fill_row_usage",
        "validate": "omnieast.assets.purchase.validate_purchase",
    },
    "Payment Entry": {
        "before_validate": "omnieast.overrides.payment_entry.before_validate",
        "validate": "omnieast.overrides.project_mandatory.validate_payment_entry",
    },
    "Sales Invoice": {
        "validate": "omnieast.overrides.house_account.validate",
        "before_submit": "omnieast.overrides.project_mandatory.validate_project",
    },
    "Expense Claim": {
        "before_submit": "omnieast.overrides.project_mandatory.validate_project",
    },
    "Asset": {
        "before_validate": [
            "omnieast.overrides.asset.before_validate",
            # ISS-2026-00184: a draft from a purchase takes the purchase row's Asset Usage
            "omnieast.assets.asset.before_validate",
        ],
        "validate": [
            "omnieast.overrides.project_mandatory.validate_asset",
            "omnieast.assets.asset.validate_asset_usage",
        ],
        "before_update_after_submit": "omnieast.assets.asset.before_update_after_submit",
        "on_update_after_submit": "omnieast.assets.asset.on_usage_change",
    },
    "GL Entry": {
        "before_insert": "omnieast.overrides.gl_entry.before_insert",
    },
    # Account Restriction: a sub-account added, moved, renamed or deleted changes what a rule hides
    "Account": {
        "after_insert": "omnieast.permissions.account_restriction.clear_cache",
        "on_update": "omnieast.permissions.account_restriction.clear_cache",
        "on_trash": "omnieast.permissions.account_restriction.clear_cache",
        "after_rename": "omnieast.permissions.account_restriction.clear_cache",
    },
	# "*": {
	# 	"on_update": "method",
	# 	"on_cancel": "method",
	# 	"on_trash": "method"
	# }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
    "daily": [
        "omnieast.security.auto_disable.run",
        # ISS-2026-00139: contract-end and probation-end approvals, 2 months and 1 month before
        "omnieast.omnieast.doctype.employee_contract_review.employee_contract_review.send_reminders",
        # ISS-2026-00109: leave ended, no Resume Duty Request yet
        "omnieast.overrides.resume_duty.send_resume_duty_reminders",
    ],
    "daily_long": [
        "omnieast.scheduled_tasks.update_narration_in_gle.update_narration_in_gl_entry", "omnieast.leave.live_balance.open_next_year",
    ],
    "cron": {
        "*/10 * * * *": [
            "omnieast.api.attendance.sync_att_time"
        ],
        # Related Party Balances: the report to Finance as Excel, every morning
        "30 7 * * *": [
            "omnieast.omnieast.doctype.related_party_mapping.related_party_mapping.send_daily_email"
        ],
    }
	# "all": [
	# 	"omnieast.tasks.all"
	# ],
	# "daily": [
	# 	"omnieast.tasks.daily"
	# ],
	# "hourly": [
	# 	"omnieast.tasks.hourly"
	# ],
	# "weekly": [
	# 	"omnieast.tasks.weekly"
	# ],
	# "monthly": [
	# 	"omnieast.tasks.monthly"
	# ],
}

fixtures = [
    {
        "doctype": "Custom Field",
        "filters": [[
            "name",
            "in",
            [
                "Project-total_indirect_cost",
                "Sales Invoice-due_date_change_reason",
                # ISS-2026-00109: Leave Application > Vacation Details
                "Leave Application-custom_vacation_details_section",
                "Leave Application-custom_is_vacation_leave",
                "Leave Application-custom_request_advance_salary",
                "Leave Application-custom_column_break_vacation",
                "Leave Application-custom_exit_reentry_visa_paid_by",
                "Leave Application-custom_flight_ticket_paid_by",
                # ISS-2026-00184: Office / Project asset accounts
                "Accounts Settings-custom_enable_asset_usage_accounts",
                "Asset Category Account-custom_asset_usage",
                "Asset-custom_asset_usage",
                "Purchase Invoice-custom_asset_usage",
                "Purchase Invoice Item-custom_asset_usage",
                "Purchase Receipt-custom_asset_usage",
                "Purchase Receipt Item-custom_asset_usage",
            ],
        ]],
    },
    {
        "doctype": "Property Setter",
        "filters": [[
            "name",
            "in",
            [
                # Issue Type is mandatory on every Issue (the types themselves are kept in Desk)
                "Issue-issue_type-reqd",
            ],
        ]],
    },
]

# Testing
# -------

# before_tests = "omnieast.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
extend_doctype_class = {
    # live leave balance (Annual Leave): a balance added, changed or cancelled moves next year's carry-over
    "Leave Allocation": "omnieast.overrides.live_leave_balance.LeaveAllocationLiveBalanceMixin",
	"Job Requisition": "omnieast.overrides.job_requisition.CustomJobRequisitionMixin",
    "Workspace Sidebar": "omnieast.overrides.workspace_sidebar.CustomWorkspaceSidebar",
    "Project": "omnieast.overrides.project.CustomProjectMixin",
    # ISS-2026-00130: Resume Duty Request on return from leave
    "Leave Application": ["omnieast.overrides.resume_duty.LeaveApplicationResumeDutyMixin", "omnieast.overrides.live_leave_balance.LeaveApplicationLiveBalanceMixin"],
    # ported from JawaHR (jawaerp v14): book deferral up to Process posting_date, not month-end
    "Process Deferred Accounting": "omnieast.overrides.process_deferred_accounting.ProcessDeferredAccountingMixin",
    # ISS-2026-00184: Office / Project asset accounts (omnieast/assets/)
    "Asset Category": "omnieast.assets.asset_category.AssetCategoryUsageMixin",
    "Asset": "omnieast.assets.asset.AssetUsageMixin",
    "Asset Value Adjustment": "omnieast.assets.asset_documents.AssetValueAdjustmentUsageMixin",
    "Asset Repair": "omnieast.assets.asset_documents.AssetRepairUsageMixin",
    "Asset Capitalization": "omnieast.assets.asset_documents.AssetCapitalizationUsageMixin",
}

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	"hrms.hr.doctype.leave_application.leave_application.get_leave_details": "omnieast.overrided_whitelisted.leave_application.get_leave_details",
	# ISS-2026-00130: the form's leave-day count includes the weekend while the HR Settings switch is on
	"hrms.hr.doctype.leave_application.leave_application.get_number_of_leave_days": "omnieast.overrided_whitelisted.leave_application.get_number_of_leave_days",
	# User > Impersonate: no email / bell notification to the user, Administrator cannot be impersonated
	"frappe.core.doctype.user.user.impersonate": "omnieast.overrided_whitelisted.user.impersonate",
	# ISS-2026-00184: Asset > Create > Depreciation Entry with the asset's Office / Project accounts
	"erpnext.assets.doctype.asset.asset.make_journal_entry": "omnieast.assets.asset.make_journal_entry",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "omnieast.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# ISS-2026-00184: the asset account patches are applied here, once per process (not from an import in this
# file: hooks come from the Redis cache in production, so this file may never be imported in a worker).
# bench console / execute: call omnieast.assets.patches.apply() first.
before_request = ["omnieast.assets.patches.apply"]
# after_request = ["omnieast.utils.after_request"]

# Job Events
# ----------
before_job = ["omnieast.assets.patches.apply"]
# after_job = ["omnieast.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"omnieast.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# ZATCA: zatca_erpgulf 3.0.1 sends the invoice due date as the supply date (cbc:ActualDeliveryDate),
# so an invoice with payment terms tells ZATCA the supply happened on the due date (P36).
# The override below makes it the posting date on every path that builds the XML.
import omnieast.overrides.zatca_overrides  # noqa: E402,F401
