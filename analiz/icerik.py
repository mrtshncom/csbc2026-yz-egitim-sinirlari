"""Makale metni (Türkçe) ve genişletilmiş özet (İngilizce). Tüm sayılar sonuclar.json dosyasından okunur."""
import json, os, math
from tablolar import v, o, p3, pe, yuv

DEPO = 'https://github.com/mrtshncom/csbc2026-yz-egitim-sinirlari'


def yukle(out):
    return json.load(open(os.path.join(out, 'sonuclar.json'), encoding='utf-8'))


def vp(p):
    """Metin içi p yazımı: '= ,041' veya '< ,001'."""
    s = p3(p)
    return s if s.startswith('<') else '= ' + s


def en(x, d=1):
    r = yuv(x, d)
    return ('−' if x < 0 and r != 0 else '') + f'{r:.{d}f}'


def eo(x, d=3):
    """İngilizce olasılık yazımı."""
    return '> .' + '9' * d if x >= 1 - 0.5 * 10 ** -d else f'{yuv(x, d):.{d}f}'.lstrip('0')


def bn(n):
    return f'{n:,}'.replace(',', '.')


def taban(x, d=2):
    return math.floor(x * 10 ** d + 1e-9) / 10 ** d


def tavan(x, d=2):
    return math.ceil(x * 10 ** d - 1e-9) / 10 ** d


BASLIK_TR = 'SOSYAL DÖNÜŞÜM BAĞLAMINDA YAPAY ZEKÂ KULLANAN İŞYERLERİNDEKİ ROL TEMELLİ EĞİTİM AÇIĞI'
BASLIK_EN = 'THE ROLE-BASED TRAINING GAP IN AI-USING WORKPLACES IN THE CONTEXT OF SOCIAL TRANSFORMATION'
KISA_TR = 'Sosyal Dönüşümde Rol Temelli Eğitim Açığı'
ANAHTAR = 'Yapay zekâ, Sosyal dönüşüm, İşyeri eğitimi, Üst yönetim, Kısmi tanımlama.'
KEYWORDS = 'Artificial intelligence, Social transformation, Workplace training, Top management, Partial identification.'
JEL = 'M53, O33, C14.'


def ortak(R):
    A = {a['grup']: a for a in R['ana']}
    C = {(c['buyuk'], c['kucuk']): c for c in R['H2_ciftler']}
    ST = {(s['buyuk'], s['kucuk'], s['kat']): s for s in R['stres']}
    mc = R['monte_carlo']['senaryolar']
    lo = lambda k: min(m[k] for m in mc)
    hi = lambda k: max(m[k] for m in mc)
    return A, C, ST, mc, lo, hi


