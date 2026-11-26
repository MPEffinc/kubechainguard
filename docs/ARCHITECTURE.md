# Architecture

```mermaid
flowchart LR
  Web[web: dApp API / web-sa] --> Wallet[wallet: Wallet API / wallet-sa]
  Wallet --> Approval[(SQLite 승인 기록)]
  Wallet --> RPC[chain: Anvil RPC]
  RPC --> Token[DemoToken Transfer]
  Web -. 취약 RBAC 실험 .-> Secret[wallet: Treasury Secret]
  API[Kubernetes API] --> Audit[Metadata Audit JSONL]
  Audit --> Detector[VM detector]
  Approval --> Detector
  Token --> Detector
  Detector --> Alerts[경보 및 근거]
```

- `chain`: Anvil Service, chainId 31337, DemoToken. RPC는 kind 내부 Service로 제공하고 호스트 접근은 필요할 때 루프백 port-forward만 사용한다.
- `web`: FastAPI 조회 API, `web-sa`. 정상 RBAC는 wallet Secret 읽기 권한이 없다.
- `wallet`: FastAPI 출금 API, `wallet-sa`, Treasury Secret. 승인된 요청의 정확한 transaction hash를 내구성 있는 승인 기록에 먼저 연결하고 브로드캐스트한다. 브로드캐스트 실패·중복·재시도를 기록한다.
- 구현된 출금 경계: `web` dApp은 `/balance`·`/transactions` 읽기만 제공한다. `wallet`의 `/withdraw`·`/approvals/{request_id}`는 별도 Bearer 관리자 토큰을 요구한다. 토큰과 Treasury 키는 각기 다른 Kubernetes Secret 파일로 wallet Pod에만 마운트한다. `web-sa`에는 Secret 조회 권한이 없고 웹 Pod에는 관리자 토큰이 없다.
- 구현된 승인 순서: request ID와 확정 파라미터 → 서명과 hash 생성 → SQLite PVC에 `signed` 레코드 commit (`synchronous=FULL`) → 브로드캐스트 → receipt/Transfer 검증 → `confirmed`. 같은 ID/파라미터는 기존 hash를 반환하고 다른 파라미터는 409다. 실패 시 `needs_reconciliation`이며 자동으로 새 거래를 서명하지 않는다.
- `detector`: 우선 호스트 프로세스. 컨테이너 안의 감사 로그를 `docker exec`로 읽어 승인 JSONL/SQLite와 체인 Transfer 및 receipt를 결합한다. 호스트 감사 파일은 root 소유 0600이므로 직접 읽지 않는다. 수집기·규칙은 이후 구현한다.
- 감사 정책은 모든 기록을 `Metadata` 레벨로 제한한다. Secret 본문과 토큰은 감사 이벤트의 `requestObject`/`responseObject`에 없어야 한다. 로그 파일 자체는 비공개 로컬 데이터로 관리한다.
- 초기 버전은 기본 kind CNI와 단일 노드. Cilium/Falco는 기준선 참고 또는 선택 확장으로 유지한다.
- CP2 공격 실험에서는 `infra/k8s/vulnerable-rbac.yaml`의 wallet Role/RoleBinding을 잠시 적용해 `web-sa`에 `treasury-key` Secret의 `get` 하나만 허용한다. 웹 Pod 안의 `attacks/pod_attack.py`가 마운트된 SA 토큰과 CA로 Kubernetes API에 요청한다. 취약 RoleBinding은 결과 검증 뒤 제거한다.
- 체인 재시작 후 같은 계정·nonce·거래 파라미터로 서명하면 서로 다른 실행에서도 같은 transaction hash가 재사용될 수 있다. 평가/탐지 수집기는 chainId와 hash만으로 실행을 합치지 않고 genesis hash 기반 `chain_run_id`를 함께 사용한다.
