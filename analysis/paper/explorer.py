"""Build the offline chart from the saved rankings, then check all 90 totals."""
from pathlib import Path
import csv,collections,json,sys
r=Path(__file__).resolve().parents[2]
p=r/'analysis/paper'
gold=collections.defaultdict(set);labels={};dirs={};words={}
for d in ('ara-eng','eng-ara'):
 b=r/'bench/retrieval'/d
 for t in csv.DictReader((b/'qrels.tsv').open(encoding='utf-8'),delimiter='\t'):
  if int(t['score'])>0:gold[t['query-id']].add(t['corpus-id'])
 for dest,fn in ((labels,'corpus'),(words,'queries')):
  for s in (b/(fn+'.jsonl')).read_text(encoding='utf-8').splitlines():
   j=json.loads(s)
   assert j['_id'] not in dest
   dest[j['_id']]=j['text']
   if fn=='queries':dirs[j['_id']]=d
rank={a.stem:json.loads(a.read_text(encoding='utf-8')) for a in sorted((r/'results/top10').glob('*.json'))}
lex=rank.pop('lexical')
cap={(a['model'],int(a['slots'])):a for a in csv.DictReader((p/'capacity.csv').open())}
data={}
for name,runs in rank.items():
 cuts=data[name]=[]
 for k in range(2,11):
  allrows=[]
  for filt in ('both','ara-eng','eng-ara'):
   n=before=after=0; flips=[[],[]]
   for q,d in dirs.items():
    if filt!='both' and filt!=d:continue
    old=runs[d][q][:k];alt=lex[d][q][0];new=old if alt in old else old[:-1]+[alt]
    hit=bool(gold[q].intersection(old));now=bool(gold[q].intersection(new))
    n+=1;before+=hit;after+=now
    if hit!=now:flips[int(hit)].append([q,words[q],labels[old[-1]],labels[new[-1]]])
   def examples(rows):
    if filt!='both':return rows[:6]
    x=[i for i in rows if dirs[i[0]]=='ara-eng'];y=[i for i in rows if dirs[i[0]]=='eng-ara']
    return [z for i in range(6) for z in x[i:i+1]+y[i:i+1]][:6]
   score=[n,before,after,*map(len,flips)]
   assert before+score[3]-score[4]==after
   allrows.append(score+list(map(examples,flips)))
  assert [a+b for a,b in zip(allrows[1][:5],allrows[2][:5])]==allrows[0][:5]
  assert [int(cap[name,k][f]) for f in ['queries','original','mixed','gain','loss']]==allrows[0][:5]
  cuts.append(allrows)
print('checked',len(cap)*3,'comparisons')
s=(p/'explorer.tpl').read_text(encoding='utf-8').replace('__MARK__',(p/'mark.svg').read_text(encoding='utf-8')).replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
target=p/'taza-place-search.html'
if '--check' in sys.argv:
 assert target.read_bytes()==s.encode('utf-8')
else:
 target.write_bytes(s.encode('utf-8'))
