"""What a dealer can ask about: order status, delivery, bills, balance.

One endpoint returns the whole picture for a phone number, because a dealer
asking "order kahan hai" usually also wants to know what they owe, and three
round-trips to answer one WhatsApp message is wasteful.

On ETAs, deliberately: ERPNext has no live vehicle tracking, so this reports
the committed delivery date and the actual dispatch stage. Telling a dealer
"expected Thursday" and being right beats inventing a live ETA and being wrong.
"""
import frappe
from frappe.utils import flt, getdate, nowdate

from knk_whatsapp_ordering_portal_frappe.utils import get_settings, normalise_phone

# Sales Order status -> what to tell a dealer, in words a shopkeeper uses.
DELIVERY_STAGE = {
    "Draft": "being confirmed",
    "On Hold": "on hold",
    "To Deliver and Bill": "being packed",
    "To Bill": "delivered",
    "To Deliver": "being packed",
    "Completed": "delivered",
    "Cancelled": "cancelled",
    "Closed": "closed",
}


def customer_for_phone(phone):
    """Find the customer a number belongs to, primary or additional."""
    digits = normalise_phone(phone)
    if not digits:
        return None
    tail = digits[-10:]
    for c in frappe.get_all("Customer", filters={"disabled": 0},
                            fields=["name", "mobile_no", "wa_additional_numbers"]):
        numbers = [c.mobile_no] + (c.wa_additional_numbers or "").splitlines()
        for number in numbers:
            n = normalise_phone(number)
            if n and n.endswith(tail):
                return c.name
    return None


@frappe.whitelist()
def snapshot(phone=None, customer=None, orders=3, invoices=5):
    """Everything needed to answer a dealer's question in one call."""
    frappe.only_for(("Sales User", "Sales Manager", "System Manager"))

    if not customer and phone:
        customer = customer_for_phone(phone)
    if not customer:
        return {"customer": None}

    settings = get_settings()
    company = settings.company

    return {
        "customer": customer,
        "customer_name": frappe.db.get_value("Customer", customer, "customer_name"),
        "orders": recent_orders(customer, int(orders or 3)),
        "invoices": open_invoices(customer, company, int(invoices or 5)),
        "balance": balance(customer, company),
        "currency": frappe.db.get_value(
            "Price List", settings.selling_price_list, "currency") or "INR",
    }


def recent_orders(customer, limit=3):
    """Recent Sales Orders with their real dispatch stage."""
    rows = frappe.get_all(
        "Sales Order",
        filters={"customer": customer, "docstatus": ["<", 2]},
        fields=["name", "transaction_date", "delivery_date", "status",
                "grand_total", "per_delivered", "per_billed", "currency"],
        order_by="creation desc",
        limit_page_length=limit,
    )

    out = []
    for row in rows:
        notes = frappe.get_all(
            "Delivery Note Item",
            filters={"against_sales_order": row.name, "docstatus": 1},
            fields=["parent"],
            group_by="parent",
        )
        note_names = [n.parent for n in notes]
        dispatch = []
        for name in note_names:
            dn = frappe.db.get_value(
                "Delivery Note", name,
                ["name", "posting_date", "status", "lr_no", "lr_date",
                 "vehicle_no", "transporter_name"], as_dict=True)
            if dn:
                dispatch.append({
                    "name": dn.name,
                    "date": str(dn.posting_date) if dn.posting_date else None,
                    "status": dn.status,
                    "lr_no": dn.lr_no,
                    "vehicle_no": dn.vehicle_no,
                    "transporter": dn.transporter_name,
                })

        out.append({
            "name": row.name,
            "date": str(row.transaction_date) if row.transaction_date else None,
            "expected_date": str(row.delivery_date) if row.delivery_date else None,
            "status": row.status,
            "stage": DELIVERY_STAGE.get(row.status, (row.status or "").lower()),
            "percent_delivered": flt(row.per_delivered),
            "percent_billed": flt(row.per_billed),
            "total": flt(row.grand_total),
            "currency": row.currency,
            "draft": frappe.db.get_value("Sales Order", row.name, "docstatus") == 0,
            "dispatch": dispatch,
            "overdue": _is_overdue(row),
        })
    return out


def _is_overdue(order):
    """Past the promised date and still not fully delivered."""
    if not order.delivery_date or flt(order.per_delivered) >= 100:
        return False
    try:
        return getdate(order.delivery_date) < getdate(nowdate())
    except Exception:
        return False


def open_invoices(customer, company, limit=5):
    filters = {"customer": customer, "docstatus": 1,
               "outstanding_amount": [">", 0]}
    if company:
        filters["company"] = company
    rows = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "posting_date", "due_date", "grand_total",
                "outstanding_amount", "currency"],
        order_by="due_date asc",
        limit_page_length=limit,
    )
    today = getdate(nowdate())
    out = []
    for row in rows:
        days_overdue = 0
        if row.due_date:
            try:
                days_overdue = max((today - getdate(row.due_date)).days, 0)
            except Exception:
                days_overdue = 0
        out.append({
            "name": row.name,
            "date": str(row.posting_date) if row.posting_date else None,
            "due_date": str(row.due_date) if row.due_date else None,
            "total": flt(row.grand_total),
            "outstanding": flt(row.outstanding_amount),
            "days_overdue": days_overdue,
            "currency": row.currency,
        })
    return out


def balance(customer, company=None):
    filters = {"customer": customer, "docstatus": 1,
               "outstanding_amount": [">", 0]}
    if company:
        filters["company"] = company
    total = sum(flt(r.outstanding_amount) for r in frappe.get_all(
        "Sales Invoice", filters=filters, fields=["outstanding_amount"]))

    limit = flt(frappe.db.get_value(
        "Customer Credit Limit", {"parent": customer}, "credit_limit"))
    return {
        "outstanding": total,
        "credit_limit": limit,
        "available": (limit - total) if limit > 0 else None,
    }


@frappe.whitelist()
def latest_invoice(phone=None, customer=None, name=None):
    """The invoice a dealer means when they say "bill bhej do"."""
    frappe.only_for(("Sales User", "Sales Manager", "System Manager"))
    if not customer and phone:
        customer = customer_for_phone(phone)
    if not customer:
        return {"customer": None}

    if name:
        # Never hand one customer another's invoice.
        owner = frappe.db.get_value("Sales Invoice", name, "customer")
        if owner != customer:
            frappe.throw("That invoice belongs to a different customer.")
        target = name
    else:
        target = frappe.db.get_value(
            "Sales Invoice",
            {"customer": customer, "docstatus": 1},
            "name", order_by="posting_date desc, creation desc")

    if not target:
        return {"customer": customer, "invoice": None}

    doc = frappe.db.get_value(
        "Sales Invoice", target,
        ["name", "posting_date", "due_date", "grand_total",
         "outstanding_amount", "currency"], as_dict=True)
    return {
        "customer": customer,
        "customer_name": frappe.db.get_value("Customer", customer, "customer_name"),
        "invoice": {
            "name": doc.name,
            "date": str(doc.posting_date) if doc.posting_date else None,
            "due_date": str(doc.due_date) if doc.due_date else None,
            "total": flt(doc.grand_total),
            "outstanding": flt(doc.outstanding_amount),
            "currency": doc.currency,
        },
    }
