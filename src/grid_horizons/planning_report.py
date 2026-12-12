"""An offline decision brief generated from the same two-source comparison."""
from html import escape

from . import comparison, forecast, portfolio

LABELS = {'none': 'No build', 'reinforce': 'Reinforcement', 'efficiency': 'Efficiency',
          'solar': 'Solar', 'both': 'Both forecasts', 'consumer': 'Consumer', 'utility': 'Utility'}
SYMBOL = {'FEASIBLE': '+', 'INFEASIBLE': '×', 'INCONCLUSIVE': '?'}
VIEWS = ('both', *forecast.SOURCES)


def _money(value):
    return f'USD {value:,.2f}'


def _why(outcome):
    notes = list(outcome['blocked_by'])
    v = outcome['first_violation']
    if v:
        notes.append(f"{v['season']} {v['year']}, interval {v['interval']} · {v['reason']} "
                     f"{v['value']:.12g} {v['unit']} (limit {v['limit']})")
    failure = outcome['first_failure']
    if failure:
        notes.append(f"{failure['state']} · {failure['season']} {failure['year']}, "
                     f"interval {failure['interval']} · {failure['reason']}")
    return escape(' · '.join(notes) or outcome['state'])


def _exclusion(row, view):
    if view != 'both':
        return _why(row['outcomes'][view])
    notes = [LABELS[name] + ' · ' + _why(result) for name, result in row['outcomes'].items()
             if result['state'] != 'FEASIBLE']
    return '<br>'.join(notes) or 'FEASIBLE'


def _state(row, view):
    return row['state'] if view == 'both' else row['outcomes'][view]['state']


def _matrix(rows, view, preferred, years):
    tracks = []
    for option in portfolio.PROJECTS:
        cells = []
        for row in rows:
            if row['option'] != option:
                continue
            state, year = _state(row, view), row['online_year']
            picked = preferred and (option, year) == (preferred['option'], preferred['online_year'])
            name = f'{LABELS[option]} {year} {state}' + (' preferred' if picked else '')
            cells.append(f'<span class="cell {state}{" pick" if picked else ""}" role="img" '
                         f'aria-label="{name}" title="{name}">{SYMBOL[state]}</span>')
        tracks.append(f'<div class="track"><b>{LABELS[option]}</b><div class="cells">{"".join(cells)}</div></div>')
    return f"""<div class="axis"><span>{years[0]}</span><span>Online year</span><span>{years[-1]}</span></div>
    {''.join(tracks)}
    <p class="key">+ Pass &nbsp; × Blocked &nbsp; ? Unresolved &nbsp; □ Preferred build</p>"""


def _details(rows, view):
    items = []
    for row in rows:
        items.append(f"""<tr><th>{LABELS[row['option']]}</th><td>{row['order_year'] or '—'}</td>
        <td>{row['online_year'] or '—'}</td><td>{_money(row['present_cost_usd'])}</td>
        <td>{_exclusion(row, view)}</td></tr>""")
    return f"""<details><summary>Inspect all {len(rows)} calendars</summary>
    <div class="scroll" tabindex="0"><table><caption>Order-year capital discounted to the first year.
    Only feasible calendars can rank. A dash means no build.</caption>
    <thead><tr><th>Option</th><th>Order</th><th>Online</th><th>Present cost</th>
    <th>Checks and first evidence</th></tr></thead><tbody>{''.join(items)}</tbody></table></div></details>"""


def _panel(report, view, years):
    rows = report['alternatives']
    if view == 'both':
        best, decision = report['shared'], report['decision']
    else:
        source = report['forecasts'][view]
        best, decision = source['preferred'], source['decision']
    if not best:
        heading, dates, cost = 'No preferred calendar', 'Review unresolved cases or exclusions.', '—'
    elif best['option'] == 'none':
        heading, dates, cost = f'No build through {years[-1]}', 'All modeled baseline days pass.', _money(0)
    else:
        heading = f"{LABELS[best['option']]} in {best['online_year']}"
        dates = f"Order year {best['order_year']} · {_money(best['cost_usd'])} at order"
        cost = _money(best['present_cost_usd'])
    passes = sum(_state(row, view) == 'FEASIBLE' for row in rows)
    return f"""<section id="panel-{view}" aria-label="{LABELS[view]}">
    <div class="hero"><div><span class="badge">{decision}</span><h2>{heading}</h2>{dates}</div>
    <div class="metric">Present capital · {years[0]}<strong>{cost}</strong>
    {passes} of {len(rows)} calendars feasible</div></div>
    <h3>Which years pass?</h3>{_matrix(rows, view, best, years)}
    <p class="note"><b>No build</b> &nbsp; {_exclusion(rows[0], view)}</p>
    {_details(rows, view)}</section>"""


