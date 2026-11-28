"""Şekil 1-3 (gri tonlu). Çalıştırma: python -I sekiller.py <cikti_klasoru>"""
import sys, os, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
R = json.load(open(os.path.join(OUT, 'sonuclar.json'), encoding='utf-8'))
plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 9, 'axes.formatter.use_locale': False})
virg = lambda x, d=1: f'{x:.{d}f}'.replace('.', ',')

# ---------------- Şekil 1: araştırma modeli
fig, ax = plt.subplots(figsize=(7.0, 4.0)); ax.set_xlim(-0.4, 12); ax.set_ylim(-1.0, 6.8); ax.axis('off')
GRI = '#7a7a7a'
def kutu(x, y, w, h, t, kalin=False, dolgu='#ffffff', ty=0.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=dolgu, ec='black', lw=1.4 if kalin else 0.8))
    ax.text(x + w / 2, y + h * ty, t, ha='center', va='center', fontsize=7, linespacing=1.35)
def ok(x1, y1, x2, y2, renk='black', ls='-', lw=0.9):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color=renk, lw=lw, ls=ls, shrinkA=0, shrinkB=0))
kutu(-0.3, 2.0, 2.4, 2.6, 'İşyeri büyüklüğü\n(çalışan sayısı)\n\n1-4\n5-19\n20-99\n100+', True, '#e6e6e6')
kutu(3.4, 4.9, 3.0, 1.1, 'YZ kullanımı (U)\nTablo 33-10-1167-01')
kutu(3.4, 2.85, 3.0, 1.75, 'Çalışan eğitimi (E)\nÜst yönetici eğitimi (M)\nHiçbiri (N)\nTablo 33-10-1168-01', ty=0.6)
ax.plot([3.55, 6.25], [3.27, 3.27], color='#bbbbbb', lw=0.6)
ax.text(4.9, 3.05, 'H1: her sınıfta E > M', ha='center', va='center', fontsize=7, style='italic', weight='bold')
kutu(7.6, 2.0, 4.2, 2.6, 'YZ kullananlarda\nortak eğitim oranı J\n\nL = max(0, E + M + N − 100)\nH = min(E, M)', True, '#e6e6e6')
kutu(7.6, 4.9, 4.2, 1.1, 'Tüm işyerleri içinde iki rolü\neğiten pay [U·L/100, U·H/100]', True, '#e6e6e6')
kutu(-0.3, -0.1, 2.4, 1.35, 'Yineleme katmanları\nsektör, yaş,\nyerleşim, kuruluş\ntürü, sahiplik, il', False, '#f5f5f5')
# tanımsal bağlar (gri)
ok(2.1, 3.65, 3.4, 3.65, GRI); ok(2.1, 4.45, 3.4, 5.25, GRI)
ok(6.45, 3.65, 7.6, 3.65, GRI); ok(6.45, 5.45, 7.6, 5.45, GRI); ok(9.7, 4.65, 9.7, 4.9, GRI)
# H2: büyüklükten [L, H] kutusuna yatay ok, E/M/N kutusunun altından
ok(2.1, 2.45, 7.6, 2.45)
ax.text(4.9, 2.08, 'H2: ortak eğitim sınırları büyüklükle artar', ha='center', fontsize=7, style='italic')
# H3: büyüklük kutusunun üstünden pay kutusuna kırık çizgi
ax.plot([0.9, 0.9, 9.7], [4.65, 6.45, 6.45], color='black', lw=0.9)
ok(9.7, 6.45, 9.7, 6.05)
ax.text(5.3, 6.55, 'H3: rol kapsamı oranı > YZ kullanım oranı', ha='center', fontsize=7, style='italic')
# yineleme
ok(0.9, 1.3, 0.9, 1.95, ls='--')
ax.text(5.8, -0.85, 'Siyah oklar sınanan hipotezleri, gri oklar tanımsal bağları, kesikli ok alt grup ve il yinelemelerini gösterir.\n'
        'Gri dolgulu kutular büyüklük sınıflarını ve kısmi tanımlama çıktılarını gösterir.', fontsize=6.4, ha='center')
fig.savefig(os.path.join(OUT, 'sekil1_model.png'), dpi=300, bbox_inches='tight'); plt.close(fig)

