"""Crossref arama sorgularını çalıştırır ve sonuçları saklar.
Çalıştırma: python -I tarama.py <cikti_klasoru>"""
import sys, os, json, time, urllib.request, urllib.parse, csv
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
Q = [
 ('S01', 'artificial intelligence adoption workplace training employees', '2018'),
 ('S02', 'artificial intelligence adoption firm training upskilling', '2018'),
 ('S03', 'artificial intelligence managers executives training literacy', '2018'),
 ('S04', 'AI literacy organizations managers employees', '2018'),
 ('S05', 'artificial intelligence adoption firm size small and medium enterprises', '2018'),
 ('S06', 'artificial intelligence adoption complementary investments human capital firms', '2018'),
 ('S07', 'artificial intelligence managerial skills demand', '2018'),
 ('S08', 'partial identification bounds survey proportions multiple response', '1990'),
 ('S09', 'Frechet bounds joint distribution marginal aggregate data', '1990'),
 ('S10', 'business survey artificial intelligence use official statistics', '2018'),
 ('S11', 'training firm size small firms employer provided training', '2000'),
 ('S12', 'yapay zeka işletme eğitim çalışan', '2018'),
 ('S13', 'yapay zekâ dijital dönüşüm işletmeler insan kaynakları', '2018'),
 ('S14', 'generative artificial intelligence workers productivity firms', '2022'),
]
rows = []
for sid, q, y in Q:
    url = 'https://api.crossref.org/works?' + urllib.parse.urlencode({
        'query.bibliographic': q, 'filter': f'from-pub-date:{y},type:journal-article', 'rows': 40,
        'select': 'DOI,title,author,issued,container-title,is-referenced-by-count,abstract,type'})
    for k in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'literatur-taramasi/1.0'}), timeout=60)); break
        except Exception as e:
            time.sleep(3 * (k + 1)); j = None
    if j is None: print('HATA', sid); continue
    json.dump(j, open(os.path.join(OUT, sid + '.json'), 'w'), ensure_ascii=False)
    tot = j['message']['total-results']
    for r, it in enumerate(j['message']['items']):
        rows.append([sid, q, tot, r + 1, it['DOI'], (it.get('title') or [''])[0][:200],
                     (it.get('issued', {}).get('date-parts') or [[None]])[0][0], (it.get('container-title') or [''])[0][:80],
                     it.get('is-referenced-by-count'), 'evet' if it.get('abstract') else 'hayır'])
    print(sid, tot); time.sleep(1)
with open(os.path.join(OUT, 'sorgu_sonuclari.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['sorgu', 'ifade', 'toplam_kayit', 'sira', 'doi', 'baslik', 'yil', 'dergi', 'atif', 'ozet'])
    w.writerows(rows)
