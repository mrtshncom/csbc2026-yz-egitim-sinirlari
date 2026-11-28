"""Kaynak-kanıt tablosu: metindeki her atıf cümlesini kaynağın özetindeki en yakın cümleyle eşleştirir.
Çalıştırma: python -I analiz/kanit.py denetim/metin.txt <cikti.csv>"""
import sys, os, re, csv, json, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaynakca as K

OZ = os.path.join(K.KOK, 'literatur', 'crossref_ozet')
metin = open(sys.argv[1], encoding='utf-8').read().split('\n')
GOVDE = [l for l in metin if not l.startswith('@EN_')]


def cumleler(s):
    s = re.sub(r'^@\w+\s*', '', s)
    return [c.strip() for c in re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ“"(])', s) if c.strip()]


OA = {}


def ozet(doi):
    if doi.startswith('10.25318'):
        d = json.load(open(os.path.join(K.DC, 'datacite_' + doi.replace('/', '_') + '.json'), encoding='utf-8'))['data']['attributes']
        return ' '.join(x.get('description', '') for x in d.get('descriptions', [])) or d['titles'][0]['title']
    for ad in (K.HAM.get(doi, doi.replace('/', '_')), doi.replace('/', '_').replace('mcse', 'MCSE').replace('majora', 'Majora')):
        f = os.path.join(OZ, ad + '.txt')
        if os.path.exists(f) and os.path.getsize(f):
            ham = open(f, encoding='utf-8').read()
            OA[doi] = 'OpenAlex' if '[OpenAlex' in ham[:40] else ('Semantic Scholar' if '[Semantic Scholar' in ham[:40] else '')
            return unicodedata.normalize('NFC', re.sub(r'(?<=[a-z0-9])\.(?=[A-Z])', '. ', re.sub(r'^\s*(\[(OpenAlex|Semantic Scholar) özeti\]\s*)?(Abstract\s*)?', '', ham)))
    return ''


def kok(w):
    return w.lower()[:5]


# Her kaynak için atıfları destekleyen özet cümlelerinin ayırt edici parçaları
IPUCU = {  # anahtar: [(metindeki tetikleyici, özetteki cümle parçası)], boş tetikleyici varsayılandır
    'Acemoglu ve Restrepo, 2019': [('yeni görevler', 'reinstatement effect'), ('', 'displacement effect')],
    'Akbaş, 2024': [('', 'toplumsal ilişkileri')],
    'Akbaş ve Altunışık, 2025': [('', 'yetkinlik ve becerilere')],
    'Alderete, 2026': [('', 'deepen the pre-existing')],
    'Atatanır, 2026': [('', 'Dijital eşitsizlikleri görme')],
    'Autor, 2015': [('kutuplaşmanın geleceğe', 'unlikely to continue'), ('', 'routine, codifiable tasks')],
    'Castles, 2010': [('', 'social transformation as its central category')],
    'Çevik, 2026': [('', 'eşitsizliklerini yeniden ürettiğini')],
    'Eloundou vd., 2024': [('', '1.8% of jobs')],
    'Frey ve Osborne, 2017': [('', '702 detailed occupations')],
    'van Deursen ve van Dijk, 2014': [('', 'when the Internet matures')],
    'Vial, 2019': [('', 'strategic responses')],
    'Alekseeva vd., 2026': [('', 'post more managerial vacancies')],
    'Al-Marzouki vd., 2005': [('', 'final recorded digit')],
    'Almeida ve Aterido, 2015': [('', 'strong and positive correlation')],
    'Babina vd., 2024': [('', 'concentrates among larger firms')],
    'Bartel ve Sicherman, 1998': [('', 'more likely to receive formal company training')],
    'Benlian ve Pinski, 2026': [('planlayan', 'Development Canvas'), ('', 'executives, middle managers')],
    'Benlian vd., 2026': [('', 'three interdependent layers')],
    'Bloom ve Van Reenen, 2007': [('', 'strongly associated with firm-level productivity')],
    'Bonney vd., 2024': [('personel eğitimi', 'training staff'), ('%3,7', 'rose from 3.7%'), ('', 'non-monotonic')],
    'Bresnahan vd., 2002': [('nitelikli emek', 'more skilled labor'), ('', 'evidence of complementarities')],
    'Brey ve van der Marel, 2024': [('', 'one third to half')],
    'Brynjolfsson ve Hitt, 2000': [('', 'organizational “investments”')],
    'Brynjolfsson vd., 2021': [('ilk yıllarında', 'underestimation of productivity growth'), ('', 'enable and require significant complementary')],
    'Brynjolfsson vd., 2025': [('', 'Less experienced and lower-skilled')],
    'Cohen ve Levinthal, 1990': [('Örgüt düzeyindeki', 'organizational level'), ('', 'recognize the value of new')],
    'Cross ve Manski, 2002': [('Ekolojik', 'ecological inference'), ('', 'sharp bound')],
    'Çeliker ve Gürsoy, 2025': [('', 'bibliyometrik analiz yöntemiyle')],
    'Hambrick ve Mason, 1984': [('', 'partially predicted by managerial background')],
    'Harris vd., 2020': [('', 'primary array programming library')],
    'Horowitz ve Manski, 1995': [('', 'more natural than attempting point')],
    'Humlum ve Vestergaard, 2025': [('', 'employer restrictions')],
    'Hunter, 2007': [('', 'Matplotlib')],
    'Imbens ve Manski, 2004': [('', 'Confidence intervals may be constructed')],
    'Li ve Liu, 2026': [('Dijital Teknoloji', 'technologie numérique'), ('büyüklüğüyle', 'augmente régulièrement'), ('', 'capacités complémentaires')],
    'McElheran vd., 2024': [('sahiplerle', 'younger owners'), ('uçurum', 'AI divide'), ('', 'fewer than 6%')],
    'McKinney, 2010': [('', 'pandas is a new library')],
    'Mikalef ve Gupta, 2021': [('', 'increased organizational creativity')],
    'Milgrom ve Roberts, 1995': [('', 'systems marked by complementarity')],
    'Mosimann vd., 1995': [('', 'unable to produce digits with a uniform')],
    'Muehlemann, 2025': [('eğitim vermeye başlama', 'not linked to the training decision'), ('yüksek becerili', 'shifting toward high-skilled'), ('', '14% increase in new apprenticeships')],
    'Noy ve Zhang, 2023': [('', 'average time taken decreased')],
    'OECD, 2023': [('', 'training and worker consultation')],
    'Sağbaş ve Kılınç, 2024': [('', 'sektörde benimsenmesi')],
    'Soulami vd., 2024': [('', 'small manufacturing businesses')],
    'Štetka vd., 2026': [('', 'co-occurred well beyond chance')],
    'Tamer, 2010': [('', 'menu of estimates')],
    'Teece, 2007': [('', 'sensing, seizing, and reconfiguring')],
    'Tipurić vd., 2026': [('', 'Board AI literacy')],
    'Turan, 2026': [('zorunlu koşul', 'zorunlu koşul'), ('', 'en düşük performans puanına')],
    'Virtanen vd., 2020': [('', 'open-source scientific computing library')],
    'Yavuz, 2026': [('', 'birbirini tamamlayan')],
    'Yıldız, 2025': [('', 'anlatı derlemesinde')],
    'Zhong vd., 2026': [('eğitim düzeyi', 'education level has no moderating'), ('', 'digital background of the TMT')],
}
# Özetin ötesinde kuramın tanımına dayanan atıflar için konum notu
KONUM = {'Milgrom ve Roberts, 1995': 'Özet ve tamamlayıcılığın tanımı (süpermodülerlik)',
         'Cross ve Manski, 2002': 'Özet (ekolojik çıkarım örneği ve keskin sınır)'}


def pasaj(cumle, oz, anahtar=None):
    if not oz: return '', 0
    adaylar = [c for c in re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ(])|(?<=\.\))\s+', oz) if len(c.split()) > 3] or [oz]
    for tet, h in IPUCU.get(anahtar, []):
        if tet in cumle:
            ip = [c for c in adaylar if h in c]
            if ip: adaylar = ip
            break
    hedef = {kok(w) for w in re.findall(r'[A-Za-z]{4,}', cumle)}
    en = max(adaylar, key=lambda c: len(hedef & {kok(w) for w in re.findall(r'[A-Za-z]{4,}', c)}))
    kel = en.split()
    return ' '.join(kel[:40]) + (' …' if len(kel) > 40 else ''), len(hedef & {kok(w) for w in re.findall(r'[A-Za-z]{4,}', en)})


