"""ZENITH Chronicle: audit an explicit, approved event history without writing SAVE."""
from collections import Counter
from .scene import fields, ident, label, number, names, require

def check(doc):
    fields(doc, "schema branch events")
    require(type(doc["schema"]) is int and doc["schema"] == 1, "expected chronicle schema 1")
    ident(doc["branch"])
    rows = doc["events"]
    require(isinstance(rows, list) and len(rows) <= 100000, "invalid event count")
    state, done, errors, skipped = {}, set(), [], Counter()
    ids = set()
    last = -1
    for e in rows:
        fields(e, "id episode branch status evidence", "after expect change")
        key = ident(e["id"])
        require(key not in ids, "duplicate event ID")
        ids.add(key)
        ep = number(e["episode"])
        ident(e["branch"])
        require(e["status"] in ("approved", "proposed"), "invalid status")
        label(e["evidence"])
        after = names(e.get("after", []))
        for k in after:
            ident(k)
        for kind in ("expect", "change"):
            require(isinstance(e.get(kind, {}), dict), "expected state object")
            for slot, val in e.get(kind, {}).items():
                ident(slot)
                require(type(val) in (str, int, bool) or val is None, "invalid state value")
                if isinstance(val, str):
                    label(val)
        if e["branch"] != doc["branch"] or e["status"] != "approved":
            skipped["other_branch" if e["branch"] != doc["branch"] else "proposed"] += 1
            continue
        issues = []
        if ep < last:
            issues.append("chapter_order")
        last = max(last, ep)
        if not set(after) <= done:
            issues.append("missing_prerequisite")
        for slot, expected in e.get("expect", {}).items():
            # Missing information differs from a recorded null.
            if slot not in state or type(state[slot]) is not type(expected) or state[slot] != expected:
                issues.append("state_conflict:" + slot)
        for slot in e.get("change", {}):
            # No silently overwritten prior state. Explicit prior value is required.
            if slot in state and slot not in e.get("expect", {}):
                issues.append("unacknowledged_change:" + slot)
        if issues:
            errors.extend(dict(event=key, episode=ep, code=i) for i in issues)
            continue
        state.update(e.get("change", {}))
        done.add(key)
    return dict(errors=errors, approved_events=len(done), slots=len(state), skipped=dict(skipped),
                save_advanced=False, review_required=True)