def metin(R):
    A, C, ST, mc, lo, hi = ortak(R)
    K, S1, S2, S3, S4 = A['Kanada geneli'], A['1-4'], A['5-19'], A['20-99'], A['100+']
    SIN = [S1, S2, S3, S4]
    G = R['guvenilirlik']; T = G['toplulastirma']; H3 = R['H3']
    mcd = {m['senaryo']: m for m in mc}
    het = R['het_ozet']; il = R['il_ozet']; bi = {b['grup']: b for b in R['bilgi_etkisi']}
    sb = G['son_basamak']; sbt = G['son_basamak_tum']; kb = G['kalite_bilgi']
    ss = R['sektor_spearman']; yv = R['yuvarlama']
    cekim = f'{R["monte_carlo"]["cekim"]:,}'.replace(',', '.')
    c14, c519, c2099_14, c2099_519, c100_2099, c519_14 = (C[('100+', '1-4')], C[('100+', '5-19')], C[('20-99', '1-4')],
                                                          C[('20-99', '5-19')], C[('100+', '20-99')], C[('5-19', '1-4')])
    tanimli = [c for c in R['H2_ciftler'] if c['tanimli']]
    min_mesafe = min(c['mesafe'] for c in tanimli)
    k_diger = max(c['k_esik'] for c in R['H2_ciftler'] if not c['im_sirali'])
    s1, s2 = ST[('100+', '1-4', 1.0)], ST[('100+', '1-4', 1.96)]
    s3, s4 = ST[('100+', '5-19', 1.0)], ST[('100+', '5-19', 1.96)]
    s5, s6 = ST[('20-99', '1-4', 1.0)], ST[('20-99', '1-4', 1.96)]
    PE = [m[k] for m in mc for k in m if k.startswith('P_E_buyuk')]
    holm_anl = [g for g, p in zip(['1-4', '5-19', '20-99', '100+'], R['H1_holm_tut']) if p < 0.05]
    ac_pay = min(a['J_ust_AC'] - a['H'] for a in R['ana'])
    bag_ust = [a['grup'] for a in SIN if a['L'] > a['J_bag']]
    hm = {h['grup']: h for h in R['heterojenlik'] if h['durum'] == 'tam'}
    kent, kir, dig = hm['Urban'], hm['Rural'], hm['Other services (except public administration) [81]']
    saglik, genc, yerli = (hm['Health care and social assistance [62]'], hm['Age of business or organization, 2 years or less'],
                           hm['Majority ownership, First Nations, Métis or Inuit'])
    sira = lambda b, k: f'{o(lo(f"P_sira_{b}_{k}"),3)} ile {o(hi(f"P_sira_{b}_{k}"),3)}'
    ph3 = lambda b, k: f'{o(lo(f"P_H3_{b}_{k}"),3)} ile {o(hi(f"P_H3_{b}_{k}"),3)}'
    kabul = mcd['bagimsiz']['kabul_orani']['100+']
    kabul_diger = min(min(m['kabul_orani'].values()) for m in mc if m['senaryo'] != 'bagimsiz')
    basarisiz_14_519 = sum(1 for b in il['basarisiz'] if b[1] == '1-4' and b[2] == '5-19')
    t1419 = il['tip']['1-4 / 5-19']

    oz = (
        'Yapay zekânın işyerlerine girişi, görevleri yeniden düzenleyen sosyal dönüşümün parçasıdır ve dönüşümün eşitlikçi seyri, yeni bilginin '
        'çalışanlara ve yöneticilere birlikte ulaşmasına bağlanmaktadır. Çalışmanın amacı, yapay zekâ kullanan işyerlerinde çalışan eğitimi ile üst '
        'yönetici eğitiminin yaygınlığını, iki role birden eğitim veren işyerlerinin oranını ve bu oranın tüm işyerleri içindeki karşılığını işyeri '
        'büyüklüğüne göre belirlemektir. Kuramsal dayanak görev temelli dönüşüm, örgütsel tamamlayıcılık, üst kademeler ve özümseme kapasitesi '
        'yaklaşımlarıdır. Veri, Kanada İstatistik Kurumunun 2026 yılı ikinci çeyrek İşletme Koşulları Anketinden yayımlanan iki resmî tablodur. '
        'İki eğitim seçeneği çoklu yanıtlı tek soruda yer aldığı ve ortak dağılım yayımlanmadığı için ortak eğitim oranı kısmi tanımlama yöntemiyle '
        'alt ve üst sınırlar arasında hesaplanmıştır. Sınırlar “hiçbir değişiklik yapılmadı” yanıtıyla daraltılmış, örnekleme belirsizliği kalite '
        'sınıflarından türetilen standart hata tavanları, güven aralıkları, 200 bin çekimli benzetim ve stres sınamalarıyla değerlendirilmiştir. '
        'Veri dosyalarının resmî yayımla bayt düzeyinde eş olduğu ve iç tutarlılık sınamalarını geçtiği belirlenmiştir. '
        f'Yapay zekâ kullanan işyerlerinde çalışan eğitimi %{v(K["E"])}, üst yönetici eğitimi %{v(K["M"])} düzeyindedir ve fark ulusal düzeyde anlamlıdır. '
        'Sahip, yönetici ve çalışan rollerinin çoğu zaman tek kişide birleştiği 1-4 çalışanlı işyerleri ayrı statüde yorumlanmıştır. '
        f'İki role birden eğitim veren işyerlerinin oranı 5-19 çalışanlı işyerlerinde %{v(S2["L"])} ile %{v(S2["H"])}, 100 ve üzeri çalışanlı '
        f'işyerlerinde %{v(S4["L"])} ile %{v(S4["H"])} arasındadır ve sıralama güven aralıkları hesaba katıldığında da korunmaktadır. Aynı iki sınıf '
        f'arasında tüm işyerleri içindeki ortak eğitim payı en az {v(taban(c519["pay_oran_min"]),2)} kat, yapay zekâ kullanımı {v(c519["U_oran"],2)} kat '
        f'farklıdır ve logaritmik farkın en az %{v(100*taban(c519["rol_bileseni_payi_min"]),0)} kadarı eğitimin rollere yayılmasından gelmektedir. '
        'Ölçüt 20-99 ile 5-19 çalışanlı işyerlerinin karşılaştırmasında karşılanmamaktadır. Sonuç, rolleri ayrışmış işyerlerinde dönüşümün '
        'eşitsizlik yüzünün teknolojiye erişimden çok öğrenmenin rollere yayılmasında biriktiğini düşündürmektedir. Çalışmanın katkısı, yapay zekâ '
        'politikalarının başarı ölçütüne rol temelli eğitimin eklenmesini tartışmaya açan sayısal dayanağı sunmaktır.'
    )
    abstract = (
        'The entry of artificial intelligence into workplaces is part of a social transformation that reorganises tasks, and its equity depends on '
        'new knowledge reaching employees and managers together. This study measures, by workplace size, how often artificial intelligence users '
        'train employees and top executives, how many train both roles, and what this joint training means for all workplaces. It draws on '
        'task-based transformation, organisational complementarity, upper echelons and absorptive capacity theory. The data are two official tables '
        'from the second quarter 2026 Canadian Survey on Business Conditions. Because the two training options appear in one multiple-response '
        'question and the joint distribution is not published, the joint training rate is bounded through partial identification. The “no change” '
        'answer narrows the bounds, and sampling uncertainty is handled with standard-error ceilings from the quality grades, confidence intervals, '
        'a 200,000-draw simulation and stress tests. The files match the official release byte for byte. '
        f'Among artificial intelligence users, {en(K["E"])}% train employees and {en(K["M"])}% train top executives. Workplaces with 1-4 employees, where owner, manager and employee are often one person, are interpreted '
        f'separately. The share that trains both roles lies between {en(S2["L"])}% and {en(S2["H"])}% in workplaces with 5-19 employees and between '
        f'{en(S4["L"])}% and {en(S4["H"])}% in those with 100 or more employees, and the ordering holds within confidence intervals. Between the same '
        f'two classes, joint training across all workplaces differs by at least {en(taban(c519["pay_oran_min"]),2)} times, against '
        f'{en(c519["U_oran"],2)} times in artificial intelligence use, and at least {en(100*taban(c519["rol_bileseni_payi_min"]),0)}% of the log gap '
        'comes from training that reaches both roles. The criterion fails between the 20-99 and 5-19 classes. In workplaces with separate roles, '
        'inequality appears to accumulate less in access to the technology than in how learning spreads across roles.'
    )

    B = []
    h1 = lambda t: B.append(('h1', t)); h2 = lambda t: B.append(('h2', t)); h3 = lambda t: B.append(('h3', t)); p = lambda t: B.append(('p', t))

    # ===================================================== 1. GİRİŞ
    h1('1. GİRİŞ')
    p('Yapay zekâ (YZ), işletmelerin mal ürettiği ve hizmet sunduğu akışlara hızla girmektedir. Kanada’da YZ ile mal üreten veya hizmet sunan '
      'işletmelerin payı 2026 yılının ikinci çeyreğinde %19,2 düzeyine ulaşmıştır (Statistics Canada, 2026a). ABD’de iki haftalık anket tahminleri, '
      'işletmelerde YZ kullanım oranının Eylül 2023 ile Şubat 2024 arasında %3,7’den %5,4’e yükseldiğini belirlemiştir (Bonney vd., 2024). '
      'Teknolojinin işyerine girişi, onu işletecek çalışanların ve kullanımını yönlendirecek yöneticilerin yeni beceriler edinmesini gerektirmektedir. '
      'Bilgi teknolojisi yatırımlarının getirisi örgütsel yatırımlarla eşleştiğinde belirginleşmektedir (Brynjolfsson ve Hitt, 2000). Genel amaçlı '
      'teknolojilerin tamamlayıcı ve çoğu zaman görünmeyen yatırımlar istediği de makro düzeyde modellenmiştir (Brynjolfsson vd., 2021). Tamamlayıcı '
      'yatırımların en doğrudan biçimi, işyerinin kendi insan kaynağını eğitmesidir.')
    p('YZ’nin işyerine girişi, toplumsal yapıların yeniden düzenlendiği sosyal dönüşüm sürecinin işyeri düzeyindeki görünümüdür. Otomasyon emeği '
      'bazı görevlerden çıkarırken emeğin üstünlüğe sahip olduğu yeni görevlerin yaratılması emek talebini yeniden artırmaktadır (Acemoglu ve '
      'Restrepo, 2019). Yeni görevler, onları üstlenecek kişilerin öğrenmesini gerektirmektedir. İnternet olgunlaştıkça kullanım biçimlerinin çevrim dışı dünyadaki toplumsal '
      'eşitsizlikleri giderek yansıttığı Hollanda’nın temsilî anket verisiyle belirlenmiştir (van Deursen ve van Dijk, 2014). Erken YZ kullanımının '
      'büyük işletmelerde toplandığı ve “YZ uçurumu” doğabileceği ABD verisiyle belirlenmiştir (McElheran vd., 2024). Yeni bilginin hangi '
      'işyerlerinde hangi rollere ulaştığı, dönüşümün eşitlik boyutunu belirleyen sorudur. Eğitimin de ölçeğe göre ayrışması, YZ’nin toplumsal '
      'sonuçlarını küçük işletmeler aleyhine derinleştirebilecek mekanizmadır.')
    p('Mevcut çalışmalar YZ benimsemesi ile eğitim arasındaki bağı işyeri düzeyinde tek eğitim göstergesiyle incelemektedir. Alman işyeri panelinde '
      'sürekli YZ benimsemesinin eğitim veren işyerlerinde yeni çıraklık sayısındaki artışla eşleştiği ve sürekli eğitim kaynaklarının yüksek '
      'becerili çalışanlara kaydığı belirlenmiştir (Muehlemann, 2025). İş ilanı verisi, YZ yoğunluğu arttıkça yönetici talebinin ve yönetsel beceri '
      'içeriğinin değiştiğini saptamıştır (Alekseeva vd., 2026). İki çizgi çalışanlara ve yöneticilere ayrı ayrı bakmakta, tek işyerinin iki rolü '
      'birden eğitip eğitmediği sorusunu açık bırakmaktadır. Resmî işletme anketleri iki eğitim seçeneğini tek soruda sormakta, ortak dağılımı '
      'yayımlamamaktadır. Ortak oranın bilinmemesi, yayımlanmış marjinal oranlardan çıkarılabilecek bilginin sınırlarını belirleyen yöntem sorunudur.')
    p('Çalışmanın amacı, Kanada’nın 2026 yılı ikinci çeyrek İşletme Koşulları Anketinden (CSBC) yayımlanan iki resmî tabloyu birleştirerek YZ kullanan '
      'işyerlerinde çalışan eğitimi, üst yönetici eğitimi ve iki role birden verilen eğitimin işyeri büyüklüğüne göre yaygınlığını belirlemektir. '
      'Odak soru, YZ kaynaklı sosyal dönüşümde eğitimin üst yönetim katmanına ulaşıp ulaşmadığı ve ulaşmanın işyeri ölçeğine göre nasıl değiştiğidir. '
      'Kanada tabloları, YZ kaynaklı çalışan ve üst yönetici eğitimini resmî istatistikte ayrı seçenekler biçiminde soran ve büyüklük sınıflarına göre '
      'yayımlayan erişilebilir kaynaklardandır. Odak soru üç '
      'araştırma sorusuna (AS) ayrılmıştır.')
    p('*AS1.* YZ kullanan işyerlerinde çalışan eğitimi ile üst yönetici eğitimi oranları arasındaki fark, işyeri büyüklüğüne göre nasıl değişmektedir?')
    p('*AS2.* Tek işyerinin iki role birden eğitim verdiğini bildirme oranının alt ve üst sınırları nelerdir ve sınırlar büyüklük sınıfları arasında sıralanabilmekte midir?')
    p('*AS3.* Büyük ve küçük işyerleri arasında, YZ kullanan ve iki role birden eğitim veren işyerlerinin tüm işyerleri içindeki payında görülen '
      'oranın ne kadarı YZ kullanımındaki farktan, ne kadarı eğitimin rollere yayılmasındaki farktan kaynaklanmaktadır?')
    p('Çalışmanın katkısı dört başlıkta toplanmaktadır. (1) Sosyal dönüşüm ve örgütsel tamamlayıcılık yaklaşımları işyeri içi öğrenmenin rol '
      'kapsamıyla birleştirilmekte, çalışan ve üst yönetici eğitiminin birlikteliği ölçülebilir göstergeye dönüşmektedir. (2) Çoklu yanıtlı resmî '
      'anket sorularında ortak oranın, bağımlılık varsayımı yapılmadan, “hiçbiri” yanıtı bilgisiyle daraltılmış sınırlarla tahmin edilebildiği '
      'sınanmaktadır. (3) Tüm işyerleri düzeyindeki ölçek farkı YZ erişimi ve rol kapsamı bileşenlerine ayrıştırılmakta, eşitsizliğin hangi '
      'bileşende biriktiği nicel düzeyde belirlenmektedir. (4) Veri setinin özgünlüğü ve iç tutarlılığı yeniden üretilebilir sınamalarla '
      'belgelenmekte, kodlar açık depoda paylaşılmaktadır.')
    p('Makalenin devamında sosyal dönüşüm literatürü, kuramsal arka plan ve literatür sentezi sunulmakta, ardından hipotezler türetilmektedir. '
      'Yöntem bölümü literatür tarama protokolünü, veri setini ve kısmi tanımlama yaklaşımını açıklamaktadır. Bulgular araştırma sorularına göre '
      'sıralanmakta, tartışma bölümü sonuçları önceki çalışmalarla karşılaştırmakta ve sonuç bölümü kuramsal, yöntemsel ve uygulamalı çıkarımları '
      'bir araya getirmektedir.')

    h2('1.1. Sosyal Dönüşüm, Yapay Zekâ ve İşyerinde Öğrenme')
    p('Sosyal dönüşüm, hızlı küresel değişim döneminde toplumsal yapıların, kurumların ve ilişkilerin birlikte yeniden biçimlenmesini anlatan '
      'kavramdır. Castles (2010), göç araştırmalarını toplumsal değişimin genel kuramlarına bağlamak için sosyal dönüşümü merkezî kategori biçiminde '
      'önermiş ve dönüşümün farklı toplumsal-mekânsal düzeyler arasındaki karmaşık aracılıklarla işlediğini işgücü dinamikleri örneğiyle tartışmıştır. '
      'YZ’nin toplumsal ilişkileri, normları ve yapıları değiştirebilen ve dönüştürebilen teknoloji olduğu sosyolojik literatür taramasında '
      'tartışılmıştır (Akbaş, 2024). Örgüt düzeyinde dijital dönüşüm, dijital teknolojilerin yarattığı kesintilere örgütlerin değer yaratma yollarını '
      'değiştiren stratejik tepkiler verdiği ve bu sırada yapısal değişimleri ve örgütsel engelleri yönettiği süreç biçiminde tanımlanmıştır (Vial, 2019). '
      'İşyeri, küresel teknoloji değişiminin bireylerin günlük çalışma pratiğine aktarıldığı ara düzeydir. Çalışma, sosyal dönüşümü bu ara düzeyde '
      'izlemektedir.')
    p('Dönüşümün emek piyasasına yansıması görev yapısındaki değişimden geçmektedir. Görev temelli yaklaşıma göre otomasyon, emeğin önceden yaptığı '
      'görevleri sermayeye aktaran yerinden etme etkisi yaratmakta, emeğin üstünlüğe sahip olduğu yeni görevler bu etkiyi dengelemektedir '
      '(Acemoglu ve Restrepo, 2019). Otomasyon rutin ve kodlanabilir görevlerde emeğin yerini alırken problem çözme, uyum ve yaratıcılık isteyen '
      'görevlerde emeği tamamlamakta, son on yıllarda emek piyasasında kutuplaşma görülmüştür (Autor, 2015). Ayrıntılı 702 meslek için bilgisayarlaşma '
      'olasılığını Gauss süreci sınıflandırıcısıyla tahmin eden çalışma, risk altındaki iş sayısını ve riskin ücret ve eğitim düzeyiyle bağını '
      'incelemiştir (Frey ve Osborne, 2017). Büyük dil modellerinin genel amaçlı teknoloji nitelikleri taşıdığı, işlerin yaklaşık %1,8’inde '
      've tamamlayıcı yazılımlar hesaba katıldığında %46’dan biraz fazlasında görevlerin yarısından çoğunun etkilenebileceği hesaplanmıştır '
      '(Eloundou vd., 2024). Görevlerin yeniden paylaşılması, yeni görevleri yürütecek çalışanın ve görev paylaşımına yön verecek yöneticinin '
      'öğrenmesini birlikte gerektirmektedir.')
    p('Eşitlik boyutunda yeni teknolojinin var olan eşitsizlikleri yeniden üretme eğilimi taşıdığı tartışılmaktadır. Ülkeler arası kümeleme ve olasılık '
      'modeli, YZ’nin önceden var olan dijital uçurumu derinleştirme eğiliminde olduğunu ve kişi başına gelir, insani gelişme ve nitelikli işgücü '
      'işsizliğinin ülkenin yükselen veya gelişmiş YZ kümesinde yer alma olasılığını artırdığını hesaplamıştır (Alderete, 2026). Kamu hizmetlerinde algoritmik sistemlerin, tasarlandıkları '
      'toplumsal ortamın eşitsizliklerini yeniden üretebildiği ve kırılgan grupları orantısız biçimde etkilediği üç ülke vakası üzerinden '
      'tartışılmıştır (Çevik, 2026). Türkçe literatürde nitel meta-sentez, dijital eşitsizlikleri görmenin ve algoritmik yönetişimi bu '
      'eşitsizliklerle mücadeleye dayandırmanın, sosyal güvenlik sistemlerinin kapsayıcılığı ve dijital sermayenin erişilebilirliği açısından '
      'belirleyici olduğunu belirlemiştir (Atatanır, 2026). Literatür eşitsizliği ülke, birey ve '
      'kamu hizmeti düzeyinde incelemekte, işyeri içinde öğrenmenin rollere dağılımını izlememektedir. Çalışma, dijital uçurumun örgüt içi biçimini '
      'çalışan ve üst yönetici eğitiminin ölçeğe göre dağılımıyla ölçmeyi amaçlamaktadır.')

    h2('1.2. Kuramsal Arka Plan')
    p('Çalışmanın birinci kuramsal dayanağı örgütsel tamamlayıcılıktır. Tamamlayıcılık yaklaşımına göre birbirinin getirisini artıran örgütsel uygulamalar, '
      'tek tek benimsendiklerinde sınırlı, sistem hâlinde benimsendiklerinde yüksek getiri üretmektedir (Milgrom ve Roberts, 1995). Bilgi '
      'teknolojisi, işyerinin yeniden örgütlenmesi ve yeni ürünlerin eşzamanlı benimsendiği firmalarda nitelikli emek talebinin arttığı firma '
      'düzeyinde belirlenmiştir (Bresnahan vd., 2002). Teknolojik değişimin hızlı olduğu sektörlerde üretim işçilerinin resmî şirket eğitimi alma '
      'olasılığının yüksek olduğu da hesaplanmıştır (Bartel ve Sicherman, 1998). Çalışmada iki rolün tek işyerinde birlikte eğitilmesi roller arası '
      'eğitim birlikteliği diye adlandırılmaktadır. Birliktelik tamamlayıcılığın getirisini kanıtlamamakta, tamamlayıcılığın gerçekleşmesi için '
      'gerekli ön koşulu temsil etmektedir.')
    p('İkinci dayanak üst kademeler kuramıdır. Kurama göre örgütün yön belirleyici tercihleri ve performansı, kısmen üst yöneticilerin özgeçmiş '
      'nitelikleriyle öngörülebilmektedir (Hambrick ve Mason, 1984). Yönetim uygulamalarının firmalar arasında geniş fark sergilediği ve verimlilikle '
      'eşleştiği dört ülkede belirlenmiştir (Bloom ve Van Reenen, 2007). YZ’nin örgütün hangi işlerine ve kaç birimine yerleşeceğine dair tercihleri '
      'üst yönetim yapmaktadır. Üst yönetim ekibinin dijital geçmişi, YZ teknolojisi ile ihracat performansı arasındaki bağı Çin’in halka açık şirket '
      'verisinde artırmaktadır (Zhong vd., 2026). Üst yöneticilere verilen YZ eğitimi, kuramın öngördüğü bilişsel tabanı doğrudan değiştiren '
      'müdahaledir.')
    p('Üçüncü dayanak özümseme kapasitesidir. Firmanın dış bilginin getirisini fark etme, onu içselleştirme ve ticari amaçla uygulama yeteneği, '
      'önceden sahip olduğu ilgili bilgiye bağlanmaktadır (Cohen ve Levinthal, 1990). Örgüt düzeyindeki kapasite bireylerin kapasitesinin '
      'toplamından ibaret sayılmamakta, birimler arası bilgi aktarımına dayanmaktadır. YZ bilgisinin uygulayıcıda kalıp yönetime ulaşmaması, '
      'aktarımı zayıflatan yapıdır. Devingen yetenekler yaklaşımı da algılama, yakalama ve yeniden yapılandırma kapasitelerinin mikro kaynaklarını '
      'beceri, yordam ve yönetsel kurallarda aramaktadır (Teece, 2007).')
    p('Dördüncü dayanak, eğitim yatırımının ölçek ekonomisidir. Kurum içi eğitim sabit maliyetli yatırımdır ve büyük firmalar maliyeti daha çok '
      'çalışana yayabilmektedir. Gelişmekte olan 99 ülkenin firma verisinde iş başında eğitim yatırımı ile firma büyüklüğü arasında pozitif ve '
      'ülkeler arasında tutarlı bağ belirlenmiştir (Almeida ve Aterido, 2015). Dört dayanak birlikte, YZ eğitiminin rollere ve ölçeğe göre eşit '
      'dağılmayacağı yönünde tutarlı mekanizma kurmaktadır. Sosyal dönüşüm literatürü mekanizmanın toplumsal sonucunu, kuramlar ise örgüt içindeki '
      'işleyişini açıklamaktadır.')

    h2('1.3. Literatürün Sentezi ve Araştırma Boşlukları')
    p(f'Literatür, yöntem bölümünde açıklanan protokolle belirlenen {len(__import__("tablolar").KODLAMA)} çalışmalık kaynak kümesi üzerinden beş tema altında '
      'sentezlenmiştir (Tablo 1). Birinci tema sosyal dönüşüm ve eşitsizliktir ve 1.1 başlığında aktarılan çalışmaları kapsamaktadır. Temanın ortak '
      'sonucu, YZ’nin görev yapısını yeniden düzenlediği ve dijital eşitsizliklerin toplumsal eşitsizlikleri izlediğidir. Temadaki karma sonuç, '
      'otomasyonun emeği ikame ettiği kadar tamamladığını ve kutuplaşmanın geleceğe uzanmayabileceğini savunan değerlendirmeden gelmektedir (Autor, 2015).')
    p('İkinci tema, YZ ile beşeri sermaye arasındaki tamamlayıcılıktır. Avrupa ülke-sektör hücrelerinde YZ benimsemesindeki farkların üçte biri ile '
      'yarısı arasındaki kısmın beşeri sermaye farklarıyla bağlantılı olduğu hesaplanmıştır (Brey ve van der Marel, 2024). Kanada verisinde YZ '
      'benimsemesi araştırma-geliştirme, bulut bilişim ve bilgi teknolojileri eğitimi türünden tamamlayıcı yeteneklerle birlikte görülmüştür '
      '(Li ve Liu, 2026). OECD’nin işveren ve çalışan anketlerinde eğitim, çalışanlar açısından iyi sonuçlarla birlikte görülmüştür (OECD, 2023). '
      'Türkiye’deki imalat sektörü küçük ve orta büyüklükteki işletmelerinde (KOBİ) örgütsel kapasite, YZ tabanlı karar destek sistemlerinin '
      'benimsenmesinde önem puanı en yüksek ve performans puanı en düşük yapı çıkmıştır (Turan, 2026). YZ’ye özgü kaynakların birlikte oluşturduğu '
      'YZ yeteneğinin örgütsel yaratıcılık ve performansla eşleştiği ölçek geliştirme çalışmasında belirlenmiştir (Mikalef ve Gupta, 2021). Türkçe '
      'literatürde YZ ile örgütsel çevikliği birbirini tamamlayan kavramlar biçiminde haritalayan bibliyometrik çalışma da yer almaktadır (Yavuz, 2026). '
      'İşletme yönetiminde YZ yazınını haritalayan çalışma, alt konular arasında YZ’nin sektörde benimsenmesini saymaktadır (Sağbaş ve Kılınç, 2024). '
      'Temada karma sonuç da yer almaktadır. Alman verisinde YZ benimsemesi eğitim veren işyerlerinde çıraklık sayısıyla eşleşmiş, işyerinin eğitim '
      'vermeye başlama kararıyla eşleşmemiştir (Muehlemann, 2025).')
    p('Üçüncü tema rol düzeyidir. Temadaki çalışmalar çalışanlara ve yöneticilere ayrı hatlardan bakmaktadır. Danimarka’da çalışanların üretken YZ '
      'aracını işte kullanmasının önünde işveren kısıtları ve eğitim ihtiyacı algısı yer almaktadır (Humlum ve Vestergaard, 2025). Müşteri '
      'hizmetleri ajanlarında YZ desteği, kıdemi ve becerisi düşük çalışanların üretkenliğini daha çok artırmıştır (Brynjolfsson vd., 2025). Çevrim '
      'içi deneyde üretken YZ, profesyonel yazı görevlerinde süreyi kısaltmış ve çıktı kalitesini artırmıştır (Noy ve Zhang, 2023). Yönetim kurulu '
      'üyelerinin YZ okuryazarlığı, 26 kişilik pilot örneklemde üst yöneticilerin YZ yetkinliğinin altında kalmıştır (Tipurić vd., 2026). Üst yönetim '
      'ekibinin eğitim düzeyi, YZ ile ihracat performansı arasındaki bağı düzenlememiş, dijital geçmiş düzenlemiştir (Zhong vd., 2026). Türkçe '
      'literatürde YZ’nin insan kaynakları yönetimine yansımasını yayın eğilimleri üzerinden bibliyometrik çözümlemeyle haritalayan çalışmalar yer '
      'almaktadır (Çeliker ve Gürsoy, 2025). Türkçe anlatı derlemesi YZ’nin insan kaynakları yönetimindeki uygulamalarını kavramsal zeminde '
      'incelemektedir (Yıldız, 2025). Dijital dönüşümün meslekler üzerindeki sonuçlarını tartışan çalışma, çalışan yetkinliği ihtiyacını '
      'öne almaktadır (Akbaş ve Altunışık, 2025). Örgütlerde YZ okuryazarlığını yönetici, orta kademe ve teknik olmayan personel gruplarına '
      'göre ölçen kavramsal araç önerilmiştir (Benlian ve Pinski, 2026).')
    p('Dördüncü tema ölçektir. ABD’de 2018 yılında firmaların %6’sından azı YZ ile bağlantılı teknolojileri kullanırken çok büyük firmaların çoğunda '
      'kullanım görülmüştür (McElheran vd., 2024). YZ yatırımı kaynaklı büyümenin büyük firmalarda yoğunlaştığı özgeçmiş verisiyle belirlenmiştir '
      '(Babina vd., 2024). Temadaki çelişen sonuç ABD’nin iki haftalık işletme anketinden gelmektedir. Ankette YZ kullanımı büyük firmalarda yüksek '
      'çıkmış, kullanım ile firma büyüklüğü arasındaki bağ monoton seyretmemiştir (Bonney vd., 2024). Ölçeğin yönü ve biçimi, kullanılan ölçüye ve '
      'evrene göre değişmektedir. Sistematik derleme, YZ ve çalışan çalışmalarında küçük imalat işletmelerinin az temsil edildiğini belirlemiştir '
      '(Soulami vd., 2024).')
    p('Beşinci tema, inceleme sırasında türetilen ölçüm temasıdır. Slovak firmalarında YZ kaynaklı iş yaratma ve iş kaybının tek firmada birlikte '
      'görülme sıklığı mikro veriyle doğrudan hesaplanmıştır (Štetka vd., 2026). Resmî istatistiklerde mikro veri paylaşılmayıp marjinal oranlar '
      'yayımlandığında ortak gerçekleşme doğrudan gözlenememektedir. Ekonometride sorun, iki ayrı veri kaynağından gelen koşullu dağılımlarla uzun '
      'regresyonun keskin sınırlarla tanımlanması yoluyla çözülmüştür (Cross ve Manski, 2002). Erişilen YZ ve eğitim çalışmalarında araç resmî '
      'tablolara uygulanmamıştır.')
    p('Sentez üç boşluğu belirginleştirmektedir. Birinci boşluk kuramsaldır. Tamamlayıcılık yaklaşımı YZ’nin beşeri sermayeyle eşleştiğinde getiri '
      'ürettiğini öngörmekte, yatırımın uygulayıcı ve yönetici rollerine birlikte ulaşıp ulaşmadığı ihmal edilmiş mekanizma olarak kalmaktadır (AS1). '
      'İkinci boşluk yöntemseldir. Çoklu yanıtlı resmî sorulardan türetilen marjinal oranlar ortak yaygınlık hakkında bilgi taşımakta, bilgi kısmi '
      'tanımlama ile çıkarılmamaktadır (AS2). Üçüncü boşluk toplumsaldır. Sosyal dönüşüm literatürü eşitsizliğin YZ erişiminde biriktiğini '
      'varsaymakta, ölçek farkının ne kadarının erişimden, ne kadarının öğrenmenin rollere yayılmasından geldiği hesaplanmamaktadır (AS3).')
    B.append(('table', 'T1'))

    h2('1.4. Araştırma Modeli ve Hipotezler')
    p('Araştırma modeli Şekil 1’de verilmiştir. İşyeri büyüklüğü dışsal yapısal özelliktir. YZ kullanımı ve Q34 sorusunun seçenekleri gözlenen '
      'göstergeler, ortak eğitim kapsamı kısmi tanımlama ile elde edilen çıktıdır. Sektör, işyeri yaşı, yerleşim yeri, kuruluş türü, sahiplik ve il, '
      'ana sonuçların koşullu yinelemeleri için seçilen katmanlardır.')
    B.append(('figure', 'F1'))
    h3('1.4.1. Çalışan eğitiminin üst yönetici eğitiminden yaygın olması (H1)')
    p('Mekanizma görev temelli yaklaşıma dayanmaktadır. Otomasyon ve yeni görevler, üretimin görev içeriğini emek ile sermaye arasında yeniden '
      'paylaştırmaktadır (Acemoglu ve Restrepo, 2019). YZ’nin önce görev düzeyinde işe girmesi, görevleri yürüten çalışanların yeni araçları '
      'öğrenmesini gerektirmektedir. Önceki çalışmada YZ '
      'benimsemesinin ardından sürekli eğitim kaynaklarının yüksek becerili çalışanlara kaydığı belirlenmiştir (Muehlemann, 2025). Danimarka’da '
      'çalışanlar üretken YZ araçlarını kullanmanın önündeki engeller arasında eğitim ihtiyacını saymıştır (Humlum ve Vestergaard, 2025). Yönetici '
      'katmanında YZ yoğunluğu yönetici talebinin içeriğini değiştirmektedir (Alekseeva vd., 2026). Üst yöneticilerin eğitimi, işyerinde az kişiyi '
      'kapsayan ve seyrek planlanan yatırımdır. Mekanizmanın, tek işyerinde çalışan eğitimini bildirmenin üst yönetici eğitimini bildirmekten daha olası '
      'olması biçiminde işlemesi beklenmektedir. Mekanizma, YZ’yi işleten personel ile YZ’ye yön veren yöneticinin ayrı kişiler olduğu rol '
      'ayrışmasını varsaymaktadır. H1, farkın büyüklükle artacağına dair öngörü taşımamaktadır.')
    p('**H1:** YZ kullanan işyerlerinde çalışan eğitimini bildirme oranı, her büyüklük sınıfında üst yönetici eğitimini bildirme oranından yüksektir.')
    h3('1.4.2. Ortak eğitim kapsamının ölçekle artması (H2)')
    p('Kuramsal mantık, iki rolün birlikte eğitilmesinin eğitim kaynağı ve ayrışmış üst yönetim katmanı gerektirdiği varsayımına dayanmaktadır. '
      'Eğitim yatırımının firma büyüklüğüyle arttığı çok ülkeli veride belirlenmiştir (Almeida ve Aterido, 2015). Kanada’da YZ benimseme '
      'olasılığının firma büyüklüğüyle düzenli arttığı da hesaplanmıştır (Li ve Liu, 2026). Çok küçük işyerlerinde sahip, yönetici ve çalışan '
      'rolleri çoğu zaman tek kişide birleşmekte, iki ayrı role eğitim bildirme olasılığı daralmaktadır. Kanada anketinde çalışan sayısı işletme '
      'sahiplerini kapsamadığı için 1-4 sınıfındaki işyerlerinin önemli kısmında ayrı yönetim katmanı bulunmayabilir. Ayrı katmanın bulunmadığı '
      'işyerinde düşük üst yönetici eğitimi kurumsal ihmalden çok ölçeğin tanımsal sonucudur. Çalışma 1-4 sınıfını yönetim katmanı ayrışmamış '
      'olabilecek işyerleri statüsünde ayrı yorumlamakta, H2 ve H3’ün kuramsal yorumunu 5-19, 20-99 ve 100+ sınıflarının karşılaştırmasına '
      'dayandırmaktadır. 1-4 sınıfının değerleri bilgi bütünlüğü için tablolarda korunmuştur. Mekanizmanın, YZ '
      'kullanıcıları içinde ortak eğitim aralığının büyüklük sınıfı arttıkça yukarı kayması biçiminde işlemesi beklenmektedir.')
    p('**H2:** YZ kullanan işyerlerinde iki role birden eğitim verme oranının tanımlanmış aralığı işyeri büyüklüğü arttıkça yukarı kaymakta, büyük sınıfların alt sınırı küçük sınıfların üst sınırını aşmaktadır.')
    h3('1.4.3. Ölçek farkının rol kapsamında birikmesi (H3)')
    p('Tüm işyerleri düzeyinde, YZ kullanan ve iki rolü eğiten işyerinin payı U·J/100 çarpımıdır. Büyük (b) ve küçük (k) sınıf arasındaki pay oranı '
      'logaritmik ölçekte iki bileşene ayrılmaktadır: ln(Pay(b)/Pay(k)) = ln(U(b)/U(k)) + ln(J(b)/J(k)). Birinci bileşen YZ erişimindeki, ikinci '
      'bileşen eğitimin rollere yayılmasındaki farkı ölçmektedir. Dijital eşitsizlik literatürü, teknoloji olgunlaştıkça farkların erişimden '
      'kullanım biçimine kaydığını belirlemiştir (van Deursen ve van Dijk, 2014). Erken YZ kullanımı büyük firmalarda toplanmıştır (McElheran vd., 2024). '
      'YZ yatırımının getirdiği büyüme de büyük firmalarda yoğunlaşmıştır (Babina vd., 2024). Kullanım yaygınlaştıkça ölçek farkının erişimden çok '
      'öğrenmenin rollere yayılmasında birikmesi beklenmektedir.')
    p('**H3:** Büyük ve küçük işyerleri arasında, YZ kullanıcıları içindeki ortak eğitim oranının oranı (J(b)/J(k)), YZ kullanım oranlarının oranından (U(b)/U(k)) büyüktür.')
    p('H1-H3, ampirik sonuçlardan önce kuramdan türetilmiş sınanabilir hipotezlerdir. Yayımlanmış verinin doğrudan sınamadığı iki kuramsal varsayım '
      'da belirtilmelidir. Birinci varsayıma göre roller arası eğitim birlikteliği, örgütsel tamamlayıcılığın gerekli ön koşuludur ve getiriyi '
      'kanıtlamamaktadır. İkinci varsayıma göre küçük işyerlerindeki düşük ortak oran kısmen rol birleşmesinden kaynaklanmaktadır. Tartışma '
      'bölümü iki varsayımı takip eden çalışmalar için sınanabilir sorulara dönüştürmektedir.')

    # ===================================================== 2. YÖNTEM
    h1('2. YÖNTEM')
    p('Araştırma, olasılıklı işletme anketinin yayımlanmış toplulaştırılmış tahminlerine dayanan kesitsel ve nicel tasarımdır. Çalışma ikincil ve '
      'kamuya açık toplulaştırılmış veriye dayandığı, insan katılımcıdan veri toplamadığı için etik kurul onayı gerektirmemektedir. Bütün '
      'hesaplamalar Python 3.13.18 ortamında yürütülmüştür. Veri işleme pandas 3.0.5 kitaplığıyla yapılmıştır (McKinney, 2010). Sayısal hesaplarda '
      'NumPy 2.5.3 kitaplığı işlenmiştir (Harris vd., 2020). İstatistiksel sınamalar ve sayısal çözümler SciPy 1.18.1 ile yürütülmüştür (Virtanen vd., 2020). '
      'Şekiller Matplotlib 3.11.2 ile çizilmiştir (Hunter, 2007). '
      f'Kodlar, ham veri, ara dosyalar ve benzetim çıktıları {DEPO} adresindeki açık depoda yer almaktadır.')

    h2('2.1. Literatür Taramasının Protokolü')
    p('Literatür taraması Crossref arama arayüzü üzerinden iki turda yürütülmüştür. 27 Kasım 2026 tarihli birinci turda on dört sorgu (S01-S14), YZ '
      'benimsemesi ile eğitim, yönetici okuryazarlığı, işletme büyüklüğü, tamamlayıcı yatırımlar, kısmi tanımlama ve resmî işletme istatistikleri '
      'konularını İngilizce ve Türkçe terimlerle taramıştır (Ek Tablo 1). Her sorgudan ilgi sırasına göre ilk 40 kayıt alınmış, 560 kayıt '
      'tekilleştirildikten sonra 551 kayıt kalmıştır. Başlık düzeyinde kural tabanlı eleme kodla uygulanmıştır. YZ veya bilgi teknolojisi terimini '
      'örgüt, işgücü, eğitim veya benimseme terimiyle birlikte taşımayan kayıtlar ile okul eğitimi, sağlık hizmeti veya sınıf içi öğretim odaklı '
      'kayıtlar dışlanmıştır. Elemeden sonra kalan 329 kaydın özeti erişilebilir olan 187’si özet düzeyinde okunmuştur.')
    p('28 Kasım 2026 tarihli ikinci tur, sosyal dönüşüm ve dijital eşitsizlik literatürünü dört sorguyla (S15-S18) Türkçe ve İngilizce terimlerle '
      'taramıştır. İkinci turun başlık kuralı, YZ terimiyle birlikte geçen toplumsal dönüşüm, eşitsizlik, dijital uçurum ve refah terimlerini birinci '
      'tur kuralına eklemiştir. 160 kayıt tekilleştirildikten sonra 158 kayıt kalmış, başlık elemesini 95 kayıt geçmiş ve özeti erişilebilir 62 kayıt '
      'okunmuştur.')
    p('Dahil etme ölçütleri dört koşuldan oluşmuştur: (a) DOI numarasının Crossref’te tam künyeyle kayıtlı olması, (b) bilimsel dergide yayımlanmış '
      'makale veya resmî çalışma raporu dizisinde yer alması, (c) özetin Crossref, OpenAlex veya Semantic Scholar kaydında okunabilmesi, (d) YZ veya '
      'bilgi teknolojisi ile beşeri sermaye, eğitim, yönetici rolleri, işletme ölçeği, ortak gerçekleşme ölçümü veya toplumsal dönüşüm ve '
      'eşitsizlik arasındaki bağa dair sonuç ya da kavram taşıması. Birinci turda 15 çalışma koşulları karşılamış, ikisinin Crossref künyesi eksik '
      'çıktığı için 13’ü kümeye alınmıştır. İkinci turda dört çalışma koşulları karşılamış ve kümeye alınmıştır. Dergi arşivinde 10.35408 DOI öneki '
      'üzerinden yürütülen YZ ve dijital dönüşüm taramasında 23 kayıt belirlenmiş, konuyla doğrudan bağlantılı ve künyesi tam olan dördü kümeye '
      'eklenmiştir. Kuramsal ve yöntemsel dayanaklar ile anahtar çalışmaların kaynakçalarından geriye doğru izlenen 25 çalışma hedefli biçimde '
      f'eklenmiş, {len(__import__("tablolar").KODLAMA)} çalışmalık kaynak kümesi bu yolla oluşmuştur. Sınama ve yazılım kaynakları ile veri kaynakları kümenin '
      'dışında tutulmuştur. Kısmi tanımlamada sınır tahmini ve güven aralığı gibi çıkarım araçlarını sunan yöntem kaynakları sınama kaynağı '
      'sayılmış, ortak gerçekleşmeyi toplulaştırılmış veriden tanımlayan yöntem çalışması ölçüm teması altında kümeye alınmıştır.')
    p('Her çalışma için standart kodlama formu doldurulmuştur (Ek Tablo 2). Formda künye, ülke ve veri kaynağı, analiz birimi, tasarım, YZ ölçüsü, '
      'eğitim veya beceri ölçüsü, rol düzeyi, ölçek bilgisi, ortak gerçekleşme ölçümü, sonuç yönü ve tasarım gücü alanları yer almaktadır. Temalar '
      'iki aşamada belirlenmiştir. Tamamlayıcılık, rol düzeyi ve ölçek temaları kuramsal dayanaklardan önceden (tümdengelimle) tanımlanmış, ortak '
      'gerçekleşmenin ölçümü teması inceleme sırasında (tümevarımla) eklenmiştir. Sosyal dönüşüm ve eşitsizlik teması ikinci turdan önce sosyal '
      'dönüşüm kuramından tümdengelimle tanımlanmıştır. Rol düzeyi teması, eğitim, beceri veya YZ etkisinin belirli bir rol katmanında incelendiği '
      'çalışmalara atanmıştır. Çalışma, özeti o temanın değişkenine dair doğrudan sonuç veya kavram taşıyorsa temaya atanmış, birden fazla koşul '
      'karşılandığında birden fazla temaya atanmıştır. Bağımlı değişkenini içeren tema birincil tema kabul edilmiştir. Kodlanmış çalışma listesi Ek '
      'Tablo 3’te verilmiştir.')
    p('Tasarım gücü üç basamakta puanlanmıştır. Nedensel tanımlama stratejisi (deney, farkların farkı, araç değişken) uygulayan çalışmalar 3, büyük '
      'ölçekli panel veya resmî veriyle bağ tahmini yapanlar 2, kavramsal, bibliyometrik veya küçük örneklemli çalışmalar 1 puan almış, yöntemsel '
      'kaynaklar puanlanmamıştır. Sonuç yönü tema hipoteziyle eş yönlü, ters yönlü veya karma kodlanmıştır. Ters ve karma sonuçlar sentezden '
      'çıkarılmamış, Tablo 1’in ayrı sütununda ve tartışmada açıklanmıştır. Model, her hipotezi tasarım gücü 2 veya 3 olan en az iki çalışmaya ve '
      f'en az bir kurama dayandıracak biçimde kurulmuştur. Arama ifadeleri, ham sonuç dosyaları, eleme kodu ve kodlama tablosu {DEPO} deposunda '
      'paylaşılmıştır.')

    h2('2.2. Veri Kaynağı, Veri Seti Kartı ve Güvenilirlik Sınamaları')
    p('Veri, Kanada İstatistik Kurumunun (Statistics Canada) İşletme Koşulları Anketinin 2026 yılı ikinci çeyrek dalgasından yayımlanan iki tablodur. '
      'Kurumun 33-10-1168-01 tablosu YZ kullanımının işyerinde neden olduğu eğitim ve personel değişikliklerini vermektedir (Statistics Canada, 2026b). '
      'Kurumun 33-10-1167-01 tablosu YZ kullanımını ve uygulama türlerini sunmaktadır (Statistics Canada, 2026a). Anketin evreni, Kanada’da adresi ve çalışanı '
      'olan, İşletme Kaydında faal işletme ve kuruluşlardır. Anketin birimi işletme veya kuruluştur (business or organization), metinde YZ kullanan '
      'birim için işyeri terimi kullanılmaktadır.')
    p('YZ kullanımı (U) Q33 sorusuyla, işyerinin son 12 ayda mal üretirken veya hizmet sunarken YZ kullanıp kullanmadığı biçiminde ölçülmüştür. Q34 '
      'sorusu Q33’e “evet” yanıtı veren işyerlerine sorulmuştur. Soru, YZ kullanımının mevcut çalışanların eğitimi (E), mevcut üst yöneticilerin '
      'eğitimi (M), YZ becerili çalışan alımı (A), dış danışman kullanımı (C) veya “hiçbiri” (N) seçeneklerinden hangilerine neden olduğunu çoklu '
      'yanıtla sormaktadır. Anket formunda “hiçbiri” seçeneği değişiklik seçeneklerinden “veya” ifadesiyle ayrılmış dışlayıcı yanıttır. “Bilmiyorum” seçeneği (DK) de sorulmuş, '
      'tabloda yayımlanmamıştır. E, M, A, C ve N oranlarının paydası YZ kullanan işyerleri, U oranının paydası ilgili sınıftaki tüm kapsanan '
      'işyerleridir. E ve M, eğitimin kaç kişiye ve kaç saat verildiğini taşımamakta, işyerinin YZ’ye bağladığı eğitim kararını bildirip '
      'bildirmediğini göstermektedir. Değişikliğin YZ’ye bağlanması yanıtlayıcının geriye dönük atfıdır ve rutin dijital eğitimlerin YZ’ye '
      'atfedilmesi E ve M’yi yukarı çekebilir. Büyüklük sınıfları, T4 ücret bildirimi alan çalışanların sayısına göre kurulmuştur ve işletme sahipleri '
      'sayıma girmemektedir (Statistics Canada, 2026b).')
    p('Tahminler, tabakalı rastgele örneklemin tasarım ağırlıklarının yanıtsızlığa göre yeniden ağırlıklandırılması ve nüfus toplamlarına göre '
      'kalibre edilmesiyle elde edilmiştir. Kurum her tahmine standart hatasına göre kalite harfi atamaktadır. A için standart hata 2,5 puanın, B için '
      '5, C için 7,5, D için 10 ve E için 15 puanın altındadır, F sınıfı tahminler yayımlanmamaktadır (Statistics Canada, 2026b). Çalışmada her '
      'tahminin standart hatası harf sınıfının üst sınırına eşit kabul edilmiştir. Tavan kuralı, belirsizliği olduğundan büyük gösteren koruyucu '
      'seçimdir. Analiz örneklemi Kanada geneli ve dört istihdam sınıfından (1-4, 5-19, 20-99 ve 100 ve üzeri çalışan) oluşmaktadır. Ana analizdeki '
      '20 hücrenin tamamı yayımlanmış ve A-C kalite sınıfındadır.')
    p('Veri setinin yapay biçimde üretilmiş (sentetik) dosya olma olasılığı ve güvenilirliği dokuz sınamayla değerlendirilmiştir (Tablo 2). Sınamalar '
      'kaynak özgünlüğü, yapısal bütünlük, aktarım bütünlüğü, mantıksal tutarlılık, toplulaştırma tutarlılığı ve istatistiksel izler başlıklarında '
      'toplanmıştır. Uydurulmuş sayı dizilerinin son basamaklarda tekdüze olmayan dağılım sergilediği deneysel olarak belirlenmiştir (Mosimann vd., 1995). '
      'Son basamak dağılımı ve grup karşılaştırmaları, klinik araştırmalarda veri uydurmayı yakalamak için de önerilmiştir (Al-Marzouki vd., 2005). '
      'Toplulaştırma sınamasında, Kanada toplamının dört büyüklük sınıfının tartılı ortalamasına eşit olması koşulundan sınıf ağırlıkları iki '
      'tablodan ayrı ayrı kestirilmiştir. 1167 tablosunun YZ uygulama türü maddeleri de YZ kullanan işyerlerini payda aldığı için iki kestirim YZ '
      'kullanan işyerlerinin sınıf ağırlıklarını vermektedir. Ağırlıklar U’ya bölünüp yeniden ölçeklenerek tüm işyerlerinin sınıf ağırlıklarına '
      'çevrilmiş ve kestirimde yer almayan ulusal U oranı öngörülmüştür. Yapay biçimde üretilmiş veri setinin çapraz kısıtları rastlantıyla '
      'karşılaması beklenmemektedir.')
    B.append(('table', 'T2'))
    p(f'Sınamaların tamamı veri setinin resmî ve güvenilir olduğu yönünde sonuç vermiştir. Yüklenen arşivler 27 Kasım 2026 tarihinde kurumun '
      f'sunucusundan yeniden indirilen dosyalarla bayt düzeyinde eştir. Q33 sorusunun {G["evet_hayir_n"]} hücre çiftinde “evet” ve “hayır” oranlarının '
      'toplamı tam 100’dür. Hayır oranı kurumca tamamlayıcı olarak türetildiği için sınama içerik doğruluğundan çok dosya aktarımının bütünlüğünü '
      f'doğrulamaktadır. Q34 sorusunun {bn(G["tutarlilik_sinama"])} mantıksal karşılaştırmasının hiçbirinde değişiklik seçeneği, en az bir değişiklik bildirenlerin payını '
      f'aşmamıştır. İki tablodan bağımsız kestirilen YZ kullanan işyeri ağırlıkları arasındaki en büyük fark {v(100*T["agirlik_farki_max"],2)} yüzde puan düzeyindedir. '
      f'Tüm işyerlerine çevrilen ağırlıklar Kanada geneli YZ kullanım oranını %{v(T["U_ongoru"],2)} olarak öngörmüş, yayımlanan oran %{v(T["U_yayimli"])} '
      f'olmuştur. Son basamak dağılımı bağımsız tahminlerde tekdüzedir, χ²(9) = {v(sb["ki_kare"],2)}, p {vp(sb["p"])}, Cramér V = {o(sb["cramer_v"],3)}, '
      f'n = {bn(sb["n"])}. '
      f'Tüm hücreler birlikte alındığında sapma anlamlı çıkmaktadır, χ²(9) = {v(sbt["ki_kare"],2)}, p {vp(sbt["p"])}. '
      'Sapmanın nedeni “hayır” oranlarının 100’den çıkarılarak üretilmesi ve “tüm sektörler” türünden toplam satırlarının farklı bölümlemelerde '
      'yinelenmesidir. Türetilmiş hücreler çıkarıldığında sapma kaybolmaktadır. π yayımlanmış oranın 0-1 ölçeğindeki değeri olmak üzere kalite harfi, '
      f'sabit örneklem büyüklüğünde standart hatayla orantılı olan √(π(1 − π)) değeriyle tablo kesiti içinde ortalama ρ = {o(kb["alan_ici_rho_ort"],2)} düzeyinde ve kesitlerin '
      f'%{v(100*kb["alan_ici_pozitif_pay"])} kadarında aynı yönde eşleşmektedir. Örüntü, harflerin gerçek örnekleme hatasından türetildiğini '
      'düşündürmektedir. Veri seti sonuçlar ışığında asıl analiz verisi kabul edilmiştir.')
    p('Seçilen tabloların benzer tasarımda daha önce kullanılıp kullanılmadığı da denetlenmiştir. Crossref taramasında tabloları kullanan yayına rastlanmamıştır. Kanada’da YZ benimsemesine odaklanan yakın tarihli çalışma, '
      'farklı resmî anket olan Dijital Teknoloji ve İnternet Kullanımı Anketine dayanmıştır (Li ve Liu, 2026). Ayrıntılı veri seti kartı Ek Tablo 7’de '
      'verilmiştir.')

    h2('2.3. Kısmi Tanımlama, Sınama ve Benzetim')
    p('Analiz planı Tablo 3’te özetlenmiştir. Ortak eğitim oranı J, tek işyerinin E ve M seçeneklerini birlikte işaretleme oranıdır. Yayımlanmış veri '
      'J’yi doğrudan vermemekte, marjinal E ve M oranlarını vermektedir. J’nin noktasal tahmini, iki eğitimin bağımsızlığı türünden doğrulanamayan '
      'varsayımla yapılabilmektedir. Kısmi tanımlama yaklaşımı, varsayım eklemeden verinin izin verdiği tahminlerin kümesini sunmayı esas '
      'almaktadır (Tamer, 2010). Tanımlanamayan parametreler için sınırların tahmini, noktasal tahmin girişimine göre daha doğal bir seçenektir '
      '(Horowitz ve Manski, 1995).')
    p('İki olayın birleşiminin olasılığı E + M − J’ye eşittir. Birleşim, en az bir değişiklik bildirenlerin payı olan 100 − N − DK düzeyini aşamaz. '
      'DK yayımlanmadığı için sıfır alınmakta ve alt sınır L = max(0, E + M + N − 100) olmaktadır. DK sıfırdan büyük olduğunda gerçek alt sınır '
      'yükseleceğinden yayımlanmış L temkinli alt sınırdır. Ortak oran küçük olan marjinal oranı aşamayacağı için üst sınır H = min(E, M) olmaktadır. '
      'L’nin geçerliği “hiçbiri” seçeneğinin dışlayıcılığına dayanmaktadır. “Hiçbiri” bilgisi dışarıda bırakıldığında alt sınır Fréchet sınırı olan '
      'L₀ = max(0, E + M − 100) düzeyine düşmektedir ve sıralamalar dışlayıcılık varsayımına karşı L₀ ile de sınanmıştır. Q34’ün A ve C seçenekleri '
      f'de birleşim kısıtına girmektedir. DK sıfır iken J ≤ E + M + A + C + N − 100 üst sınırı da geçerlidir ve beş sınıfın hiçbirinde H’nin altına '
      f'inmemektedir, en küçük pay {v(ac_pay)} puandır. [L, H] aralığı yayımlanmış Q34 seçeneklerinin tamamı kullanıldığında da keskindir. Tüm '
      'işyerleri içindeki pay [U·L/100, U·H/100] aralığıyla hesaplanmıştır. Formüllerin seçilme nedeni, ortak dağılım hakkında bağımlılık varsayımı '
      'yapmadan keskin, yani dar aralığa indirgenemeyen sınırlar vermeleridir.')
    p(f'Yayımlanmış oranlar tek ondalığa yuvarlandığı için L en çok {v(yv["L"],2)}, H en çok {v(yv["H"],2)} puan kayabilmekte, iki sınıf arasındaki '
      f'mesafe en çok {v(yv["mesafe"],2)} puan değişebilmektedir. Tanımlı sıralamalar arasındaki en küçük mesafe {v(min_mesafe)} puan olduğu için '
      'yuvarlama sıralamaları değiştirmemektedir. İki eğitim kararı işyerleri arasında bağımsız olsaydı ortak oran E·M/100 olacaktı. Kişi düzeyinde '
      'eğitim olasılığı sabit kalsa bile çalışan ve yönetici sayısı arttıkça en az bir kişinin eğitilme olasılığı 1 − (1 − π)ⁿ biçiminde mekanik '
      'olarak yükselmektedir. Sınıf içindeki büyüklük çeşitliliği iki göstergeyi bu yolla pozitif yönde ilişkilendirebileceği için L’nin E·M/100’ü '
      'aşması bütünüyle örgütsel tercihe bağlanmamakta, karşılaştırma ölçütü olarak kullanılmaktadır.')
    p('Sınıflar arası karşılaştırmada, büyük sınıfın alt sınırı küçük sınıfın üst sınırını aştığında sıralama yayımlanmış tahminler düzeyinde '
      'tanımlanmış sayılmıştır. Örnekleme belirsizliği dört katmanda değerlendirilmiştir. Birinci katmanda H1 için tek yönlü z sınaması yürütülmüştür. '
      'E ile M arasındaki kovaryans yayımlanmadığı için fark varyansı üç biçimde hesaplanmıştır. Bağımsız durumda varyans SE(E)² + SE(M)² olmaktadır. '
      'Sınırla tutarlı durumda iki gösterge arasındaki işyeri düzeyi korelasyon φ = (j − em)/√(e(1 − e)m(1 − m)) formülünden J = L için '
      'hesaplanmıştır (e, m ve j oranların 0-1 ölçeğindeki değerleridir). J = L tanımlı kümedeki en küçük korelasyonu verdiği için fark varyansını '
      'kümede en büyük yapan seçimdir. Dış uç durumda korelasyon −1 alınmış ve varyans (SE(E) + SE(M))² olmuştur. Dört büyüklük sınıfındaki '
      'sınamalar Holm yöntemiyle çoklu karşılaştırmaya göre düzeltilmiştir.')
    p('İkinci katmanda sınırlar için kısmi tanımlanmış parametrelere yönelik güven aralıkları tavan standart hatalarla kurulmuştur (Imbens ve Manski, 2004). '
      'Aralık [L − c·SE(L), H + c·SE(H)] biçimindedir ve c, Φ(c + (H − L)/max(SE(L), SE(H))) − Φ(−c) = 0,95 eşitliğinden çözülmektedir. SE(H), E ve '
      'M tavanlarının büyüğüdür. SE(L), E, M ve N tahminleri arasındaki korelasyonlar sınırla tutarlı alınarak hesaplanmıştır: E ile M arasında J = H '
      'durumundaki korelasyon, N ile E ve M arasında karşılıklı dışlayıcılığın gerektirdiği φ = −√(en/((1 − e)(1 − n))) değeri kullanılmıştır. '
      'Korelasyonun +1 alındığı SE(E) + SE(M) + SE(N) toplamı dış uç olarak verilmiştir. max ve min işlemlerinin kırılma noktalarına '
      'yakın değerlerde aralığın kapsama olasılığı yaklaşık kalmaktadır. Üçüncü katmanda her sınıf çifti için ayrışma eşiği k* hesaplanmıştır. k*, '
      'tüm standart hata tavanları ortak bir katsayıyla çarpıldığında güven aralıklarının çifti hâlâ ayırdığı en büyük katsayıdır. k* > 1 değeri, '
      'ayrışmanın tavanlardan daha büyük standart hatalarda da korunduğunu belirtmektedir.')
    p(f'Dördüncü katmanda {cekim} çekimli benzetim (Monte Carlo) yürütülmüştür. Her çekimde her tahminin standart hatası kendi kalite sınıfının '
      'aralığından tekdüze çekilmiştir (A 0-2,5, B 2,5-5, C 5-7,5, D 7,5-10 ve E 10-15 puan). E, M ve N çok değişkenli normal dağılımdan, 0-100 '
      'aralığı, E + N ≤ 100 ve M + N ≤ 100 kısıtlarını karşılamayan çekimler reddedilerek üretilmiştir. U ayrı çekilmiş ve 0-100 aralığına '
      'kırpılmıştır. Dört senaryo E ile M arasındaki korelasyonu sıfıra veya J’nin alt sınırına, sınır orta noktasına ve üst sınırına karşılık gelen '
      'değere sabitlemektedir. N ile E ve M arasındaki korelasyon her senaryoda karşılıklı dışlayıcılıktan türetilmiştir. J = L senaryosu H1 için '
      f'en elverişsiz, bağımsızlık senaryosu H2 için en elverişsiz durumdur. Bağımsızlık senaryosunda 100+ sınıfında kabul oranı {o(kabul,3)} düzeyine '
      f'inmekte, öteki senaryolarda {o(kabul_diger,3)} düzeyinin üzerinde kalmaktadır. Düşük kabul oranı, bağımsızlık varsayımının 100+ sınıfında '
      'yayımlanmış kısıtlarla zayıf uyumunu yansıtmaktadır. Büyüklük sınıflarının tahminleri ayrı örneklem tabakalarından geldiği için çekimler '
      'sınıflar arasında bağımsız üretilmiştir. Benzetim olasılıkları, yayımlanmış tahminleri merkez alan örnekleme dağılımının yayılımını '
      'betimlemekte, parametreye dair sonsal olasılık yorumu taşımamaktadır. Stres sınamasında büyük sınıfın L değeri k·SE(L) kadar aşağı, küçük '
      'sınıfın H değeri H’yi veren tahminin tavanının k katı kadar yukarı kaydırılmıştır (k = 1 ve 1,96). Benzetimin tohum değeri '
      f'{R["monte_carlo"]["tohum"]} olarak sabitlenmiştir.')
    p('Endojenlik ve ters nedensellik tasarımda farklı biçim almaktadır. İşyeri büyüklüğü, yanıt dönemindeki eğitim tercihlerinden önce belirlenen '
      'yapısal özelliktir. Q34 sorusu değişikliklerin YZ kullanımı nedeniyle yapılıp yapılmadığını sormakta, yön yanıtlayıcının geriye dönük atfıyla kurulmaktadır. '
      'Sonuçlar yine de nedensel etki diye yorumlanmamakta, büyüklük sınıfları arasındaki betimsel ve tanımlanmış farklar diye sunulmaktadır. '
      'Toplulaştırılmış tablolarda çok değişkenli kontrol mümkün olmadığından kontrol işlevi katmanlı yinelemeyle karşılanmıştır. Ana sonuçlar sektör, '
      'işyeri yaşı, yerleşim, kuruluş türü, çoğunluk sahipliği ve il katmanlarında yeniden hesaplanmış, 26 alt gruptaki H1 sınamaları da Holm '
      'yöntemiyle düzeltilmiştir. Katmanlı yineleme değişkenler arası eşzamanlı bileşim farklarını ve gözlenmeyen değişkenleri gidermemektedir. Ekolojik çıkarım sorunu nedeniyle sınıf düzeyindeki sonuçlar tek tek işyerlerine veya çalışanlara aktarılmamıştır '
      '(Cross ve Manski, 2002).')
    B.append(('table', 'T3'))

    # ===================================================== 3. BULGULAR
    h1('3. BULGULAR')
    p('Büyüklük sınıflarına göre ana sonuçlar Tablo 4’te bir arada verilmiştir. Tablo YZ kullanımını, iki eğitim oranını, aralarındaki farkı ve farkın '
      'sınamasını, bağımsızlık karşılaştırmasını, ortak eğitim aralığını ve tüm işyerleri içindeki payı tek satırda sunmaktadır.')
    B.append(('table', 'T4'))
    h2('3.1. Çalışan ve Üst Yönetici Eğitimi Arasındaki Fark (AS1)')
    Dmin = min(SIN, key=lambda a: a['D']); Dmax = max(SIN, key=lambda a: a['D'])
    p(f'Kanada genelinde YZ kullanan işyerlerinin %{v(K["E"])} kadarı mevcut çalışanlarını, %{v(K["M"])} kadarı mevcut üst yöneticilerini eğittiğini '
      f'belirtmiştir. Aradaki {v(K["D"])} puanlık fark bağımsız varyansla z = {v(K["z_bag"],2)}, p {vp(K["p_bag"])}, sınırla tutarlı varyansla '
      f'z = {v(K["z_tut"],2)}, p {vp(K["p_tut"])} ve dış uçta z = {v(K["z_kor"],2)}, p {vp(K["p_kor"])} düzeyinde anlamlıdır. Fark dört büyüklük '
      f'sınıfının tamamında pozitiftir ve 1-4, 5-19, 20-99 ve 100+ sınıflarında sırasıyla {v(S1["D"])}, {v(S2["D"])}, {v(S3["D"])} ve {v(S4["D"])} '
      'puandır. 20-99 sınıfındaki düşüş nedeniyle fark büyüklükle düzenli eğilim izlememektedir.')
    p(f'Sınırla tutarlı varyansla fark 1-4 sınıfında p = {p3(S1["p_tut"])} ve 20-99 sınıfında p = {p3(S3["p_tut"])} düzeyinde anlamsızdır. '
      f'Holm düzeltmesinden sonra {" ve ".join(holm_anl)} sınıflarında fark anlamlıdır, düzeltilmiş {pe(max(R["H1_holm_tut"][i] for i, g in enumerate(["1-4","5-19","20-99","100+"]) if g in holm_anl))}. '
      'Bağımsız varyansla ve dış uçta Holm düzeltmesinden sonra hiçbir sınıf ,05 düzeyinin altına inmemektedir. Benzetimde E’nin M’yi aşma olasılığı '
      f'dört senaryoda ve dört sınıfta {o(min(PE),3)} ile {o(max(PE),3)} arasındadır. En düşük olasılık 20-99 sınıfındadır '
      f'({o(lo("P_E_buyuk_M_20-99"),3)} ile {o(hi("P_E_buyuk_M_20-99"),3)}). H1’in “her büyüklük sınıfında” biçiminde önceden kurulan ifadesi '
      '1-4 ve 20-99 sınıflarında desteklenmemektedir. H1 kısmen desteklenmiştir ve desteklenen kapsam ulusal düzey ile 5-19 ve 100+ sınıflarıdır.')
    h2('3.2. Ortak Eğitim Oranının Sınırları (AS2)')
    p(f'Ortak eğitim aralığı Kanada genelinde %{v(K["L"])}-{v(K["H"])}, 1-4 çalışanlı işyerlerinde %{v(S1["L"])}-{v(S1["H"])}, 5-19 çalışanlılarda '
      f'%{v(S2["L"])}-{v(S2["H"])}, 20-99 çalışanlılarda %{v(S3["L"])}-{v(S3["H"])} ve 100+ çalışanlılarda %{v(S4["L"])}-{v(S4["H"])} düzeyindedir '
      f'(Şekil 2a). Alt sınırlar büyüklükle hiç düşmeden {v(S1["L"])}, {v(S2["L"])}, {v(S3["L"])} ve {v(S4["L"])} sırasıyla yükselmektedir. '
      f'Altı sınıf çiftinin {len(tanimli)} tanesinde büyük sınıfın alt sınırı küçük sınıfın üst sınırını aşmaktadır. Mesafe 100+ sınıfı ile 1-4 '
      f'karşısında {v(c14["mesafe"])}, 5-19 karşısında {v(c519["mesafe"])}, 20-99 karşısında {v(c100_2099["mesafe"])} puandır. 20-99 sınıfı 1-4 '
      f'sınıfının {v(c2099_14["mesafe"])}, 5-19 sınıfının {v(c2099_519["mesafe"])} puan üzerindedir. Sıralamanın tanımlanamadığı tek çift 1-4 ile 5-19 '
      f'sınıflarıdır. L, Kanada genelinde ve {", ".join(g["grup"] for g in SIN if g["L"] > g["J_bag"] and g["grup"] != "100+")} ve 100+ sınıflarında '
      f'bağımsızlık karşılaştırması olan E·M/100 değerini aşmaktadır. 100+ sınıfında E·M/100 değeri %{v(S4["J_bag"])}, alt sınır %{v(S4["L"])} '
      f'düzeyindedir. 1-4 sınıfında alt sınır (%{v(S1["L"])}) E·M/100 değerinin (%{v(S1["J_bag"])}) altında kalmaktadır.')
    p(f'“Hiçbiri” bilgisi aralıkları belirgin biçimde daraltmıştır. N dışarıda bırakılarak hesaplanan Fréchet aralığına göre daralma 1-4 sınıfında '
      f'%{v(bi["1-4"]["daralma_yuzde"])}, 5-19 sınıfında %{v(bi["5-19"]["daralma_yuzde"])}, 20-99 sınıfında %{v(bi["20-99"]["daralma_yuzde"])} ve 100+ '
      f'sınıfında %{v(bi["100+"]["daralma_yuzde"])} düzeyindedir. N bilgisi dışarıda bırakıldığında sıralama 100+ sınıfı ile iki küçük sınıf '
      f'arasında kurulabilmekte, öteki çiftlerde kurulamamaktadır. 100+ sınıfının L₀ değeri (%{v(S4["L0"])}) 1-4 ve 5-19 sınıflarının üst '
      f'sınırlarını (%{v(S1["H"])} ve %{v(S2["H"])}) “hiçbiri” seçeneğinin dışlayıcılığı varsayılmadan da aşmaktadır.')
    p(f'Sınırla tutarlı standart hatalarla kurulan %95 güven aralığı Kanada genelinde %{v(K["im_alt"])}-{v(K["im_ust"])}, 1-4 sınıfında '
      f'%{v(S1["im_alt"])}-{v(S1["im_ust"])}, 5-19 sınıfında %{v(S2["im_alt"])}-{v(S2["im_ust"])}, 20-99 sınıfında %{v(S3["im_alt"])}-{v(S3["im_ust"])} '
      f've 100+ sınıfında %{v(S4["im_alt"])}-{v(S4["im_ust"])} düzeyindedir. 100+ sınıfının güven aralığı 1-4 ve 5-19 sınıflarının güven '
      f'aralıklarından ayrışmaktadır. Ayrışma eşiği iki çift için k* = {v(c14["k_esik"],2)} ve {v(c519["k_esik"],2)} düzeyindedir ve ayrışma, '
      f'tavanların %{v(100*(c519["k_esik"]-1),0)} kadar büyütülmesinde de korunmaktadır. Kalan çiftlerde k* ≤ {v(k_diger,2)} olduğundan ayrışma, '
      'gerçek standart hataların tavanların yarısından küçük olmasını gerektirmektedir. Dış uç standart hatalarla güven aralığı 100+ sınıfında '
      f'%{v(S4["im_alt_dis"])}-{v(S4["im_ust_dis"])} düzeyine genişlemekte ve hiçbir çifti ayıramamaktadır.')
    p(f'Benzetimde 100+ sınıfının alt sınırının 1-4 sınıfının üst sınırını aşma olasılığı dört senaryoda {sira("100+","1-4")}, 5-19 sınıfı '
      f'karşısında {sira("100+","5-19")} arasındadır. 20-99 sınıfı için olasılık 1-4 karşısında {sira("20-99","1-4")}, 5-19 karşısında '
      f'{sira("20-99","5-19")}, 100+ sınıfının 20-99 karşısındaki olasılığı {sira("100+","20-99")} arasında kalmıştır. Stres sınamasında 100+ ile 1-4 '
      f'arasındaki mesafe k = 1 kaydırmada {v(s1["mesafe_tut"])} puan, k = 1,96 kaydırmada {v(s2["mesafe_tut"])} puan düzeyinde korunmuştur. 100+ ile 5-19 arasındaki mesafe {v(s3["mesafe_tut"])} ve '
      f'{v(s4["mesafe_tut"])} puanda kalmakta, 20-99 ile 1-4 arasındaki mesafe {v(s5["mesafe_tut"])} ve {v(s6["mesafe_tut"])} puana düşmektedir. H2 '
      'kısmen desteklenmiştir. Tanımlanmış sıralama altı çiftin beşinde geçerlidir. Örnekleme belirsizliği eklendiğinde 100+ sınıfının iki küçük '
      'sınıf karşısındaki üstünlüğü korunmakta, 20-99 sınıfını içeren sıralamalar belirsizliğe duyarlı kalmaktadır.')
    B.append(('figure', 'F2'))
    h2('3.3. Tüm İşyerleri İçindeki Pay ve Bileşenleri (AS3)')
    p(f'YZ kullanan ve iki role birden eğitim veren işyerlerinin tüm işyerleri içindeki payı 1-4 çalışanlı işyerlerinde %{v(S1["PL"],2)}-{v(S1["PH"],2)}, '
      f'5-19 çalışanlılarda %{v(S2["PL"],2)}-{v(S2["PH"],2)}, 20-99 çalışanlılarda %{v(S3["PL"],2)}-{v(S3["PH"],2)} ve 100+ çalışanlılarda '
      f'%{v(S4["PL"],2)}-{v(S4["PH"],2)} aralığındadır (Şekil 2b). Kanada genelinde pay %{v(K["PL"],2)}-{v(K["PH"],2)} aralığında kalmaktadır. '
      'YZ kullanan ve iki rolü eğiten işyeri, her 100 işyerinden yaklaşık iki ile dördüne karşılık gelmektedir.')
    p(f'1-4 sınıfının ayrı statüsü nedeniyle ayrıştırma önce 100+ ile 5-19 sınıfları arasında yorumlanmıştır. 100+ sınıfının YZ kullanım oranı 5-19 '
      f'sınıfınınkinin {v(c519["U_oran"],2)} katıdır. YZ kullanıcıları içindeki ortak eğitim oranının oranı {v(taban(c519["J_oran_min"]),2)} ile '
      f'{v(tavan(c519["J_oran_max"]),2)} kat arasında, tüm işyerleri içindeki payın oranı en az {v(taban(c519["pay_oran_min"]),2)} kattır. Logaritmik '
      f'ölçekte pay oranının en az %{v(100*taban(c519["rol_bileseni_payi_min"]),0)} kadarı rol kapsamı bileşeninden gelmektedir. 100+ ile 1-4 '
      f'karşılaştırmasında kullanım oranı {v(c14["U_oran"],2)}, ortak eğitim oranının oranı {v(taban(c14["J_oran_min"]),2)} ile '
      f'{v(tavan(c14["J_oran_max"]),2)} kat, pay oranı en az {v(taban(c14["pay_oran_min"]),2)} ve rol bileşeninin payı en az '
      f'%{v(100*taban(c14["rol_bileseni_payi_min"]),0)} düzeyindedir. Oranın üst ucu 1-4 sınıfının alt sınırının %{v(S1["L"])} olmasından '
      'kaynaklanmaktadır ve aralığın genişliği, en az değerlerin temkinli alt sınır biçiminde okunmasını gerektirmektedir. 20-99 ile 1-4 '
      f'karşılaştırmasında üç oran sırasıyla {v(c2099_14["U_oran"],2)}, en az {v(taban(c2099_14["J_oran_min"]),2)} ve en az {v(taban(c2099_14["pay_oran_min"]),2)} düzeyindedir. '
      f'100+ ile 20-99 karşılaştırmasında kullanım oranı {v(c100_2099["U_oran"],2)}, ortak '
      f'eğitim oranının oranı en az {v(taban(c100_2099["J_oran_min"]),2)} ve pay oranı en az {v(taban(c100_2099["pay_oran_min"]),2)} düzeyindedir. '
      f'Ölçüt altı çiftin {H3["destek_sayisi"]} tanesinde karşılanmaktadır. 20-99 ile 5-19 karşılaştırmasında kullanım oranı ({v(c2099_519["U_oran"],2)}) '
      f'ortak eğitim oranının alt sınırını ({v(taban(c2099_519["J_oran_min"]),2)}) aşmakta ve ölçüt karşılanmamaktadır. 5-19 sınıfının YZ kullanımı '
      '1-4 sınıfından düşük olduğu için iki sınıf arasında erişim bileşeni negatiftir ve ölçüt tanımlanamamaktadır.')
    p(f'Benzetimde ölçütün karşılanma olasılığı 100+ ile 1-4 çiftinde {ph3("100+","1-4")}, 100+ ile 5-19 çiftinde {ph3("100+","5-19")}, 20-99 ile '
      f'1-4 çiftinde {ph3("20-99","1-4")} arasındadır. 100+ ile 20-99 çiftinde olasılık {ph3("100+","20-99")} arasında kalmaktadır. Tüm işyerleri '
      f'içindeki payda 100+ sınıfının 1-4 ve 5-19 sınıflarının önünde yer alma olasılığı her senaryoda {o(min(lo("P_nufus_100+_1-4"), lo("P_nufus_100+_5-19")),3)} '
      'düzeyinin üzerindedir. H3 kısmen desteklenmiştir. Ölçek farkının rol kapsamında birikmesi 100+ ile 1-4 çiftinde belirsizliğe dayanıklı, '
      '100+ ile 5-19 çiftinde çekimlerin büyük çoğunluğunda geçerlidir. Ölçüt ara sınıflarda karşılanmamakta veya örnekleme belirsizliğine duyarlı kalmaktadır.')
    h2('3.4. Duyarlılık ve Yineleme Sınamaları')
    p(f'Ana sonuçlar, girdileri eksiksiz yayımlanmış {het["tam"]} alt grupta yinelenmiştir (Şekil 3 ve Ek Tablo 4). Grupların {het["iyi"]} tanesinde E, M '
      f've N tahminlerinin tamamı A-C kalite sınıfındadır, kalan gruplarda en az bir girdi D veya E sınıfındadır. Çalışan eğitiminin üst yönetici '
      f'eğitimini aştığı grup sayısı {het["E_buyuk_M"]}’tür. Ters yönlü üç grup sağlık ve sosyal hizmetler ({v(saglik["D"])} puan), iki yaş ve '
      f'altındaki işyerleri ({v(genc["D"])} puan) ve çoğunluğu yerli halklara ait işyerleridir ({v(yerli["D"])} puan). Üç farkın hiçbiri anlamlı '
      f'çıkmamıştır. Çalışan eğitimi lehine fark düzeltmesiz sınamada {len(het["E_anlamli_ham"])} grupta, Holm düzeltmesinden sonra kentsel ve özel '
      'sektör gruplarında anlamlıdır.')
    p(f'Alt grupların {het["L_gt_Jbag"]} tanesinde L, E·M/100 değerini aşmaktadır. Alt sınır N’ye mekanik biçimde bağlıdır. Kırsal işyerlerinin alt sınırı '
      f'(%{v(kir["L"])}) kentsel işyerlerininkinden (%{v(kent["L"])}) yüksektir, iki grubun E ve M oranları birbirine yakın, N oranları %{v(kir["N"])} '
      f've %{v(kent["N"])} düzeyindedir. '
      f'Alt gruplar arasında N ile L’nin sıra korelasyonu ρ = {o(het["rho_N_L"],2)} olduğundan mekanik bağ alt grupların sıralamasına hâkim '
      'olmamaktadır. Sektörler arasında YZ kullanım oranı ile ortak eğitim aralığının orta noktası arasında anlamlı sıra korelasyonu '
      f'belirlenmemiştir, ρ = {o(ss["U_orta"][0],2)}, p = {o(ss["U_orta"][1],2)}, n = {ss["n"]}. Sektör düzeyinde YZ’nin yaygınlığı eğitimin rollere '
      'yayılmasını açıklamamakta, büyüklük gradyanı sektör bileşimine indirgenememektedir.')
    p(f'İl ve büyüklük kesişiminde {il["hucre_grubu"]} hücre grubunun {il["tam"]} tanesinde tüm girdiler yayımlanmış, bunların {il["iyi"]} tanesinde '
      f'girdilerin tamamı A-C sınıfındadır ve altısı da 1-4 sınıfındadır. Aynı ildeki {il["cift"]} sınıf çiftinin {il["cift_tanimli"]} tanesinde büyük '
      f'sınıfın alt sınırı küçük sınıfın üst sınırını aşmaktadır. 1-4 veya 5-19 sınıfının 20-99 veya 100+ sınıfıyla karşılaştırıldığı {il["capraz"]} çiftin tamamında sıra '
      f'kurulmaktadır. 1-4 ile 5-19 çiftlerinde sıra {t1419[0]} ilin {t1419[1]} tanesinde kurulabilmektedir. Alberta’da 100+ sınıfının iki sınırı da '
      '20-99 sınıfının sınırlarının altında kalmakta, sınırların tam ters sıralandığı il çifti bulunmamaktadır. İki hücresi de A-C kalitesinde olan '
      'il çifti bulunmadığı için il sonuçları ek dayanak düzeyinde tutulmaktadır. '
      f'Çalışan eğitimi {il["E_M_n"]} hücrenin {il["E_gt_M"]} tanesinde üst yönetici eğitiminden '
      'yüksektir (Ek Tablo 5). Hipotez sınamalarının tüm katmanları Tablo 5’te özetlenmiştir.')
    B.append(('figure', 'F3'))
    B.append(('table', 'T5'))

    # ===================================================== 4. TARTIŞMA
    h1('4. TARTIŞMA')
    p('Sonuçların ilk yorumu, YZ’nin işyerine girişinde ölçeğin erişimden çok yerleşme aşamasında belirleyici olmasıdır. Erken YZ kullanımının '
      'büyük firmalarda toplandığı ABD verisi benzer yöndedir (McElheran vd., 2024). Kanada tablolarında kullanım farkı görece küçük kalmakta, '
      'ölçütün karşılandığı sınıf çiftlerinde ölçek farkının büyük kısmı eğitimin rollere yayılmasında birikmektedir. İki sonuç arasındaki farkın olası nedeni, iki çalışmanın benimsemenin farklı aşamalarını '
      'ölçmesidir. 2018 verisi benimsemenin ilk dalgasını, 2026 verisi kullanımın yaygınlaştığı ve örgüte yerleşme sorununun belirginleştiği dönemi '
      'temsil etmektedir. Tamamlayıcı ve ölçülmesi güç yatırımların genel amaçlı teknolojilerin ilk yıllarında gecikmeli biriktiği öngörüsü yorumla '
      'tutarlıdır (Brynjolfsson vd., 2021).')
    p('Sosyal dönüşüm açısından sonuç, dijital eşitsizliğin teknoloji olgunlaştıkça erişimden kullanım biçimine kaydığı görüşüyle uyumludur '
      '(van Deursen ve van Dijk, 2014). Ülkeler arası veride YZ’nin var olan dijital uçurumu derinleştirdiği belirlenmiştir (Alderete, 2026). Kanada '
      'sonuçları aynı eğilimin örgüt içi biçimini eklemektedir: 100+ ile 5-19 sınıfları arasında YZ kullanımı iki kata yaklaşmayan farkla '
      'ayrışırken öğrenmenin iki role birlikte ulaşması belirgin biçimde ayrışmaktadır. Benzerliğin olası nedeni, her iki düzeyde de dönüşümün getirisinin tamamlayıcı '
      'kaynaklara sahip birimlerde toplanmasıdır. Farkın kaynağı analiz düzeyidir. Ülke çalışmaları altyapı ve gelir farklarını, Kanada tabloları ise '
      'aynı ülke içindeki işyerleri arasındaki öğrenme farkını ölçmektedir.')
    p('Çalışan eğitiminin üst yönetici eğitiminden yaygın çıkması, teknolojinin sonuçlarını üretimin görev içeriği üzerinden açıklayan görev '
      'temelli yaklaşımla tutarlıdır (Acemoglu ve Restrepo, 2019). Alman işyerlerinde YZ benimsemesinin ardından sürekli eğitimin yüksek becerili çalışanlara yöneldiği '
      'belirlenmiştir (Muehlemann, 2025). Kanada tablolarındaki örüntü, kaymanın yönetici katmanına eşit yoğunlukta ulaşmadığını eklemektedir. '
      'Benzerliğin nedeni, iki ülkede de eğitimin YZ’yi doğrudan işleten personelin ihtiyacına göre planlanması olabilir. Farkın olası nedeni, Alman '
      'verisinin çıraklık sisteminden oluşan kurumsal eğitim altyapısına dayanmasıdır. ABD’nin iki haftalık anketinde de YZ’ye uyum için yapılan '
      'örgütsel değişiklikler arasında personel eğitimi sık görülmüştür (Bonney vd., 2024). Üç ülkedeki ortak örüntü, eğitimin YZ benimsemesine '
      'eşlik eden sık örgütsel tepkilerden biri olduğunu düşündürmektedir. Yanıtlar YZ’ye atfedilmiş eğitimi ölçtüğü için tutarlılık, mekanizmanın '
      'kanıtından çok yönün kuramla uyumunu belirtmektedir.')
    p('Ters yönlü alt gruplar ve anlamsız sınıf farkları, H1’in geçerlik sınırlarını belirlemektedir. Genç işyerlerinde ve sağlık ve sosyal '
      'hizmetlerde üst yönetici eğitimi çalışan eğitimine eşit veya ondan yüksektir. Yeni kurulmuş işyerlerinde kurucu ile yönetici çoğu zaman tek '
      'kişi olduğundan YZ eğitimi doğrudan yönetim katmanına yönelmiş olabilir. Yorum, ABD’de genç firmalarda YZ kullanımının eğitimli ve kıdemli '
      'sahiplerle eşleştiği sonucuna yakındır (McElheran vd., 2024). Üst kademeler kuramına göre stratejik tercihleri üst yöneticinin bilişsel '
      'tabanı biçimlendirmektedir (Hambrick ve Mason, 1984). YZ kararını veren ile YZ’yi işleten kişinin aynı olduğu işyerinde öğrenmenin önce üst '
      'yöneticiye yönelmesi kuramla tutarlıdır. Sağlık hizmetlerinde mesleki lisans ve düzenleme yükü, YZ’ye dair tercihlerin yönetim düzeyinde '
      'toplanmasıyla açıklanabilir. Yerli halklara ait işyerlerindeki ters fark E kalite sınıfındaki girdilere dayandığı için örnekleme '
      'gürültüsünden ayrıştırılamamaktadır. H1’in görev temelli mekanizması rol ayrışmasını varsaydığı için hipotezin geçerlik alanı rolleri '
      'ayrışmış olgun işyerleriyle sınırlanmaktadır. 20-99 sınıfındaki düşüş, E’nin M’yi aşma olasılığının en düşük olduğu sınıfta görülmektedir '
      've olası nedenleri yayımlanmış veriyle sınanamamaktadır.')
    p('Ölçek gradyanının yönü literatür çerçevesinde değerlendirilmelidir. Kanada’nın farklı resmî anketinde YZ benimseme olasılığı firma büyüklüğüyle düzenli artmıştır '
      '(Li ve Liu, 2026). ABD’nin iki haftalık anketinde kullanım ile büyüklük arasındaki bağ monoton seyretmemiştir (Bonney vd., 2024). Kanada '
      'tablolarında da YZ kullanımı 5-19 sınıfında 1-4 sınıfının altındadır ve kullanım gradyanı monoton seyretmemektedir. Ortak eğitimin alt '
      'sınırı ise monoton artmaktadır, 100+ ile 20-99 arasındaki sıralama örnekleme belirsizliğine duyarlı kalmaktadır. Sonuç, çelişkili görünen iki literatür çizgisini uzlaştıran açıklama sunmaktadır: ölçek, YZ’ye erişimden çok '
      'YZ’nin örgüte yerleşme biçimini ayrıştırmaktadır. Eğitimde ölçek ekonomisini çok ülkeli veride belirleyen çalışma açıklamaya kuramsal dayanak '
      'vermektedir (Almeida ve Aterido, 2015). En küçük işyerlerindeki görece yüksek kullanım, bilgi yoğun küçük hizmet işletmelerinin üretken YZ '
      'araçlarına erken geçişiyle açıklanabilir, tablolar bileşimi ayrıştırmaya izin vermemektedir.')
    p('Ortak gerçekleşmenin ölçümü açısından sonuçlar, mikro veriye dayalı çalışmalarla karşılaştırılabilir niteliktedir. Slovak firmalarında YZ '
      'kaynaklı iş yaratma ve iş kaybının birlikte görülme olasılığı, iki olayın rastlantıyla birlikte görülme düzeyinin çok üzerinde hesaplanmıştır '
      f'(Štetka vd., 2026). Kanada tablolarında mikro veri bulunmadığı için ortak oran noktasal gözlenememiş, büyük işyerlerinde aralık {v(bi["100+"]["gen_N_ile"])} '
      'puana kadar daralmıştır. Dar aralık, büyük işyerlerinde iki eğitimin çoğunlukla aynı işyerlerinde toplandığını belirtmektedir. Alt sınırın '
      'bağımsızlık karşılaştırmasını aşmasının iki açıklaması vardır. Birinci açıklama, işyerinin iki rolü birlikte planlayan eğitim tercihidir. '
      'İkinci açıklama, sınıf içinde çalışan ve yönetici sayısı arttıkça en az bir kişinin eğitilme olasılığının mekanik biçimde yükselmesidir. '
      'Yayımlanmış tablolar iki açıklamayı ayrıştırmaya izin vermemektedir. 1-4 sınıfında bağımsızlık değeri tanımlı aralığın içinde kaldığı için '
      'bu sınıfta iki eğitimin birlikte planlanıp planlanmadığına dair yayımlanmış veriden yön çıkarılamamaktadır.')
    h2('4.1. Kuramsal Katkılar')
    p('Birinci katkı, örgütsel tamamlayıcılık yaklaşımına rol boyutunun eklenmesidir. Bilgi teknolojisi ile örgütsel yeniden yapılanmanın '
      'tamamlayıcılığı firma düzeyinde belirlenmiştir (Bresnahan vd., 2002). Kanada sonuçları, tamamlayıcılığın ön koşulu olan roller arası eğitim '
      'birlikteliğinin ölçekle keskin biçimde değiştiğini belirlemiştir. Tamamlayıcılık kuramına “rol kapsamı” adlı sınır koşulu eklenmektedir. '
      'Koşul, getiri kanıtı taşımamakta, getirinin gerçekleşebileceği örgütsel zemini tanımlamaktadır.')
    p('İkinci katkı, üst kademeler kuramı ile özümseme kapasitesi kuramının ölçek boyutunda birleştirilmesidir. Örgüt düzeyindeki özümseme '
      'kapasitesi üyelerin bireysel kapasitelerinin toplamından ibaret olmayıp örgüt içindeki uzmanlık çeşitliliğine bağlanmaktadır (Cohen ve '
      'Levinthal, 1990). Küçük işyerlerindeki düşük ortak eğitim oranı, YZ bilgisinin uygulayıcı ile yönetici arasında paylaşılmadığı veya iki rolün '
      'tek kişide birleştiği iki farklı yapıya karşılık gelebilir. İkinci yapıda düşük oran örgütsel ihmalden çok ölçeğin tanımsal sonucudur ve '
      'eşitsizlik göstergesi sayılmamaktadır. İki yapı takip eden çalışmalarda sahip-yönetici rol birleşmesi ölçülerek ayrıştırılabilir.')
    p('Üçüncü katkı, sosyal dönüşüm tartışmasına örgüt içi birikim mekanizmasının eklenmesidir. Sosyal dönüşüm, farklı toplumsal-mekânsal düzeyler '
      'arasındaki aracılıklarla işleyen çok düzeyli süreç biçiminde kuramsallaştırılmıştır (Castles, 2010). Çalışma, işyerini bu aracılık düzeylerinden '
      'biri olarak ölçmekte ve ölçütün karşılandığı sınıf çiftlerinde ölçek farkının logaritmik ölçekte büyük kısmının erişimden çok öğrenmenin '
      'rollere yayılmasından geldiğini hesaplamaktadır.')
    h2('4.2. Yöntemsel Katkılar')
    p('Yöntemsel katkı, çoklu yanıtlı resmî anket sorularından ortak yaygınlığın bağımlılık varsayımı olmadan sınırlandırılmasıdır. Kısmi tanımlama, '
      'varsayımların bilgi içeriğini saydam biçimde görmeye olanak veren bir çıkarım yaklaşımıdır (Tamer, 2010). “Hiçbiri” yanıtının getirdiği ek kısıt en büyük sınıfta aralığı '
      f'%{v(bi["100+"]["daralma_yuzde"])} oranında daraltmıştır. Standart hata tavanlarının sınırla tutarlı korelasyonlarla birleştirilmesi ve '
      'ayrışma eşiğinin sunulması, kesin standart hataları yayımlanmayan tablolarda belirsizliğin saydam sunumuna imkân vermektedir. Veri seti '
      'güvenilirliği için uygulanan toplulaştırma ve çapraz tablo sınaması da sentetik veri endişesinin yaygınlaştığı dönemde yeniden uygulanabilir '
      'denetim aracıdır.')
    h2('4.3. Dijital İş Yönetimi ve Türkiye İçin Çıkarımlar')
    p('Çıkarımlar sınıf düzeyindeki betimsel sonuçlardan türetildiği için işyeri düzeyinde sınanacak hipotez ve politika tasarımı önermeleri '
      'niteliğindedir. Yöneticiler için ilk önerme, YZ yatırım planlarında eğitim bütçesinin rol bazında izlenmesidir. YZ okuryazarlığını '
      'yöneticiler, orta kademe ve teknik olmayan personel için ayrı ölçen araçlar önerilmiştir (Benlian ve Pinski, 2026). Kurum genelinde YZ '
      'okuryazarlığının ölçeklendirilmesini platform, insan ve yönetişim katmanlarının zaman içinde sıralanması biçiminde inceleyen modeller de '
      'mevcuttur (Benlian vd., 2026). Rolleri ayrışmış küçük işletmeler için ikinci önerme, eğitimin çalışanla sınırlı kaldığı işyerlerinde YZ '
      'tercihlerinin iş modeline taşınmasının gecikebileceği yönündeki hipotezdir.')
    p('Türkiye için çıkarımlar dikkatli aktarım gerektirmektedir. Türkiye’deki imalat KOBİ’lerinde YZ tabanlı karar destek sistemlerinin '
      'benimsenmesine giden eşsonuçlu üç yapılanmanın hepsinde üst yönetim desteği zorunlu koşul çıkmıştır (Turan, 2026). Sonuç, Kanada’da küçük '
      'işyerlerinde gözlenen düşük üst yönetici eğitimi oranının Türkiye’de de benimsemenin önünde darboğaz olabileceğini düşündürmektedir. '
      'Dijital dönüşümün meslekler üzerindeki sonuçlarını tartışan çalışmalar yetkinlik ihtiyacını öne almakta, ihtiyacın işyeri ölçeğine göre '
      'ölçümüne girmemektedir (Akbaş ve Altunışık, 2025). Türkçe sosyal dönüşüm literatürü YZ’nin sosyal güvenlik ve emek üzerindeki sonuçlarını '
      'dijital sermayeye erişim üzerinden tartışmaktadır (Atatanır, 2026). Türkiye’de girişimlerin bilişim teknolojisi kullanımını izleyen resmî '
      'araştırmalara YZ kaynaklı çalışan ve üst yönetici eğitimini ayrı seçenekler biçiminde soran madde eklenmesi, Kanada için hesaplanan sınırların '
      'Türkiye verisiyle hesaplanmasına imkân verecektir.')
    p('Politika tasarımı için üçüncü önerme, KOBİ destek programlarında YZ yatırımı ile yönetici eğitiminin eşleştirilerek desteklenmesinin sınanmasıdır. Kanada '
      'sonuçlarına göre küçük ve büyük işyerleri arasındaki fark YZ kullanımında ortak eğitim payındakinden küçüktür ve asıl açık eğitimin yönetici '
      'katmanına ulaşmasında belirmektedir. Desteklerin donanım ve yazılım alımıyla sınırlı tutulması açığı kapatmayabilir. En küçük işyerlerinde sahip ile yöneticinin tek kişi olabileceği ve dış '
      'danışman kullanımının kurum içi eğitimin yerini alabileceği, destek koşullarının tasarımında hesaba katılacak etkenlerdir. Destek tasarımında başarı ölçütünün YZ kullanan işyeri '
      'sayısından, YZ kullanan ve iki rolü eğiten işyeri sayısına genişletilmesi, dönüşümün küçük işletmeler aleyhine birikmesini izlemeyi '
      'kolaylaştırabilir.')
    h2('4.4. Sınırlılıklar ve Takip Eden Araştırmalar')
    p('İç geçerlik açısından birinci sınır, ortak oranın noktasal gözlenememesidir. Sunulan aralıklar keskindir, 1-4 ve 20-99 sınıflarında geniştir. '
      'İkinci sınır, standart hataların kesin tahminlerinin bilinmemesi ve harf sınıfı aralıklarıyla yetinilmesidir. Tavan kuralı sınamaları koruyucu '
      'yapmakta, güven aralıklarının kapsama olasılığı da sınırların kırılma noktalarına yakın değerlerde yaklaşık kalmaktadır. Üçüncü sınır, tek '
      'yanıtlayıcıdan toplanan ve “YZ nedeniyle” yapılan değişiklikleri soran sorunun algıya dayanmasıdır. YZ’ye atfedilen eğitimin bir kısmı genel '
      'dijital eğitim olabilir. Risk iki eğitim seçeneğini aynı yönde etkilediği için E ile M arasındaki karşılaştırmaya daha az yansımaktadır. '
      'Dördüncü sınır, “bilmiyorum” yanıtlarının yayımlanmamasıdır ve yanıtlar alt sınırı temkinli yönde etkilemektedir. “Hiçbiri” seçeneğinin '
      'dışlayıcılığı veri üretiminde ihlal edilmiş olsaydı L yukarı yanlı olurdu, 100+ sınıfının iki küçük sınıf karşısındaki üstünlüğü N '
      'kullanılmadan da korunmaktadır.')
    p('Yapı geçerliği açısından beşinci sınır, büyüklük sınıflarının işletme sahiplerini saymamasıdır. 1-4 sınıfında sahip, yönetici ve çalışan '
      'rolleri tek kişide birleşebildiği için iki seçeneğin birlikte işaretlenmemesi örgütsel tercihten çok rol yapısını yansıtabilir. 1-4 sınıfı '
      'ayrı statüde yorumlanmış, ana çıkarımlar 5-19, 20-99 ve 100+ sınıflarının karşılaştırmasına dayandırılmıştır. Altıncı sınır, ikili işyeri göstergelerinin çalışan ve '
      'yönetici sayısıyla mekanik biçimde yükselmesidir. Kişi düzeyindeki eğitim olasılığı yayımlanmadığı için ölçek farkının bir kısmı kişi '
      'sayısından kaynaklanabilir. Yedinci sınır, büyük işyerlerinin YZ’den bağımsız kurumsallaşmış eğitim politikalarıdır. Kesitsel '
      'toplulaştırılmış tablolar çok değişkenli kontrole izin vermediği için ölçek ile ortak eğitim arasındaki bağın bir kısmı kurumsal olgunluk '
      've eğitim bütçesi gibi gözlenmeyen değişkenlerden kaynaklanabilir.')
    p('Dış geçerlik açısından sonuçlar, Kanada’da adresi ve çalışanı olan işletme ve kuruluşlar evreniyle sınırlıdır. Kamu yönetimi, eğitim hizmetleri '
      've hastaneler evren dışındadır. Eğitimin üretkenlik, '
      'ücret veya istihdam üzerindeki sonuçları tasarımın konusu dışında kalmaktadır.')
    p('Takip eden çalışmalar için dört sınanabilir soru belirlenmiştir. (1) İşyeri mikro verisiyle E ve M’nin ortak dağılımı doğrudan hesaplandığında '
      'ortak oran Kanada için hesaplanan aralıkların içinde kalmakta mıdır? (2) Küçük işyerlerindeki düşük ortak oranın ne kadarı sahip ile '
      'yöneticinin tek kişi olmasından, ne kadarı kişi sayısının mekanik etkisinden kaynaklanmaktadır? (3) İki rolün birlikte eğitilmesi, YZ '
      'kullanımının sonraki dalgalarda sürmesini ve üretkenlik kazancını yordamakta mıdır? (4) Türkiye’de benzer soru yapısıyla toplanan veri, '
      'Kanada’dakine benzer biçimde ölçek farkının rol kapsamında biriktiğini sergilemekte midir? Anketin son dalgası 2026 ilkbaharında toplandığı '
      'için soruların yeni veri kaynaklarıyla yanıtlanması takip eden çalışmalar için rehber olacaktır (Statistics Canada, 2026a).')

    # ===================================================== SONUÇ
    h1('SONUÇ')
    p('Çalışma, YZ kaynaklı sosyal dönüşümde eğitimin üst yönetim katmanına ulaşıp ulaşmadığını ve ulaşmanın işyeri büyüklüğüne göre nasıl '
      'değiştiğini Kanada’nın 2026 yılı resmî işletme anketi verisiyle sorgulamıştır. Çözülen sorun, resmî tablolarda ayrı ayrı yayımlanan çalışan '
      've üst yönetici eğitimi oranlarından iki rolü birden eğiten işyerlerinin oranına dair güvenilir sonuç çıkarmaktır. Kısmi tanımlama yöntemi '
      'soruya bağımlılık varsayımı yapmadan yanıt vermiş, “hiçbiri” yanıtının bilgisi sınırları belirgin biçimde daraltmıştır.')
    p(f'Sonuçlar üç noktada toplanmaktadır. YZ kullanan işyerlerinde çalışan eğitimi üst yönetici eğitiminden yaygındır, fark ulusal düzeyde ve '
      f'5-19 ile 100+ sınıflarında anlamlı, 1-4 ve 20-99 sınıflarında anlamsızdır. İki role birden eğitim veren işyerlerinin oranı 5-19 çalışanlı '
      f'işyerlerinde en çok %{v(S2["H"])} iken 100 ve üzeri çalışanlı işyerlerinde en az %{v(S4["L"])} düzeyindedir ve üstünlük örnekleme '
      f'belirsizliği eklendiğinde de korunmaktadır. Tüm işyerleri içindeki ortak eğitim payı aynı iki sınıf arasında en az '
      f'{v(taban(c519["pay_oran_min"]),2)} kat, YZ kullanımı {v(c519["U_oran"],2)} kat farklıdır ve logaritmik farkın en az '
      f'%{v(100*taban(c519["rol_bileseni_payi_min"]),0)} kadarı eğitimin rollere yayılmasından gelmektedir. Ölçüt 20-99 ile 5-19 karşılaştırmasında '
      'karşılanmamaktadır. Sonuçlar, rolleri ayrışmış işyerlerinde YZ’nin toplumsal dönüşümdeki rolünün teknolojiye erişimden çok örgüt içinde '
      'bilginin kime ulaştığıyla bağlantılı olduğunu düşündürmektedir.')
    p('Kuramsal açıdan çalışma, örgütsel tamamlayıcılık yaklaşımını rol kapsamı kavramıyla genişletmekte, üst kademeler ile özümseme kapasitesi '
      'kuramlarını ölçek boyutunda bir araya getirmekte ve sosyal dönüşüm literatürüne işyerini aracı düzey olarak eklemektedir. Kuramsal sonucun '
      'dayanağı, ortak eğitimin alt sınırının ölçekle monoton artması ve ölçütün karşılandığı çiftlerde ölçek farkının rol kapsamı bileşeninde '
      'birikmesidir. Rol ayrışması H1 ve H2’nin sınır koşuludur. Yöntemsel açıdan '
      'çalışma, çoklu yanıtlı resmî anket sorularından ortak yaygınlığın dürüst aralıklarla sunulabildiğini ve veri setlerinin özgünlüğünün '
      'toplulaştırma kısıtlarıyla denetlenebildiğini belgelemektedir.')
    p('Uygulamalı açıdan dijital iş yönetimi için üç önerme belirmektedir. YZ yatırımının çalışan ve yönetici eğitimiyle eşleştirilerek '
      'planlanması, KOBİ destek programlarında yönetici eğitiminin ayrı bileşen biçiminde yer alması ve Türkiye’nin resmî işletme istatistiklerine '
      'rol düzeyinde eğitim sorularının eklenmesi önerilmektedir. Önermeler sınıf düzeyindeki betimsel sonuçlardan türetilmiştir ve işyeri '
      'düzeyinde nedensel etki iddiası taşımamaktadır. Üç önerme de Kanada verisinden aktarılan, Türkiye verisiyle sınanması gereken hipotezlerdir.')
    p('Bilgi sistemleri ve yönetim yazınına katma değer, YZ benimsemesini izleyen göstergelerin örgüt içindeki yayılımı da kapsaması gerektiğini '
      'sayısal dayanakla göstermektir. İşletme grupları arasındaki benimseme farkı, eğitimin yönetici katmanına ulaşmasındaki farkın gerisinde '
      'kalabilmektedir. Kanada sonuçları, YZ kaynaklı toplumsal dönüşümün eşitlikçi seyretmesinin teknolojinin yanında öğrenmenin de işyerinin yönetim '
      'katmanına ulaşmasıyla bağlantılı olabileceğini düşündürmektedir.')
    p('Veri ve kod erişilebilirliği: Çalışmada işlenen veri Statistics Canada Açık Lisansı ile yayımlanmıştır. Ham veri, analiz kodları, '
      f'benzetim çıktıları ve literatür tarama dosyaları {DEPO} adresinde erişime açıktır.')
    return oz, abstract, B


