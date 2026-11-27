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
fig, ax = plt.subplots(figsize=(7.0, 3.6)); ax.set_xlim(-0.4, 12); ax.set_ylim(-0.7, 6.2); ax.axis('off')
def kutu(x, y, w, h, t, kalin=False, dolgu='#ffffff'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=dolgu, ec='black', lw=1.4 if kalin else 0.8))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7)
def ok(x1, y1, x2, y2, t='', ls='-', dy=0.2, dx=0.0):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color='black', lw=0.9, ls=ls))
    if t: ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, t, ha='center', fontsize=7, style='italic')
kutu(-0.3, 2.5, 2.5, 1.2, 'İşyeri büyüklüğü\n(çalışan sayısı:\n1-4, 5-19,\n20-99, 100+)', True, '#e6e6e6')
kutu(3.4, 4.5, 2.9, 1.2, 'YZ kullanımı (U)\nTablo 33-10-1167-01', False)
kutu(3.4, 2.5, 2.9, 1.2, 'Çalışan eğitimi (E)\nÜst yönetici eğitimi (M)\nDeğişiklik yok (N)\nTablo 33-10-1168-01', False)
kutu(7.6, 2.5, 4.2, 1.2, 'YZ kullananlarda ortak eğitim\nL = max(0, E+M+N−100)\nH = min(E, M)', True, '#e6e6e6')
kutu(7.6, 4.5, 4.2, 1.2, 'Tüm işyerleri içinde YZ kullanan\nve iki rolü eğiten pay\n[U·L/100, U·H/100]', True, '#e6e6e6')
kutu(3.4, 0.45, 2.9, 1.2, 'Yineleme katmanları\nsektör, yaş, yerleşim,\nkuruluş türü, sahiplik, il', False, '#f5f5f5')
ok(2.2, 3.4, 3.4, 5.0, 'H3 (+)', dx=-0.35)
ok(2.2, 3.1, 3.4, 3.1, 'H1: E > M', dy=-0.45)
ok(6.3, 3.1, 7.6, 3.1, 'H2 (+)', dy=0.2)
ok(6.3, 5.1, 7.6, 5.1); ok(9.7, 3.7, 9.7, 4.5)
ok(4.85, 1.65, 4.85, 2.5, '', ls='--')
ax.text(6.0, -0.65, 'Düz oklar sınanan hipotezleri, kesikli ok alt grup ve il yinelemelerini gösterir.\nGri kutular kısmi tanımlama çıktılarıdır.', fontsize=6.4, ha='center')
fig.savefig(os.path.join(OUT, 'sekil1_model.png'), dpi=300, bbox_inches='tight'); plt.close(fig)

# ---------------- Şekil 2: büyüklük sınıflarına göre sınırlar
ana = R['ana']; etik = [a['grup'] for a in ana]
fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9))
for k, a in enumerate(ana):
    y = len(ana) - 1 - k
    ax = axs[0]
    ax.plot([a['L0'], a['H']], [y - 0.18, y - 0.18], color='#9a9a9a', lw=2.2, solid_capstyle='butt')
    ax.plot([a['L'], a['H']], [y + 0.12, y + 0.12], color='black', lw=4.5, solid_capstyle='butt')
    ax.plot([a['E']], [y + 0.12], marker='o', mfc='white', mec='black', ms=4.5)
    ax.plot([a['M']], [y + 0.12], marker='s', mfc='black', mec='black', ms=3.5)
    ax.text(max(a['E'], a['H']) + 2.5, y + 0.06, f"{virg(a['L'])}-{virg(a['H'])}", va='center', fontsize=7)
    ax2 = axs[1]
    ax2.plot([a['PL'], a['PH']], [y, y], color='black', lw=4.5, solid_capstyle='butt')
    ax2.plot([a['U']], [y], marker='D', mfc='white', mec='black', ms=4)
    ax2.text(max(a['PH'], a['U']) + 0.8, y, f"{virg(a['PL'],2)}-{virg(a['PH'],2)}", va='center', fontsize=7)
for ax in axs:
    ax.set_yticks(range(len(ana))); ax.set_yticklabels(etik[::-1]); ax.grid(axis='x', color='#dddddd', lw=0.5)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
axs[0].set_xlim(0, 90); axs[1].set_xlim(0, 36)
axs[0].set_title('(a) YZ kullanan işyerleri içinde, %', fontsize=8.5)
axs[1].set_title('(b) Tüm kapsanan işyerleri içinde, %', fontsize=8.5)
axs[1].set_yticklabels([])
from matplotlib.lines import Line2D
h = [Line2D([], [], color='black', lw=4.5, label='Ortak eğitim aralığı [L, H]'),
     Line2D([], [], color='#9a9a9a', lw=2.2, label='"Hiçbiri" bilgisi olmadan'),
     Line2D([], [], marker='o', ls='', mfc='white', mec='black', label='Çalışan eğitimi (E)'),
     Line2D([], [], marker='s', ls='', color='black', ms=3.5, label='Üst yönetici eğitimi (M)'),
     Line2D([], [], marker='D', ls='', mfc='white', mec='black', label='YZ kullanımı (U)')]
fig.legend(handles=h, loc='lower center', ncol=3, fontsize=6.8, frameon=False, bbox_to_anchor=(0.5, -0.13))
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'sekil2_sinirlar.png'), dpi=300, bbox_inches='tight'); plt.close(fig)

# ---------------- Şekil 3: alt gruplarda E − M farkı ve ortak eğitim aralığı
het = [h for h in R['heterojenlik'] if h['durum'] == 'tam']
TR = json.load(open(os.path.join(OUT, 'grup_tr.json'), encoding='utf-8'))
het = sorted(het, key=lambda h: (h['L'] + h['H']) / 2)
fig, axs = plt.subplots(1, 2, figsize=(6.6, 5.6), sharey=True, gridspec_kw={'width_ratios': [1, 1.3]})
for y, h in enumerate(het):
    renk = 'black' if h['iyi'] else '#8c8c8c'
    axs[0].plot([0, h['D']], [y, y], color=renk, lw=1.2); axs[0].plot([h['D']], [y], 'o', color=renk, ms=3)
    axs[1].plot([h['L'], h['H']], [y, y], color=renk, lw=3.2, solid_capstyle='butt')
axs[0].axvline(0, color='black', lw=0.6)
axs[0].set_yticks(range(len(het))); axs[0].set_yticklabels([TR.get(h['grup'], h['grup']) for h in het], fontsize=6.6)
axs[0].set_title('(a) E − M, yüzde puan', fontsize=8.5); axs[1].set_title('(b) Ortak eğitim aralığı [L, H], %', fontsize=8.5)
for ax in axs:
    ax.grid(axis='x', color='#dddddd', lw=0.5)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
fig.text(0.5, -0.01, 'Siyah: E, M ve N kalite sınıfı A-C. Gri: en az bir girdi D veya E sınıfında.', ha='center', fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'sekil3_altgruplar.png'), dpi=300, bbox_inches='tight'); plt.close(fig)
print('şekiller tamam')
