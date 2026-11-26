# Detection Design

## 입력 스키마

- Kubernetes: `timestamp`, `auditID`, `stage`, `user.username`, `verb`, `objectRef.namespace/resource/name/subresource`, `responseStatus.code`. `auditID`와 최종 stage로 중복 제거. 본문 저장 금지.
- Approval: `approval_id`, `timestamp`, `chain_id`, `chain_run_id`(수집 시 genesis hash 부착), `token_contract`, `treasury_address`, `recipient`, `amount`, `transaction_hash`, `approval_status`, `authorized_principal`. 현재 CP1 SQLite에는 `chain_run_id` 열이 없으므로 Phase 4 수집기가 실행 메타데이터와 결합해야 한다.
- Chain: `chain_id`, `chain_run_id`(genesis hash), `block_number`, `transaction_hash`, `token_contract`, `from_address`, `to_address`, `amount`, `transaction_status`; receipt와 Transfer를 함께 확인.

## 규칙

- **K01**: 보호 Secret에 대한 허용되지 않은 서비스 계정의 `get/list/watch` 시도. 403과 200을 구분해 근거로 남긴다. N3의 승인 운영자는 예외.
- **K02**: 동일 신원·시간창의 Secret/리소스 열거·거부 횟수. 초기 후보 60초/5건, 개발 데이터로만 조정 후 평가 전 고정. N4를 대조군으로 둔다.
- **B01**: Treasury 출금 Transfer + 성공 receipt에 대해 정확한 chainId·chain_run_id·token·transaction hash를 가진 승인 기록이 유예시간 내 없으면 경보. 초기 유예시간 30초 후보. 재조직/중복/체인 리셋은 블록 해시와 체인 실행 ID로 분리한다. CP2에서 독립 실행 A3/A4의 transaction hash가 같았으므로 실행 ID가 필수다.
- **X01**: K01 성공 접근과 B01이 같은 Treasury에 관련되고 10분 이내이면 연결 경보. 관계는 시간상 정황이며 인과관계가 아니다. 403만 있는 A1은 X01 대상 아님.

## 비교 구성

| 구성 | 입력 | 결과 해석 |
| --- | --- | --- |
| B0 | Audit 기반 K01/K02; Falco 공개 규칙을 Phase 4에 확인 후 합리적 기준선 확정 | Kubernetes 행위만 관측 |
| B1 | 승인+온체인 B01 | 무승인 이전만 관측 |
| B2 | B0와 B1 경보의 단순 합집합 | 연결 근거 없이 탐지 범위 결합 |
| P | 신원·보호 자산·승인 해시·시각으로 X01 포함 | 사건 연결의 부가 맥락과 FP/FN 측정 |

B0와 P는 입력 정보량이 다르므로 전체 탐지율 차이를 상관 알고리즘의 우월성으로 해석하지 않는다. P와 B2의 동일 입력 비교에서 추가 맥락을 검토한다.
