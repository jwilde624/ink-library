# Turn Notion view-query results into rows.jsonl (one row per line, key "id" = 32-hex page id).
# usage: python3 -I rows.py <out rows.jsonl> <result file> [<result file> ...]
#  Each result file holds one view-query response {"results":[...],"has_more":...} (a saved tool-result file,
#  or one written by fromtranscript.py for a page that came back inline). Fails on duplicate ids.
import sys,json,re
out=open(sys.argv[1],'w'); ids=set()
for f in sys.argv[2:]:
    t=open(f).read(); d=json.loads(t[t.index('{'):])
    for r in d['results']:
        pid=re.findall(r'[0-9a-f]{32}',r['url'].replace('-',''))[-1]
        assert pid not in ids,('duplicate id',pid); ids.add(pid)
        row={'id':pid}; row.update({k:v for k,v in r.items() if k!='id'}); out.write(json.dumps(row)+'\n')
print(len(ids),'rows')
