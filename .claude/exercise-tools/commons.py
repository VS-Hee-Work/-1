# usage: commons.py search "<query>" N  -> prints json lines of candidates (CC0/PD/CC BY only)
#        commons.py fetch "<File:title>" width outpath -> downloads thumb, prints credit json
import sys, json, urllib.request, urllib.parse, re, html
API="https://commons.wikimedia.org/w/api.php"
UA={"User-Agent":"study-exercise-builder/1.0 (educational; https://claude.ai) python-urllib"}
def api(params):
    q=urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(API+"?"+q,headers=UA),timeout=60) as r: return json.load(r)
def clean(s): return html.unescape(re.sub("<[^>]+>","",s or "")).strip()
mode=sys.argv[1]
if mode=="search":
    d=api(dict(action="query",format="json",generator="search",gsrsearch=sys.argv[2]+" filetype:bitmap",gsrnamespace=6,gsrlimit=sys.argv[3],prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=400))
    for p in d.get("query",{}).get("pages",{}).values():
        ii=p["imageinfo"][0]; m=ii.get("extmetadata",{})
        lic=m.get("LicenseShortName",{}).get("value","?")
        if not re.search(r"CC0|Public domain|^CC BY \d|^CC BY-SA",lic): continue
        print(json.dumps(dict(title=p["title"],w=ii["width"],h=ii["height"],lic=lic,thumb=(ii["url"] if w=="0" else ii["thumburl"].replace("thumb.wikimedia.org","upload.wikimedia.org"))),ensure_ascii=False))
elif mode=="fetch":
    t,w,out=sys.argv[2],sys.argv[3],sys.argv[4]
    q=dict(action="query",format="json",titles=t,prop="imageinfo",iiprop="url|extmetadata")
    if w!="0": q["iiurlwidth"]=w
    d=api(q)
    p=list(d["query"]["pages"].values())[0]; ii=p["imageinfo"][0]; m=ii["extmetadata"]
    with urllib.request.urlopen(urllib.request.Request((ii["url"] if w=="0" else ii["thumburl"].replace("thumb.wikimedia.org","upload.wikimedia.org")),headers=UA),timeout=120) as r: open(out,"wb").write(r.read())
    print(json.dumps(dict(file=out.split("/")[-1],title=t,artist=clean(m.get("Artist",{}).get("value")),license=m.get("LicenseShortName",{}).get("value"),source=ii["descriptionurl"]),ensure_ascii=False))
