"""Batch input of the sync entity variant: one account page set per main company of a deal in scope. Reads JSON, never the network.
The shared logic is imported from the audit skill's scripts (scope, crmprofile, people, baseline, winloss), never copied.
The pages follow 03-entities/org/_TEMPLATE/, three files and no fourth, in 03-entities/org/{slug}/ whatever the account's status:
a status never moves a folder. Prose a seller reads before a call, written from the CRM fields that hold up.
A contact enters as name, job title and the function and level read from it: never an email, a phone or a personal URL.
Fields that do not hold are left out: a social URL (it often names a branch or another group company), a city and country
outside the scope's territories (often a foreign subsidiary's address), an industry label where a description exists, a
description that does not name the company. The CRM's own stage metadata says which stages close a deal as won or lost.
The account status follows a mapping, a parameter: the default is provisional and the operator confirms it before the full run.
It decides what Relevance and State say, never where the page lives."""
import collections, datetime, json, os, re, shutil, sys
from typing import Optional

AUDIT_SCRIPTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "audit", "scripts"))
if AUDIT_SCRIPTS not in sys.path:
    sys.path.insert(0, AUDIT_SCRIPTS)

import scope as scope_mod
from crmprofile import filled, filled_field, norm_domain, closed_kinds, in_scope_contacts
from people import norm, seniority, function, roles, LEVELS
from baseline import BULK_BATCH
from winloss import last_stage_before_lost

ACTIVE_DAYS = 365
SILENT_DAYS = 90
LEGAL_FORMS = {"sa", "sas", "sasu", "sarl", "srl", "srls", "spa", "snc", "sl", "ltd", "limited", "inc", "gmbh", "se", "sca", "plc", "llc",
               "bv", "ag", "nv"}
FREE_MAIL = re.compile(r"^(gmail|googlemail|hotmail|outlook|live|yahoo|icloud|aol|gmx|proton|protonmail)\.")
COMMON_CAPS = {"DATA", "TOP", "DAYS"}
GROUP_WORDS = {"group", "groupe", "grupo", "gruppo"}
PARTICLES = {"de", "des", "du", "la", "le", "les", "et", "of", "and", "the", "for", "d", "l"}
ACRONYMS = {"CEO", "CFO", "CDO", "ESG", "EMEA", "HR", "RH", "IA", "AI", "IT", "MBA", "RFI"}
NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
TIMES = {1: "once", 2: "twice"}
LEVEL_WORDS = {"C-level": "C-level", "VP": "VP level", "Director or Head": "director level", "Manager or Lead": "manager level",
               "Individual contributor": "individual contributor"}
FUNCTION_WORDS = {"HR and Talent": "HR and talent", "Data, AI and Digital": "data, AI and digital", "Finance": "finance",
                  "Marketing and Sales": "marketing and sales", "General management": "general management"}
EXCLUSIONS = ("the company's own record", "personal mail domain", "main company not in the snapshot", "deal with no company")
STATUSES = ("client", "former", "prospect")
FACT_ORDER = 10 ** 15   # the [fact] row sorts first among the rows of its day


# Identity: slug, status, the main company of a deal

def slug(name, domain=None, cid=None, crm="crm") -> str:
    base = norm(name).replace("'", "")
    if not base:
        d = norm_domain(domain)
        base = d.rsplit(".", 1)[0] if "." in d else d
    tokens = [t for t in re.split(r"[^a-z0-9]+", base) if t]
    if tokens[-2:] == ["s", "a"]:
        tokens = tokens[:-2]
    tokens = dotted_form(tokens)
    while len(tokens) > 1 and tokens[-1] in LEGAL_FORMS:
        tokens.pop()
    return "-".join(tokens) or f"{crm}-{cid}"


def dotted_form(tokens: list) -> list:
    """A legal form written with dots (s.r.l.s., s.n.c., s.p.a.) splits into single letters: the trailing run of letters
    that spells one becomes that one token, so it is recognised like the form written whole."""
    for n in (4, 3, 2):
        tail = tokens[-n:]
        if len(tail) == n and all(len(t) == 1 for t in tail) and "".join(tail) in LEGAL_FORMS:
            return tokens[:-n] + ["".join(tail)]
    return tokens


def status(won_dates: list, today: datetime.date, active_days: int = ACTIVE_DAYS, active_company: Optional[bool] = None) -> str:
    """The mapping. Default, provisional: a deal won in the active_days to the snapshot makes an account a client, an older
    one a former client, none a prospect. active_company, when given, replaces the window: the operator's own answer
    to 'is this a current client', applied only to an account that has a won deal (nobody becomes a client without signing)."""
    if not won_dates:
        return "prospect"
    if active_company is not None:
        return "client" if active_company else "former"
    cutoff = (today - datetime.timedelta(days=active_days)).isoformat()
    return "client" if any(d >= cutoff for d in won_dates) else "former"


