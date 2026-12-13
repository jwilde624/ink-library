# Collect images fetched with mcp__Notion__notion-get-file-content in this session into <raw>/<id>.img.
# usage: python3 -I blobs.py <transcript.jsonl> <new.tsv> <raw_dir> <manifest.json>
#  Call get-file-content once per ref in new.tsv first (the tool saves each image and reports "source: <path>").
#  Images it could not return (over 5 MB, or not called) are listed and REMOVED from the manifest, so the next run retries them.
import sys,json,re,os,shutil
tr,tsv,raw,man_f=sys.argv[1:5]; os.makedirs(raw,exist_ok=True)
ref2id={l.split('\t')[1].strip():l.split('\t')[0] for l in open(tsv) if '\t' in l}
uses={}; res={}
for l in open(tr):
    try: m=json.loads(l)
    except Exception: continue
    c=(m.get('message') or {}).get('content')
    if not isinstance(c,list): continue
    for b in c:
        if not isinstance(b,dict): continue
        if b.get('type')=='tool_use' and b.get('name','').endswith('get-file-content'): uses[b['id']]=b['input'].get('file')
        if b.get('type')=='tool_result':
            mm=re.search(r'source: (/[^,\]"\\]+?\.(?:png|jpg|jpeg|gif|webp))',json.dumps(b.get('content')))
            if mm: res[b['tool_use_id']]=mm.group(1)
got=set()
for u,f in uses.items():
    if u in res and f in ref2id and os.path.exists(res[u]):
        shutil.copy(res[u],os.path.join(raw,ref2id[f]+'.img')); got.add(ref2id[f])
miss=[i for i in ref2id.values() if i not in got]
man=json.load(open(man_f))
for i in miss: man.pop(i,None)
json.dump(man,open(man_f,'w'),separators=(',',':'))
print(len(got),'images collected; not fetched (left out of manifest to retry next run):',miss)
