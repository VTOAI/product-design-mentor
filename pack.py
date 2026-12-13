"""Build a portable prompt and a versioned distribution without local state."""
from pathlib import Path
import re, zipfile
root=Path(__file__).resolve().parent
source=root/'product-design-mentor'
core=source/'SKILL.md'
refs=sorted((source/'references').glob('*.md'))
body=core.read_text().split('---',2)[2]
links=re.findall(r'\]\((references/[^)]+)\)',body)
if {source/x for x in links}!=set(refs):
    raise SystemExit('Check referenced files')
body=re.sub(r'\[([^]]+)\]\(references/([^)]+)\)',r'\1（附录 \2）',body)
body=body.replace('资源路径相对于本 SKILL.md。','本文件已内嵌全部参考材料，仅按需使用。')
for f in refs:
    body+='\n\n---\n\n## 附录 '+f.name+'\n\n'+f.read_text()
items=[core,*refs,source/'agents/openai.yaml',root/'sync.py',root/'legacy.json',root/'GUIDE.md',root/'pack.py']
payload={f.relative_to(root).as_posix():f.read_bytes() for f in items}
payload['portable.md']=body.strip().encode()+b'\n'
if any(re.search(rb'/(Users|home)/',data) for data in payload.values()):
    raise SystemExit('Check for private paths')
(root/'portable.md').write_bytes(payload['portable.md'])
dest=root.parent/'product-design-mentor-v0.2.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in payload.items():
        z.writestr('mentor-v0.2/'+name,data)
print(dest)