def main_company(deal_id: str, dco: dict) -> Optional[str]:
    links = dco.get(deal_id, [])
    first = [l for l in links if "Primary" in l["labels"]] or links
    return first[0]["id"] if first else None


# Cleaning what the CRM holds into what a page says

def clean(text) -> str:
    """CRM text made safe for a page line: no dash the repo bans, no pipe that splits a row, no double quote, one line."""
    s = re.sub(r"[\u2014\u2013]", "-", str(text or ""))
    s = s.replace("“", "'").replace("”", "'").replace("’", "'")
    return " ".join(s.replace("|", "/").replace('"', "'").split())


def shouting(s: str) -> bool:
    """True when the text outside parentheses has no lowercase run, the way a name typed in capitals reads."""
    return not re.search(r"[a-zà-ÿ]{2}", re.sub(r"\([^)]*\)", "", s))


def cap(word: str) -> str:
    return re.sub(r"[^\W\d_]+", lambda m: m.group(0)[:1].upper() + m.group(0)[1:].lower(), word)


def recase(s: str, keep) -> str:
    out = []
    for i, w in enumerate(s.split()):
        bare = re.sub(r"\W", "", w)
        if not bare.isalpha() or not bare.isupper():
            out.append(w)
        elif bare.lower() in PARTICLES:
            out.append(w.lower() if i > 0 else cap(w))
        elif keep(bare):
            out.append(w)
        else:
            out.append(cap(w))
    return " ".join(out)


def display_name(raw) -> str:
    toks = clean(raw).split()
    while len(toks) > 1 and re.sub(r"[^a-z]", "", toks[-1].lower()) in LEGAL_FORMS:
        toks.pop()
    s = " ".join(toks)
    return recase(s, lambda b: len(b) <= 4) if shouting(s) else s


def person_name(first, last) -> str:
    toks = clean(f"{first or ''} {last or ''}").split()
    upper = [t for t in toks if re.sub(r"\W", "", t).isupper() and len(re.sub(r"\W", "", t)) > 1]
    rest = [t for t in toks if t not in upper]
    if upper and rest:
        toks = rest + [cap(t) for t in upper]
    elif upper:
        toks = [cap(t) for t in toks]
    return " ".join(toks)


def city_name(raw) -> str:
    s = clean(raw)
    s = re.sub(r"(?i)\s*\bcedex\b.*$", "", s)
    s = re.sub(r"(?i)-\d+e?-arrondissement$", "", s)
    toks = s.split()
    digit = next((i for i, t in enumerate(toks) if re.search(r"\d", t)), None)
    if digit is not None:
        toks = toks[:digit]
        if len(toks) > 1 and toks[-1].isupper() and len(toks[-1]) <= 3:
            toks = toks[:-1]
    s = " ".join(toks)
    return recase(s, lambda b: False) if shouting(s) else " ".join(cap(t) if t.isupper() else t for t in s.split())


def about(raw) -> str:
    """The first sentence of the CRM's company description, when it is one sentence a reader can take in."""
    s = clean(raw)
    first = re.split(r"(?<=[.!?])\s+(?=[A-Z])", s)[0] if s else ""
    return first if 20 <= len(first) <= 260 else ""


def employees_phrase(raw) -> str:
    try:
        n = int(float(raw))
    except (TypeError, ValueError):
        return ""
    if n <= 0:
        return ""
    return "more than 10,000 employees" if n >= 10000 else f"about {n:,} employees"


def company_tokens(names: list, domain: str) -> set:
    toks = {t for n in names for t in slug(n).split("-")}
    stem = domain.split(".")[0] if domain else ""
    return toks | ({stem} if stem else set()) | GROUP_WORDS | LEGAL_FORMS


def names_company(part: str, tokens: set) -> bool:
    raw = dotted_form([w for w in re.split(r"[^a-z0-9]+", norm(part).replace("'", "")) if w])
    words = [w for w in raw if w not in ("s", "a", "l")]
    if raw and not words:
        return True
    return bool(words) and all(w in tokens or any(len(w) >= 4 and t.startswith(w) for t in tokens) for w in words)


def names_in(text: str, tokens: set) -> bool:
    """True when a sentence names the company, the test that tells a description of it from a slogan."""
    words = set(re.split(r"[^a-z0-9]+", norm(text).replace("'", "")))
    return any(t in words for t in tokens - GROUP_WORDS - LEGAL_FORMS if len(t) >= 3)


