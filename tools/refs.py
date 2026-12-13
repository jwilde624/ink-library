# Record each page's first uploaded image after mcp__Notion__notion-fetch has been called on it in this session.
# usage: python3 -I refs.py <transcript.jsonl> <ids.txt> <manifest.json> <new.tsv>
#  ids.txt: one 32-hex page id per line (new inks, plus any ink whose photo Julia changed).
#  Sets manifest[id] to the first notion-file-block:// image ref on the page ("NONE" if the page has no image)
#  and writes "<id>\t<ref>" lines to new.tsv for the images to fetch. Fails if a page was not fetched.
import sys,json,re
tr,idsf,man_f,tsv=sys.argv[1:5]
ids=[l.strip() for l in open(idsf) if l.strip()]; txt={}
def walk(o):
    if isinstance(o,str):
        if '"metadata":{"type":"page"}' in o:
            try: d=json.loads(o)
            except Exception: return
            m=re.search(r'[0-9a-f]{32}',d.get('url',''))
            if m: txt[m.group(0)]=d['text']
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for l in open(tr):
    try: walk(json.loads(l))
    except Exception: pass
man=json.load(open(man_f)); out=[]
for i in ids:
    assert i in txt,('page not fetched',i)
    m=re.search(r'<image source="(notion-file-block://[^"]+)"',txt[i])
    man[i]=m.group(1).replace('&amp;','&') if m else 'NONE'
    if m: out.append(f'{i}\t{man[i]}')
    else: print('no image:',i)
json.dump(man,open(man_f,'w'),separators=(',',':'))
open(tsv,'w').write('\n'.join(out)+('\n' if out else '')); print(len(out),'images to fetch')
