"""Container test: only containers created by this invocation are removed."""
import os, sys, subprocess, pathlib, time, requests
from verifier_local import ready, preflight, django_cases, ROOT, BASE, BENALI
from dotenv import load_dotenv
load_dotenv(ROOT/"api"/".env")
def docker(*args):
    return subprocess.check_output(["docker",*args],text=True,stderr=subprocess.STDOUT).strip()
def run_container(name, envargs):
    if docker("ps","-aq","--filter",f"name=^/{name}$"):
        raise RuntimeError("Existing container; refusing to replace: "+name)
    return docker("run","-d","--name",name,"-p","127.0.0.1:8000:8000",*envargs,"fraude-api:tp11")
def req(node_code):
    p=subprocess.run(["node","--input-type=module","-e",node_code],cwd=ROOT/"app_mobile",check=True,text=True,capture_output=True)
    return p.stdout.strip()
def main():
    preflight(8000)
    full=None
    no=None
    try:
        full=run_container("fraude-tp11",["--env-file",str(ROOT/"api"/".env")])
        ready(BASE+"/health")
        mobile=req("import {API} from './src/config.js'; import {predire} from './src/service.js'; const p=await predire(API,{montant:1800,anciennete:30,freq_24h:4,nuit:1}); if(p.probabilite!==.8899)throw Error('Prediction mismatch'); console.log(p.id_requete)")
        print("Container mobile 0.8899 ref="+mobile,flush=True)
        cli,Verification=django_cases()
        django=Verification.objects.order_by("-id").first().id_requete
        logs=docker("logs",full)
        assert "id="+mobile in logs and "id="+django in logs
        print("Container refs verified in logs: mobile="+mobile+" django="+django,flush=True)
        for port,code in [(8081,200),(8082,200),(9999,400)]:
            origin=f"http://localhost:{port}"
            response=requests.options(BASE+"/v1/predict",headers={"Origin":origin,"Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type,x-api-key"},timeout=5)
            assert response.status_code==code
            assert (response.headers.get("access-control-allow-origin")==origin)==(code==200)
            print("Container CORS",port,code,flush=True)
        print("Container logs verified; stopping own container",flush=True)
        docker("stop",full)
        print(req("import {API} from './src/config.js'; import {predire} from './src/service.js'; try {await predire(API,{montant:1800,anciennete:30,freq_24h:4,nuit:1}); throw Error('Unexpected success')} catch(e){if(e.message!=='Pas de connexion au service.')throw e;console.log(e.message)}"))
        count=Verification.objects.count()
        r=cli.post("/",data=dict(BENALI,nuit="on"))
        assert "Service de prediction indisponible" in r.content.decode() and Verification.objects.count()==count
        print("Container stopped: Django user-facing error",flush=True)
        docker("rm",full);full=None
        no=run_container("fraude-tp11-sans-cors",["-e","API_KEY=cle-app-mobile-tp11"])
        ready(BASE+"/health")
        r=requests.options(BASE+"/v1/predict",headers={"Origin":"http://localhost:8081","Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type,x-api-key"},timeout=5)
        assert r.status_code==400 and "access-control-allow-origin" not in r.headers
        print("Without CORS -> 400; no allow-origin header",flush=True)
    finally:
        for cid in (no,full):
            if cid: subprocess.run(["docker","rm","-f",cid],capture_output=True)
if __name__=="__main__": main()
