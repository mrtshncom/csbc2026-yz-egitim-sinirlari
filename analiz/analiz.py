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
def phi(J, E, M):
    """İki ikili göstergenin (E, M) ortak oran J altında phi korelasyonu."""
    e, m, j = E / 100, M / 100, J / 100
    d = np.sqrt(e * (1 - e) * m * (1 - m))
    return float((j - e * m) / d) if d > 0 else 0.0

def phi_dis(E, N):
    """Birlikte işaretlenemeyen iki seçeneğin (E ile N) phi korelasyonu."""
    e, n = E / 100, N / 100
    d = (1 - e) * (1 - n)
    return float(-np.sqrt(e * n / d)) if d > 0 and e * n > 0 else 0.0

def se_L_tutarli(sE, sM, sN, f_em, f_en, f_mn):
    v_ = sE**2 + sM**2 + sN**2 + 2 * f_em * sE * sM + 2 * f_en * sE * sN + 2 * f_mn * sM * sN
    return float(np.sqrt(max(v_, 0.0)))

def im_aralik(L, H, seL, seH):
    c = im_kritik(H - L, max(seL, seH))
    return c, max(0.0, L - c * seL), min(100.0, H + c * seH)

ana = []
for b in [TOPLAM_BOY] + BOY:
    d = {}
    for k in ['E', 'M', 'N', 'U', 'H', 'C']:
        d[k], d['q' + k] = hucre(geo, b, k)
    L, H, L0 = sinirlar(d['E'], d['M'], d['N'])
    sE, sM, sN, sU = (se_tavan(d['q' + k]) for k in 'EMNU')
    D = d['E'] - d['M']
    f_min, f_max = phi(L, d['E'], d['M']), phi(H, d['E'], d['M'])
    f_en, f_mn = phi_dis(d['E'], d['N']), phi_dis(d['M'], d['N'])
    se_bag = float(np.hypot(sE, sM)); se_tut = float(np.sqrt(sE**2 + sM**2 - 2 * f_min * sE * sM)); se_dis = sE + sM
    z_bag, z_tut, z_dis = D / se_bag, D / se_tut, D / se_dis
    seL_dis = sE + sM + sN; seL_tut = se_L_tutarli(sE, sM, sN, f_max, f_en, f_mn); seH = max(sE, sM)
    c_t, a_t, u_t = im_aralik(L, H, seL_tut, seH)
    c_d, a_d, u_d = im_aralik(L, H, seL_dis, seH)
    # Q34'ün yayımlanmış öteki iki seçeneği: YZ becerili çalışan alımı (A = H kodu) ve dış danışman (C)
    J_ust_AC = d['E'] + d['M'] + d['H'] + d['C'] + d['N'] - 100.0  # "bilmiyorum" payı 0 kabul edilirse geçerli üst sınır
    d.update(grup=BOY_TR[b], L=L, H=H, L0=L0, gen=H - L, D=D, J_bag=d['E'] * d['M'] / 100,
             phi_min=f_min, phi_max=f_max, phi_EN=f_en, phi_MN=f_mn,
             se_bag=se_bag, se_tut=se_tut, se_dis=se_dis, z_bag=z_bag, z_tut=z_tut, z_kor=z_dis,
             p_bag=float(stats.norm.sf(z_bag)), p_tut=float(stats.norm.sf(z_tut)), p_kor=float(stats.norm.sf(z_dis)),
             seL=seL_tut, seL_dis=seL_dis, seH=seH, sU=sU,
             im_c=c_t, im_alt=a_t, im_ust=u_t, im_c_dis=c_d, im_alt_dis=a_d, im_ust_dis=u_d,
             PL=d['U'] * L / 100, PH=d['U'] * H / 100, PL0=d['U'] * L0 / 100, PJ_bag=d['U'] * d['E'] * d['M'] / 1e4,
             A=d['H'], qA=d['qH'], J_ust_AC=J_ust_AC, AC_baglayici=bool(J_ust_AC < H),
             birlesim_alt=max(d['E'], d['M']), birlesim_ust=min(d['E'] + d['M'], 100 - d['N']))
    ana.append(d)
