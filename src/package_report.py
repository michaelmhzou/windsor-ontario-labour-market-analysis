"""Validate the Power BI bindings, then package only portable project files."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from powerbi import MODEL, sources, ROOT

root = ROOT/'powerbi'
def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def require(condition, msg):
    if not condition:
        raise ValueError(msg)

report = root/read(root/'Labour.pbip')['artifacts'][0]['report']['path']
target = report/read(report/'definition.pbir')['datasetReference']['byPath']['path']
require(target.resolve()==MODEL.parent.resolve(),'Semantic model path')
tables=read(MODEL)['model']['tables']
inputs=sources()
fields=set()
for t in tables:
    name=t['name']
    require(t['partitions'][0]['source']['expression']==inputs.pop(name),name)
    for kind,key in [('Column','columns'),('Measure','measures')]:
        for f in t.get(key,[]):
            fields.add((name,kind,f['name']))
require(not inputs,'Missing table')
pages=report/'definition/pages'
order=read(pages/'pages.json')['pageOrder']
require(len(order)==2,'Two pages expected')
for page in order:
    folder=pages/page
    meta=read(folder/'page.json')
    visuals=list((folder/'visuals').glob('*/visual.json'))
    require(len(visuals)==14,'Visual count')
    names={p.parent.name for p in visuals}
    for rule in meta['visualInteractions']:
        require(rule['source'] in names and rule['target'] in names,'Interaction')
    for p in visuals:
        v=read(p)
        require(v['name']==p.parent.name,str(p))
        pos=v['position']
        for start,extent in [('x','width'),('y','height')]:
            require(0<=pos[start] and pos[start]+pos[extent]<=meta[extent],str(p))
        for role in v['visual'].get('query',{}).get('queryState',{}).values():
            for proj in role['projections']:
                kind,field=next(iter(proj['field'].items()))
                table=field['Expression']['SourceRef']['Entity']
                require((table,kind,field['Property']) in fields,proj['queryRef'])
    print(meta['displayName'],len(visuals),'visuals checked')
with ZipFile(root/'Labour.zip','w') as z:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or '.pbi' in p.parts or p.suffix not in {'.pbip','.pbir','.pbism','.bim','.json','.md'}:
            continue
        rel=p.relative_to(root)
        if rel.parts[0] not in ('Labour.Report','Labour.SemanticModel','Labour.pbip','README.md'):
            continue
        if p.name in ('localSettings.json','editorSettings.json'):continue
        z.writestr(ZipInfo('Labour/'+rel.as_posix()),p.read_bytes().replace(b'\r\n',b'\n'),compress_type=ZIP_DEFLATED)
with ZipFile(root/'Labour.zip') as z:
    require(z.testzip() is None,'Archive integrity')
    print(len(z.namelist()),'project files packaged')