import json,subprocess,base64,sys,concurrent.futures as cf
L={"s1":("Leda","[panicked, shouting]","Хом'яче! Не чіпай!"),
"h1":("Puck","[cheerful, goofy]","Та це ж просто компас!"),
"h2":("Puck","[guilty, small voice]","Ой... Він зламався."),
"s2":("Leda","","Тридцять уламків! І всі — в різних світах!"),
"h3":("Puck","[worried]","А як же ми додому?"),
"s3":("Leda","[excited, shouting]","Он перший! Хапай!"),
"h4":("Puck","[triumphant]","Є! Перший!"),
"s4":("Leda","[confused]","Е-е... А чому ти зникаєш?"),
"h5":("Puck","[screaming while falling]","А-а-а-а-а!"),
"k1":("Puck","[delighted]","О, кухня! Тоді спершу кекс!"),
"k2":("Leda","[annoyed]","Який кекс?! Нам додому треба!"),
"b1":("Puck","[proud]","Спокійно! Тепер я майстер кунг-фу."),
"b2":("Leda","[tired sigh]","Ой, лишенько..."),
"h6":("Puck","[whispering, amazed]","Де це ми?")}
def go(k):
    v,t,x=L[k]
    body={"contents":[{"parts":[{"text":t+" "+x}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":v}}}}}
    e=""
    for m in ["gemini-3.8-flash-tts","gemini-3.1-flash-tts-preview","gemini-2.5-flash-preview-tts"]:
        try:
            r=json.loads(subprocess.run(["curl","-s","-m","25",f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent","-H","x-goog-api-key: d","-H","Content-Type: application/json","-d",json.dumps(body)],capture_output=True,text=True).stdout)
            p=r["candidates"][0]["content"]["parts"][0]["inlineData"];d=base64.b64decode(p["data"])
        except Exception as ex: e+=m+str(r.get("error",{}).get("code") if 'r' in dir() else ex)+" ";continue
        raw=f"v/{k}.raw";open(raw,"wb").write(d)
        i=["-i",raw] if d[:4]==b"RIFF" else ["-f","s16le","-ar","24000","-ac","1","-i",raw]
        subprocess.run(["ffmpeg","-v","error","-y"]+i+["-af","silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse",f"v/{k}.wav"])
        return k,m,subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"v/{k}.wav"],capture_output=True,text=True).stdout.strip()
    return k,"FAIL",e
ks=sys.argv[1:] or list(L)
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(go,ks): print(*r)
