"""Renders the CRM analysis source page and the audit report a client reads, from the derived files. Reads JSON, never the network.
Every sentence is a fixed template filled from derived values: a number in the output that no derived value holds is a defect.
Labels the client's CRM holds (stages, offers, industries, countries) come from the derived files and the scope, never from this file.
`derived` is {"profile", "baseline", "winloss", "people", "tables"}, the five JSON files of derived/ loaded by name.
Usage: report.py <scope.json> [<day_dir>]   writes derived/audit-report.md and derived/crm-analysis-source.md."""
import calendar, datetime, json, os, sys
from baseline import SMALL_SAMPLE
from people import rule_lines
from scope import cli, out_of_scope_values

GAP_FACTOR = 2          # two meeting counts further apart than this factor leave no usable number
VENDORS = {"hubspot": "HubSpot"}
PLACEHOLDER = {"(no titled contact)": "No contact on the deal with a job title", "(no contact)": "No contact on the deal",
               "(unclassified)": "A contact whose title fits no level", "(none)": "None recorded"}
RULES_HEADING = "## How a job title becomes a level and a function"
SECTIONS = ("1. What this report covers", "2. The state of the data", "3. The starting numbers",
            "4. What the closed deals have in common", "5. Who sits on the deals", "6. Next: the data model")


def num(x) -> str:
    if x is None:
        return "/"
    if isinstance(x, float):
        return f"{int(x):,}" if x == int(x) else str(round(x, 1))
    return f"{x:,}"


def share(w, l):
    """Won as a percentage of won plus lost, half up, None when nothing closed."""
    return int(100 * w / (w + l) + 0.5) if w + l else None


def counts(c: dict) -> str:
    """'W won, L lost' and, from SMALL_SAMPLE closed deals up, the share won."""
    s = f"{c['won']} won, {c['lost']} lost"
    p = share(c["won"], c["lost"]) if c["won"] + c["lost"] >= SMALL_SAMPLE else None
    return s + (f", {p}% won" if p is not None else "")


def ddmmyyyy(iso: str) -> str:
    """The inline date of the audit report, the document the client reads: DD-MM-YYYY, day first and never without its year."""
    return datetime.date.fromisoformat(iso[:10]).strftime("%d-%m-%Y")


def iso_day(iso: str) -> str:
    """The date of the source page, a durable page of the brain: YYYY-MM-DD."""
    return datetime.date.fromisoformat(iso[:10]).isoformat()


def month_year(ym: str) -> str:
    y, m = ym.split("-")
    return f"{calendar.month_name[int(m)]} {y}"


def listing(items: list) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def plural(n, word: str, many: str = "") -> str:
    """'1 deal', '2 deals', '1,204 companies': the count with thousands separators and the noun it agrees with."""
    return f"{num(n)} {word if n == 1 else many or word + 's'}"


def verb(n, one: str, many: str) -> str:
    return one if n == 1 else many


def code(cur: dict) -> str:
    """' EUR' when the deals given share one named currency, '' when they name none."""
    named = [k for k in cur if k != "(none)"]
    return f" {named[0]}" if len(cur) == 1 and named else ""


def split(cur: dict) -> str:
    """'5 are in EUR and 2 are in USD': the deals of several currencies, counted by currency."""
    return listing([f"{num(n)} {verb(n, 'is', 'are')} in {k}" if k != "(none)" else f"{num(n)} {verb(n, 'records', 'record')} no currency"
                    for k, n in cur.items()])


DEFAULT_CURRENCY = "No deal records a currency, so the amount is in the CRM's default currency."
IN_DEFAULT = " in the CRM's default currency"


def pct(n, total) -> str:
    return f"{n:,} of {total:,} ({int(100 * n / total + 0.5) if total else 0}%)"


def bullet(head: str, body: str = "", *notes: str) -> list:
    return [f"- **{head}**" + (f" {body}" if body else "")] + [f"  {n}" for n in notes if n]


def starting(head: str, body: str, reliability: str) -> list:
    return bullet(head, body, f"Reliability: {reliability}")


def vendor(scope: dict) -> str:
    return VENDORS.get(scope["crm"], scope["crm"].capitalize())


class Ctx:
    """The derived values a section reads, with the names the templates use."""

    def __init__(self, derived: dict, scope: dict, dates=ddmmyyyy, rules: str = "the source page of this audit lists"):
        self.d, self.scope, self.rules = derived, scope, rules
        self.p, self.b, self.w, self.pe, self.t = (derived[k] for k in ("profile", "baseline", "winloss", "people", "tables"))
        self.pipeline = self.b["sales_pipeline"]
        self.territories = list(self.b.get("territories", []))
        self.day = dates(self.b["today"])
        self.year = self.b["today"][:4]
        self.won, self.lost = self.w["closed"]["won"], self.w["closed"]["lost"]
        self.closed = self.won + self.lost
        self.role_field = scope.get("role_field")
        self.small = self.t.get("small_corpus", self.closed < SMALL_SAMPLE)
        self.sales = self.p["deals"]["sales_pipeline"]
        self.labels = self.p["contacts"].get("field_labels", {})
        o = self.b["all"]["open_pipeline"]
        self.amount_gap = o["deals_with_amount"] < o["deals"]
        k, cont = self.p["contacts"]["key_fields"], self.p["contacts"]
        self.title_gap = bool(cont["total"]) and k.get("jobtitle", 0) * 2 < cont["total"]
        self.role_gap = bool(self.role_field) and bool(cont["total"]) and k.get(self.role_field, 0) * 2 < cont["total"]
        comp = self.p["companies"]
        self.dup_gap = bool(cont["duplicate_name_company"] or cont["duplicate_emails"] or comp["duplicate_names"] or comp["duplicate_domains"])

    def yr(self, y: str) -> str:
        """A year as the report names it: the snapshot's own year has not ended, so it reads 'up to' the snapshot day."""
        return f"{y} up to {self.day}" if y == self.year else y

    def label(self, field: str) -> str:
        """A contact field by its schema label, its API name when the schema holds none."""
        return self.labels.get(field, field)

    def meet(self, kind: str, area: str):
        m = self.b["meetings"].get(f"{kind} / {area}")
        return m["average_12_months"] if m else None

    def reasons_empty(self) -> bool:
        return (bool(self.closed) and self.sales["closed_won_without_reason"] >= self.won
                and self.sales["closed_lost_without_reason"] >= self.lost)


