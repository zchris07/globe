# Adds the river photos to PHOTO_CREDITS.md. Run from the repo root.
import json,urllib.parse
s=open('PHOTO_CREDITS.md').read()
for f in sorted({v[3] for v in json.load(open('riverinfo.json')).values() if len(v)>3}):
  l='- [%s](https://commons.wikimedia.org/wiki/File:%s)\n'%(f.replace('[','\\[').replace(']','\\]'),urllib.parse.quote(f.replace(' ','_')))
  if l not in s:s+=l
open('PHOTO_CREDITS.md','w').write(s)