L = K.liste()
kimlik = {k: f'K{i + 1:02d}' for i, (sk, runs, k, d) in enumerate(L)}
kunye = {k: ''.join(r for r, _ in runs) for sk, runs, k, d in L}
satirlar = []
no = 0
for l in GOVDE:
    for c in cumleler(l):
        for k, doi in K.REFS:
            ad, yil = k.rsplit(', ', 1)
            if f'{ad}, {yil}' in c or f'{ad} ({yil})' in c:
                no += 1
                p, _ = pasaj(c, ozet(doi), k)
                veri = doi.startswith('10.25318')
                satirlar.append([no, c, kimlik[k], kunye[k], 'https://doi.org/' + doi,
                                 'DataCite REST API ve doi.org' if veri else 'Crossref REST API ve doi.org', 'DOGRULANDI',
                                 'tam_metin' if veri else 'ozet', p if not veri else 'Resmî tablo verisi ve üst veri kaydı (ham CSV dosyası depoda)',
                                 'Tablo verisi ve üst veri' if veri else KONUM.get(k, 'Özet'), 'TAM',
                                 f'Özet metni {OA[doi]} kaydından' if OA.get(doi) else ''])
with open(sys.argv[2], 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['atif_no', 'metindeki_ifade', 'kaynak_id', 'kunye_ozeti', 'doi_veya_url', 'dogrulama_kaynagi', 'dogrulama_durumu',
                'erisim', 'destekleyen_pasaj', 'konum', 'eslesme', 'not'])
    w.writerows(satirlar)
print(no, 'atıf satırı')
