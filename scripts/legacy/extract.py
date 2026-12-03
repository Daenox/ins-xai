import sys, zipfile, re
from xml.etree import ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z=zipfile.ZipFile(sys.argv[1])
print("parts:", [n for n in z.namelist() if n.startswith('word/') and n.endswith('.xml')], file=sys.stderr)
root=ET.fromstring(z.read('word/document.xml'))
out=[]
for p in root.iter(W+'p'):
    st=p.find(f'{W}pPr/{W}pStyle')
    style=st.get(W+'val') if st is not None else ''
    num=p.find(f'{W}pPr/{W}numPr')
    t=''.join(x.text or '' for x in p.iter() if x.tag in (W+'t',W+'tab') and (x.text or x.tag==W+'tab') )
    if t.strip(): out.append(f"[{style}{'|num' if num is not None else ''}] {t}")
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(out))
