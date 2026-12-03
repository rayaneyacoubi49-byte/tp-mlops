import json
import sys
import time
import urllib.request

duration = int(sys.argv[1]) if len(sys.argv) > 1 else 40
url = "http://fraude-api/predict"

payload = {
    "montant": 1800,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1
}

deadline = time.time() + duration
success = 0
errors = 0

print(f"Client started for {duration} seconds", flush=True)

while time.time() < deadline:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            success += 1
            print(
                f"OK | version={result['version']} | "
                f"hote={result['hote']} | "
                f"probabilite={result['probabilite']}",
                flush=True
            )
    except Exception as error:
        errors += 1
        print(f"ERREUR | {error}", flush=True)

    time.sleep(1)

print(f"FIN | succes={success} | erreurs={errors}", flush=True)