def genisletilmis(R):
    A, C, ST, mc, lo, hi = ortak(R)
    K, S1, S2, S3, S4 = A['Kanada geneli'], A['1-4'], A['5-19'], A['20-99'], A['100+']
    H3 = R['H3']; het = R['het_ozet']; il = R['il_ozet']
    c14, c519, c2099_519 = C[('100+', '1-4')], C[('100+', '5-19')], C[('20-99', '5-19')]
    s2 = ST[('100+', '1-4', 1.96)]
    PE = [m[k] for m in mc for k in m if k.startswith('P_E_buyuk')]
    holm_anl = [g for g, p in zip(['1-4', '5-19', '20-99', '100+'], R['H1_holm_tut']) if p < 0.05]
    n_kod = len(__import__('tablolar').KODLAMA)
    B = []
    B.append(('h1', '1. INTRODUCTION'))
    B.append(('p', 'Artificial intelligence (AI) is moving quickly into the way firms produce goods and deliver services, and in Canada the share of '
                   'businesses using AI reached 19.2% in the second quarter of 2026. This entry is the workplace face of a wider social transformation. '
                   'Task-based theory explains how automation moves tasks from labour to capital and how new tasks restore demand for labour, and the '
                   'digital divide literature finds that, as a technology matures, differences in use mirror existing social inequalities. Whether new '
                   'knowledge reaches both the people who operate AI and the executives who decide how it enters the business model is a question about '
                   'the equity of the transformation. Recent studies look at employees and managers separately, and joint training of both roles in one '
                   'workplace remains open.'))
    B.append(('p', f'The study builds on social transformation research, task-based theory, organisational complementarity, upper echelons theory, '
                   f'absorptive capacity and the scale economics of training. A coded set of {n_kod} studies from two rounds of Crossref searches, targeted '
                   'additions and a journal archive search is synthesised under five themes. Three gaps follow: complementarity has not been measured '
                   'across roles, official multiple-response tables have not been used to bound joint prevalence, and the size gap in AI-related learning '
                   'has not been split into access and role coverage. The hypotheses state that employee training exceeds executive training (H1), that '
                   'the joint training interval shifts upwards with size (H2), and that the large-to-small ratio of joint training among AI users exceeds '
                   'the ratio of AI use (H3).'))
    B.append(('h1', '2. METHODS'))
    B.append(('p', 'The data are two official tables from the second quarter 2026 Canadian Survey on Business Conditions released by Statistics Canada on '
                   '27 May 2026: table 33-10-1167-01 on AI use (U) and table 33-10-1168-01 on changes due to AI, among them training existing employees (E), '
                   'training existing executives (M) and “none” (N). E, M and N refer to AI users, U refers to all businesses, and size classes exclude '
                   'owners. The joint rate J is not published. Without any dependence assumption, J lies between L = max(0, E + M + N − 100) and '
                   'H = min(E, M), and the population share lies between U·L/100 and U·H/100. The unpublished “don’t know” share can only raise the true '
                   'lower bound.'))
    B.append(('p', 'Uncertainty was treated with standard-error ceilings implied by the quality grades. One-sided z tests for H1 used independent, '
                   'bound-consistent and outer-case variances with Holm correction. Imbens-Manski intervals were built with bound-consistent '
                   'correlations, and a threshold k* gives the largest scaling of the ceilings at which two classes still separate. A 200,000-draw Monte '
                   'Carlo simulation under four dependence scenarios and stress tests complete the analysis. Nine checks showed that the files are '
                   'byte-identical to the agency release and internally consistent, so the data were used as the main evidence.'))
    B.append(('h1', '3. RESULTS'))
    B.append(('p', f'Among AI users, {en(K["E"])}% trained employees and {en(K["M"])}% trained executives. The {en(K["D"])}-point national gap is '
                   f'different from zero (bound-consistent z = {en(K["z_tut"],2)}). The gap is positive in every class, from {en(S1["D"])} points (1-4) '
                   f'to {en(S4["D"])} points (100+), with a drop in the 20-99 class. It remains different from zero after Holm correction in the '
                   f'{" and ".join(holm_anl)} classes and is not different from zero in the 1-4 and 20-99 classes. H1 is partially supported, and its '
                   'supported scope is the national level and the 5-19 and 100+ classes.'))
    B.append(('p', f'The joint training interval is {en(S1["L"])}-{en(S1["H"])}% for 1-4 employees, {en(S2["L"])}-{en(S2["H"])}% for 5-19, '
                   f'{en(S3["L"])}-{en(S3["H"])}% for 20-99 and {en(S4["L"])}-{en(S4["H"])}% for 100 or more. In five of six pairs the lower bound of the '
                   f'larger class exceeds the upper bound of the smaller one. The confidence interval of the 100+ class separates from those of the 1-4 '
                   f'and 5-19 classes (k* = {en(c14["k_esik"],2)} and {en(c519["k_esik"],2)}). Orderings that involve the 20-99 class are sensitive to '
                   'sampling error. H2 is partially supported.'))
    B.append(('p', f'Across all workplaces, the share that uses AI and trains both roles is {en(S2["PL"],2)}-{en(S2["PH"],2)}% for the 5-19 class and '
                   f'{en(S4["PL"],2)}-{en(S4["PH"],2)}% for the largest. Because owners are not counted and one person may hold every role in the 1-4 '
                   'class, the decomposition is read first for the 100+ and 5-19 classes. AI use differs by a factor of '
                   f'{en(c519["U_oran"],2)}, the joint training rate among users by {en(taban(c519["J_oran_min"]),2)} to {en(tavan(c519["J_oran_max"]),2)} '
                   f'and the population share by at least {en(taban(c519["pay_oran_min"]),2)}, so at least '
                   f'{en(100*taban(c519["rol_bileseni_payi_min"]),0)}% of the log gap comes from role coverage. The criterion holds in {H3["destek_sayisi"]} '
                   'of six pairs and fails between the 20-99 and 5-19 classes, and H3 is partially supported.'))
    B.append(('h1', '4. DISCUSSION'))
    B.append(('p', 'The size gap in AI use is moderate, while the size gap in training that reaches the executive layer is wide. The pattern fits evidence '
                   'that early AI use clusters in large firms and matches the digital divide argument that inequality moves from access to forms of use. '
                   'It also reconciles mixed findings on firm size: the use gradient is not monotonic, but the lower bound of joint training is. The '
                   'study adds role coverage as a boundary condition to complementarity theory and treats joint training as a necessary condition for '
                   'complementarity, not as proof of its returns.'))
    B.append(('p', 'In the smallest class, owners are not counted as employees and one person may hold every role, so low executive training there '
                   'reflects scale more than neglect. Young firms and health care show the reverse gap, where the person who decides on AI is often the '
                   'person who uses it, which marks role separation as the boundary of H1. The lower bound rests on “none” being exclusive in the '
                   'questionnaire, and the largest class stays above the two small classes without it. Managerial and policy points are propositions for '
                   'firm-level testing. Limits include the lack of microdata, grade ceilings, single respondent attribution, unobserved training policies '
                   'of large firms and the Canadian scope.'))
    B.append(('h1', 'CONCLUSION'))
    B.append(('p', 'AI adoption figures alone hide how far learning spreads inside the organisation. Measuring adoption together with employee and executive '
                   'training, and reporting joint prevalence with bounds when microdata are not available, gives public programmes and managers a more '
                   f'accurate picture of the social reach of AI. Code and data are available at {DEPO}.'))
    return B
