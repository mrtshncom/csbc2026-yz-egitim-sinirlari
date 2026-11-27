import sys, os, json, time, urllib.request, urllib.parse
D = sys.argv[1]
for fn in sorted(os.listdir(D)):
    p = os.path.join(D, fn)
    if os.path.getsize(p) > 50: continue
    doi = fn[:-4].replace('_', '/', 1)
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request('https://api.openalex.org/works/doi:' + urllib.parse.quote(doi), headers={'User-Agent': 'literatur-taramasi/1.0'}), timeout=60))
        inv = j.get('abstract_inverted_index') or {}
        pos = sorted((i, w) for w, l in inv.items() for i in l)
        ab = ' '.join(w for _, w in pos)
        if ab: open(p, 'w').write('[OpenAlex özeti] ' + ab)
        print(doi, len(ab))
    except Exception as e: print(doi, 'HATA', e)
    time.sleep(0.5)
