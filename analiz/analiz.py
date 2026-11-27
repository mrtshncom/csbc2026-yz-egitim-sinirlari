"""Güvenilirlik ve sentetiklik testleri, kısmi tanımlama sınırları, hipotez sınamaları,
Monte Carlo simülasyonu ve sağlamlık analizleri.
Çalıştırma: python -I analiz.py <cikti_klasoru>   (önce veri_hazirla.py çalıştırılır)"""
import sys, os, json, itertools
import numpy as np
import pandas as pd
from scipy import stats, optimize

OUT = sys.argv[1]
TOHUM = 20261127
u = pd.read_csv(os.path.join(OUT, 'uzun.csv'))
R = {}

# ---------------------------------------------------------------- yardımcılar
HARF = {'A': (0.0, 2.5), 'B': (2.5, 5.0), 'C': (5.0, 7.5), 'D': (7.5, 10.0), 'E': (10.0, 15.0)}
NOT = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6}
BOY = ['1 to 4 employees', '5 to 19 employees', '20 to 99 employees', '100 or more employees']
BOY_TR = {'1 to 4 employees': '1-4', '5 to 19 employees': '5-19', '20 to 99 employees': '20-99',
          '100 or more employees': '100+', 'Business or organization size of employment, all employment sizes': 'Kanada geneli'}
TOPLAM_BOY = 'Business or organization size of employment, all employment sizes'

def hucre(geo, grup, kod):
    r = u[(u.geo == geo) & (u.grup == grup) & (u.kod == kod)]
    if len(r) != 1: return None, None
    r = r.iloc[0]
    return (None if pd.isna(r.deger) else float(r.deger)), r.kalite

def se_tavan(q):
    return HARF[q][1] if q in HARF else np.nan

def sinirlar(E, M, N):
    L = max(0.0, E + M + N - 100.0)
    H = min(E, M)
    L0 = max(0.0, E + M - 100.0)
    return L, H, L0

def im_kritik(genislik, se_max, alfa=0.05):
    """Imbens ve Manski (2004) kritik değeri: Φ(c + Δ/σ) − Φ(−c) = 1 − α."""
    if se_max <= 0: return stats.norm.ppf(1 - alfa / 2)
    f = lambda c: stats.norm.cdf(c + genislik / se_max) - stats.norm.cdf(-c) - (1 - alfa)
    return optimize.brentq(f, 0.0, 5.0)

def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for k, i in enumerate(o):
        run = max(run, (m - k) * p[i]); adj[i] = min(1.0, run)
    return adj.tolist()

# ================================================================ 1. VERİ GÜVENİLİRLİĞİ VE SENTETİKLİK TESTLERİ
G = {}
t168 = u[u.kod.isin(['E', 'M', 'H', 'C', 'N'])]; t167 = u[~u.kod.isin(['E', 'M', 'H', 'C', 'N'])]
G['hucre_168'] = int(len(t168)); G['hucre_167'] = int(len(t167))
G['koordinat_tekil_168'] = bool(t168.COORDINATE.is_unique); G['koordinat_tekil_167'] = bool(t167.COORDINATE.is_unique)
G['vektor_tekil'] = bool(u.VECTOR.is_unique)
G['yayimli_168'] = int(t168.deger.notna().sum()); G['yayimli_167'] = int(t167.deger.notna().sum())
G['aralik_disi'] = int(((u.deger < 0) | (u.deger > 100)).sum())
G['kalite_dagilimi_168'] = t168.kalite.value_counts().to_dict(); G['kalite_dagilimi_167'] = t167.kalite.value_counts().to_dict()
# (T4) Evet + Hayır = 100
w67 = t167.pivot_table(index=['geo', 'grup'], columns='kod', values='deger', aggfunc='first')
yn = (w67['U'] + w67['NO']).dropna()
G['evet_hayir_n'] = int(len(yn)); G['evet_hayir_sapma_max'] = float((yn - 100).abs().max())
# (T5) mantıksal tutarlılık: her seçenek ≤ 100 − N (yuvarlama payı 0,15)
w68 = t168.pivot_table(index=['geo', 'grup'], columns='kod', values='deger', aggfunc='first')
ihl = 0; den = 0
for _, r in w68.iterrows():
    if pd.isna(r.get('N')): continue
    for k in ['E', 'M', 'H', 'C']:
        if pd.notna(r.get(k)):
            den += 1; ihl += int(r[k] > 100 - r['N'] + 0.15)
