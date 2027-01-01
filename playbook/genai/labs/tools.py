"""Turn a Python function into a tool a model can use: schema, validation, and errors that teach."""
import inspect, json, typing
from plot import record
# region tool
KIND = {str: "string", int: "integer", float: "number", bool: "boolean"}

def describe(fn):
    """Build the JSON Schema from the signature, so that it can never drift from the code."""
    props, required = {}, []
    for name, p in inspect.signature(fn).parameters.items():
        t = p.annotation; extra = {}
        if typing.get_origin(t) is typing.Literal: extra["enum"] = list(typing.get_args(t)); t = type(extra["enum"][0])
        props[name] = {"type": KIND[t], **extra}
        if p.default is inspect.Parameter.empty: required.append(name)
    return {"name": fn.__name__, "description": inspect.getdoc(fn),
            "input_schema": {"type": "object", "properties": props, "required": required, "additionalProperties": False}}

def call(fn, args):
    """Never raise at the model. Say what was wrong and what would be right."""
    s = describe(fn)["input_schema"]; wrong = []
    for k in s["required"]:
        if k not in args: wrong.append(f"'{k}' is missing")
    for k, v in args.items():
        spec = s["properties"].get(k)
        if not spec: wrong.append(f"'{k}' is not an option; use {list(s['properties'])}"); continue
        good = {"string": str, "integer": int, "number": (int, float), "boolean": bool}[spec["type"]]
        if not isinstance(v, good) or (isinstance(v, bool) and spec["type"] != "boolean"):
            wrong.append(f"'{k}' must be {spec['type']}, got {json.dumps(v)}")
        elif "enum" in spec and v not in spec["enum"]: wrong.append(f"'{k}' must be one of {spec['enum']}")
    if wrong: return {"ok": False, "error": "; ".join(wrong) + ". Fix and call again."}
    try: return {"ok": True, "result": fn(**args)}
    except Exception as e: return {"ok": False, "error": f"{type(e).__name__}: {e}"}
# endregion
def search_orders(customer: str, status: typing.Literal["open", "shipped", "returned"] = "open", limit: int = 5):
    """Find a customer's orders, newest first. Use before answering any question about a delivery."""
    return [{"id": "A17", "status": status}][:limit]
if __name__ == "__main__":
    d = describe(search_orders); assert d["input_schema"]["required"] == ["customer"] and d["input_schema"]["properties"]["status"]["enum"][0] == "open"
    assert call(search_orders, {"customer": "c1"})["ok"]; bad = call(search_orders, {"status": "lost", "limit": "5"})["error"]; assert all(w in bad for w in ("customer", "one of", "integer")); assert not call(search_orders, {"customer": "c", "limit": True})["ok"]
    record("tools", schema=d, bad=bad)
