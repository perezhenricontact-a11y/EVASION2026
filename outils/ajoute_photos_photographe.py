#!/usr/bin/env python3
"""Album du photographe : range des photos dans img/photographe (2000 px, métadonnées et position GPS retirées),
fabrique les vignettes et met à jour liste.json. Une photo déjà présente n'est pas ajoutée deux fois.
Usage, depuis la racine du site : python3 outils/ajoute_photos_photographe.py <dossier de photos>
Puis changer VERSION (index.html) et version.txt, et publier le site et sa copie Claude."""
import datetime, hashlib, json, os, sys
from PIL import Image, ImageOps
R = 'img/photographe'; L = R + '/liste.json'
d = json.load(open(L, encoding='utf-8')); deja = {x['f'] for x in d['photos']}; n = 0
os.makedirs(R + '/mini', exist_ok=True)
for rac, _, fs in os.walk(sys.argv[1]):
    for f in sorted(fs):
        if not f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff')):
            continue
        c = os.path.join(rac, f); nom = hashlib.sha256(open(c, 'rb').read()).hexdigest()[:12] + '.jpg'
        if nom in deja:
            continue
        im = Image.open(c); ex = im.getexif(); q = ex.get_ifd(0x8769).get(36867) or ex.get(306)
        try:
            q = datetime.datetime.strptime(str(q)[:19], '%Y:%m:%d %H:%M:%S').isoformat()
        except ValueError:
            q = ''
        im = ImageOps.exif_transpose(im).convert('RGB')
        g = im.copy(); g.thumbnail((2000, 2000), Image.LANCZOS); g.save(R + '/' + nom, quality=86)
        m = im.copy(); m.thumbnail((640, 640), Image.LANCZOS); m.save(R + '/mini/' + nom, quality=80)
        d['photos'].append({'f': nom, 'date': q, 'l': m.width, 'h': m.height}); deja.add(nom); n += 1
d['photos'].sort(key=lambda x: x['date'] or '9')
if n:
    d['maj'] = datetime.date.today().isoformat()
json.dump(d, open(L, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'photo(s) ajoutée(s),', len(d['photos']), 'au total')