def deal_label(name: str, tokens: set, offer: Optional[str], private: Optional[str] = None) -> str:
    """What the deal name says beyond the company and the offer: the programme, the site, the year.
    `private` is a regex from the scope: a label matching it names a private person (an enrolment) and is left out whole."""
    parts = [p.strip() for p in clean(name).split(" - ") if p.strip()]
    if private and any(re.search(private, p) for p in parts):
        return ""
    kept = []
    for p in parts:
        words = p.split()
        while words and names_company(words[0], tokens) and len(words) > 1:
            words = words[1:]
        while words and names_company(words[-1], tokens) and len(words) > 1:
            words = words[:-1]
        p = " ".join(words)
        if names_company(p, tokens):
            continue
        if offer and norm(p).startswith(offer.lower()):
            p = p[len(offer):].strip(" ,-/")
        if re.fullmatch(r"(?i)invoice \d+ of \d+", p):
            continue
        if re.fullmatch(r"\(([^()]*)\)", p):
            p = p[1:-1]
        if p:
            p = recase(p, lambda b: (len(b) <= 4 and b not in COMMON_CAPS) or b in ACRONYMS) if shouting(p) else p
            kept.append(p[:1].upper() + p[1:])
    return ", ".join(kept)


# The accounts

def context(scope: dict, reviewed: Optional[str] = None) -> dict:
    snap = scope["snapshot_date"]
    return {"snapshot": snap, "day": snap.isoformat(), "crm": scope["crm"], "sales": scope["sales_pipeline"],
            "analysis": f"[[09-sources/research/{snap.isoformat()}-{scope['crm']}-crm-analysis.md]]",
            "reviewed": reviewed or datetime.date.today().isoformat()}


def scan(raw: dict, scope: dict) -> tuple:
    """The main company of every deal, then the companies that earn no page. Returns (deals by company id, company ids by slug,
    excluded), where excluded counts by reason the companies and deals left out, so nothing is dropped unreported."""
    own = {norm_domain(d) for d in scope["own_domains"]}
    comps = {c["id"]: c for c in raw["companies"]["records"]}
    excluded = {k: {"companies": set(), "deals": 0} for k in EXCLUSIONS}
    by_company = collections.defaultdict(list)
    for d in raw["deals"]:
        cid = main_company(d["id"], raw["assoc-deals-companies"])
        if cid is None:
            excluded["deal with no company"]["deals"] += 1
        elif cid not in comps:
            excluded["main company not in the snapshot"]["companies"].add(cid)
            excluded["main company not in the snapshot"]["deals"] += 1
        else:
            by_company[cid].append(d)
    groups = collections.defaultdict(list)
    for cid in by_company:
        p = comps[cid]["properties"]
        dom = norm_domain(p.get("domain"))
        reason = "the company's own record" if dom in own else "personal mail domain" if FREE_MAIL.match(dom) else None
        if reason:
            excluded[reason]["companies"].add(cid)
            excluded[reason]["deals"] += len(by_company[cid])
            continue
        groups[slug(p.get("name"), p.get("domain"), cid, scope["crm"])].append(cid)
    return by_company, groups, {k: {"companies": len(v["companies"]), "deals": v["deals"]} for k, v in excluded.items()}


def excluded(raw: dict, scope: dict) -> dict:
    return scan(raw, scope)[2]


