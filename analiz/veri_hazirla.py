"""İki StatCan tablosunu tek bir geniş tabloya dönüştürür.
Çalıştırma: python -I veri_hazirla.py <veri_klasoru> <cikti_klasoru>"""
import sys, os
import pandas as pd

VERI, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
KOD168 = {'Train existing employees': 'E', 'Train existing executives': 'M',
          'Hire employees with AI-related skills': 'H', 'Use external consultants or vendors': 'C',
          'Changes made by businesses or organizations due to artificial intelligence use, none': 'N'}

def oku(yol):
    d = pd.read_csv(yol, dtype=str, encoding='utf-8-sig')
    d['VALUE'] = pd.to_numeric(d['VALUE'], errors='coerce')
    return d

t168 = oku(os.path.join(VERI, 't1168', '33101168.csv'))
t167 = oku(os.path.join(VERI, 't1167', '33101167.csv'))
c168 = t168.columns[4]; c167 = t167.columns[4]
t168['kod'] = t168[c168].map(KOD168)
k167 = {v: ('U' if v.startswith('Yes') else 'NO' if v.startswith('No,') else 'T_' + v.split(',')[-1].strip()) for v in t167[c167].unique()}
t167['kod'] = t167[c167].map(k167)
uz = pd.concat([t168[['GEO', 'Business characteristics', 'kod', 'VALUE', 'STATUS', 'VECTOR', 'COORDINATE']],
                t167[['GEO', 'Business characteristics', 'kod', 'VALUE', 'STATUS', 'VECTOR', 'COORDINATE']]])
uz = uz.rename(columns={'GEO': 'geo', 'Business characteristics': 'grup', 'VALUE': 'deger', 'STATUS': 'kalite'})
uz.to_csv(os.path.join(OUT, 'uzun.csv'), index=False)
print('uzun tablo', uz.shape)
