# Copy a tool result that came back inline (not saved to a file) out of this session's transcript.
# usage: python3 -I fromtranscript.py <transcript.jsonl> <needle> <out file> [prefix, default {"results"]
#  Writes the newest tool-result string that starts with <prefix> and contains <needle> (e.g. '"Name":"Zucchini"').
#  The transcript is the newest .jsonl under ~/.claude/projects/.
import sys,json
tr,needle,out=sys.argv[1:4]; prefix=sys.argv[4] if len(sys.argv)>4 else '{"results"'; found=None
def walk(o):
    global found
    if isinstance(o,str):
        if needle in o and o.lstrip().startswith(prefix): found=o
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for l in open(tr):
    try: walk(json.loads(l))
    except Exception: pass
assert found,'not found'; json.loads(found); open(out,'w').write(found); print('ok',len(found))
