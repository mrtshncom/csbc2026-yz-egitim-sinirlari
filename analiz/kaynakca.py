"""Kaynakça: Crossref ve DataCite kayıtlarından YBD (APA 6) biçiminde girdiler üretir."""
import json, os, re

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CR = os.path.join(KOK, 'literatur', 'crossref')
DC = os.path.join(KOK, 'veri', 'kaynak_dogrulama')

# metin içi atıf anahtarı -> DOI
REFS = [
    ('Akbaş ve Altunışık, 2025', '10.35408/comuybd.1462900'), ('Alekseeva vd., 2026', '10.1002/smj.70099'),
    ('Al-Marzouki vd., 2005', '10.1136/bmj.331.7511.267'), ('Almeida ve Aterido, 2015', '10.1186/s40175-015-0029-3'),
    ('Babina vd., 2024', '10.1016/j.jfineco.2023.103745'), ('Bartel ve Sicherman, 1998', '10.1086/209904'),
    ('Benlian ve Pinski, 2026', '10.1016/j.bushor.2025.10.001'), ('Benlian vd., 2026', '10.1016/j.bushor.2026.09.002'),
    ('Bloom ve Van Reenen, 2007', '10.1162/qjec.2007.122.4.1351'), ('Bonney vd., 2024', '10.3386/w32319'),
    ('Bresnahan vd., 2002', '10.1162/003355302753399526'), ('Brey ve van der Marel, 2024', '10.1016/j.econlet.2024.111949'),
    ('Brynjolfsson ve Hitt, 2000', '10.1257/jep.14.4.23'), ('Brynjolfsson vd., 2021', '10.1257/mac.20180386'),
    ('Brynjolfsson vd., 2025', '10.1093/qje/qjae044'), ('Cohen ve Levinthal, 1990', '10.2307/2393553'),
    ('Cross ve Manski, 2002', '10.1111/1468-0262.00279'), ('Çeliker ve Gürsoy, 2025', '10.22139/jobs.1594699'),
    ('Hambrick ve Mason, 1984', '10.2307/258434'), ('Harris vd., 2020', '10.1038/s41586-020-2649-2'),
    ('Horowitz ve Manski, 1995', '10.2307/2951627'), ('Humlum ve Vestergaard, 2025', '10.1073/pnas.2414972121'),
    ('Hunter, 2007', '10.1109/mcse.2007.55'), ('Imbens ve Manski, 2004', '10.1111/j.1468-0262.2004.00555.x'),
    ('Li ve Liu, 2026', '10.3138/cpp.2025-065'), ('McElheran vd., 2024', '10.1111/jems.12576'),
    ('McKinney, 2010', '10.25080/majora-92bf1922-00a'), ('Mikalef ve Gupta, 2021', '10.1016/j.im.2021.103434'),
    ('Milgrom ve Roberts, 1995', '10.1016/0165-4101(94)00382-f'), ('Mosimann vd., 1995', '10.1080/08989629508573866'),
    ('Muehlemann, 2025', '10.1016/j.jebo.2025.107206'), ('Noy ve Zhang, 2023', '10.1126/science.adh2586'),
    ('OECD, 2023', '10.1787/ea0a0fe1-en'), ('Sağbaş ve Kılınç, 2024', '10.30561/sinopusd.1561011'),
    ('Soulami vd., 2024', '10.3389/frai.2024.1473872'), ('Statistics Canada, 2026a', '10.25318/3310116701-eng'),
    ('Statistics Canada, 2026b', '10.25318/3310116801-eng'), ('Štetka vd., 2026', '10.21511/ppm.24(3).2026.37'),
    ('Tamer, 2010', '10.1146/annurev.economics.050708.143401'), ('Teece, 2007', '10.1002/smj.640'),
    ('Tipurić vd., 2026', '10.3389/frai.2026.1872783'), ('Turan, 2026', '10.35408/comuybd.1955612'),
    ('Virtanen vd., 2020', '10.1038/s41592-019-0686-2'), ('Yavuz, 2026', '10.35408/comuybd.1643025'),
    ('Yıldız, 2025', '10.35408/comuybd.1569970'), ('Zhong vd., 2026', '10.1108/imr-06-2025-0278'),
    ('Acemoglu ve Restrepo, 2019', '10.1257/jep.33.2.3'), ('Akbaş, 2024', '10.59304/ijhe.1477203'),
    ('Alderete, 2026', '10.1177/02666669261418654'), ('Atatanır, 2026', '10.32002/ombudsmanakademik.2005389'),
    ('Autor, 2015', '10.1257/jep.29.3.3'), ('Castles, 2010', '10.1080/1369183X.2010.489381'),
    ('Çevik, 2026', '10.32002/ombudsmanakademik.2007330'), ('Eloundou vd., 2024', '10.1126/science.adj0998'),
    ('Frey ve Osborne, 2017', '10.1016/j.techfore.2016.08.019'), ('van Deursen ve van Dijk, 2014', '10.1177/1461444813487959'),
    ('Vial, 2019', '10.1016/j.jsis.2019.01.003'),
]
# Crossref kaydında yalnız başlangıç sayfası bulunan makalelerin bilinen sayfa aralıkları
SAYFA = {'10.2307/258434': '193-206', '10.2307/2393553': '128-152', '10.2307/2951627': '281-302', '10.21511/ppm.24(3).2026.37': '589-610'}
HAM = {'10.2307/258434': '10.5465_amr.1984.4277628'}

