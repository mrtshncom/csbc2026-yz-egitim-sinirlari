"""T1 sınaması: StatCan arşivlerini kurum sunucusundan yeniden indirir, SHA-256 özetlerini depodaki kayıtla ve
açılan CSV dosyalarını veri klasöründeki kopyalarla karşılaştırır. Çalıştırma: python -I analiz/arsiv_dogrula.py <depo_koku>"""
import sys, os, hashlib, io, zipfile, urllib.request

KOK = sys.argv[1] if len(sys.argv) > 1 else '.'
kayit = dict(reversed(l.split()) for l in open(os.path.join(KOK, 'veri', 'arsiv_ozetleri.sha256'), encoding='utf-8') if l.strip())
for tablo, klasor in (('33101167', 't1167'), ('33101168', 't1168')):
    ad = f'{tablo}-eng.zip'
    ham = urllib.request.urlopen(urllib.request.Request(f'https://www150.statcan.gc.ca/n1/tbl/csv/{ad}',
                                                        headers={'User-Agent': 'arsiv-dogrulama/1.0'}), timeout=120).read()
    ozet = hashlib.sha256(ham).hexdigest()
    z = zipfile.ZipFile(io.BytesIO(ham))
    csv_es = z.read(f'{tablo}.csv') == open(os.path.join(KOK, 'veri', klasor, f'{tablo}.csv'), 'rb').read()
    print(ad, ozet[:16], 'kayıtla eş' if ozet == kayit[ad] else 'kayıttan farklı (kurum dosyayı güncellemiş olabilir)',
          '| CSV eş' if csv_es else '| CSV farklı')