G['tutarlilik_sinama'] = den; G['tutarlilik_ihlal'] = ihl
# (T6) toplulaştırma tutarlılığı: ağırlık kestirimi ve tablo dışı öngörü
def simpleks_agirlik(toplam, alt):  # alt: madde × grup
    k = alt.shape[1]
    f = lambda w: np.sum((alt @ w - toplam) ** 2)
    cons = ({'type': 'eq', 'fun': lambda w: w.sum() - 1},)
    r = optimize.minimize(f, np.ones(k) / k, bounds=[(0, 1)] * k, constraints=cons, method='SLSQP')
    return r.x, np.sqrt(r.fun / len(toplam))
geo = 'Canada'
k168 = ['E', 'M', 'H', 'C', 'N']
tip = sorted(k for k in t167.kod.unique() if k.startswith('T_'))
A168 = np.array([[hucre(geo, b, k)[0] for b in BOY] for k in k168]); T168 = np.array([hucre(geo, TOPLAM_BOY, k)[0] for k in k168])
rows = [[hucre(geo, b, k)[0] for b in BOY] for k in tip]; tt = [hucre(geo, TOPLAM_BOY, k)[0] for k in tip]
ok = [i for i, r in enumerate(rows) if None not in r and tt[i] is not None]
A167 = np.array([rows[i] for i in ok]); T167 = np.array([tt[i] for i in ok])
w_a168, rm168 = simpleks_agirlik(T168, A168)
w_a167, rm167 = simpleks_agirlik(T167, A167)
Ub = np.array([hucre(geo, b, 'U')[0] for b in BOY]); Utop = hucre(geo, TOPLAM_BOY, 'U')[0]
wb = w_a167 / Ub; wb = wb / wb.sum()           # işyeri sayısı ağırlığı (YZ kullanıcısı ağırlığından geri çözüm)
U_ongoru = float(wb @ Ub)
# yerleşim ve yaş bölümlemeleri için aynı denetim
def bolum_denetim(toplam_grup, alt_gruplar, kodlar):
    A = np.array([[hucre(geo, g, k)[0] for g in alt_gruplar] for k in kodlar], float)
    T = np.array([hucre(geo, toplam_grup, k)[0] for k in kodlar], float)
    m = ~np.isnan(A).any(axis=1) & ~np.isnan(T)
    w, rm = simpleks_agirlik(T[m], A[m]); icerde = bool(np.all((T[m] >= A[m].min(axis=1) - 0.05) & (T[m] <= A[m].max(axis=1) + 0.05)))
    return w.tolist(), float(rm), icerde, int(m.sum())
YAS = ['Age of business or organization, 2 years or less', 'Age of business or organization, 3 to 10 years old',
       'Age of business or organization, 11 to 20 years old', 'Age of business or organization, more than 20 years old']
