"""Creates sample_orders.xlsx - deliberately messy, like real client data."""
import pandas as pd

rows = [
    # id      customer        product   qty  price   date
    ("A-001", "  bob tan  ", "Widget",   5,  10.50, "2026-01-15"),
    ("A-002", "alice wong",  "Gadget",  12,   7.25, "2026-01-16"),
    ("A-003", "BOB TAN",     "Widget",   0,  10.50, "2026-01-17"),  # qty 0 -> must be filtered
    ("A-004", "carl lim",    "Doohickey", 3, 99.00, "not a date"),  # bad date
    ("A-005", None,          "Widget",   7,  10.50, "2026-01-19"),  # missing customer
    ("A-006", "dina ong",    "Gadget",  40,   7.25, "2026-01-20"),
    ("A-002", "alice wong",  "Gadget",  12,   7.25, "2026-01-16"),  # exact duplicate
    ("A-007", "erik goh",    "Widget",  -2,  10.50, "2026-01-21"),  # negative qty
]
df = pd.DataFrame(rows, columns=["Order ID", " Customer Name", "Product", "QTY ", "Unit Price", "Order Date"])
df.to_excel("sample_orders.xlsx", index=False)
print("wrote sample_orders.xlsx")
print(df)