R['ana'] = ana
sinif = ana[1:]
R['H1_holm_bag'] = holm([s['p_bag'] for s in sinif]); R['H1_holm_tut'] = holm([s['p_tut'] for s in sinif])
R['H1_holm_kor'] = holm([s['p_kor'] for s in sinif])

def ayrisma_esigi(a, b):
    """Standart hata tavanlarının hangi ortak k katsayısına kadar küçük sınıfın (a) IM üst ucu ile büyük sınıfın (b)
    IM alt ucunun ayrıştığını bulur (sınırla tutarlı alt sınır standart hatasıyla)."""
    if b['L'] <= a['H']: return 0.0
    def ayrik(k):
        _, alt_b, _ = im_aralik(b['L'], b['H'], k * b['seL'], k * b['seH'])
        _, _, ust_a = im_aralik(a['L'], a['H'], k * a['seL'], k * a['seH'])
        return alt_b > ust_a
    if ayrik(5.0): return 5.0
    lo_, hi_ = 1e-6, 5.0
    for _ in range(80):
        mid = (lo_ + hi_) / 2
        lo_, hi_ = (mid, hi_) if ayrik(mid) else (lo_, mid)
    return lo_

# H2: altı sınıf çiftinde tanımlanmış sıralama, IM aralıklarıyla sıralama ve ayrışma eşiği
# H3: ortak eğitim payındaki ölçek oranının bileşenleri (erişim U_b/U_k ve rol kapsamı J_b/J_k)
cift = []
for i, j in itertools.combinations(range(4), 2):
    a, b = sinif[i], sinif[j]
    U_or = b['U'] / a['U']; J_min = b['L'] / a['H']; J_max = (b['H'] / a['L']) if a['L'] > 0 else None
    P_min = b['PL'] / a['PH']; P_max = (b['PH'] / a['PL']) if a['PL'] > 0 else None
    pay_rol = (np.log(J_min) / np.log(P_min)) if (J_min > 1 and P_min > 1) else None
    cift.append({'kucuk': a['grup'], 'buyuk': b['grup'], 'tanimli': b['L'] > a['H'], 'mesafe': b['L'] - a['H'],
                 'im_sirali': b['im_alt'] > a['im_ust'], 'im_mesafe': b['im_alt'] - a['im_ust'],
                 'im_dis_sirali': b['im_alt_dis'] > a['im_ust_dis'], 'k_esik': ayrisma_esigi(a, b),
                 'frechet_tanimli': b['L0'] > a['H'], 'frechet_mesafe': b['L0'] - a['H'],
                 'nufus_tanimli': b['PL'] > a['PH'], 'nufus_mesafe': b['PL'] - a['PH'],
                 'U_oran': U_or, 'U_fark': b['U'] - a['U'], 'J_oran_min': J_min, 'J_oran_max': J_max,
                 'pay_oran_min': P_min, 'pay_oran_max': P_max, 'rol_bileseni_payi_min': pay_rol,
                 'H3_destek': bool(J_min > 1 and J_min > U_or), 'H3_erisim_pozitif': bool(U_or > 1)})
R['H2_ciftler'] = cift
R['H2_alt_sinir_monoton'] = bool(all(sinif[k + 1]['L'] >= sinif[k]['L'] for k in range(3)))
cd = {(c['buyuk'], c['kucuk']): c for c in cift}
R['H3'] = {'U_oran': cd[('100+', '1-4')]['U_oran'], 'ortak_oran_min': cd[('100+', '1-4')]['pay_oran_min'],
           'kullanici_icinde_oran_min': cd[('100+', '1-4')]['J_oran_min'],
           'rol_bileseni_payi_min': cd[('100+', '1-4')]['rol_bileseni_payi_min'],
           'destek_sayisi': sum(c['H3_destek'] for c in cift), 'cift_sayisi': len(cift),
           'erisim_pozitif_cift': sum(c['H3_erisim_pozitif'] for c in cift)}

