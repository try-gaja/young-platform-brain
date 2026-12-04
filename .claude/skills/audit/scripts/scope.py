"""The scope of a CRM run, read from scope.json. Every value that names the company's CRM lives here, never in a script.
Phases 2 on read the full scope with load(); phase 1 reads the connection keys alone with load_connection().

Required: crm, pipelines (the deal pipeline labels extracted), sales_pipeline (the one the numbers read, among them),
snapshot_date (YYYY-MM-DD), and data_dir unless client_slug is given, which builds ~/Desktop/{client_slug}-data/{crm}/{date}/.
Defaulted:
- token_env: the environment variable holding the key. keychain_service: the macOS Keychain item read when it is absent.
- contact_filter: the search filters of the contacts in scope beside those on the deals; empty means every contact.
  Operators EQ and IN name in-scope values, NEQ and NOT_IN out-of-scope ones; any other operator is refused, because the
  out-of-scope probe could not read it and a contact it means to leave out would reach the counts and the account pages.
- exclude_company_types: company `type` values left out. out_of_scope_contact_values: values of the contact filter's
  property that mark a contact out of scope; contacts on deals carrying them and none of the filter's are counted.
- own_domains: the company's own domains, its own records. territories: company `country` values read beside "all".
- private_deal_label: a regex; a deal name part matching it names a private person (an enrolment, an individual) and the
  sync entity batch leaves the whole deal label off the account pages. None means no deal label is held back, so the operator is asked.
- role_field: the contact property holding the buying role, role_prefixes stripped from its values,
  role_to_function the function each role maps to.
"""
import collections, datetime, json, os

REQUIRED = ("crm", "pipelines", "sales_pipeline", "snapshot_date")
CONNECTION = ("crm", "snapshot_date")
DEFAULTS = {"token_env": "CRM_API_KEY", "keychain_service": None, "contact_filter": [], "exclude_company_types": [],
            "out_of_scope_contact_values": [], "own_domains": [], "territories": [], "role_field": None,
            "role_prefixes": [], "role_to_function": {}, "private_deal_label": None}
KNOWN = set(REQUIRED) | set(DEFAULTS) | {"data_dir", "client_slug"}
IN_OPERATORS, OUT_OPERATORS = {"EQ", "IN"}, {"NEQ", "NOT_IN"}


def require(raw: dict, keys: tuple):
    unknown = sorted(set(raw) - KNOWN)
    if unknown:
        raise ValueError(f"scope.json holds unknown keys {', '.join(unknown)}: a misspelt key would be dropped silently")
    missing = [k for k in keys if raw.get(k) in (None, "", [])]
    if not raw.get("data_dir") and not raw.get("client_slug"):
        missing.append("data_dir")
    if missing:
        raise ValueError(f"scope.json lacks {', '.join(missing)}")


def resolve(raw: dict, s: dict) -> dict:
    s["snapshot_date"] = datetime.date.fromisoformat(str(raw["snapshot_date"]))
    s["data_dir"] = os.path.expanduser(raw.get("data_dir")
                                       or f"~/Desktop/{raw['client_slug']}-data/{raw['crm']}/{s['snapshot_date'].isoformat()}/")
    return s


def build(raw: dict) -> dict:
    require(raw, REQUIRED)
    if raw["sales_pipeline"] not in raw["pipelines"]:
        raise ValueError(f"sales_pipeline {raw['sales_pipeline']!r} is not among pipelines")
    bad = sorted({f.get("operator") for f in raw.get("contact_filter") or []} - IN_OPERATORS - OUT_OPERATORS, key=str)
    if bad:
        raise ValueError(f"contact_filter operator {', '.join(map(str, bad))}: the out-of-scope probe reads EQ, IN, NEQ and NOT_IN only")
    s = {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v) for k, v in DEFAULTS.items()}
    s.update({k: v for k, v in raw.items() if not (v is None and k in DEFAULTS)})
    return resolve(raw, s)


def build_connection(raw: dict) -> dict:
    """The connection keys alone, for phase 1: it reads the schema the rest of the scope is proposed from."""
    require(raw, CONNECTION)
    s = {"token_env": DEFAULTS["token_env"], "keychain_service": None}
    s.update({k: raw[k] for k in ("crm", "token_env", "keychain_service", "client_slug") if k in raw and raw[k] is not None})
    return resolve(raw, s)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return build(json.load(f))


def load_connection(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return build_connection(json.load(f))


def values(f: dict) -> list:
    return [f["value"]] if "value" in f else list(f.get("values", []))


def out_of_scope_values(scope: dict) -> list:
    """The values that mark a contact out of scope: out_of_scope_contact_values, and the values of every NEQ or NOT_IN filter."""
    out = set(scope.get("out_of_scope_contact_values") or [])
    out |= {v for f in scope.get("contact_filter") or [] if f.get("operator") in OUT_OPERATORS for v in values(f)}
    return sorted(out)


def out_of_scope_contact(contact: dict, scope: dict) -> bool:
    """A contact out of the audit: on a filter's property it carries an out-of-scope value and none of the in-scope values
    (EQ, IN) of that property. out_of_scope_contact_values are read on the first filter's property, the values of a NEQ or
    NOT_IN filter on its own. With no filter or no out-of-scope value, every contact is in scope."""
    flt = scope.get("contact_filter") or []
    if not flt:
        return False
    props = collections.defaultdict(lambda: {"in": set(), "out": set()})
    props[flt[0]["propertyName"]]["out"] |= set(scope.get("out_of_scope_contact_values") or [])
    for f in flt:
        props[f["propertyName"]]["in" if f.get("operator", "EQ") in IN_OPERATORS else "out"] |= set(values(f))
    for prop, v in props.items():
        carried = set((contact.get("properties", {}).get(prop) or "").split(";")) - {""}
        if carried & v["out"] and not carried & v["in"]:
            return True
    return False


def window(snapshot_date: datetime.date) -> list:
    """The 12 complete months before the snapshot's month, as YYYY-MM."""
    base = snapshot_date.year * 12 + snapshot_date.month - 1
    return [f"{k // 12}-{k % 12 + 1:02d}" for k in range(base - 12, base)]


def cli(argv: list, loader=load) -> tuple:
    """`script.py <scope.json> [<day_dir>]`: the scope, and the day folder, scope.json's data_dir by default."""
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(f"usage: {os.path.basename(argv[0])} <scope.json> [<day_dir>]")
    s = loader(args[0])
    return s, args[1] if len(args) > 1 else s["data_dir"]
