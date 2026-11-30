"""Validacion de un modelo de ontologia estilo Palantir Foundry (reglas aproximadas)."""
import re

BASE_TYPES = {"String", "Integer", "Long", "Short", "Byte", "Double", "Float", "Decimal",
              "Boolean", "Date", "Timestamp", "Geopoint", "Array", "Struct"}
PASCAL = re.compile(r"^[A-Z][A-Za-z0-9]{0,99}$")
CAMEL = re.compile(r"^[a-z][A-Za-z0-9]{0,99}$")
CARDS = {"ONE", "MANY"}
RESERVED = {"ontology", "object", "property", "link", "objects"}


def validate(model):
    """Devuelve lista de (nivel, ruta, mensaje). nivel: ERROR | WARN."""
    out = []
    add = lambda lvl, path, msg: out.append((lvl, path, msg))
    types = model.get("objectTypes")
    if not isinstance(types, list) or not types:
        return [("ERROR", "objectTypes", "debe ser una lista no vacia")]
    names = {}
    for i, ot in enumerate(types):
        name = ot.get("apiName", "")
        p = f"objectTypes[{i}]({name or '?'})"
        if not PASCAL.match(name):
            add("ERROR", p, "apiName debe ser PascalCase alfanumerico (max 100)")
        if name in names:
            add("ERROR", p, "apiName de objeto duplicado")
        names[name] = ot
        if not ot.get("description"):
            add("WARN", p, "sin description")
        props = ot.get("properties", [])
        pnames = set()
        for j, pr in enumerate(props):
            pn = pr.get("apiName", "")
            pp = f"{p}.properties[{j}]({pn or '?'})"
            if not CAMEL.match(pn):
                add("ERROR", pp, "apiName de propiedad debe ser lowerCamelCase")
            elif pn in RESERVED:
                add("ERROR", pp, "nombre reservado")
            if pn in pnames:
                add("ERROR", pp, "propiedad duplicada")
            pnames.add(pn)
            if pr.get("type") not in BASE_TYPES:
                add("ERROR", pp, f"tipo invalido: {pr.get('type')!r}")
        for key in ("primaryKey", "titleKey"):
            k = ot.get(key)
            if not k:
                add("ERROR", p, f"falta {key}")
            elif k not in pnames:
                add("ERROR", p, f"{key} '{k}' no es una propiedad")
        pk = ot.get("primaryKey")
        pkt = next((x.get("type") for x in props if x.get("apiName") == pk), None)
        if pkt and pkt not in {"String", "Integer", "Long", "Short", "Byte"}:
            add("ERROR", p, f"primaryKey de tipo {pkt}: usar String o entero")
    linked = set()
    seen_links = set()
    for i, lk in enumerate(model.get("linkTypes", [])):
        a, b = lk.get("from"), lk.get("to")
        p = f"linkTypes[{i}]({a}->{b})"
        for end in (a, b):
            if end not in names:
                add("ERROR", p, f"objeto inexistente: {end}")
        for side in ("fromApiName", "toApiName"):
            if not CAMEL.match(lk.get(side, "")):
                add("ERROR", p, f"{side} debe ser lowerCamelCase")
        for side in ("fromCardinality", "toCardinality"):
            if lk.get(side) not in CARDS:
                add("ERROR", p, f"{side} debe ser ONE o MANY")
        for obj, nm in ((a, lk.get("fromApiName")), (b, lk.get("toApiName"))):
            if (obj, nm) in seen_links:
                add("ERROR", p, f"nombre de link '{nm}' repetido en {obj}")
            seen_links.add((obj, nm))
            if obj in names and nm in {x.get("apiName") for x in names[obj].get("properties", [])}:
                add("ERROR", p, f"link '{nm}' choca con una propiedad de {obj}")
        linked.update((a, b))
    for n in names:
        if n not in linked and len(names) > 1:
            add("WARN", f"objectTypes({n})", "objeto sin ningun link (aislado)")
    return out
