"""agentpages.py <category> <new tag> <on|off>: the agent's old-40 run again on exactly the pages it opened, with today's checks (on) or without (off)"""
import sys,csv,json,os
sys.path[:0]=[".","validation"]
from pathlib import Path
cat,tag,mode=sys.argv[1:]
import round_a as ra, round_b as rb
if cat=="monitors": ra.PRODUCTS=rb.SHORT_TITLES
from enrichment import fixes
NEW={"other_languages","port_words","none_is_no","size_in_quote","silent_no","other_version","always_one"}
fixes.ON=set(fixes.ALL)-(NEW if mode=="off" else set())
ids=[r["product_id"] for r in csv.DictReader(open(f"data/validation/round_b_agent40_{cat}.csv"))]
rows=ra.products(ids); ra.use_category(cat)
from enrichment import steps,llm,extract,combine,page_checks,matching as mt, page_tier as pt
from enrichment.confidence import add_levels,review_by_level
from enrichment.run import random_review,write_rows
llm.CONTEXT_TOKENS=16384
def no(_): raise extract.LLMError("not saved")
ask=rb.CachedAsk(no,llm.model_id()); info={"run_id":tag,"model":llm.model_id(),"prompt_version":"replay"}
allids=set(ids)|{r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open()) if r["category"]==cat and not r["product_id"].startswith("N")}
mt.use_corpus([x.get("title") or "" for raw in (rb.RAW_A,rb.RAW_LONG) if raw.exists() for l in raw.open() for r in [json.loads(l)] if r["product_id"] in allids for x in r["results"]])
pages=steps.Pages(rb.PAGES,[rb.STATUS_A,rb.STATUS_B],rb.STATUS_B,True)
log=[r for r in csv.DictReader(open("data/validation/round_b_pages.csv")) if r["tag"]=="agent40" and r["result"]=="pass"]
out_path=Path(f"data/validation/round_b_{tag}_{cat}.csv"); assert not out_path.exists()
for row in rows:
    i=row["product_id"]; text=review_by_level(add_levels(extract.process_row(row,ask,info)))
    ic=ra.icecat_id(row); ice=page_checks.load_icecat(ic) if ic else None; read=[]
    for r in log:
        if r["product_id"]!=i: continue
        p=steps.check_page(row,{"url":r["url"],"kind":r["kind"]},pages,None,ice)
        if p["result"]!="pass": print("  now",p["result"],i,r["url"][:80]); continue
        v=steps.read_values(row,p,ask,info); assert v["overall_status"]!="error",(i,r["url"]); read.append((p,v))
    o=combine.combine_pages(text,read)[0] if read else add_levels(pt.flag(text,["page: none passed"]))
    review_by_level(o)
    if o["overall_status"]=="done" and o["needs_review"]=="false" and random_review(i): o["needs_review"]="true"
    write_rows(out_path,[o])
print(cat,tag,len(rows),"products")
