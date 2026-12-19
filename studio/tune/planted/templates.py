"""Twelve clean product screens (HTML), written by hand for the planted faults. Every part that a fault may touch carries data-role.

  .venv/bin/python -m tune.planted.templates      writes tune/planted/templates/<name>.html

Roles: title, eyebrow-free; meta (small grey text), body-text, label, field, hint, error, btn-primary, btn-secondary, btn-cancel,
num (a figure in a column), th, thead, row, card, section, group, chip, link, icon, nav-item, nav-active, toggle, radio, content,
fig (figure with fig-label, fig-value, fig-delta), stepper, selected, row-actions, card-head."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = HERE.parent.parent.parent / "app" / "fonts" / "inter-latin-wght-normal.woff2"

CSS = """
@font-face{font-family:"Inter";src:url("file://@FONT@") format("woff2");font-weight:100 900}
*{box-sizing:border-box}
html,body{margin:0}
body{width:1280px;height:800px;overflow:hidden;font:14px/1.5 "Inter",-apple-system,sans-serif;color:#33363d;background:#fff;-webkit-font-smoothing:antialiased}
.app{display:grid;grid-template-columns:220px 1fr;height:800px}
.side{background:#fafafa;border-right:1px solid #e6e8eb;padding:20px 12px;display:flex;flex-direction:column;gap:4px}
.brand{font-weight:700;font-size:16px;color:#16181d;padding:0 12px 16px}
.nav{display:flex;align-items:center;gap:10px;height:36px;padding:0 12px;border-radius:6px;color:#33363d}
.nav.on{background:#ecedef;color:#16181d;font-weight:600}
.main{display:flex;flex-direction:column;min-width:0}
.top{height:56px;border-bottom:1px solid #e6e8eb;display:flex;align-items:center;justify-content:space-between;padding:0 32px}
.top .search{width:280px;height:32px;border:1px solid #d2d5da;border-radius:6px;padding:0 12px;display:flex;align-items:center;color:#5f636c}
.avatar{width:32px;height:32px;border-radius:50%;background:#ecedef;display:grid;place-items:center;font-size:12px;font-weight:600;color:#33363d}
.content{padding:32px;display:flex;flex-direction:column;gap:24px;overflow:hidden;max-width:1060px}
.head{display:flex;align-items:center;justify-content:space-between;gap:16px}
h1{margin:0;font-size:24px;line-height:32px;font-weight:600;color:#16181d}
h2{margin:0;font-size:16px;line-height:24px;font-weight:600;color:#16181d}
p{margin:0}
.meta{font-size:12px;line-height:16px;color:#5f636c}
.body{max-width:640px}
.btn{display:inline-flex;align-items:center;justify-content:center;height:32px;padding:0 14px;border-radius:6px;font:inherit;font-size:14px;font-weight:500;border:1px solid transparent;white-space:nowrap}
.btn.pri{background:#1d1f25;color:#fff}
.btn.sec{background:#fff;color:#16181d;border-color:#d2d5da}
.btn.gh{background:transparent;color:#33363d}
.btns{display:flex;gap:8px;align-items:center}
.card{background:#fff;border:1px solid #e6e8eb;border-radius:8px;padding:20px;display:flex;flex-direction:column;gap:12px}
.card-head{display:flex;align-items:center;justify-content:space-between}
.grid{display:grid;gap:16px}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-size:12px;font-weight:600;color:#5f636c;padding:0 12px;height:36px;border-bottom:1px solid #e6e8eb}
td{padding:0 12px;height:44px;border-bottom:1px solid #eef0f2}
th.n,td.n{text-align:right;font-variant-numeric:tabular-nums}
tr.sel td{background:#eef2ff}
.chip{display:inline-flex;align-items:center;gap:6px;height:22px;padding:0 8px;border-radius:6px;font-size:12px;font-weight:500;background:#f4f5f7;color:#33363d}
.chip i{width:6px;height:6px;border-radius:50%;background:#5f636c;display:inline-block}
.chip.ok{background:#ecfdf3;color:#067647}.chip.ok i{background:#12b76a}
.chip.bad{background:#fef3f2;color:#b42318}.chip.bad i{background:#f04438}
.chip.wait{background:#fff6e5;color:#8a5200}.chip.wait i{background:#f79009}
.link{color:#2f5be0}
label.l{display:block;font-weight:500;color:#16181d;margin-bottom:6px}
.fieldwrap{display:flex;flex-direction:column}
.in{height:36px;border:1px solid #d2d5da;border-radius:6px;padding:0 12px;display:flex;align-items:center;color:#16181d;background:#fff}
.in.ph{color:#5f636c}
.form{display:flex;flex-direction:column;gap:20px;max-width:480px}
.err{color:#b42318;font-size:12px;margin-top:6px}
.row{display:flex;align-items:center;justify-content:space-between;height:48px;border-bottom:1px solid #eef0f2}
.rows{display:flex;flex-direction:column}
.sw{width:36px;height:20px;border-radius:10px;background:#d2d5da;position:relative;display:inline-block}
.sw::after{content:"";position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff}
.sw.on{background:#1d1f25}.sw.on::after{left:18px}
.ic{width:16px;height:16px;fill:none;stroke:#5f636c;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:none}
.fig{display:flex;flex-direction:column;gap:4px}
.fig .v{font-size:28px;line-height:36px;font-weight:600;color:#16181d}
.fig .d{font-size:12px;color:#067647}
.steps{display:flex;gap:8px;align-items:center}
.step{display:flex;align-items:center;gap:8px;color:#5f636c}
.step b{width:24px;height:24px;border-radius:50%;border:1px solid #d2d5da;display:grid;place-items:center;font-size:12px;font-weight:600}
.step.on{color:#16181d;font-weight:600}.step.on b{background:#1d1f25;color:#fff;border-color:#1d1f25}
.sep{flex:1;height:1px;background:#e6e8eb;min-width:24px}
.cal{display:grid;grid-template-columns:repeat(7,1fr);border-top:1px solid #e6e8eb;border-left:1px solid #e6e8eb}
.cal>div{height:84px;border-right:1px solid #e6e8eb;border-bottom:1px solid #e6e8eb;padding:6px 8px;font-size:12px;color:#5f636c;display:flex;flex-direction:column;gap:4px;overflow:hidden}
.cal>div.h{height:32px;font-weight:600;align-items:flex-start}
.ev{background:#eef2ff;color:#2f4bb8;border-radius:4px;padding:1px 6px;font-size:12px;white-space:nowrap}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;align-items:start}
.kcard{background:#fff;border:1px solid #e6e8eb;border-radius:8px;padding:12px;display:flex;flex-direction:column;gap:8px}
.col{background:#fafafa;border-radius:8px;padding:12px;display:flex;flex-direction:column;gap:12px}
.bars{display:flex;align-items:flex-end;gap:16px;height:140px;border-bottom:1px solid #e6e8eb}
.bars i{flex:1;background:#5f636c;border-radius:4px 4px 0 0;display:block}
.plan{display:flex;flex-direction:column;gap:12px}
.plan .p{font-size:28px;font-weight:600;color:#16181d}
ul.f{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:8px}
.msg{display:flex;flex-direction:column;gap:2px;padding:12px 16px;border-bottom:1px solid #eef0f2}
.msg.u .s{font-weight:600;color:#16181d}
.split{display:grid;grid-template-columns:380px 1fr;gap:0;border:1px solid #e6e8eb;border-radius:8px;overflow:hidden}
.split>div:first-child{border-right:1px solid #e6e8eb}
""".replace("@FONT@", str(FONT))

ICON = '<svg class="ic" data-role="icon" viewBox="0 0 16 16"><path d="%s"/></svg>'
ICONS = {"home": "M2 7l6-5 6 5v7H2z", "doc": "M4 2h6l3 3v9H4z", "user": "M8 8a3 3 0 100-6 3 3 0 000 6zM3 14c0-3 2-4 5-4s5 1 5 4", "chart": "M2 13h12M4 11V7M8 11V3M12 11V6", "gear": "M8 5a3 3 0 100 6 3 3 0 000-6zM8 1v2M8 13v2M1 8h2M13 8h2"}


def icon(name):
    return ICON % ICONS[name]


NAV = [("home", "Overview"), ("doc", "Invoices"), ("user", "Customers"), ("chart", "Reports"), ("gear", "Settings")]


def shell(active, body, title_text):
    nav = "".join('<div class="nav%s" data-role="nav-item%s">%s<span>%s</span></div>' % (
        " on" if n == active else "", " nav-active" if n == active else "", icon(i), n) for i, n in NAV)
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>
<div id="plate"><div class="app"><aside class="side" data-role="side"><div class="brand">Fieldbook</div>%s</aside>
<div class="main"><header class="top"><div class="search" data-role="search">Search</div><div class="avatar">FB</div></header>
<main class="content" data-role="content">%s</main></div></div></div></body></html>""" % (title_text, CSS, nav, body)


def btn(kind, text, role=None):
    role = role or {"pri": "btn-primary", "sec": "btn-secondary", "gh": "btn-ghost"}[kind]
    return '<span class="btn %s" data-role="%s">%s</span>' % (kind, role, text)


def chip(kind, text):
    return '<span class="chip %s" data-role="chip"><i></i><span class="ct">%s</span></span>' % (kind, text)


def fig(label, value, delta):
    return ('<div class="fig" data-role="fig"><span class="meta" data-role="fig-label">%s</span>'
            '<span class="v" data-role="fig-value num">%s</span><span class="d" data-role="fig-delta">%s</span></div>' % (label, value, delta))


def field(label, value="", hint="", ph=False):
    return ('<div class="fieldwrap" data-role="group"><label class="l" data-role="label">%s</label><div class="in%s" data-role="field">%s</div>%s</div>'
            % (label, " ph" if ph else "", value, ('<span class="meta" data-role="hint" style="margin-top:6px">%s</span>' % hint) if hint else ""))


def table(heads, rows, numeric=(), selected=None, actions=False):
    th = "".join('<th class="%s" data-role="th">%s</th>' % ("n" if i in numeric else "", h) for i, h in enumerate(heads))
    if actions:
        th += '<th data-role="th"></th>'
    body = ""
    for r, cells in enumerate(rows):
        tds = ""
        for i, c in enumerate(cells):
            tds += '<td class="%s"%s>%s</td>' % ("n" if i in numeric else "", ' data-role="num"' if i in numeric else "", c)
        if actions:
            tds += '<td data-role="row-actions" style="text-align:right">%s</td>' % '<span class="link" data-role="link">Open</span>'
        body += '<tr data-role="row%s"%s>%s</tr>' % (" selected" if r == selected else "", ' class="sel"' if r == selected else "", tds)
    return '<table data-role="table"><thead data-role="thead"><tr>%s</tr></thead><tbody>%s</tbody></table>' % (th, body)


CUSTOMERS = ["Acme Ltd", "Bluebird Foods", "Cedar Works", "Delta Freight", "Evergreen Co", "Fjord Supply", "Granite Labs", "Harbor Print"]
STATUS = [("ok", "Paid"), ("wait", "Due"), ("bad", "Overdue"), ("ok", "Paid"), ("wait", "Due"), ("ok", "Paid"), ("bad", "Overdue"), ("ok", "Paid")]
AMOUNTS = ["1,240.00", "860.50", "12,300.00", "415.00", "2,075.25", "98.00", "5,640.00", "730.10"]


def t_list():
    rows = [[f"INV-{1040 + i}", CUSTOMERS[i], f"{3 + i} Jan", chip(*STATUS[i]), AMOUNTS[i]] for i in range(8)]
    body = ('<div class="head"><div><h1 data-role="title">Invoices</h1><p class="meta" data-role="meta">8 of 214 shown</p></div><div class="btns">%s%s</div></div>'
            '<div class="card" data-role="card" style="padding:0">%s</div><p class="meta" data-role="meta">Amounts in USD. Updated a minute ago.</p>'
            % (btn("sec", "Export"), btn("pri", "New invoice"), table(["Number", "Customer", "Due", "Status", "Amount"], rows, numeric=(4,), actions=True)))
    return shell("Invoices", body, "Invoices")


def t_record():
    facts = "".join('<div class="row" data-role="row"><span data-role="label">%s</span><span data-role="value">%s</span></div>' % kv for kv in
                    [("Customer", "Acme Ltd"), ("Issued", "3 Jan 2026"), ("Due", "2 Feb 2026"), ("Terms", "Net 30")])
    items = table(["Item", "Qty", "Price", "Total"], [["Design work", "10", "90.00", "900.00"], ["Hosting", "12", "20.00", "240.00"], ["Domain", "1", "100.00", "100.00"]], numeric=(1, 2, 3))
    body = ('<div class="head"><div><h1 data-role="title">Invoice 1042</h1><p class="meta" data-role="meta">Created 3 Jan by the billing team</p></div><div class="btns">%s%s%s</div></div>'
            '<div class="grid" style="grid-template-columns:1fr 1.6fr"><div class="card" data-role="card"><div class="card-head" data-role="card-head"><h2>Details</h2>%s</div><div class="rows" data-role="group">%s</div></div>'
            '<div class="card" data-role="card"><div class="card-head" data-role="card-head"><h2>Line items</h2>%s</div>%s<div class="row" data-role="row"><span data-role="label">Total due</span><span class="num" data-role="num" style="font-weight:600;color:#16181d">1,240.00</span></div></div></div>'
            '<p class="body" data-role="body-text">Payment is due within thirty days of the issue date. A late fee of one percent a month applies to any unpaid balance after the due date, and the customer is reminded by email.</p>'
            % (btn("gh", "Cancel", "btn-cancel"), btn("sec", "Edit"), btn("pri", "Send invoice"), chip("wait", "Due"), facts, chip("wait", "Draft"), items))
    return shell("Invoices", body, "Invoice 1042")


def t_dashboard():
    figs = "".join('<div class="card" data-role="card">%s</div>' % fig(*f) for f in
                   [("Revenue", "$48,200", "+4.2% this month"), ("Open invoices", "37", "+3 this week"), ("Overdue", "$6,540", "-1.1% this week"), ("New customers", "12", "+2 this month")])
    bars = "".join('<i style="height:%d%%"></i>' % h for h in (42, 55, 48, 70, 62, 80, 74, 90))
    rows = [[CUSTOMERS[i], f"{i + 2} Jan", chip(*STATUS[i]), AMOUNTS[i]] for i in range(4)]
    body = ('<div class="head"><h1 data-role="title">Overview</h1>%s</div><div class="grid" style="grid-template-columns:repeat(4,1fr)">%s</div>'
            '<div class="grid" style="grid-template-columns:1.2fr 1fr"><div class="card" data-role="card"><div class="card-head" data-role="card-head"><h2>Revenue by month</h2><span class="meta" data-role="meta">Last 8 months</span></div><div class="bars">%s</div></div>'
            '<div class="card" data-role="card"><div class="card-head" data-role="card-head"><h2>Recent invoices</h2><span class="link" data-role="link">View all</span></div>%s</div></div>'
            % (btn("sec", "Last 30 days"), figs, bars, table(["Customer", "Due", "Status", "Amount"], rows, numeric=(3,))))
    return shell("Overview", body, "Overview")


def t_form():
    body = ('<div class="head"><div><h1 data-role="title">New customer</h1><p class="meta" data-role="meta">Fields marked with a star are required</p></div></div>'
            '<div class="form" data-role="form">%s%s%s%s'
            '<div data-role="group"><label class="l" data-role="label">Billing type</label><div style="display:flex;gap:20px"><span data-role="radio"><span style="display:inline-block;width:14px;height:14px;border:1px solid #1d1f25;border-radius:50%%;background:radial-gradient(#1d1f25 40%%,#fff 45%%);vertical-align:-2px"></span> Monthly</span><span data-role="radio"><span style="display:inline-block;width:14px;height:14px;border:1px solid #d2d5da;border-radius:50%%;vertical-align:-2px"></span> Yearly</span></div></div>'
            '<div class="btns">%s%s</div></div>'
            % (field("Company name", "Acme Ltd"), field("Billing email", "billing@acme.example", "We send invoices here."), field("Tax number", "", "Optional", ph=True),
               '<div class="fieldwrap" data-role="group"><label class="l" data-role="label">Phone</label><div class="in" data-role="field" style="border-color:#f04438">555</div><span class="err" data-role="error">Enter a phone number with at least 7 digits.</span></div>',
               btn("gh", "Cancel", "btn-cancel"), btn("pri", "Save customer")))
    return shell("Customers", body, "New customer")


def t_settings():
    def row(name, desc, on):
        return ('<div class="row" data-role="row" style="height:64px"><div><div data-role="label" style="font-weight:500;color:#16181d">%s</div><div class="meta" data-role="meta">%s</div></div><span class="sw%s" data-role="toggle"></span></div>'
                % (name, desc, " on" if on else ""))
    body = ('<div class="head"><h1 data-role="title">Settings</h1>%s</div>'
            '<div class="card" data-role="card"><h2>Notifications</h2><div class="rows" data-role="group">%s%s%s</div></div>'
            '<div class="card" data-role="card"><h2>Account</h2><div class="rows" data-role="group">%s<div class="row" data-role="row"><span data-role="label">Password</span><span class="link" data-role="link">Change</span></div></div>'
            '<p class="body" data-role="body-text">Signing out on this device does not end your sessions on other devices. You can end all of them from the security page at any time.</p></div>'
            % (btn("pri", "Save changes"), row("Email alerts", "Send a message when an invoice is paid", True), row("Weekly summary", "A report every Monday morning", True),
               row("Reminders", "Remind customers three days before the due date", False), row("Two-step sign in", "Ask for a code on new devices", True)))
    return shell("Settings", body, "Settings")


def t_calendar():
    days = "".join('<div class="h" data-role="th">%s</div>' % d for d in "Mon Tue Wed Thu Fri Sat Sun".split())
    cells = ""
    for n in range(1, 36):
        day = n if n <= 31 else n - 31
        ev = {3: "Payroll run", 9: "Review", 12: "Invoice batch", 17: "Audit call", 24: "Tax filing"}.get(n)
        cells += '<div data-role="group"><span data-role="num">%d</span>%s</div>' % (day, '<span class="ev" data-role="chip">%s</span>' % ev if ev else "")
    body = ('<div class="head"><div><h1 data-role="title">Calendar</h1><p class="meta" data-role="meta">January 2026</p></div><div class="btns">%s%s%s</div></div><div class="cal" data-role="card">%s%s</div>'
            % (btn("sec", "Previous"), btn("sec", "Next"), btn("pri", "New event"), days, cells))
    return shell("Reports", body, "Calendar")


def t_inbox():
    items = "".join('<div class="msg%s" data-role="row"><span class="s" data-role="label">%s</span><span data-role="body-text">%s</span><span class="meta" data-role="meta">%s</span></div>'
                    % (" u" if i < 2 else "", CUSTOMERS[i], sub, t) for i, (sub, t) in enumerate(
                        [("Payment sent for INV-1040", "9:41"), ("Question about the last invoice", "9:12"), ("Thanks for the update", "Yesterday"), ("Remittance advice", "Yesterday"), ("Change of address", "Mon"), ("Receipt for March", "Mon")]))
    body = ('<div class="head"><h1 data-role="title">Messages</h1>%s</div><div class="split" data-role="card"><div>%s</div><div style="padding:24px;display:flex;flex-direction:column;gap:12px">'
            '<h2>Payment sent for INV-1040</h2><span class="meta" data-role="meta">From Acme Ltd, 9:41</span><p class="body" data-role="body-text">Hello, the payment for the first invoice of January went out this morning by bank transfer. It should reach your account within two working days. Please tell us if it does not arrive by Friday and we will trace it.</p><div class="btns">%s%s</div></div></div>'
            % (btn("pri", "Compose"), items, btn("pri", "Reply"), btn("sec", "Archive")))
    return shell("Customers", body, "Messages")


def t_customers():
    rows = [[CUSTOMERS[i], f"{3 + i}", AMOUNTS[i], chip(*STATUS[i])] for i in range(7)]
    body = ('<div class="head"><h1 data-role="title">Customers</h1><div class="btns"><div class="in ph" style="width:220px" data-role="field">Filter by name</div>%s</div></div>'
            '<div class="card" data-role="card" style="padding:0"><div style="padding:12px 16px;display:flex;justify-content:space-between;border-bottom:1px solid #e6e8eb"><span data-role="meta" class="meta">1 selected</span><div class="btns">%s%s</div></div>%s</div>'
            % (btn("pri", "Add customer"), btn("sec", "Archive"), btn("sec", "Export"), table(["Customer", "Invoices", "Balance", "Status"], rows, numeric=(1, 2), selected=2)))
    return shell("Customers", body, "Customers")


def t_pricing():
    def plan(name, price, feats, on=False):
        return ('<div class="card plan" data-role="card"><h2>%s</h2><div class="p" data-role="num">%s<span class="meta" data-role="meta"> a month</span></div><div class="btns">%s</div><ul class="f">%s</ul></div>'
                % (name, price, btn("pri" if on else "sec", "Choose " + name), "".join('<li data-role="row">%s</li>' % f for f in feats)))
    body = ('<div class="head"><div><h1 data-role="title">Plans</h1><p class="meta" data-role="meta">Change or cancel at any time</p></div></div><div class="grid" style="grid-template-columns:repeat(3,1fr)">%s%s%s</div>'
            % (plan("Starter", "$9", ["1 user", "20 invoices a month", "Email support"]), plan("Team", "$29", ["5 users", "Unlimited invoices", "Reminders", "Email support"], True), plan("Business", "$79", ["20 users", "Unlimited invoices", "Reports", "Priority support"])))
    return shell("Settings", body, "Plans")


def t_stepper():
    steps = '<div class="steps" data-role="stepper"><div class="step on"><b>1</b>Company</div><div class="sep"></div><div class="step"><b>2</b>Billing</div><div class="sep"></div><div class="step"><b>3</b>Review</div></div>'
    body = ('<div class="head"><h1 data-role="title">Set up your account</h1></div>%s<div class="form" data-role="form">%s%s%s<div class="btns" style="justify-content:space-between">%s%s</div></div>'
            % (steps, field("Company name", "Acme Ltd"), field("Country", "Sweden"), field("Team size", "5 to 10", "Used to suggest a plan."), btn("sec", "Back"), btn("pri", "Next")))
    return shell("Overview", body, "Set up")


def t_board():
    def kc(title, meta, kind, text):
        return '<div class="kcard" data-role="card"><span data-role="label" style="font-weight:500;color:#16181d">%s</span><span class="meta" data-role="meta">%s</span>%s</div>' % (title, meta, chip(kind, text))
    cols = ""
    for name, cards in [("To send", [("Acme Ltd", "INV-1043", "wait", "Draft"), ("Cedar Works", "INV-1044", "wait", "Draft")]),
                        ("Waiting", [("Bluebird Foods", "INV-1041", "wait", "Due"), ("Fjord Supply", "INV-1045", "wait", "Due"), ("Harbor Print", "INV-1046", "bad", "Overdue")]),
                        ("Paid", [("Delta Freight", "INV-1040", "ok", "Paid"), ("Granite Labs", "INV-1039", "ok", "Paid")])]:
        cols += '<div class="col" data-role="group"><div class="card-head" data-role="card-head"><h2>%s</h2><span class="meta" data-role="meta">%d</span></div>%s</div>' % (name, len(cards), "".join(kc(*c) for c in cards))
    body = '<div class="head"><h1 data-role="title">Pipeline</h1>%s</div><div class="cols">%s</div>' % (btn("pri", "New invoice"), cols)
    return shell("Invoices", body, "Pipeline")


def t_article():
    body = ('<div class="head"><h1 data-role="title">Late payments</h1></div><p class="body" data-role="body-text" style="max-width:none">Customers pay late for many reasons, and most of them are not about money. An invoice that is hard to read, or that goes to the wrong address, waits in a queue until someone notices. The first step is to send the invoice to the person who pays it, with the amount, the due date and the way to pay in the first lines of the message, so nothing has to be looked up.</p>'
            '<p class="body" data-role="body-text" style="max-width:none">Reminders work best when they come before the due date, not after. A short note three days earlier removes most of the delay. If an invoice is still unpaid a week after the due date, call; a person answers a call faster than an email.</p>'
            '<div class="card" data-role="card"><h2>Related</h2><div class="rows" data-role="group"><div class="row" data-role="row"><span class="link" data-role="link">How reminders work</span><span class="meta" data-role="meta">3 min</span></div><div class="row" data-role="row"><span class="link" data-role="link">Late fees and terms</span><span class="meta" data-role="meta">5 min</span></div><div class="row" data-role="row"><span class="link" data-role="link">Write off a bad debt</span><span class="meta" data-role="meta">4 min</span></div></div></div>')
    return shell("Reports", body, "Late payments")


TEMPLATES = {"list": t_list, "record": t_record, "dashboard": t_dashboard, "form": t_form, "settings": t_settings, "calendar": t_calendar,
             "inbox": t_inbox, "customers": t_customers, "pricing": t_pricing, "stepper": t_stepper, "board": t_board, "article": t_article}


def write_all(folder=HERE / "templates"):
    folder.mkdir(parents=True, exist_ok=True)
    for name, fn in TEMPLATES.items():
        (folder / (name + ".html")).write_text(fn())
    return sorted(TEMPLATES)


if __name__ == "__main__":
    print(write_all())
