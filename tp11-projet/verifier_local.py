"""End-to-end local exercises; uses only TP11 processes, ports and synthetic teacher cases."""
import os, sys, time, socket, subprocess, pathlib, requests
from contextlib import contextmanager
ROOT = pathlib.Path(__file__).resolve().parent
BASE = "http://localhost:8000"
BENALI = dict(montant=1800, anciennete=30, freq_24h=4, nuit=1)
def preflight(port):
    with socket.socket() as s:
        s.bind(("127.0.0.1",port))
@contextmanager
def process(cmd,cwd,name):
    log=(ROOT / (name+".log")).open("w",encoding="utf-8")
    p=subprocess.Popen(cmd,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try: yield p
    finally:
        p.terminate()
        try:p.wait(10)
        except subprocess.TimeoutExpired:p.kill();p.wait()
        log.close()
def ready(url):
    for _ in range(80):
        try:
            if requests.get(url,timeout=1).status_code==200: return
        except requests.RequestException: pass
        time.sleep(.5)
    raise RuntimeError("API unavailable")
def django_cases():
    sys.path.insert(0,str(ROOT/"web_django"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE","banque.settings")
    import django
    django.setup()
    from django.test import Client
    from fraude.models import Verification
    cli=Client()
    count=Verification.objects.count()
    for data,p in [(BENALI,.8899),(dict(montant=250,anciennete=84,freq_24h=1,nuit=0),0.0),(dict(montant=12000,anciennete=2,freq_24h=15,nuit=1),1.0)]:
        r=cli.post("/",data=dict(data,nuit="on" if data["nuit"] else ""))
        assert r.status_code==200
        obj=Verification.objects.order_by("-id").first()
        assert obj.probabilite==p
        assert obj.id_requete in r.content.decode()
        print("Django",data["montant"],obj.probabilite,"ref="+obj.id_requete,flush=True)
    assert Verification.objects.count()==count+3
    r=cli.post("/",data=dict(BENALI,montant=-5,nuit="on"))
    assert r.status_code==200 and Verification.objects.count()==count+3
    print("Django invalid data refused before history",flush=True)
    return cli,Verification
def main():
    for p in (8000,8998,8999):preflight(p)
    with process([sys.executable,str(ROOT/"muet.py")],ROOT,"serveur-muet"):
        with process([sys.executable,"-m","uvicorn","api.main:app","--host","127.0.0.1","--port","8000","--env-file",".env"],ROOT/"api","api-local"):
            ready(BASE+"/health")
            subprocess.run([sys.executable,"appel.py","GET",BASE+"/health"],cwd=ROOT/"api",check=True)
            subprocess.run([sys.executable,"verifier_cors.py"],cwd=ROOT/"api",check=True)
            subprocess.run(["node","test-service.mjs"],cwd=ROOT/"app_mobile",check=True)
            cli,Verification=django_cases()
        n=Verification.objects.count()
        r=cli.post("/",data=dict(BENALI,nuit="on"))
        assert "Service de prediction indisponible" in r.content.decode()
        assert Verification.objects.count()==n
        print("Django API stopped: user-facing error, no history row",flush=True)
if __name__=="__main__":main()
