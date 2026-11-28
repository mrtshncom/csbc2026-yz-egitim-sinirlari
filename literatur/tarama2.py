"""İkinci tur Crossref sorguları (sosyal dönüşüm çerçevesi, 28 Kasım 2026). Sonuçlar ilk turun klasörüne S15-S18 olarak eklenir.
Çalıştırma: python -I tarama2.py <sorgu_klasoru>"""
import sys, os, json, time, urllib.request, urllib.parse, csv
OUT = sys.argv[1]
Q = [
 ('S15', 'yapay zeka toplumsal dönüşüm', '2018'),
 ('S16', 'yapay zekâ sosyal dönüşüm', '2018'),
 ('S17', 'artificial intelligence social transformation work inequality', '2018'),
 ('S18', 'artificial intelligence digital divide firms workers inequality', '2018'),
]
rows = []
for sid, q, y in Q:
    fn = os.path.join(OUT, sid + '.json')
    if not os.path.exists(fn):
        url = 'https://api.crossref.org/works?' + urllib.parse.urlencode({
            'query.bibliographic': q, 'filter': f'from-pub-date:{y},type:journal-article', 'rows': 40,
            'select': 'DOI,title,author,issued,container-title,is-referenced-by-count,abstract,type'})
        for k in range(4):
            try:
                j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'literatur-taramasi/1.0'}), timeout=60)); break
            except Exception as e:
                time.sleep(3 * (k + 1)); j = None
        if j is None: print('HATA', sid); continue
        json.dump(j, open(fn, 'w'), ensure_ascii=False); time.sleep(1)
    j = json.load(open(fn)); tot = j['message']['total-results']
    for r, it in enumerate(j['message']['items']):
        rows.append([sid, q, tot, r + 1, it['DOI'], (it.get('title') or [''])[0][:200],
                     (it.get('issued', {}).get('date-parts') or [[None]])[0][0], (it.get('container-title') or [''])[0][:80],
                     it.get('is-referenced-by-count'), 'evet' if it.get('abstract') else 'hayır'])
    print(sid, tot)
yol = os.path.join(OUT, 'sorgu_sonuclari.csv')
eski = [r for r in csv.reader(open(yol, encoding='utf-8'))]
eski = [r for r in eski if r[0] not in {q[0] for q in Q}]
with open(yol, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerows(eski); w.writerows(rows)
