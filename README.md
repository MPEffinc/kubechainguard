# KubeChainGuard

Kubernetes에 배포한 로컬 블록체인 지갑 서비스에서 서비스 계정 오용, 지갑 Secret 접근, 승인 없는 ERC-20 출금을 재현하고 Kubernetes Audit Log·지갑 승인 로그·온체인 이벤트를 연계해 탐지하는 실증형 PBL 프로젝트다. 실제 자금·공개 체인을 사용하지 않는다.

## Phase 0 상태

프로젝트 전용 kind 클러스터 `kubechainguard`, `Metadata` 감사 정책, 실행 스크립트와 설계 문서가 준비되어 있다. 현재 검증 결과는 [환경 조사](docs/ENVIRONMENT_AUDIT.md), 체크포인트는 [진행 기록](docs/PROGRESS.md)을 본다. Phase 1 이후 애플리케이션·공격·탐지 구현은 아직 시작하지 않았다.

## 빠른 시작

```bash
uv sync --python /usr/bin/python3 --extra dev --locked
make preflight
make setup-cluster # 전용 클러스터가 아직 없을 때만
make smoke
make check
make git-status
```

스크립트는 프로젝트의 `.runtime/kubeconfig`만 사용한다. 별도의 기존 클러스터는 건드리지 않는다. 삭제가 필요하면 소유권과 이름을 직접 확인한 후 별도로 수행한다. 실제 키와 실험 원본 로그는 Git에 포함하지 않는다.

다음 구현 지시: [docs/NEXT_CODEX_PROMPT.md](docs/NEXT_CODEX_PROMPT.md).
