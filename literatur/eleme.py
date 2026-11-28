"""Crossref sorgu sonuçlarını kural tabanlı olarak eler. python -I eleme.py <sorgu_klasoru> <doi_listesi> <cikti_csv>"""
import sys, os, json, re, csv
SQ, DL, OUT = sys.argv[1:4]
recs = {}
for fn in sorted(os.listdir(SQ)):
    if not fn.endswith('.json'): continue
    for it in json.load(open(os.path.join(SQ, fn)))['message']['items']:
        d = it['DOI'].lower()
        r = recs.setdefault(d, {'doi': d, 'sorgular': set(), 'baslik': (it.get('title') or [''])[0], 'ozet': bool(it.get('abstract')),
                                'yil': (it.get('issued', {}).get('date-parts') or [[None]])[0][0], 'dergi': (it.get('container-title') or [''])[0]})
        r['sorgular'].add(fn[:-5])
ham = sum(len(json.load(open(os.path.join(SQ, f)))['message']['items']) for f in os.listdir(SQ) if f.endswith('.json'))
YZ = re.compile(r'artificial intelligence|\bai\b|generative|yapay zek|machine learning|information technology|\bit\b', re.I)
KONU = re.compile(r'train|skill|literacy|manag|executive|human.capital|workforce|employ|work|labou?r|eğitim|insan kaynak|çalışan|firm|enterprise|sme|business|organi[sz]ation|işletme|adoption|benimse', re.I)
DIS = re.compile(r'teacher|student|classroom|school|nurs|surg|clinic|medical|patient|language learning|öğretmen|öğrenci|okul|hasta|ders', re.I)
SOS = re.compile(r'social|societ|toplumsal|sosyal|inequalit|eşitsizlik|divide|uçurum|transformation|dönüşüm|refah|welfare', re.I)  # ikinci tur (S15-S18)
YON = re.compile(r'partial identification|bound|fr[eé]chet|ecological|official statistic|survey', re.I)
out = []
for r in recs.values():
    t = r['baslik']
    k1 = bool(YZ.search(t) and KONU.search(t)) or bool(YON.search(t))          # birinci tur kuralı (S01-S14)
    s1 = k1 or bool(YZ.search(t) and SOS.search(t))                             # ikinci tur kuralı (S15-S18)
    k2 = k1 and not DIS.search(t); s2 = s1 and not DIS.search(t)
    out.append({**r, 'sorgular': ';'.join(sorted(r['sorgular'])), 'baslik_konu': k1, 'baslik_dislama_yok': k2,
                'ozet_var': r['ozet'], 'aday': k2 and r['ozet'], 'baslik_konu2': s1, 'baslik_dislama_yok2': s2, 'aday2': s2 and r['ozet']})
dahil = {l.split('#')[0].strip().lower() for l in open(DL) if l.strip()}
for r in out: r['dahil'] = r['doi'] in dahil
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
for tur, qs in (('tur1', lambda q: q < 'S15'), ('tur2', lambda q: q >= 'S15')):
    rr = [r for r in out if any(qs(q) for q in r['sorgular'].split(';'))]
    sfx = '' if tur == 'tur1' else '2'
    print(tur, 'tekil', len(rr), 'baslik', sum(r['baslik_dislama_yok' + sfx] for r in rr), 'ozetli', sum(r['aday' + sfx] for r in rr),
          'dahil', sum(r['dahil'] and (r['baslik_dislama_yok' + sfx] or tur == 'tur1') for r in rr))
print('ham kayit', ham, 'tekil', len(out), 'baslik_konu', sum(r['baslik_konu'] for r in out), 'dislama sonrasi', sum(r['baslik_dislama_yok'] for r in out),
      'ozetli aday', sum(r['aday'] for r in out), 'aramadan dahil', sum(r['dahil'] for r in out))
print([r['doi'] for r in out if r['dahil']])