def where(parts: list) -> str:
    """', N in X' for each territory."""
    return "".join(f", {num(v)} in {t}" for t, v in parts)


# ---------------------------------------------------------------- grades

def grade_meetings(mn, mx, pipeline: str) -> str:
    if mx == 0:
        return "not measured. No meeting is logged in the twelve months, so there is no count to grade."
    if not mn or mx is None or mx > GAP_FACTOR * mn:
        return (f"not reliable. The two counts are far apart: {num(mn)} a month on deals, {num(mx)} a month on the deals of {pipeline} or the "
                "companies that have one, which can include delivery sessions, and a meeting that no deal links is missing from the first.")
    return (f"a bound, a minimum. Meetings that no deal links are missing from it; counting every meeting on a deal of {pipeline} or with a "
            f"company that has one gives {num(mx)} a month, a maximum.")


def grade_meetings_unread() -> str:
    return "not measured. The CRM key the audit read through opens no meeting."


def grade_open_count(stale: int) -> str:
    if stale:
        return (f"a bound, a maximum. Of the open deals in the extract, {num(stale)} {verb(stale, 'has', 'have')} had no logged activity for more "
                f"than ninety days, so the count includes {verb(stale, 'a deal that is', 'deals that are')} no longer in play.")
    return "reliable. No open deal has been silent for more than ninety days."


def stale_and_past(stale: int, past: int) -> str:
    """The open deals that leave a sum high: silent for ninety days, past their close date."""
    parts = ([f"{plural(stale, 'open deal')} {verb(stale, 'has', 'have')} had no activity for more than ninety days"] if stale else []) + \
            ([f"{plural(past, 'open deal')} {verb(past, 'is', 'are')} past {verb(past, 'its', 'their')} close date"] if past else [])
    return " and ".join(parts)


def grade_open_value(open_n: int, with_amount: int, stale: int, past: int, cur: dict = None) -> str:
    if not open_n:
        return "reliable. There is no open deal."
    if cur and len(cur) > 1:
        return "not measured. The amounts do not share one currency and the snapshot holds no exchange rate."
    short = (f"Only {num(with_amount)} of the {plural(open_n, 'open deal')} {verb(with_amount, 'carries', 'carry')} an amount"
             if with_amount else "No open deal carries an amount")
    if with_amount < open_n and (stale or past):
        return f"not reliable in either direction. {short}, which leaves the sum low. {stale_and_past(stale, past)}, which leaves it high."
    if with_amount < open_n:
        return f"a bound, a minimum. {short}."
    if stale or past:
        return f"a bound, a maximum. {stale_and_past(stale, past)}."
    return "reliable. Every open deal carries an amount and none is silent or overdue."


def grade_cycle(cy: dict) -> str:
    s, n, bulk = cy["won_within_7_days_of_creation"], cy["won_all_time"]["n"], cy["left_out_bulk_closed"]
    if n < SMALL_SAMPLE:
        return f"not reliable. {plural(n, 'won deal')} measured is a small sample."
    left = f" {plural(bulk, 'deal')} closed in batches {verb(bulk, 'is', 'are')} left out." if bulk else ""
    if s:
        return (f"a bound, a minimum for won deals. {plural(s, 'won deal')} closed within seven days of being created, most likely entered at "
                f"signature, and {verb(s, 'it pulls', 'they pull')} the median down." + left)
    return "reliable. No won deal was entered within a week of its creation." + left


def grade_small(n: int, word: str) -> str:
    if n < SMALL_SAMPLE:
        return f"not reliable. {plural(n, word)} is a small sample."
    return f"reliable. It rests on {plural(n, word)}."


def grade_win_year(cy: dict, years: dict, closed: int) -> str:
    if closed < SMALL_SAMPLE:
        return f"not reliable. {plural(closed, 'closed deal')} is a small sample."
    small = sorted(y for y, r in years.items() if r["won"] + r["lost"] < SMALL_SAMPLE)
    if cy["left_out_bulk_closed"]:
        return ("not reliable by year. Batch clean-ups move losses into the year they are done: "
                f"{plural(cy['left_out_bulk_closed'], 'closed deal')} share their close date with at least four others.")
    if small:
        return f"not reliable for {listing(small)}, where fewer than ten deals closed."
    return "reliable. No batch close and no year with fewer than ten closed deals."


def grade_win_total(cy: dict, closed: int) -> str:
    s = cy["won_within_7_days_of_creation"]
    if closed < SMALL_SAMPLE:
        return f"not reliable. {plural(closed, 'closed deal')} is a small sample."
    if s:
        return (f"a bound, a maximum. {plural(s, 'won deal')} closed within seven days of creation, most likely entered at signature. "
                "A deal entered only at signature adds a win, and a sale lost before it was entered adds nothing.")
    return "reliable. No won deal was closed within a week of its creation."


