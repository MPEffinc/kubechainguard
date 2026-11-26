# KubeChainGuard

Kubernetes에 배포한 로컬 블록체인 지갑 서비스에서 서비스 계정 오용, 지갑 Secret 접근, 승인 없는 ERC-20 출금을 재현하고 Kubernetes Audit Log·지갑 승인 로그·온체인 이벤트를 연계해 탐지하는 실증형 PBL 프로젝트다. 실제 자금·공개 체인을 사용하지 않는다.

## Phase 0 상태

프로젝트 전용 kind 클러스터 `kubechainguard`, `Metadata` 감사 정책과 설계 문서가 준비되어 있다. Phase 1~2에서는 Anvil·DemoToken·dApp·Wallet API를 구현했다. 체크포인트와 실제 검증 결과는 [진행 기록](docs/PROGRESS.md)을 본다.

## 빠른 시작

```bash
uv sync --python /usr/bin/python3 --extra dev --locked
make preflight
make setup-cluster # 전용 클러스터가 아직 없을 때만
make smoke
make check
make git-status
```

## CP1 블록체인·서비스 재현

```bash
make chain-deploy
make app-deploy
make test-chain
make test-normal
```

`make test-normal`은 `make reset-lab`으로 **이 프로젝트의 체인과 Wallet 승인 DB를 먼저 초기화**한다. 같은 로컬 테스트 키를 재사용하며, 다른 클러스터는 변경하지 않는다. 정상 출금은 독립 관리자 토큰을 요구한다. dApp에는 출금 엔드포인트가 없고, 웹 파드가 Wallet API로 출금을 요청해도 HTTP 401을 반환한다. 이 인증은 실험용 공유 토큰 모델이며 운영용 IAM이 아니다. 결과는 비밀을 제거한 [CP1 요약](results/cp1-normal.json)에 저장된다.

스크립트는 프로젝트의 `.runtime/kubeconfig`만 사용한다. 별도의 기존 클러스터는 건드리지 않는다. 삭제가 필요하면 소유권과 이름을 직접 확인한 후 별도로 수행한다. 실제 키와 실험 원본 로그는 Git에 포함하지 않는다.

다음 구현 지시: [docs/NEXT_CODEX_PROMPT.md](docs/NEXT_CODEX_PROMPT.md).
