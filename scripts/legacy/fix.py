import sys, copy
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s'%(W,t)
path=sys.argv[1]
tree=etree.parse(path); root=tree.getroot()
AUTH,DATE='Claude','2026-11-26T00:00:00Z'
nid=[9000]
def mark(tag):
    e=etree.Element(q(tag)); nid[0]+=1
    e.set(q('id'),str(nid[0])); e.set(q('author'),AUTH); e.set(q('date'),DATE); return e
def ptext(p): return ''.join(t.text or '' for t in p.iter(q('t')))
def find_p(key):
    ps=[p for p in root.iter(q('p')) if key in ptext(p)]
    assert len(ps)==1,(key,len(ps)); return ps[0]
def mkrun(rpr,text,deleted=False):
    r=etree.Element(q('r'))
    if rpr is not None: r.append(copy.deepcopy(rpr))
    t=etree.SubElement(r,q('delText' if deleted else 't')); t.text=text
    t.set('{http://www.w3.org/XML/1998/namespace}space','preserve'); return r
def plain_rpr(rpr):
    rpr=copy.deepcopy(rpr) if rpr is not None else None
    if rpr is not None:
        for tag in ('color','u','rStyle'):
            for e in rpr.findall(q(tag)): rpr.remove(e)
    return rpr
def replace(key,old,new):
    p=find_p(key)
    ts=[t for t in p.iter(q('t')) if old in (t.text or '')]
    assert len(ts)==1,(key,old,len(ts)); t=ts[0]; r=t.getparent()
    s=t.text; i=s.index(old); assert s.count(old)==1
    cp=0
    while cp<min(len(old),len(new)) and old[cp]==new[cp]: cp+=1
    cs=0
    while cs<min(len(old),len(new))-cp and old[-1-cs]==new[-1-cs]: cs+=1
    pre=s[:i]+old[:cp]; dele=old[cp:len(old)-cs]; ins=new[cp:len(new)-cs]; post=old[len(old)-cs:]+s[i+len(old):]
    rpr=r.find(q('rPr')); kids=list(r); k=kids.index(t)
    before=etree.Element(q('r')); after=etree.Element(q('r'))
    for c in kids[:k]: before.append(copy.deepcopy(c))
    if rpr is not None: after.append(copy.deepcopy(rpr))
    for c in kids[k+1:]: after.append(copy.deepcopy(c))
    new_nodes=[]
    if pre:
        nt=etree.SubElement(before,q('t')); nt.text=pre; nt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    if len(before)>(1 if rpr is not None else 0): new_nodes.append(before)
    if dele: d=mark('del'); d.append(mkrun(rpr,dele,True)); new_nodes.append(d)
    if ins: n=mark('ins'); n.append(mkrun(rpr,ins)); new_nodes.append(n)
    if post:
        nt=etree.Element(q('t')); nt.text=post; nt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        after.insert(1 if rpr is not None else 0,nt)
    if len(after)>(1 if rpr is not None else 0): new_nodes.append(after)
    par=r.getparent(); idx=par.index(r); par.remove(r)
    for j,nn in enumerate(new_nodes): par.insert(idx+j,nn)
def replace_para(key,new):
    p=find_p(key); runs=[r for r in p.iter(q('r'))]
    rpr=plain_rpr(runs[0].find(q('rPr')))
    for r in runs:
        for t in r.findall(q('t')): t.tag=q('delText')
        par=r.getparent(); idx=par.index(r); d=mark('del'); par.remove(r); d.append(r); par.insert(idx,d)
    n=mark('ins'); n.append(mkrun(rpr,new)); p.append(n)

replace('найменувань та додатків','із [N] найменувань','із 50 найменувань')
replace('близько 0,95','близько 0,95)','близько 0,95 [6])')
replace('Digital Omnibus on AI (Регламент','За даними юридичних оглядів, Digital Omnibus','Digital Omnibus')
replace('Artificial Intelligence Act','European Union. 2024. URL','European Union. 2024. L, 2024/1689, 12.7.2024. URL')
replace('Australasian Computing','ACE \u201818','ACE \u201918')
replace('kner-hv33','kner-hv33.','kner-hv33. Also issued as: NBER Working Paper No. 35620. 2026.')
old13=ptext(find_p('mon-i-mintsyfra'))
replace('mon-i-mintsyfra',old13,'Інструктивно-методичні рекомендації щодо запровадження та використання технологій штучного інтелекту в закладах загальної середньої освіти: додаток до листа МОН України від 29.09.2025 № 1/20386-25 / МОН України, Мінцифри України. 2025.')
old16=ptext(find_p('№ [номер]'))
replace('№ [номер]',old16,'Типова освітня програма для 5–9 класів закладів загальної середньої освіти: затв. наказом МОН України від 19.02.2021 № 235 (у редакції наказу МОН від 09.08.2024 № 1120). URL: https://mon.gov.ua/npa/pro-vnesennia-zmin-do-typovoi-osvitnoi-prohramy-dlia-5-9-klasiv-zakladiv-zahalnoi-serednoi-osvity (дата звернення: 26.11.2026).')
replace_para('97810','Про інструктивно-методичні рекомендації щодо викладання навчальних предметів / інтегрованих курсів у закладах загальної середньої освіти у 2026/2027 навчальному році: лист МОН України від 17.08.2026 № 1/17756-26. URL: https://mon.gov.ua/npa/pro-instruktyvno-metodychni-rekomendatsii-shchodo-vykladannia-navchalnykh-predmetiv-intehrovanykh-kursiv-u-zakladakh-zahalnoi-serednoi-osvity-u-20262027-navchalnomu-rotsi (дата звернення: 26.11.2026).')
replace_para('lewissilkin','Regulation (EU) 2026/1744 of the European Parliament and of the Council of 8 July 2026 amending Regulations (EU) 2024/1689, (EU) 2018/1139 and (EU) 2023/1230 (Digital Omnibus on AI). Official Journal of the European Union. 2026. L, 2026/1744, 24.7.2026.')
tree.write(path,xml_declaration=True,encoding='UTF-8',standalone=True)
print('edits applied, last id',nid[0])
