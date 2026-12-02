"""Demo master data for a fresh ERPNext instance.

    bench --site <site> execute knk_whatsapp_ordering_portal_frappe.demo.install

Creates UOMs, items with dealer aliases and case conversions, customers with
WhatsApp numbers and credit limits, opening stock and opening receivables -
everything the demo messages need.

Safe to re-run: every step checks for an existing record first.
Remove it all with:

    bench --site <site> execute knk_whatsapp_ordering_portal_frappe.demo.uninstall

Invented house brands on purpose - demo data you ship should not carry third
party trademarks.
"""
import frappe
from frappe.utils import flt, nowdate, add_days

ITEM_GROUP = "WA Demo FMCG"
BASE_UOMS = ["Packet", "Bottle", "Pouch", "Bag", "Bar", "Can", "Cup", "Jar",
             "Tube", "Case", "Dozen", "Crate"]

DEMO_ITEMS = [
    {
        "item_code": "FG-BIS-001",
        "item_name": "Sunfield Glucose Biscuit 100g",
        "stock_uom": "Packet",
        "rate": 10.0,
        "opening_qty": 4800.0,
        "brand": "Sunfield",
        "aliases": [
            "sunfield glucose",
            "sunfield g",
            "glucose biscuit",
            "sunfield biscuit 100g",
            "sf glucose",
            "sunfeild glucose"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 48.0
        }
    },
    {
        "item_code": "FG-BIS-002",
        "item_name": "Sunfield Glucose Biscuit 250g",
        "stock_uom": "Packet",
        "rate": 25.0,
        "opening_qty": 1900.0,
        "brand": "Sunfield",
        "aliases": [
            "sunfield glucose 250",
            "sunfield g big",
            "glucose 250g"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BIS-003",
        "item_name": "Sunfield Marie Light 150g",
        "stock_uom": "Packet",
        "rate": 30.0,
        "opening_qty": 1400.0,
        "brand": "Sunfield",
        "aliases": [
            "marie",
            "marie light",
            "sunfield marie",
            "mari biscuit",
            "marie biscuit"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BIS-004",
        "item_name": "Tara Cream Biscuit Orange 120g",
        "stock_uom": "Packet",
        "rate": 20.0,
        "opening_qty": 2100.0,
        "brand": "Tara",
        "aliases": [
            "tara orange cream",
            "orange cream",
            "tara cream orange",
            "orange biscuit"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BIS-005",
        "item_name": "Tara Cream Biscuit Chocolate 120g",
        "stock_uom": "Packet",
        "rate": 20.0,
        "opening_qty": 2600.0,
        "brand": "Tara",
        "aliases": [
            "tara choco cream",
            "chocolate cream",
            "choco cream",
            "tara cream chocolate"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BIS-006",
        "item_name": "Tara Salted Cracker 200g",
        "stock_uom": "Packet",
        "rate": 35.0,
        "opening_qty": 900.0,
        "brand": "Tara",
        "aliases": [
            "salted cracker",
            "tara cracker",
            "namkeen biscuit",
            "salty biscuit"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BEV-001",
        "item_name": "Amrit Mango Drink 200ml",
        "stock_uom": "Bottle",
        "rate": 20.0,
        "opening_qty": 6000.0,
        "brand": "Amrit",
        "aliases": [
            "amrit mango",
            "mango drink",
            "aam juice",
            "amrit aam",
            "mango 200ml"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BEV-002",
        "item_name": "Amrit Mango Drink 600ml",
        "stock_uom": "Bottle",
        "rate": 50.0,
        "opening_qty": 2400.0,
        "brand": "Amrit",
        "aliases": [
            "amrit mango big",
            "mango 600",
            "mango drink 600ml"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-BEV-003",
        "item_name": "Amrit Orange Drink 200ml",
        "stock_uom": "Bottle",
        "rate": 20.0,
        "opening_qty": 3600.0,
        "brand": "Amrit",
        "aliases": [
            "amrit orange",
            "orange drink",
            "santra juice",
            "orange 200ml"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BEV-004",
        "item_name": "Nutrolite Lemon Soda 500ml",
        "stock_uom": "Bottle",
        "rate": 35.0,
        "opening_qty": 1800.0,
        "brand": "Nutrolite",
        "aliases": [
            "lemon soda",
            "nimbu soda",
            "nutrolite lemon",
            "lime soda"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-BEV-005",
        "item_name": "Nutrolite Energy Drink 250ml",
        "stock_uom": "Can",
        "rate": 60.0,
        "opening_qty": 1200.0,
        "brand": "Nutrolite",
        "aliases": [
            "energy drink",
            "nutrolite energy",
            "energy can"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-BEV-006",
        "item_name": "Amrit Packaged Water 1L",
        "stock_uom": "Bottle",
        "rate": 20.0,
        "opening_qty": 9600.0,
        "brand": "Amrit",
        "aliases": [
            "water",
            "pani",
            "mineral water",
            "amrit water",
            "water bottle 1l"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-DRY-001",
        "item_name": "Milkmoor Toned Milk 500ml",
        "stock_uom": "Pouch",
        "rate": 27.0,
        "opening_qty": 2000.0,
        "brand": "Milkmoor",
        "aliases": [
            "toned milk",
            "milkmoor milk",
            "doodh",
            "milk pouch",
            "milkmoor toned"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Crate": 24.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-DRY-002",
        "item_name": "Milkmoor Full Cream Milk 500ml",
        "stock_uom": "Pouch",
        "rate": 33.0,
        "opening_qty": 1600.0,
        "brand": "Milkmoor",
        "aliases": [
            "full cream milk",
            "milkmoor full cream",
            "fc milk",
            "malai doodh"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Crate": 24.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-DRY-003",
        "item_name": "Milkmoor Curd 400g",
        "stock_uom": "Cup",
        "rate": 30.0,
        "opening_qty": 800.0,
        "brand": "Milkmoor",
        "aliases": [
            "curd",
            "dahi",
            "milkmoor curd",
            "yogurt"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-DRY-004",
        "item_name": "Milkmoor Butter 100g",
        "stock_uom": "Packet",
        "rate": 58.0,
        "opening_qty": 600.0,
        "brand": "Milkmoor",
        "aliases": [
            "butter",
            "makhan",
            "milkmoor butter"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-DRY-005",
        "item_name": "Milkmoor Paneer 200g",
        "stock_uom": "Packet",
        "rate": 95.0,
        "opening_qty": 300.0,
        "brand": "Milkmoor",
        "aliases": [
            "paneer",
            "milkmoor paneer",
            "cottage cheese"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-STP-001",
        "item_name": "Goldfield Refined Oil 1L",
        "stock_uom": "Pouch",
        "rate": 145.0,
        "opening_qty": 1400.0,
        "brand": "Goldfield",
        "aliases": [
            "refined oil",
            "tel",
            "goldfield oil",
            "cooking oil",
            "refine oil"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 10.0
        }
    },
    {
        "item_code": "FG-STP-002",
        "item_name": "Goldfield Mustard Oil 1L",
        "stock_uom": "Pouch",
        "rate": 165.0,
        "opening_qty": 900.0,
        "brand": "Goldfield",
        "aliases": [
            "mustard oil",
            "sarso tel",
            "kachi ghani",
            "goldfield mustard"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 10.0
        }
    },
    {
        "item_code": "FG-STP-003",
        "item_name": "Harvest Basmati Rice 5kg",
        "stock_uom": "Bag",
        "rate": 520.0,
        "opening_qty": 400.0,
        "brand": "Harvest",
        "aliases": [
            "basmati",
            "basmati rice",
            "chawal",
            "harvest rice",
            "rice 5kg"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 4.0
        }
    },
    {
        "item_code": "FG-STP-004",
        "item_name": "Harvest Atta 5kg",
        "stock_uom": "Bag",
        "rate": 240.0,
        "opening_qty": 700.0,
        "brand": "Harvest",
        "aliases": [
            "atta",
            "wheat flour",
            "harvest atta",
            "flour 5kg"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 4.0
        }
    },
    {
        "item_code": "FG-STP-005",
        "item_name": "Harvest Toor Dal 1kg",
        "stock_uom": "Packet",
        "rate": 160.0,
        "opening_qty": 1100.0,
        "brand": "Harvest",
        "aliases": [
            "toor dal",
            "arhar dal",
            "tur dal",
            "dal",
            "harvest toor"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-STP-006",
        "item_name": "Harvest Sugar 1kg",
        "stock_uom": "Packet",
        "rate": 48.0,
        "opening_qty": 2000.0,
        "brand": "Harvest",
        "aliases": [
            "sugar",
            "cheeni",
            "shakkar",
            "harvest sugar"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 20.0
        }
    },
    {
        "item_code": "FG-HPC-001",
        "item_name": "Pureglow Bath Soap 100g",
        "stock_uom": "Bar",
        "rate": 38.0,
        "opening_qty": 3400.0,
        "brand": "Pureglow",
        "aliases": [
            "bath soap",
            "sabun",
            "pureglow soap",
            "soap 100g",
            "nahane ka sabun"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 48.0
        }
    },
    {
        "item_code": "FG-HPC-002",
        "item_name": "Pureglow Handwash 200ml",
        "stock_uom": "Bottle",
        "rate": 85.0,
        "opening_qty": 700.0,
        "brand": "Pureglow",
        "aliases": [
            "handwash",
            "hand wash",
            "pureglow handwash"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-HPC-003",
        "item_name": "Sparkle Detergent Powder 1kg",
        "stock_uom": "Packet",
        "rate": 110.0,
        "opening_qty": 1500.0,
        "brand": "Sparkle",
        "aliases": [
            "detergent",
            "washing powder",
            "sparkle powder",
            "surf",
            "kapde ka powder"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-HPC-004",
        "item_name": "Sparkle Detergent Bar 250g",
        "stock_uom": "Bar",
        "rate": 22.0,
        "opening_qty": 2800.0,
        "brand": "Sparkle",
        "aliases": [
            "detergent bar",
            "washing bar",
            "sparkle bar",
            "kapde ka sabun"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 30.0
        }
    },
    {
        "item_code": "FG-HPC-005",
        "item_name": "Sparkle Dishwash Gel 500ml",
        "stock_uom": "Bottle",
        "rate": 99.0,
        "opening_qty": 900.0,
        "brand": "Sparkle",
        "aliases": [
            "dishwash",
            "bartan liquid",
            "dish gel",
            "sparkle dishwash"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 12.0
        }
    },
    {
        "item_code": "FG-HPC-006",
        "item_name": "Freshmint Toothpaste 100g",
        "stock_uom": "Tube",
        "rate": 62.0,
        "opening_qty": 1600.0,
        "brand": "Freshmint",
        "aliases": [
            "toothpaste",
            "manjan",
            "freshmint paste",
            "colgate",
            "tooth paste"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-SNK-001",
        "item_name": "Crunchos Potato Chips Salted 52g",
        "stock_uom": "Packet",
        "rate": 20.0,
        "opening_qty": 3000.0,
        "brand": "Crunchos",
        "aliases": [
            "chips",
            "potato chips",
            "salted chips",
            "crunchos salted",
            "aloo chips"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 40.0
        }
    },
    {
        "item_code": "FG-SNK-002",
        "item_name": "Crunchos Potato Chips Masala 52g",
        "stock_uom": "Packet",
        "rate": 20.0,
        "opening_qty": 3200.0,
        "brand": "Crunchos",
        "aliases": [
            "masala chips",
            "crunchos masala",
            "chips masala"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 40.0
        }
    },
    {
        "item_code": "FG-SNK-003",
        "item_name": "Namkeen House Mixture 200g",
        "stock_uom": "Packet",
        "rate": 45.0,
        "opening_qty": 1200.0,
        "brand": "Namkeen House",
        "aliases": [
            "mixture",
            "namkeen",
            "mix namkeen",
            "namkeen mixture"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-SNK-004",
        "item_name": "Namkeen House Aloo Bhujia 200g",
        "stock_uom": "Packet",
        "rate": 48.0,
        "opening_qty": 1000.0,
        "brand": "Namkeen House",
        "aliases": [
            "bhujia",
            "aloo bhujia",
            "bhujiya",
            "namkeen bhujia"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-SNK-005",
        "item_name": "Crunchos Corn Puffs 40g",
        "stock_uom": "Packet",
        "rate": 10.0,
        "opening_qty": 4000.0,
        "brand": "Crunchos",
        "aliases": [
            "corn puffs",
            "puffs",
            "kurkure",
            "corn snack"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 60.0
        }
    },
    {
        "item_code": "FG-TEA-001",
        "item_name": "Hilltop Tea 250g",
        "stock_uom": "Packet",
        "rate": 135.0,
        "opening_qty": 1300.0,
        "brand": "Hilltop",
        "aliases": [
            "tea",
            "chai patti",
            "hilltop tea",
            "chai",
            "tea 250g"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    },
    {
        "item_code": "FG-TEA-002",
        "item_name": "Hilltop Tea 1kg",
        "stock_uom": "Packet",
        "rate": 500.0,
        "opening_qty": 400.0,
        "brand": "Hilltop",
        "aliases": [
            "tea 1kg",
            "hilltop tea big",
            "chai patti 1kg"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 10.0
        }
    },
    {
        "item_code": "FG-TEA-003",
        "item_name": "Hilltop Instant Coffee 50g",
        "stock_uom": "Jar",
        "rate": 180.0,
        "opening_qty": 500.0,
        "brand": "Hilltop",
        "aliases": [
            "coffee",
            "instant coffee",
            "hilltop coffee"
        ],
        "conversions": {
            "Dozen": 12.0,
            "Case": 24.0
        }
    }
]

DEMO_CUSTOMERS = [
    {
        "name": "CUST-0001",
        "customer_name": "Sharma General Store",
        "phone": "919812345671",
        "aliases": [
            "sharma store",
            "sharma kirana",
            "sharma ji"
        ],
        "credit_limit": 150000.0,
        "opening_due": 42000.0,
        "territory": "Ludhiana"
    },
    {
        "name": "CUST-0002",
        "customer_name": "Verma Kirana & Provision",
        "phone": "919812345672",
        "aliases": [
            "verma kirana",
            "verma store",
            "verma provision"
        ],
        "credit_limit": 100000.0,
        "opening_due": 96500.0,
        "territory": "Ludhiana"
    },
    {
        "name": "CUST-0003",
        "customer_name": "New Apna Bazaar",
        "phone": "919812345673",
        "aliases": [
            "apna bazaar",
            "apna bazar",
            "new apna"
        ],
        "credit_limit": 250000.0,
        "opening_due": 38000.0,
        "territory": "Jalandhar"
    },
    {
        "name": "CUST-0004",
        "customer_name": "Singh Super Market",
        "phone": "919812345674",
        "aliases": [
            "singh super",
            "singh market",
            "singh supermarket"
        ],
        "credit_limit": 300000.0,
        "opening_due": 112000.0,
        "territory": "Jalandhar"
    },
    {
        "name": "CUST-0005",
        "customer_name": "Gupta Traders",
        "phone": "919812345675",
        "aliases": [
            "gupta traders",
            "gupta store",
            "gupta ji"
        ],
        "credit_limit": 80000.0,
        "opening_due": 15000.0,
        "territory": "Amritsar"
    },
    {
        "name": "CUST-0006",
        "customer_name": "Krishna Retail Point",
        "phone": "919812345676",
        "aliases": [
            "krishna retail",
            "krishna point",
            "krishna store"
        ],
        "credit_limit": 120000.0,
        "opening_due": 0.0,
        "territory": "Amritsar"
    },
    {
        "name": "CUST-0007",
        "customer_name": "Balaji Wholesale",
        "phone": "919812345677",
        "aliases": [
            "balaji",
            "balaji wholesale",
            "balaji w/s"
        ],
        "credit_limit": 500000.0,
        "opening_due": 210000.0,
        "territory": "Ludhiana"
    },
    {
        "name": "CUST-0008",
        "customer_name": "Mehta Daily Needs",
        "phone": "919812345678",
        "aliases": [
            "mehta daily",
            "mehta needs",
            "mehta store"
        ],
        "credit_limit": 60000.0,
        "opening_due": 9000.0,
        "territory": "Patiala"
    }
]


def _log(msg):
    print(msg)
    frappe.publish_realtime("wa_demo_progress", {"message": msg})


def _ensure_uoms():
    created = 0
    for uom in BASE_UOMS:
        if not frappe.db.exists("UOM", uom):
            frappe.get_doc({"doctype": "UOM", "uom_name": uom,
                            "must_be_whole_number": 1}).insert(ignore_permissions=True)
            created += 1
    _log(f"UOMs: {created} created, {len(BASE_UOMS) - created} already present")


def _ensure_item_group():
    if not frappe.db.exists("Item Group", ITEM_GROUP):
        parent = frappe.db.get_value("Item Group", {"is_group": 1,
                                                    "parent_item_group": ""} , "name") \
            or "All Item Groups"
        frappe.get_doc({
            "doctype": "Item Group",
            "item_group_name": ITEM_GROUP,
            "parent_item_group": parent,
            "is_group": 0,
        }).insert(ignore_permissions=True)
        _log(f"Item Group {ITEM_GROUP} created")


def _ensure_brands():
    brands = {i["brand"] for i in DEMO_ITEMS if i.get("brand")}
    for brand in sorted(brands):
        if not frappe.db.exists("Brand", brand):
            frappe.get_doc({"doctype": "Brand", "brand": brand}).insert(
                ignore_permissions=True)
    _log(f"Brands: {len(brands)} ensured")


# --- india_compliance support -------------------------------------------
# When india_compliance is installed it makes HSN/SAC mandatory on Item and
# validates a minimum digit count (4, 6 or 8, per GST Settings). 8-digit codes
# satisfy any of those. These are plausible FMCG codes for a demo, not tax
# advice - a real client's items carry their own.
HSN_BY_PREFIX = {
    "FG-BIS": "19053100",   # sweet biscuits
    "FG-BEV": "22029020",   # fruit-pulp based drinks
    "FG-DRY": "04012000",   # milk
    "FG-STP": "15121910",   # refined edible oil
    "FG-HPC": "34011190",   # soap
    "FG-SNK": "21069099",   # misc edible preparations
    "FG-TEA": "09024090",   # tea
}

HSN_OVERRIDES = {
    "FG-BEV-006": "22011010",   # packaged drinking water
    "FG-DRY-003": "04031000",   # curd
    "FG-DRY-004": "04051000",   # butter
    "FG-DRY-005": "04061000",   # paneer
    "FG-STP-002": "15141910",   # mustard oil
    "FG-STP-003": "10063020",   # basmati rice
    "FG-STP-004": "11010000",   # wheat flour
    "FG-STP-005": "07136000",   # toor dal
    "FG-STP-006": "17019990",   # sugar
    "FG-HPC-003": "34022090",   # detergent powder
    "FG-HPC-005": "34022090",   # dishwash
    "FG-HPC-006": "33061020",   # toothpaste
    "FG-SNK-001": "20081910",   # potato chips
    "FG-SNK-002": "20081910",
    "FG-SNK-005": "19059030",   # corn puffs
    "FG-TEA-003": "21011200",   # instant coffee
}

_hsn_cache = {}


def _item_has_hsn_field():
    """True only when india_compliance (or similar) added the field."""
    try:
        return bool(frappe.get_meta("Item").get_field("gst_hsn_code"))
    except Exception:
        return False


def _resolve_hsn(item_code):
    """A GST HSN Code that exists on THIS site, for this item.

    india_compliance ships the HSN master, but which codes are present varies
    by version, so every candidate is checked before use and anything missing
    falls back - a demo installer must not die on a lookup table.
    """
    preferred = HSN_OVERRIDES.get(item_code) or \
        HSN_BY_PREFIX.get(item_code[:6], "21069099")
    if preferred in _hsn_cache:
        return _hsn_cache[preferred]

    candidates = [preferred, preferred[:6], preferred[:4]]
    resolved = None
    for code in candidates:
        if code and frappe.db.exists("GST HSN Code", code):
            resolved = code
            break

    if not resolved:
        # Create the preferred code rather than borrowing an unrelated one.
        try:
            frappe.get_doc({
                "doctype": "GST HSN Code",
                "hsn_code": preferred,
                "description": "Added by WA order demo data",
            }).insert(ignore_permissions=True)
            resolved = preferred
        except Exception:
            # Last resort: any existing code, so the install completes.
            resolved = frappe.db.get_value("GST HSN Code", {}, "name")

    _hsn_cache[preferred] = resolved
    return resolved


def _ensure_items(price_list):
    created = updated = 0
    needs_hsn = _item_has_hsn_field()
    if needs_hsn:
        _log("india_compliance detected - setting HSN/SAC on each item")

    for row in DEMO_ITEMS:
        if frappe.db.exists("Item", row["item_code"]):
            doc = frappe.get_doc("Item", row["item_code"])
            updated += 1
        else:
            doc = frappe.new_doc("Item")
            doc.item_code = row["item_code"]
            doc.item_group = ITEM_GROUP
            doc.stock_uom = row["stock_uom"]
            doc.is_stock_item = 1
            doc.is_sales_item = 1
            created += 1

        doc.item_name = row["item_name"]
        if row.get("brand"):
            doc.brand = row["brand"]

        # india_compliance throws from its own validate hook, so
        # ignore_mandatory does not get us past this - the field must be set.
        if needs_hsn and not doc.get("gst_hsn_code"):
            hsn = _resolve_hsn(row["item_code"])
            if hsn:
                doc.gst_hsn_code = hsn

        # UOM conversions: how many stock UOM one case / dozen represents.
        existing_uoms = {u.uom for u in (doc.uoms or [])}
        if doc.stock_uom not in existing_uoms:
            doc.append("uoms", {"uom": doc.stock_uom, "conversion_factor": 1})
        for uom, factor in (row.get("conversions") or {}).items():
            if uom not in existing_uoms:
                doc.append("uoms", {"uom": uom, "conversion_factor": flt(factor)})

        # Dealer aliases - the single biggest driver of match accuracy.
        have = {a.alias.strip().lower() for a in (doc.get("dealer_aliases") or [])
                if a.alias}
        for alias in row.get("aliases") or []:
            if alias.strip().lower() not in have:
                doc.append("dealer_aliases", {"alias": alias})

        doc.flags.ignore_mandatory = True
        doc.save(ignore_permissions=True)
        _ensure_item_price(row["item_code"], price_list, row["rate"])

    _log(f"Items: {created} created, {updated} updated")


def _ensure_item_price(item_code, price_list, rate):
    """Create or update the plain list price for an item.

    Filtering on uom in ("", None) does not work: Frappe turns that into
    SQL `uom IN ('', NULL)`, and NULL never matches an IN list, so a price
    stored with a NULL uom is missed and the insert then trips ERPNext's
    duplicate check. Fetch the rows and sort them out in Python instead.
    """
    rows = frappe.get_all(
        "Item Price",
        filters={"item_code": item_code, "price_list": price_list},
        fields=["name", "uom", "customer", "valid_from", "valid_upto"],
    )

    # A row with no UOM and no customer is the plain list price. Do NOT also
    # require empty dates: ERPNext stamps valid_from when the row is created,
    # so that condition excluded the very row we meant to update, and the
    # insert then tripped the duplicate check.
    plain = [r for r in rows if not r.get("uom") and not r.get("customer")]
    if plain:
        frappe.db.set_value("Item Price", plain[0]["name"],
                            "price_list_rate", flt(rate))
        return

    try:
        frappe.get_doc({
            "doctype": "Item Price",
            "item_code": item_code,
            "price_list": price_list,
            "price_list_rate": flt(rate),
            "selling": 1,
        }).insert(ignore_permissions=True)
    except Exception as exc:
        # A client site may hold price rows this does not anticipate. Rather
        # than leave the item unpriced, update any row that is not tied to a
        # customer; only give up if there is nothing safe to touch.
        fallback = [r for r in rows if not r.get("customer")]
        if fallback:
            frappe.db.set_value("Item Price", fallback[0]["name"],
                                "price_list_rate", flt(rate))
            return
        _log(f"  could not set price for {item_code}: {exc}")


def _ensure_customers():
    created = updated = 0
    territory_root = frappe.db.get_value("Territory", {"is_group": 1}, "name") \
        or "All Territories"
    group = frappe.db.get_value("Customer Group", {"is_group": 0}, "name") \
        or "All Customer Groups"

    for row in DEMO_CUSTOMERS:
        # Most sites name Customer by customer_name, so the docname is
        # "Sharma General Store", not "CUST-0001". Look both up, or a re-run
        # creates "Sharma General Store - 1" with the same phone number and
        # the matcher can no longer tell the two apart.
        existing = None
        if frappe.db.exists("Customer", row["name"]):
            existing = row["name"]
        else:
            existing = frappe.db.get_value(
                "Customer", {"customer_name": row["customer_name"]}, "name")

        if existing:
            doc = frappe.get_doc("Customer", existing)
            updated += 1
        else:
            doc = frappe.new_doc("Customer")
            doc.name = row["name"]
            doc.customer_group = group
            doc.customer_type = "Company"
            created += 1

        doc.customer_name = row["customer_name"]
        doc.wa_aliases = "\n".join(row.get("aliases") or [])

        # Keep a number someone set by hand - it is usually the phone they
        # demo from. Re-running this must not quietly point the customer at
        # the fictional demo number again.
        if not doc.mobile_no:
            doc.mobile_no = row["phone"]
        elif doc.mobile_no != row["phone"]:
            extras = [n.strip() for n in (doc.get("wa_additional_numbers") or "").splitlines()
                      if n.strip()]
            if row["phone"] not in extras:
                extras.append(row["phone"])
            doc.wa_additional_numbers = "\n".join(extras)

        # india_compliance wants a GST category; demo retailers are unregistered.
        if not doc.get("gst_category"):
            try:
                if frappe.get_meta("Customer").get_field("gst_category"):
                    doc.gst_category = "Unregistered"
            except Exception:
                pass

        if row.get("territory"):
            if not frappe.db.exists("Territory", row["territory"]):
                frappe.get_doc({
                    "doctype": "Territory",
                    "territory_name": row["territory"],
                    "parent_territory": territory_root,
                    "is_group": 0,
                }).insert(ignore_permissions=True)
            doc.territory = row["territory"]

        doc.flags.ignore_mandatory = True
        doc.save(ignore_permissions=True)
        _set_credit_limit(doc.name, row.get("credit_limit"))

    _log(f"Customers: {created} created, {updated} updated")


def _set_credit_limit(customer, limit):
    if not limit:
        return
    company = frappe.db.get_single_value("WhatsApp Order Settings", "company") \
        or frappe.db.get_single_value("Global Defaults", "default_company")
    if not company:
        return
    doc = frappe.get_doc("Customer", customer)
    for row in doc.get("credit_limits") or []:
        if row.company == company:
            row.credit_limit = flt(limit)
            doc.save(ignore_permissions=True)
            return
    doc.append("credit_limits", {"company": company, "credit_limit": flt(limit)})
    doc.flags.ignore_mandatory = True
    doc.save(ignore_permissions=True)


def _opening_stock(warehouse):
    """Material Receipt so the stock-cover checks have something to check."""
    if not warehouse:
        _log("Opening stock skipped: no warehouse configured in Settings")
        return
    # Tag the receipt with its warehouse, so changing the warehouse in
    # Settings and re-running posts stock to the NEW one instead of
    # silently reporting that stock is already there.
    remark = f"WA demo opening stock [{warehouse}]"
    if frappe.db.exists("Stock Entry", {"remarks": remark, "docstatus": 1}):
        _log(f"Opening stock already posted to {warehouse}")
        return
    try:
        se = frappe.new_doc("Stock Entry")
        se.stock_entry_type = "Material Receipt"
        se.purpose = "Material Receipt"
        se.remarks = remark
        se.posting_date = nowdate()
        for row in DEMO_ITEMS:
            if not row.get("opening_qty"):
                continue
            se.append("items", {
                "item_code": row["item_code"],
                "qty": flt(row["opening_qty"]),
                "uom": row["stock_uom"],
                "stock_uom": row["stock_uom"],
                "conversion_factor": 1,
                "t_warehouse": warehouse,
                "basic_rate": flt(row["rate"]) * 0.7,
            })
        se.flags.ignore_permissions = True
        se.insert()
        se.submit()
        _log(f"Opening stock posted to {warehouse} ({se.name})")
    except Exception as exc:
        _log(f"Opening stock SKIPPED ({exc}). Stock warnings will not appear; "
             f"everything else works. Post stock manually if you want them.")


def _opening_receivables(company):
    """Submitted invoices so the credit-limit block is real, not staged."""
    targets = [(c["name"], c["opening_due"]) for c in DEMO_CUSTOMERS
               if c.get("opening_due")]
    if not targets:
        return
    if frappe.db.exists("Sales Invoice", {"remarks": "WA demo opening due",
                                          "docstatus": 1}):
        _log("Opening receivables already posted")
        return

    item = DEMO_ITEMS[0]["item_code"]
    posted = failed = 0
    for customer, amount in targets:
        try:
            si = frappe.new_doc("Sales Invoice")
            si.customer = customer
            si.company = company
            si.posting_date = add_days(nowdate(), -20)
            si.due_date = add_days(nowdate(), -5)
            si.set_posting_time = 1
            si.update_stock = 0
            si.remarks = "WA demo opening due"
            # Let ERPNext resolve the income account from company defaults.
            si.append("items", {"item_code": item, "qty": 1, "rate": flt(amount)})
            si.flags.ignore_permissions = True
            si.insert()
            si.submit()
            posted += 1
        except Exception as exc:
            failed += 1
            frappe.db.rollback()
            _log(f"  could not post opening due for {customer}: {exc}")

    if failed:
        _log(f"Opening receivables: {posted} posted, {failed} failed")
        _simulate_outstanding_via_limits()
    else:
        _log(f"Opening receivables: {posted} invoices posted")


def _simulate_outstanding_via_limits():
    """Reproduce the intended available credit without any invoices.

    Posting opening invoices needs a working accounting setup - payment terms,
    tax templates, GST fields - and that varies too much between sites to rely
    on. The credit check only cares about (limit - outstanding), so setting the
    limit to what the available credit was meant to be gives exactly the same
    behaviour with no accounting at all.
    """
    _log("Falling back to credit limits so the credit-block demo still works:")
    for row in DEMO_CUSTOMERS:
        limit = flt(row.get("credit_limit"))
        due = flt(row.get("opening_due"))
        if limit <= 0 or due <= 0:
            continue
        available = max(limit - due, 0)
        customer = frappe.db.get_value(
            "Customer", {"customer_name": row["customer_name"]}, "name")
        if not customer:
            continue
        _set_credit_limit(customer, available)
        _log(f"  {row['customer_name']}: credit limit set to {available:,.0f} "
             f"(was {limit:,.0f} with {due:,.0f} outstanding)")


def install(with_stock=True, with_receivables=True):
    """Create the whole demo dataset. Safe to re-run."""
    settings = frappe.get_single("WhatsApp Order Settings")
    company = settings.company or frappe.db.get_single_value(
        "Global Defaults", "default_company")
    if not company:
        frappe.throw("Set a Company in WhatsApp Order Settings first.")
    price_list = settings.selling_price_list or "Standard Selling"

    _log(f"Installing WA demo data into {company} (price list {price_list})")
    _ensure_uoms()
    _ensure_item_group()
    _ensure_brands()
    _ensure_items(price_list)
    _ensure_customers()
    frappe.db.commit()

    if frappe.parse_json(str(with_stock).lower()):
        _opening_stock(settings.warehouse)
        frappe.db.commit()
    if frappe.parse_json(str(with_receivables).lower()):
        _opening_receivables(company)
        frappe.db.commit()

    _log("")
    _log("Done. Try sending this from the demo number on file for "
         "Sharma General Store:")
    _log("    5 case sunfield glucose 100g")
    _log("    2 peti amrit mango 200ml")
    _log("    10 packet marie")
    return "ok"


def cleanup_duplicate_customers():
    """Remove the "<name> - 1" duplicates an earlier run created.

        bench --site <site> execute \\
          knk_whatsapp_ordering_portal_frappe.demo.cleanup_duplicate_customers

    Only touches duplicates of the demo customers, keeps the oldest of each,
    and leaves anything with transactions against it alone.
    """
    removed = kept = 0
    for row in DEMO_CUSTOMERS:
        dupes = frappe.get_all(
            "Customer",
            filters={"customer_name": row["customer_name"]},
            fields=["name", "creation"],
            order_by="creation asc",
        )
        if len(dupes) < 2:
            continue
        for dupe in dupes[1:]:
            try:
                frappe.delete_doc("Customer", dupe["name"],
                                  ignore_permissions=True, force=False)
                removed += 1
                _log(f"  removed duplicate {dupe['name']}")
            except Exception as exc:
                kept += 1
                _log(f"  kept {dupe['name']} (has transactions): {exc}")
    frappe.db.commit()
    _log(f"Removed {removed} duplicate customer(s); {kept} kept.")
    return "ok"


def uninstall():
    """Remove the demo dataset. Leaves anything with transactions against it."""
    removed = skipped = 0
    for row in DEMO_ITEMS:
        try:
            if frappe.db.exists("Item", row["item_code"]):
                frappe.delete_doc("Item", row["item_code"],
                                  ignore_permissions=True, force=False)
                removed += 1
        except Exception:
            skipped += 1
    for row in DEMO_CUSTOMERS:
        try:
            if frappe.db.exists("Customer", row["name"]):
                frappe.delete_doc("Customer", row["name"],
                                  ignore_permissions=True, force=False)
                removed += 1
        except Exception:
            skipped += 1
    frappe.db.commit()
    _log(f"Removed {removed}; {skipped} kept because they have transactions.")
    return "ok"