YER = ['Urban', 'Rural']
G['toplulastirma'] = {
    'buyukluk_168': {'agirlik': w_a168.tolist(), 'rmse': float(rm168)},
    'buyukluk_167_tur': {'agirlik': w_a167.tolist(), 'rmse': float(rm167), 'madde': int(len(ok))},
    'agirlik_farki_max': float(np.abs(w_a168 - w_a167).max()),
    'isyeri_agirligi': wb.tolist(), 'U_ongoru': U_ongoru, 'U_yayimli': Utop,
    'yas_168': bolum_denetim('Age of business or organization, all ages', YAS, k168),
    'yerlesim_168': bolum_denetim('Geography, all geography', YER, k168),
}
# (T7) son basamak (onda bir) tekdüzelik testi
# Tekrarlanan "tüm ..." toplam satırları ve "Hayır" maddesi (100 − Evet) dışlanır, çünkü bunlar bağımsız tahmin değildir.
TOPLAMLAR = [g for g in u.grup.unique() if (', all ' in g or g.startswith('North American')) and g != TOPLAM_BOY]
bag = u[~u.grup.isin(TOPLAMLAR) & (u.kod != 'NO')]
def son_basamak(seri):
    v = seri.dropna(); v = v[(v >= 1) & (v <= 99)]
    f = np.bincount(np.round(v * 10).astype(int) % 10, minlength=10)
    c = stats.chisquare(f)
    return {'n': int(f.sum()), 'frekans': f.tolist(), 'ki_kare': float(c.statistic), 'p': float(c.pvalue),
            'cramer_v': float(np.sqrt(c.statistic / (f.sum() * 9)))}
G['son_basamak'] = son_basamak(bag.deger)
G['son_basamak_tum'] = son_basamak(u.deger)
G['son_basamak_168'] = son_basamak(bag[bag.kod.isin(['E', 'M', 'H', 'C', 'N'])].deger)
# (T8) kalite harfi ile √(p(1−p)) ilişkisi (aynı alan içinde), Spearman
q = u[u.kalite.isin(list('ABCDE')) & u.deger.between(0.5, 99.5)].copy()
q['bilgi'] = np.sqrt(q.deger / 100 * (1 - q.deger / 100)); q['not'] = q.kalite.map(NOT)
rho = stats.spearmanr(q.bilgi, q['not'])
# alan sabit: alan içi sıralama korelasyonunun ortalaması
ic = []
for _, g in q.groupby(['geo', 'grup']):
    if len(g) >= 5 and g['not'].nunique() > 1:
        ic.append(stats.spearmanr(g.bilgi, g['not']).statistic)
G['kalite_bilgi'] = {'n': int(len(q)), 'rho': float(rho.statistic), 'p': float(rho.pvalue),
                     'alan_ici_rho_ort': float(np.nanmean(ic)), 'alan_sayisi': len(ic), 'alan_ici_pozitif_pay': float(np.mean(np.array(ic) > 0))}
# (T9) bastırma örüntüsü: bölgeler (Yukon, KBT, Nunavut) ve Kanada geneli
terr = ['Yukon', 'Northwest Territories', 'Nunavut']
G['bastirma'] = {'kanada_F_orani': float((u[u.geo == 'Canada'].kalite == 'F').mean()),
                 'bolge_F_orani': float((u[u.geo.isin(terr)].kalite == 'F').mean()),
                 'il_F_orani': float((u[~u.geo.isin(terr + ['Canada'])].kalite == 'F').mean())}
R['guvenilirlik'] = G

# ================================================================ 2. ANA ANALİZ (Kanada geneli ve dört büyüklük sınıfı)
ana = []
for b in [TOPLAM_BOY] + BOY:
    d = {}
    for k in ['E', 'M', 'N', 'U', 'H', 'C']:
        d[k], d['q' + k] = hucre(geo, b, k)
    L, H, L0 = sinirlar(d['E'], d['M'], d['N'])
    sE, sM, sN, sU = (se_tavan(d['q' + k]) for k in 'EMNU')
    D = d['E'] - d['M']
    z_kor = D / (sE + sM); z_bag = D / np.hypot(sE, sM)
    seL = sE + sM + sN; seH = max(sE, sM)
    c = im_kritik(H - L, max(seL, seH))
    d.update(grup=BOY_TR[b], L=L, H=H, L0=L0, gen=H - L, D=D, z_kor=z_kor, z_bag=z_bag,
             p_kor=float(stats.norm.sf(z_kor)), p_bag=float(stats.norm.sf(z_bag)),
             seL=seL, seH=seH, im_c=c, im_alt=max(0.0, L - c * seL), im_ust=min(100.0, H + c * seH),
             PL=d['U'] * L / 100, PH=d['U'] * H / 100, PL0=d['U'] * L0 / 100,
             birlesim_alt=max(d['E'], d['M']), birlesim_ust=min(d['E'] + d['M'], 100 - d['N']),
             yalniz_calisan_alt=d['E'] - H, yalniz_calisan_ust=d['E'] - L,
             yalniz_yonetici_alt=d['M'] - H, yalniz_yonetici_ust=d['M'] - L)
    ana.append(d)