# Stres sınaması: büyük sınıfın alt sınırı ve en küçük sınıfın üst sınırı k standart hata kadar birbirine yaklaştırılır.
# Tutarlı kaydırma: alt sınırın çok terimli yapıyla tutarlı standart hatası. Dış uç: E, M ve N'nin aynı yönde tam toplamsal kaydırılması.
stres = []
for bb, kk in (('100+', '1-4'), ('100+', '5-19'), ('20-99', '1-4')):
    l = next(x for x in sinif if x['grup'] == bb); s = next(x for x in sinif if x['grup'] == kk)
    for kat in (1.0, 1.96):
        Hs = min(s['E'] + kat * se_tavan(s['qE']), s['M'] + kat * se_tavan(s['qM']))
        Lt = max(0.0, l['L'] - kat * l['seL']); Ld = max(0.0, l['L'] - kat * l['seL_dis'])
        Ub_ = l['U'] - kat * l['sU']; Us_ = s['U'] + kat * s['sU']
        stres.append({'buyuk': bb, 'kucuk': kk, 'kat': kat, 'kucuk_H': Hs, 'buyuk_L_tut': Lt, 'mesafe_tut': Lt - Hs,
                      'buyuk_L_dis': Ld, 'mesafe_dis': Ld - Hs, 'nufus_mesafe_tut': Ub_ * Lt / 100 - Us_ * Hs / 100})
R['stres'] = stres

# ================================================================ 3. MONTE CARLO SİMÜLASYONU
# Çekimler E + N ≤ 100 ve M + N ≤ 100 kısıtlarını ve 0-100 aralığını sağlamayan değerleri reddeder (kesilmiş dağılım).
# Bağımlılık yapısı, J'nin tanımlı aralıktaki bir değerinde üç ikili göstergenin (E, M, N) korelasyon matrisidir.
rng = np.random.default_rng(TOHUM)
NSIM = 200_000
def kor_matris(d, J):
    if J is None: return np.eye(3)
    return np.array([[1, phi(J, d['E'], d['M']), phi_dis(d['E'], d['N'])],
                     [phi(J, d['E'], d['M']), 1, phi_dis(d['M'], d['N'])],
                     [phi_dis(d['E'], d['N']), phi_dis(d['M'], d['N']), 1]])
def ciz(d, J, n=NSIM):
    C = kor_matris(d, J); w, V = np.linalg.eigh(C); C = (V * np.clip(w, 0, None)) @ V.T  # sayısal yarı tanımlılık
    mu = np.array([d[k] for k in 'EMN'])
    out = []; kabul = 0; deneme = 0
    while kabul < n:
        m = int((n - kabul) * 1.3) + 1000
        se = np.array([rng.uniform(*HARF[d['q' + k]], m) for k in 'EMN']).T
        z = rng.multivariate_normal(np.zeros(3), C, m, method='eigh')
        x = mu + z * se
        ok_ = (x >= 0).all(1) & (x <= 100).all(1) & (x[:, 0] + x[:, 2] <= 100) & (x[:, 1] + x[:, 2] <= 100)
        deneme += m; kabul += int(ok_.sum()); out.append(x[ok_])
    x = np.vstack(out)[:n]
    U = rng.normal(d['U'], rng.uniform(*HARF[d['qU']], n))
    while True:
        bad = (U < 0) | (U > 100)
        if not bad.any(): break
        U[bad] = rng.normal(d['U'], rng.uniform(*HARF[d['qU']], bad.sum()))
    E, M, N = x.T
    return E, M, N, U, np.maximum(0, E + M + N - 100), np.minimum(E, M), kabul / deneme
senaryo = [('bagimsiz', None), ('J_alt', 'L'), ('J_orta', 'orta'), ('J_ust', 'H')]
def Jdeg(a, t):
    return None if t is None else {'L': a['L'], 'H': a['H'], 'orta': (a['L'] + a['H']) / 2}[t]
