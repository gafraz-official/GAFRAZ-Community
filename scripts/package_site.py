"""Build only the static public site, not repository metadata or application binaries."""
from pathlib import Path
import shutil,hashlib,json
root=Path(__file__).resolve().parents[1]
dest=root/'dist'
if dest.exists():shutil.rmtree(dest)
dest.mkdir()
for name in ('index.html','404.html','robots.txt','sitemap.xml','_headers'):
    shutil.copy2(root/name,dest/name)
for name in ('assets','guides','docs','directory','tools','privacy','affiliate-disclosure'):
    shutil.copytree(root/name,dest/name,ignore=shutil.ignore_patterns('.gitkeep'))
files={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
print(json.dumps({'count':len(files),'bytes':sum(p.stat().st_size for p in dest.rglob('*') if p.is_file()),'sha256':files},indent=2))