KUCUK_EN = {'a', 'an', 'the', 'and', 'or', 'of', 'in', 'on', 'for', 'to', 'by', 'with', 'from', 'at', 'as', 'vs', 'via', 'into', 'over'}
KUCUK_TR = {'ve', 'ile', 'veya', 'de', 'da'}


def tr_lower(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def tr_cap(w):
    if not w: return w
    f = w[0]
    f = 'İ' if f == 'i' else ('I' if f == 'ı' else f.upper())
    return f + w[1:]


def baslik(t, turkce):
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip().rstrip('.')
    if turkce and t.upper() == t:
        t = tr_lower(t)
    out = []
    kucuk = KUCUK_TR if turkce else KUCUK_EN
    for i, w in enumerate(t.split(' ')):
        onceki = out[-1] if out else ''
        if i and tr_lower(w) in kucuk and not onceki.endswith((':', '?')):
            out.append(tr_lower(w) if turkce else w.lower())
        elif re.search(r'[A-ZÇĞİÖŞÜ]', w[1:]) or w.isupper():
            out.append(w)
        else:
            parca = w.split('-')
            out.append('-'.join((tr_cap(x) if turkce else x[:1].upper() + x[1:]) if (j == 0 or x.lower() not in KUCUK_EN) else x for j, x in enumerate(parca)))
    s = ' '.join(out)
    for a, b in [('Ai ', 'AI '), ('Ai:', 'AI:'), ('Kobi', 'KOBİ'), ("Kobi'", "KOBİ'"), ('Toe ', 'TOE '), ('Oecd', 'OECD'), ('Numpy', 'NumPy'), ('Scipy', 'SciPy'), ('Chatgpt', 'ChatGPT'), ('Tmt', 'TMT'), ('(sustainable)', '(Sustainable)')]:
        s = s.replace(a, b)
    return s


def ini(g):
    parts = [p for p in re.split(r'[\s.]+', (g or '').strip()) if p]
    out = []
    for p in parts:
        if 2 <= len(p) <= 3 and p.isupper(): out.extend(c + '.' for c in p); continue
        out.append('-'.join(x[0].upper() + '.' for x in p.split('-') if x))
    return ' '.join(out)


def ad(a):
    f = a.get('family') or a.get('name')
    return f'{f}, {ini(a.get("given"))}' if a.get('given') else f


def yazarlar(au):
    n = [ad(a) for a in au]
    if not n: return 'OECD'
    if len(n) > 7: n = n[:6] + ['...', n[-1]]
    if len(n) == 1: return n[0]
    if n[-2] == '...': return ', '.join(n[:-2]) + ', ... ' + n[-1]
    return ', '.join(n[:-1]) + ' ve ' + n[-1]


def girdi(anahtar, doi):
    """(sıralama anahtarı, [(metin, biçim)]) döndürür. biçim: '', 'i' italik, 'doi' bağlantı."""
    yil = re.search(r'\d{4}[a-z]?', anahtar).group(0)
    if doi.startswith('10.25318'):
        d = json.load(open(os.path.join(DC, 'datacite_' + doi.replace('/', '_') + '.json'), encoding='utf-8'))['data']['attributes']
        tablo = '33-10-' + doi.split('/')[1][4:8] + '-01'
        t = baslik(d['titles'][0]['title'], False)
        return 'Statistics Canada ' + yil, [(f'Statistics Canada ({yil}). ', ''), (t, 'i'), (f' (Tablo {tablo}) [Veri seti]. Ottawa: {d["publisher"]}. ', ''), ('https://doi.org/' + doi, 'doi')]
    f = os.path.join(CR, HAM.get(doi, doi.replace('/', '_')) + '.json')
    if not os.path.exists(f): f = os.path.join(CR, doi.replace('/', '_').replace('mcse', 'MCSE').replace('majora', 'Majora') + '.json')
    m = json.load(open(f, encoding='utf-8'))['message']
    assert m['DOI'].lower() == doi.lower(), (m['DOI'], doi)
    au = m.get('author', [])
    turkce = bool(re.search(r'[ğışİçöüÇĞŞÖÜ]', m['title'][0])) or doi.startswith('10.35408')
    t = baslik(m['title'][0], turkce)
    cont = (m.get('container-title') or [''])[-1].replace('&amp;', '&')
    runs = [(f'{yazarlar(au)} ({yil}). ', '')]
    if m['type'] == 'report':
        seri = cont or 'NBER Working Paper No. ' + doi.split('/w')[1]
        yer = 'Paris: OECD Publishing' if doi.startswith('10.1787') else 'Cambridge, MA: National Bureau of Economic Research'
        runs += [(t, 'i'), (f'. {seri}. {yer}. ', '')]
    elif m['type'] == 'proceedings-article':
        runs += [(t + '. ', ''), (cont, 'i'), (f', {m.get("page", "").replace("–", "-")}. ', '')]
    else:
        runs += [(t + ('' if t.endswith('?') else '.') + ' ', ''), (cont, 'i')]
        vol, iss = m.get('volume'), m.get('issue')
        pg = SAYFA.get(doi) or m.get('page') or m.get('article-number')
        tail = ''
        if vol: tail += f', {vol}' + (f'({iss})' if iss else '')
        elif iss: tail += ', ' + baslik(iss, True).replace('(yapay', '(Yapay')
        if pg and pg != m.get('DOI', '').split('/')[-1]: tail += f', {pg.replace("–", "-")}'
        runs.append((tail + '. ', ''))
        if not vol and not iss and not (pg and pg != m.get('DOI', '').split('/')[-1]):
            runs.append(('Çevrim içi önyayın. ', ''))
    runs.append(('https://doi.org/' + doi, 'doi'))
    return yazarlar(au) + ' ' + yil, runs


TRORD = 'aâbcçdefgğhıiîjklmnoöpqrsştuüûvwxyz'


def sirala(s):
    s = tr_lower(s).replace('š', 's').replace('é', 'e')
    return [TRORD.index(c) if c in TRORD else (-1 if c == ' ' else 100 + ord(c)) for c in s]


def liste():
    L = [girdi(k, d) + (k, d) for k, d in REFS]
    L.sort(key=lambda x: sirala(x[0]))
    return L


if __name__ == '__main__':
    for sk, runs, k, d in liste():
        print(''.join(r for r, _ in runs))
