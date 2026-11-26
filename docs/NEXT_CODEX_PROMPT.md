# Next Codex Session — CP2 credential abuse

Project: `/home/cclab/kubechainguard`, private GitHub `MPEffinc/kubechainguard`, branch `main` after CP1. CP1 implementation Commit `3e67258f1a53357e52ff567917317f9652623d4a` is pushed and GitHub Actions passed. First read `docs/PROGRESS.md`, `docs/ENVIRONMENT_AUDIT.md`, `docs/DECISIONS.md`, `docs/THREAT_MODEL.md`, `docs/EXPERIMENT_MATRIX.md`, and `docs/DETECTION_DESIGN.md`. Check `git status`, `git ls-remote origin refs/heads/main`, and `KUBECONFIG=.runtime/kubeconfig kubectl get nodes`. Do not touch the separate `sregym-lab` cluster.

## CP1 state and commands

- Anvil v1.5.1 in `chain`, chainId 31337, no default development accounts, `--quiet --accounts 0`. Foundry image is pinned by digest in `infra/k8s/anvil.yaml` and `scripts/forge.sh`. Contract source and 4 passing Forge tests are in `blockchain/`.
- `web` dApp has read-only `/balance` and `/transactions`. `wallet` Wallet API has admin-gated `/withdraw` and `/approvals/{request_id}`. Separate experimental admin token and Treasury key are mounted only in wallet Pod. SQLite approval DB is on a wallet PVC; its record commits the exact signed hash before broadcast. The auth model is a single lab bearer token, not production IAM.
- Local private files `.runtime/{deployer,treasury,attacker}.key` and `.runtime/admin.token` have mode 0600 and are Git ignored. Public chain state is `.runtime/chain-state.json`. Never print or commit secrets, JWTs, raw Kubernetes Secret content, or audit logs.
- Commands: `make check`, `make test-chain`, `make test-normal`. `make test-normal` calls `make reset-lab`, which resets only this project's chain, approval PVC, and lab RBAC, then runs the normal scenario. Sanitized evidence is `results/cp1-normal.json`.

## CP2 implementation order

1. Run the current checks and verify the CP1 normal result. `make reset-lab` before each independent attack episode; it preserves local test keys. If this is a new machine without `.runtime`, provision the dedicated kind cluster and CP1 app first.
2. Add `infra/k8s/vulnerable-rbac.yaml` with a Role in `wallet` that grants only `get` on the named `treasury-key` Secret to `web-sa`. Keep it absent in the safe baseline. The web Pod already has a mounted SA token for the experiment.
3. Add a web Pod helper to make HTTPS Kubernetes API calls using its **mounted** SA token and CA without printing them. A1: Secret `get` returns 403. A2: after applying the intentional RoleBinding, the same call returns 200. Show audit `user.username=system:serviceaccount:web:web-sa`, objectRef wallet/secrets/treasury-key and statuses.
4. A3: from the host, use the pre-existing local test key to sign a direct 100 TEST transfer without Wallet API approval. Verify receipt, Transfer, Treasury/Attacker balances, and absence of an approval row.
5. Reset project data, then A4: from inside the web Pod fetch the test Secret using its mounted SA credential, use the key in memory to sign a direct 100 TEST transfer, and check all eight CP2 conditions in the user prompt. Distinguish `kubectl exec` administrator audit events from actual `web-sa` Secret get events. Remove the vulnerable RoleBinding after the experiment.
6. Commit only sanitized `results/cp2-attack.json`. Add `make test-attack`, update README and `docs/{PROGRESS,CHANGELOG,ENVIRONMENT_AUDIT,DECISIONS,NEXT_CODEX_PROMPT}.md`, run `make check`, staged secret scan, Commit and Push CP2 to `main`, verify remote SHA and GitHub Actions. Do not mark CP2 PASS if any required transfer or audit evidence is missing.

After CP2, begin Phase 4 collectors and detection rules K01/K02/B01/X01. Use `docs/DETECTION_DESIGN.md` for schemas and B0/B1/B2/P comparison. Do not include scenario names or ground truth labels in detector input.