# ---------------------------------------------------------------- section 1

def section_1(c: Ctx) -> list:
    deals, comp, cont = c.p["deals"], c.p["companies"], c.p["contacts"]
    pipes = {}
    for k, v in deals["by_stage"].items():
        pipes[k.split(" / ")[0]] = pipes.get(k.split(" / ")[0], 0) + v
    years = sorted(deals.get("by_year", {}))
    where_ = listing([f"{num(n)} in the {p} pipeline" for p, n in pipes.items()])
    made = ("" if not years else f" {verb(deals['total'], 'It was', 'They were all')} created in {years[0]}." if len(years) == 1
            else f" They were created between {years[0]} and {years[-1]}.")
    L = [f"- Your {vendor(c.scope)} as it stood on {c.day}, the {c.pipeline} pipeline and the records around it.",
         f"- {plural(deals['total'], 'deal')}: {where_}." + made]
    L.append(f"- The {plural(comp['total'], 'company', 'companies')} and {plural(cont['total'], 'contact')} linked to those deals or in the scope of the audit.")
    left = []
    if c.scope.get("exclude_company_types"):
        left.append(f"companies of type {listing(c.scope['exclude_company_types'])}" + (f" ({comp['excluded_by_type']:,})" if comp.get("excluded_by_type") else ""))
    if out_of_scope_values(c.scope):
        left.append(f"contacts marked {listing(out_of_scope_values(c.scope))}")
    if left:
        L.append(f"- Left out: {listing(left)}.")
    country = c.sales["by_country"]
    none, no_company = country.get("(none)", 0), country.get("(no company)", 0)
    parts = [f"{plural(country[t], 'deal')} {verb(country[t], 'is', 'are')} in {t}" for t in c.territories if t in country]
    parts += [f"{plural(none, 'deal')} {verb(none, 'has', 'have')} no country"] if none else []
    parts += [f"{plural(no_company, 'deal')} {verb(no_company, 'has', 'have')} no company in the scope of the audit"] if no_company else []
    counted = (f" In the {c.pipeline} pipeline, {listing(parts)}." if parts else "")
    follow = (f" The numbers that follow are given for {listing(c.territories)} and for the whole pipeline." if c.territories
              else " The numbers that follow are given for the whole pipeline.")
    L.append("- A deal's country is the country of its main company." + counted + follow)
    return L


# ---------------------------------------------------------------- section 2

