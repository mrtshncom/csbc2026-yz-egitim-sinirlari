"""Makale tabloları (Tablo 1-5) ve ek tablolar (Ek Tablo 1-7). Sayılar sonuclar.json ve literatür dosyalarından okunur."""
import json, os, csv
from collections import OrderedDict

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def v(x, d=1):
    s = f'{abs(x):.{d}f}'.replace('.', ',')
    return ('−' if x < 0 and round(abs(x), d) != 0 else '') + s


def o(x, d=3):
    """Birden büyük olamayan değerler (olasılık, ρ, V): baştaki sıfır yazılmaz."""
    if x >= 1 - 0.5 * 10 ** -d: return '> ,' + '9' * d
    s = f'{abs(x):.{d}f}'.replace('0.', ',', 1)
    return ('−' if x < 0 else '') + s


def p3(p):
    return '< ,001' if p < 0.001 else f'{p:.3f}'.replace('0.', ',', 1)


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
    ('Noy ve Zhang (2023)', 'Arama', '453 profesyonel', 'Deney', 'Çalışan', 'Yok', 'R', '3', 'Eş yönlü'),
    ('Humlum ve Vestergaard (2025)', 'Hedefli', 'Danimarka, 18.000 çalışan', 'Anket ve kayıt verisi', 'Çalışan', 'Yok', 'R', '2', 'Eş yönlü'),
    ('OECD (2023)', 'Hedefli', '7 ülke, işveren ve çalışan anketi', 'Anket', 'Çalışan ve işveren', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Muehlemann (2025)', 'Arama', 'Almanya, işyeri paneli', 'Farkların farkı', 'Çırak ve çalışan', 'Yok', 'T, R', '3', 'Karma'),
    ('Alekseeva vd. (2026)', 'Arama', 'ABD, iş ilanları', 'Panel bağ tahmini', 'Yönetici', 'Yok', 'R', '2', 'Eş yönlü'),
    ('Li ve Liu (2026)', 'Arama', 'Kanada, resmî firma anketi', 'Farkların farkı ve bağ tahmini', 'Firma', 'Var', 'T, Ö', '2', 'Eş yönlü'),
    ('Brey ve van der Marel (2024)', 'Arama', 'Avrupa, ülke-sektör hücreleri', 'Bağ tahmini', 'Üniversite mezunu çalışan', 'Yok', 'T', '2', 'Eş yönlü'),
    ('Zhong vd. (2026)', 'Arama', 'Çin, 1.404 halka açık şirket', 'Sabit etkiler paneli', 'Üst yönetim ekibi', 'Yok', 'R', '2', 'Karma'),
    ('Štetka vd. (2026)', 'Arama', 'Slovakya, 693 firma', 'İki değişkenli probit', 'Firma', 'Yok', 'O', '2', 'Eş yönlü'),
    ('Benlian ve Pinski (2026)', 'Arama', 'Kavramsal araç', 'Kavramsal model', 'Yönetici, orta kademe, personel', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Benlian vd. (2026)', 'Arama', 'Kavramsal aşama modeli', 'Kavramsal model', 'Yönetici', 'Yok', 'R, T', '1', 'Eş yönlü'),
    ('Tipurić vd. (2026)', 'Arama', '26 kişilik pilot örneklem', 'Küçük örneklem', 'Yönetim kurulu ve üst yönetici', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Soulami vd. (2024)', 'Arama', '92 ve 25 makale', 'Bibliyometrik ve sistematik derleme', 'Çalışan', 'KOBİ eksikliği', 'Ö, R', '1', 'Eş yönlü'),
    ('Cross ve Manski (2002)', 'Hedefli', 'Yöntemsel', 'Kısmi tanımlama', 'Yok', 'Yok', 'O', '—', 'Yöntemsel'),
    ('Yıldız (2025)', 'Dergi arşivi', 'Türkçe literatür', 'Anlatı derlemesi', 'İnsan kaynakları', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Turan (2026)', 'Dergi arşivi', 'Türkiye, 203 KOBİ yöneticisi', 'PLS-YEM ve bulanık küme analizi', 'Üst yönetim', 'KOBİ', 'T, R, Ö', '2', 'Eş yönlü'),
    ('Akbaş ve Altunışık (2025)', 'Dergi arşivi', 'Uluslararası kurum yayınları', 'İkincil belge çözümlemesi', 'Çalışan yetkinliği', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Yavuz (2026)', 'Dergi arşivi', 'Web of Science, 38 çalışma', 'Bibliyometrik', 'Örgüt', 'Yok', 'T', '1', 'Eş yönlü'),
    ('Çeliker ve Gürsoy (2025)', 'Arama', 'Web of Science, 236 yayın', 'Bibliyometrik', 'İnsan kaynakları', 'Yok', 'R', '1', 'Eş yönlü'),
    ('Sağbaş ve Kılınç (2024)', 'Arama', 'Uluslararası yayınlar', 'Bibliyometrik', 'İşletme yönetimi', 'Yok', 'T', '1', 'Eş yönlü'),
]


def tum(R):
    A = {a['grup']: a for a in R['ana']}
    G = R['guvenilirlik']; Tp = G['toplulastirma']
    mc = R['monte_carlo']['senaryolar']; mcd = {m['senaryo']: m for m in mc}
    lo = lambda k: min(m[k] for m in mc); hi = lambda k: max(m[k] for m in mc)
    H3 = R['H3']; st1, st2 = R['stres']; il = R['il_ozet']; het = R['het_ozet']
    T = OrderedDict()
    K = 'Kaynak: '

    # ---------------- Tablo 1
    T['T1'] = dict(
        baslik='Tablo 1. Literatürün Tematik Sentezi ve Araştırma Boşlukları',
        sutun=['Tema ve türetim', 'Temsilî çalışmalar', 'Ortak sonuç', 'Ters veya karma sonuç', 'Boşluk ve soru'],
        satir=[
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
             'Kullanım ve eğitimdeki ölçek farklarının birikimi hesaplanmamıştır (AS3).'],
            ['Ortak gerçekleşmenin ölçümü (tümevarım)', 'Štetka vd. (2026)\nCross ve Manski (2002)',
             'Ortak gerçekleşme mikro veriyle doğrudan veya marjinallerden sınırlarla elde edilebilmektedir.',
             'Ters sonuç belirlenmemiştir.',
             'Kısmi tanımlama resmî YZ tablolarına uygulanmamıştır (AS2).'],
        ],
        not_='Not: Kodlanmış 35 çalışmanın tamamı ve tema atamaları Ek Tablo 3’tedir. Birden fazla temaya atanan çalışmalar birincil temalarında yer almaktadır.',
        kaynak='Kaynak: Yazar tarafından kodlanmıştır.',
        genislik=[2.1, 3.0, 2.5, 2.6, 1.8])

    # ---------------- Tablo 2
    a168, a167 = Tp['buyukluk_168'], Tp['buyukluk_167_tur']
    yas, yer = Tp['yas_168'], Tp['yerlesim_168']
    sb, sbt, kb, bs = G['son_basamak'], G['son_basamak_tum'], G['kalite_bilgi'], G['bastirma']
    T['T2'] = dict(
        baslik='Tablo 2. Veri Setinin Özgünlük ve Güvenilirlik Sınamaları',
        sutun=['Grup', 'Sınama', 'Ölçüt', 'Sonuç', 'Yorum'],
        satir=[
            ['Kaynak özgünlüğü', '1. Arşivlerin SHA-256 özeti', 'Kurum sunucusundan yeniden indirilen dosyayla eşlik', 'İki arşiv bayt düzeyinde eş', 'Dosyalar resmî yayımın kendisidir'],
            ['', '2. DOI ve üst veri', 'DataCite kaydı, yayım tarihi, lisans', '10.25318 önekli iki DOI, 27.05.2026, açık lisans', 'Kaynak kalıcı tanımlayıcıyla doğrulanmıştır'],
            ['Yapısal bütünlük', '3. Hücre ve koordinat yapısı', 'Tekil vektör ve koordinat', f'{bin_(G["hucre_168"])} ve {bin_(G["hucre_167"])} hücre, yinelenen koordinat yok', 'Tablo yapısı resmî küp şemasıyla aynıdır'],
            ['', '4. Aralık denetimi', 'Tüm oranlar 0-100 içinde', f'{G["aralik_disi"]} aralık dışı hücre', 'Kayıt hatası yoktur'],
            ['Mantıksal tutarlılık', '5. Evet ve hayır toplamı', 'Toplam = 100', f'{G["evet_hayir_n"]} çift, en büyük sapma {v(G["evet_hayir_sapma_max"])}', 'Tamamlayıcı yanıtlar eşleşmektedir'],
            ['', '6. Seçenek ve “hiçbiri” kısıtı', 'Her seçenek ≤ 100 − N', f'{bin_(G["tutarlilik_sinama"])} karşılaştırma, {G["tutarlilik_ihlal"]} ihlal', 'Çoklu yanıt mantığı korunmaktadır'],
            ['Toplulaştırma tutarlılığı', '7. Büyüklük ağırlıklarının iki tablodan kestirimi', 'İki kestirimin yakınlığı ve dış öngörü',
             f'En büyük fark {v(Tp["agirlik_farki_max"],3)}, RMSE {v(a168["rmse"],3)} ve {v(a167["rmse"],3)}, öngörülen U %{v(Tp["U_ongoru"],2)}, yayımlanan %{v(Tp["U_yayimli"])}, yaş ve yerleşim RMSE {v(yas[1],3)} ve {v(yer[1],3)}',
             'Bağımsız tablolar ortak nüfus ağırlıklarına dayanmaktadır'],
            ['İstatistiksel izler', '8. Son basamak dağılımı', 'Tekdüzelik, χ²(9)',
             f'Bağımsız tahminler: χ² = {v(sb["ki_kare"],2)}, p = {p3(sb["p"])}, V = {o(sb["cramer_v"],3)}. Tüm hücreler: χ² = {v(sbt["ki_kare"],2)}, p = {p3(sbt["p"])}',
             'Sapma türetilmiş hücrelerden kaynaklanmaktadır'],
            ['', '9. Kalite harfi ile belirsizlik eşleşmesi ve bastırma', 'Spearman ρ, F payı',
             f'ρ = {o(kb["rho"],2)} (n = {bin_(kb["n"])}), kesit içi ortalama ρ = {o(kb["alan_ici_rho_ort"],2)}, kesitlerin %{v(100*kb["alan_ici_pozitif_pay"])} kadarı pozitif. F payı Kanada %{v(100*bs["kanada_F_orani"])}, il %{v(100*bs["il_F_orani"])}',
             'Harfler gerçek örnekleme hatasını izlemekte, bastırma küçük hücrelerde yoğunlaşmaktadır'],
        ],
        not_='Not: RMSE hata kareleri ortalamasının kareköküdür. Kesit, tek bölümleme içindeki hücre grubudur.',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U ve toplulaştırma sınamaları Statistics Canada (2026a) tablosuna dayanmaktadır.',
        genislik=[1.7, 2.5, 2.2, 3.4, 2.2])

    # ---------------- Tablo 3
    T['T3'] = dict(
        baslik='Tablo 3. Araştırma Soruları, Hipotezler ve Analiz Planı',
        sutun=['Soru ve hipotez', 'Gösterge', 'Formül', 'Sınama ve belirsizlik', 'Seçim gerekçesi'],
        satir=[
            ['AS1, H1', 'Çalışan ve üst yönetici eğitimi farkı', 'D = E − M',
             'Tek yönlü z: D/√(SE²E + SE²M) ve D/(SEE + SEM), Holm düzeltmesi, benzetimde P(E > M)', 'Kovaryans bilinmediği için iki uç durum birlikte sunulmuştur'],
            ['AS2, H2', 'Ortak eğitim oranı J', 'L = max(0, E + M + N − 100), H = min(E, M), L₀ = max(0, E + M − 100)',
             'Sıralama ölçütü Lbüyük > Hküçük, Imbens-Manski güven aralığı, dört senaryolu benzetim, stres sınaması', 'Bağımlılık varsayımı gerektirmeyen keskin sınırlar'],
            ['AS3, H3', 'Tüm işyerleri içindeki ortak eğitim payı', '[U·L/100, U·H/100]',
             'Ölçüt: (Ub·Lb)/(Uk·Hk) > Ub/Uk, benzetimde koşulun karşılanma olasılığı', 'Kullanım ve eğitim farkının çarpımsal birikimini ölçer'],
            ['Duyarlılık', 'Alt grup ve il yinelemeleri', 'Aynı formüller', 'Kalite sınıfına göre ayrıştırılmış yineleme, sektörde Spearman ρ', 'Toplulaştırılmış veride kontrol değişkeni işlevi görür'],
        ],
        not_='Not: SE, kalite harfinin üst sınırına eşit standart hata tavanıdır. b büyük, k küçük sınıfı belirtmektedir.',
        kaynak='Kaynak: Yazar tarafından hazırlanmıştır.',
        genislik=[1.6, 2.2, 2.8, 3.2, 2.2])

    # ---------------- Tablo 4
    satir = []
    for g in ['Kanada geneli', '1-4', '5-19', '20-99', '100+']:
        a = A[g]
        satir.append([g, f'{v(a["U"])} {a["qU"]}', f'{v(a["E"])} {a["qE"]}', f'{v(a["M"])} {a["qM"]}', f'{v(a["N"])} {a["qN"]}', v(a['D']),
                      f'{v(a["z_bag"],2)} ({p3(a["p_bag"])})', f'{v(a["z_kor"],2)} ({p3(a["p_kor"])})',
                      f'{v(a["L0"])}', f'{v(a["L"])}-{v(a["H"])}', f'{v(a["PL"],2)}-{v(a["PH"],2)}'])
    T['T4'] = dict(
        baslik='Tablo 4. İşyeri Büyüklüğüne Göre Yapay Zekâ Kullanımı, Eğitim ve Ortak Eğitim Sınırları (%)',
        sutun=['Sınıf', 'U', 'E', 'M', 'N', 'E − M', 'z bağımsız (p)', 'z en kötü (p)', 'L₀', 'L-H', 'Tüm işyerlerinde pay'],
        satir=satir,
        not_='Not: Harfler kalite sınıfıdır. U tüm işyerleri, E, M ve N YZ kullanan işyerleri içindeki orandır. L₀ “hiçbiri” bilgisi dışarıda bırakılmış alt sınırdır. '
             f'Holm düzeltmeli p (bağımsız): {", ".join(p3(x) for x in R["H1_holm_bag"])} (1-4, 5-19, 20-99, 100+).',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U ve toplulaştırma sınamaları Statistics Canada (2026a) tablosuna dayanmaktadır.',
        genislik=[1.35, 0.9, 0.9, 0.9, 0.9, 0.75, 1.25, 1.25, 0.75, 1.25, 1.35])

    # ---------------- Tablo 5
    T['T5'] = dict(
        baslik='Tablo 5. Hipotez Kararlarının Katmanlara Göre Özeti',
        sutun=['Hipotez', 'Yayımlanmış tahminler', 'Tavan standart hatayla sınama', 'Benzetim (dört senaryo)', 'Stres ve yineleme', 'Karar'],
        satir=[
            ['H1: E > M', f'Ulusal fark {v(A["Kanada geneli"]["D"])} puan, dört sınıfta pozitif',
             f'Ulusal p = {p3(A["Kanada geneli"]["p_bag"])} ve {p3(A["Kanada geneli"]["p_kor"])}, Holm sonrası sınıflarda p > ,05',
             f'P(E > M) {o(min(min(m[k] for k in m if k.startswith("P_E_buyuk")) for m in mc),3)} ile {o(max(max(m[k] for k in m if k.startswith("P_E_buyuk")) for m in mc),3)}',
             f'{het["tam"]} alt grubun {het["E_buyuk_M"]} tanesinde, {il["E_M_n"]} il hücresinin {il["E_gt_M"]} tanesinde aynı yön',
             'Kısmen kabul'],
            ['H2: Ortak eğitim ölçekle artar', '6 çiftin 5’inde tanımlı sıralama, alt sınırlar monoton',
             'Imbens-Manski aralıkları çiftleri ayıramamaktadır',
             f'P(L100+ > H1-4) {o(lo("P_sira_100_1_4"),3)} ile {o(hi("P_sira_100_1_4"),3)}, P(L100+ > H5-19) {o(lo("P_sira_100_5_19"),3)} ile {o(hi("P_sira_100_5_19"),3)}',
             f'Stres 1×: {v(st1["mesafe"])} puan, 1,96×: {v(st2["mesafe"])} puan, {il["karsilastirma"]} il çiftinin {il["tanimli_sira"]} tanesinde sıra',
             'Kısmen kabul'],
            ['H3: Ortak pay oranı > kullanım oranı', f'U oranı {v(H3["U_oran"],2)}, ortak pay oranı ≥ {v(H3["ortak_oran_min"],2)}',
             'Uygulanmamıştır (oran ölçütü)',
             f'Koşulun karşılanma olasılığı {o(lo("P_H3"),3)} ile {o(hi("P_H3"),3)}',
             f'20-99 sınıfında U oranı {v(A["20-99"]["U_oran_1_4"],2)}, ortak pay oranı ≥ {v(A["20-99"]["ortak_oran_min_1_4"],2)}',
             'Kabul'],
        ],
        kaynak='Kaynak: Yazar tarafından hesaplanmıştır.',
        genislik=[1.9, 2.2, 2.2, 2.3, 2.3, 1.1])

    # ---------------- Ek Tablo 1: sorgular
    sr = list(csv.DictReader(open(os.path.join(KOK, 'literatur', 'sorgu', 'sorgu_sonuclari.csv'), encoding='utf-8')))
    el = {x['doi'].lower(): x for x in csv.DictReader(open(os.path.join(KOK, 'literatur', 'eleme.csv'), encoding='utf-8'))}
    q = OrderedDict()
    for x in sr:
        d = q.setdefault(x['sorgu'], dict(ifade=x['ifade'], toplam=int(x['toplam_kayit']), n=0, konu=0, aday=0, dahil=0))
        d['n'] += 1
        e = el.get(x['doi'].lower())
        if e:
            d['konu'] += e['baslik_konu'] == 'True' and e['baslik_dislama_yok'] == 'True'
            d['aday'] += e['aday'] == 'True'; d['dahil'] += e['dahil'] == 'True'
    satir = [[k, d['ifade'], bin_(d['toplam']), str(d['n']), str(d['konu']), str(d['aday']), str(d['dahil'])] for k, d in q.items()]
    ne = list(el.values())
    satir.append(['', 'Tekil toplam', '', str(len(ne)), str(sum(x['baslik_konu'] == 'True' and x['baslik_dislama_yok'] == 'True' for x in ne)),
                  str(sum(x['aday'] == 'True' for x in ne)), str(sum(x['dahil'] == 'True' for x in ne))])
    T['E1'] = dict(
        baslik='Ek Tablo 1. Crossref Sorguları ve Eleme Aşamaları (27 Kasım 2026)',
        sutun=['Kod', 'Sorgu ifadesi', 'Crossref eşleşme sayısı', 'Alınan kayıt', 'Başlık elemesini geçen', 'Özeti okunan', 'Ölçütleri karşılayan'],
        satir=satir,
        not_='Not: Sorgu satırlarında bir kayıt birden fazla sorguda görülebildiği için sütun toplamları tekil toplamı aşmaktadır. Ölçütleri karşılayan 15 kaydın ikisi '
             'eksik Crossref künyesi nedeniyle kümeye alınmamıştır. Dergi arşivi taraması (4 çalışma) ve hedefli ekleme (18 çalışma) Ek Tablo 3’te giriş yolu sütunundadır.',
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
            ['Tema', 'T, R, Ö, O', 'Özette temanın değişkenine dair doğrudan sonuç veya kavram varsa atanır, bağımlı değişkenin teması birincildir'],
            ['Sonuç yönü', 'Tema hipoteziyle yön karşılaştırması', 'Eş yönlü, ters, karma'],
            ['Tasarım gücü', 'Yöntemsel güç', '3 nedensel tasarım, 2 büyük ölçekli bağ tahmini, 1 kavramsal veya küçük örneklem'],
        ],
        kaynak='Kaynak: Yazar tarafından hazırlanmıştır.',
        genislik=[2.6, 4.2, 5.2])

    # ---------------- Ek Tablo 3: kodlanmış çalışmalar
    T['E3'] = dict(
        baslik='Ek Tablo 3. Kodlanmış Kaynak Kümesi (35 Çalışma)',
        sutun=['Çalışma', 'Giriş yolu', 'Ülke ve veri', 'Tasarım', 'Rol düzeyi', 'Ölçek', 'Tema', 'TG', 'Yön'],
        satir=[list(r) for r in KODLAMA],
        not_='Not: T tamamlayıcılık, R rol düzeyi, Ö ölçek, O ortak gerçekleşmenin ölçümü. İlk tema birincil temadır. TG tasarım gücüdür, yöntemsel kaynak puanlanmamıştır.',
        kaynak='Kaynak: Yazar tarafından kodlanmıştır.',
        genislik=[2.15, 1.1, 2.0, 1.6, 1.5, 0.9, 0.95, 0.55, 1.25])

    # ---------------- Ek Tablo 4: alt gruplar
    satir = []
    for h in R['heterojenlik']:
        ad = TR.get(h['grup'], h['grup'])
        if h['durum'] != 'tam':
            satir.append([BOLUM.get(h['bolum'], h['bolum']), ad, '', '', '', '', '', '', '', 'Girdi bastırılmış']); continue
        satir.append([BOLUM.get(h['bolum'], h['bolum']), ad, v(h['U']), v(h['E']), v(h['M']), v(h['N']), v(h['D']), v(h['z_kor'], 2),
                      f'{v(h["L"])}-{v(h["H"])}', h['qE'] + h['qM'] + h['qN'] + h['qU']])
    T['E4'] = dict(
        baslik='Ek Tablo 4. Alt Gruplarda Yinelenen Sonuçlar (%)',
        sutun=['Katman', 'Grup', 'U', 'E', 'M', 'N', 'E − M', 'z en kötü', 'L-H', 'Kalite (E, M, N, U)'],
        satir=satir,
        not_='Not: z en kötü kovaryans varsayımıyla hesaplanmıştır, tek yönlü %5 eşiği 1,645’tir.',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U ve toplulaştırma sınamaları Statistics Canada (2026a) tablosuna dayanmaktadır.',
        genislik=[1.6, 3.0, 0.8, 0.8, 0.8, 0.8, 0.8, 0.9, 1.3, 1.2])

    # ---------------- Ek Tablo 5: il × büyüklük
    satir = []
    for x in R['il_buyukluk']:
        for s in ['1-4', '5-19', '20-99', '100+']:
            c = x.get(s)
            if not c: continue
            satir.append([IL.get(x['il'], x['il']), s, v(c['U']), v(c['E']), v(c['M']), v(c['N']), f'{v(c["L"])}-{v(c["H"])}', c['q'], 'Evet' if c['iyi'] else 'Hayır'])
    T['E5'] = dict(
        baslik='Ek Tablo 5. İl ve Büyüklük Kesişiminde Ortak Eğitim Sınırları (%)',
        sutun=['İl', 'Sınıf', 'U', 'E', 'M', 'N', 'L-H', 'Kalite (E, M, N, U)', 'Tümü A-C'],
        satir=satir,
        not_=f'Not: Girdileri eksiksiz yayımlanmış {il["tam"]} hücre verilmiştir. Bölgeler (territories) ve girdisi bastırılmış hücreler dışarıda bırakılmıştır.',
        kaynak='Kaynak: Statistics Canada (2026b) tablosundan yazar tarafından hesaplanmıştır. U ve toplulaştırma sınamaları Statistics Canada (2026a) tablosuna dayanmaktadır.',
        genislik=[2.6, 0.9, 0.9, 0.9, 0.9, 0.9, 1.4, 1.6, 1.2])

    # ---------------- Ek Tablo 6: benzetim senaryoları
    ad = {'bagimsiz': 'Bağımsız', 'pozitif_EM': 'Pozitif E-M', 'ters_EM': 'Ters E-M', 'pozitif_N': 'Pozitif N'}
    sira = ['bagimsiz', 'pozitif_EM', 'ters_EM', 'pozitif_N']
    olc = [('ρ(E, M)', 'rho_EM', 1), ('ρ(N, E ve M)', 'rho_N', 1), ('P(E > M), 1-4', 'P_E_buyuk_M_1-4', 3), ('P(E > M), 5-19', 'P_E_buyuk_M_5-19', 3),
           ('P(E > M), 20-99', 'P_E_buyuk_M_20-99', 3), ('P(E > M), 100+', 'P_E_buyuk_M_100+', 3), ('P(L100+ > H1-4)', 'P_sira_100_1_4', 4),
           ('P(L100+ > H5-19)', 'P_sira_100_5_19', 4), ('P(L20-99 > H1-4)', 'P_sira_20_99_1_4', 3), ('P(L20-99 > H5-19)', 'P_sira_20_99_5_19', 3),
           ('P(tüm işyerlerinde sıra)', 'P_nufus_sira', 4), ('P(H3 koşulu)', 'P_H3', 4), ('L100+ %5 yüzdeliği', 'buyuk_L_q05', 1), ('H1-4 %95 yüzdeliği', 'kucuk_H_q95', 1)]
    T['E6'] = dict(
        baslik=f'Ek Tablo 6. Benzetim Senaryoları ve Sonuçları ({bin_(R["monte_carlo"]["cekim"])} Çekim, Tohum {R["monte_carlo"]["tohum"]})',
        sutun=['Ölçü'] + [ad[s] for s in sira],
        satir=[[ol] + [(o(mcd[s][k], d) if k.startswith('P_') else v(mcd[s][k], d)) for s in sira] for ol, k, d in olc],
        not_='Not: Pozitif N senaryosu H2 ve H3 için en elverişsiz, pozitif E-M senaryosu H1 için en elverişli durumdur. Standart hatalar her çekimde kalite harfinin aralığından tekdüze çekilmiştir.',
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
            ['Evren', 'İşletme Kaydında faal, Kanada’da adresi ve çalışanı olan işyerleri. Elektrik-gaz-su, şirket yönetimi, eğitim hizmetleri, hastaneler, bazı ayakta sağlık hizmetleri, özel haneler ve kamu yönetimi dışarıdadır'],
            ['Örnekleme ve tahmin', 'Coğrafya, sektör, büyüklük ve kent bölgesine göre tabakalı rastgele örneklem, yanıtsızlığa göre yeniden ağırlıklandırma ve kalibrasyon, bağışçı yöntemiyle atama'],
            ['Sorular', 'Q33: Son 12 ayda mal üretirken veya hizmet sunarken YZ kullanımı. Q34: YZ kullanımının neden olduğu değişiklikler (çalışan eğitimi, üst yönetici eğitimi, YZ becerili çalışan alımı, dış danışman, hiçbiri, bilmiyorum), çoklu yanıt'],
            ['Değişkenler', 'U (Q33 evet), E, M, N (Q34 seçenekleri). E, M ve N’nin paydası YZ kullanan işyerleridir'],
            ['Kalite kuralı', 'Standart hataya göre A < 2,5, B < 5, C < 7,5, D < 10, E < 15 puan, F yayımlanmaz'],
            ['Hücre sayısı', f'{bin_(G["hucre_167"])} (1167) ve {bin_(G["hucre_168"])} (1168), yayımlanmış {bin_(G["yayimli_167"])} ve {bin_(G["yayimli_168"])}'],
            ['Arşiv özetleri (SHA-256)', '33101167-eng.zip 15e6da16…, 33101168-eng.zip e09bcecd… (tam özetler depodadır)'],
            ['Sentetik veri sınaması', 'Dokuz sınamanın tamamı geçilmiştir (Tablo 2). Veri asıl analiz verisidir'],
            ['Bilinen sınırlar', '“Bilmiyorum” yayımlanmamıştır, kesin standart hatalar yayımlanmamıştır, mikro veri erişime kapalıdır'],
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
