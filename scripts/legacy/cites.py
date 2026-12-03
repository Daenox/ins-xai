import re,sys
lines=open(sys.argv[1],encoding='utf-8').read().split('\n')
body=lines[42:227]  # paragraphs 43..227
first={};uses={}
order=[]
for i,l in enumerate(body,43):
    for grp in re.findall(r'\[([0-9][0-9;,\s–-]*)\]',l):
        for n in re.split(r'[;,]\s*',grp):
            n=n.strip()
            if not n: continue
            if re.match(r'^\d+[–-]\d+$',n):
                a,b=map(int,re.split('[–-]',n)); ns=range(a,b+1)
            else: ns=[int(n)]
            for k in ns:
                uses.setdefault(k,[]).append(i)
                if k not in first: first[k]=i; order.append(k)
print("cited:",len(uses),"max:",max(uses))
print("never cited:",[k for k in range(1,51) if k not in uses])
print("out of order first mentions:",[ (order[j],first[order[j]]) for j in range(len(order)) if order[j]!=j+1][:10])
print("use counts:",{k:len(v) for k,v in sorted(uses.items())})
