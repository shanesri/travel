import json, urllib.request, urllib.parse
titles = ["Ocean Jet 2017.jpg","Philippines Bohol Virgin Island.JPG","Garden Bloc IT Park Cebu City night view December 2020.jpg","Garden Bloc IT Park Cebu City evening September 2020.jpg","Magellan's Cross Cebu.jpg","Magellan's Cross - Cebu.jpg","Mactan Cebu International Airport.jpg","CEB Airport 2026-04-03 010.jpg","PamalicanMainBeach.JPG","Sugbo Mercado Garden Bloc in Cebu IT Park (2025-04-06).jpg"]
q = urllib.parse.urlencode({"action":"query","format":"json","prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":"1280","titles":"|".join("File:"+t for t in titles)})
r = urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+q, headers={"User-Agent":"travel-site-meta/1.0"}))
for p in json.load(r)["query"]["pages"].values():
    ii = p.get("imageinfo",[{}])[0]; m = ii.get("extmetadata",{})
    g = lambda k: (m.get(k,{}).get("value","") or "")[:150]
    print("###", p["title"], ii.get("width"), ii.get("height"), "|", g("Artist"), "|", g("LicenseShortName"), "|", ii.get("thumburl"))