def section_2(c: Ctx) -> list:
    deals, cont, comp = c.p["deals"], c.p["contacts"], c.p["companies"]
    sp = c.sales
    o = c.b["all"]["open_pipeline"]
    cy = c.b["all"]["cycle_days"]
    L = ["Every number in this section is a count of your CRM on " + c.day + ".", "", "### Deals", ""]
    if c.closed and c.reasons_empty():
        on = "the one closed deal" if c.closed == 1 else f"all {plural(c.closed, 'closed deal')}, {num(c.won)} won and {num(c.lost)} lost"
        L += bullet("No closed deal says why it was won or lost.", f"The reason fields are empty on {on}.",
                    "What it stops: the reasons behind a win or a loss can only come from the calls and from you.")
    elif c.closed:
        L += bullet("Some closed deals say why they were won or lost.",
                    f"{num(sp['closed_won_without_reason'])} of the {plural(c.won, 'won deal')} and {num(sp['closed_lost_without_reason'])} of the "
                    f"{plural(c.lost, 'lost deal')} carry no reason.",
                    "What it stops: the reasons behind those wins and losses can only come from the calls and from you.")
    a, n, n_amt = deals["key_fields"].get("amount", 0), o["deals"], o["deals_with_amount"]
    L += bullet(f"{num(a)} of the {plural(deals['total'], 'deal')} {verb(a, 'carries', 'carry')} an amount.",
                f"An amount of 0 counts as no amount. Among the {plural(n, 'open deal')} in {c.pipeline}, {num(n_amt)} {verb(n_amt, 'has', 'have')} one.",
                "What it stops: the value of the open pipeline cannot be stated." if c.amount_gap else "")
    if n:
        top = max(o["by_stage"].items(), key=lambda kv: kv[1]) if o["by_stage"] else None
        st, past, undated = sp["stale_open"], sp["open_past_closedate"], sp["open_without_closedate"]
        head = (verb(st, "One open deal has stopped moving.", "Open deals have stopped moving.") if st
                else verb(n, "The open deal is moving.", "Open deals are moving."))
        sit = ("" if not top else verb(n, "The one open deal sits", f"All {num(n)} open deals sit") + f" in {top[0]}. " if top[1] == n
               else f"{num(top[1])} of the {num(n)} open deals {verb(top[1], 'sits', 'sit')} in {top[0]}. ")
        L += bullet(head, sit + f"{num(st)} {verb(st, 'has', 'have')} had no logged activity for more than ninety days, "
                    f"{num(past)} {verb(past, 'is', 'are')} past {verb(past, 'its', 'their')} close date, and {num(undated)} {verb(undated, 'has', 'have')} no close date.",
                    "What it stops: the open pipeline counts deals that are no longer in play, so it reads higher than it is." if st or past else "")
    s7, bulk = cy["won_within_7_days_of_creation"], cy["left_out_bulk_closed"]
    if s7 or bulk:
        L += bullet("Some deals were entered at signature or closed in batches.",
                    f"{plural(s7, 'won deal')} {verb(s7, 'was', 'were')} closed within seven days of being created. "
                    f"{plural(bulk, 'closed deal')} {verb(bulk, 'shares its', 'share their')} close date with at least four others.",
                    "What it stops: for these deals the CRM does not hold how long the sale took. The cycle length in the next section "
                    "leaves the batch closes out and says how much the deals entered at signature pull it down.")
    m, e, k = deals["custom_properties"], deals["custom_never_filled"], deals["custom_filled_on_any"]
    if m:
        head = ("Every custom deal field is filled on at least one deal." if not e
                else verb(m, "The one custom deal field is", f"All {plural(m, 'custom deal field')} are") + " empty on every deal." if e == m
                else f"{num(e)} of the {plural(m, 'custom deal field')} {verb(e, 'is', 'are')} empty on every deal.")
        L += bullet(head, (f"{num(k)} {verb(k, 'is', 'are')} filled on at least one. " if k and e else "")
                    + f"A custom field is one added to the CRM: the fields {vendor(c.scope)} ships with are not counted.",
                    "What it stops: deals cannot be reported by a field nobody fills." if e else "")
    else:
        L += bullet("The deals carry no custom field.", f"The CRM holds only the deal fields {vendor(c.scope)} ships with.")
    k = cont["key_fields"]
    role = f", {c.label(c.role_field)} on {pct(k.get(c.role_field, 0), cont['total'])}" if c.role_field else ""
    L += ["", "### Contacts", ""]
    L += bullet(f"Job title on {pct(k.get('jobtitle', 0), cont['total'])}, seniority on {pct(k.get('hs_seniority', 0), cont['total'])}, "
                f"buying role on {pct(k.get('hs_buying_role', 0), cont['total'])}{role}.",
                "", "What it stops: who to address in an account, and at what level, cannot be filtered from the CRM."
                if c.title_gap or c.role_gap else "")
    dup, em, nc = cont["duplicate_name_company"], cont["duplicate_emails"], cont["without_company"]
    L += bullet((f"{plural(len(dup), 'group')} of contacts {verb(len(dup), 'shares', 'share')} a name and a company, "
                 f"{plural(sum(len(g) for g in dup), 'record')} in all. " if dup else "No two contacts share a name and a company. ")
                + f"{plural(nc, 'contact')} {verb(nc, 'is', 'are')} linked to no company in the scope of the audit.",
                (f"{plural(len(em), 'group')} {verb(len(em), 'shares', 'share')} an email, {plural(sum(len(g) for g in em), 'record')} in all."
                 if em else "No two contacts share an email."),
                "What it stops: one person's activity is split across two records, and an account's people cannot all be found from the account."
                if dup or em else "")
    k = comp["key_fields"]
    names, doms = comp["duplicate_names"], comp["duplicate_domains"]
    L += ["", "### Companies", ""]
    L += bullet((f"{plural(len(names), 'group')} of companies {verb(len(names), 'shares', 'share')} a name once spelling is normalised, "
                 f"{plural(sum(len(g) for g in names), 'record')} in all. " if names else "No two companies share a name once spelling is normalised. ")
                + (f"{plural(len(doms), 'group')} {verb(len(doms), 'shares', 'share')} a domain." if doms else "No two share a domain."), "",
                "What it stops: one account shows up as several, with its deals and contacts split between them." if names or doms else "")
    share_of = lambda f: int(100 * k.get(f, 0) / comp["total"] + 0.5) if comp["total"] else 0
    L += bullet(f"Domain on {share_of('domain')}% of companies, employee count on {share_of('numberofemployees')}%, "
                f"industry on {share_of('industry')}%, revenue on {share_of('annualrevenue')}%.", "",
                "What it stops: segmenting and scoring accounts by size or industry works only on the companies that carry them.")
    return L


# ---------------------------------------------------------------- section 3

