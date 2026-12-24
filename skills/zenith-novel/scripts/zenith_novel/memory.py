"""ZENITH Memory: approved fact-slot turn references, compact recall, no parallel canon."""
from collections import Counter
from .scene import fields, ident, names, number, require
from .scene import prepare

def weights(doc, history, binding=None, limit=12, selected=None):
    fields(history,"schema series branch turns")
    require(type(history["schema"]) is int and history["schema"]==1,"invalid memory schema")
    require(history["series"]==doc["series"] and history["branch"]==doc["branch"],"memory scope mismatch")
    rows=history["turns"]
    require(isinstance(rows,list) and len(rows)<=100000,"invalid turn history")
    require(type(limit) is int and 1<=limit<=200,"invalid memory window")
    # Resolve before retrieval, so obsolete or secret references never enter the pack.
    if selected is None:
        _,report,_=prepare(doc,binding)
        selected=report['selected']
    approved=[]
    seen=set()
    previous=-1
    for r in rows:
        fields(r,"id episode status slots")
        key=ident(r["id"])
        require(key not in seen,"duplicate turn")
        seen.add(key)
        episode=number(r["episode"])
        require(episode>=previous,"turn order violation")
        previous=episode
        require(r["status"] in ("approved","proposed"),"invalid memory status")
        slots=names(r["slots"])
        require(len(slots)<=200 and len(slots)==len(set(slots)),"invalid turn slots")
        if r["status"]=="approved" and episode<=doc["confirmed"]:
            approved.append(slots)
    scores=Counter()
    for rank,refs in enumerate(reversed(approved[-limit:])):
        for slot in refs:
            if slot in selected:
                scores[slot]+=max(1,limit-rank)
    return scores
