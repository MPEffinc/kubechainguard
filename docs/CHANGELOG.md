# Changelog

## 2026-11-26 — CP3

- 체인 초기화별 UUID와 분리된 실험 UUID, 감사·승인·체인 정규화 수집기 추가.
- K01/K02/B01/X01과 B0/B1/B2/P 일괄 탐지, 16개 규칙 단위 테스트 추가.
- 수집 실패 뒤 다음 reset이 시작되는 문제와 거래 해시 `0x` 표기 불일치를 통합 실행 중 발견해 수정.

## 2026-11-26 — CP0

- 전용 kind 단일 노드 구성과 Metadata 전용 Audit Policy 추가.
- chain/web/wallet namespace, 프로젝트 스크립트·Makefile·Python 개발 환경·GitHub Actions 기본 검사 추가.
- 원본 PBL Category 3 동작과 감사 정책 위험 분석, 공격·탐지·평가 설계 확정.
- 초기 이미지 태그 부재와 호스트 `venv` 부재를 각각 공식 kind 이미지 digest와 `uv`로 해결.
- Smoke Test가 임시 namespace 삭제 완료를 기다린 뒤 성공을 보고하도록 수정.
- Foundry 이미지 확인 중 발생한 기본 Anvil 개발 키 출력과 Phase 1의 무출력 실행 조치를 환경 기록에 추가.

## 2026-11-26 — CP1

- digest 고정 Anvil, 자체 DemoToken ERC-20 및 Forge 테스트, 독립 테스트 계정·ETH 공급·배포 자동화 추가.
- Kubernetes dApp/Wallet API, 관리자 Bearer 토큰, SQLite 승인 PVC와 hash-first 정상 출금 추가.
- 정상/무권한 요청 및 receipt·Transfer·잔액·승인 hash를 확인하는 통합 테스트와 전용 reset 명령 추가.
- 첫 통합 테스트에서 거래 hash 접두사 누락을 발견해 수정.

## 2026-11-26 — CP2

- 명시적으로 적용하는 wallet Secret `get` 취약 RBAC와 웹 Pod SA 토큰 기반 Secret 조회 helper 추가.
- A1/A2의 403/200 감사 이벤트, A3/A4의 독립 100 TEST 이전·receipt·Transfer·잔액·승인 부재 검증 자동화.
- 관리 `kubectl exec` 이벤트와 실제 `web-sa` Secret GET을 증거에서 분리하고, 실행 후 취약 권한을 제거.
- 체인 초기화 뒤 A3/A4의 동일 거래 hash 가능성을 발견해 `chain_run_id`를 결과·탐지 설계에 추가.
