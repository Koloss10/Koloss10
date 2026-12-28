import sys,base64,json,subprocess
from concurrent.futures import ThreadPoolExecutor as T
def go(f):
    b=json.dumps({"contents":[{"parts":[{"text":"Transcribe this Ukrainian audio verbatim, marking the stressed vowel in each word with an acute accent. Then on a new line list any mispronounced or wrongly stressed word, or OK."},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}]}]});open(f+'.j','w').write(b)
    for m in("gemini-3.5-flash","gemini-3-flash-preview","gemini-2.5-flash"):
        r=json.loads(subprocess.run(["curl","-s","-m","45",f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent","-H","x-goog-api-key: d","-H","Content-Type: application/json","-d","@"+f+".j"],capture_output=True,text=True).stdout or '{}')
        try:return f,m,r["candidates"][0]["content"]["parts"][-1]["text"]
        except Exception:e=str(r)[:150]
    return f,'ERR',e
with T(3) as x:
    for r in x.map(go,sys.argv[1:]):print(*r,'\n')