def section_3(c: Ctx) -> list:
    b, w = c.b, c.w
    areas = [("all", None)] + [(t, t) for t in c.territories]
    L = [f"Measured over the twelve months from {month_year(b['window'].split(' to ')[0])} to {month_year(b['window'].split(' to ')[1])}, "
         "unless the line says otherwise. Because of the gaps in the section above, each number has a line on how far it can be trusted.",
         "", "### Sales meetings per month", ""]
    mn = [(t, c.meet("minimum_on_sales_deals", t)) for t in c.territories]
    mx = [(t, c.meet("maximum_on_deals_or_client_companies", t)) for t in c.territories]
    mn_all, mx_all = c.meet("minimum_on_sales_deals", "all"), c.meet("maximum_on_deals_or_client_companies", "all")
    series = b["meetings"].get("minimum_on_sales_deals / all", {}).get("per_month", {})
    window = [v for k, v in series.items() if k <= b["window"].split(" to ")[1]]
    spread = ("" if not window else f" Every month counts {min(window)}." if min(window) == max(window)
              else f" From one month to the next the figure ranges between {min(window)} and {max(window)}.")
    if not b.get("meetings_read", True):
        L += starting("Meetings are not counted.", "The CRM key the audit read through does not open meetings, so no meeting figure is given.",
                      grade_meetings_unread())
    elif mx_all == 0:
        L += starting(f"No meeting is logged in the twelve months on a deal of {c.pipeline} or with a company that has one.",
                      "The CRM key opens meetings, so this is a count of zero and no monthly figure is given.",
                      grade_meetings(mn_all, mx_all, c.pipeline))
    else:
        L += starting(f"{num(mn_all)} a month on {c.pipeline} deals{where([x for x in mn if x[1] is not None])}.",
                      "These are meetings linked to a deal, with cancelled and no-show meetings left out, the twelve monthly counts added up and "
                      "divided by twelve." + spread
                      + f" Counting every meeting on a deal of {c.pipeline} or with a company that has one gives {num(mx_all)} a month"
                      f"{where([x for x in mx if x[1] is not None])}.",
                      grade_meetings(mn_all, mx_all, c.pipeline))
    o = b["all"]["open_pipeline"]
    stages = ", ".join(f"{num(n)} in {s}" for s, n in o["by_stage"].items())
    ins = [(t, b[t]["open_pipeline"]["deals"]) for t in c.territories if t in b]
    deals_p = c.p["deals"]
    L += ["", "### Open pipeline", ""]
    L += starting(f"{plural(o['deals'], 'open deal')} in {c.pipeline} on {c.day}" + "".join(f", {num(n)} of them in {t}" for t, n in ins) + ".",
                  (f"{stages}." if stages else ""), grade_open_count(c.sales["stale_open"]))
    ia = [(t, b[t]["open_pipeline"]) for t in c.territories if t in b and b[t]["open_pipeline"]["deals_with_amount"]]
    cur, n = o.get("currencies", {}), o["deals_with_amount"]
    if len(cur) > 1:
        head, body = (f"The {plural(n, 'open deal')} that carry an amount do not share one currency: {split(cur)}, so no total is given.", "")
    elif n:
        head = f"{o['amount_sum']:,}{code(cur)} across the {plural(n, 'open deal')} that {verb(n, 'carries', 'carry')} an amount."
        body = "".join(f" In {t} the amounts do not share one currency." if len(x.get("currencies", {})) > 1 else
                       f" In {t} it is {x['amount_sum']:,}{code(x.get('currencies', {}))} across {plural(x['deals_with_amount'], 'deal')}."
                       for t, x in ia).strip() + ("" if code(cur) else " " + DEFAULT_CURRENCY)
    else:
        head, body = "No open deal carries an amount.", ""
    L += starting(head, body.strip(), grade_open_value(o["deals"], n, c.sales["stale_open"], c.sales["open_past_closedate"], cur))
    cy = b["all"]["cycle_days"]
    wa, la = cy["won_all_time"], cy["lost_all_time"]
    spread = f" Half of the won deals close in {wa['p25']} to {wa['p75']} days." if wa.get("p25") is not None else ""
    def medians(t):
        wm, lm = b[t]["cycle_days"]["won_all_time"]["median"], b[t]["cycle_days"]["lost_all_time"]["median"]
        if wm is not None and lm is not None:
            return f" In {t} the medians are {num(wm)} and {num(lm)} days."
        if wm is None and lm is None:
            return f" In {t} no closed deal has a cycle to measure."
        return f" In {t} the {'won' if wm is not None else 'lost'} median is {num(wm if wm is not None else lm)} days, with no {'lost' if wm is not None else 'won'} deal to measure."
    terr = "".join(medians(t) for t in c.territories if t in b)
    L += ["", "### Cycle length", ""]
    if wa["median"] is None and la["median"] is None:
        head = "No closed deal has a cycle to measure."
    else:
        won_d = f"{num(wa['median'])} days for a won deal" if wa["median"] is not None else "no won deal to measure"
        lost_d = f"{num(la['median'])} for a lost one" if la["median"] is not None else "no lost deal to measure"
        head = f"Between creation and close: {won_d}, {lost_d}."
    bulk, neg = cy["left_out_bulk_closed"], cy["left_out_negative"]
    out = ([f"the {num(bulk)} closed in batches"] if bulk else []) + \
          ([f"the {num(neg)} whose close date comes before {verb(neg, 'its', 'their')} creation date"] if neg else [])
    L += starting(head,
                  f"These are medians, measured on {num(wa['n'])} won and {plural(la['n'], 'lost deal')}"
                  + (f", leaving out {listing(out)}." if out else ".") + spread + terr,
                  grade_cycle(cy))
    ww = cy["won_in_window"]
    if ww["n"]:
        L += starting(f"{num(ww['median'])} days for the deals won in the last twelve months,", f"measured on {plural(ww['n'], 'deal')}.",
                      grade_small(ww["n"], "deal"))
    years = b["all"]["win_rate_by_close_year"]
    rate = share(c.won, c.lost)
    L += ["", "### Win rate", ""]
    if rate is not None:
        L += starting(f"{rate}% over all closed deals: {num(c.won)} won and {num(c.lost)} lost.",
                      "This is deals won as a share of deals won or lost.", grade_win_total(cy, c.closed))
    else:
        L += starting("No deal is closed yet, so there is no win rate.", "", grade_win_total(cy, c.closed))
    by_year = ", ".join(f"{share(r['won'], r['lost'])}% in {c.yr(y)}" for y, r in sorted(years.items()))
    terr = "".join(f" In {t} it is " + ", ".join(f"{share(r['won'], r['lost'])}% in {c.yr(y)}" for y, r in sorted(b[t]["win_rate_by_close_year"].items())) + "."
                   for t in c.territories if t in b and b[t]["win_rate_by_close_year"])
    if years:
        L += starting(f"By year of close: {by_year}.", terr.strip(), grade_win_year(cy, years, c.closed))
    coh = sorted(b["all"]["cohorts_by_creation_year"].items())[-2:]
    if coh:
        L += starting("By year of creation: " + " ".join(f"{plural(v['created'], 'deal')} created in {c.yr(y)}, of which {num(v['won'])} won, "
                                                         f"{num(v['lost'])} lost and {num(v['open'])} still open." for y, v in coh), "",
                      "reliable as a count of the CRM on " + c.day + ".")
    return L


# ---------------------------------------------------------------- section 4