R['ana'] = ana
sinif = ana[1:]
R['H1_holm_kor'] = holm([s['p_kor'] for s in sinif]); R['H1_holm_bag'] = holm([s['p_bag'] for s in sinif])
# H2: sınıf çiftlerinde tanımlanmış sıralama ve IM aralıklarıyla sıralama
cift = []
for i, j in itertools.combinations(range(4), 2):
    a, b = sinif[i], sinif[j]
    cift.append({'kucuk': a['grup'], 'buyuk': b['grup'], 'tanimli': b['L'] > a['H'], 'mesafe': b['L'] - a['H'],
                 'im_sirali': b['im_alt'] > a['im_ust'], 'im_mesafe': b['im_alt'] - a['im_ust'],
                 'frechet_tanimli': b['L0'] > a['H'], 'frechet_mesafe': b['L0'] - a['H'],
                 'nufus_tanimli': b['PL'] > a['PH'], 'nufus_mesafe': b['PL'] - a['PH']})
R['H2_ciftler'] = cift
# Gerilemesiz (monoton) artış: ardışık sınıflarda alt sınırların sıralaması
R['H2_alt_sinir_monoton'] = bool(all(sinif[k + 1]['L'] >= sinif[k]['L'] for k in range(3)))
# H3: oran karşılaştırması (100+ / 1-4)
s, l = sinif[0], sinif[3]
R['H3'] = {'U_oran': l['U'] / s['U'], 'ortak_oran_min': l['PL'] / s['PH'], 'ortak_oran_max': (l['PH'] / s['PL']) if s['PL'] > 0 else None,
           'kullanici_icinde_oran_min': l['L'] / s['H'], 'destek': bool(l['PL'] / s['PH'] > l['U'] / s['U'])}
for a in sinif:  # 5-19 ve 20-99 için de oran
    a['U_oran_1_4'] = a['U'] / s['U']; a['ortak_oran_min_1_4'] = a['PL'] / s['PH'] if s['PH'] else None

# Stres testi: büyükler için E, M, N harf tavanı kadar aşağı, küçükler için M yukarı (1 ve 1,96 katı)
stres = []
for kat in (1.0, 1.96):
    lg, sm = dict(l), dict(s)
    for k in 'EMN': lg[k] = l[k] - kat * se_tavan(l['q' + k])
    sm['M'] = s['M'] + kat * se_tavan(s['qM'])
    Lb = sinirlar(lg['E'], lg['M'], lg['N'])[0]; Hs = sinirlar(sm['E'], sm['M'], sm['N'])[1]
    stres.append({'kat': kat, 'buyuk_L': Lb, 'kucuk_H': Hs, 'mesafe': Lb - Hs})
R['stres'] = stres

# ================================================================ 3. MONTE CARLO SİMÜLASYONU
rng = np.random.default_rng(TOHUM)
NSIM = 200_000
def ciz(d, rho_em, rho_n, n=NSIM):
    se = np.array([rng.uniform(*HARF[d['q' + k]], n) for k in 'EMNU']).T  # her çekimde harf aralığından SE
    C = np.array([[1, rho_em, rho_n, 0], [rho_em, 1, rho_n, 0], [rho_n, rho_n, 1, 0], [0, 0, 0, 1]])
    z = rng.multivariate_normal(np.zeros(4), C, n)
    x = np.clip(np.array([d[k] for k in 'EMNU']) + z * se, 0, 100)
    E, M, N, U = x.T
    L = np.maximum(0, E + M + N - 100); H = np.minimum(E, M)
    return E, M, N, U, L, H
