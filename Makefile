SHELL := /bin/bash
.PHONY: preflight setup-cluster smoke chain-deploy app-deploy test-chain test-normal test-attack reset-lab check git-status

preflight:
	./scripts/preflight.sh

setup-cluster:
	./scripts/setup-cluster.sh

smoke:
	./scripts/smoke-test.sh

chain-deploy:
	./scripts/chain-deploy.sh

app-deploy:
	./scripts/app-deploy.sh

test-chain:
	./scripts/forge.sh test --quiet
	./scripts/with-rpc.sh .venv/bin/python scripts/chain.py verify

test-normal: reset-lab
	./scripts/check-web-boundary.sh
	./scripts/with-apps.sh .venv/bin/python scripts/test-normal.py
	.venv/bin/python scripts/check-secret-exposure.py

test-attack:
	.venv/bin/python scripts/test-attack.py
	.venv/bin/python scripts/check-secret-exposure.py

reset-lab:
	./scripts/reset-lab.sh

check:
	bash -n scripts/*.sh
	python3 -m compileall -q scripts tests
	@if [ -x .venv/bin/python ]; then .venv/bin/python -m pytest -q; .venv/bin/python -c 'import fastapi, web3, yaml'; fi
	@if [ -x .venv/bin/ruff ]; then .venv/bin/ruff check scripts tests services; fi
	@./scripts/check-config.sh

git-status:
	@git branch --show-current
	@git status --short
	@git log -1 --format='%h %s' 2>/dev/null || true
	@git remote -v
	@git status -sb