mc = []
for ad, t in senaryo:
    sims = {a['grup']: ciz(a, Jdeg(a, t)) for a in sinif}
    rec = {'senaryo': ad, 'rho_EM': {a['grup']: (0.0 if t is None else phi(Jdeg(a, t), a['E'], a['M'])) for a in sinif},
           'kabul_orani': {g: s_[6] for g, s_ in sims.items()}}
    for g, s_ in sims.items():
        rec['P_E_buyuk_M_' + g] = float(np.mean(s_[0] > s_[1]))
    for c in cift:
        Lb = sims[c['buyuk']][4]; Hs = sims[c['kucuk']][5]; Ub_ = sims[c['buyuk']][3]; Us_ = sims[c['kucuk']][3]
        key = c['buyuk'] + '_' + c['kucuk']
        rec['P_sira_' + key] = float(np.mean(Lb > Hs))
        rec['P_nufus_' + key] = float(np.mean(Ub_ * Lb > Us_ * Hs))
        rec['P_H3_' + key] = float(np.mean((Lb > Hs) & (Lb * Us_ > Hs * Ub_)))
    rec['buyuk_L_q05'] = float(np.quantile(sims['100+'][4], 0.05)); rec['kucuk_H_q95'] = float(np.quantile(sims['1-4'][5], 0.95))
    rec['L_ort_1-4'] = float(np.mean(sims['1-4'][4])); rec['H_ort_1-4'] = float(np.mean(sims['1-4'][5]))
    mc.append(rec)
R['monte_carlo'] = {'tohum': TOHUM, 'cekim': NSIM, 'senaryolar': mc,
                    'se_araliklari': {k: list(v_) for k, v_ in HARF.items()}}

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
        f_min = phi(L, E, M)
        Dd = round(E - M, 1)
        z_t = Dd / np.sqrt(sE**2 + sM**2 - 2 * f_min * sE * sM)
        het.append({'bolum': bad, 'grup': g, 'durum': 'tam', 'E': E, 'M': M, 'N': N, 'U': U, 'qE': d['E'][1], 'qM': d['M'][1], 'qN': d['N'][1],
                    'qU': d['U'][1], 'D': Dd, 'z_kor': Dd / (sE + sM), 'z_bag': Dd / np.hypot(sE, sM), 'z_tut': z_t,
                    'p_tut_E': float(stats.norm.sf(z_t)), 'p_tut_M': float(stats.norm.cdf(z_t)),
                    'L': L, 'H': H, 'PL': U * L / 100, 'PH': U * H / 100, 'J_bag': E * M / 100,
                    'iyi': all(x in 'ABC' for x in qs), 'iyi4': all(x in 'ABC' for x in qs + [d['U'][1]])})
R['heterojenlik'] = het
tam = [h for h in het if h['durum'] == 'tam']
hE = holm([h['p_tut_E'] for h in tam]); hM = holm([h['p_tut_M'] for h in tam])
for h, a_, b_ in zip(tam, hE, hM): h['holm_E'] = a_; h['holm_M'] = b_
R['het_ozet'] = {'tam': len(tam), 'toplam': len(het), 'iyi': sum(h['iyi'] for h in tam), 'iyi4': sum(h['iyi4'] for h in tam),
                 'eksik': [h['grup'] for h in het if h['durum'] != 'tam'],
                 'E_buyuk_M': sum(h['D'] > 0 for h in tam), 'M_buyuk_E': [h['grup'] for h in tam if h['D'] < 0],
                 'E_anlamli_ham': [h['grup'] for h in tam if h['p_tut_E'] < 0.05],
                 'E_anlamli_holm': [h['grup'] for h in tam if h['holm_E'] < 0.05],
                 'M_anlamli_ham': [h['grup'] for h in tam if h['p_tut_M'] < 0.05],
                 'L_gt_Jbag': sum(h['L'] > h['J_bag'] for h in tam),
                 'rho_N_L': float(stats.spearmanr([h['N'] for h in tam], [h['L'] for h in tam]).statistic)}