def _deferral(report):
    wait = report['wait_one_year']
    if not wait:
        return 'No one-year comparison within the horizon for the shared choice.'
    reason = {
        'INFEASIBLE': 'No eligible saving',
        'INCONCLUSIVE': 'Savings unresolved',
        'FEASIBLE': 'Delay meets both forecasts',
    }[wait['state']]
    return (f"{LABELS[wait['option']]} in {wait['online_year']} · {wait['state']}. "
            f"{reason}.<br>{_exclusion(wait, 'both')}")


def render(study, site):
    """Return one self-contained HTML document without embedding the source inputs."""
    report = comparison.compare(study, site)
    years = forecast.reconcile(study['forecasts'])['years']
    a = study['assumptions']
    controls = ''.join(f'<input type="radio" name="view" id="{v}" aria-controls="panel-{v}"'
                       f'{" checked" if v == "both" else ""}><label for="{v}">{LABELS[v]}</label>' for v in VIEWS)
    panels = ''.join(_panel(report, view, years) for view in VIEWS)
    premium = report['premium_usd']
    gaps = ('No comparable pair of preferences.' if premium is None else
            '<br>'.join(f"Above {name} alone · {_money(premium[name])}" for name in forecast.SOURCES))
    provenance = ''.join(f"<li>{LABELS[name]} · {study['forecasts'][name]['as_of']} · "
                         f"<code>{report['forecasts'][name]['input_sha256']}</code></li>"
                         for name in forecast.SOURCES)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Grid Horizons · Investment comparison</title><style>{STYLE}</style></head>
