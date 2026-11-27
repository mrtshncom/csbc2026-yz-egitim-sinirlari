# Yapay zekâ kullanan işyerlerinde rol temelli eğitim: kısmi tanımlama

Bu depo, “Yapay Zekâ Kullanan İşyerlerinde Rol Temelli Eğitim Açığı: Kanada’da İşyeri Büyüklüğüne Göre Kısmi Tanımlama” başlıklı
makalenin verisini, kodunu, benzetim çıktılarını ve literatür tarama dosyalarını içermektedir.

## Araştırma soruları

- **AS1.** YZ kullanan işyerlerinde çalışan eğitimi (E) ile üst yönetici eğitimi (M) arasındaki fark işyeri büyüklüğüne göre nasıl değişmektedir?
- **AS2.** İki role birden eğitim veren işyerlerinin oranının alt ve üst sınırları nelerdir ve sınırlar büyüklük sınıfları arasında sıralanabilmekte midir?
- **AS3.** YZ kullanım oranı (U) hesaba katıldığında, YZ kullanan ve iki rolü birden eğiten işyerlerinin tüm işyerleri içindeki payı hangi aralıktadır?

## Yöntem özeti

Ortak oran J yayımlanmadığı için kısmi tanımlama sınırları kullanılmıştır:

- Fréchet alt sınırı: `L0 = max(0, E + M − 100)`
- “Hiçbir değişiklik yapılmadı” (N) bilgisiyle daraltılmış alt sınır: `L = max(0, E + M + N − 100)`
- Üst sınır: `H = min(E, M)`
- Tüm işyerleri içindeki pay: `[U·L/100, U·H/100]`

Örnekleme belirsizliği StatCan kalite harflerinden türetilen standart hata tavanlarıyla (A 2,5, B 5, C 7,5, D 10, E 15 puan),
Holm düzeltmeli tek yönlü z sınamalarıyla, Imbens-Manski güven aralıklarıyla ve 200.000 çekimli benzetimle (tohum 20261127,
dört bağımlılık senaryosu) ölçülmüştür.

## Veri seti kartı (özet)

| Alan | Bilgi |
|---|---|
| Kaynak | Statistics Canada, Canadian Survey on Business Conditions, 2026 ikinci çeyrek |
| Tablolar | 33-10-1167-01 (YZ kullanımı), 33-10-1168-01 (YZ kaynaklı eğitim ve personel değişiklikleri) |
| Kalıcı tanımlayıcı | https://doi.org/10.25318/3310116701-eng, https://doi.org/10.25318/3310116801-eng |
| Yayım ve saha dönemi | Yayım 27 Mayıs 2026, saha 1 Nisan-6 Mayıs 2026, anket kodu 5318 |
| Evren | Kanada’da faal, adresi ve çalışanı olan işyerleri (kamu yönetimi, eğitim hizmetleri, hastaneler ve bazı sektörler dışarıda) |
| Lisans | Statistics Canada Açık Lisansı |
| Sentetiklik sınaması | Dokuz sınama (T1-T9) geçilmiştir, veri resmî yayının kendisidir |

## Klasörler

| Klasör | İçerik |
|---|---|
| `veri/t1167`, `veri/t1168` | Kurumdan indirilen ham CSV ve üst veri dosyaları |
| `veri/arsiv` | Özgün ZIP arşivleri, `veri/arsiv_ozetleri.sha256` SHA-256 kayıtları |
| `veri/kaynak_dogrulama` | DataCite kayıtları, küp üst verisi, anket tanımı, soru formu ve yayım duyurusu |
| `analiz` | Veri hazırlama, analiz ve benzetim, şekil, tablo, kaynakça ve arşiv doğrulama kodları |
| `cikti` | `sonuclar.json` (tüm sayısal sonuçlar), uzun biçimli veri, alt grup tablosu, şekiller, kaynak-kanıt tablosu |
| `literatur` | Crossref sorgu dosyaları, ham sonuçlar, eleme tablosu, kaynak kayıtları ve özetler |

## Yeniden üretim

```sh
python -m pip install -r requirements.txt
./calistir.sh                                # veri hazırlama, analiz, benzetim, şekiller ve tablolar
python -I analiz/arsiv_dogrula.py .          # T1: arşivleri yeniden indirip SHA-256 ve CSV eşliğini sınar
python -I analiz/kaynakca.py                 # kaynakçayı Crossref ve DataCite kayıtlarından üretir
```

Analiz Python 3.13 ile yürütülmüştür. `calistir.sh` çıktısı depodaki `cikti/sonuclar.json` dosyasıyla birebir aynıdır.

## Literatür taraması

`literatur/tarama.py` 14 Crossref sorgusunu çalıştırır (27 Kasım 2026), `literatur/eleme.py` başlık ve özet eleme kurallarını uygular,
`literatur/getir.py` ve `literatur/oa.py` seçilen kaynakların Crossref kayıtlarını ve özetlerini indirir. Kodlanmış 35 çalışmalık küme ve
kodlama formu makalenin Ek Tablo 2 ve Ek Tablo 3’ündedir.
