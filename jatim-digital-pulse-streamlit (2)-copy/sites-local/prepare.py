from pathlib import Path
import json
import re
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
CORE = ['IMDI_Pilar','Penggunaan_Internet','Kepemilikan_HP','Penggunaan_Komputer']
PURPOSES = ['Informasi','Email','Media sosial','Pembelian barang/jasa','Penjualan barang/jasa','E-banking','Pembelajaran online','Hiburan','Pembuatan konten digital','Lainnya']

def clean(series):
    return series.str.upper().str.split().str.join(' ')

def load_data():
    tik = pd.read_excel(ROOT/'data/Data1 TIK.xlsx')
    tik.columns = tik.columns.str.strip()
    tik.columns = ['Wilayah_TIK', CORE[2], CORE[1], CORE[3]]
    imdi = pd.read_excel(ROOT/'data/IMDI 2025.xlsx', skiprows=[1]).iloc[:,[4,6]]
    imdi.columns = ['Wilayah_IMDI', CORE[0]]
    tik['key'] = clean(tik.Wilayah_TIK)
    imdi['key'] = clean(imdi.Wilayah_IMDI)
    data = imdi.merge(tik, on='key', validate='one_to_one')
    data['Kelompok'] = np.where(data.key.str.startswith('KOTA '),'Kota','Kabupaten')
    if data.Kelompok.value_counts().to_dict() != {'Kabupaten':29,'Kota':9}:
        raise ValueError(f'Wilayah tidak cocok: {set(imdi.key)^set(tik.key)}')
    data[CORE] = data[CORE].apply(pd.to_numeric, errors='coerce')
    data['Wilayah'] = np.where(data.Kelompok.eq('Kota'), data.key.str.title(), 'Kabupaten '+data.key.str.title())
    records = {}
    for line in (ROOT/'data/susenas-tujuan.txt').read_text().splitlines():
        match = re.fullmatch(r'(\d{2}) (.+?) ((?:\d+,\d+ ?)+)',line)
        if not match:
            continue
        code, name, values = match.groups()
        values = [float(v.replace(',','.')) for v in values.split()]
        if len(values)==len(PURPOSES):
            records[('KOTA ' if int(code)>=71 else '')+name.upper()] = values
    if set(records)!=set(data.key):
        raise ValueError(f'Wilayah pada tabel tujuan tidak cocok: {set(records)^set(data.key)}')
    data = data.merge(pd.DataFrame.from_dict(records,orient='index',columns=PURPOSES),
                      left_on='key',right_index=True,validate='one_to_one')
    return data.sort_values('Wilayah')

def correlations(data):
    results = {}
    for a in CORE:
        results[a] = {}
        for b in CORE:
            pair = data[[a,b]].dropna()
            if len(pair)<3 or pair.nunique().min()<2:
                results[a][b] = [None,None,len(pair)]
            else:
                rho,p = spearmanr(pair.iloc[:,0],pair.iloc[:,1])
                results[a][b] = [float(rho),float(p),len(pair)]
    return results

if __name__ == '__main__':
    data = load_data()
    data.to_csv(ROOT/'data/wilayah.csv',index=False)
    results = {k:correlations(d) for k,d in [('Semua',data),*data.groupby('Kelompok')]}
    (ROOT/'dist/data.json').write_text(json.dumps({'rows':json.loads(data.to_json(orient='records',double_precision=12)), 'core':CORE,'purposes':PURPOSES,'correlations':results},ensure_ascii=False))
    boundaries = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'assets/jatim.geojson'
    geo = json.loads(boundaries.read_text())
    keyset = set(data.key)
    features = []
    for feature in geo['features']:
        key = feature['properties']['shapeName'].upper()
        if key in keyset:
            feature['id'] = key
            features.append(feature)
    if set(f['id'] for f in features)!=keyset or len(features)!=38:
        raise ValueError((keyset-set(f['id'] for f in features),len(features)))
    geometry=json.dumps({'type':'FeatureCollection','features':features},separators=(',',':'))
    for folder in ['assets','dist']:
        (ROOT/folder/'jatim.geojson').write_text(geometry)
    print(data.groupby('Kelompok')[CORE].mean().round(2))
    print({g:results[g][CORE[0]] for g in results})
