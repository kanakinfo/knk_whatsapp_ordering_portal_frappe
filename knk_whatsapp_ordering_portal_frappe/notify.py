"""Tell the dealer when something happens to their order.

Hooked to document submits. Everything runs in a background job: a WhatsApp
send must never slow down a Delivery Note submit, and must never roll one back
because a message failed.

Outside the 24-hour service window only an approved template delivers, so the
agent decides the route and reports which one it used. See TEMPLATES below for
the ones to get approved.
"""
import frappe
from frappe.utils import flt, getdate

from knk_whatsapp_ordering_portal_frappe.utils import get_settings

# Templates to create and get approved in Meta. The agent falls back to these
# when the dealer has not messaged in 24 hours.
TEMPLATES = {
    "dispatch": "order_dispatched",
    "invoice": "invoice_ready",
    "payment": "payment_received",
}


def _enabled(settings, field):
    return bool(settings.get(field))


def _dealer_phone(customer):
    """First WhatsApp number on file for a customer."""
    row = frappe.db.get_value(
        "Customer", customer, ["mobile_no", "wa_additional_numbers"], as_dict=True)
    if not row:
        return None
    for candidate in [row.mobile_no] + (row.wa_additional_numbers or "").splitlines():
        digits = "".join(ch for ch in (candidate or "") if ch.isdigit())
        if len(digits) >= 10:
            return digits if len(digits) > 10 else "91" + digits
    return None


def _post(event, payload):
    """Hand the event to the agent. Best effort, never raises."""
    settings = get_settings()
    if not settings.agent_url:
        return
    try:
        import requests

        token = settings.get_password("agent_token", raise_exception=False)
        r = requests.post(
            settings.agent_url.rstrip("/") + "/api/dealer-event",
            json={"event": event, **payload},
            headers={"X-Agent-Token": token or ""},
            timeout=20,
        )
        if r.status_code >= 400:
            frappe.log_error(f"{event} notify failed {r.status_code}: "
                             f"{r.text[:300]}", "WhatsApp notify")
    except Exception:
        frappe.log_error(frappe.get_traceback(), f"WhatsApp notify: {event}")


def _queue(event, payload):
    frappe.enqueue(
        "knk_whatsapp_ordering_portal_frappe.notify._post",
        queue="short", event=event, payload=payload,
        enqueue_after_commit=True,   # nothing sent if the submit rolls back
    )


# ------------------------------------------------------------ doc events

def on_delivery_note_submit(doc, method=None):
    settings = get_settings()
    if not _enabled(settings, "notify_on_dispatch"):
        return
    phone = _dealer_phone(doc.customer)
    if not phone:
        return

    orders = sorted({i.against_sales_order for i in doc.items
                     if i.get("against_sales_order")})
    _queue("dispatch", {
        "to": phone,
        "customer": doc.customer,
        "customer_name": doc.customer_name or doc.customer,
        "delivery_note": doc.name,
        "orders": orders,
        "date": str(doc.posting_date) if doc.posting_date else None,
        "vehicle_no": doc.get("vehicle_no"),
        "lr_no": doc.get("lr_no"),
        "transporter": doc.get("transporter_name"),
        "items": [{"item_name": i.item_name, "qty": flt(i.qty), "uom": i.uom}
                  for i in doc.items],
        "template": TEMPLATES["dispatch"],
    })


def on_sales_invoice_submit(doc, method=None):
    settings = get_settings()
    if not _enabled(settings, "notify_on_invoice"):
        return
    phone = _dealer_phone(doc.customer)
    if not phone:
        return
    _queue("invoice", {
        "to": phone,
        "customer": doc.customer,
        "customer_name": doc.customer_name or doc.customer,
        "invoice": doc.name,
        "date": str(doc.posting_date) if doc.posting_date else None,
        "due_date": str(doc.due_date) if doc.due_date else None,
        "total": flt(doc.grand_total),
        "outstanding": flt(doc.outstanding_amount),
        "currency": doc.currency,
        # The agent fetches the PDF itself, so the bill arrives as an
        # attachment rather than as a line of text.
        "attach_pdf": bool(settings.get("attach_invoice_pdf")),
        "template": TEMPLATES["invoice"],
    })


def on_payment_entry_submit(doc, method=None):
    settings = get_settings()
    if not _enabled(settings, "notify_on_payment"):
        return
    if doc.party_type != "Customer" or not doc.party:
        return
    phone = _dealer_phone(doc.party)
    if not phone:
        return

    outstanding = sum(flt(r.outstanding_amount) for r in frappe.get_all(
        "Sales Invoice",
        filters={"customer": doc.party, "docstatus": 1,
                 "outstanding_amount": [">", 0]},
        fields=["outstanding_amount"]))

    _queue("payment", {
        "to": phone,
        "customer": doc.party,
        "customer_name": frappe.db.get_value("Customer", doc.party,
                                             "customer_name") or doc.party,
        "payment": doc.name,
        "amount": flt(doc.paid_amount),
        "date": str(doc.posting_date) if doc.posting_date else None,
        "balance": outstanding,
        "currency": doc.paid_to_account_currency or "INR",
        "template": TEMPLATES["payment"],
    })


def on_sales_order_submit(doc, method=None):
    """Confirm an order the sales team raised, not one the agent auto-posted.

    An order that came in over WhatsApp was already confirmed by its reply;
    sending a second message for it is noise the dealer pays attention to
    less each time.
    """
    settings = get_settings()
    if not _enabled(settings, "notify_on_order_confirm"):
        return
    if doc.get("wa_order_ref"):
        return
    phone = _dealer_phone(doc.customer)
    if not phone:
        return
    _queue("order_confirmed", {
        "to": phone,
        "customer": doc.customer,
        "customer_name": doc.customer_name or doc.customer,
        "order": doc.name,
        "total": flt(doc.grand_total),
        "currency": doc.currency,
        "expected_date": str(doc.delivery_date) if doc.delivery_date else None,
        "template": TEMPLATES["dispatch"],
    })


def overdue_payment_reminders():
    """Daily nudge on bills past their due date.

    Always outside the 24-hour window in practice, so this needs an approved
    template; without one the agent skips rather than failing silently.
    """
    settings = get_settings()
    if not _enabled(settings, "notify_overdue"):
        return 0
    days = int(settings.get("overdue_reminder_days") or 7)

    sent = 0
    seen = set()
    for inv in frappe.get_all(
        "Sales Invoice",
        filters={"docstatus": 1, "outstanding_amount": [">", 0],
                 "due_date": ["<", frappe.utils.add_days(frappe.utils.nowdate(), 0)]},
        fields=["name", "customer", "outstanding_amount", "due_date", "currency"],
        order_by="due_date asc",
    ):
        if inv.customer in seen:
            continue           # one reminder per dealer, not one per bill
        try:
            overdue_by = (getdate(frappe.utils.nowdate()) - getdate(inv.due_date)).days
        except Exception:
            continue
        if overdue_by < days:
            continue
        phone = _dealer_phone(inv.customer)
        if not phone:
            continue
        seen.add(inv.customer)
        _queue("overdue", {
            "to": phone,
            "customer": inv.customer,
            "customer_name": frappe.db.get_value(
                "Customer", inv.customer, "customer_name") or inv.customer,
            "invoice": inv.name,
            "outstanding": flt(inv.outstanding_amount),
            "due_date": str(inv.due_date),
            "days_overdue": overdue_by,
            "currency": inv.currency,
            "template": TEMPLATES["invoice"],
        })
        sent += 1
    return sent
