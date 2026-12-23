"""Client TP11 local; the classroom app identifier is not a production secret."""
import sys
from pathlib import Path
from urllib.parse import urlsplit
import requests
from dotenv import dotenv_values

methode, url, args = sys.argv[1].upper(), sys.argv[2], sys.argv[3:]
destination = urlsplit(url)
entetes={}
if "--cle" in args or "--cle-locale" in args:
    if destination.hostname not in {"localhost","127.0.0.1","::1"} or destination.scheme not in {"http","https"}:
        sys.exit("Les cles de cet essai sont reservees au serveur local.")
    if "--cle-locale" in args:
        args.remove("--cle-locale")
        entetes["X-API-Key"]=dotenv_values(Path(__file__).parent/".env")["API_KEY"]
    else:
        i=args.index("--cle")
        entetes["X-API-Key"]=args[i+1]
        args=args[:i]+args[i+2:]
def valeur(texte):
    for conversion in (int,float):
        try:return conversion(texte)
        except ValueError:pass
    return texte
corps=dict(montant=1800,anciennete=30,freq_24h=4,nuit=1)
for a in args:
    champ,texte=a.split("=",1)
    corps[champ]=valeur(texte)
with requests.Session() as session:
    session.trust_env=False
    r=session.request(methode,url,headers=entetes,timeout=10,allow_redirects=False,json=corps if methode=="POST" else None)
print(r.status_code,r.reason)
print(r.text[:400])
