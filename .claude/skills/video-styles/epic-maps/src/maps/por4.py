import json,subprocess,urllib.parse as u,sys,re,time
UA='history-video-stills/1.0 (generic client)'
def g(p):return subprocess.run(['curl','-sL','-m','20','-A',UA,p],capture_output=True).stdout
W=dict(ney='Michel Ney',erl="Jean-Baptiste Drouet d'Erlon",rei='Honoré Charles Reille',lob='Georges Mouton',gro='Emmanuel de Grouchy',van='Dominique Vandamme',ger='Étienne Maurice Gérard',dro='Antoine Drouot',kel='François Étienne de Kellermann',mil='Édouard Jean Baptiste Milhaud',ora='William II of the Netherlands',hil='Rowland Hill, 1st Viscount Hill',uxb='Henry Paget, 1st Marquess of Anglesey',pic='Thomas Picton',zie='Hans Ernst Karl von Zieten',pir='Georg Dubislav Ludwig von Pirch',thi='Johann von Thielmann',bul='Friedrich Wilhelm Bülow von Dennewitz')
R=json.load(open('cat.json'))
if len(sys.argv)>1:W={a.split('=')[0]:a.split('=')[1] for a in sys.argv[1:]}
for k,c in W.items():
    if len(sys.argv)<2 and R.get(k):continue
    time.sleep(6)
    try:j=json.loads(g('https://commons.wikimedia.org/w/api.php?'+u.urlencode(dict(action='query',format='json',generator='categorymembers',gcmtitle='Category:'+c,gcmtype='file',gcmlimit=50,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=500))));P=j.get('query',{}).get('pages',{}).values()
    except Exception as e:P=[];print(k,'ERR',flush=True);time.sleep(20)
    R[k]=[(x['title'][5:],x['imageinfo'][0]['width'],x['imageinfo'][0]['height'],x['imageinfo'][0]['extmetadata'].get('LicenseShortName',{}).get('value'),x['imageinfo'][0].get('thumburl')) for x in P if 'imageinfo' in x and not re.search(r'(?i)\.(svg|pdf|ogg|webm|tiff?)$|arms|blason|statue|tomb|grave|signature|street|rue|armoiries|wappen|monument',x['title'])]
    print('##',k,len(R[k]));[print('  ',i,*z[:4],sep='|') for i,z in enumerate(R[k][:22])];json.dump(R,open('cat.json','w'));sys.stdout.flush()
json.dump(R,open('cat.json','w'))
