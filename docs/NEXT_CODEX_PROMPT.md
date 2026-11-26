# 다음 Codex 세션 지시 — Phase 1~3 / CP1~CP2

프로젝트 경로는 `/home/cclab/kubechainguard`다. 먼저 `docs/PROGRESS.md`, `docs/ENVIRONMENT_AUDIT.md`, `docs/DECISIONS.md`, `docs/ARCHITECTURE.md`, `docs/THREAT_MODEL.md`, `docs/IMPLEMENTATION_PLAN.md`, `docs/EXPERIMENT_MATRIX.md`를 읽고 현재 `git status`, remote와 전용 클러스터 상태를 재검증하라. 2026-11-26 Phase 0에서 `kubechainguard` 단일 노드 kind v1.32.2 클러스터를 만들었다. kubeconfig는 Git 제외된 `.runtime/kubeconfig`, 감사 로그는 root 소유 `.runtime/audit-logs/audit.log`다. 원본 로그 접근은 `docker exec kubechainguard-control-plane cat /var/log/kubernetes/kcg-audit/audit.log`를 이용하고 원문을 터미널에 출력하지 마라.

GitHub 공식 저장소는 private 개인 저장소 `https://github.com/MPEffinc/kubechainguard`, 기본 브랜치는 `main`이다. CP0 구현 Commit은 `013d1bb5547645b7e826d480cd05c81f9197ade6`이며 원격 SHA가 일치했다. 이후 진행 기록은 `docs/PROGRESS.md`에서 갱신한다.

## 현재 준비 상태

- Docker 28.3.2, kind 0.33.0, kubectl 1.32.13, Python 3.10.12, `uv 0.13.3`, FastAPI 0.115.12, web3.py 7.10.0, pytest 8.3.5.
- Foundry/Anvil 호스트 바이너리는 없다. `ghcr.io/foundry-rs/foundry:stable` 이미지를 pull했으나 digest/version을 Phase 1에서 고정하고 Anvil을 **키 출력 없이** 실행해야 한다.
- `chain`, `web`, `wallet` namespace가 있다. `infra/audit/audit-policy.yaml`은 전부 Metadata다. 기존 `sregym-lab` 및 다른 연구 저장소는 건드리지 마라.

## 바로 시작할 작업

1. `KUBECONFIG=.runtime/kubeconfig kubectl get nodes`와 `make check`, `make smoke`를 실행해 환경 확인.
2. Phase 1: digest 고정 Foundry Anvil 매니페스트를 `chain`에 배포한다. `--silent`, `--host 0.0.0.0`, chainId 31337을 명시하고 RPC는 클러스터 Service로만 제공한다. 로컬 RPC receipt와 chainId를 검증한다.
3. `blockchain/`에 최소 DemoToken ERC-20, 재현 가능한 배포 스크립트를 작성하고 Deployer가 Treasury에 1,000 TEST를 지급한다. Treasury/Attacker는 Anvil 기본 공개 개인키를 쓰지 않고 로컬에서 생성해 Git 제외 파일과 Kubernetes Secret으로만 전달한다. 키·Secret/JWT 원문을 출력하지 않는다.
4. Phase 2: `web` dApp FastAPI 및 `wallet` Wallet FastAPI와 최소 권한 SA를 배포한다. 승인 요청의 `transaction_hash`를 내구성 있는 승인 로그에 먼저 연결하고, 정상 출금 receipt·Transfer·잔액을 검증한다. 실패/재시도는 기록한다.
5. CP1: 실제 RPC, 컨트랙트 배포, 정상 출금, receipt, `make check`를 확인. `docs/PROGRESS.md`, `docs/CHANGELOG.md`, 이 프롬프트 갱신. `git status`, 명시적 stage, `git diff --cached --check`, staged 비밀 검사 후 Conventional Commit, `main` Push 및 원격 SHA 검증. 사용자에게 체크포인트 보고.
6. Phase 3: 정상 RBAC의 `web-sa` Secret get 403과 취약 RBAC의 200을 구분해 실험. 웹 Pod 안에서 투영 SA 토큰을 사용하도록 구성하되 값을 출력하지 않는다. Secret의 테스트 키로 Wallet API를 우회한 100 TEST 전송을 재현하고 receipt·Transfer·잔액 변화와 Audit 메타데이터를 확인한다.
7. CP2도 동일한 검증·비밀 검사·Push 절차를 따른다. 실제 동작 실패를 성공이라 기록하지 마라.

Phase 4 이후 탐지·평가·방어는 `IMPLEMENTATION_PLAN.md`와 `DETECTION_DESIGN.md`를 따른다. 공격은 이 전용 클러스터/로컬 체인에서만 수행한다. 대규모 변경은 `work/<phase-name>` 브랜치 가능, `main`에는 검증된 체크포인트만 반영한다. force push, 다른 저장소 push, 실제 자금 사용 금지.