def nothing(c: Ctx, why: str) -> list:
    """The one line under a sub-heading that has nothing to show, with the reason."""
    return [f"Nothing to show here: {'no deal is closed in ' + c.pipeline if not c.closed else why}."]


def section_4(c: Ctx) -> list:
    w = c.w
    L = [f"This section covers {'the one deal' if c.closed == 1 else 'all ' + plural(c.closed, 'deal')} closed in {c.pipeline}: {num(c.won)} won and {num(c.lost)} lost. It shows what the won deals and "
         "the lost deals have in common." + (" The CRM does not record why a deal was won or lost (section 2)." if c.reasons_empty() else "")]
    if c.small:
        L.append("Fewer than ten deals are closed, so none of the tables below supports a conclusion.")
    L += ["", "### Companies that buy again", ""]
    n = w.get("repeat_companies", 0)
    rep_won = sum(v["won"] for v in c.t.get("repeat_companies", {}).values())
    if n:
        L += bullet(f"{plural(n, 'company', 'companies')} {verb(n, 'has', 'have')} closed more than one deal, "
                    f"and {verb(n, 'it accounts', 'they account')} for {num(rep_won)} of the {plural(c.won, 'won deal')}.", "",
                    "Reliability: reliable as a count, on the company the deal names as its main one.")
    elif c.closed:
        L += bullet("No company has closed more than one deal.", "", "Reliability: reliable as a count, on the company the deal names as its main one.")
    else:
        L += nothing(c, "")
    L += ["", "### By offer", ""]
    med = w.get("won_amount_median_by_type", {})
    none_offer = w["by_type"].get("(none)")
    shown = [(k, v) for k, v in w["by_type"].items() if k != "(none)"]
    for label, v in shown:
        m, curs = med.get(label), w.get("won_amount_currencies_by_type", {}).get(label, {})
        L += bullet(f"{label}: {counts(v)}.", "The won deals that carry an amount do not share one currency, so no median is given." if len(curs) > 1
                    else f"The median won deal is {num(m)}{code(curs) or IN_DEFAULT}." if m else "")
    if shown:
        L.append("  Reliability: " + (f"the offer is empty on {num(none_offer['won'] + none_offer['lost'])} of the {plural(c.closed, 'closed deal')}, which no table below can place."
                                       if none_offer else "the offer is filled on every closed deal.")
                 + " The amount is the median of the won deals that carry one.")
    else:
        L += nothing(c, "the offer is empty on every closed deal")
    L += ["", "### Where lost deals stopped", ""]
    last = w.get("lost_after_stage", {})
    nr = last.get("(none recorded)", 0)
    if last:
        moved = [(s, n) for s, n in last.items() if s in w.get("won_stage_labels", [])]
        L += bullet(f"Last stage before the loss, over {plural(c.lost, 'lost deal')}:", ", ".join(f"{s} {num(n)}" for s, n in last.items()) + "."
                    + "".join(f" {'The deal' if n == 1 else 'The ' + plural(n, 'deal')} under {s} {verb(n, 'was', 'were')} recorded as won and then moved to lost."
                              for s, n in moved))
        if nr and nr >= c.lost:
            why = "not reliable. The CRM holds no stage history on these deals, so no last stage can be read."
        elif nr:
            why = f"a bound, a minimum on every stage. {plural(nr, 'lost deal')} {verb(nr, 'has', 'have')} no recorded stage."
        else:
            why = "reliable as a count. What each stage meant when the deal was lost depends on when the stage was last renamed, which the CRM does not hold."
        L.append(f"  Reliability: {why}")
    else:
        L += nothing(c, "no deal is lost")
    L += ["", "### By company size, by employees of the main company", ""]
    sizes = w.get("by_company_size", {})
    small = []
    names = {"(none)": "No size recorded", "(no company)": "Deals with no company"}
    for band, v in sizes.items():
        label = names.get(band, f"{band} employees")
        L += bullet(f"{label}: {counts(v)}.")
        if band not in names and v["won"] + v["lost"] < SMALL_SAMPLE:
            small.append(f"The {band} band rests on {plural(v['won'] + v['lost'], 'deal')}.")
    if sizes:
        gaps = [f"{'no size is recorded for the main company of' if b == '(none)' else 'no company is linked to'} "
                f"{num(sizes[b]['won'] + sizes[b]['lost'])} of the {plural(c.closed, 'closed deal')}." for b in ("(none)", "(no company)") if b in sizes]
        L.append("  Reliability: reliable as a count. " + " ".join(g[0].upper() + g[1:] for g in gaps + small))
    else:
        L += nothing(c, "the size is recorded on no closed deal")
    L += ["", "### By source", ""]
    src = w.get("by_source", {})
    if src:
        for value, v in src.items():
            L += bullet(f"{'No source recorded' if value == '(none)' else value}: {counts(v)}.")
        L.append("  Reliability: a deal's source is copied from the first contact on it, so it says how that contact first entered the CRM. "
                 "It does not say how the client was found.")
    else:
        L += nothing(c, "the source is empty on every closed deal")
    L += ["", "### Activity logged on the deals", ""]
    md = w.get("median_per_deal")
    unread = list(w.get("not_read", []))
    if md and c.closed:
        def side(o):
            return " and ".join([plural(md["contacts"][o], "contact")]
                                + ([plural(md["meetings"][o], "meeting")] if "meetings" not in unread else []))
        L += bullet(f"The median won deal has {side('won')}, the median lost deal {side('lost')}.",
                    f"Emails: {num(md['emails']['won'])} on a won deal, {num(md['emails']['lost'])} on a lost one." if "emails" not in unread else "")
        kinds = [k for k in ("meeting", "email", "note") if k + "s" not in unread]
        if kinds:
            na = w["deals_with_no_activity"]
            what = kinds[0] if len(kinds) == 1 else ", ".join(kinds[:-1]) + " or " + kinds[-1]
            L += bullet(f"Every closed deal has a {what} logged." if not na["won"] and not na["lost"] else
                        f"{plural(na['won'], 'won deal')} and {plural(na['lost'], 'lost deal')} {verb(na['won'] + na['lost'], 'has', 'have')} no {what} logged.")
        if unread:
            L.append(f"  Reliability: the activity leaves out what was not read with the key the audit used: {listing(unread)}.")
    else:
        L += nothing(c, "no activity is logged")
    return L


