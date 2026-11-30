"""Generadores: diagrama Mermaid y stubs Python."""
PY = {"String": "str", "Integer": "int", "Long": "int", "Short": "int", "Byte": "int",
      "Double": "float", "Float": "float", "Decimal": "float", "Boolean": "bool",
      "Date": "datetime.date", "Timestamp": "datetime.datetime",
      "Geopoint": "tuple[float, float]", "Array": "list", "Struct": "dict"}


def mermaid(model):
    lines = ["erDiagram"]
    for ot in model["objectTypes"]:
        lines.append(f"  {ot['apiName']} {{")
        for p in ot.get("properties", []):
            tag = " PK" if p["apiName"] == ot.get("primaryKey") else ""
            lines.append(f"    {p['type']} {p['apiName']}{tag}")
        lines.append("  }")
    for lk in model.get("linkTypes", []):
        left = "||"
        right = "||" if lk["toCardinality"] == "ONE" else "o{"
        lines.append(f"  {lk['from']} {left}--{right} {lk['to']} : {lk['fromApiName']}")
    return "\n".join(lines) + "\n"


def stubs(model):
    out = ["import datetime", "from dataclasses import dataclass", "", ""]
    for ot in model["objectTypes"]:
        out += ["@dataclass", f"class {ot['apiName']}:"]
        if ot.get("description"):
            out.append(f'    """{ot["description"]}"""')
        props = ot.get("properties", [])
        pk = ot["primaryKey"]
        ordered = sorted(props, key=lambda p: p["apiName"] != pk)
        for p in ordered:
            out.append(f"    {p['apiName']}: {PY[p['type']]}")
        out += ["", ""]
    return "\n".join(out).rstrip() + "\n"


def stats(model):
    ots = model["objectTypes"]
    return {"objectTypes": len(ots),
            "properties": sum(len(o.get("properties", [])) for o in ots),
            "linkTypes": len(model.get("linkTypes", []))}