sek = [h for h in tam if h['bolum'] == 'Sektör']
if len(sek) >= 5:
    r1 = stats.spearmanr([h['U'] for h in sek], [(h['L'] + h['H']) / 2 for h in sek])
    r2 = stats.spearmanr([h['U'] for h in sek], [h['D'] for h in sek])
    R['sektor_spearman'] = {'n': len(sek), 'U_orta': [float(r1.statistic), float(r1.pvalue)], 'U_fark': [float(r2.statistic), float(r2.pvalue)]}

# İl × büyüklük yinelemesi: il içindeki tüm büyüklük çiftleri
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
SIRA = ['1-4', '5-19', '20-99', '100+']
n_tam = sum(1 for r in ilb for b in SIRA if b in r)
n_iyi = sum(1 for r in ilb for b in SIRA if b in r and r[b]['iyi'])
karsi = []
for r in ilb:
    var = [b for b in SIRA if b in r]
    for a, b in itertools.combinations(var, 2):
        karsi.append({'il': r['il'], 'kucuk': a, 'buyuk': b, 'capraz': a in ('1-4', '5-19') and b in ('20-99', '100+'),
                      'tanimli': r[b]['L'] > r[a]['H'], 'ters': r[b]['H'] < r[a]['L'],
                      'iki_hucre_iyi': r[a]['iyi'] and r[b]['iyi']})
R['il_ciftleri'] = karsi
cap = [k for k in karsi if k['capraz']]
tip = {}
for k in karsi:
    t_ = k['kucuk'] + ' / ' + k['buyuk']; tip.setdefault(t_, [0, 0]); tip[t_][0] += 1; tip[t_][1] += int(k['tanimli'])
R['il_ozet'] = {'il': len(iller), 'hucre_grubu': len(iller) * 4, 'tam': n_tam, 'iyi': n_iyi,
                'iyi_siniflar': sorted({b for r in ilb for b in SIRA if b in r and r[b]['iyi']}),
                'cift': len(karsi), 'cift_tanimli': sum(k['tanimli'] for k in karsi),
                'capraz': len(cap), 'capraz_tanimli': sum(k['tanimli'] for k in cap),
                'basarisiz': [(k['il'], k['kucuk'], k['buyuk']) for k in karsi if not k['tanimli']],
                'ters': [(k['il'], k['kucuk'], k['buyuk']) for k in karsi if k['ters']],
                'iki_hucre_iyi': sum(k['iki_hucre_iyi'] for k in karsi), 'tip': tip,
                'nokta': [(r['il'], b) for r in ilb for b in SIRA if b in r and abs(r[b]['H'] - r[b]['L']) < 1e-9]}
eg = [(r[b]['E'] > r[b]['M']) for r in ilb for b in SIRA if b in r]
R['il_ozet']['E_gt_M'] = int(sum(eg)); R['il_ozet']['E_M_n'] = len(eg)

# Bilgi miktarı: N bilgisinin ve yuvarlamanın sınırlara katkısı
R['bilgi_etkisi'] = [{'grup': a['grup'], 'gen_N_ile': a['H'] - a['L'], 'gen_N_siz': a['H'] - a['L0'],
                      'daralma_yuzde': 100 * (1 - (a['H'] - a['L']) / (a['H'] - a['L0'])) if a['H'] > a['L0'] else None} for a in ana]
# Yuvarlama: her oran ±0,05 puan. L üç girdiyi toplar (±0,15), H tek girdiye bağlıdır (±0,05), sınıflar arası mesafe L − H (±0,20).
R['yuvarlama'] = {'L': 0.15, 'H': 0.05, 'mesafe': 0.20,
                  'pay': max((a['U'] * 0.15 + a['L'] * 0.05 + 0.05 * 0.15) / 100 for a in ana)}
R['yuvarlama_payi'] = 0.20

json.dump(R, open(os.path.join(OUT, 'sonuclar.json'), 'w'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
pd.DataFrame(tam).to_csv(os.path.join(OUT, 'ek_alt_gruplar.csv'), index=False)
print(json.dumps({k: R[k] for k in ['H1_holm_bag', 'H1_holm_tut', 'H3', 'stres', 'het_ozet', 'il_ozet']}, ensure_ascii=False, indent=1, default=str))
