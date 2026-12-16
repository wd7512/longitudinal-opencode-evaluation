"""Old-post table: DeepSeek V4.1 Flash 1017 (waves, OpenCode 2.4.3) vs 1214 (deepseek-1214-oc-2.4.3) vs Muse Ember (ember-2.4.3), median (mean) per trial, paired McNemar and per-task changes. Run from the repo root: uv run python analysis/deepseek-1214-oc-2.4.3/scripts/table.py"""
import json,glob,re,statistics as st,sys,tomllib,math
tasks=set(tomllib.load(open("inputs/studies/deepseek-1214-oc-2.4.3/study.toml","rb"))["tasks"]["include"])
def load(pattern,arm):
    out={}
    for f in glob.glob(pattern,recursive=True):
        m=re.search(r"block-(\d+)-\d+-",f); rep=int(m.group(1)) if m else None
        for l in open(f):
            r=json.loads(l)
            if r.get("type")!="trial" or r["arm"]!=arm or r["task"] not in tasks: continue
            if not (r["is_final"] and r["valid"]): continue
            out[(rep,r["task"])]=r
    return out
S=sys.argv[1] if len(sys.argv)>1 else "evidence/deepseek-1214-oc-2.4.3"
sets={
 "1017": load("evidence/wave-*/**/trials.jsonl","oc-2.4.3"),
 "1214": load(S+"/**/trials.jsonl","oc-2.4.3"),
 "ember": load("evidence/ember-2.4.3/**/trials.jsonl","oc-2.4.3"),
}
for k,v in sets.items(): print(k,len(v),sum(r["is_pass"] for r in v.values()))
def row(name,f,fmt):
    cells=[]
    for k in ("1017","1214","ember"):
        xs=[f(r) for r in sets[k].values()]
        cells.append(f"{fmt(st.median(xs))} ({fmt(st.mean(xs))})")
    print(f"| {name} | "+" | ".join(cells)+" |")
k_=lambda x: f"{x/1e6:.2f}M" if x>=1e6 else f"{x/1e3:.1f}k" if x<1e5 else f"{x/1e3:.0f}k"
print("| Metric | 1017 | 1214 | Ember |")
print("| Pass | "+" | ".join(f"{sum(r['is_pass'] for r in v.values())}/{len(v)}" for v in sets.values())+" |")
row("Requests",lambda r:r["requests"],lambda x:f"{x:.1f}")
row("Total input",lambda r:r["prompt_tokens"],k_)
row("Cached input",lambda r:r["cached_read_tokens"],k_)
row("Uncached input",lambda r:r["prompt_tokens"]-r["cached_read_tokens"],k_)
row("Output",lambda r:r["completion_tokens"],k_)
row("Wall min",lambda r:r["agent_wall_s"]/60,lambda x:f"{x:.2f}")
row("Cost",lambda r:r["cost_usd_estimate"],lambda x:f"${x:.4f}")
for k in sets: print(k,"total cost",round(sum(r["cost_usd_estimate"] for r in sets[k].values()),2))
# paired 1214 vs 1017
a,b=sets["1214"],sets["1017"]; common=set(a)&set(b)
w=sum(a[c]["is_pass"] and not b[c]["is_pass"] for c in common); l=sum(b[c]["is_pass"] and not a[c]["is_pass"] for c in common)
n=w+l; p=min(1,2*sum(math.comb(n,i) for i in range(0,min(w,l)+1))/2**n) if n else 1
print("paired n",len(common),"1214 wins",w,"losses",l,"p",round(p,3))
# per task
from collections import defaultdict
for t in sorted(tasks):
    pa=[a[c]["is_pass"] for c in a if c[1]==t]; pb=[b[c]["is_pass"] for c in b if c[1]==t]
    if sum(pa)!=sum(pb) or len(pa)!=len(pb): print(f"  {t}: 1017 {sum(pb)}/{len(pb)} -> 1214 {sum(pa)}/{len(pa)}")