# ---------------------------------------------------------------- section 5

def level_label(k: str, what: str) -> str:
    return PLACEHOLDER.get(k, f"{k} as the most senior person on the deal" if what == "level" else k)


def section_5(c: Ctx) -> list:
    pe, t = c.pe, c.t
    pop = pe["population"]
    fill = pe["contacts_fill"].get("jobtitle", 0)
    n_closed = pop["closed_deals"]["won"] + pop["closed_deals"]["lost"]
    L = [f"This section covers the {plural(pop['contacts'], 'contact')} linked to the {plural(n_closed, 'closed deal')}. "
         f"Seniority and function are read from the job title, which {num(fill)} of the {plural(pop['contacts'], 'contact')} {verb(fill, 'has', 'have')}, "
         f"by the rules {c.rules}.", "",
         "### How many people per deal", ""]
    names = {"1": "A single contact", "2": "Two contacts", "3+": "Three or more contacts", "(no contact)": "No contact"}
    for k, v in t.get("contacts_per_deal", {}).items():
        L += bullet(f"{names.get(k, k)}: {counts(v)}.")
    L += (["  Reliability: the CRM shows who was entered on the deal. The other people who took part in the decision are visible only in the calls."]
          if t.get("contacts_per_deal") else nothing(c, "no contact is linked to a closed deal"))
    L += ["", "### The level that wins, by the most senior person on the deal", ""]
    lv = pe.get("deal_level", {})
    for k, v in lv.items():
        L += bullet(f"{level_label(k, 'level')}: {counts(v)}.")
    if not lv:
        L += nothing(c, "no closed deal carries a contact")
    if lv:
        L.append("  Reliability: the job title is the one in the CRM today, and it may have changed since the deal closed."
                 + (" The result for deals with no titled contact says how well they were recorded, and tells you nothing about the buyer." if "(no titled contact)" in lv else ""))
    L += ["", "### The function that wins", ""]
    fn = pe.get("function_carried", {})
    for k, v in fn.items():
        L += bullet(f"{PLACEHOLDER.get(k, k)}: {counts(v)}.")
    rests = []
    for typ, tv in pe.get("by_type", {}).items():
        real = [(k, v) for k, v in tv["function_carried"].items() if not k.startswith("(")]
        real.sort(key=lambda kv: -(kv[1]["won"] + kv[1]["lost"]))
        if len(real) >= 2:
            L += bullet(f"In {typ}:", "; ".join(f"{k} {num(v['won'])} won and {num(v['lost'])} lost" for k, v in real[:3]) + ".")
            rests.append(f"{typ} rests on {plural(tv['deals']['won'] + tv['deals']['lost'], 'closed deal')}.")
    if fn:
        L.append(" ".join(["  Reliability: a deal can count under more than one function."] + rests))
    else:
        L += nothing(c, "no closed deal carries a contact")
    rc = pe["repeat_companies"]
    L += ["", "### The same person buys again", ""]
    if rc["testable"]:
        L += bullet(f"Of the {plural(rc['testable'], 'company', 'companies')} with more than one closed deal where this can be checked, "
                    f"{num(rc['same_contact_returns'])} {verb(rc['same_contact_returns'], 'has', 'have')} the same contact on more than one deal.")
    else:
        L += bullet("No company has more than one closed deal where this can be checked.")
    if c.role_field and c.role_field in pe["contacts_fill"]:
        ag = pe["role_function_agreement"]
        top = next(((k, v) for k, v in pe["open"]["role_carried"].items() if not k.startswith("(")), None)
        L += ["", f"### The {c.label(c.role_field)} field", ""]
        L += bullet(f"The {c.label(c.role_field)} field is filled on {num(pe['contacts_fill'][c.role_field])} of the {plural(pop['contacts'], 'contact')}.",
                    f"Of the {plural(ag['contacts'], 'contact')} that {verb(ag['contacts'], 'has', 'have')} a job title and a role naming a function, "
                    f"the role matches the title for {num(ag['agree'])}.")
        if top:
            L += bullet(f"On the {plural(pop['open_deals'], 'open deal')}, {num(top[1])} {verb(top[1], 'carries', 'carry')} the role {top[0]}.",
                        "", "Reliability: the count is exact. How the field is filled in is a question for your team.")
    return L


# ---------------------------------------------------------------- section 6