def accounts(raw: dict, scope: dict, active_days: int = ACTIVE_DAYS, active_ids: Optional[set] = None,
             reviewed: Optional[str] = None) -> list:
    raw = in_scope_contacts(raw, scope)    # a contact the scope marks out of the audit is listed on no page, the org chart included
    ctx = context(scope, reviewed)
    today, sales, crm = ctx["snapshot"], ctx["sales"], ctx["crm"]
    own = {norm_domain(d) for d in scope["own_domains"]}
    prefixes, role_field = tuple(scope["role_prefixes"]), scope.get("role_field")
    territories, private = set(scope["territories"]), scope.get("private_deal_label")
    stages = {sid: (p["label"], s["label"]) for p in raw["pipelines"] for s in p.get("stages", []) for sid in [s["id"]]}
    kinds = closed_kinds(raw["pipelines"])
    labels = {sid: lab for sid, (_, lab) in stages.items()}
    ctx["won_labels"] = {labels[sid] for sid, k in kinds.items() if k == "won"}
    lost_ids = {sid for sid, k in kinds.items() if k == "lost"}
    rank = {s["id"]: s.get("displayOrder", i) for p in raw["pipelines"] for i, s in enumerate(p.get("stages", []))}   # the CRM's display order
    comps = {c["id"]: c for c in raw["companies"]["records"]}
    contacts = {c["id"]: c for c in raw["contacts"]}
    owners = {str(o["id"]): o for o in raw["owners"]}
    dco, dc = raw["assoc-deals-companies"], raw["assoc-deals-contacts"]
    closes = collections.Counter(d["properties"]["closedate"][:10] for d in raw["deals"]
                                 if kinds.get(d["properties"].get("dealstage")) and stages[d["properties"]["dealstage"]][0] == sales
                                 and d["properties"].get("closedate"))

    def owner(oid):
        o = owners.get(str(oid)) if oid else None
        return (person_name(o.get("firstName"), o.get("lastName")), bool(o.get("archived"))) if o else ("", True)

    by_company, groups, _ = scan(raw, scope)

    out = []
    for s, cids in groups.items():
        cids = sorted(cids, key=int)
        primary = sorted(cids, key=lambda c: (-len(by_company[c]), int(c)))[0]
        recs = [comps[primary]["properties"]] + [comps[c]["properties"] for c in cids if c != primary]
        pick = lambda f: next((r.get(f) for r in recs if filled(r.get(f))), "")
        domain = norm_domain(pick("domain"))
        tokens = company_tokens([r.get("name") for r in recs if r.get("name")] + [s], domain)

        rows = []
        for d in (d for c in cids for d in by_company[c]):
            p = d["properties"]
            sid = p.get("dealstage")
            pl, st = stages.get(sid, ("", ""))
            offer = raw["dealtypes"].get(p.get("dealtype"))
            closed = (p.get("closedate") or "")[:10]
            amount = None
            if filled_field("amount", p.get("amount")):
                try:
                    amount = int(round(float(p["amount"])))
                except ValueError:
                    pass
            outcome = kinds.get(sid)
            rows.append({"id": d["id"], "label": deal_label(p.get("dealname"), tokens, offer, private), "pipeline": pl, "stage": st,
                         "outcome": outcome, "rank": rank.get(sid, 0), "offer": offer, "amount": amount,
                         "currency": p.get("deal_currency_code") or "", "created": (p.get("createdate") or "")[:10], "closed": closed,
                         "owner": owner(p.get("hubspot_owner_id")),
                         "batch": closes[closed] if outcome and pl == sales and closes[closed] >= BULK_BATCH else 0,
                         "lost_after": last_stage_before_lost(d, labels, lost_ids) if outcome == "lost" else None,
                         "last_activity": (p.get("notes_last_updated") or "")[:10], "contacts": [l["id"] for l in dc.get(d["id"], [])]})
        rows.sort(key=lambda r: (r["created"], int(r["id"])))
        won = sorted(r["closed"] for r in rows if r["pipeline"] == sales and r["outcome"] == "won" and r["closed"])

        people = {}
        for r in rows:
            for k in r["contacts"]:
                cp = contacts.get(k, {}).get("properties", {})
                if norm_domain((cp.get("email") or "").split("@")[-1]) in own:
                    continue
                name = person_name(cp.get("firstname"), cp.get("lastname"))
                if not name:
                    continue
                key = norm(name)
                if key not in people:
                    title = clean(cp.get("jobtitle"))
                    people[key] = {"name": name, "title": title, "function": function(title),
                                   "seniority": seniority(title, cp.get("hs_seniority")),
                                   "roles": roles(cp.get(role_field) if role_field else None, prefixes), "deals": set()}
                people[key]["deals"].add(r["id"])

        company_owner = owner(pick("hubspot_owner_id"))
        current = company_owner[0] if company_owner[0] and not company_owner[1] else next(
            (r["owner"][0] for r in reversed(rows) if r["owner"][0] and not r["owner"][1]), "")
        industry = pick("industry")
        name = display_name(pick("name")) or domain or f"{crm} company {primary}"
        country = clean(pick("country"))
        listed = bool(set(cids) & active_ids) if active_ids is not None else None
        out.append({"slug": s, "company_ids": cids, "name": name, "domain": domain, "country": country,
                    "in_territory": country in territories, "city": city_name(pick("city")),
                    "industry": raw["industries"].get(industry, clean(industry).replace("_", " ").title()),
                    "employees": employees_phrase(pick("numberofemployees")),
                    "about": next((a for a in [about(pick("description"))] if a and names_in(a, tokens)), ""),
                    "owner": current, "deals": rows, "won": won, "people": list(people.values()),
                    "status": status(won, today, active_days, listed), "ctx": ctx})
    return sorted(out, key=lambda a: (STATUSES.index(a["status"]), a["slug"]))


# Words

def plural(n: int, word: str) -> str:
    return f"{NUMBERS.get(n, n)} {word}" + ("" if n == 1 else "s")


def joined(items: list) -> str:
    if not items:
        return ""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def money(r: dict) -> str:
    return f"{r['amount']:,} {r['currency']}".strip() if r["amount"] else ""


