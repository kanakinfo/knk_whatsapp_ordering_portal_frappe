app_name = "knk_whatsapp_ordering_portal_frappe"
app_title = "WA Order"
app_publisher = "Your Company"
app_description = "Turns dealer WhatsApp messages into validated ERPNext Sales Orders"
app_email = "dev@yourcompany.com"
app_license = "MIT"
required_apps = ["erpnext"]

# Custom fields added to stock ERPNext doctypes (Item.dealer_aliases, and the
# WhatsApp traceability fields on Sales Order) are created here.
after_install = "knk_whatsapp_ordering_portal_frappe.install.after_install"
after_migrate = "knk_whatsapp_ordering_portal_frappe.install.after_install"
before_uninstall = "knk_whatsapp_ordering_portal_frappe.install.before_uninstall"

app_include_js = []
app_include_css = []

# v16: the desktop app icon is driven by this hook. Harmless on v15, which
# ignores hooks it does not know.
add_to_apps_screen = [
    {
        "name": "knk_whatsapp_ordering_portal_frappe",
        "logo": "/assets/knk_whatsapp_ordering_portal_frappe/images/logo.svg",
        "title": "WhatsApp Orders",
        "route": "/app/whatsapp-orders",
        "has_permission": "knk_whatsapp_ordering_portal_frappe.api.has_app_permission",
    }
]

doctype_js = {
    "Item": "public/js/item.js",
}

doc_events = {
    "Delivery Note": {
        "on_submit": "knk_whatsapp_ordering_portal_frappe.notify.on_delivery_note_submit",
    },
    "Sales Invoice": {
        "on_submit": "knk_whatsapp_ordering_portal_frappe.notify.on_sales_invoice_submit",
    },
    "Payment Entry": {
        "on_submit": "knk_whatsapp_ordering_portal_frappe.notify.on_payment_entry_submit",
    },
    "Sales Order": {
        "on_submit": "knk_whatsapp_ordering_portal_frappe.notify.on_sales_order_submit",
    },
}

scheduler_events = {
    "daily": [
        # Tidy stale drafts so the review queue reflects real work.
        "knk_whatsapp_ordering_portal_frappe.api.expire_stale_orders",
        # Nudge dealers whose bills are past due.
        "knk_whatsapp_ordering_portal_frappe.notify.overdue_payment_reminders",
    ],
}

# Let the agent's dedicated user hit the whitelisted endpoints.
override_whitelisted_methods = {}

fixtures = []