def section_6(c: Ctx) -> list:
    """The gaps of section 2, each under the condition section 2 states its consequence with."""
    gaps = []
    if c.reasons_empty():
        gaps.append("the reason a deal was won or lost")
    if c.amount_gap:
        gaps.append("the amount on the open deals")
    if c.title_gap:
        gaps.append("the job title, seniority and buying role on contacts")
    if c.role_gap:
        gaps.append(f"the {c.label(c.role_field)} field")
    if c.dup_gap:
        gaps.append("the rules that keep a contact or a company from being entered twice")
    L = ["- This audit is where the data model starts. Out of the fields in your CRM, it decides which ones your team needs "
         "and which of them the sales tools we set up also use.",
         "- We will go through it with you in a call of its own."]
    if gaps:
        L += ["- The starting list is the gaps of section 2:"] + [f"  - {g};" for g in gaps[:-1]] + [f"  - {gaps[-1]}."]
    else:
        L.append("- Section 2 shows no gap large enough to start from, so the call starts from the fields your team uses today.")
    return L


# ---------------------------------------------------------------- the two pages

def audit_report(derived: dict, scope: dict) -> str:
    c = Ctx(derived, scope)
    body = [f"# Your CRM, audit and starting numbers", ""]
    for head, lines in zip(SECTIONS, (section_1(c), section_2(c), section_3(c), section_4(c), section_5(c), section_6(c))):
        body += [f"## {head}", ""] + lines + [""]
    return "\n".join(body).rstrip() + "\n"


def tables_section(c: Ctx) -> list:
    t = c.t
    L = ["## The closed-deal tables", "",
         f"Each line is a count over the {num(c.closed)} closed {c.pipeline} {verb(c.closed, 'deal', 'deals')}, written as won W and lost L. The industry is the CRM's raw value. "
         "Size is the employee count of the deal's main company. Seniority and function are read from the contacts' job titles.", ""]
    for key, label in (("by_industry", "Industry"), ("by_size_band", "Size band"), ("by_country", "Country"), ("by_offer", "Offer"),
                       ("size_by_offer", "Size band and offer"), ("by_level", "Deal level"), ("by_function", "Function"),
                       ("contacts_per_deal", "Contacts per deal"), ("repeat_companies", "Deals of companies with more than one closed deal, by size band"),
                       ("first_offer_of_repeat", "First offer of those companies")):
        if t.get(key):
            L.append(f"- **{label}**: " + ", ".join(f"{k}: {num(v['won'])}W/{num(v['lost'])}L" for k, v in t[key].items()))
    if t.get("cycle_by_band"):
        L.append("- **Median cycle by size band, won and lost**: " + ", ".join(
            f"{b}: {num(v['won'])} days on {num(v['n_won'])}, {num(v['lost'])} on {num(v['n_lost'])}" for b, v in t["cycle_by_band"].items()))
    if t.get("last_stage_by_band"):
        L.append("- **Last stage before the loss, by size band**: " + ", ".join(
            f"{b} {s} {num(n)}" for b, d in t["last_stage_by_band"].items() for s, n in d.items()))
    return L + [""]


def stages_section(c: Ctx) -> list:
    rows = c.t.get("stages", [])
    L = [f"## The {c.pipeline} stages", "",
         "The pipeline as the CRM holds it on " + c.b["today"] + ", in display order. \"Entered\" counts the deals with an entry date on the stage; "
         "the median is the days between entering the stage and entering a later one, on the deals that left it, and reads / when the CRM holds no stage history.", ""]
    for r in rows:
        p = f", probability {r['probability']:g}" if r.get("probability") is not None else ""
        closed = r["won"] + r["lost"]
        rate = f", {share(r['won'], r['lost'])}% won" if closed else ""
        L.append(f"- **{r['label']}** (`{r['id']}`){p}: {num(r['entered'])} entered, {num(r['now'])} {verb(r['now'], 'sits', 'sit')} there now; "
                 f"{plural(closed, 'closed deal')} entered it, {num(r['won'])} won{rate}; "
                 f"median days in stage: {num(r['median_days'])}.")
    return L + [""]


def source(derived: dict, scope: dict) -> str:
    c = Ctx(derived, scope, iso_day, rules="listed at the end of this page")
    today = c.b["today"]
    deals, comp, cont = c.p["deals"], c.p["companies"], c.p["contacts"]
    named = scope.get("pipelines", [c.pipeline])
    pipes = listing(named) + verb(len(named), " pipeline", " pipelines")
    head = f'''---
status: emergent
scope: company
description: "{vendor(scope)} CRM analysis, read {today}"
last-reviewed: {today}
tags: [sources, research]
related: []
---

# {vendor(scope)} CRM, analysis of {today}

Read on {today} through a read-only service key: the {plural(deals['total'], 'deal')} of the {pipes}, the {plural(comp['total'], 'company', 'companies')} and {plural(cont['total'], 'contact')} around them. The JSON snapshot stays outside this repository, with the operator.

The first five sections are the audit report sent to the client, each number with its definition and its reliability. The next two are the tables a cohort win-loss run tests its claims against, and the last one lists the rules that read a job title into a level and a function.

'''
    body = []
    for head_, lines in zip(SECTIONS[:5], (section_1(c), section_2(c), section_3(c), section_4(c), section_5(c))):
        body += [f"## {head_}", ""] + lines + [""]
    rules = [RULES_HEADING, ""] + rule_lines() + [""]
    return head + "\n".join(body + tables_section(c) + stages_section(c) + rules).rstrip() + "\n"


def main(scope: dict, day_dir: str):
    d = {k: json.load(open(os.path.join(day_dir, "derived", f"{k}.json"), encoding="utf-8"))
         for k in ("profile", "baseline", "winloss", "people", "tables")}
    out = os.path.join(day_dir, "derived")
    for name, text in (("audit-report.md", audit_report(d, scope)), (f"{d['baseline']['today']}-{scope['crm']}-crm-analysis.md", source(d, scope))):
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(text)
        print(os.path.join(out, name))


if __name__ == "__main__":
    main(*cli(sys.argv))
