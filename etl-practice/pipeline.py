"""
Excel -> pandas -> SQLite -> XML -> XSD validation.
The whole JD in one file. Run it, then break it.
"""
import sqlite3
import numpy as np
import pandas as pd
from lxml import etree

# ---------------------------------------------------------------
# 1. EXTRACT  -- read Excel
# ---------------------------------------------------------------
df = pd.read_excel("sample_orders.xlsx")
print("== raw ==")
print(df)
print("\nrows in:", len(df))

# ---------------------------------------------------------------
# 2. TRANSFORM  -- clean, type, derive, filter
# ---------------------------------------------------------------

# headers arrive with stray spaces and mixed case -> normalise to snake_case
df.columns = (df.columns.str.strip()
                        .str.lower()
                        .str.replace(" ", "_"))
# now: order_id, customer_name, product, qty, unit_price, order_date

# text: strip whitespace, consistent casing
df["customer_name"] = df["customer_name"].str.strip().str.title()

# numbers & dates: coerce means "bad value -> NaN/NaT" instead of crashing
df["qty"]        = pd.to_numeric(df["qty"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# drop exact duplicate rows, then duplicate keys (keep the last one seen)
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["order_id"], keep="last")

# reject rows that can never be valid, and SAY SO rather than silently dropping
bad = df[df["customer_name"].isna()
         | df["order_date"].isna()
         | (df["qty"] <= 0)
         | df["qty"].isna()]
if len(bad):
    print("\n== rejected rows ==")
    print(bad[["order_id", "customer_name", "qty", "order_date"]])

df = df.drop(bad.index)

# derived column
df["total"] = (df["qty"] * df["unit_price"]).round(2)

# vectorised if/else -- np.select is the multi-branch version of np.where
df["band"] = np.select(
    [df["total"] > 250, df["total"] > 100],
    ["HIGH",            "MID"],
    default="LOW",
)

df["qty"] = df["qty"].astype(int)
df = df.sort_values("order_id").reset_index(drop=True)

print("\n== clean ==")
print(df)
print("\nrows out:", len(df))

# a quick aggregate, because they always ask for one
print("\n== revenue by product ==")
print(df.groupby("product").agg(orders=("order_id", "count"),
                                revenue=("total", "sum")).reset_index())

# ---------------------------------------------------------------
# 3. LOAD  -- store in a local DB
# ---------------------------------------------------------------
conn = sqlite3.connect("local.db")

conn.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id      TEXT PRIMARY KEY,
        customer_name TEXT NOT NULL,
        product       TEXT NOT NULL,
        qty           INTEGER NOT NULL,
        unit_price    REAL    NOT NULL,
        total         REAL    NOT NULL,
        order_date    TEXT    NOT NULL,
        band          TEXT
    )
""")

# pandas can write the whole frame in one line
df.to_sql("orders", conn, if_exists="replace", index=False)
conn.commit()

# ...but know the raw way too: ? placeholders, never f-strings (SQL injection)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM orders WHERE total > ?", (100,))
print("\norders over $100:", cur.fetchone()[0])

# read back OUT of the DB -- the XML is generated from the DB, not the DataFrame
out = pd.read_sql("SELECT * FROM orders ORDER BY order_id", conn)
conn.close()

# ---------------------------------------------------------------
# 4. CONVERT  -- emit XML with lxml
# ---------------------------------------------------------------
root = etree.Element("Orders")

for r in out.itertuples(index=False):
    order = etree.SubElement(root, "Order", id=str(r.order_id))   # attribute
    etree.SubElement(order, "Customer").text  = str(r.customer_name)
    etree.SubElement(order, "Product").text   = str(r.product)
    etree.SubElement(order, "Qty").text       = str(r.qty)
    etree.SubElement(order, "Price").text     = f"{r.unit_price:.2f}"
    etree.SubElement(order, "Total").text     = f"{r.total:.2f}"
    etree.SubElement(order, "OrderDate").text = str(r.order_date)[:10]  # xs:date = YYYY-MM-DD
    etree.SubElement(order, "Band").text      = str(r.band)

etree.ElementTree(root).write("orders.xml", pretty_print=True,
                              xml_declaration=True, encoding="UTF-8")
print("\n== orders.xml ==")
print(etree.tostring(root, pretty_print=True).decode())

# ---------------------------------------------------------------
# 5. VALIDATE  -- check the XML against the XSD
# ---------------------------------------------------------------
schema = etree.XMLSchema(etree.parse("orders.xsd"))
doc    = etree.parse("orders.xml")

if schema.validate(doc):
    print("VALID against orders.xsd")
else:
    print("INVALID:")
    for err in schema.error_log:
        print(f"  line {err.line}: {err.message}")
