"""Makale tabloları (Tablo 1-5) ve ek tablolar (Ek Tablo 1-7). Sayılar sonuclar.json ve literatür dosyalarından okunur."""
import json, os, csv, math
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def yuv(x, d):
    """Yarımı yukarı yuvarlama (kayan nokta gösterimi 12 basamakta sabitlenir)."""
    return float(Decimal(f'{abs(x):.12f}').quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def v(x, d=1):
    r = yuv(x, d); s = f'{r:.{d}f}'.replace('.', ',')
    return ('−' if x < 0 and r != 0 else '') + s


def o(x, d=3):
    """Birden büyük olamayan değerler (olasılık, ρ, V): baştaki sıfır yazılmaz."""
    if x >= 1 - 0.5 * 10 ** -d: return '> ,' + '9' * d
    s = f'{yuv(x, d):.{d}f}'.replace('0.', ',', 1)
    return ('−' if x < 0 else '') + s


def p3(p):
    if p < 0.001: return '< ,001'
    if p >= 0.9995: return '1,000'
    return f'{yuv(p, 3):.3f}'.replace('0.', ',', 1)


def pe(p):
    """'p = ,041' veya 'p < ,001' biçimi."""
    s = p3(p)
    return 'p ' + s if s.startswith('<') else 'p = ' + s


def bin_(n):
    return f'{n:,}'.replace(',', '.')


TR = json.load(open(os.path.join(KOK, 'analiz', 'grup_tr.json'), encoding='utf-8'))
IL = {'Newfoundland and Labrador': 'Newfoundland ve Labrador', 'Prince Edward Island': 'Prens Edward Adası', 'Nova Scotia': 'Yeni İskoçya',
      'New Brunswick': 'Yeni Brunswick', 'Quebec': 'Quebec', 'Ontario': 'Ontario', 'Manitoba': 'Manitoba', 'Saskatchewan': 'Saskatchewan',
      'Alberta': 'Alberta', 'British Columbia': 'Britanya Kolumbiyası'}
BOLUM = {'Sektör': 'Sektör', 'Yaş': 'İşyeri yaşı', 'Yerleşim': 'Yerleşim', 'Kuruluş türü': 'Kuruluş türü', 'Sahiplik': 'Çoğunluk sahipliği'}

# Kodlanmış kaynak kümesi (Ek Tablo 3). Tema kodları: T tamamlayıcılık, R rol düzeyi, Ö ölçek, O ortak gerçekleşmenin ölçümü.
# Sıra: birincil tema önce. TG: tasarım gücü (1-3), "—" yöntemsel kaynak. Yön: tema hipoteziyle aynı yönde, ters veya karma.
KODLAMA = [
    # (atıf, giriş yolu, ülke ve veri, tasarım, rol düzeyi, ölçek bilgisi, temalar, TG, yön)
    ('Milgrom ve Roberts (1995)', 'Hedefli', 'Kuramsal', 'Kavramsal model', 'Örgüt', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Brynjolfsson ve Hitt (2000)', 'Hedefli', 'ABD, firma düzeyi çalışmalar', 'Derleme', 'Firma', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Bresnahan vd. (2002)', 'Hedefli', 'ABD, firma verisi', 'Bağ tahmini', 'Nitelikli çalışan', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Brynjolfsson vd. (2021)', 'Hedefli', 'ABD, makro veri', 'Yapısal model', 'Ekonomi', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Hambrick ve Mason (1984)', 'Hedefli', 'Kuramsal', 'Kavramsal model', 'Üst yönetim', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Cohen ve Levinthal (1990)', 'Hedefli', 'ABD, imalat birimleri', 'Kuram ve bağ tahmini', 'Örgüt', 'Yok', 'T, R', '2', 'Eş yönlü'),
    ('Teece (2007)', 'Hedefli', 'Kuramsal', 'Kavramsal model', 'Yönetim', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Bartel ve Sicherman (1998)', 'Hedefli', 'ABD, gençlik paneli', 'Panel bağ tahmini', 'Çalışan', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Almeida ve Aterido (2015)', 'Hedefli', '99 ülke, firma anketleri', 'Bağ tahmini', 'Çalışan', 'Var', 'Ö', '2', 'Eş yönlü'),
    ('Bloom ve Van Reenen (2007)', 'Hedefli', '4 ülke, 732 orta ölçekli firma', 'Anket ve bağ tahmini', 'Yönetim uygulamaları', 'Orta ölçek', 'R, T', '2', 'Eş yönlü'),
    ('Mikalef ve Gupta (2021)', 'Hedefli', 'Firma anketi', 'Ölçek geliştirme', 'Örgüt ve insan kaynağı', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Babina vd. (2024)', 'Hedefli', 'ABD, özgeçmiş verisi', 'Araç değişken', 'YZ çalışanı', 'Var', 'Ö, T', '3', 'Eş yönlü'),
    ('McElheran vd. (2024)', 'Hedefli', 'ABD, 2018 resmî işletme anketi', 'Betimsel ve bağ tahmini', 'Sahip ve firma', 'Var', 'Ö', '2', 'Eş yönlü'),
    ('Bonney vd. (2024)', 'Hedefli', 'ABD, iki haftalık işletme anketi', 'Betimsel', 'Firma', 'Var', 'Ö, T', '2', 'Karma'),
    ('Brynjolfsson vd. (2025)', 'Hedefli', 'ABD, 5.172 müşteri hizmetleri ajanı', 'Kademeli giriş', 'Çalışan', 'Yok', 'R', '3', 'Eş yönlü'),
    ('Noy ve Zhang (2023)', 'Arama (S14)', '453 profesyonel', 'Deney', 'Çalışan', 'Yok', 'R', '3', 'Eş yönlü'),
    ('Humlum ve Vestergaard (2025)', 'Hedefli', 'Danimarka, 18.000 çalışan', 'Anket ve kayıt verisi', 'Çalışan', 'Yok', 'R', '2', 'Eş yönlü'),
    ('OECD (2023)', 'Hedefli', '7 ülke, işveren ve çalışan anketi', 'Anket', 'Çalışan ve işveren', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Muehlemann (2025)', 'Arama (S01, S02)', 'Almanya, işyeri paneli', 'Farkların farkı', 'Çırak ve çalışan', 'Yok', 'T, R', '3', 'Karma'),
    ('Alekseeva vd. (2026)', 'Arama (S07)', 'ABD, iş ilanları', 'Panel bağ tahmini', 'Yönetici', 'Yok', 'R', '2', 'Eş yönlü'),
    ('Li ve Liu (2026)', 'Arama (S02)', 'Kanada, resmî firma anketi', 'Farkların farkı ve bağ tahmini', 'Firma', 'Var', 'T, Ö', '2', 'Eş yönlü'),
    ('Brey ve van der Marel (2024)', 'Arama (S06)', 'Avrupa, ülke-sektör hücreleri', 'Bağ tahmini', 'Üniversite mezunu çalışan', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Zhong vd. (2026)', 'Arama (S06)', 'Çin, 1.404 halka açık şirket', 'Sabit etkiler paneli', 'Üst yönetim ekibi', 'Yok', 'R', '2', 'Karma'),
    ('Štetka vd. (2026)', 'Arama (S02)', 'Slovakya, 693 firma', 'Lojistik regresyon ve iki değişkenli probit', 'Firma', 'Yok', 'O', '2', 'Eş yönlü'),
    ('Benlian ve Pinski (2026)', 'Arama (S04)', 'Kavramsal araç', 'Kavramsal model', 'Yönetici, orta kademe, personel', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Benlian vd. (2026)', 'Arama (S04)', 'Kavramsal aşama modeli', 'Kavramsal model', 'Yönetici', 'Yok', 'R, T', '1', 'Eş yönlü'),
    ('Tipurić vd. (2026)', 'Arama (S03)', '26 kişilik pilot örneklem', 'Küçük örneklem', 'Yönetim kurulu ve üst yönetici', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Soulami vd. (2024)', 'Arama (S01)', '92 ve 25 makale', 'Bibliyometrik ve sistematik derleme', 'Çalışan', 'KOBİ eksikliği', 'Ö, R', '1', 'Eş yönlü'),
    ('Cross ve Manski (2002)', 'Hedefli', 'Yöntemsel', 'Kısmi tanımlama', 'Yok', 'Yok', 'O', '—', 'Yöntemsel'),
    ('Yıldız (2025)', 'Dergi arşivi', 'Türkçe literatür', 'Anlatı derlemesi', 'İnsan kaynakları', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Turan (2026)', 'Dergi arşivi', 'Türkiye, 203 KOBİ yöneticisi', 'PLS-YEM ve bulanık küme analizi', 'Üst yönetim', 'KOBİ', 'T, R, Ö', '2', 'Eş yönlü'),
    ('Akbaş ve Altunışık (2025)', 'Dergi arşivi', 'Uluslararası kurum yayınları', 'İkincil belge çözümlemesi', 'Çalışan yetkinliği', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Yavuz (2026)', 'Dergi arşivi', 'Web of Science, 38 çalışma', 'Bibliyometrik', 'Örgüt', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Çeliker ve Gürsoy (2025)', 'Arama (S13)', 'Web of Science, 236 yayın', 'Bibliyometrik', 'İnsan kaynakları', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Sağbaş ve Kılınç (2024)', 'Arama (S12)', 'Uluslararası yayınlar', 'Bibliyometrik', 'İşletme yönetimi', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Castles (2010)', 'Hedefli', 'Kuramsal', 'Kavramsal çerçeve', 'Toplum ve işgücü', 'Yok', 'S', '1', 'Eş yönlü'),
    ('Acemoglu ve Restrepo (2019)', 'Hedefli', 'ABD, sektör verisi', 'Görev temelli model ve ayrıştırma', 'Emek', 'Yok', 'S, R', '2', 'Eş yönlü'),
    ('Autor (2015)', 'Hedefli', 'ABD, meslek verisi', 'Değerlendirme makalesi', 'Emek', 'Yok', 'S', '1', 'Karma'),
    ('Frey ve Osborne (2017)', 'Hedefli', 'ABD, 702 meslek', 'Gauss süreci sınıflandırıcısı', 'Meslek', 'Yok', 'S', '2', 'Eş yönlü'),
    ('Eloundou vd. (2024)', 'Hedefli', 'ABD, meslek görevleri', 'Görev düzeyinde etkilenme ölçümü', 'Meslek', 'Yok', 'S', '2', 'Eş yönlü'),
    ('van Deursen ve van Dijk (2014)', 'Hedefli', 'Hollanda, temsilî anket', 'Anket ve kullanım kümeleri', 'Birey', 'Yok', 'S', '2', 'Eş yönlü'),
    ('Vial (2019)', 'Hedefli', '282 çalışma', 'Sistematik derleme', 'Örgüt', 'Yok', 'S, T', '1', 'Eş yönlü'),
    ('Akbaş (2024)', 'Arama (S15, S16)', 'Türkçe literatür', 'Nitel literatür taraması', 'Toplum', 'Yok', 'S', '1', 'Eş yönlü'),
    ('Atatanır (2026)', 'Arama (S16)', 'Türkçe literatür', 'Nitel meta-sentez', 'Emek ve sosyal güvenlik', 'Yok', 'S', '1', 'Eş yönlü'),
    ('Çevik (2026)', 'Arama (S16)', 'Üç ülke vakası', 'Kavramsal çözümleme', 'Kamu hizmeti yararlanıcısı', 'Yok', 'S', '1', 'Eş yönlü'),
    ('Alderete (2026)', 'Arama (S18)', 'Ülkeler arası veri', 'Kümeleme ve olasılık modeli', 'Ülke', 'Yok', 'S', '2', 'Eş yönlü'),
]


def tum(R):
    A = {a['grup']: a for a in R['ana']}
    G = R['guvenilirlik']; Tp = G['toplulastirma']
    mc = R['monte_carlo']['senaryolar']; mcd = {m['senaryo']: m for m in mc}
    lo = lambda k: min(m[k] for m in mc); hi = lambda k: max(m[k] for m in mc)
    H3 = R['H3']; il = R['il_ozet']; het = R['het_ozet']
    T = OrderedDict()
    K = 'Kaynak: '

    # ---------------- Tablo 1
    T['T1'] = dict(
        baslik='Tablo 1. Literatürün Tematik Sentezi ve Araştırma Boşlukları',
        sutun=['Tema ve türetim', 'Temsilî çalışmalar', 'Ortak sonuç', 'Ters veya karma sonuç', 'Boşluk ve soru'],
        satir=[
            ['Sosyal dönüşüm ve eşitsizlik (tümdengelim)', 'Castles (2010)\nAcemoglu ve Restrepo (2019)\nEloundou vd. (2024)\nvan Deursen ve van Dijk (2014)\nAlderete (2026)\nAtatanır (2026)',
             'YZ görev yapısını yeniden düzenlemekte, dijital eşitsizlikler var olan toplumsal eşitsizlikleri izlemektedir.',
             'Autor (2015): otomasyon emeği tamamlamakta, etkinin yönü görev türüne bağlı kalmaktadır.',
             'Dönüşümün işyeri içi öğrenmeye rol ve ölçek düzeyinde nasıl dağıldığı bilinmemektedir (AS3).'],
            ['Tamamlayıcılık (tümdengelim)', 'Milgrom ve Roberts (1995)\nBresnahan vd. (2002)\nBrey ve van der Marel (2024)\nLi ve Liu (2026)\nMikalef ve Gupta (2021)\nTuran (2026)',
             'Teknolojinin getirisi beşeri sermaye ve örgütsel yatırımla eşleştiğinde artmaktadır.',
             'Muehlemann (2025): YZ, çıraklık sayısıyla eşleşmekte, eğitim verme kararıyla eşleşmemektedir.',
             'Tamamlayıcı yatırımın rollere dağılımı bilinmemektedir (AS1).'],
            ['Rol düzeyi (tümdengelim)', 'Hambrick ve Mason (1984)\nAlekseeva vd. (2026)\nHumlum ve Vestergaard (2025)\nTipurić vd. (2026)\nBenlian ve Pinski (2026)\nÇeliker ve Gürsoy (2025)',
             'Çalışan ve yönetici YZ yetkinlikleri ayrı hatlarda gelişmekte, yönetim katmanında açık görülmektedir.',
             'Zhong vd. (2026): üst yönetim ekibinin eğitim düzeyi düzenleyici çıkmamış, dijital geçmiş çıkmıştır.',
             'İki rolün eğitimi tek işyerinde eşleştirilmemiştir (AS1, AS2).'],
            ['Ölçek (tümdengelim)', 'Almeida ve Aterido (2015)\nMcElheran vd. (2024)\nBabina vd. (2024)\nSoulami vd. (2024)',
             'Eğitim ve YZ kullanımı büyük firmalarda yoğunlaşmaktadır.',
             'Bonney vd. (2024): kullanım ile büyüklük arasındaki bağ monoton seyretmemektedir.',
             'Kullanım ve eğitim kapsamının ölçek farkına katkıları karşılaştırılmamıştır (AS3).'],
            ['Ortak gerçekleşmenin ölçümü (tümevarım)', 'Štetka vd. (2026)\nCross ve Manski (2002)',
             'Ortak gerçekleşme mikro veriyle doğrudan veya marjinallerden sınırlarla elde edilebilmektedir.',
             'Ters sonuç belirlenmemiştir.',
             'Kısmi tanımlama resmî YZ tablolarına uygulanmamıştır (AS2).'],
        ],
        not_=f'Not: Kodlanmış {len(KODLAMA)} çalışmanın tamamı ve tema atamaları Ek Tablo 3’tedir. Birden fazla temaya atanan çalışmalar birincil temalarında yer almaktadır.',
        kaynak='Kaynak: Yazar tarafından kodlanmıştır.',
        genislik=[2.0, 2.7, 2.4, 2.4, 2.5])

    # ---------------- Tablo 2
    a168, a167 = Tp['buyukluk_168'], Tp['buyukluk_167_tur']
    yas, yer = Tp['yas_168'], Tp['yerlesim_168']
    sb, sbt, kb, bs = G['son_basamak'], G['son_basamak_tum'], G['kalite_bilgi'], G['bastirma']
    yuz = lambda w: ', '.join(v(100 * x) for x in w[:-1]) + ' ve ' + v(100 * w[-1])
    T['T2'] = dict(
        baslik='Tablo 2. Veri Setinin Özgünlük ve Güvenilirlik Sınamaları',
        sutun=['Grup', 'Sınama', 'Ölçüt', 'Sonuç', 'Yorum'],
        satir=[
            ['Kaynak özgünlüğü', '1. Arşivlerin SHA-256 özeti', 'Kurum sunucusundan yeniden indirilen dosyayla eşlik', 'İki arşiv bayt düzeyinde eş', 'Dosyalar resmî yayımın kendisidir'],
            ['', '2. DOI ve üst veri', 'DataCite kaydı, yayım tarihi, lisans', '10.25318 önekli iki DOI, 27.05.2026, açık lisans', 'Kaynak kalıcı tanımlayıcıyla doğrulanmıştır'],
            ['Yapısal bütünlük', '3. Hücre ve koordinat yapısı', 'Tekil vektör ve koordinat', f'{bin_(G["hucre_168"])} ve {bin_(G["hucre_167"])} hücre, yinelenen koordinat yok', 'Tablo yapısı resmî küp şemasıyla aynıdır'],
            ['', '4. Aralık denetimi', 'Tüm oranlar 0-100 içinde', f'{G["aralik_disi"]} aralık dışı hücre', 'Kayıt hatası yoktur'],
            ['Aktarım bütünlüğü', '5. Q33 evet ve hayır toplamı', 'Toplam = 100', f'{G["evet_hayir_n"]} çift, en büyük sapma {v(G["evet_hayir_sapma_max"])}',
             'Hayır oranı kurumca tamamlayıcı olarak türetildiği için sınama dosya aktarımını doğrulamaktadır'],
            ['Mantıksal tutarlılık', '6. Q34 seçenekleri ve “hiçbiri” kısıtı', 'Her seçenek ≤ 100 − N', f'{bin_(G["tutarlilik_sinama"])} karşılaştırma, {G["tutarlilik_ihlal"]} ihlal', 'Çoklu yanıt mantığı korunmaktadır'],
            ['Toplulaştırma tutarlılığı', '7. Büyüklük ağırlıklarının iki tablodan kestirimi', 'İki kestirimin yakınlığı ve dış öngörü',
             f'YZ kullanan işyeri ağırlıkları (1-4, 5-19, 20-99, 100+): 1168 tablosundan %{yuz(a168["agirlik"])}, 1167 tür maddelerinden %{yuz(a167["agirlik"])}. '
             f'En büyük fark {v(100*Tp["agirlik_farki_max"],2)} puan. Ulusal değer öngörüsünde RMSE {v(a168["rmse"],3)} ve {v(a167["rmse"],3)} puan. '
             f'Tüm işyerleri ağırlıkları %{yuz(Tp["isyeri_agirligi"])}, öngörülen U %{v(Tp["U_ongoru"],2)}, yayımlanan %{v(Tp["U_yayimli"])}. Yaş ve yerleşim RMSE {v(yas[1],3)} ve {v(yer[1],3)} puan',
             'Bağımsız tablolar ortak nüfus ağırlıklarına dayanmaktadır'],
            ['İstatistiksel izler', '8. Son basamak dağılımı', 'Tekdüzelik, χ²(9)',
             f'Bağımsız tahminler (n = {bin_(sb["n"])}): χ² = {v(sb["ki_kare"],2)}, p = {p3(sb["p"])}, V = {o(sb["cramer_v"],3)}. Tüm hücreler (n = {bin_(sbt["n"])}): χ² = {v(sbt["ki_kare"],2)}, p = {p3(sbt["p"])}',
             'Sapma türetilmiş hücrelerden kaynaklanmaktadır'],
            ['', '9. Kalite harfi ile belirsizlik eşleşmesi ve bastırma', 'Spearman ρ (kalite harfi ile √(π(1 − π))), F payı',
             f'ρ = {o(kb["rho"],2)} (n = {bin_(kb["n"])}), kesit içi ortalama ρ = {o(kb["alan_ici_rho_ort"],2)}, {kb["alan_sayisi"]} kesitin %{v(100*kb["alan_ici_pozitif_pay"])} kadarı pozitif. F payı Kanada %{v(100*bs["kanada_F_orani"])}, il %{v(100*bs["il_F_orani"])}',
             'Harfler gerçek örnekleme hatasını izlemekte, bastırma küçük hücrelerde yoğunlaşmaktadır'],
        ],
        not_='Not: RMSE hata kareleri ortalamasının kareköküdür. Kesit, tek bölümleme içindeki hücre grubudur. π yayımlanmış oranın 0-1 ölçeğindeki değeridir. '
             '1167 tür maddelerinin paydası YZ kullanan işyerleri olduğu için tüm işyerleri ağırlığı, YZ kullanan işyeri ağırlığının U’ya bölünüp yeniden ölçeklenmesiyle elde edilmiştir. '
             'Sınama 5 YZ kullanımı tablosuna, sınama 6 eğitim ve değişiklik tablosuna, diğer sınamalar iki tabloya birlikte dayanmaktadır.',
        kaynak='Kaynak: Statistics Canada (2026a, 2026b) tablolarından yazar tarafından hesaplanmıştır.',
        genislik=[1.8, 2.4, 2.1, 3.3, 2.4])

    # ---------------- Tablo 3
    T['T3'] = dict(
        baslik='Tablo 3. Araştırma Soruları, Hipotezler ve Analiz Planı',
        sutun=['Soru ve hipotez', 'Gösterge', 'Formül', 'Sınama ve belirsizlik', 'Seçim gerekçesi'],
        satir=[
            ['AS1, H1', 'Çalışan ve üst yönetici eğitimi farkı', 'D = E − M',
             'Tek yönlü z: D/√(SE(E)² + SE(M)² − 2φmin·SE(E)·SE(M)) sınırla tutarlı, D/√(SE(E)² + SE(M)²) bağımsız, D/(SE(E) + SE(M)) dış uç. Holm düzeltmesi, benzetimde P(E > M)',
             'Kovaryans yayımlanmadığı için sınırla tutarlı korelasyon ve iki karşılaştırma durumu birlikte sunulmuştur'],
            ['AS2, H2', 'Ortak eğitim oranı J', 'L = max(0, E + M + N − 100), H = min(E, M), L₀ = max(0, E + M − 100), bağımsızlık karşılaştırması E·M/100',
             'Sıralama ölçütü L(b) > H(k), Imbens-Manski güven aralığı, ayrışma eşiği k*, dört senaryolu benzetim, stres sınaması', 'Bağımlılık varsayımı gerektirmeyen keskin sınırlar'],
            ['AS3, H3', 'Tüm işyerleri içindeki ortak eğitim payının ölçek oranı', 'ln(Pay(b)/Pay(k)) = ln(U(b)/U(k)) + ln(J(b)/J(k))',
             'Ölçüt: L(b)/H(k) > U(b)/U(k). Rol bileşeni payı ln(L(b)/H(k)) ÷ ln(U(b)L(b)/(U(k)H(k))), benzetimde ölçütün karşılanma olasılığı',
             'Ölçek farkında rol kapsamı katkısını YZ erişimi katkısıyla karşılaştırır'],
            ['Duyarlılık', 'Alt grup ve il yinelemeleri', 'Aynı formüller', 'Kalite sınıfına göre gruplanmış yineleme, 26 alt grupta Holm düzeltmesi, sektörde Spearman ρ', 'Toplulaştırılmış veride kontrol değişkeni işlevi görür'],
        ],
        not_='Not: SE, kalite harfinin üst sınırına eşit standart hata tavanıdır. φmin, J = L durumunda E ve M göstergeleri arasındaki işyeri düzeyi korelasyondur. '
             'b büyük, k küçük sınıfı belirtmektedir. Pay = U·J/100 tüm işyerleri içindeki ortak eğitim payıdır.',
        kaynak='Kaynak: Yazar tarafından hazırlanmıştır.',
        genislik=[1.6, 2.2, 2.8, 3.2, 2.2])

    # ---------------- Tablo 4
    satir = []
    for g in ['Kanada geneli', '1-4', '5-19', '20-99', '100+']:
        a = A[g]
        satir.append([g, f'{v(a["U"])} {a["qU"]}', f'{v(a["E"])} {a["qE"]}', f'{v(a["M"])} {a["qM"]}', f'{v(a["N"])} {a["qN"]}', v(a['D']),
                      f'{v(a["z_bag"],2)} ({p3(a["p_bag"])})', f'{v(a["z_tut"],2)} ({p3(a["p_tut"])})', v(a['J_bag'], 1),
                      f'{v(a["L0"])}', f'{v(a["L"])}-{v(a["H"])}', f'{v(a["PL"],2)}-{v(a["PH"],2)}'])
    T['T4'] = dict(
        baslik='Tablo 4. İşyeri Büyüklüğüne Göre Yapay Zekâ Kullanımı, Eğitim ve Ortak Eğitim Sınırları (%)',
        sutun=['Sınıf', 'U', 'E', 'M', 'N', 'E − M', 'z bağımsız (p)', 'z sınırla tutarlı (p)', 'E·M/100', 'L₀', '[L, H]', 'Tüm işyerleri içinde pay'],
        satir=satir,
        not_='Not: Harfler kalite sınıfıdır. U tüm işyerleri, E, M ve N YZ kullanan işyerleri içindeki orandır. L₀ “hiçbiri” bilgisi dışarıda bırakılmış alt sınırdır. '
             'E·M/100, iki eğitim kararı işyerleri arasında bağımsız olsaydı beklenecek ortak orandır. Sınırla tutarlı z, J = L durumundaki göstergeler arası korelasyonu (φmin) kullanmaktadır. '
             f'Holm düzeltmeli p (1-4, 5-19, 20-99, 100+), bağımsız: {", ".join(p3(x) for x in R["H1_holm_bag"])}, sınırla tutarlı: {", ".join(p3(x) for x in R["H1_holm_tut"])}. '
             'Holm düzeltmesi yuvarlanmamış p değerleriyle hesaplanmıştır.',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U Statistics Canada (2026a) tablosundandır.',
        genislik=[1.1, 0.87, 0.87, 0.87, 0.87, 0.7, 1.16, 1.16, 1.14, 0.65, 1.17, 1.44])

    # ---------------- Tablo 5
    PE = [m[k] for m in mc for k in m if k.startswith('P_E_buyuk')]
    C = {(c['buyuk'], c['kucuk']): c for c in R['H2_ciftler']}
    ST = {(s['buyuk'], s['kucuk'], s['kat']): s for s in R['stres']}
    c14, c519 = C[('100+', '1-4')], C[('100+', '5-19')]
    s1, s2 = ST[('100+', '1-4', 1.0)], ST[('100+', '1-4', 1.96)]
    k_diger = max(c['k_esik'] for c in R['H2_ciftler'] if not c['im_sirali'])
    tanimli = sum(c['tanimli'] for c in R['H2_ciftler'])
    holm_anl = [g for g, p in zip(['1-4', '5-19', '20-99', '100+'], R['H1_holm_tut']) if p < 0.05]
    pr = lambda b, k, tur='sira': f'{o(lo(f"P_{tur}_{b}_{k}"),3)} ile {o(hi(f"P_{tur}_{b}_{k}"),3)}'
    T['T5'] = dict(
        baslik='Tablo 5. Hipotez Kararlarının Katmanlara Göre Özeti',
        sutun=['Hipotez', 'Yayımlanmış tahminler', 'Tavan standart hatayla sınama', 'Benzetim (dört senaryo)', 'Stres ve yineleme', 'Hipotez sonucu'],
        satir=[
            ['H1: E > M', f'Ulusal fark {v(A["Kanada geneli"]["D"])} puan, dört sınıfta pozitif ({v(min(A[g]["D"] for g in ["1-4","5-19","20-99","100+"]))}-{v(max(A[g]["D"] for g in ["1-4","5-19","20-99","100+"]))})',
             f'Ulusal {pe(A["Kanada geneli"]["p_tut"])} (sınırla tutarlı). Holm sonrası {" ve ".join(holm_anl)} sınıflarında {pe(min(R["H1_holm_tut"]))}, 1-4 ve 20-99 sınıflarında anlamsız',
             f'P(E > M) {o(min(PE),3)} ile {o(max(PE),3)}',
             f'{het["tam"]} alt grubun {het["E_buyuk_M"]} tanesinde, {il["E_M_n"]} il hücresinin {il["E_gt_M"]} tanesinde aynı yön. Holm sonrası {len(het["E_anlamli_holm"])} alt grupta anlamlı',
             'Kısmen desteklenmiştir'],
            ['H2: Ortak eğitim ölçekle artar', f'6 çiftin {tanimli} tanesinde tanımlı sıralama, alt sınırlar monoton',
             f'Imbens-Manski aralıkları 100+ sınıfını 1-4 ve 5-19 sınıflarından ayırmaktadır (k* = {v(c14["k_esik"],2)} ve {v(c519["k_esik"],2)}), diğer çiftlerde k* ≤ {v(k_diger,2)}',
             f'P(L100+ > H1-4) {pr("100+","1-4")}, P(L100+ > H5-19) {pr("100+","5-19")}, P(L100+ > H20-99) {pr("100+","20-99")}',
             f'100+ ile 1-4 çifti, sınırla tutarlı SE: 1× {v(s1["mesafe_tut"])} puan, 1,96× {v(s2["mesafe_tut"])} puan (dış uçta {v(s1["mesafe_dis"])} ve {v(s2["mesafe_dis"])}). {il["cift"]} il çiftinin {il["cift_tanimli"]} tanesinde sıra',
             'Kısmen desteklenmiştir'],
            ['H3: Rol kapsamı oranı > YZ kullanım oranı', f'6 çiftin {H3["destek_sayisi"]} tanesinde ölçüt karşılanmaktadır. 100+ ile 5-19: U oranı {v(c519["U_oran"],2)}, J oranı ≥ {v(math.floor(c519["J_oran_min"]*100)/100,2)}, pay oranı ≥ {v(math.floor(c519["pay_oran_min"]*100)/100,2)}',
             f'Rol bileşeni payı ≥ {o(math.floor(c519["rol_bileseni_payi_min"]*100)/100,2)} (100+ ile 5-19) ve ≥ {o(math.floor(c14["rol_bileseni_payi_min"]*100)/100,2)} (100+ ile 1-4)',
             f'Ölçütün karşılanma olasılığı 100+ ile 1-4 çiftinde {pr("100+","1-4","H3")}, 100+ ile 5-19 çiftinde {pr("100+","5-19","H3")}, 20-99 ile 1-4 çiftinde {pr("20-99","1-4","H3")}',
             f'5-19 ile 20-99 çiftinde ölçüt karşılanmamaktadır, 100+ ile 20-99 çiftinde olasılık {pr("100+","20-99","H3")}',
             'Kısmen desteklenmiştir'],
        ],
        not_='Not: k*, Imbens-Manski aralıklarının çifti ayırdığı en büyük ortak standart hata ölçeğidir. Benzetim aralıkları dört senaryonun en küçük ve en büyük değeridir.',
        kaynak='Kaynak: Yazar tarafından hesaplanmıştır.',
        genislik=[1.6, 2.15, 1.85, 2.0, 2.5, 1.9])

    # ---------------- Ek Tablo 1: sorgular
    sr = list(csv.DictReader(open(os.path.join(KOK, 'literatur', 'sorgu', 'sorgu_sonuclari.csv'), encoding='utf-8')))
    el = {x['doi'].lower(): x for x in csv.DictReader(open(os.path.join(KOK, 'literatur', 'eleme.csv'), encoding='utf-8'))}
    B = lambda x: x == 'True'
    tur2 = lambda kod: kod >= 'S15'
    def gecer(e, ikinci):
        return B(e['baslik_dislama_yok2']) if ikinci else B(e['baslik_dislama_yok'])
    def dahil(e, ikinci):
        if not B(e['dahil']): return False
        if ikinci: return B(e['baslik_dislama_yok2'])
        yalniz1 = all(not tur2(s) for s in e['sorgular'].split(';'))
        return B(e['baslik_dislama_yok']) or yalniz1
    q = OrderedDict()
    for x in sr:
        d = q.setdefault(x['sorgu'], dict(ifade=x['ifade'], toplam=int(x['toplam_kayit']), n=0, konu=0, aday=0, dahil=0))
        d['n'] += 1
        e = el.get(x['doi'].lower()); ik = tur2(x['sorgu'])
        if e:
            d['konu'] += gecer(e, ik); d['aday'] += B(e['aday2'] if ik else e['aday']); d['dahil'] += dahil(e, ik)
    satir = []
    for tur, ad in ((False, 'Tekil toplam, birinci tur (S01-S14)'), (True, 'Tekil toplam, ikinci tur (S15-S18)')):
        for k, d in q.items():
            if tur2(k) == tur:
                satir.append([k, d['ifade'], bin_(d['toplam']), str(d['n']), str(d['konu']), str(d['aday']), str(d['dahil'])])
        ne = [e for e in el.values() if any(tur2(s) == tur for s in e['sorgular'].split(';'))]
        satir.append(['—', ad, '—', str(len(ne)), str(sum(gecer(e, tur) for e in ne)),
                      str(sum(B(e['aday2'] if tur else e['aday']) for e in ne)), str(sum(dahil(e, tur) for e in ne))])
    T['E1'] = dict(
        baslik='Ek Tablo 1. Crossref Sorguları ve Eleme Aşamaları (27 ve 28 Kasım 2026)',
        sutun=['Kod', 'Sorgu ifadesi', 'Crossref eşleşme sayısı', 'Alınan kayıt', 'Başlık elemesini geçen', 'Özeti okunan', 'Ölçütleri karşılayan'],
        satir=satir,
        not_='Not: Birinci tur 27 Kasım, ikinci tur 28 Kasım 2026 tarihinde yapılmıştır. İkinci turun başlık kuralı, birinci tur kuralına YZ terimiyle birlikte geçen sosyal dönüşüm ve eşitsizlik terimlerini eklemektedir. '
             'Bir kayıt birden fazla sorguda görülebildiği için sorgu satırlarının toplamı tekil toplamı aşmaktadır. Birinci turda ölçütleri karşılayan kayıtların ikisi '
             '(10.21733/ibad.833256 ve 10.33707/akuiibfd.1406096) eksik Crossref künyesi nedeniyle kümeye alınmamıştır. Noy ve Zhang (2023) S14 sonucundadır, başlığı kural ifadesini karşılamamakta, özeti deneysel kanıt sunduğu için incelenmiştir. '
             'S16 sorgusuyla kümeye giren iki çalışma S13 sonucunda da yer almakta, birinci tur başlık kuralını karşılamadıkları için ikinci turda sayılmaktadır. '
             f'Dergi arşivi taraması ({sum(r[1]=="Dergi arşivi" for r in KODLAMA)} çalışma) ve hedefli ekleme ({sum(r[1]=="Hedefli" for r in KODLAMA)} çalışma) Ek Tablo 3’te giriş yolu sütunundadır. “—” uygulanmayan hücredir.',
        kaynak='Kaynak: Crossref REST arayüzü üzerinden yazar tarafından derlenmiştir.',
        genislik=[0.8, 4.4, 1.5, 1.1, 1.4, 1.2, 1.6])

    # ---------------- Ek Tablo 2: kodlama formu
    T['E2'] = dict(
        baslik='Ek Tablo 2. Standart Kodlama Formunun Alanları',
        sutun=['Alan', 'Tanım', 'Kodlama kuralı'],
        satir=[
            ['Künye', 'Yazar, yıl, dergi, DOI', 'Crossref kaydından aynen alınır'],
            ['Ülke ve veri', 'Verinin ülkesi ve kaynağı', 'Resmî anket, panel, ilan, deney, kavramsal'],
            ['Analiz birimi', 'Çalışan, işyeri, firma, ülke-sektör', 'Özetteki birim'],
            ['Tasarım', 'Tanımlama stratejisi veya çözümleme türü', 'Deney, farkların farkı, araç değişken, panel, betimsel, derleme'],
            ['YZ ölçüsü', 'Benimseme, yatırım, yoğunluk, araç kullanımı', 'Özetteki tanım'],
            ['Eğitim veya beceri ölçüsü', 'Eğitim, beceri talebi, okuryazarlık', 'Var veya yok, tanımıyla'],
            ['Rol düzeyi', 'Çalışan, yönetici, yönetim kurulu, örgüt', 'Birden fazla rol işaretlenebilir'],
            ['Ölçek bilgisi', 'Firma büyüklüğüne göre sonuç', 'Var, yok veya örnekleme özgü (KOBİ, orta ölçek)'],
            ['Ortak gerçekleşme ölçümü', 'İki olayın tek birimde birlikte ölçülmesi', 'Var veya yok'],
            ['Tema', 'T tamamlayıcılık, R rol düzeyi, Ö ölçek, O ortak gerçekleşmenin ölçümü, S sosyal dönüşüm ve eşitsizlik',
             'Özette temanın değişkenine dair doğrudan sonuç veya kavram varsa atanır, bağımlı değişkenin teması birincildir. R, eğitim, beceri veya YZ etkisinin belirli bir rol katmanında incelendiği çalışmalara atanır'],
            ['Sonuç yönü', 'Tema hipoteziyle yön karşılaştırması', 'Eş yönlü, ters, karma veya yöntemsel (—)'],
            ['Tasarım gücü', 'Yöntemsel güç', '3 nedensel tasarım, 2 büyük ölçekli bağ tahmini, 1 kavramsal veya küçük örneklem, yöntemsel kaynak için —'],
        ],
        kaynak='Kaynak: Yazar tarafından hazırlanmıştır.',
        genislik=[2.6, 4.2, 5.2])

    # ---------------- Ek Tablo 3: kodlanmış çalışmalar
    say = lambda yol: sum(r[1].startswith(yol) for r in KODLAMA)
    T['E3'] = dict(
        baslik=f'Ek Tablo 3. Kodlanmış Kaynak Kümesi ({len(KODLAMA)} Çalışma)',
        sutun=['Çalışma', 'Giriş yolu', 'Ülke ve veri', 'Tasarım', 'Rol düzeyi', 'Ölçek', 'Tema', 'TG', 'Yön'],
        satir=[list(r) for r in KODLAMA],
        not_=f'Not: T tamamlayıcılık, R rol düzeyi, Ö ölçek, O ortak gerçekleşmenin ölçümü, S sosyal dönüşüm ve eşitsizlik. İlk tema birincil temadır. TG tasarım gücüdür, yöntemsel kaynak puanlanmamıştır. '
             f'Giriş yolları: arama {say("Arama")}, hedefli {say("Hedefli")}, dergi arşivi {say("Dergi")} çalışma. Arama satırlarında ayraç içinde sorgu kodu verilmiştir.',
        kaynak='Kaynak: Yazar tarafından kodlanmıştır.',
        genislik=[1.7, 1.1, 1.65, 1.85, 1.65, 1.15, 0.85, 0.6, 1.4])

    # ---------------- Ek Tablo 4: alt gruplar
    satir = []
    for h in R['heterojenlik']:
        ad = TR.get(h['grup'], h['grup'])
        if h['durum'] != 'tam':
            satir.append([BOLUM.get(h['bolum'], h['bolum']), ad] + ['—'] * 9); continue
        hp = h['holm_E'] if h['D'] >= 0 else h['holm_M']
        satir.append([BOLUM.get(h['bolum'], h['bolum']), ad, v(h['U']), v(h['E']), v(h['M']), v(h['N']), v(h['D']), v(h['z_tut'], 2), p3(hp),
                      f'{v(h["L"])}-{v(h["H"])}', h['qE'] + h['qM'] + h['qN'] + h['qU']])
    T['E4'] = dict(
        baslik='Ek Tablo 4. Alt Gruplarda Yinelenen Sonuçlar (%)',
        sutun=['Katman', 'Grup', 'U', 'E', 'M', 'N', 'E − M', 'z sınırla tutarlı', 'Holm p', '[L, H]', 'Kalite (E, M, N, U)'],
        satir=satir,
        not_=f'Not: z, J = L durumundaki göstergeler arası korelasyonla hesaplanmıştır, tek yönlü %5 eşiği 1,645’tir. Holm p, {het["tam"]} alt grupta farkın işaret yönündeki tek yönlü sınamanın düzeltilmiş değeridir. '
             'Gruplar Statistics Canada tablosundaki sıraya göre verilmiştir. “—” girdisi bastırılmış veya yayımlanmamış hücredir. Değerler yarımı yukarı yuvarlanmıştır.',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U Statistics Canada (2026a) tablosundandır.',
        genislik=[1.55, 2.7, 0.7, 0.7, 0.7, 0.7, 0.8, 0.95, 0.85, 1.2, 1.2])

    # ---------------- Ek Tablo 5: il × büyüklük
    satir = []
    for x in R['il_buyukluk']:
        for s in ['1-4', '5-19', '20-99', '100+']:
            c = x.get(s)
            if not c: continue
            satir.append([IL.get(x['il'], x['il']), s, v(c['U']), v(c['E']), v(c['M']), v(c['N']), f'{v(c["L"])}-{v(c["H"])}', c['q'], 'Evet' if c['iyi'] else 'Hayır'])
    bas = [f'{IL.get(b[0], b[0])} ({b[1]} ile {b[2]})' for b in il['basarisiz']]
    T['E5'] = dict(
        baslik='Ek Tablo 5. İl ve Büyüklük Kesişiminde Ortak Eğitim Sınırları (%)',
        sutun=['İl', 'Sınıf', 'U', 'E', 'M', 'N', '[L, H]', 'Kalite (E, M, N, U)', 'Tümü A-C'],
        satir=satir,
        not_=f'Not: Girdileri eksiksiz yayımlanmış {il["tam"]} hücre verilmiştir. Bölgeler (territories) ve girdisi bastırılmış hücreler dışarıda bırakılmıştır. '
             f'Aynı il içindeki {il["cift"]} sınıf çiftinin {il["cift_tanimli"]} tanesinde büyük sınıfın alt sınırı küçük sınıfın üst sınırını aşmaktadır. Sıralanmayan çiftler: {", ".join(bas)}. '
             f'Alberta çiftinde iki sınır da 100+ sınıfında düşüktür, sınırların tam ters sıralandığı çift yoktur. ' + (f'İki hücresi de A-C kalitesinde olan {il["iki_hucre_iyi"]} çift vardır.' if il['iki_hucre_iyi'] else 'İki hücresi de A-C kalitesinde olan çift bulunmamaktadır.'),
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U Statistics Canada (2026a) tablosundandır.',
        genislik=[2.6, 0.9, 0.9, 0.9, 0.9, 0.9, 1.4, 1.6, 1.2])

    # ---------------- Ek Tablo 6: benzetim senaryoları
    ad = {'bagimsiz': 'Bağımsız', 'J_alt': 'J = L', 'J_orta': 'J orta nokta', 'J_ust': 'J = H'}
    sira = ['bagimsiz', 'J_alt', 'J_orta', 'J_ust']
    se = R['monte_carlo']['se_araliklari']
    sat = [['ρ(E, M), 1-4 ile 100+'] + [f'{o(mcd[s]["rho_EM"]["1-4"],2)} ve {o(mcd[s]["rho_EM"]["100+"],2)}' for s in sira],
           ['Kabul oranı, 100+'] + [o(mcd[s]['kabul_orani']['100+'], 3) for s in sira],
           ['Kabul oranı, diğer sınıflarda en düşük'] + [o(min(x for g, x in mcd[s]['kabul_orani'].items() if g != '100+'), 3) for s in sira]]
    for g in ['1-4', '5-19', '20-99', '100+']:
        sat.append([f'P(E > M), {g}'] + [o(mcd[s][f'P_E_buyuk_M_{g}'], 3) for s in sira])
    ciftler = [('100+', '1-4'), ('100+', '5-19'), ('100+', '20-99'), ('20-99', '1-4'), ('20-99', '5-19'), ('5-19', '1-4')]
    for b, k in ciftler:
        sat.append([f'P(L{b} > H{k})'] + [o(mcd[s][f'P_sira_{b}_{k}'], 3) for s in sira])
    for b, k in ciftler[:2]:
        sat.append([f'P(tüm işyerlerinde sıra), {b} ile {k}'] + [o(mcd[s][f'P_nufus_{b}_{k}'], 3) for s in sira])
    for b, k in ciftler:
        sat.append([f'P(H3 ölçütü), {b} ile {k}'] + [o(mcd[s][f'P_H3_{b}_{k}'], 3) for s in sira])
    sat += [['L100+ %5 yüzdeliği'] + [v(mcd[s]['buyuk_L_q05'], 1) for s in sira],
            ['H1-4 %95 yüzdeliği'] + [v(mcd[s]['kucuk_H_q95'], 1) for s in sira]]
    T['E6'] = dict(
        baslik=f'Ek Tablo 6. Benzetim Senaryoları ve Sonuçları ({bin_(R["monte_carlo"]["cekim"])} Çekim, Tohum {R["monte_carlo"]["tohum"]})',
        sutun=['Ölçü'] + [ad[s] for s in sira],
        satir=sat,
        not_='Not: Senaryolar E ve M göstergeleri arasındaki işyeri düzeyi korelasyonu sıfıra veya ortak oranın alt sınırına, sınır orta noktasına ve üst sınırına karşılık gelen değere sabitlemektedir. '
             'N ile E ve M arasındaki korelasyon karşılıklı dışlayıcılıktan türetilmiştir. Çekimler 0-100 aralığı, E + N ≤ 100 ve M + N ≤ 100 kısıtlarıyla reddetme yöntemiyle alınmış, kabul oranı bu kısıtları karşılayan çekimlerin payıdır. '
             'U ayrı çekilmiş ve 0-100 aralığına kırpılmıştır. Standart hatalar her çekimde kalite harfinin aralığından tekdüze çekilmiştir: '
             + ', '.join(f'{h} {v(a_,1)}-{v(b_,1)}' for h, (a_, b_) in se.items()) + '. '
             'Sonuçlar sabit tohumla yeniden üretilebilmektedir. P(tüm işyerlerinde sıra), U·L/100 değerinin büyük sınıfta küçük sınıfın U·H/100 değerini aşma olasılığıdır.',
        kaynak='Kaynak: Yazar tarafından hesaplanmıştır.',
        genislik=[4.0, 2.0, 2.0, 2.0, 2.0])

    # ---------------- Ek Tablo 7: veri seti kartı
    T['E7'] = dict(
        baslik='Ek Tablo 7. Veri Seti Kartı',
        sutun=['Alan', 'Bilgi'],
        satir=[
            ['Ad', 'Canadian Survey on Business Conditions, 2026 yılı ikinci çeyrek. Tablo 33-10-1167-01 (YZ kullanımı ve türleri) ve 33-10-1168-01 (YZ kaynaklı eğitim ve personel değişiklikleri)'],
            ['Kalıcı tanımlayıcı', 'https://doi.org/10.25318/3310116701-eng ve https://doi.org/10.25318/3310116801-eng'],
            ['Sahip ve lisans', 'Statistics Canada, Statistics Canada Açık Lisansı'],
            ['Yayım ve saha dönemi', 'Yayım 27 Mayıs 2026, saha 1 Nisan-6 Mayıs 2026, anket kodu 5318'],
            ['Analiz birimi', 'İşletme veya kuruluş (business or organization). Metinde YZ kullanan birim için işyeri terimi kullanılmaktadır'],
            ['Evren', 'İşletme Kaydında faal, Kanada’da adresi ve çalışanı olan işletme ve kuruluşlar. Elektrik-gaz-su, şirket yönetimi, eğitim hizmetleri, hastaneler, bazı ayakta sağlık hizmetleri, özel haneler ve kamu yönetimi dışarıdadır'],
            ['Örnekleme ve tahmin', 'Coğrafya, sektör, büyüklük ve kent bölgesine göre tabakalı rastgele örneklem, yanıtsızlığa göre yeniden ağırlıklandırma ve kalibrasyon, bağışçı yöntemiyle atama'],
            ['Sorular', 'Q33: Son 12 ayda mal üretirken veya hizmet sunarken YZ kullanımı. Q34: YZ kullanımının neden olduğu değişiklikler (çalışan eğitimi, üst yönetici eğitimi, YZ becerili çalışan alımı, dış danışman, hiçbiri, bilmiyorum), çoklu yanıt'],
            ['Değişkenler', 'U (Q33 evet), E, M, N (Q34 seçenekleri). E, M ve N’nin paydası YZ kullanan işyerleridir. Alım (A) ve danışman (C) seçenekleri sınırların keskinlik denetiminde kullanılmıştır'],
            ['Büyüklük sınıfı', 'Çalışan sayısı T4 ücret bildirimi alan çalışanları kapsamaktadır. İşletme sahipleri, sözleşmeli çalışanlar ve T4 almayan diğer personel sayıma dahil edilmemektedir (tablo dipnotu 4)'],
            ['Kalite kuralı', 'Standart hataya göre A < 2,5, B < 5, C < 7,5, D < 10, E < 15 puan, F yayımlanmaz'],
            ['Hücre sayısı', f'{bin_(G["hucre_167"])} (1167) ve {bin_(G["hucre_168"])} (1168), yayımlanmış {bin_(G["yayimli_167"])} ve {bin_(G["yayimli_168"])}'],
            ['Arşiv özetleri (SHA-256)', '33101167-eng.zip 15e6da16…, 33101168-eng.zip e09bcecd… (tam özetler depodadır)'],
            ['Sentetik veri sınaması', 'Dokuz sınamanın tamamı geçilmiştir (Tablo 2). Veri asıl analiz verisidir'],
            ['Bilinen sınırlar', '“Bilmiyorum” oranı (DK) yayımlanmamıştır. DK > 0 olduğunda L = max(0, E + M − (100 − N − DK)) daha yüksek olacağından yayımlanmış L temkinli bir alt sınırdır. Kesin standart hatalar ve mikro veri erişime kapalıdır'],
            ['Önceki kullanım', 'Crossref taramasında tabloları kullanan yayın belirlenmemiştir'],
        ],
        kaynak='Kaynak: Statistics Canada (2026b) üst verisinden yazar tarafından derlenmiştir. YZ kullanımı tablosunun üst verisi Statistics Canada (2026a) kaydındadır.',
        genislik=[3.0, 9.0])
    for k in T:
        T[k].setdefault('not_', '')
        T[k]['not'] = (T[k]['not_'] + ' ' if T[k]['not_'] else '') + T[k]['kaynak']
    return T


if __name__ == '__main__':
    import sys
    R = json.load(open(os.path.join(sys.argv[1], 'sonuclar.json'), encoding='utf-8'))
    for k, t in tum(R).items():
        print('==', t['baslik']); print(' | '.join(t['sutun']))
        for r in t['satir']: print(' | '.join(x.replace('\n', '; ') for x in r))
        print(t['not'])