senaryo = [('bagimsiz', 0.0, 0.0), ('pozitif_EM', 0.6, -0.6), ('ters_EM', -0.6, 0.0), ('pozitif_N', 0.6, 0.6)]
mc = []
for ad, re_, rn in senaryo:
    sims = {a['grup']: ciz(a, re_, rn) for a in sinif}
    rec = {'senaryo': ad, 'rho_EM': re_, 'rho_N': rn}
    for g, (E, M, N, U, L, H) in sims.items():
        rec['P_E_buyuk_M_' + g] = float(np.mean(E > M))
    Lb = sims['100+'][4]; Hs = sims['1-4'][5]
    rec['P_sira_100_1_4'] = float(np.mean(Lb > Hs))
    rec['P_sira_100_5_19'] = float(np.mean(Lb > sims['5-19'][5]))
    rec['P_sira_20_99_1_4'] = float(np.mean(sims['20-99'][4] > Hs))
    rec['P_sira_20_99_5_19'] = float(np.mean(sims['20-99'][4] > sims['5-19'][5]))
    PLb = sims['100+'][3] * Lb / 100; PHs = sims['1-4'][3] * Hs / 100
    rec['P_nufus_sira'] = float(np.mean(PLb > PHs))
    rec['P_H3'] = float(np.mean((PLb / np.maximum(PHs, 1e-9)) > (sims['100+'][3] / sims['1-4'][3])))
    rec['buyuk_L_q05'] = float(np.quantile(Lb, 0.05)); rec['kucuk_H_q95'] = float(np.quantile(Hs, 0.95))
    mc.append(rec)
R['monte_carlo'] = {'tohum': TOHUM, 'cekim': NSIM, 'senaryolar': mc}

# ================================================================ 4. SAĞLAMLIK: DİĞER BÖLÜMLEMELER
bolumler = {
    'Sektör': [g for g in u.grup.unique() if g.endswith(']')],
    'İşyeri yaşı': YAS, 'Yerleşim': YER,
    'Kuruluş türü': ['Private sector businesses', 'Non-profit organizations', 'Government agencies'],
    'Çoğunluk sahipliği': ['Majority ownership, woman', 'Majority ownership, immigrant to Canada', 'Majority ownership, visible minority',
                           'Majority ownership, First Nations, Métis or Inuit'],
}
het = []
for bad, gruplar in bolumler.items():
    for g in gruplar:
        d = {k: hucre(geo, g, k) for k in ['E', 'M', 'N', 'U']}
        if any(v[0] is None for v in d.values()): het.append({'bolum': bad, 'grup': g, 'durum': 'eksik'}); continue
        qs = [d[k][1] for k in 'EMN']
        if any(x not in HARF for x in qs): het.append({'bolum': bad, 'grup': g, 'durum': 'kalite'}); continue
        E, M, N, U = (d[k][0] for k in 'EMNU')
        L, H, L0 = sinirlar(E, M, N)
        sE, sM = se_tavan(d['E'][1]), se_tavan(d['M'][1])
        het.append({'bolum': bad, 'grup': g, 'durum': 'tam', 'E': E, 'M': M, 'N': N, 'U': U, 'qE': d['E'][1], 'qM': d['M'][1], 'qN': d['N'][1],
                    'qU': d['U'][1], 'D': E - M, 'z_kor': (E - M) / (sE + sM), 'L': L, 'H': H, 'PL': U * L / 100, 'PH': U * H / 100,
                    'iyi': all(x in 'ABC' for x in qs)})
R['heterojenlik'] = het
tam = [h for h in het if h['durum'] == 'tam']
R['het_ozet'] = {'tam': len(tam), 'toplam': len(het), 'E_buyuk_M': sum(h['D'] > 0 for h in tam),
                 'M_buyuk_E': [h['grup'] for h in tam if h['D'] < 0],
                 'M_buyuk_E_anlamli': [h['grup'] for h in tam if h['z_kor'] < -1.645],
                 'E_buyuk_M_anlamli': sum(h['z_kor'] > 1.645 for h in tam)}