<body><main><header><b>GRID HORIZONS</b><span>FICTIONAL STUDY &nbsp; / &nbsp; {years[0]}–{years[-1]}</span></header>
<h1>When does the grid need more capacity?</h1>
<p>Compare the proposed {a['planned_year']} reinforcement across two forecasts for <b>{escape(site)}</b>.
Only this site's source changes. The online year is the first year in service.</p>
<fieldset><legend>Choose a forecast</legend>{controls}{panels}</fieldset>
<h2 class="shared">What does covering both forecasts cost?</h2>
<div class="split"><article><h3>Capital premium</h3>{gaps}</article>
<article><h3>Wait one more year</h3>{_deferral(report)}</article></div>
<p><b>Revisit the comparison</b> when the connection date, coincident peak or budget changes.
Confirm the forecast with a human before changing the study. Neither vintage has an assigned probability.</p>
<footer><h3>Study record</h3>
<p>Five fictional buses · two representative days per year · {a['lead_years']} years of lead time ·
{_money(a['annual_budget_usd'])} annual ceiling · {a['discount_rate']:.4%} discount rate.
Compare capital only. No national adequacy or operating conclusion follows.</p>
<p>ABANDON applies to the proposed reinforcement. INFEASIBLE means a known exclusion.
INCONCLUSIVE withholds preference when missing evidence could change it.
Intervals 0–3 are six hours each. Solver update 1e-10 pu · power residual 1e-7 pu · energy 1e-6 kWh ·
iteration limit {a['max_iterations']}.</p>
<details><summary>Input fingerprints and replay</summary>
<p>Original source for this site · {report['selected']}. Each date identifies a forecast vintage. Each SHA-256 identifies the whole study variant with that source selected. Match it before replaying.</p>
<ul>{provenance}</ul><code>python3 grid-horizons.py plan compare study.json --site {escape(site)}</code>
<p>For a failure, select its source in a fresh copy and use plan explain with that case's year, season and active
option. Before commissioning use none. Keep both original forecasts for the replay.</p></details></footer>
</main></body></html>
"""

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f4f5ed;color:#163331;font:16px/1.52 system-ui,sans-serif}
main{max-width:1020px;margin:auto;padding:24px 36px 64px}
header,.axis,.hero{display:flex;justify-content:space-between;gap:10px}
header{font-size:12px;letter-spacing:.1em;border-bottom:1px solid #80948e;padding-bottom:14px}
h1,h2{font:normal clamp(32px,5vw,56px)/1.06 Georgia,serif;letter-spacing:-.036em;margin:32px 0 12px}
h2{font-size:clamp(26px,4vw,40px);margin:12px 0}
h3{font-size:17px;margin:0 0 12px}
p{max-width:84ch;margin:14px 0 24px}
fieldset{border:0;margin:0;padding:0;min-width:0}
legend,input{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
label{display:inline-block;padding:9px 18px;background:#dfe6dd;border-radius:8px 8px 0 0;
margin-right:4px;font-weight:600;font-size:15px;cursor:pointer}
input:focus-visible+label{outline:3px solid #bc5506;outline-offset:2px}
input:checked+label,.hero{background:#123d3b;color:#fff}
section{display:none;background:#fff;border-radius:0 12px 12px 12px;padding:0 26px 18px}
#both:checked~#panel-both,#utility:checked~#panel-utility,#consumer:checked~#panel-consumer{display:block}
.hero{margin:0 -26px 20px;padding:24px 26px;align-items:center;border-radius:0 12px 0 0;font-size:14px}
.badge{color:#173c34;background:#d0f89a;font:bold 12px monospace;padding:4px 8px;letter-spacing:.07em}
.metric{font-variant-numeric:tabular-nums;border-left:1px solid #92b5ad;padding:4px 16px 4px 26px}
strong{display:block;font-size:24px;color:#d0f89a}
.track{display:grid;grid-template-columns:150px 1fr;align-items:center;margin-top:4px;font-size:14px}
.cells{display:grid;grid-template-columns:repeat(20,1fr);gap:3px;text-align:center}
.cell{font:bold 16px/1.9 monospace;background:#fae2d0;color:#8f3b13;border-radius:3px}
.FEASIBLE{color:#004b40;background:#bcebd7}
.INCONCLUSIVE{color:#4a4283;background:#e9e5fa}
.pick{outline:2px solid #123d3b;outline-offset:-2px}
.axis{margin-left:150px;font:13px monospace}
.key,footer,details{font-size:14px}
.key{text-align:right;margin:10px 0 18px;max-width:none}
.note{max-width:none;border-left:3px solid #bb6431;background:#faf6ee;padding:12px;font-size:15px;margin:12px 0}
summary{font-weight:bold;cursor:pointer;padding:8px 0}
.scroll{max-height:38vh;overflow:auto}
table{font-size:13px;width:100%;text-align:left;border-collapse:collapse}
caption{text-align:left;padding:6px 0}
td,th{padding:8px;border-bottom:1px solid #dae3db;vertical-align:top}
thead{position:sticky;top:0;background:#e8eee8}
.shared{margin:32px 0 16px}
.split{display:grid;grid-template-columns:2fr 3fr;gap:12px}
article{padding:20px;background:#fff;border-radius:10px}
footer{border-top:1px solid #80948e;padding-top:20px}
code{overflow-wrap:anywhere}
@media(max-width:730px){
 main{padding:18px 12px}header{font-size:10px;letter-spacing:0}
 label{font-size:12px;padding:10px 6px}
 section{padding:0 10px 12px}.hero{margin:0 -10px 18px;display:block;padding:20px 14px}
 .metric{padding:12px 0 0;border:0}.track,.split{display:block}.axis{margin:0}
 .cells{gap:2px}.cell,.key{font-size:12px}article{margin-bottom:10px}
}
@media print{
 body{background:white;color:black}main{padding:0}
 section{display:block;break-before:page}section:first-of-type{break-before:auto}
 section::before{content:attr(aria-label);font-weight:bold}label,input{display:none}
 .hero,strong{color:black;background:white}.scroll{max-height:none;overflow:visible}
}
"""
