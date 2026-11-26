# Decisions and Evidence

## D01 — 독립 kind 클러스터

2026-11-26. `sregym-lab`은 기존 다른 연구용 4개 노드 클러스터이며 현재 기본 kubeconfig context도 설정되지 않았다. 이를 변경하지 않고 단일 노드 `kubechainguard`를 신설했다. Docker API와 Kubernetes API는 루프백에만 노출한다. 단일 노드는 핵심 API/Secret/체인 실험에 충분하지만 다중 노드 네트워크 효과는 평가하지 못한다.

## D02 — PBL 원본에서 개념만 재사용

원본 [PBL 저장소](https://github.com/cclab-inu/Practical-Cloud-Security-PBL) commit `270bf2df9ae1eddfb26e8dc88cb92326c54a99a8`을 별도 임시 clone에서 읽었다. `README.md`는 3개 범주, `category3/README.md`는 저권한 SA의 조회·Secret 거부·Pod exec 거부·열거를 정의한다. `normal.sh`, `abnormal_1.sh`, `abnormal_2.sh`, `abnormal_3.sh`는 `kubectl create token`으로 **호스트에서** 토큰을 만들고 `kubectl --token`/`curl`로 API 요청을 모사한다. 실제 Pod 안의 SA 토큰 탈취나 Secret 획득은 하지 않는다. `workload/`는 `pbl-security` 네임스페이스에 busybox frontend/backend/db와 Cilium용 NetworkPolicy를 둔다. 원본 `install.sh`는 Docker·kind·Cilium·Falco까지 호스트/클러스터 구성을 바꾸므로 실행하지 않았다.

## D03 — 감사 정책을 Metadata로 제한

원본 `install.sh`의 Secret·RBAC 변경 규칙은 `RequestResponse`이며, Secret 생성/수정 본문 및 응답을 기록할 수 있다. 이 프로젝트는 모든 규칙을 `Metadata`로 설정하고 `RequestReceived`를 생략한다. `get/list/watch` Secret, ServiceAccount, RBAC, Pod/exec를 수집한다. [Kubernetes 공식 문서](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)에 따르면 Metadata에는 요청/응답 본문이 없다. 실측 Smoke에서 Secret 조회의 `user`, `verb`, `objectRef`, `responseStatus`가 보이고 본문 sentinel은 감사 파일에 없었다. 원본 감사 정책과 로그는 복사·적용하지 않았다.

## D04 — 도구 범위와 버전

호스트 Docker 28.3.2, kind 0.33.0, kubectl 1.32.13을 그대로 사용한다. kind 0.33 공식 기본 이미지 1.37은 현재 kubectl과 큰 버전 차이가 있어 [공식 이미지 목록](https://github.com/kubernetes-sigs/kind/releases)에서 확인된 `kindest/node:v1.32.2` digest를 사용했다. 최초 지정 `v1.32.13` 태그는 존재하지 않아 실패했고 바로 교체했다. Python 3.10 표준 `venv`는 `ensurepip` 부재로 실패했고 sudo 권한이 없어 기존 `uv 0.13.3`으로 프로젝트 `.venv`를 구성했다. `uv.lock`으로 의존성 해석을 고정한다.

## D05 — 키·승인·탐지 경계

Treasury 키는 이후 로컬에서 무작위 생성해 Kubernetes Secret에만 저장하고 Anvil 기본 공개 키를 사용하지 않는다. 정상 출금은 정확한 transaction hash를 승인 레코드에 먼저 연결해 저장하고 브로드캐스트한다. B01은 hash·chainId·token 일치를 요구한다. B0/B1/B2/P의 입력 범위 차이를 별도로 보고한다. N6 지연 승인, A5 클러스터 외부 키 사용은 필수 반례다. 선택 D3는 kind 기본 CNI의 NetworkPolicy 강제를 보장하지 않으므로 현재 방어 주장 대상에서 제외한다.

## 남은 위험

호스트 감사 파일은 root:root 0600이며 일반 사용자 직접 읽기가 불가능하다. 전용 컨테이너 `docker exec`로만 읽는다. Docker 접근 권한 자체가 강력하므로 실험 VM 내에서만 사용한다. Audit Log의 사용자·URI는 민감한 활동 메타데이터이므로 `.runtime` 밖에 원본을 복사하거나 커밋하지 않는다.
