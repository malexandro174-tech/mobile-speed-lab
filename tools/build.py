"""Generate both pages from one template. Run in the project root."""
from pathlib import Path
from PIL import Image
import re
root=Path(__file__).resolve().parents[1]
def prep(name,alt,fast):
    file=root/f'assets/{name}.jpg'
    main=name=='bridge'
    with Image.open(file) as im:
        w,h=im.size
        attrs=f'alt="{alt}"'
        if not fast:
            return f'<img src="../assets/{name}.jpg" {attrs}>'
        widths=(480,800,1280,1920) if main else (480,800)
        src=[]
        for x in widths:
            path=f'assets/{name}-{x}.webp'
            im.resize((x,round(h*x/w)),Image.Resampling.LANCZOS).save(root/path,quality=86,method=6)
            src.append(f'../{path} {x}w')
        sizes='(max-width: 800px) 100vw, (max-width: 1520px) 57vw, 832px' if main else '(max-width: 660px) 92vw, (max-width: 1520px) 30vw, 458px'
        priority='fetchpriority="high"' if main else 'loading="lazy" decoding="async"'
        return f'<picture><source type="image/webp" srcset="{", ".join(src)}" sizes="{sizes}"><img width="{w}" height="{h}" src="../assets/{name}.jpg" {attrs} {priority}></picture>'
for variant in ['before','after']:
    fast=variant=='after'
    html=(root/'tools/catalog.html').read_text()
    html=re.sub(r'@@(\w+)\|([^@]+)@@',lambda m:prep(m[1],m[2],fast),html)
    html=html.replace('@@defer@@','defer' if fast else '')
    html=html.replace('@@font@@','<link rel="preload" href="../assets/Oswald_700Bold.ttf" as="font" type="font/ttf" crossorigin>' if fast else '')
    (root/variant/'index.html').write_text(html)
