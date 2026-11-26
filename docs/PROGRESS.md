# Progress — KubeChainGuard

이 문서는 단계별 실측 기록이다. SHA와 URL은 CP0 구현 Commit이 원격에 올라간 후 갱신한다. 이후 체크포인트도 해당 구현 Commit을 기록한다.

| 날짜 (UTC) | CP | 상태 | 완료·검증 | Blocker·다음 단계 | 구현 Commit / URL |
| --- | --- | --- | --- | --- | --- |
| 2026-11-26 | CP0 | 검증 중 | 전용 kind v1.32.2 Ready, 감사 Metadata/본문 제외 Smoke PASS, Python import PASS, `make check` 3 tests PASS | Phase 1: Anvil 및 ERC-20 배포. Foundry 이미지 digest 고정 필요 | Push 후 갱신 |

주요 결정: 기존 `sregym-lab`을 보존하고 단일 노드 클러스터 신설; 원본 PBL의 `RequestResponse` 정책 대신 `Metadata`; Python 환경은 `uv`; 평가 기준선의 입력 차이를 명시. 세부 실행 결과는 `ENVIRONMENT_AUDIT.md`, 설계 근거는 `DECISIONS.md`에 있다.

CP1~CP5는 아직 시작하지 않았다. 체크포인트가 완료될 때마다 실제 테스트 성공·실패·미실행, 주요 결정, 다음 단계, 구현 Commit SHA/URL을 이 문서와 `CHANGELOG.md`에 기록한다.
