"""The messages the team sent that got a reply, for the sends variant: read from mailbox exports (.mbox) and from the
LinkedIn data archive (messages.csv, inside its zip or alone). Standard library only; reads files, never the network.

A thread counts when the team wrote first. A message the team sent got a reply when a later message of the same thread
comes from one of its recipients and is not an automatic answer. The message credited is the team's last one to that
person before their first reply, and its touch is how many messages the team had sent in the thread by then. The same
thread is read from Message-ID, In-Reply-To and References, and from Gmail's X-GM-THRID where the export carries it; on
LinkedIn from the conversation id. Nothing is matched on a subject.

Every text that leaves is redacted: email addresses, phone numbers, the recipients' names and the company read from their
address become placeholders. The output goes to --out, a folder outside the repository, because the replies quoted there
are the recipients' words.

usage: sends.py --out <dir> [--own <address|@domain|LinkedIn profile URL>]... [--mbox <file>]... [--linkedin <zip|csv>]...
"""
import argparse, collections, csv, datetime, email.errors, email.header, email.policy, email.utils, html.parser, io, json, mailbox, os, re, zipfile
from email.parser import BytesHeaderParser, BytesParser

REPO = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
EXCERPT = 400
UTC = datetime.timezone.utc
LATE = datetime.datetime.max.replace(tzinfo=UTC)
HEADERS = BytesHeaderParser(policy=email.policy.compat32)
FULL = BytesParser(policy=email.policy.default)

AUTO_SUBJECT = re.compile(r"\s*(automatic reply|auto(matic)?[- ]?reply|autoreply|out of (the )?office|ooo\b|auto:|"
                          r"risposta automatica|r[ée]ponse automatique|abwesenheitsnotiz|automatische antwort|"
                          r"respuesta autom[áa]tica|resposta autom[áa]tica|automatisch antwoord|autosvar|"
                          r"delivery status notification|undeliverable|mail delivery)", re.I)
QUOTE_HEAD = re.compile(r"^[ \t]*(On\b[^\n]{0,200}\n?[^\n]{0,200}\bwrote:|Il giorno\b[^\n]{0,200}\n?[^\n]{0,200}\bha scritto:|"
                        r"Le\b[^\n]{0,200}\n?[^\n]{0,200}\ba [ée]crit ?:|Am\b[^\n]{0,200}\n?[^\n]{0,200}\bschrieb\b[^\n]{0,100}:|"
                        r"El\b[^\n]{0,200}\n?[^\n]{0,200}\bescribi[óo]:|Em\b[^\n]{0,200}\n?[^\n]{0,200}\bescreveu:|"
                        r"-{2,} ?(Original Message|Messaggio originale|Message d'origine|Urspr[üu]ngliche Nachricht|Mensaje original) ?-{2,})"
                        r"[ \t]*$", re.I | re.M)
