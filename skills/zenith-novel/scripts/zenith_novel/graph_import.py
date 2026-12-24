"""ZENITH Branch: import deliberately limited static narrative source subsets."""
import re
from .scene import require, label
from .script import parse

def convert(text, fmt, title="Imported story"):
    require(fmt in ("twee","yarn","ink","renpy"), "unknown branch format")
    require(isinstance(text,str) and len(text)<=2000000, "invalid script text")
    label(title)
    require(not re.search(r"<\s*(?:script|iframe)|\{\{|\{%|\$\{",text,re.I),
            "dynamic script is not supported")
    # Static sections only. No interpreter, eval, macros, code, or conditionals.
    patterns = {
        "twee": r"^::\s+([^\n]+)$",
        "yarn": r"^title:\s+([^\n]+)$",
        "ink": r"^===\s*([^=\n]+?)\s*===\s*$",
        "renpy": r"^label\s+([A-Za-z_][A-Za-z0-9_]*):\s*$",
    }
    matches = list(re.finditer(patterns[fmt],text,re.M))
    require(0<len(matches)<=5000 and not text[:matches[0].start()].strip(),"expected static sections")
    names = [m.group(1).strip() for m in matches]
    require(len(set(names))==len(names) and all(names),"duplicate or empty section")
    ids = {name:f"n{i+1}" for i,name in enumerate(names)}
    nodes = []
    def dest(name):
        require(name in ids,"unknown branch target")
        return ids[name]
    for i,m in enumerate(matches):
        body = text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)]
        lines, choices, jump, end = [],[],None,False
        bodylines=body.splitlines()
        if fmt=="yarn":
            nonempty=[x.strip() for x in bodylines if x.strip()]
            require(len(nonempty)>=2 and nonempty[0]=="---" and nonempty[-1]=="===",
                    "Yarn subset requires --- and === delimiters")
            bodylines=nonempty[1:-1]
        for raw in bodylines:
            s=raw.strip()
            if not s: continue
            require(not end and jump is None,"content after terminal")
            if fmt=="twee":
                link=re.fullmatch(r"\[\[([^\[\]]+)\]\]",s)
                if link:
                    v=link.group(1)
                    if "->" in v: caption,target=v.split("->",1)
                    elif "<-" in v: target,caption=v.split("<-",1)
                    else: caption=target=v
                    choices.append(dict(text=label(caption.strip()),next=dest(target.strip())))
                    continue
            if fmt=="yarn":
                j=re.fullmatch(r"<<jump\s+([^>]+)>>",s)
                if j:
                    jump=dest(j.group(1).strip());continue
                if s=="<<stop>>":
                    end=True;continue
            if fmt=="ink":
                c=re.fullmatch(r"\*\s*\[([^\]]+)\]\s*->\s*(\S+)",s)
                if c:
                    choices.append(dict(text=label(c.group(1)),next=dest(c.group(2))));continue
                j=re.fullmatch(r"->\s*(\S+)",s)
                if j:
                    if j.group(1)=="END":end=True
                    else:jump=dest(j.group(1))
                    continue
            if fmt=="renpy":
                j=re.fullmatch(r"jump\s+(\w+)",s)
                if j:jump=dest(j.group(1));continue
                if s=="return":end=True;continue
                literal=re.fullmatch(r'(?:(\w+)\s+)?("(?:[^"\\]|\\.)*")',s)
                require(literal is not None,"unsupported Ren'Py statement")
                # Only decode JSON string data, not Python code or interpolation.
                import json
                spoken=json.loads(literal.group(2))
                require("[" not in spoken and "{" not in spoken,"unsupported interpolation")
                row={"text":label(spoken)}
                if literal.group(1):row["who"]=literal.group(1)
                lines.append(row);continue
            require(not choices,"text after a choice is unsupported")
            require(not re.search(r"\[\[|<<|>>|^[-*+~=>]|[{}]|^\s*->",s),
                    "unsupported dynamic or multiline branch syntax")
            if fmt=="yarn":
                dialogue=re.fullmatch(r"([A-Za-z0-9_.-]+):\s*(.+)",s)
                if dialogue:
                    lines.append(dict(who=dialogue.group(1),text=dialogue.group(2)));continue
            lines.append(dict(text=s))
        require(not (choices and (jump or end)),"ambiguous terminal")
        node=dict(id=ids[names[i]],lines=lines)
        if choices:node["choices"]=choices
        elif jump:node["next"]=jump
        else:
            require(end or fmt=="twee","explicit ending required")
            node["end"]="end"
        nodes.append(node)
    out=dict(schema=1,title=title,start=ids[names[0]],nodes=nodes)
    parse(out)
    return out
