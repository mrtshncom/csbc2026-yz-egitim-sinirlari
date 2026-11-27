"""DOI listesindeki her kaydı Crossref'ten indirir. python -I getir.py <doi_listesi.txt> <klasor>"""
import sys, os, json, time, urllib.request, urllib.parse, re, html
L, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); os.makedirs(OUT + '_ozet', exist_ok=True)
for doi in [l.split('#')[0].strip() for l in open(L) if l.split('#')[0].strip()]:
    fn = os.path.join(OUT, doi.replace('/', '_') + '.json')
    if not os.path.exists(fn):
        for k in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/' + urllib.parse.quote(doi), headers={'User-Agent': 'literatur-taramasi/1.0'}), timeout=60)
                open(fn, 'wb').write(r.read()); break
            except Exception as e:
                if '404' in str(e): print('YOK', doi); break
                time.sleep(4 * (k + 1))
        time.sleep(1.2)
    if not os.path.exists(fn): continue
    m = json.load(open(fn))['message']
    ab = html.unescape(re.sub(r'<[^>]+>', ' ', m.get('abstract', ''))); ab = re.sub(r'\s+', ' ', ab).strip()
    open(os.path.join(OUT + '_ozet', doi.replace('/', '_') + '.txt'), 'w').write(ab)
    au = '; '.join(f"{a.get('family', a.get('name', '?'))}, {a.get('given', '')}" for a in m.get('author', []))
    yr = (m.get('published-print') or m.get('published-online') or m.get('issued'))['date-parts'][0][0]
    upd = [u.get('type') for u in m.get('update-to', [])] + (['RELATION:' + ','.join(m.get('relation', {}).keys())] if m.get('relation') else [])
    print(f"{doi} | {yr} | {au[:80]} | {(m.get('title') or [''])[0][:70]} | {(m.get('container-title') or [''])[0][:35]} | {m.get('volume')}({m.get('issue')}) {m.get('page') or m.get('article-number')} | ozet:{len(ab)} | {upd}")