# ---------------- Şekil 2: büyüklük sınıflarına göre sınırlar
ana = R['ana']; etik = [a['grup'] for a in ana]
fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.0))
for k, a in enumerate(ana):
    y = len(ana) - 1 - k
    ax = axs[0]
    ax.plot([a['L0'], a['H']], [y - 0.18, y - 0.18], color='#9a9a9a', lw=2.2, solid_capstyle='butt')
    ax.plot([a['L'], a['H']], [y + 0.12, y + 0.12], color='black', lw=4.5, solid_capstyle='butt')
    ax.plot([a['E']], [y + 0.12], marker='o', mfc='white', mec='black', ms=4.5)
    ax.plot([a['M']], [y + 0.12], marker='^', mfc='white', mec='black', ms=4.5)
    ax.text(1.03, y + 0.12, f"{virg(a['L'])}-{virg(a['H'])}", va='center', fontsize=7, transform=ax.get_yaxis_transform())
    ax2 = axs[1]
    ax2.plot([a['PL'], a['PH']], [y, y], color='black', lw=4.5, solid_capstyle='butt')
    ax2.plot([a['U']], [y], marker='D', mfc='white', mec='black', ms=4)
    ax2.text(a['U'], y + 0.3, virg(a['U']), ha='center', va='bottom', fontsize=6.3)
    ax2.text(1.03, y, f"{virg(a['PL'],2)}-{virg(a['PH'],2)}", va='center', fontsize=7, transform=ax2.get_yaxis_transform())
for ax in axs:
    ax.set_yticks(range(len(ana))); ax.set_yticklabels(etik[::-1]); ax.grid(axis='x', color='#dddddd', lw=0.5)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
axs[0].set_xlim(0, 90); axs[1].set_xlim(0, 36)
for ax in axs: ax.set_ylim(-0.6, len(ana) - 0.3)
axs[0].text(1.03, len(ana) - 0.45, '[L, H]', fontsize=7, weight='bold', transform=axs[0].get_yaxis_transform())
axs[1].text(1.03, len(ana) - 0.45, 'Pay aralığı', fontsize=7, weight='bold', transform=axs[1].get_yaxis_transform())
axs[0].set_title('(a) YZ kullanan işyerleri içinde, %', fontsize=8.5)
axs[1].set_title('(b) Tüm kapsanan işyerleri içinde, %', fontsize=8.5)
axs[1].set_yticklabels([])
from matplotlib.lines import Line2D
h = [Line2D([], [], color='black', lw=4.5, label='Ortak eğitim aralığı [L, H]'),
     Line2D([], [], color='#9a9a9a', lw=2.2, label='“Hiçbiri” bilgisi olmadan (L₀-H)'),
     Line2D([], [], marker='o', ls='', mfc='white', mec='black', label='Çalışan eğitimi (E)'),
     Line2D([], [], marker='^', ls='', mfc='white', mec='black', label='Üst yönetici eğitimi (M)'),
     Line2D([], [], marker='D', ls='', mfc='white', mec='black', label='YZ kullanımı (U)')]
fig.legend(handles=h, loc='lower center', ncol=3, fontsize=6.8, frameon=False, bbox_to_anchor=(0.5, -0.13))
fig.tight_layout(); fig.subplots_adjust(wspace=0.45); fig.savefig(os.path.join(OUT, 'sekil2_sinirlar.png'), dpi=300, bbox_inches='tight'); plt.close(fig)

# ---------------- Şekil 3: alt gruplarda E − M farkı ve ortak eğitim aralığı
het = [h for h in R['heterojenlik'] if h['durum'] == 'tam']
TR = json.load(open(os.path.join(OUT, 'grup_tr.json'), encoding='utf-8'))
het = sorted(het, key=lambda h: (h['L'] + h['H']) / 2)
fig, axs = plt.subplots(1, 2, figsize=(6.6, 5.6), sharey=True, gridspec_kw={'width_ratios': [1, 1.3]})
for y, h in enumerate(het):
    renk = 'black' if h['iyi'] else '#8c8c8c'
    axs[0].plot([0, h['D']], [y, y], color=renk, lw=1.2); axs[0].plot([h['D']], [y], 'o', color=renk, ms=3)
    axs[1].plot([h['L'], h['H']], [y, y], color=renk, lw=3.2, solid_capstyle='butt')
    axs[1].plot([h['L'], h['H']], [y, y], ls='', marker='|', color=renk, ms=7, mew=1.0)
axs[0].axvline(0, color='black', lw=0.6)
axs[0].set_yticks(range(len(het))); axs[0].set_yticklabels([TR.get(h['grup'], h['grup']) for h in het], fontsize=6.6)
axs[0].set_title('(a) E − M, yüzde puan', fontsize=8.5); axs[1].set_title('(b) Ortak eğitim aralığı [L, H], %', fontsize=8.5)
for ax in axs:
    ax.grid(axis='x', color='#dddddd', lw=0.5)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
fig.text(0.5, -0.03, 'Siyah: E, M ve N kalite sınıfı A-C. Gri: en az bir girdi D veya E sınıfında.\n'
         'Gruplar ortak eğitim aralığının orta noktasına göre aşağıdan yukarıya artan sırada dizilmiştir. Dikey çizgiler L ve H uçlarıdır.', ha='center', fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'sekil3_altgruplar.png'), dpi=300, bbox_inches='tight'); plt.close(fig)
print('şekiller tamam')
