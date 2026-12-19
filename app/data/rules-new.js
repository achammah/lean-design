if (window.RULES_SRC) { Object.assign(window.RULES_SRC, {}); window.RULE_TOTAL = Object.keys(window.RULES_SRC).length;
(function () { const c = {}; Object.values(window.RULES_SRC).forEach((r) => { c[r.group] = (c[r.group] || 0) + 1; }); window.GROUP_COUNTS = c; })(); }
