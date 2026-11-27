#!/usr/bin/env sh
# Analizi baştan üretir. Python 3.13 ve requirements.txt sürümleriyle sınanmıştır.
set -e
mkdir -p cikti && cp analiz/grup_tr.json cikti/
python -I analiz/veri_hazirla.py veri cikti
python -I analiz/analiz.py cikti
python -I analiz/sekiller.py cikti
python -I analiz/tablolar.py cikti > cikti/tablolar.txt
echo "Çıktılar cikti/ klasöründedir."
