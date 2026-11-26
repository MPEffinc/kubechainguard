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

## CP2 자격증명 악용 재현

```bash
make test-attack
```

이 명령은 **전용 체인과 Wallet 승인 DB를 A1~A4마다 초기화**한다. A1은 웹 Pod 서비스 계정의 Secret 조회 403, A2는 실험용 취약 RBAC 적용 후 같은 조회 200, A3은 사전 유출된 로컬 테스트 키로 승인 없는 100 TEST 이전, A4는 웹 Pod의 마운트 SA 토큰으로 Secret을 읽고 Wallet API를 우회한 100 TEST 이전이다. 각 거래는 receipt·Transfer·전후 잔액·승인 DB 부재로 확인한다. 취약 RoleBinding은 실행 후 제거한다. [CP2 증거 설명](docs/CP2_ATTACK_EVIDENCE.md)과 [비밀 제거 요약](results/cp2-attack.json)을 참조한다. 웹 Pod 진입은 통제된 `kubectl exec`로 모의하며 실제 RCE 취약점을 이용하지 않는다.

스크립트는 프로젝트의 `.runtime/kubeconfig`만 사용한다. 별도의 기존 클러스터는 건드리지 않는다. 삭제가 필요하면 소유권과 이름을 직접 확인한 후 별도로 수행한다. 실제 키와 실험 원본 로그는 Git에 포함하지 않는다.

다음 구현 지시: [docs/NEXT_CODEX_PROMPT.md](docs/NEXT_CODEX_PROMPT.md).

## CP3 탐지 및 CP4 평가 명령

`make test-detector`는 정규화 이벤트 규칙 단위 테스트를, `make test-detection-integration`은 전용 클러스터에서 N2/A1~A4를 **새로 실행**한다. `make evaluate-smoke`는 N1~N6/A1~A6을 각 한 번 새로 실행하며, `make evaluate`는 같은 12종을 각 3회 **추가로 새로 실행**한다. 각 명령은 이 프로젝트의 Anvil과 승인 DB를 에피소드마다 초기화하므로 이전 체인 상태가 사라진다. `make report`는 저장된 `results/cp4-evaluation.json`을 다시 계산하며 새 에피소드를 실행하지 않는다. 원본 이벤트와 정답은 `.runtime`에 분리 저장된다.

CP4에서는 12종을 각 5회, 총 60회 새로 실행했다. 60/60 VALID였고 B0/B1/B2/P의 혼동행렬과 X01 연결 분석은 [CP4 실험 보고서](docs/CP4_EVALUATION.md)를 참조한다. 결과는 오프라인 일괄 분석이며 실시간 경보 지연은 측정하지 않았다.
