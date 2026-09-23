"""Deliberately produce invalid XML so you can read real XSD errors."""
from lxml import etree

root = etree.Element("Orders")

o = etree.SubElement(root, "Order", id="B-001")
etree.SubElement(o, "Customer").text  = "Test Guy"
etree.SubElement(o, "Product").text   = "Widget"
etree.SubElement(o, "Qty").text       = "zero"          # not an integer
etree.SubElement(o, "Price").text     = "10.00"
etree.SubElement(o, "Total").text     = "10.00"
etree.SubElement(o, "OrderDate").text = "15/01/2026"    # wrong date format
etree.SubElement(o, "Band").text      = "MASSIVE"       # not in the enumeration

o2 = etree.SubElement(root, "Order")                    # missing required id
etree.SubElement(o2, "Product").text = "Gadget"         # Customer missing + wrong order

etree.ElementTree(root).write("bad.xml", pretty_print=True,
                              xml_declaration=True, encoding="UTF-8")

schema = etree.XMLSchema(etree.parse("orders.xsd"))
doc    = etree.parse("bad.xml")

print("valid?", schema.validate(doc))
for err in schema.error_log:
    print(f"  line {err.line}: {err.message}")
