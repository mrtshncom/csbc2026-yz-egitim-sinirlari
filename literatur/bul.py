import sys, json, urllib.request, urllib.parse
import time
for q in sys.argv[1:]:
    time.sleep(2)
    url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':q,'rows':4,'select':'DOI,title,author,issued,container-title,type'})
    j=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'literatur-taramasi/1.0'}),timeout=60))
    print('##',q)
    for it in j['message']['items']:
        au=', '.join(a.get('family','?') for a in it.get('author',[])[:4])
        print('  ',it['DOI'],(it.get('issued',{}).get('date-parts') or [[0]])[0][0],au,'|',(it.get('title') or [''])[0][:90],'|',(it.get('container-title') or [''])[0][:40],it['type'])
