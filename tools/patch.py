"""python tools/patch.py notes.txt  (or a URL). Needs ANTHROPIC_API_KEY."""
import sys,json,datetime,requests,anthropic
src=sys.argv[1]
notes=requests.get(src,timeout=30).text if src.startswith('http') else open(src,encoding='utf-8').read()
items=json.load(open('data/items.json')); heroes=json.load(open('data/heroes.json'))
obj=lambda p:{"type":"object","properties":p,"required":list(p),"additionalProperties":False}
s={"type":"string"}
schema=obj({"patch_date":s,"changes":{"type":"array","items":obj({"entity":{"type":"string","enum":["item","hero"]},"id":s,
 "kind":{"type":"string","enum":["buff","nerf","rework","added","removed","fix"]},"mode":{"type":"string","enum":["all","street_brawl","event"]},
 "evidence":s,"summary":s,"field":{"type":"string","enum":["cost","counter_tags","threats","none"]},"new_value_json":s,
 "counter_relationship_changed":{"type":"boolean"},"confidence":{"type":"number"}})},"unparsed":{"type":"array","items":s}})
system=open('tools/patch_prompt.txt').read()
m=anthropic.Anthropic().messages.create(model="claude-sonnet-5-6",max_tokens=16000,system=system,
 output_config={"format":{"type":"json_schema","schema":schema}},
 messages=[{"role":"user","content":f"<items>{json.dumps(items)}</items>\n<heroes>{json.dumps(heroes)}</heroes>\n<patch_notes>{notes}</patch_notes>"}])
if m.stop_reason!="end_turn": sys.exit(f"Stopped early ({m.stop_reason}); nothing changed.")
out=json.loads(next(b.text for b in m.content if b.type=="text"))
dbs={"item":items["items"],"hero":heroes["heroes"]}; applied=[]
for c in out["changes"]:
    cur=next((x for x in dbs[c["entity"]] if x["id"]==c["id"]),None)
    old=cur.get(c["field"]) if cur else None
    print(f"\n{'!! COUNTER CHANGE  ' if c['counter_relationship_changed'] else ''}{c['kind']} {c['id']} [{c['mode']}]: {c['summary']}\n  \"{c['evidence']}\"")
    if not cur or c["field"]=="none" or c["mode"]!="all": print("  (for information; not applied)"); continue
    print(f"  {c['field']}: {old} -> {c['new_value_json']}")
    if input("  apply? [y/N] ").lower()=="y":
        cur[c["field"]]=json.loads(c["new_value_json"]); applied.append(c)
for u in out["unparsed"]: print("Unparsed:",u)
if applied and input(f"\nWrite {len(applied)} changes? [y/N] ").lower()=="y":
    meta=json.load(open('data/patch_metadata.json'))
    meta.update(source_url=src,applied_at=datetime.datetime.now().isoformat(),data_version=out["patch_date"])
    meta["history"].append(applied)
    for n,d in [("items",items),("heroes",heroes),("patch_metadata",meta)]: json.dump(d,open(f'data/{n}.json','w'),indent=1)
    print("Saved. Review with git diff, then run: python build.py")