def article(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def offer_deal(r: dict) -> str:
    return f"{article(r['offer'])} {r['offer']} deal" if r["offer"] else "a deal"


def other_pipeline(r: dict) -> str:
    return f"a deal in the {r['pipeline']} pipeline" if r["pipeline"] else "a deal in no pipeline in scope"


def ref(r: dict, sales: str) -> str:
    if r["pipeline"] != sales:
        return other_pipeline(r) + (f" for {r['label']}" if r["label"] else "")
    base = f"the {r['offer']} deal" if r["offer"] else "the deal"
    return f"{base} {r['label']}" if r["label"] else f"{base} opened on {r['created']}"


def sentence(s: str) -> str:
    return s[:1].upper() + s[1:]


def description(name: str, *tails: str) -> str:
    """The first tail that fits 60 characters beside the full name, else the last one beside the name cut at a word."""
    for tail in tails:
        if len(name) + len(tail) <= 60:
            return f'"{name}{tail}"'
    room = 60 - len(tails[-1])
    cut = name[:room].rsplit(" ", 1)[0] if " " in name[:room] else name[:room]
    return f'"{cut.rstrip(" ,.-(")}{tails[-1]}"'


def frontmatter(desc: str, tags: str, ctx: dict, extra: str = "") -> str:
    return (f"---\nstatus: emergent\nscope: company\ndescription: {desc}\nlast-reviewed: {ctx['reviewed']}\n"
            f"tags: [{tags}]\nrelated: []\n{extra}---\n\n")


def source(acc: dict) -> str:
    ctx = acc["ctx"]
    return ", ".join(f"{ctx['crm']}:company_{c}" for c in acc["company_ids"]) + ", " + ctx["analysis"]


def marker(acc: dict) -> str:
    return f"<!-- observed: {acc['ctx']['day']} | status: active | trust: candidate | weight: 0.9 | source: {source(acc)} -->"


def is_open(r: dict) -> bool:
    return r["outcome"] is None


def open_deals(acc: dict) -> list:
    return sorted((r for r in acc["deals"] if is_open(r)), key=lambda r: (r["created"], int(r["id"])), reverse=True)


def closed_sales(acc: dict) -> list:
    return [r for r in acc["deals"] if r["pipeline"] == acc["ctx"]["sales"] and r["outcome"]]


def silent_since(r: dict, snapshot: datetime.date) -> Optional[str]:
    last = r["last_activity"] or r["created"]
    return last if last and (snapshot - datetime.date.fromisoformat(last)).days > SILENT_DAYS else None


def wait(r: dict, ctx: dict) -> str:
    """One open deal as what we wait for, and from whom, with no CRM field: no stage, amount, owner or close date."""
    sales = ctx["sales"]
    if r["pipeline"] != sales:
        return sentence(f"{ref(r, sales)}: its next step, not recorded, from its owner in the CRM.")
    quiet = silent_since(r, ctx["snapshot"])
    if quiet:
        return sentence(f"{ref(r, sales)}: a next step or a close as lost, from its owner, silent since {quiet}.")
    return sentence(f"{ref(r, sales)}: its next step, which the CRM does not record, from its owner.")


def waiting(acc: dict) -> list:
    """Waiting for: two lines at most, per the State rules of 03-entities/CLAUDE.md."""
    opn, ctx = open_deals(acc), acc["ctx"]
    if not opn:
        return ["- /"]
    if len(opn) <= 2:
        return [f"- {wait(r, ctx)}" for r in opn]
    return [f"- {wait(opn[0], ctx)}", f"- The {NUMBERS.get(len(opn) - 1, len(opn) - 1)} other open deals: their next steps, from their owners in the CRM."]


# The three files

def summary(acc: dict) -> str:
    """Who they are, from the CRM fields that hold up: the description that names them, else the industry, then size and place."""
    first = ", ".join(x for x in ((None if acc["about"] else acc["industry"]), acc["employees"]) if x)
    where = ", ".join(x for x in (acc["city"], acc["country"]) if x) if acc["in_territory"] else ""
    facts = " ".join(x for x in ((sentence(first) + "." if first else ""), (f"Based in {where}." if where else "")) if x)
    return "\n\n".join(x for x in ((f'"{acc["about"]}"' if acc["about"] else ""), facts) if x)


def render_page(acc: dict, delivery: bool = False) -> str:
    """{slug}.md: Summary, Relevance, Anchors, State, the four sections of the template. delivery: the client's delivery
    report exists at 04-customers/{slug}/management/latest.md, and State links it."""
    ctx = acc["ctx"]
    day, sales = ctx["day"], ctx["sales"]
    kind, rows, opn = acc["status"], acc["deals"], open_deals(acc)
    won = [r for r in closed_sales(acc) if r["outcome"] == "won"]
    lost = [r for r in closed_sales(acc) if r["outcome"] == "lost"]
    short = lambda rs: joined(list(dict.fromkeys(r["offer"] for r in rs if r["offer"])))
    offered = short(won) if won else short(rows)
    head = {"client": "client", "former": "former client", "prospect": "prospect for" if offered else "prospect"}[kind]
    tails = [f": {head}{' ' if kind == 'prospect' else ', '}{offered}" if offered else f": {head}", f": {head.replace(' for', '')}"]
    out = frontmatter(description(acc["name"], *tails), "entity, org", ctx, f"id: {acc['slug']}\n")
    out += f"# {acc['name']}\n\n<!-- ground-default: observed: {day} | status: active | trust: candidate | weight: 0.9 | source: {source(acc)} -->\n\n"
    out += f"## Summary\n{summary(acc) or 'The CRM holds no description, size or location for them.'}\n\n"

    offers = lambda rs: joined(list(dict.fromkeys(r["offer"] or "an unrecorded offer" for r in rs)))
    currencies = {r["currency"] for r in won if r["amount"]}
    total = sum(r["amount"] for r in won if r["amount"]) if len(currencies) == 1 else 0
    worth = f", {total:,} {next(iter(currencies))}".rstrip() + " where an amount is recorded" if total else ""
    if kind == "client":
        why = (f"A client: {plural(len(won), 'deal')} won between {acc['won'][0]} and {acc['won'][-1]}, for {offers(won)}{worth}."
               if len(won) > 1 else f"A client since {acc['won'][-1]}, when {offer_deal(won[0])} was won{worth}.")
    elif kind == "former":
        why = (f"A former client: {plural(len(won), 'deal')} won between {acc['won'][0]} and {acc['won'][-1]}, for {offers(won)}{worth}, and nothing won since."
               if len(won) > 1 else f"A former client: {offer_deal(won[0])} won on {acc['won'][0]}{worth}, and nothing won since.")
    else:
        start = rows[0]["created"]
        if lost and opn:
            why = f"Worked since {start} for {offers(rows)} without a win: {NUMBERS.get(len(lost), len(lost))} lost, {NUMBERS.get(len(opn), len(opn))} still open."
        elif opn:
            why = f"Worked since {start} for {offers(rows)}: {plural(len(opn), 'deal')} open, none closed yet."
        elif lost:
            why = f"Worked between {start} and {max(r['closed'] for r in lost)} for {offers(rows)}: {plural(len(lost), 'deal')} lost, none won."
        else:
            why = f"Worked since {start} for {offers(rows)}: no deal of the sales pipeline, none won."
    out += f"## Relevance\n{why}\n\n"

    anchors = "    linkedin:\n" + f"    {'domain:'.ljust(10)} {acc['domain'] or '/'}\n" + \
              "".join(f"    {'crm:'.ljust(10)} {ctx['crm']}:{c}\n" for c in acc["company_ids"])
    out += f"## Anchors\n\n{anchors}\n"

    st = {"client": "A client", "former": "A former client", "prospect": "A prospect, never won"}[kind]
    best = max((r for r in opn if r["pipeline"] == sales), key=lambda r: r["rank"], default=None)
    if opn:
        st += f", {plural(len(opn), 'deal')} open" + (f", the most advanced at {best['stage']}" if best else "") + "."
    else:
        st += ", nothing open."
    st += " Read from the CRM: the last thing recorded, not the last thing that happened."
    if delivery and kind == "client":
        st += f" Delivery: [[04-customers/{acc['slug']}/management/latest.md]]."
    out += f"## State\nAs of {day}. {st}\n\nWaiting for:\n" + "\n".join(waiting(acc)) + "\n"
    return out


def moved_from_won(r: dict, ctx: dict) -> bool:
    """True when the last stage a lost deal passed through is a stage that closes as won."""
    return r["lost_after"] in ctx["won_labels"]


def deal_tags(acc: dict) -> dict:
    if len(open_deals(acc)) < 2:
        return {}
    tags, used = {}, collections.Counter()
    for r in acc["deals"]:
        base = slug(r["label"]) if r["label"] else slug(r["offer"] or "deal")
        used[base] += 1
        tags[r["id"]] = base if used[base] == 1 else f"{base}-{used[base]}"
    return tags


def history_line(r: dict, tag: Optional[str], ctx: dict) -> tuple:
    sales, crm = ctx["sales"], ctx["crm"]
    label = f", {r['label']}" if r["label"] else ""
    amount = f", {money(r)}" if money(r) else ""
    who = f" Owner {r['owner'][0]}." if r["owner"][0] else ""
    if r["pipeline"] != sales:
        date, text = r["created"], f"[action] Opened {other_pipeline(r)}" + (f" for {r['label']}" if r["label"] else "") + f"{amount}.{who}"
    elif is_open(r):
        date, text = r["created"], f"[action] Opened {offer_deal(r)}{label}{amount}.{who}"
    else:
        date = r["closed"] or r["created"]
        if r["outcome"] == "won":
            text = f"[outcome] Won {offer_deal(r)}{label}{amount}, opened {r['created']}.{who}"
        else:
            how = (", recorded as won and then moved to lost" if moved_from_won(r, ctx)
                   else f", last at {r['lost_after']}" if r["lost_after"] != "(none recorded)" else "")
            text = f"[outcome] Lost {offer_deal(r)}{label}{amount}{how}, opened {r['created']}.{who}"
        if r["batch"]:
            text += f" Closed with {r['batch'] - 1} other deals the same day."
        if not r["closed"]:
            text += " No close date recorded."
    line = f"- {date} {text} | src: {crm}:deal_{r['id']}" + (f" | deal: {tag}" if tag else "")
    return date, int(r["id"]), line


def fact_line(acc: dict) -> Optional[tuple]:
    """The [fact] row for what Summary says, dated the day the CRM was read: Summary is rewritten from history.md."""
    text = summary(acc).replace("\n\n", " ")
    if not text:
        return None
    ctx = acc["ctx"]
    src = ", ".join(f"{ctx['crm']}:company_{c}" for c in acc["company_ids"])
    return ctx["day"], FACT_ORDER, f"- {ctx['day']} [fact] {text} | src: {src}"


def render_history(acc: dict) -> str:
    ctx = acc["ctx"]
    tags = deal_tags(acc)
    rows = [history_line(r, tags.get(r["id"]), ctx) for r in acc["deals"]] + [x for x in [fact_line(acc)] if x]
    lines = sorted(rows, reverse=True)
    out = frontmatter(description(acc["name"], " timeline, typed and append-only", ": timeline"), "entity, history", ctx)
    out += (f"# {acc['name']}, history\n\nAppend-only, six typed kinds, newest first. Backfilled from the CRM read on "
            f"{ctx['day']}, one row per deal and one `[fact]` for what the CRM says they are; native rows follow from here.\n\n")
    return out + "\n".join(l for _, _, l in lines) + "\n"


def person_line(p: dict, n_deals: int) -> str:
    on = f", on {len(p['deals'])} of its {n_deals} deals" if n_deals > 1 else ""
    if not p["title"]:
        filed = f", filed under {joined(p['roles'])}" if p["roles"] else ""
        return f"- {p['name']}, no job title in the CRM{filed}{on}."
    fn = FUNCTION_WORDS.get(p["function"])
    lv = LEVEL_WORDS.get(p["seniority"])
    read = ", ".join(x for x in (fn, lv) if x)
    return f"- {p['name']} ({p['title']})" + (f", {read}" if read else "") + f"{on}."


def render_org_chart(acc: dict) -> Optional[str]:
    """Born from the second person, per 03-entities/org/README.md."""
    if len(acc["people"]) < 2:
        return None
    ctx = acc["ctx"]
    order = lambda p: (LEVELS.index(p["seniority"]) if p["seniority"] in LEVELS else len(LEVELS), p["name"])
    out = frontmatter(description(acc["name"], ": the people on its deals", ": people"), "entity, org-chart", ctx)
    out += (f"# {acc['name']}, org chart\n\nCurrent roster only. A join or a departure is a `[signal]` line in the account's "
            f"`history.md` FIRST; this file is updated in place right after, never the other way round.\n\n"
            f"**This roster is partial by construction.** It holds the people the CRM links to the company's deals on {ctx['day']}: "
            f"an absence below is somebody never entered on a deal, never somebody checked for and not found.\n\n{marker(acc)}\n")
    return out + "\n".join(person_line(p, len(acc["deals"])) for p in sorted(acc["people"], key=order)) + "\n"


def delivery_report(acc: dict, brain: Optional[str]) -> bool:
    return bool(brain) and os.path.isfile(os.path.join(brain, "04-customers", acc["slug"], "management", "latest.md"))


def files(acc: dict, brain: Optional[str] = None) -> dict:
    """The three files of the template and no fourth: {slug}.md, history.md, and org-chart.md from the second person."""
    out = {f"{acc['slug']}.md": render_page(acc, delivery_report(acc, brain)), "history.md": render_history(acc)}
    chart = render_org_chart(acc)
    if chart is not None:
        out["org-chart.md"] = chart
    return out


def three_first(accs: list) -> list:
    """One account per status where the status exists, the one with the most deals (ties by slug): what the operator sees first."""
    out = []
    for st in STATUSES:
        pool = [a for a in accs if a["status"] == st]
        if pool:
            out.append(min(pool, key=lambda a: (-len(a["deals"]), a["slug"])))
    return out


def home(acc: dict, brain: str) -> str:
    """03-entities/org/{slug}/, whatever the status: a company page never moves."""
    return os.path.join(brain, "03-entities", "org", acc["slug"])


def write(acc: dict, brain: str, replace: bool = False) -> list:
    """The account's files, rendered whole before the folder is made, so a render that fails leaves nothing on disk;
    a write that fails halfway removes the folder it made. An existing page is refused unless replace is asked."""
    folder = home(acc, brain)
    old = os.path.exists(folder)
    if old and not replace:
        raise FileExistsError(folder)
    pages = files(acc, brain)
    if old:
        shutil.rmtree(folder)
    os.makedirs(folder)
    written = []
    try:
        for name, text in pages.items():
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(text)
            written.append(os.path.relpath(os.path.join(folder, name), brain))
    except OSError:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return written


def load(day_dir: str) -> dict:
    raw = {}
    for name in ("pipelines", "deals", "companies", "contacts", "owners", "assoc-deals-companies", "assoc-deals-contacts"):
        with open(os.path.join(day_dir, "raw", f"{name}.json"), encoding="utf-8") as f:
            raw[name] = json.load(f)
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    opts = lambda kind, prop: {o["value"]: o["label"] for p in schema["objects"][kind]["properties"] if p["name"] == prop
                               for o in p.get("options", [])}
    raw["dealtypes"], raw["industries"] = opts("deals", "dealtype"), opts("companies", "industry")
    return raw


def option(args: list, name: str, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def main(argv: list):
    """entities_from_crm.py <scope.json> [--brain DIR] [--active-days N] [--active-file F]
         --list | --first-three [--write] | --write SLUG... | --write-all [--replace] [--paths]"""
    args = argv[1:]
    if not args or args[0].startswith("--"):
        raise SystemExit(main.__doc__)
    scope = scope_mod.load(args[0])
    rest = args[1:]
    brain = os.path.expanduser(option(rest, "--brain", "."))
    days = int(option(rest, "--active-days", ACTIVE_DAYS))
    afile = option(rest, "--active-file")
    active = None
    if afile:
        with open(os.path.expanduser(afile), encoding="utf-8") as f:
            active = {l.strip() for l in f if l.strip() and not l.startswith("#")}
    source = os.path.join("09-sources", "research", f"{scope['snapshot_date'].isoformat()}-{scope['crm']}-crm-analysis.md")
    if ("--write" in rest or "--write-all" in rest) and not os.path.exists(os.path.join(brain, source)):
        raise SystemExit(f"STOP: no source, {source} does not exist in the brain: the audit's source page lands first, nothing is written")
    flags_with_value = {"--brain", "--active-days", "--active-file"}
    skip = {rest.index(f) + 1 for f in flags_with_value if f in rest}
    picked = [a for i, a in enumerate(rest) if not a.startswith("--") and i not in skip]
    accs = accounts(load(scope["data_dir"]), scope, days, active)
    replace = "--replace" in rest
    if replace and "--write-all" in rest:
        raise SystemExit("--replace deletes the folder of an account: name the slugs, never --write-all")
    by_status = collections.Counter(a["status"] for a in accs)
    merged = {a["slug"]: a["company_ids"] for a in accs if len(a["company_ids"]) > 1}
    if "--list" in rest or ("--first-three" in rest and "--write" not in rest):
        for a in (three_first(accs) if "--first-three" in rest else accs):
            print(f"{a['status']:<10} {a['slug']:<45} {a['name']} [{', '.join(a['company_ids'])}]")
        print(len(accs), "accounts", dict(by_status), "merged:", merged)
        print("excluded, no page:", {k: v for k, v in excluded(load(scope["data_dir"]), scope).items() if v["companies"] or v["deals"]})
        return
    if "--first-three" in rest:
        todo = three_first(accs)
    elif "--write-all" in rest:
        todo = accs
    else:
        missing = set(picked) - {a["slug"] for a in accs}
        if missing:
            raise SystemExit(f"no such account: {sorted(missing)}")
        todo = [a for a in accs if a["slug"] in picked]
    paths, skipped, failed = [], [], []
    for a in todo:     # each account is its own write: one that fails is reported with its reason and the others go on
        try:
            if os.path.exists(home(a, brain)) and not replace:
                skipped.append(a["slug"])     # never rewritten and never moved: a changed status is a State to propose
                continue
            paths += write(a, brain, replace)
        except Exception as e:
            failed.append(f"FAILED: {a['slug']}, {type(e).__name__}: {e}")
    if "--paths" in rest:
        print("\n".join(paths))
    for m in failed:
        print(m, file=sys.stderr)
    print(len(todo) - len(skipped) - len(failed), "accounts,", len(paths), "files written;", len(skipped),
          "skipped, a page already exists:", skipped,
          f"; {len(failed)} failed, each named above with its reason", file=sys.stderr)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv)
