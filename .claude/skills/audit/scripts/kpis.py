"""Writes the pipeline starting numbers into the client brain's 10-data/kpis/ from derived/baseline.json and winloss.json.
The folder takes machine-written numbers only, so this script is the writer. Usage: kpis.py <day_dir> <out_path>"""
import json, sys
from baseline import half_up
from report import grade_meetings, grade_meetings_unread, grade_open_count, grade_open_value, grade_cycle, grade_win_year, grade_win_total, plural, verb, code, split, IN_DEFAULT


def render(b: dict, w: dict) -> str:
    """Every reliability line is the grade report.py gives the same number, from the same derived values."""
    def whole(x): return int(x) if float(x).is_integer() else x
    def mm(t): return whole(b['meetings'][f'minimum_on_sales_deals / {t}']['average_12_months'])
    def mx(t): return whole(b['meetings'][f'maximum_on_deals_or_client_companies / {t}']['average_12_months'])
    def v(x): return '/' if x is None else x
    pipeline = b['sales_pipeline']
    L = []
    for t, key in [('All', 'all')] + [(t, t) for t in b['territories']]:
        a = b[key]; op = a['open_pipeline']; cy = a['cycle_days']; wr = a['win_rate_by_close_year']
        closed = a['closed']['won'] + a['closed']['lost']
        L.append(f"## {t}\n")
        head = f"- **Meetings a month on {pipeline} deals**: "
        if not b.get('meetings_read', True):
            L.append(head + f"not counted, the CRM key opens no meeting. Reliability: {grade_meetings_unread()}")
        elif mx(key) == 0:
            L.append(head + f"no meeting logged in the 12 months {b['window']}. Reliability: {grade_meetings(mm(key), mx(key), pipeline)}")
        else:
            L.append(head + f"{mm(key)}, average of the 12 months {b['window']}; counting every meeting on a deal of {pipeline} or with a company "
                     f"that has one gives {mx(key)}. Reliability: {grade_meetings(mm(key), mx(key), pipeline)}")
        L.append(f"- **Open deals in {pipeline} on {b['today']}**: {op['deals']:,}, by stage " + ", ".join(f"{k} {n:,}" for k, n in op['by_stage'].items())
                 + f". Reliability: {grade_open_count(op['stale'])}")
        cur = op.get('currencies', {})
        value = (f"no total, the amounts do not share one currency: {split(cur)}" if len(cur) > 1 else
                 f"{int(op['amount_sum']):,}{code(cur) or IN_DEFAULT}")
        L.append(f"- **Open pipeline value**: {value}, on the {plural(op['deals_with_amount'], 'open deal')} that "
                 f"{verb(op['deals_with_amount'], 'carries', 'carry')} an amount. Reliability: "
                 + grade_open_value(op['deals'], op['deals_with_amount'], op['stale'], op['past_closedate'], cur))
        L.append(f"- **Median cycle, creation to close**: won {v(cy['won_all_time']['median'])} days on {cy['won_all_time']['n']:,} deals, lost "
                 f"{v(cy['lost_all_time']['median'])} days on {cy['lost_all_time']['n']:,}, batch closes and negative cycles left out. Reliability: {grade_cycle(cy)}")
        L.append("- **Win rate by year of close**: " + (", ".join(f"{y}{' up to ' + b['today'] if y == b['today'][:4] else ''} {half_up(100 * r['won'] / (r['won'] + r['lost']))}% ({r['won']:,} won, {r['lost']:,} lost)" for y, r in sorted(wr.items())) or "no closed deal")
                 + f". Reliability: {grade_win_year(cy, wr, closed)}\n")
    tot = w['closed']
    closed = tot['won'] + tot['lost']
    rate = f"{half_up(100 * tot['won'] / closed)}% won" if closed else "no win rate yet"
    head = f'''---
status: emergent
scope: company
description: "Pipeline starting numbers from the CRM, {b['today']}"
last-reviewed: {b['today']}
tags: [data, metrics]
related: []
---

# Pipeline starting numbers, CRM snapshot of {b['today']}

Written by `kpis.py` from `baseline.json` and `winloss.json`, the outputs of the CRM snapshot of {b['today']}, not typed by hand. The definitions and the checks behind every value are in [[09-sources/research/{b['today']}-{b['crm']}-crm-analysis.md]], section 3. These are the numbers the reviews at day 30, 60 and 90 read again.

Over all closed {pipeline} deals in the snapshot: {tot['won']:,} won and {tot['lost']:,} lost, {rate}. Reliability: {grade_win_total(b['all']['cycle_days'], closed)}

'''
    return head + '\n'.join(L)


if __name__ == '__main__':
    d = sys.argv[1]
    with open(f'{d}/derived/baseline.json', encoding='utf-8') as f:
        b = json.load(f)
    with open(f'{d}/derived/winloss.json', encoding='utf-8') as f:
        w = json.load(f)
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        f.write(render(b, w))
