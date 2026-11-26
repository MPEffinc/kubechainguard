# Threat Model

| 항목 | 정의 |
| --- | --- |
| 보호 자산 | Treasury의 테스트 전용 개인키, 1,000 TEST, Wallet 승인 기록 |
| 초기 권한 | `web`의 dApp 컨테이너 내 코드 실행. 실험에서만 `kubectl exec`로 이 상태를 모의 |
| 비보유 권한 | cluster-admin, 노드 관리자, 정당한 출금 승인 권한, 탐지/승인 로그 수정권 |
| 취약점 | 취약 실험 분기에서 `web-sa`에 `wallet`의 Treasury Secret `get`을 허용하는 잘못된 RoleBinding |
| 공격 경로 | 투영된 SA 토큰 → Kubernetes API Secret 조회 → 테스트 키 사용 → Wallet API를 우회한 직접 100 TEST 이전 |
| 성공 판정 | receipt 성공, DemoToken Transfer 이벤트, Treasury/Attacker 잔액 변화 모두 확인 |

신뢰 경계는 `web` Pod ↔ Kubernetes API, `wallet` Secret ↔ 지갑 서비스, 승인 DB ↔ 체인 RPC/이벤트, 클러스터 ↔ VM 탐지기다. Kubernetes 감사 이벤트는 키 접근의 증거이지 실제 체인 거래의 증거가 아니다. 온체인 서명은 키 소유를 입증하지만 업무 승인은 입증하지 않는다. 탐지 상관관계도 인과관계 증명은 아니다.

실험은 전용 클러스터와 로컬 체인에 한정한다. Treasury는 Anvil 공개 기본 키를 사용하지 않는다. 개인키·JWT·Secret 본문은 출력·로그·커밋하지 않는다. A3/A5의 사전 유출 키는 별도 테스트용 로컬 비밀 파일로 관리한다.
