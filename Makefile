SHELL := /bin/bash
.PHONY: preflight setup-cluster smoke check git-status

preflight:
	./scripts/preflight.sh

setup-cluster:
	./scripts/setup-cluster.sh

smoke:
	./scripts/smoke-test.sh

check:
	bash -n scripts/*.sh
	python3 -m compileall -q scripts tests
	@if [ -x .venv/bin/python ]; then .venv/bin/python -m pytest -q; .venv/bin/python -c 'import fastapi, web3, yaml'; fi
	@if [ -x .venv/bin/ruff ]; then .venv/bin/ruff check scripts tests; fi
	@./scripts/check-config.sh

git-status:
	@git branch --show-current
	@git status --short
	@git log -1 --format='%h %s' 2>/dev/null || true
	@git remote -v
	@git status -sb
