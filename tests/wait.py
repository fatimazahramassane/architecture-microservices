"""Attendre les routes réelles, y compris le contrôle JWT des services."""
import time
import sys
import urllib.request
import urllib.error

checks = {"http://localhost:18080/realms/E-Bank/.well-known/openid-configuration":200}
for path in ["client/credits","client/notifications","audit/test"]:
    checks["http://localhost:4200/api/"+path] = 401
for _ in range(180):
    for url, expected in list(checks.items()):
        try:
            with urllib.request.urlopen(url, timeout=6) as response:
                status = response.status
        except urllib.error.HTTPError as error:
            status = error.code
        except OSError:
            continue
        if status == expected:
            print(url, status, flush=True)
            del checks[url]
    if not checks:
        break
    time.sleep(8)
else:
    sys.exit("Indisponible " + str(list(checks)))