OUTLOOK_HEAD = re.compile(r"^[ \t]*(From|Da|De|Von): [^\n]+\n[ \t]*(Sent|Date|Inviato|Data|Envoy[ée]|Gesendet|Enviado): ", re.I | re.M)
SIGNATURE = re.compile(r"^-- ?$", re.M)
EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<![\w/=?&#%.])(?:\+|00)?\d[\d \t().-]{6,}\d(?![\w])")
DATE_LIKE = re.compile(r"\d{1,4}[-.]\d{1,2}[-.]\d{2,4}\b")
NAME_WORD = re.compile(r"[^\W\d_][\w'-]*")
NOT_A_NAME = {"info", "sales", "team", "support", "admin", "hello", "contact", "office", "marketing", "the", "and", "via"}
SECOND_LEVEL = {"co", "com", "org", "net", "ac", "gov", "edu"}
FREE_MAIL = {"gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "msn.com", "yahoo.com", "icloud.com",
             "me.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "gmx.de", "web.de", "libero.it", "virgilio.it",
             "tiscali.it", "alice.it", "orange.fr", "free.fr", "wanadoo.fr", "yandex.com", "mail.com", "zoho.com"}


# --- text -------------------------------------------------------------------------------------------------------------

class _Text(html.parser.HTMLParser):
    SKIP = {"style", "script", "head", "blockquote"}
    BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "table", "ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag == "br" and not self.skip:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK and not self.skip:
            self.out.append("\n\n" if tag == "p" else "\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_text(markup: str) -> str:
    p = _Text()
    p.feed(markup)
    p.close()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(l.strip() for l in "".join(p.out).split("\n")))


def clean(text: str) -> str:
    """The message itself: the quoted thread, the attribution line and the signature after the standard `-- ` cut off."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    cuts = [m.start() for m in (QUOTE_HEAD.search(text), OUTLOOK_HEAD.search(text), SIGNATURE.search(text)) if m]
    if cuts:
        text = text[:min(cuts)]
    lines = [l.rstrip() for l in text.split("\n") if not l.lstrip().startswith(">")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def phone_like(s: str) -> bool:
    digits = sum(c.isdigit() for c in s)
    if DATE_LIKE.match(s.lstrip("+0")):
        return False
    return 9 <= digits <= 15 or (s.startswith(("+", "00")) and digits >= 8)


def name_words(display: str, address: str = "") -> list:
    words = [w for w in NAME_WORD.findall(display or "") if len(w) > 2 and w.lower() not in NOT_A_NAME]
    if not words and address:
        parts = [p for p in re.split(r"[._-]+", address.split("@")[0]) if p.isalpha() and len(p) > 2]
        words = parts if len(parts) >= 2 else []
    return words


def company_words(address: str) -> list:
    domain = address.rsplit("@", 1)[-1].lower()
    parts = domain.split(".")
    if domain in FREE_MAIL or len(parts) < 2:
        return []
    label = parts[-3] if len(parts) >= 3 and parts[-2] in SECOND_LEVEL else parts[-2]
    if len(label) < 3:
        return []
    return sorted({label, label.replace("-", " "), label.replace("-", "")}, key=lambda w: (-len(w), w))


def redact(text: str, people=(), companies=()) -> str:
    """Placeholders for what identifies a person: the address, the phone, the names of the people named, their company."""
    text = EMAIL.sub("{{email}}", text or "")
    text = PHONE.sub(lambda m: "{{phone}}" if phone_like(m.group(0)) else m.group(0), text)
    for words in people:
        if len(words) > 1:
            text = re.sub(r"\b" + r"\s+".join(map(re.escape, words)) + r"\b", "{{name}}", text, flags=re.I)
    for word in sorted({w for words in people for w in words}, key=lambda w: (-len(w), w)):
        text = re.sub(r"\b" + re.escape(word) + r"\b", "{{name}}", text, flags=re.I)
    for word in sorted(set(companies), key=lambda w: (-len(w), w)):
        text = re.sub(r"\b" + re.escape(word) + r"\b", "{{company}}", text, flags=re.I)
    return text


# --- the thread rule, the same for both channels -----------------------------------------------------------------------

def credit(thread: list, own) -> tuple:
    """thread: messages in time order, each with `sender` and `to`. Returns (state, credited, reply, touch, automatic):
    state `inbound` when the team did not write first, `replied` or `no-reply`."""
    if not thread or not own(thread[0]):
        return "inbound", None, None, 0, 0
    sent, reach, autos = [], set(), 0
    for m in thread:
        if own(m):
            sent.append(m)
            reach |= m["to"]
            continue
        if m["sender"] not in reach:
            continue
        if m.get("auto"):
            autos += 1
            continue
        credited = next(s for s in reversed(sent) if m["sender"] in s["to"])
        return "replied", credited, m, len(sent), autos
    return "no-reply", None, None, len(sent), autos


def when(m: dict) -> tuple:
    return (m["date"] or LATE, m["order"])


def day(d) -> str:
    return d.date().isoformat() if d else "/"


def safe(value: str) -> str:
    return re.sub(r"[\s|<>]", "", value or "")


# --- the mailbox ---------------------------------------------------------------------------------------------------------

def header(msg, name: str) -> str:
    raw = msg.get(name)
    if raw is None:
        return ""
    try:
        return str(email.header.make_header(email.header.decode_header(str(raw)))).strip()
    except (UnicodeError, LookupError, email.errors.HeaderParseError):
        return str(raw).strip()


def addresses(msg, *names) -> list:
    values = [str(v) for n in names for v in msg.get_all(n, [])]
    return [(header_text(n), a.strip().lower()) for n, a in email.utils.getaddresses(values) if "@" in a]


def header_text(value: str) -> str:
    try:
        return str(email.header.make_header(email.header.decode_header(value))).strip()
    except (UnicodeError, LookupError, email.errors.HeaderParseError):
        return value.strip()


def parse_date(value: str):
    try:
        d = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        return None
    return d.replace(tzinfo=UTC) if d.tzinfo is None else d.astimezone(UTC)


def automatic(msg) -> bool:
    auto = header(msg, "Auto-Submitted").lower()
    if auto and auto != "no":
        return True
    if any(msg.get(k) for k in ("X-Autoreply", "X-Autorespond", "X-Autoresponder")):
        return True
    if header(msg, "Precedence").lower() in ("auto_reply", "bulk", "junk", "list"):
        return True
    return bool(AUTO_SUBJECT.match(header(msg, "Subject")))


def read_mbox(path: str, start: int) -> tuple:
    box = mailbox.mbox(path, create=False)
    out = []
    for key in box.iterkeys():
        h = HEADERS.parsebytes(box.get_bytes(key))
        ids = re.findall(r"<([^<>\s]+)>", header(h, "Message-ID"))
        mid = ids[0] if ids else f"nomid:{os.path.basename(path)}:{key}"
        frm = addresses(h, "From")
        out.append({"box": path, "key": key, "file": os.path.basename(path), "mid": mid,
                    "refs": re.findall(r"<([^<>\s]+)>", header(h, "In-Reply-To") + " " + header(h, "References")),
                    "thrid": header(h, "X-GM-THRID"), "sent_label": "sent" in [x.strip().lower() for x in header(h, "X-Gmail-Labels").split(",")],
                    "sender": frm[0][1] if frm else "", "sender_name": frm[0][0] if frm else "",
                    "recipients": addresses(h, "To", "Cc"), "date": parse_date(header(h, "Date")),
                    "subject": header(h, "Subject"), "auto": automatic(h), "order": start + len(out)})
    for m in out:
        m["to"] = {a for _, a in m["recipients"]}
    return box, out


def mail_threads(msgs: list) -> list:
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for m in msgs:
        node = "m:" + m["mid"]
        find(node)
        for r in m["refs"]:
            union(node, "m:" + r)
        if m["thrid"]:
            union(node, "t:" + m["thrid"])
    groups = collections.defaultdict(list)
    for m in msgs:
        groups[find("m:" + m["mid"])].append(m)
    return [sorted(g, key=when) for g in groups.values()]


def body(boxes: dict, m: dict) -> str:
    msg = FULL.parsebytes(boxes[m["box"]].get_bytes(m["key"]))
    part = msg.get_body(preferencelist=("plain", "html"))
    if part is None:
        return ""
    try:
        text = part.get_content()
    except (LookupError, UnicodeError, KeyError, AssertionError):
        text = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
    return html_text(text) if part.get_content_type() == "text/html" else text


def own_mail(values: list, msgs: list) -> tuple:
    addrs = {v.lower() for v in values if "@" in v and not v.startswith("@")}
    domains = {v[1:].lower() for v in values if v.startswith("@")}
    if not addrs and not domains:
        addrs = {m["sender"] for m in msgs if m["sent_label"] and m["sender"]}
    if msgs and not addrs and not domains:
        raise ValueError("the team's addresses are not readable from the export: pass --own with each address or @domain")
    return addrs, domains


def mail(paths: list, own_values: list) -> tuple:
    """The mailbox exports, read; each file is opened by mailbox, which never writes to it here, and closed at the end."""
    boxes = {}
    try:
        return replied_mail(boxes, paths, own_values)
    finally:
        for box in boxes.values():
            box.close()


def replied_mail(boxes: dict, paths: list, own_values: list) -> tuple:
    msgs, seen = [], set()
    for path in paths:
        box, got = read_mbox(path, len(msgs))
        boxes[path] = box
        for m in got:
            if m["mid"] not in seen:
                seen.add(m["mid"])
                msgs.append(m)
    addrs, domains = own_mail(own_values, msgs)
    in_team = lambda a: a in addrs or a.rsplit("@", 1)[-1] in domains
    own = lambda m: in_team(m["sender"])
    counts = collections.Counter(messages=len(msgs), received=sum(1 for m in msgs if not own(m)))
    found = []
    for thread in mail_threads(msgs):
        counts["threads"] += 1
        state, credited, reply, touch, autos = credit(thread, own)
        counts["automatic_answers"] += autos
        counts[state.replace("-", "_")] += 1
        if state != "replied":
            continue
        people = [name_words(n, a) for n, a in credited["recipients"] if not in_team(a)]
        companies = [w for n, a in credited["recipients"] if not in_team(a) for w in company_words(a)]
        found.append({"channel": "email", "source": f"mbox:{credited['file']}#{safe(credited['mid'])}",
                      "sent": day(credited["date"]), "touch": touch, "subject": redact(credited["subject"], people, companies),
                      "body": redact(clean(body(boxes, credited)), people, companies),
                      "reply": reply_block(credited, reply, redact(clean(body(boxes, reply)), people, companies))})
    return dict(counts), found


def reply_block(credited: dict, reply: dict, text: str) -> dict:
    days = (reply["date"] - credited["date"]).days if reply["date"] and credited["date"] else None
    return {"date": day(reply["date"]), "days_after": days,
            "excerpt": text[:EXCERPT] + ("..." if len(text) > EXCERPT else "")}


# --- the LinkedIn archive --------------------------------------------------------------------------------------------------

def profile(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", (url or "").strip().lower()).rstrip("/")


def li_date(value: str):
    v = (value or "").strip().replace(" UTC", "")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y %H:%M"):
        try:
            return datetime.datetime.strptime(v, fmt).replace(tzinfo=UTC)
        except ValueError:
            continue
    return None


def read_archive(path: str) -> tuple:
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if os.path.basename(n).lower() == "messages.csv"), None)
            if name is None:
                raise ValueError(f"{path}: the archive holds no messages.csv")
            return f"{os.path.basename(path)}/{name}", z.read(name).decode("utf-8-sig", "replace")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return os.path.basename(path), f.read()


def linkedin_rows(label: str, text: str, start: int) -> list:
    out = []
    for row in csv.DictReader(io.StringIO(text, newline="")):
        r = {(k or "").strip().upper(): (v or "") for k, v in row.items()}
        content = r.get("CONTENT", "")
        if not content.strip() or r.get("IS MESSAGE DRAFT", "").strip().lower() in ("yes", "true"):
            continue
        if re.search(r"</?(p|br|div|span|a)\b", content, re.I):
            content = html_text(content)
        sender = profile(r.get("SENDER PROFILE URL")) or "name:" + r.get("FROM", "").strip().lower()
        urls = [profile(u) for u in re.split(r"[,;\s]+", r.get("RECIPIENT PROFILE URLS", "")) if u.strip()]
        names = [n.strip() for n in r.get("TO", "").split(",") if n.strip()]
        out.append({"file": label, "thread": r.get("CONVERSATION ID", ""), "sender": sender, "sender_name": r.get("FROM", "").strip(),
                    "to": set(urls) or {"name:" + n.lower() for n in names}, "to_names": names,
                    "date": li_date(r.get("DATE")), "raw_date": r.get("DATE", "").strip(), "subject": r.get("SUBJECT", "").strip(),
                    "text": content, "order": start + len(out)})
    return out


def linkedin_owner(values: list, msgs: list) -> set:
    given = {profile(v) for v in values if "linkedin.com/" in v.lower()}
    if given:
        return given
    seen = collections.defaultdict(set)
    for m in msgs:
        seen[m["thread"]] |= {m["sender"]} | m["to"]
    common = set.intersection(*seen.values()) if seen else set()
    if msgs and len(common) != 1:
        raise ValueError("the archive's owner is not readable: pass --own with the team member's LinkedIn profile URL")
    return common


def linkedin(paths: list, own_values: list) -> tuple:
    msgs = []
    for path in paths:
        msgs += linkedin_rows(*read_archive(path), len(msgs))
    team = linkedin_owner(own_values, msgs)
    own = lambda m: m["sender"] in team
    counts = collections.Counter(messages=len(msgs), received=sum(1 for m in msgs if not own(m)))
    threads = collections.defaultdict(list)
    for m in msgs:
        threads[m["thread"]].append(m)
    found = []
    for thread in threads.values():
        counts["threads"] += 1
        state, credited, reply, touch, _ = credit(sorted(thread, key=when), own)
        counts[state.replace("-", "_")] += 1
        if state != "replied":
            continue
        people = [name_words(n) for n in credited["to_names"]] + [name_words(reply["sender_name"])]
        stamp = credited["date"].strftime("%Y-%m-%dT%H:%M:%SZ") if credited["date"] else safe(credited["raw_date"])
        found.append({"channel": "dm", "source": f"linkedin:{credited['file']}#{safe(credited['thread'])}@{stamp}",
                      "sent": day(credited["date"]), "touch": touch, "subject": redact(credited["subject"], people) or None,
                      "body": redact(clean(credited["text"]), people),
                      "reply": reply_block(credited, reply, redact(clean(reply["text"]), people))})
    return dict(counts), found


# --- the run ---------------------------------------------------------------------------------------------------------------

def run(own: list, mboxes: list, archives: list) -> dict:
    result = {"read": {"mbox": [os.path.basename(p) for p in mboxes], "linkedin": [os.path.basename(p) for p in archives]},
              "counts": {}, "candidates": []}
    for channel, paths, reader in (("email", mboxes, mail), ("dm", archives, linkedin)):
        if paths:
            result["counts"][channel], found = reader(paths, own)
            result["candidates"] += found
    result["candidates"].sort(key=lambda c: c["sent"], reverse=True)
    return result


def summary(result: dict) -> str:
    lines = ["# Sends that got a reply", ""]
    for channel, c in result["counts"].items():
        lines.append(f"- {channel}: messages {c.get('messages', 0)}, threads {c.get('threads', 0)}, opened by the team "
                     f"{c.get('replied', 0) + c.get('no_reply', 0)}, with a reply {c.get('replied', 0)}, without {c.get('no_reply', 0)}, "
                     f"opened by the other side {c.get('inbound', 0)}, automatic answers set aside {c.get('automatic_answers', 0)}")
        if c.get("messages") and not c.get("received"):
            lines.append(f"- {channel}: the export holds no message the team received, so no reply can be read")
    for i, c in enumerate(result["candidates"], 1):
        lines += ["", f"## {i}. {c['channel']}, sent {c['sent']}, touch {c['touch']}, reply on {c['reply']['date']}",
                  "", f"Source: `{c['source']}`"]
        if c.get("subject"):
            lines += ["", f"Subject: {c['subject']}"]
        lines += ["", "```", c["body"], "```", "", "Reply:", ""] + ["> " + l for l in c["reply"]["excerpt"].split("\n")]
    return "\n".join(lines) + "\n"


def inside(path: str, root: str) -> bool:
    path, root = os.path.realpath(path), os.path.realpath(root)
    return os.path.commonpath([path, root]) == root


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--own", action="append", default=[])
    ap.add_argument("--mbox", action="append", default=[])
    ap.add_argument("--linkedin", action="append", default=[])
    a = ap.parse_args(argv)
    out = os.path.abspath(os.path.expanduser(a.out))
    if inside(out, REPO):
        raise SystemExit(f"--out {out} is inside the repository: the replies are the recipients' words, write them outside it")
    if not a.mbox and not a.linkedin:
        raise SystemExit("nothing to read: pass --mbox, --linkedin or both")
    own = [v.strip() for x in a.own for v in x.split(",") if v.strip()]
    try:
        result = run(own, a.mbox, a.linkedin)
    except ValueError as e:
        raise SystemExit(str(e))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "sends.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    text = summary(result)
    with open(os.path.join(out, "sends-summary.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