sek = [h for h in tam if h['bolum'] == 'Sektör']
if len(sek) >= 5:
    r1 = stats.spearmanr([h['U'] for h in sek], [(h['L'] + h['H']) / 2 for h in sek])
    r2 = stats.spearmanr([h['U'] for h in sek], [h['D'] for h in sek])
    R['sektor_spearman'] = {'n': len(sek), 'U_orta': [float(r1.statistic), float(r1.pvalue)], 'U_fark': [float(r2.statistic), float(r2.pvalue)]}

# İl × büyüklük yinelemesi
iller = [g for g in u.geo.unique() if g not in terr + ['Canada']]
ilb = []
for il in iller:
    rec = {'il': il}
    for b in BOY:
        vals = {k: hucre(il, b, k) for k in ['E', 'M', 'N', 'U']}
        ok_ = all(v[0] is not None for v in vals.values())
        iyi = ok_ and all(vals[k][1] in 'ABC' for k in 'EMNU')
        if ok_:
            L, H, _ = sinirlar(vals['E'][0], vals['M'][0], vals['N'][0])
            rec[BOY_TR[b]] = {'E': vals['E'][0], 'M': vals['M'][0], 'N': vals['N'][0], 'U': vals['U'][0], 'L': L, 'H': H, 'iyi': iyi,
                              'q': ''.join(vals[k][1] for k in 'EMNU')}
    ilb.append(rec)
R['il_buyukluk'] = ilb
n_tam = sum(1 for r in ilb for b in BOY_TR.values() if b in r)
n_iyi = sum(1 for r in ilb for b in BOY_TR.values() if b in r and r[b]['iyi'])
karsi = []
for r in ilb:
    kuc = [b for b in ('1-4', '5-19') if b in r]; buy = [b for b in ('20-99', '100+') if b in r]
    for a in kuc:
        for b in buy:
            karsi.append({'il': r['il'], 'kucuk': a, 'buyuk': b, 'L_buyuk_gt_H_kucuk': r[b]['L'] > r[a]['H'],
                          'orta_buyuk_gt_kucuk': (r[b]['L'] + r[b]['H']) > (r[a]['L'] + r[a]['H']),
                          'E_gt_M_buyuk': r[b]['E'] > r[b]['M'], 'E_gt_M_kucuk': r[a]['E'] > r[a]['M']})
R['il_ozet'] = {'il': len(iller), 'hucre_grubu': len(iller) * 4, 'tam': n_tam, 'iyi': n_iyi, 'karsilastirma': len(karsi),
                'tanimli_sira': sum(k['L_buyuk_gt_H_kucuk'] for k in karsi), 'orta_nokta_sira': sum(k['orta_buyuk_gt_kucuk'] for k in karsi)}
eg = [(r[b]['E'] > r[b]['M']) for r in ilb for b in BOY_TR.values() if b in r]
R['il_ozet']['E_gt_M'] = int(sum(eg)); R['il_ozet']['E_M_n'] = len(eg)

# Bilgi miktarı: N bilgisinin ve yuvarlamanın sınırlara katkısı
R['bilgi_etkisi'] = [{'grup': a['grup'], 'gen_N_ile': a['H'] - a['L'], 'gen_N_siz': a['H'] - a['L0'],
                      'daralma_yuzde': 100 * (1 - (a['H'] - a['L']) / (a['H'] - a['L0'])) if a['H'] > a['L0'] else None} for a in ana]
R['yuvarlama_payi'] = 0.15  # E+M+N toplamında en çok ±0,15 puan

json.dump(R, open(os.path.join(OUT, 'sonuclar.json'), 'w'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
pd.DataFrame(tam).to_csv(os.path.join(OUT, 'ek_alt_gruplar.csv'), index=False)
print(json.dumps({k: R[k] for k in ['H1_holm_kor', 'H2_alt_sinir_monoton', 'H3', 'stres', 'het_ozet', 'il_ozet']}, ensure_ascii=False, indent=1, default=str))
