# Q8-RESURRECTION R1 — Independent Technical Audit

- **감사일:** 2026-12-05, Asia/Seoul.
- **최종 판정:** **`CONTINUE_WITH_MAJOR_REWORK`**.
- **고정 리뷰 대상:** `Superl3/Q8_Resurrection@d230a48c569d28e6715d0af0188471b55a0ba300`.
- **대상 PR:** [통합 PR #9](https://github.com/Superl3/Q8_Resurrection/pull/9), [S4 증거 PR #10](https://github.com/Superl3/Q8_Resurrection/pull/10).
- **산출물 범위:** 독립 리뷰 문서만 작성한다. 기존 구현, `main`, PR #9를 수정하거나 병합하지 않았다. 실기 접근·언락·플래싱·다운그레이드·초기화는 수행하지 않았다.
- **증거 취급:** 공개 소스와 CI, 보관된 Windows/WSL 파일을 직접 읽고 제한된 호스트 재현을 수행했다. 기존 보고서의 결론은 검증 대상이며, 인용만으로 사실로 채택하지 않았다. 독점 펌웨어·XML·ACDB·실기 원본 로그는 이 문서에 포함하지 않는다.

## 1. Executive Verdict

**공유 LineageOS 22.2 / MSM8996 Linux 4.4 기반은 유지하되, 현재 ANNA 통합 방식과 빌드 경로는 크게 수정해야 한다. 현재 결과물은 설치 가능한 Q8 ROM이 아니다.**

계속할 근거는 실제로 존재한다. 역사적 ANNA 소스가 있으며, 현재 4.4 트리에 ANNA가 사용했던 HPLUS 디스플레이 계열, SW49407 터치, ES9218 및 SEC MI2S 구현이 남아 있다. V20 참조 커널과 ANNA 후보 DTB 8종의 빌드 산출물도 실재한다. 기존 F 보고서의 성공·실패를 로컬 파일과 로그로 대조할 수 있었다. 이를 모두 폐기하고 G5/G6 전체 기기 트리 또는 3.18 커널로 이동할 근거는 부족하다.

반면 실제 목표까지의 핵심 연결이 빠져 있다.

1. **P0: 잠긴 X800L20j에서 자작 kernel/recovery를 실행하고 복구하는 경로가 입증되지 않았다.** root, LAF 접근, stock 복구, 이미지 내부 서명 검사는 커스텀 이미지 실행 허가와 서로 다른 조건이다. 컴파일 성공은 이 장벽을 해소하지 않는다.
2. **ANNA 커널은 DTB 생성까지만 확인되며 최종 `vmlinux` 링크에 실패한다.** 누락된 8개 디스플레이 함수는 새로 발명할 기능이 아니다. 실제 historical ANNA가 선택한 HPLUS 구현을 현재 config에서 누락했다. 그러나 이를 연결해도 AOD-off 터치 PM, 충전·thermal 바인딩, codec revision 판정 문제가 남는다.
3. **ESS 경로에는 직접 재현되는 두 가지 소스 결함이 있다.** 필수 backend 문자열은 CAF의 잘못된 rate/format backend를 고르고, CAF 내부 reroute는 요청이 켜진 상태에서도 ESS 선택을 지운다. 기존 오디오 host/anchor 검사는 이 결함들을 통과시킨다.
4. **Android 제품과 vendor 실행 환경이 완성되지 않았다.** 현재 manifest는 참조 목록이며, 최종 downstream 커밋·제품 설정·private vendor closure·VINTF/SELinux 조합으로 이어지지 않는다. 실제 Audio HAL 또는 ROM 컴파일 성공은 없다.
5. **오프라인 개발 컴파일과 설치 승인이 결합되어 있다.** 현재 CI의 component job은 컴파일 오류를 찾기 전에 누락된 승인 profile에서 실패한다. 실제 빌드 job은 PR에서 실행되지 않는다. 개발용 소스 컴파일을 허용하면서 설치·배포는 별도로 제한해야 한다.

따라서 권고는 **제한된 오프라인 통합 복구와 정확한 모델의 부트 실행 가능성 조사를 병렬 진행**하는 것이다. 새 서비스·검증 프레임워크·기능 확장은 보류한다. 부트 조사에 종료 조건을 두고, 실행 가능한 후보가 남지 않으면 기능 개발을 중단하고 프로젝트 지속 여부를 재결정한다. 현재 자료만으로 Q8의 영구적 불가능성을 증명할 수 없으므로 `BLOCKED_BY_FUNDAMENTAL_LIMITATION`으로 단정하지 않는다. 반대로 현재 구조를 거의 그대로 유지해도 된다는 `CONTINUE` 판정도 부적절하다.

### 1.1 원격 HEAD와 커밋 관계

감사 시 GitHub API와 실제 Git 객체를 교차 확인했다. 아래 SHA는 브랜치 이름이 아닌 리뷰의 기준이다.

| 항목 | 확인한 상태 / SHA |
|---|---|
| `main` | `5630d137f0840e175a5a0065be1259c64c4ffa01` |
| PR #9 `integration/bringup` | open, draft; HEAD `d230a48c569d28e6715d0af0188471b55a0ba300` |
| PR #10 `evidence/stock-firmware` | open, non-draft; HEAD `d616da3c13a13869284ed7a3af180e4ad5aa28ac` |
| PR #9 내 S4 병합 커밋 | `10de7a5cc1aeb524a31791690dcbc18304d9818c`; 부모 `64f254265183609f5369e63e288ad24296068bd3`, `d616da3c13a13869284ed7a3af180e4ad5aa28ac` |
| 관계 | `main`과 PR #10 HEAD 모두 리뷰 대상의 ancestor. S4는 이미 리뷰 대상에 포함됨 |
| PR #9 CI용 merge ref | `ef88cd0aed5e5fef49dd905b4765333c11ffbb6e` |
| 대상 HEAD와 CI merge의 tree | 둘 다 `9f7be44d0494fc46e5708ad6e99dec4aae023446`; CI가 검사한 파일 내용은 대상과 동일 |
| PR #9 변경량 | `main` 대비 145개 파일, +75,852 / −14줄 |
| 리뷰 문서 브랜치 | `review/r1-independent`, 위 `main`에서 분기. 구현 변경이 문서 PR에 섞이지 않도록 대상 코드는 permalink로 참조 |

`manifests/upstream-candidates.json`의 12개 원격 브랜치를 `git ls-remote`로 재조회했고 모두 `SOURCE_LOCK` pin과 일치했다. **현재 pin이 낡아서 실패한다는 근거는 없었다.** 그러나 이 12개 pin은 Android 전체의 transitive resolved manifest나 패치 적용 후의 최종 source revision을 대신하지 않는다. [S01][S01] [S02][S02]

### 1.2 판정 용어와 심각도

- `VERIFIED_ON_DEVICE`: 지정한 이미지·기기에서 실제 관측된 기능에만 사용한다. 순정 20j 관측을 포팅 ROM의 검증으로 전용하지 않는다.
- `BUILD_VERIFIED`: 명시한 target의 실제 컴파일·링크 산출물이 존재한다. V20 kernel, ANNA DTB, host executable을 서로 다른 target으로 표기한다.
- `STATIC_VERIFIED`: 소스 추적, 파일·해시 일치, 정적 구조 또는 한정된 host 재현이다. runtime 성공을 뜻하지 않는다.
- `IMPLEMENTED_UNTESTED`: 코드가 있지만 해당 통합 환경의 빌드·실행 확인이 없다.
- `BLOCKED`: 필요한 입력·연결·컴파일 또는 실행 조건이 충족되지 않았다.
- `NOT_EXERCISED`: 해당 검증을 수행하지 않았다.

P0는 목표 실행 자체의 중단 조건, P1은 빌드·핵심 기능·설치 안전을 막는 결함, P2는 개발 효율·검증 신뢰성·증거 관리 문제, P3는 낮은 영향의 정리 항목으로 사용한다. 심각도와 검증 상태는 별개다.

## 2. 실제로 구현 및 검증된 기능

### 2.1 현재 도달 지점

| 영역 | 독립 확인한 결과 | 허용되는 판정 | 아직 입증하지 못한 것 |
|---|---|---|---|
| 순정 20j baseline | 보관 S1 ZIP의 CRC 및 151/151 기록 hash 일치; sampled 로그의 X800L20j/LGM-X800L, locked/green/enforcing 관측 일치 | 과거 순정 `VERIFIED_ON_DEVICE` 기록의 무결성을 R1에서 `STATIC_VERIFIED` | 현재 기기 재관측, 커스텀 부팅 |
| 순정 오디오 증거 | S2 ZIP 8개, 각각 23개 기록, 총 184/184 hash 일치; 각 ZIP은 20 verified / 3 blocked 기록 | 과거 stock 측정·로그의 존재 및 무결성 | 새 HAL 재생, 아날로그 품질, bit-perfect |
| 펌웨어 증거 | 10h/20a KDZ 원본 전체 SHA-256 재계산; S4 공개 checksum 8/8 일치 | `STATIC_VERIFIED` | R1에서 전체 재추출하거나 모든 51개 image를 다시 독립 디코딩한 것은 아님 |
| 참조 커널 | V20 `Image.gz-dtb`, `vmlinux`, config, log 실재; reference artifact manifest 24/24 hash 일치 | **V20 참조 커널 `BUILD_VERIFIED`** | ANNA 보드 부팅 |
| ANNA 후보 DTB | 개별 8/8 DTB hash 일치; tuple·비교 결과 존재 | **ANNA DTB Kbuild `BUILD_VERIFIED`** | 전체 kernel link, electrical equivalence, live board 선택 |
| ANNA 커널 | 첫 컴파일 오류와 수정 후 최종 링크 오류의 실제 로그 확인; `vmlinux` 산출물 없음 | **`BLOCKED`** | ANNA `Image.gz-dtb` 또는 boot image 성공 |
| 오디오 host 코드 | Python 12개, 작은 C route policy, pinned source transform anchor 12개 검사 통과 | 해당 host/static 범위만 `STATIC_VERIFIED` / host target build | Android adapter/service/HAL compile |
| Q8 calibration | ACDB 7개 실제 바이트 hash를 보관 audit JSON과 대조해 일치 확인 | 확보·동일성 `STATIC_VERIFIED` | DSP loader 적용·음향 보정 효과 |
| 제품/vendor/ROM | 파일 skeleton과 검사 도구 존재, 최종 제품 연결 없음 | `IMPLEMENTED_UNTESTED` / `BLOCKED` | lunch→HAL→vendor→bootimage→ROM 경로 |
| 필수 하드웨어 기능 | 포팅 이미지에서 직접 수행된 검증 없음 | 모두 `NOT_EXERCISED` | display/touch/DAC/Wi-Fi/BT/microSD/USB/충전/thermal/suspend의 포팅 성공 |

S1의 151개 기록 자체는 103 `VERIFIED_ON_DEVICE`, 46 `BLOCKED`, 2 `STATIC_VERIFIED`로 분류되어 있다. 이 기록 개수는 기능 성공 개수가 아니다. R1은 보관 자료를 확인했으며 실기에 다시 접속하지 않았다.

### 2.2 실제 CI job과 실패 단계

다음은 과거 다른 커밋의 녹색 결과가 아니라, 리뷰 대상과 같은 tree를 검사한 PR #9 run이다. [F-FINAL][P-F]에 실린 이전 run 목록을 현재 HEAD의 결과로 대신하지 않았다.

| Workflow / run | job / 결과 | 실제 범위와 한계 |
|---|---|---|
| [Bootstrap 47389032998](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032998) | `145237079057` success | 저장소 구조 검사 |
| [Kernel 47389032924](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032924) | `145237078130` success; reference-compile `145237189639` skipped | kernel/DT host 검사 및 내려받은 소스 3개에 대한 patch 적용 검사. PR의 kernel compile 아님 |
| [Component 47389032912](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032912) | preflight **`145237078469` failure**; build `145237200006` skipped | `M-approved build-profile.json and resolved.xml are absent`, exit 2. 컴파일 명령 도달 전 실패 |
| [Audio 47389032945](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032945) | pinned-transform `145237079194` success; host `145237079328` success | 12 anchors/no writes, Python 12개와 작은 C policy. Android HAL·DAC service compile 아님 |
| [Fast validation 47389032899](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032899) | `145237079181` success | 정적/호스트 검증 |
| [Bootloader offline 47389033116](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389033116) | synthetic `145237079505`, extractor-build `145237080141` success | 합성 fixture 및 추출기 build. 기기에서 취약점·언락 실행 없음 |
| [Device static 47389032863](https://github.com/Superl3/Q8_Resurrection/actions/runs/47389032863) | `145237078479` success | 40개 테스트; BoardConfig의 의도된 거부도 성공 조건으로 검사. Android 제품 compile 아님 |

CI가 범위를 감춘 것은 아니다. workflow/로그는 대체로 `no compilation`, `host only`, `NOT_EXERCISED`를 명시한다. 문제는 **핵심 통합 오류를 찾는 실제 compile lane이 존재하지 않는 상태**이며, 호스트 검사 수를 빌드 완성도로 읽어서는 안 된다.

### 2.3 R1의 추가 재현과 한계

- 실제 CAF backend 선택 함수에 대한 host 실행으로 `headphones → HEADPHONE_BACKEND(3)`, 필수 ANNA 문자열 `headphones tert-mi2s-headphones → DEFAULT_CODEC_BACKEND(0)`를 재현했다.
- 원본 `amplifier_adapter.inc`를 포함한 host harness에 CAF의 내부 disable/enable 순서를 적용했을 때 `ess=1, refs=1 → ess=0, refs=2`가 됐다. 요청은 true로 유지됐다. 이는 실제 Android HAL의 실행이 아닌 **원본 adapter에 대한 호출 순서 반례**다.
- 현재 DT gate는 fixture의 실제 pin/function 및 `qcom,msm-id` 변경을 각각 허용했다. `compare_stock()`가 두 경우 모두 빈 오류 목록을 반환했다.
- 깨끗한 upstream의 config-only probe에서 HPLUS, 6개 override, LCD_POWER_CTRL가 `y`, AOD는 `n`으로 유지됐다. 타 기종 machine macro 없이 가능한 선택이다. ANNA 전체 링크를 새로 성공시킨 것은 아니다.
- 오디오 12/12, infra 5/5, S4 comparison 9/9, route-policy host 검사는 통과했다. 일반 `tests/test_*.py` discovery는 70개 중 55개 통과, 15개는 이 감사용 cloud 환경의 `clang` 부재로 setup error였다. 이를 소스 회귀 또는 70/70 통과로 보고하지 않는다. 관련 CI의 실제 job 결과는 위에 별도로 기록했다.
- Android 전체 sync/build, kernel full rebuild, 20j 부트 바이너리 역분석, 새 실기 검증은 수행하지 않았다. 새 감사 코드·harness는 scratch에서만 사용했고 구현 tree에 추가하지 않았다.

## 3. 현재 개발 진행 상황에서 과대평가된 부분

**기존 F/M 보고서는 많은 한계를 정확히 적었다. 이 감사는 허위 성공을 주장한 팀이라는 결론을 내리지 않는다.** 다만 다음 성과를 서로 치환하면 프로젝트 진척을 크게 오판한다.

| 실제 성과 | 과대 해석하면 안 되는 결론 |
|---|---|
| V20 참조 커널 빌드 | Q8 커널 링크·부팅 가능 |
| historical ANNA DTS 가져오기와 DTB 8개 생성 | 선택된 실기 PCB의 GPIO·전압·충전·thermal·panel sequence가 올바름 |
| 이미지 내부 인증서 서명 검증 | OEM trust chain이나 잠긴 loader가 자작 이미지를 허용함 |
| S4 20a 데이터 확보 | 현재 20j의 aboot·vendor bytes까지 같은 것으로 확정 |
| ELF class/SONAME/DT_NEEDED 목록 | Android 15 linker namespace·symbol·dlopen 의존성 해결 |
| Q8 ACDB 7개 해시 일치 | DSP가 해당 calibration을 로드했고 실제 경로에 적용됨 |
| DIRECT profile·96/192 kHz 요청·mixer path 존재 | ESS BE의 실제 clock/format, 아날로그 출력 또는 bit-perfect 확인 |
| on/off property·작은 route state 함수 | 자동 impedance/amp mode, 동시 stream, hotplug, PM lifecycle 완성 |
| pinned-transform 12개 anchor | 패치가 실제 checkout에 적용되어 Android로 compile됨 |
| CI의 의도된 BoardConfig 거부 성공 | 올바른 BoardConfig/product가 준비됨 |

변경량도 완성도 지표가 아니다. +75,852줄 중 `reports/firmware`가 54,599줄, historical DTS 후보 patch가 13,723줄이다. 이 데이터와 원본 출처는 유용하지만 실행 코드 통합이나 테스트 통과율로 환산할 수 없다. 첫 `vmlinux`, 첫 Android audio module, 첫 완전한 vendor output, 첫 custom boot처럼 **구체적 산출물**로 진행 상황을 관리해야 한다.

현재 핵심 문제는 조사량 부족만이 아니다. 이미 있는 구현을 연결하지 못하고, 실행 가능한 코드보다 승인 파일·생성기·중복 검증 경로를 먼저 늘린 결과 실제 compiler가 알려 줄 결함을 늦게 발견하는 구조다. R1-A01/A02는 기존 모든 오디오 host check가 통과하는 동일 소스에서 재현된다.

## 4. 근본적인 실현 가능성과 치명적인 장애물

### 4.1 R1-B01 — P0: X800L20j의 커스텀 코드 실행 및 복구 경로 미입증

**상태:** 프로젝트 실행 조건 `BLOCKED`; 영구 불가능의 증명은 아니다.

**위치:** [BOOT_CHAIN:6,19,28][P-BOOT], [UNLOCK_FEASIBILITY:2–19][P-UNLOCK], [RECOVERY_PLAN:6–12][P-RECOVERY], `tools/boot-analysis/boot_signature.py:89–120`, `anna_s3_check.py:112–122,185–189`.

**확인 근거와 재현:** 현재 문서에서 실행·복구 후보는 미확정이며, 실제 보관 S1은 locked/green/enforcing stock 상태다. `boot_signature.py`는 내부 인증서 검사 후에도 `oem_trust=NOT_VERIFIED`, `boot_authorized=False`를 반환한다. 이 한계 표시는 옳다. GPT/ELF/BootSignature 파싱과 해시 일치는 OEM root of trust, 이미지 허가 분기, rollback 조건 또는 우회를 확인하지 않는다. 해당 소스 반환값과 S1의 모델·빌드 관측을 대조하면 재현 가능하다.

**예상 영향:** ROM을 완성해도 목표 기기에서 실행하지 못할 수 있다. 이 P0를 기능 구현으로 우회하여 닫을 수 없다. Linux root, LAF read/write, stock image 복원, unsigned kernel 실행, early-loader 복구를 개별 능력으로 다뤄야 한다.

**구체적 수정 방향:** 20a를 오프라인 비교 기준으로 두고, 정확한 20j aboot/early-loader/LAF의 출처·hash와 접근 가능성을 먼저 결정한다. 각 후보에 최초 접근 권한, 실제 이미지 허가 분기, 서명/rollback 제약, 실패 시 복구 수단을 연결한다. 조사 범위를 한 차례의 bounded feasibility milestone으로 제한한다. 타 LG loader 이식이나 파티션 삭제로 가능성을 탐색하지 않는다.

**객관적 완료 기준:** 정적 단계에서는 exact binary와 함수/분기, 필요한 선행 권한, 반증된 조건을 제시할 수 있어야 한다. 실제 완료는 별도로 승인된 시험에서 모델·firmware·자작 이미지 hash·커널 식별 문자열이 일치하고, 독립적인 복구 경로가 입증될 때만 `VERIFIED_ON_DEVICE`로 판정한다. 실행 가능한 후보가 남지 않으면 추가 DAP 기능 투자를 멈추고 목표 기기의 변경 또는 개발 중단을 재평가한다.

### 4.2 기존 사례 탐색과 R1-B02 — P2: 누락된 비교 후보를 한정적으로 조사해야 한다

**위치:** [UNLOCK_FEASIBILITY:4–17][P-UNLOCK], [RECOVERY_PLAN:16–20][P-RECOVERY], `reports/firmware/X800L20a/inventory.json`의 `raw_resources`/`aboot` 항목.

**확인 근거와 재현:** 정확한 Q8 2017/ANNA/X800/H970 이름으로 공개 사례, TeamWin LG 목록, Lineage 기기 정의, historical ANNA 소스, lglaf 이슈를 조사했다. 공식 TWRP/Lineage 등록과 재현 가능한 exact-X800L custom boot 성공 자료는 확보하지 못했다. 이는 비공식 개발이 역사적으로 전혀 없었다는 증명이 아니다. Q8 2018이나 V20/G6 결과는 Q8 2017 성공으로 채택하지 않았다. [S03][S03] [S04][S04]

다음 비교 단서는 기존 후보표에 구체적으로 반영되지 않았다.

- **CVE-2020-12753:** 원 연구는 LG `raw_resources` 그래픽 파서와 aboot/SBL1 문제를 다룬다. 공개 PoC는 Stylo 4 AMZ/Q710ULM 20a/20c의 SBL1 변형만 시험했다고 명시한다. Q8 20a에도 관련 partition과 aboot가 있어 정적 함수 비교 이유는 생긴다. 그러나 파티션 쓰기 선행 조건과 Q8의 XBL/aboot 차이가 남으며, Q8 취약성 또는 언락 성공은 확인하지 않았다. 원 PoC를 실행하지 않았다. [S05][S05] [S06][S06]
- **G6 ENG BL:** 공식 Lineage H870D/H873 자료는 ENG BL 변형 및 2025 unlock guide를 연결한다. 원 guide는 접근 오류로 재독해하지 못했다. 비교할 모델·loader·서명 조건을 확인할 단서이지 Q8에 적용 가능한 방법은 아니다. [S04][S04]
- **상업 서비스:** Octoplus/Octopus의 X800K/L/S `direct unlock (test)` 표기는 custom bootloader unlock 입증이 아니다. GSMHosting 세부 로그와 일부 XDA 원문은 403으로 이번 독립 재확인이 불가능했다. lglaf의 실제 Q8 지원 또한 확인되지 않았다. 미확인 내용을 성공 사례로 승격하지 않는다. [S07][S07] [S08][S08]

**예상 영향:** 중요한 반증 후보를 놓치면 구현 투자를 계속하면서 같은 `BLOCKED`만 반복한다. 반대로 타 모델 사례를 적용 가능한 해결책으로 읽으면 위험한 결론에 이른다.

**구체적 수정 방향:** 새로운 추출·승인 프레임워크 대신, 위 후보의 exact tested model/build, Q8 binary hash, 관련 함수와 도달 조건, 필요한 쓰기/실행 권한을 한 표에서 판정한다. 필수 조건이 없으면 해당 후보를 닫는다. exploit 구현·기기 실행은 이 감사의 권고 범위가 아니다.

**객관적 완료 기준:** 각 후보를 ‘Q8 바이너리에서 조건 확인’, ‘필수 조건 부재로 반증’, ‘원본/권한 미확보로 조사 불가’ 중 하나로 분류한다. 모델명 유사성이나 `raw_resources` 존재만으로 PASS하지 않는다.

### 4.3 기반 소스 선택

| 후보 | 확인한 재사용 가치 | 판정 |
|---|---|---|
| LineageOS 22.2 + 공통 MSM8996 4.4 + V20 계층 일부 | 실제 Android 15 legacy 플랫폼, ES9218/MI2S, 현재 HPLUS/SW49407 구현 | **기본 유지. 공통 SoC와 실제 ANNA board delta의 경계를 재정리** |
| G5/G6 전체 tree로 교체 | 같은 공통 커널, 다른 보드의 working code 비교 가능 | 전체 교체 이득 미입증. boot lock·Q8 wiring·calibration 해결책 아님 |
| historical ANNA 3.18 | 직접적인 ANNA DT/config/전원·panel lineage | 하드웨어 reference로 보존. 3.18 기반 Android 15의 호환·유지보수 비용을 별도로 평가해야 하며, 현재 공유 4.4보다 유리하다는 근거가 없음 |
| 기존 ANNA mirror | shminer와 DevG6에 실제 ANNA 파일 존재 | 기존 팀도 이미 발견했다. ‘ANNA 소스를 안 찾았다’는 비판은 부정확 |
| X800K/H970/L-01J | 변형 비교에 도움될 가능성 | X800L20j 대체 loader/vendor로 사용할 근거 없음. K 변형은 별도 증거 필요 |

historical 기준은 `shminer/android_kernel_lge_g5@88d0b6e4ed4b2540849da90c51eb776449bd2476`의 3.18.109다. 실제 ANNA 파일이 있다는 사실은 stock 20a/20j의 3.18.71-perf+와 정확한 OEM GPL release가 동일하다는 뜻이 아니다. `DevG6/kernel_lge_msm8996_2019@79d18034b87a8c73e6ae27a3e8a6b1014c9ca6bf`에도 ANNA 파일이 있지만 connectivity include가 빠진다. 현재 provenance 기록은 유지하되 exact firmware 대응은 미검증으로 남겨야 한다. [P-HIST][P-HIST]

## 5. 아키텍처 및 코드 결함

### 5.1 실제 Android/커널에 연결되는 부분과 주변 도구

| 경로 | 현재 역할 | 통합상 결론 |
|---|---|---|
| `kernel/anna/` | upstream patch·config fragment·13,723줄 DTS 후보·출처/비교 기록 | 전체 downstream kernel checkout 또는 완성된 kernel revision이 아님 |
| `device/lge/anna/` | Android 제품 skeleton, audio include, extraction seed | `*-verified.mk` 부재로 BoardConfig가 중단. rootdir/VINTF 등 실물 연결 미완성 |
| `audio/anna/` | 실제 C/C++ candidate adapter/service/policy | 실행될 수 있는 소스지만 manifest에 적용된 최종 Android compile 결과 없음 |
| `tools/kernel/`, `tools/audio/` | 검사기·config 조합·text transform·build wrapper | 유용한 개발 도구. 컴파일/실행될 BSP 자체와 구분 필요 |
| `tools/build/` | 승인된 snapshot 검사·sync/build 명령 wrapper | 실제 사용 가능한 dev snapshot/profile이 없어 일반 컴파일 진입 불가 |
| `manifests/` | 소수 후보 pin·참조 local manifest·예시 profile | transitive Android lock, anna project mapping, patched downstream revision 미완성 |
| `.github/workflows/` | host/static 검증 중심, 수동 managed build 선언 | PR에서 실제 Android/HAL/kernel compile을 입증하지 않음 |

### 5.2 발견 사항 색인

| ID | 심각도 | 요지 | 직접 증거의 종류 |
|---|---|---|---|
| R1-B01 | P0 | exact 20j custom boot와 복구 미입증 | stock archive, boot checker, 후보 상태 |
| R1-B02 | P2 | boot 비교 후보와 종료 조건 부족 | primary 자료와 기존 후보표 대조 |
| R1-K01 | P1 | 실제 ANNA HPLUS driver family 누락 | historical/current 소스, config-only probe |
| R1-K02 | P1 | AOD-off가 정상 SW49407 PM 통지도 제거 | 실제 notifier/callback 호출 관계 |
| R1-K03 | P1 | old charging/thermal DT와 current parser 불일치 | F resolved config, stock DTS, current driver |
| R1-K04 | P1 | DT gate의 전기적 의미 누락 및 one-to-eight 모순 | fixture 반례, wrapper loop |
| R1-K05 | P1 | 새 ANNA macro에서 codec 판정 분기 변경 | ES9218 probe/board revision 코드 |
| R1-A01 | P1 | ESS backend index와 rate/format 계약 오류 | 실제 CAF 함수 host 실행, kernel setter 추적 |
| R1-A02 | P1 | CAF reroute 후 ESS 선택 소실 | 원본 adapter host 호출 순서 반례 |
| R1-A03 | P1 | impedance→Normal/Advanced/AUX 정책 미구현 | driver·HAL·service·stock route 대조 |
| R1-V01 | P1 | 20a/20j 혼합 출처를 명시하지 못하는 승인 schema | 실제 파일 존재 여부, header 생성 코드 |
| R1-V02 | P1 | 제품/vendor/최종 downstream source 연결 미완성 | manifest·BoardConfig·package seed·ELF 자료 |
| R1-I01 | P1 | 설치 승인과 dev compile 결합 | gate 호출 및 실패 CI job |
| R1-I02 | P2 | CI와 여러 kernel entrypoint의 coverage/입력 불일치 | workflow·fragment·실제 F toolchain 대조 |
| R1-I03 | P2 | WSL 가상 여유와 실제 backing disk 용량 차이 | Windows/WSL read-only 관측 |
| R1-D01 | P2 | 현재 의사결정 문서가 S4 이전 상태 유지 | 동일 커밋 문서 간 직접 모순 |

## 6. 재사용할 코드와 폐기·단순화할 코드

| 대상 | 권고 | 이유 |
|---|---|---|
| Lineage MSM8996 4.4 core, CAF HAL, 공통 service/module | 유지 | 현대 Android를 지원하는 실제 기반. 보드별 데이터와 분리하면 재사용 이득 큼 |
| 현재 HPLUS, SW49407, ES9218 | 유지하며 ANNA delta 수정 | genuine ANNA lineage 존재. 타 기종 machine flag나 dummy 함수 불필요 |
| historical ANNA DT·config·소스 출처 | reference로 유지; 필요한 board delta만 점진 축소 | 정확한 board 단서. 무조건 가져오면 바뀐 driver binding을 놓침 |
| boot/GPT/hash/ELF 분석기 | 작은 도구로 유지 | 증거 무결성과 형식 확인에 유용. boot authorization·runtime 호환성 판정기로 확대 금지 |
| Q8 ACDB/route 추출·hash | private 입력 + 공개 추출 절차 유지 | V20 calibration을 쓰지 않고 실제 Q8 자료를 추적 가능 |
| `tools/audio/port.py` textual transform | 일회성 migration 보조로 축소 | 최종 소스는 보통의 git commit으로 pin. runtime 승인과 transform을 분리 |
| 중복 build wrapper/config 조합 | 하나의 명시적 diagnostic/DAP profile로 통합 | CLI/CI/Android에서 같은 source·fragment·toolchain 사용 |
| 누락된 승인 파일로 기능을 대체하는 계약 | 실제 제품 설정과 dev/release 구분으로 교체 | 형식 승인보다 compile 가능한 source가 먼저 필요 |
| 과도한 current-state 문서 | 현재 evidence index 한 곳으로 모으고 이전 보고서 날짜 고정 | 누가 무엇을 확보했는지 반복 조사 방지 |
| camera/fingerprint/DMB 등 대량 DT 가져오기 | probe dependency 확인 후 초기 대상에서 제외 | 공유 regulator/pinctrl까지 무분별하게 지우지는 않음 |
| 새 DAC daemon/UI/filter engine | 추가하지 않음 | 현재 한 개 route owner와 정상 출력부터 필요 |

**기존 기능의 불필요한 재구현을 피할 부분:** `IDacControl@2.0`는 hardware/lge upstream에 이미 존재한다. 이를 프로젝트가 새 인터페이스를 발명했다고 비판하는 것은 틀리다. 현재 LOS common은 legacy HIDL Audio 6.0 선언과 복수 HIDL 버전 service 경로를 갖는다. Android 15라는 이유만으로 곧바로 새 AIDL HAL을 작성하는 것이 최단 경로는 아니다. 실제 pinned source module을 재사용하되 route 소유권·호출 순서를 고쳐야 한다. [U-HIDL][U-HIDL] [U-DAC][U-DAC]

**라이선스 및 출처:** 조사한 kernel import는 GPL 표기와 원 소스 출처를 보존하고, `source-blobs.json`은 commit/blob/hash를 기록한다. 기존 LGE service의 copyright도 남아 있다. 이 감사에서 구체적인 GPL/저작권 위반을 입증하지 못했다. 다만 저장소 전체에 적용할 단일 top-level LICENSE가 없고 GPL kernel 자료와 Apache 계열 소스가 섞여 있으므로, 재배포 시 per-file SPDX·NOTICE·원본 copyright와 대응 소스를 보존해야 한다. blanket license를 임의로 붙이지 않는다. lglaf의 MIT 라이선스는 확인 가능하므로 `UNLOCK_FEASIBILITY`의 미확정 표기는 정리할 수 있다. 소스 mirror의 공개 라이선스는 stock proprietary binary 재배포 권한을 주지 않는다. [S08][S08]

## 7. 부트로더, 커널, Vendor, Audio, Build별 지적 사항

부트 분야의 R1-B01/B02는 4절에 완전한 발견 사항으로 기록했다. 아래 모든 위치는 별도 표시가 없으면 고정 대상 `d230a48...` 기준이며, upstream 위치는 끝의 정확한 SHA permalink를 사용한다.

### 7.1 Kernel / Display

#### R1-K01 — P1: historical ANNA의 실제 HPLUS 구현을 선택하지 않았다

**위치:** [hardware-candidate.config:4–11][P-HWCFG]; historical [`anna_common:458–466`][H-ANNA]; current `drivers/video/fbdev/msm/Kconfig:351–355`, `lge/Makefile:1–9`, [HPLUS power source][U-HPLUS-PWR], [HPLUS panel source][U-HPLUS-PANEL].

**확인 근거:** historical ANNA는 `CONFIG_LGE_DISPLAY_HPLUS_COMMON=y` 및 여섯 MDSS override를 선택했다. 현재 base config는 override와 `LGE_LCD_POWER_CTRL`을 켜지만, ANNA 후보는 필요한 HPLUS family를 선택하지 않는다. 현재 HPLUS Kconfig 의존성은 `LGE_DISPLAY_COMMON`이며 ELSA/H1/LUCYE 같은 타 기종 machine 선택을 요구하지 않는다. 현재 tree의 실제 정의는 다음과 같다.

| F의 undefined symbol | 현재 4.4의 구현 파일 / 줄 |
|---|---|
| `mdss_dsi_ctrl_shutdown` | `lge/hplus/lge_mdss_dsi_hplus.c:21` |
| `lge_panel_power_off` | 같은 파일 `:81` |
| `lge_panel_power_on` | 같은 파일 `:169` |
| `mdss_dsi_panel_power_on` | 같은 파일 `:241` |
| `mdss_dsi_panel_power_off` | 같은 파일 `:309` |
| `mdss_dsi_panel_reset` | `lge/hplus/lge_mdss_dsi_panel_hplus.c:72` |
| `mdss_dsi_panel_on` | 같은 파일 `:213` |
| `mdss_dsi_panel_off` | 같은 파일 `:365` |

**재현:** clean `d06f8fda...`에서 별도 `O=` 디렉터리에 base defconfig를 만들고 `scripts/config`로 HPLUS를 enable, AOD를 disable한 뒤 `olddefconfig`를 실행했다. exit 0이며 HPLUS/LCD_POWER_CTRL/6 override가 유지되고 다른 machine은 선택되지 않았다. 이 clean tree에는 프로젝트의 ANNA machine patch를 적용하지 않았으므로 **config 의존성만 검증**했다. F의 실제 `resolved-v2.config`와 link log도 HPLUS 누락 및 위 8개 미정의 심볼을 뒷받침한다.

**예상 영향:** 현재 링크 실패를 ‘ANNA panel lifecycle 전체가 없는 상태’로 해석하면 이미 존재하는 구현을 재작성하게 된다. 반대로 symbol을 dummy로 채우면 실제 전원·reset·shutdown 동작이 없는 커널이 만들어진다.

**구체적 수정 방향:** genuine ANNA HPLUS family를 선택하고 필요한 override를 유지한다. historical/current HPLUS의 실제 차이만 검토한다. 현재 power-on은 vddio, 3 ms, vpnl, 3 ms, regulator/reset 경로를 갖고 있으며, 3.18→4.4에서 `mode_gpio`→`lcd_mode_sel_gpio` 등 API 수정도 이미 반영되어 있다. 오래된 파일 전체를 덮거나 foreign machine flag를 강제할 이유가 없다. 실제 Q8 공급 전원·reset/DCS/DSC 값과의 일치는 별도로 확인한다.

**객관적 완료 기준:** 실제 ANNA config로 `vmlinux`가 링크되고 `nm`에서 8개 symbol이 의도한 HPLUS object에 각각 하나씩 정의되어야 한다. config/source/toolchain hash를 남기고 타 기종 machine 선택이 없어야 한다. 그 결과를 display/touch 실기 성공으로 승격하지 않는다. R1-K02/K03 및 board 전원 검토까지 끝나야 설치 후보가 된다.

#### R1-K02 — P1: AOD-off가 정상 SW49407 화면 PM 알림도 제거한다

**위치:** [hardware-candidate.config:10–11][P-HWCFG]; [SW49407 `touch_sw49407.c:235–249,1567–1576,1691,2311–2315`][U-TOUCH]; `touch_core.c:531–555,717–721`; HPLUS panel `:346–356,429–438`.

**확인 근거와 재현:** SW49407은 core의 일반 FB suspend/resume callback을 log-only callback으로 교체하고, `LCD_EVENT_LCD_MODE` 통지로 U0/U3 및 `FB_SUSPEND/RESUME`를 갱신한다. HPLUS panel의 두 발행부는 AOD config 안에 있다. 다른 관련 발행부인 `lge_mdss_aod.c`도 AOD일 때만 빌드된다. 현재 AOD-off 경로에는 같은 역할의 통지가 없다. SW49407의 clock-off/LPWG_NONE deep-sleep은 U0 상태를 요구한다.

반증 가능 경로도 읽었다. `touch_spi.c:202–237`, `touch_i2c.c:209–243`의 bus PM은 `state.pm`과 pending IRQ를 처리하지만 SW49407의 LCD mode나 해당 suspend/resume callback을 대신 호출하지 않는다. 다른 touch chip의 `NOTIFY_FB` 발행부는 SW49407/HPLUS 대체 경로가 아니다. 따라서 이는 단순히 ‘AOD를 끄면 안 될 것 같다’는 추측이 아니라 실제 화면 이벤트 경로 단절이다.

**예상 영향:** 정상 blank/unblank에 따른 터치 절전·재초기화가 누락될 수 있고, 화면 꺼짐 음악 재생의 전력·IRQ·resume 안정성에 영향을 줄 수 있다. Linux 전체 suspend 불가 또는 실기 터치 고장을 이미 관측했다는 뜻은 아니다.

**구체적 수정 방향:** 세컨드 스크린/AOD 기능과 메인 화면 PM 통지를 분리한다. non-AOD HPLUS에서 순서가 맞는 U0/U3 통지를 발행하거나, 같은 상태 전이를 수행하는 SW49407 FB callback을 연결한다. 숨은 의존성을 복구하려고 불필요한 AOD 기능 전체를 되살리지 않는다.

**객관적 완료 기준:** AOD-off 소스에 하나의 일관된 blank/unblank→touch PM 경로가 있어야 한다. 이후 별도 승인된 실기에서 반복 화면 전환 후 터치, reset recovery, 의도한 low-power 상태, IRQ/wakeup 및 screen-off 재생을 검증한다. 링크 성공만으로 닫지 않는다.

#### R1-K03 — P1 / 설치 차단: 역사적 charger·thermal DT가 선택된 4.4 driver와 맞지 않는다

**위치:** [historical DTS patch:7215–7230,7384–7386,8531–8538][P-DTSPATCH]; current [`qpnp-smbcharger_extension.c:521–549,1008–1145,2072–2088,2151–2162,2181–2185`][U-CHG-EXT]; [`qpnp-smbcharger.c:8337–8349,8872–8875,8981ff,9661,9715`][U-CHG]; [JEITA binding:222–227][U-CHG-BIND].

**확인 근거:** F의 실제 config는 `QPNP_SMBCHARGER_EXTENSION=y`, `LGE_FIX_BATT_TEMP_READING=y`, `LGE_PM=y`다. 후보는 old `lge,charging_controller`/`lge,monitor-thermal`, 3100 mA/4400 mV 설정, `qcom,jeita-temp-hard-limit=<0>`를 가져온다. 실제 stock20a DTS 8종에도 old policy node와 JEITA=0이 있으며 modern `somc,` thermal 속성은 없다. 현재 커널에는 위 old 두 compatible의 consumer가 없다.

현재 extension은 `somc,thermal-mitigation-usb-{5v,6v,7v,8v,9v}` 및 `somc,thermal-engine-fastchg-current`를 읽는다. 첫 table이 없으면 `thermal_levels=0`, `thermal_mitigation=NULL`이 되지만 반환값은 성공이다. 온도 threshold도 absent일 때 0이다. `LGE_FIX_BATT_TEMP_READING` 경로는 정상적인 양의 battery temperature를 zero hot threshold와 비교해 HOT으로 분류한다. 이는 단순 DTS warning이 아니라 선택된 driver의 정책 입력 결손이다.

**재현 / 도달 경로:** `smbchg_probe→smb_parse_dt→somc_chg_smb_parse_dt→thermal table parser`를 추적했다. 기존 `qcom,thermal-mitigation` fallback은 extension 설정에서 컴파일되지 않는다. probe가 다른 선행 오류 없이 성공하면 `smbchg_hw_init`이 JEITA 설정을 쓴다. battery status read는 temperature work와 `lge_chg_temp_get_status`에 연결된다. 또한 **FIX_BATT_TEMP_READING=y는 기존 hot/warm/cool/cold handler·초기 상태·IRQ 등록을 제외**하므로 그 IRQ를 대체 보호가 남는다는 근거로 삼을 수 없다 (`qpnp-smbcharger.c:7244–7329,7912–7917,8981ff`).

binding과 실제 write 경로상 JEITA 값 0은 temperature hard limit을 끈다. 다만 stock도 같은 값인 이유는 원래 다른 소프트웨어 정책을 전제로 했을 가능성이 있으며, 이것만으로 모든 PMIC 보호가 사라지거나 열폭주가 발생한다고 단정하지 않는다. 확인된 결함은 **historical 보호 정책을 이식하지 않은 채 old DT를 새 parser에 넘기는 것**이다.

**예상 영향:** 정상 충전이 차단되거나 thermal 완화·배터리 온도 판단이 잘못될 수 있다. 패널 링크를 고친 뒤 바로 설치해도 된다는 판단을 막는 구체적인 결함이다. DTB compile 성공은 이 소비자/바인딩 불일치를 검출하지 못한다.

**구체적 수정 방향:** Q8 stock의 실제 전류·전압·온도 한계와 각 보호의 소유자를 먼저 정한다. 현재 driver schema에 그 의미를 포팅하거나 필요한 old controller 동작을 명시적으로 이식한다. V20 수치 복사, 임의 JEITA toggle, old thermal node 삭제로 검사만 통과시키지 않는다. 초기 offline compile에서는 미완성을 표시하고 설치 후보 생성·승인은 차단한다.

**객관적 완료 기준:** final config/DT/parser가 일치하고 필요한 table과 threshold가 의미 있는 값으로 채워져야 한다. 남긴 모든 power-policy node에 실제 consumer가 있어야 한다. 이후 승인된 실기에서 cold/hot charge inhibition, 전압/thermal response, suspend charging을 Q8 기준으로 검증한다. CPU/CPR/regulator 검증은 별도다.

#### R1-K04 — P1: DT gate는 실제 wiring을 놓치고 한 stock에 8개 board를 모두 일치시키려 한다

**위치:** [`tools/kernel/dtb_audio_gate.py:110–138`][P-DTGATE]; [`build_kernel.sh:80–96`][P-KBUILD]; `tests/test_anna_audio_dtb.py`, `kernel/anna/candidates/stock-comparison.json`.

**확인 근거와 재현:** `pins`는 참조한 node의 path 문자열만 보존한다. physical pin, function, drive, bias와 controller의 compatible/register identity를 비교하지 않는다. `qcom,board-id`는 남기지만 `qcom,msm-id`와 PMIC 선택을 잃는다. 기존 fixture를 deep copy한 뒤 gpio91/mi2s를 gpio17/gpio로 바꾸면 오류 목록은 `[]`였다. 별도의 fresh fixture에서 msm-id 246→305만 바꿔도 `[]`였다. 반대로 `@01010000`→`@1010000`처럼 같은 숫자의 unit address 표기는 path 차이로 실패한다. phandle 해석 자체는 있으나 의미 비교가 불완전하다.

두 번째 문제는 wrapper다. audio-enabled 빌드는 `ANNA_STOCK_DTB` 하나를 요구한 뒤 생성한 DTB 전부를 그 하나에 비교하고, 실패하면 `Image.gz-dtb` 전 단계에서 종료한다. 후보는 4개 board-id × 2개 SoC로 구성되어 있어 어떤 stock 하나를 골라도 최소 6개가 board-id 불일치로 실패한다. 단순 경로 정상화로 해결할 수 없다.

**예상 영향:** 전기적으로 잘못된 변경을 허용하면서 의미 없는 path 차이와 다른 board의 정상 후보는 차단한다. 검증 통과를 electrical approval로 읽을 수 없고, 일반 build wrapper도 현재 후보 집합으로 완주할 수 없다.

**구체적 수정 방향:** offline compile을 equivalence/install 판정과 분리한다. multi-DTB라면 각 SoC/board/PMIC tuple을 해당 stock DTB/hash에 대응시킨다. single-board package라면 선택된 후보만 실제 package에 넣는다. controller identity, physical pins/function/drive/bias를 비교한 후 harmless numeric spelling과 phandle 재번호를 정규화한다.

**객관적 완료 기준:** 실제 pin/function/bias/drive 또는 SoC/PMIC 변경은 실패하고, 의미가 같은 phandle·숫자 표기는 통과하는 반례 테스트가 필요하다. 8개 후보는 각각 올바른 stock pair로 보고되고, package가 미검증·모호한 board를 포함하면 실패해야 한다. 이 검사는 여전히 `STATIC_VERIFIED`다.

#### R1-K05 — P1: 새 ANNA namespace가 codec silicon 판정 동작을 바꾼다

**위치:** `kernel/anna/anna-selection.config:3–6`, `anna-audio.config:3–5`, board-selection patch; current [`es9218.c:2464–2472,2827–2832,2864–2872,2910–2945`][U-ES9218].

**확인 근거와 재현:** 기존 driver는 `MACH_MSM8996_ANNA_KR`/`ANNA_GLOBAL_COM`을 알지만 새 `MACH_MSM8996_ANNA`는 모른다. 역사적 ANNA special case는 **PCB revision 변수**를 HW_REV_B로 만들어 실제 chip-ID 판독 경로를 실행한다. 이를 ‘DAC silicon을 B로 가정하는 코드’라고 읽으면 안 된다. 새 macro에서는 PCB≤A가 ESS_A를 가정하고 B만 detect하며, 더 늦은 PCB는 ESS_B를 기본 선택하면서 B 조건의 ear-debug GPIO/insert-noise 경로를 건너뛴다. 실제 실기 PCB가 어느 분기를 타는지는 아직 미검증이다.

**예상 영향:** 같은 compatible과 mixer name이 있어도 실제 register/power/noise 처리 경로가 원래 ANNA와 달라질 수 있다. source namespace 정리로 하드웨어 분기까지 바뀌었다.

**구체적 수정 방향:** PCB revision과 codec silicon revision을 분리하고, ANNA match data 또는 명시적인 chip identification 경로로 표현한다. legacy/foreign machine macro를 켜서 우회하거나 silicon revision을 임의 강제하지 않는다.

**객관적 완료 기준:** 선택된 PCB와 codec 증거가 판정 경로에 연결되고, 지원 silicon 및 GPIO/power error path가 compile되어야 한다. 이후 승인된 probe log에서 예상 chip ID와 controlled insertion/removal을 확인한다. 실제 PCB가 미확정인 동안 기기 실패를 관측한 것으로 쓰지 않는다.

#### 7.1.1 추가 필수 하드웨어 항목의 결론

- **Board/DTB 선택:** rev0=`0x308`, revA=`0x608`, revB=`0x708`, rev1.0=`0xc08`; 후보는 msm-id 246/305를 포함한다. live SoC가 알려져도 PCB revision은 자동 결정되지 않는다. loader가 실제로 사용하는 전체 tuple과 package DTB set을 연결해야 한다.
- **SD0/SD1:** historical SEC MI2S rev0 RX/TX line mask는 1/1(SD0), revA/B/1.0은 2/2(SD1)이다. V20 revA 배선을 가져오면 안 된다. Android의 `tert-mi2s-headphones` 문자열과 실제 `SEC_MI2S_RX`도 다른 명명 계층이다.
- **microSD/USB/OTG:** microSD `sdhc_2`는 위 MI2S SD 신호와 별개다. card-detect polarity, I/O rail, pin state, suspend 및 OTG 공급/충전 전환은 아직 포팅 실기 검증이 없다. 이 감사에서 새 성공을 확인하지 않았다.
- **CPR/regulator:** 후보는 old ANNA overlay를 current qcom MTP/MSM include 위에 놓는다. old board 파일이 같아도 inherited defaults와 consumer가 달라진다. stock의 선택된 tuple과 final compiled DT에서 regulator 범위·supply graph·CPR operating point·CPU rail을 비교하고 실제 current driver가 읽는 속성인지 확인해야 한다. ncp6335d가 stock에 있다는 사실만으로 현재 전압 제어가 검증되는 것은 아니다.
- **Panel:** HPLUS 재사용은 함수 제공의 근거다. SW49407 panel의 공급 전원·LAB/IBB·reset 순서·DCS/DSC·geometry와 main-screen mapping까지 검증하지 않는다. 세컨드 스크린 기능 제외는 가능하지만 공용 PM 신호까지 지우면 R1-K02가 생긴다.

### 7.2 ESS Audio

#### R1-A01 — P1: 필수 ESS backend 문자열이 다른 rate/format control을 선택한다

**위치:** [`tools/audio/audit.py:137–139`][P-AUDIT]; [`amplifier_adapter.inc:22–26`][P-ADAPTER]; pinned CAF [`platform.c:2558–2561,2636–2639,3473–3512,6094–6098,6698–6704`][U-PLATFORM]; kernel [`msm8996.c:480–481,1057–1083,1339–1357,1998–2088,5509–5516`][U-MSM-AUDIO].

**확인 근거:** review contract는 `hifi_backend`를 `headphones tert-mi2s-headphones`로 강제하고 adapter가 그대로 `platform_set_snd_device_backend()`에 넘긴다. 실제 CAF `platform_get_backend_index()`는 `strncmp(tag, "headphones", sizeof("headphones"))`로 NUL까지 비교한다. 따라서 exact `headphones`만 `HEADPHONE_BACKEND`이고 필수 ANNA 문자열은 `DEFAULT_CODEC_BACKEND`가 된다. DSP interface `SEC_MI2S_RX` 설정은 이 index 판정을 대신하지 않는다.

**재현:** pinned 함수 본문을 그대로 가져와 enum/table/log만 host stub으로 만든 C 프로그램을 컴파일·실행했다. root 감사자가 같은 재현을 다시 실행했다.

```text
headphones -> 3 (HEADPHONE_BACKEND=3)
mandatory anna hifi tag -> 0 (DEFAULT_CODEC_BACKEND=0)
```

default backend는 `SLIM_0_RX SampleRate/Format`, headphone backend는 `SLIM_6_RX SampleRate/Format`을 쓴다. 그런데 실제 kernel의 SEC MI2S rate/format 변수는 SLIM_6 setter에서 갱신되고 초기값은 48 kHz/S16_LE다. `msm_be_sec_mi2s_hw_params_fixup`과 BCLK 설정도 그 변수를 사용한다. ‘96/192 지원 XML이 있으므로 bus도 high-rate’라는 연결이 성립하지 않는다.

**예상 영향:** framework의 요청과 ESS 물리 backend가 어긋나거나 기본 rate/format에 남을 수 있다. XML이 별도로 값을 강제할 가능성은 있지만 현재 source의 동적 mapping 오류를 없애지 않는다. 실기에서 이미 48/16로 출력됨을 측정했다는 주장은 아니다.

**구체적 수정 방향:** mixer route suffix, DSP interface, rate/format backend index를 별도 매핑으로 표현한다. 해당 kernel의 SLIM_6 control을 갱신하도록 작은 CAF source patch를 작성한다. 문자열을 `headphones`로 잘라 route suffix를 잃거나 모든 prefix를 같은 backend로 뭉치지 않는다.

형식도 같이 해결해야 한다. CAF는 stream format을 BE cfg에 전달하고 packed24를 `S24_3LE`로 설정하지만 ES9218 DAI는 `S24_LE`를 선언하며 `S24_3LE`를 포함하지 않는다. **FE의 packed24와 codec BE의 padded24는 별개**다. 필요한 DSP repack을 포함한 명시적 협상으로 연결해야 하며 packed24 FE 자체가 불가능하다고 단정하지 않는다. 현재 codec rate mask와 machine clock 경로로 native44.1/DoP/bit-perfect를 주장할 수도 없다. [U-ES9218][U-ES9218]

**객관적 완료 기준:** 정확한 ESS string의 index 회귀 테스트, 실제 Android HAL compile, 48→96→192 전환의 control 호출/값 추적, FE/BE format 표와 kernel constraints 일치가 필요하다. 이후 승인된 실기에서 BE hw_params와 실제 clock 또는 동등한 물리 증거를 확인해야 한다. AudioFlinger DIRECT만으로 완료 판정하지 않는다.

#### R1-A02 — P1: CAF shared-backend reroute가 ESS 선택을 지운다

**위치:** [`amplifier_adapter.inc:13–26,31–41`][P-ADAPTER]; `tools/audio/port.py:191–200`; CAF [`audio_hw.c:1194–1215,1386–1548,2312–2344`][U-AUDIOHW].

**확인 근거와 재현:** adapter의 `set_output_devices()`는 이미 headphone refcount가 양수이면 반환한다. 마지막 disable은 backend를 bypass로 돌리고 `anna_ess_selected=false`로 만든다. enable callback은 아무 일도 하지 않는다. CAF `check_usecases_codec_backend()`는 rate/format 변경 때 기존 stream을 모두 disable한 뒤 다시 enable할 수 있으며 이 내부 enable은 `set_output_devices()`를 재호출하지 않는다.

원본 adapter/route_policy를 include한 host harness에서 다음 실제 호출 순서를 모델링했다. property/platform/mixer는 host stub이며 Android 실행은 아니다.

1. ESS stream 한 개를 열어 refs=1.
2. 새 stream의 `set_output_devices()`는 refs>0이므로 반환.
3. CAF 내부 force_routing이 기존 endpoint를 refs=0까지 disable하여 ESS=false.
4. 내부 helper가 기존 stream과 새 stream을 enable하지만 ESS 재선택 없음.

```text
after first ESS stream: ess=1 refs=1
after forced shared-backend reroute: ess=0 refs=2 (request remained true)
```

C11 warning-as-error 빌드는 성공했고 기대 불변식 실패를 표시하는 exit 1이 나왔다. 기존 route-policy 테스트는 동시에 통과했다.

**예상 영향:** 동시 재생·rate 전환·알림/공유 backend 재구성에서 원하지 않는 bypass 전환 또는 새 direct stream 거부가 가능하다. hi-res guard가 false를 검출해 거부하더라도 기존 route를 올바르게 복구하지는 않는다.

**구체적 수정 방향:** 실제 endpoint enable 직전에 일관된 route/backend state를 정하는 소유자 하나를 둔다. 최종 close와 내부 reroute를 구분하고 apply/reset이 같은 경로를 보도록 한다. 순간적인 refs=0을 전체 selection 취소로 해석하지 않는다. CAF lifecycle에 맞는 최소 source commit이 여러 text replacement보다 낫다.

**객관적 완료 기준:** 실제 source 기반 테스트로 중첩 stream, 48↔96↔192, force_routing, speaker/notification, 마지막 close, 실패 복구를 확인한다. refcount와 apply/reset 일치, Android HAL compile을 통과해야 한다. hotplug/suspend 안정성은 별도 실기 항목이다.

#### R1-A03 — P1: impedance 측정에서 Normal/Advanced/AUX 제어로 이어지는 구현이 없다

**위치:** `docs/AUDIO_ARCHITECTURE.md:7,14,20`; `audio/anna/DacControl.h:20–28`, `DacControl.cpp:29–40`; [`amplifier_adapter.inc:16–26`][P-ADAPTER]; [`audit.py:132–156`][P-AUDIT]; ES9218 `:289,624–708,798–817,1811–1836`; WCD9335 `:2411–2433`.

**확인 근거와 재현:** `g_headset_type`은 자동 측정 결과가 아니다. 초기 0에서 sysfs 또는 `Es9018 HEADSET TYPE` mixer setter로 바뀌고 amp/THD 선택이 이에 의존한다. WCD MBHC의 impedance 측정은 별도다. 새 DAC service는 on/off 중심이고 adapter는 hifi path 하나만 고른다. 책임 문서에 ‘kernel owns impedance’라고 적는 것만으로 측정→mode policy가 생기지 않는다.

실제 20a normal/advanced/AUX route와 default에 HEADSET TYPE control이 존재한다는 반증도 확인했다. 따라서 **normal route가 반드시 type0으로 실패한다고 지적하지 않는다.** 올바른 stock route 이식으로 normal 설정은 가능하지만 자동 분류와 안전한 전이는 아직 연결되지 않았다.

**예상 영향:** 핵심 요구인 impedance/amp 제어가 on/off preference 수준에 머문다. 임의 threshold나 강제 high-gain으로 메우면 의도하지 않은 출력과 전원 전이가 생길 수 있다.

**구체적 수정 방향:** 신뢰 가능한 jack/MBHC measurement 입력을 정하고 Q8 route·HEADSET TYPE·mute/gain/power 순서를 한 상태 전이에 연결한다. 처음에는 증거가 있는 normal 저출력 경로를 완성하고 지원 범위를 명시한다. advanced/AUX는 실제 Q8 증거와 부하 조건을 확보한 뒤 구현한다. HAL과 별도로 raw sysfs를 쓰는 daemon을 추가해 두 소유자를 만들지 않는다.

**객관적 완료 기준:** jack state/measurement/mode/mixer type/mute·gain/failure fallback이 한 표와 실제 소스에 대응해야 한다. stock 경로·순서와 대조한 뒤 승인된 실기에서 각 부하의 mode, hotplug, mute/gain, resume를 검증한다. control 또는 UI property 존재만으로 완료되지 않는다.

### 7.3 Vendor / Android product

#### R1-V01 — P1: 20a/20j 출처와 현대 config 조합을 명시하지 못한 승인 schema

**위치:** [`SOURCE_LOCK:19`][S01]; [`audit.py:117–130`][P-AUDIT]; [`port.py:249–258`][P-PORT]; [`BoardConfig.mk:18–32`][P-BOARD]; `device/lge/anna/audio/board.mk:12–14,27–42`, `audio/product.mk:34–41`, `audio/anna/review.example.json`.

**확인 근거와 재현:** SOURCE_LOCK은 20a를 static primary, 20j를 live baseline으로 분리한다. 하지만 `make_header()`는 `(LGM-X800L, X800L20j)`만 받아들이고 7개 config hash와 mute/gain·backend·동시성 검토 booleans를 모두 요구한다. 실제 20a vendor/etc에는 요구 파일 중 `audio_effects.xml`, `audio_tuning_mixer.txt`, `listen_platform_info.xml`이 없으며 마지막 것은 system/etc에 있다. 20a를 firmware 값으로 기록한 review는 거절된다. 20j를 대상 baseline으로 유지하며 20a 파일을 사용하는 것은 코드상 가능하지만, 교차 버전 적용과 파일별 provenance를 구조적으로 표현·검증하는 계약은 없다. evidence는 자유 문자열이고 hash가 20j 원본인지를 확인하지 않는다. example의 false를 임의 true로 바꾸거나 가짜 XML로 통과시키지는 않았다.

**예상 영향:** target firmware와 파일의 원본 firmware가 같은 field 주변에 섞여 출처를 불명확하게 표기할 위험이 있다. 순정에서 없는 파일은 실제 upstream 대체물과 그 이유를 별도로 구성해야 한다. 또한 compile로 확인해야 할 결함을 찾기 전부터 mute/gain/backend/concurrency 검토 완료를 요구한다. 이 boolean들이 실제 runtime-test PASS를 확인하는 것은 아니다.

**구체적 수정 방향:** 파일별로 stock20a raw hash, 20j corroborating observation, pinned upstream+source diff를 구분한다. 필요한 파일만 실제 위치/버전에서 생성·채택하고 optional 파일은 존재가 아니라 실제 필요성으로 판단한다. compile readiness와 install authorization을 분리한다. 최종 config/source를 ordinary git commit으로 pin한다.

**객관적 완료 기준:** firmware 출처를 거짓 표기하지 않은 config 집합으로 실제 Android module/product compile이 가능해야 한다. 누락 파일·floating patch·uncommitted transform이 없는 clean checkout에서 재현된다. 미승인 하드웨어 build는 install/publish 대상에서 제외하되 compile은 허용한다.

#### R1-V02 — P1: source HAL과 실제 Android 15 vendor 제품이 아직 연결되지 않았다

**위치:** `device/lge/anna/proprietary-files.txt:1–9`; [`device.mk:11–20`][P-DEVICE]; [`BoardConfig.mk:18–32,42–48`][P-BOARD]; `device/lge/anna/audio/product.mk:6–28,51–58`; [`device-anna-reference.xml`][P-MANIFEST]; `tools/anna_vendor_audit.py:94–109,135–151,159–179`; S4 `audio-diff.json`.

**확인 근거와 재현:** proprietary seed는 stock primary HAL 두 ABI와 config 4개이며 최종 package가 아니라고 명시한다. ACDB 7개 확보와 ELF inventory는 실제지만 transitive/dlopen 의존성, DSP/ACDB loader·firmware, init, fstab/rootdir, namespace, VINTF/SELinux를 묶은 제품은 없다. `product-verified.mk`가 common 재사용과 package 구성을 대신할 예정이나 그 파일도 없다.

public local manifest는 common/V20/kernel/hardware_lge 4개 upstream project 참조뿐이다. 이 mono-repo의 anna 디렉터리를 Android checkout에 배치하는 최종 project mapping, HAL patch 적용 후의 downstream SHA, 전체 resolved manifest가 없다. 로컬 F source도 upstream HEAD 위에 patch가 적용된 dirty worktree 상태이며 이것을 최종 clean revision이라고 할 수 없다.

20a stock HAL의 두 ABI에는 `libtinycompress_vendor.so`, `libmwsound.so` 등이 필요하다. 10h와 라이브러리 조합도 다르다. SONAME 존재와 DT_NEEDED만으로 symbol compatibility, Android 15 namespace 접근, 동적 로딩까지 입증할 수 없다. [S10][S10]

**예상 영향:** 새 HAL compile 후에도 service 등록·loader·DSP calibration 단계에서 실패할 수 있다. stock HAL과 source HAL을 같은 destination에 복사하는 fallback은 package 충돌과 ABI 문제를 더한다. 승인된 hash manifest 하나만 추가해도 완성되는 제품이 아니다.

**구체적 수정 방향:** actual pinned common의 source module/service/rootdir/policy를 작은 ANNA product로 구성한다. Q8 routes와 ACDB를 사용하고 V20 calibration/전원/thermal/radio를 통째로 가져오지 않는다. 독점 파일은 실제 필요한 항목에 한해 ABI·원본·목적지·hash를 가진 curated private manifest로 만든다. source HAL은 소스에서 빌드하고 stock HAL은 분석 근거로 남긴다. kernel/device/HAL 변경은 보통의 downstream commit 또는 검토 가능한 patch series로 관리하고, 최종 build manifest가 그 상태를 재현하게 한다.

공통 `BoardConfigCommon.mk:161`에는 `SELINUX_IGNORE_NEVERALLOWS := true`가 있다. 이를 그대로 상속하면 anna의 명시적 금지와 충돌한다. common 재사용은 이 bypass까지 받아들이는 뜻이 아니다. 실제 필요한 policy를 수정하고 compiled policy/VINTF 결과를 검증한다. legacy HIDL 6.0 경로를 근거 없이 새 AIDL 구현으로 교체할 필요도 없다. [U-COMMON-BOARD][U-COMMON-BOARD] [U-HIDL][U-HIDL]

**객관적 완료 기준:** fresh source sync에서 anna product가 인식되고, 실제 Android audio modules와 vendor output에 missing/duplicate module·destination이 없어야 한다. 필요한 ELF symbol와 namespace import를 확인하고 VINTF/SELinux compile을 통과해야 한다. 장치의 service registration, calibration load, 실제 재생은 그 후 별도 검증이다.

실제 20a/V20 config 대조는 교체가 단순 복사가 아님을 보여 준다. stock inventory는 575 paths/483 controls이며, 비교 결과 stock-only paths 32, port-only 5, shared changed 88, stock-only controls 33, ESS backend 차이 7이다. 이 수치는 정규화 inventory의 차이이며 모든 값이 잘못되었다는 뜻은 아니다. 필요한 Q8 동작과 현대 policy를 의도적으로 연결해야 한다.

### 7.4 Build / CI / 개발 효율

#### R1-I01 — P1: 설치용 승인 계약이 offline source sync와 compile까지 차단한다

**위치:** [`tools/build/gate.py:18–38,40–79`][P-BGATE]; [`sync.sh:5`][P-SYNC]; [`build.sh:13–17,26–30`][P-BUILD]; [`component-build.yml:37–61`][P-COMPONENT]; `full-rom-build.yml:13–27`; BoardConfig의 `*-verified.mk` include; `port.py:249–261`.

**확인 근거와 재현:** `sync.sh`는 repo init 전에 `APPROVED` profile, approval_ref, resolved.xml hash와 lunch/kernel/ROM/audio/vendor 전체 field를 요구한다. `build.sh`의 kernel/device/audio/rom 모두 같은 gate를 거친다. 실제 component preflight job은 이 파일 부재로 exit 2, build는 skipped다. profile이 생겨도 actual build는 workflow_dispatch + main + managed runner flag/environment 조건이므로 feature PR 자체의 source compile을 이 경로로 검증할 수 없다.

`check_workspace()`는 manifest의 upstream HEAD 및 clean 상태와 정확히 같아야 한다. 반면 audio transformer와 kernel patch 적용은 그 upstream 위에 dirty 변경을 만들고 최종 downstream commit은 아직 lock에 없다. clean 요구 자체는 유용하지만 현재 사용 경로와 연결되지 않는다. `device` target은 `m nothing`이며 script도 올바르게 graph 검사라고만 표시한다.

**예상 영향:** compiler가 가장 빨리 찾아야 할 symbol/include/API/Soong 오류를 발견하기 전에 여러 담당자의 검토 완료를 요구한다. source compile·동기화·설치 승인이 하나의 ‘승인 여부’로 결합되어 재현 가능한 개발 작업조차 시작할 수 없다. 승인 파일을 임의로 채우는 것은 해결책이 아니다.

**구체적 수정 방향:** 두 사용 목적을 나눈다.

| 계약 | 필요한 입력 | 허용할 산출물 | 별도 조건 |
|---|---|---|---|
| **개발용 offline compile** | 실제 source/patch/config/toolchain revision, 필요한 private 입력의 출처·hash, 실제 target | module, kernel, build graph, 비배포 이미지, compiler log | install/flash/publish 자동화 없음. 미확정 hardware 항목 명시 |
| **기기 시험/배포 후보** | 위 입력 + 선택 board/partition/power/thermal/boot/recovery 검토, package contents | 정확히 식별된 시험 이미지 | 해당 위험 작업에 대한 별도 사용자 승인 및 중단/복구 계획 |

개발 lane도 재현성을 포기할 이유는 없다. 최종 source commit을 pin하고, 초기 실험 patch라면 base SHA와 ordered patch hash를 출력에 포함한다. 공식 결과 제출은 downstream commit/clean tree로 정리한다. private vendor가 필요한 빌드는 trusted 환경에서 수행하되 선택한 feature commit을 compile할 수 있어야 한다. release main 제한을 개발 compile에 복제하지 않는다.

**객관적 완료 기준:** fresh checkout에서 승인 booleans를 위조하지 않고 `repo sync→lunch/build graph→실제 audio modules→kernel→ROM` 순서로 진행할 수 있어야 한다. 실패가 정상 compiler/product 오류를 가리키고, 입력·toolchain·artifact hash가 남는다. 동일 source를 기기용으로 사용하려 하면 별도 설치 조건 미충족 시 차단되어야 한다.

#### R1-I02 — P2: green CI의 검증 범위와 ANNA build 입력이 일관되지 않다

**위치:** `.github/workflows/audio-check.yml:23–48`, `.github/workflows/kernel-offline.yml`; [`build_kernel.sh:42,80–96`][P-KBUILD]; `kernel/anna/candidates/README.md:12–26`; `tools/build/kernel-standalone.sh:2–18`; [F-FINAL:14,39][P-F].

**확인 근거와 재현:** audio CI는 Python/작은 C policy/anchor 검사이며 adapter/service/Android policy를 실제 컴파일하지 않는다. 동일 checkout에서 R1-A01/A02가 재현된다. kernel static CI도 patch apply와 DT fixture를 확인하며 PR의 actual compile은 skipped다.

또한 후보 README는 selection + audio + hardware 세 fragment를 병합하지만 `build_kernel.sh:42`는 selection + hardware만 쓴다. 현재 hardware fragment와 base에는 ES9018이 없어 동일한 이름의 ANNA candidate를 wrapper로 만들면 DAC를 누락하고 audio gate도 생략할 수 있다. 모든 diagnostic build에 DAC가 필요한 것은 아니지만 profile 명칭과 실제 구성의 차이는 명시되어야 한다. E의 standalone helper는 fragment를 병합하지 않고 기본 GCC 경로를 사용하며, F의 성공 reference는 Clang 12.0.5와 실제 GCC64/GCC32 directory layout을 명시적으로 사용했다. 이들은 같은 build recipe가 아니다.

**예상 영향:** 서로 다른 config/toolchain의 성공을 같은 ANNA build로 전달하거나 host-only green을 HAL 준비 완료로 읽기 쉽다. 여러 wrapper를 관리해도 실제 compiler가 검사하는 경로는 늘지 않는다.

**구체적 수정 방향:** diagnostic과 DAP profile을 명시하고 CLI/CI/Android가 하나의 config/toolchain recipe를 쓰게 한다. DAP profile은 ES9018/SEC MI2S 및 필수 node를 assert한다. 작은 기존 검사는 유지하되 실제 integration source의 Android module compile과 R1-A01/A02/K04 반례 회귀를 우선한다. branch build를 검증할 수 있는 trusted lane을 추가한다.

**객관적 완료 기준:** 같은 profile이 어디서 호출되든 같은 resolved config와 source identity를 출력한다. 실제 `audio.primary.msm8996`, `audio_amplifier.lge`, DAC service 및 연결 policy/manifest가 compile되고 log/artifact가 남는다. 검사 성공 표시는 target과 commit을 함께 적고 하드웨어는 계속 `NOT_EXERCISED`로 둔다.

#### R1-I03 — P2: WSL 가상 free space를 실제 Android build 공간으로 사용할 수 없다

**위치:** [F-FINAL:39,81][P-F]; 실제 Windows volume 상태 및 Ubuntu-24.04 filesystem/resource 관측.

**확인 근거와 재현:** Windows `Get-PSDrive`, 물리 memory/CPU 정보, WSL `df`/`free`, WSL 등록 정보를 읽기 전용으로 확인했다. Ubuntu VHD backing은 C:다. 감사 시점에 WSL ext4는 약 1007 GiB 중 916 GiB free로 보이지만 C:의 물리 free는 약 **149.56 GiB**다. D:는 약 **595.77 GiB** free였다. WSL은 16 logical CPU, 31 GiB RAM, 8 GiB swap이고 Windows 물리 RAM은 약 63.64 GiB다. F 당시 C: 약 112 GiB와 현재 수치가 다른 것은 시점 차이이며 보고서 오류로 보지 않는다.

**예상 영향:** kernel-only build가 성공해도 현재 C: backing의 용량으로 full Android checkout/build가 준비됐다고 볼 수 없다. 가상 ext4 수치에 따라 sync를 시작하면 backing volume이 먼저 찰 수 있다. AOSP 현재 안내의 약 400 GB free / 64 GB RAM은 규모 판단의 공식 기준이며, LOS15의 모든 작업이 정확히 그 수치에서만 가능하다는 절대 한계로 사용하지 않는다. [S09][S09]

**구체적 수정 방향:** 실제 용량이 확보된 Linux build filesystem을 먼저 정하고 VHD가 확장될 physical capacity를 기준으로 계획한다. D:의 free 수치만으로 SSD 여부·I/O 성능·올바른 Linux filesystem 배치까지 승인하지 않는다. WSL memory 제한과 parallel jobs를 실제 host 여유에 맞춰 정한다. 이 감사에서는 WSL 이동·확장·메모리 설정 변경이나 full sync를 수행하지 않았다.

**객관적 완료 기준:** 선택 volume의 physical free, Linux filesystem, WSL limit, source/out/cache 예산을 기록하고 full sync 이후에도 build 공간이 남아야 한다. 첫 clean build의 peak RAM/disk를 계측한 뒤 조정한다. kernel artifact 크기만으로 full build 가능 판정을 내리지 않는다.

### 7.5 증거 문서

#### R1-D01 — P2: 현재 기준 문서 일부가 S4 이전의 미확보 상태를 유지한다

**위치:** [BOOT_CHAIN:31][P-BOOT]; [FIRMWARE_MATRIX:2,5,15,25][P-FWMATRIX]; 이에 반하는 [S4-HANDOFF:3–11,18–24][P-S4], `FIRMWARE_VERSION_DIFF:6–10`, `STOCK_FIRMWARE_OREO`, 실제 inventory와 KDZ.

**확인 근거와 재현:** 동일 커밋에서 BOOT_CHAIN은 S4 pending, FIRMWARE_MATRIX는 KDZ bytes absent/추출기 not built or run/original files unavailable이라고 적는다. 반면 S3/S4 결과와 실제 로컬 원본이 이미 존재한다. 과거 날짜가 있는 관측 문서를 보존하는 것은 좋지만 현재 기준으로 참조되는 파일에 superseded 상태와 최신 index 연결이 부족하다.

**예상 영향:** 이미 확보한 자료를 재요청하거나 같은 조사를 반복한다. static10h/20a와 runtime20j의 신뢰 경계도 흐려진다. S4의 51개 중 48개 image 차이는 버전 문자열이나 partition 크기만으로 byte identity를 추정할 수 없음을 보여 준다.

**구체적 수정 방향:** current firmware evidence index 한 곳에서 모델·버전·확보 여부·hash·분석 범위·live 대응을 관리하고 구 보고서는 날짜가 고정된 archive로 연결한다. 20a는 실제 static reference, 20j는 관측된 runtime baseline이며 정확한 boot-chain bytes는 미검증이라는 구분을 유지한다. 문서 정리를 컴파일 선행 승인으로 만들지는 않는다.

**객관적 완료 기준:** 현재 index에서 따라간 10h/20a/20j 상태가 모순되지 않고, pending/absent 문구는 과거 상태임을 명시하거나 최신 상태로 연결해야 한다. 새 도구가 아닌 단일 근거표로 재조사 필요 여부를 판단할 수 있어야 한다.

## 8. 가장 효율적인 수정 전략

### 8.1 유지할 구조

**LineageOS 22.2의 작동하는 MSM8996 공통 플랫폼 + 최소 ANNA board/product delta + source-built CAF audio + Q8 calibration**을 목표 구조로 삼는다. V20의 SoC 공통 구현을 재사용하되 V20의 board identity·전압·charging·ACDB를 Q8 값으로 취급하지 않는다. G5/G6 소스는 필요한 구현의 비교 자료로 사용하고 프로젝트 전체를 갈아타는 작업은 유보한다.

일반적인 Android checkout 경로에 실제 source를 놓고, kernel/anna device/HAL 변경의 최종 revision을 manifest에 pin한다. 별도 repo 분리가 항상 필수는 아니지만 어느 저장소의 어느 디렉터리가 Android의 어느 path에 배치되고 어떤 patch 상태로 빌드되는지는 하나의 재현 절차여야 한다. 현재처럼 참조 upstream pin과 적용 후 dirty tree를 서로 다른 계약으로 유지하지 않는다.

### 8.2 가장 먼저 줄일 작업

1. **새 validator·review schema 추가를 중단하고 compiler에 도달한다.** 개발용 source profile을 만들어 실제 HPLUS ANNA link와 Android audio compile을 수행할 수 있게 한다.
2. **패널 함수를 새로 쓰지 않는다.** 실제 HPLUS lineage를 선택하고 이후 드러나는 오류를 해결한다. 동시에 AOD-off PM과 charger/thermal binding을 수정하여 compile 성공과 설치 자격을 분리한다.
3. **오디오는 정상 low-gain 한 경로를 먼저 완성한다.** backend index/BE format과 CAF reroute 상태 결함을 실제 source commit으로 고친다. 그 뒤 mode/impedance·PM을 넓힌다. native44.1, DoP, filter UI는 초기 필수 성공 조건이 아니다.
4. **vendor seed를 실제 최소 package로 바꾼다.** source module은 upstream에서, 독점 항목은 Q8 evidence와 curated private list에서 가져온다. dependency closure와 generated namespace/VINTF/policy를 대상으로 검사한다.
5. **부트 실행 가능성 조사에 투자 중단 조건을 둔다.** exact binary·필수 권한·복구 조건을 설명할 수 없는 상태에서 기능을 계속 확장하지 않는다. 단, 이 조사 결과를 기다린다는 이유로 안전한 offline compile까지 막지 않는다.

### 8.3 무엇을 완료로 셀 것인가

| 다음 성과 | 필요한 제출물 | 인정하지 않는 대체물 |
|---|---|---|
| 첫 ANNA kernel link | source/config/toolchain identity, `vmlinux`와 symbol 검증, DTB/artifact hash | V20 image, ANNA DTB만, dummy 함수 |
| 첫 Android audio compile | 실제 final HAL/amplifier/service modules, compile log, 정책/manifest 결과 | C route-policy exe, anchor count |
| 첫 vendor 제품 | final output 파일·ABI·origin/hash·namespace closure | stock seed copy/hash만 |
| 첫 ROM 생성 | resolved manifest, exact build target, fresh package hash 및 내용 | build-profile APPROVED 값, `m nothing` |
| 첫 custom boot | exact X800L20j 경로, 이미지 hash, 실제 kernel identity, 복구 근거 | stock ADB/S2 playback, embedded certificate 검증 |
| DAP 기능 성립 | 실제 rate/format·mode·PM·충전·network/storage 시험 | property·DIRECT flag·단기 framework log |

## 9. 다음 개발 작업의 의존성 및 순서

아래는 **후속 개발 PR의 수락 기준 제안**이며 R1이 이 구현을 수행했다는 뜻이 아니다. 각 작업은 독립 branch/PR로 관리하고 base SHA, 변경, 실제 target 검증, 미해결 상태를 남긴다.

| 순서 / 작업 | 선행 조건 | 구체적 결과와 종료 조건 |
|---|---|---|
| W0: exact-model boot feasibility | 이미 확보한 20a 및 20j 관측; 추가 exact binary의 합법적 출처 확인 | B01/B02의 후보별 함수·권한·서명·rollback·복구 판정. 후보가 없거나 입력 확보 불가면 feature 확대 중단 결정 |
| W1: dev build path / host | 고정 source pins, 실제 storage 결정 | dev/release 계약 분리, actual anna mapping, downstream revisions, reproducible sync와 build graph. 가짜 approval/stock 파일 없이 진행 |
| W2: ANNA kernel link | current kernel+historical reference; W1과 병렬 가능 | HPLUS genuine config, 8 symbol 단일 정의, 실제 `vmlinux`와 DTB. diagnostic/DAP config 명시 |
| W3: board 안전·PM 의미 포팅 | W2의 final source/config/DT | AOD-off touch PM, charger/thermal parser 계약, 선택 tuple·GPIO·CPR/regulator·panel sequence. 현 후보 설치 차단 해소 |
| W4: Audio source 통합 | W1 + R1-A01/A02의 반례 | backend/rate/format과 CAF lifecycle 수정, 실제 Android HAL/amplifier/DAC service compile. core route owner 하나 |
| W5: private vendor + product | W1/W4, S4 Q8 데이터 | DSP/loader/calibration/firmware closure, init/fstab/namespace/SELinux/VINTF 연결; Wi-Fi/BT/storage 필수 package도 포함 |
| W6: 최초 offline ROM | W2/W4/W5, package에 사용할 검토된 DT 설정 | clean source→새 package 생성, image layout/contents/hash. 아직 `BUILD_VERIFIED`, 실기 미검증 |
| W7: 제한된 실기 시험 진입 | W0의 실행 가능한 근거 + W3/W6 + 10절 조건 | 명시적 위험 작업 승인 후 단계별 증거. 현재 R1에서는 진입 불가 |
| W8: DAP 안정화 | 실제 custom boot/display/normal audio 확인 | impedance modes, 고rate 전환, screen-off/suspend/endurance, battery/network/storage 검증 |

```mermaid
flowchart TD
    A["고정 source·stock evidence"] --> B["정확한 20j 부트 실행 경로"]
    A --> C["개발 profile·실제 저장 공간"]
    C --> D["ANNA kernel·board PM"]
    C --> E["Audio HAL·vendor product"]
    D --> F["오프라인 ROM 생성"]
    E --> F
    B --> G["승인된 실기 시험 진입"]
    F --> G
    D --> G
    G --> H["normal 출력·DAP 안정화"]
```

W0는 모든 오프라인 컴파일의 선행 조건이 아니지만 W7에는 반드시 필요하다. W2 link만 성공했다고 W3를 건너뛰지 않는다. W4의 호스트 반례 수정은 full sync 전에 할 수 있지만 Android compile 결과를 대신하지 않는다. 이 순서로 첫 유효 산출물까지의 거리를 줄이고 장기 기능 투자를 P0 결과와 연결한다.

## 10. 실기 테스트 진입 조건

### 10.1 실행 가능성 시험과 기능 시험을 구분한다

**현재 실기 진입 판정은 `BLOCKED`다.** custom boot를 실제로 검증하기 전부터 custom boot 성공을 요구하는 순환 조건은 만들지 않는다. 대신 첫 실행 경로 시험을 제안하려면 다음 근거가 먼저 구체화되어야 한다.

- 정확한 모델(X800L/K 별도), firmware/build, hardware tuple, partition map, image capacity 및 적용 대상이 특정되어 있다.
- exact loader binary와 선행 권한에 근거한 실행 방법이 설명되고, 타 기종 loader·주소·rollback 가정을 가져오지 않는다.
- 실패 범위와 stock 복원 가능 범위가 구분되어 있다. backup alias, 서비스 광고, 단순 read backup을 early-loader 복구 보장으로 쓰지 않는다.
- 보존해야 할 사용자 데이터/calibration/장치 고유 데이터와 실패 시 중단 조건, 원래 상태로 돌아가는 방법이 정해져 있다.
- 시험할 파일의 hash·source/config/toolchain·boot layout이 고정되고, 실행하려는 위험 작업에 대해 별도 사용자 승인을 받는다.

위 조건은 실제 방법이 존재한다는 선언이 아니다. R1-B01이 현재 충족되지 않은 이유를 구체적인 입력으로 표현한 것이다. 이 감사 문서와 docs-only PR은 어떠한 실기 작업의 승인도 아니다.

### 10.2 커널·오디오 기능 시험으로 확대할 조건

첫 custom execution의 증거가 생긴 뒤에도 다음이 필요하다.

| 시험 단계 | 진입 근거 | 관측할 결과 / 중단 조건 |
|---|---|---|
| 기본 kernel/display/touch | genuine ANNA link, 선택 DTB, 전원/reset 및 thermal 계약 | kernel identity·console/log, main panel/touch, 초기 온도·충전 상태. 비정상 전원·온도·반복 reset 시 중단 |
| normal 유선 출력 | A01/A02 수정, Q8 calibration load, codec 판정·mute/gain 순서 | 실제 mixer/BE/clock, low-gain 출력, 삽입/제거·mute. 예상하지 않은 큰 출력/팝·상태 불일치 시 중단 |
| rate/동시성/mode | FE/BE format 계약, 검증 가능한 impedance 입력 | 48/96/192 전환, 여러 stream, Normal/Advanced/AUX, fail fallback. DIRECT 표시만으로 통과하지 않음 |
| suspend/screen-off | K02 해결, IRQ/wakeup·charging 정책 확인 | 화면 꺼짐 재생, resume 후 터치/route, wakelock/IRQ·battery·온도 추적 |
| DAP 사용 안정성 | network/storage/USB 제품 연결 | Wi-Fi/BT, microSD/USB/OTG, 충전 중 재생, 반복 hotplug와 장시간 사용 |

시험 기간·부하·ambient·재생 파일·출력 mode·source/image hash를 기록하고 test마다 `VERIFIED_ON_DEVICE`를 따로 부여한다. Q8 stock의 짧은 정상 재생 관측은 port의 장시간 안정성 시험을 대체하지 않는다. 카메라/VoLTE/NFC/GPS/DMB/지문과 세컨드 스크린 전용 기능은 이 단계의 성공 조건에서 제외할 수 있다.

### 10.3 감사 증거 목록과 읽은 문서

요청된 다음 문서는 모두 고정 target에서 직접 읽었다. 서로 다른 파일의 주장을 하나의 현재 상태로 합치지 않고 실제 코드·CI·로컬 증거와 대조했다.

| 문서 묶음 | 읽은 파일 |
|---|---|
| 통합 보고 | `reports/integration/F-FINAL.md`, `reports/integration/M1-wrapup.md` |
| 공통 기준 | `docs/PROJECT_SCOPE.md`, `docs/SOURCE_LOCK.md`, `docs/INTERFACE_CONTRACT.md`, `docs/HARDWARE_MATRIX.md`, `docs/TEST_MATRIX.md`, `docs/KNOWN_ISSUES.md` |
| 부트/복구 | `docs/BOOT_CHAIN.md`, `docs/RECOVERY_PLAN.md`, `docs/UNLOCK_FEASIBILITY.md`, `docs/FIRMWARE_MATRIX.md` |
| 커널/기기 | `docs/KERNEL_PORTING.md`, `docs/DEVICE_TREE.md`, `kernel/anna`의 source/config/candidate 자료 |
| 오디오/vendor | `docs/VENDOR_COMPATIBILITY.md`, `docs/AUDIO_ARCHITECTURE.md`, `docs/DAC_VALIDATION.md`, stock audio baseline/runtime 문서 |
| 펌웨어 | `docs/STOCK_FIRMWARE.md`, `docs/STOCK_FIRMWARE_OREO.md`, `docs/FIRMWARE_VERSION_DIFF.md`, `reports/firmware/S4-HANDOFF.md`, 10h/20a inventory와 비교 JSON |

PR #9의 145개 변경 파일을 diff/역할 관점에서 분류하고 주요 실행 소스와 생성·검증 코드를 추적했다. 대량 firmware JSON은 구조·hash·주요 비교 결과를 대조했으며, 모든 추출 바이트를 새로 역분석했다는 뜻은 아니다. historical DTS patch의 각 기능 영역과 실제 upstream 소비자를 대조했다. 접근 불가 XDA/GSMHosting 원문, exact20j boot-chain bytes, full Android build는 미검증 범위로 남긴다.

### 10.4 독립 재해시한 주요 로컬 증거

아래는 기존 보고서의 hash를 복사만 한 목록이 아니라 감사 세션에서 실제 파일을 읽어 계산·대조한 항목이다. 원본은 공개하지 않는다. F 경로는 보관된 `~/q8-f-bringup/results/` 아래 상대 경로다.

| 파일 / 대상 | SHA-256 또는 검증 결과 |
|---|---|
| X800L10h KDZ, 2,959,232,147 bytes | `d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1` |
| X800L20a KDZ, 2,676,428,393 bytes | `ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d` |
| S1 baseline ZIP | `ef5360468cc6b6d85fddea054fb444eafac0216cab5e41460029b0bb8641d761`; CRC/151 records 일치 |
| V20 `reference-clang-v2/kbuild/arch/arm64/boot/Image.gz-dtb`, 19,549,572 bytes | `aad2e0f548fff71b3c2113295e94facf7818e49dd254fdc50116919b5d15f180` |
| V20 `reference-clang-v2/kbuild/vmlinux`, 239,986,976 bytes | `7e947810412bdea25a99d7564e4d3071ac62a8199eceaa78801a71855e524327` |
| V20 resolved config | `470590a402a8917cf28cb17bd02d94417815a1e089eb4b7648b49cdd726fcae1` |
| V20 artifact manifest | `f80448cb3934fad7bcf2e7487dff409229de119fa30261bd9d81e2325c298c8a`; 안의 24/24 파일 일치 |
| V20 build log | `5993edcbd5232a92928fb2aed872b1f38fe12edf974b69fbc19ccaf607a2f4a0` |
| ANNA `first-vmlinux-failure.log` | `325f351618bdd8003c5e945b067e7ba63f9b3e32d4468764813a2c3331c38693` |
| ANNA `rebuild.log` | `380c3d74b401204ee967f2c228478cc09c68c8f7bfb4a3d2f4d091d0f5f22526`; 실제 최종 link 실패 |
| ANNA `resolved-v2.config` | `7795824beb3d76c180dd56df5bb2fae8c7b525c80ef82cbe34e4d6d19759c8f8` |
| ANNA `dtbs-v2-sha256` | `66d1d37f55bbbaf8a11fd3d3a6a3e20c1ec60e3c0024c87c18efe0408fa92453`; 안의 8/8 DTB 일치 |
| Vendor seed audit JSON | `ccdde3a1411a9c6dfeb5f55d3168ca9b6d5e376e9328a6cb15eee6eb9534c011` |
| Calibration audit JSON | `3064fca589e1d445bf88e49eb6190107a13ad36efdf00dd1ed023a097d5abace`; Q8 ACDB 7개 실제 hash 일치 |
| F route-policy host executable | `24d5c5c0622c61bd4112d66cf276d3813586c348c9ae51c0303e0cdb56e4b4fb` |
| S4 `REPORT_SHA256SUMS` | 포함된 공개 report 8/8 일치 |

S2 보관 ZIP은 아래와 같다. 각각 CRC와 내부 23개 record hash를 확인했다. 이들은 순정 관측의 증거이며 포팅 Audio HAL 결과가 아니다.

| S2 시나리오 | ZIP SHA-256 |
|---|---|
| disconnected | `a53296c3003cbd17302aa1ec0d781913914d9fe561008a665d9cddc8d1f7cf28` |
| DAC off | `c9fe5e6cb126feb803e40b042459f7dae7f4f99168bdc59b0f10c09be40f34df` |
| 44.1 off | `06b08217f7413b8b394f418a8adfd7c262a0801681cb34713815c7e240e37647` |
| DAC on | `4d42f45deb5af546c7ea22d0549ab800f4e2e25a53830ab14e0a5d5f71963dcb` |
| 44.1 on | `8f1540ff72b70840b6f3ab3db951ec362e06513d4984e679dba6d8a98a77c24a` |
| 96 kHz | `8277d82bec008093b575d217d83c384b9140f828552853985f6786192c32836a` |
| 192 kHz | `55bf3dc1672609bd943a1b2dae78516a86699ce58a9ee07ff120df122ef62084` |
| screen off | `7144c63205977c792c3805bbac064dcee51facaa9e276a291d621ea4253e3de1` |

### 10.5 재조회한 source pins와 대응 범위

아래 12개는 기록된 branch HEAD와 감사 때의 `ls-remote`가 일치했다. 이는 source freshness 확인이며 모든 저장소의 전체 라이선스/코드 또는 Android 전 의존성 audit 완료라는 뜻은 아니다. 실제 주요 호출 경로는 kernel, historical ANNA, common/V20, CAF audio, hardware/lge checkout에서 읽었다.

| ID / branch | SHA |
|---|---|
| Lineage manifest / lineage-22.2 | `05181905a9103bc867995b7fe95cac624ce7ec11` |
| v20-common / lineage-22.2 | `587a3fe64b091fea2040a9611563c997daf8726f` |
| msm8996-common / lineage-22.2 | `45e3845fa4a663ee2ad9548fc590876a864ed3df` |
| kernel / lineage-22.2 | `d06f8fdaba1f951e917c71965605dd3fd4dc8734` |
| qcom audio / lineage-22.2-caf-msm8996 | `560c079979144611f90e32f5a7485e631ef022c9` |
| hardware/lge / lineage-22.2 | `9f89fe0e8b193ae8b8fce99e56bb3f53ab012696` |
| sony timekeep / lineage-22.2 | `5344c87a1e21dc09a70dd9ac5ce6f020003c0f43` |
| qcom display / lineage-22.2-caf-msm8996 | `92dc6b713dc4b4d37959b6af1078b98dd73ba740` |
| qcom media / lineage-22.2-caf-msm8996 | `cff2d89174901b16d404df2461e76cc8c9b24d8c` |
| GCC64 / lineage-19.1 | `5e030eafe024784a73cdf47e6936ac0dbfc763dc` |
| GCC32 / lineage-19.1 | `111258a10e017f067b27e6cfcea7619d753f3309` |
| kernel Clang / lineage-20.0 | `54220fd601050b350b2af7adc913089ebf0e7aed` |

historical ANNA: `shminer/android_kernel_lge_g5@88d0b6e4ed4b2540849da90c51eb776449bd2476`. 별도 DevG6 비교 ref: `79d18034b87a8c73e6ae27a3e8a6b1014c9ca6bf`. 현재 공식 wiki metadata는 `LineageOS/lineage_wiki@0c585d86a9f212d0c0c7edd44e514dbd7a9baa9c`의 V20/G6 정의를 확인했다. [G6 H870D unlock guide field][W-G6D], [H873 field][W-G6S]가 4절의 ENG BL 비교 근거다. XDA guide 세부는 여전히 미검증이다.

### 10.6 읽기 전용·호스트 재현 지침

아래 명령은 별도 audit checkout과 output directory에서만 사용하며 기기 명령이 없다. Android module build를 대신하지 않는다. 경로 변수는 재현자의 audit checkout으로 지정한다.

```sh
# 대상/ancestor/tree 관계. 기존 구현을 수정하지 않는다.
git -C "$R1_PROJECT" rev-parse HEAD
git -C "$R1_PROJECT" merge-base --is-ancestor 5630d137f0840e175a5a0065be1259c64c4ffa01 d230a48c569d28e6715d0af0188471b55a0ba300
git -C "$R1_PROJECT" merge-base --is-ancestor d616da3c13a13869284ed7a3af180e4ad5aa28ac d230a48c569d28e6715d0af0188471b55a0ba300
git -C "$R1_PROJECT" rev-parse 'd230a48c569d28e6715d0af0188471b55a0ba300^{tree}'
git -C "$R1_PROJECT" rev-parse 'ef88cd0aed5e5fef49dd905b4765333c11ffbb6e^{tree}'

# 현재 host 검사와 no-write source anchor 검사.
cd "$R1_PROJECT"
python3 -m unittest discover -s tests/audio -v
cc -std=c11 -Wall -Wextra -Werror -pedantic -I audio/anna tests/audio/route_policy_test.c -o "$R1_TMP/route-policy"
"$R1_TMP/route-policy"
python3 tools/audio/port.py --lge "$R1_LGE" --qcom "$R1_QCOM_AUDIO"

# 실제 일반 gate는 현재 target에서 exit 2. 승인값을 위조하지 않는다.
python3 tools/build/gate.py

# HPLUS Kconfig 선택의 독립 probe. full ANNA build가 아니다.
make -C "$R1_KERNEL" O="$R1_NEW_OUT" ARCH=arm64 vendor/lge/lge_msm8996_defconfig
"$R1_KERNEL/scripts/config" --file "$R1_NEW_OUT/.config" --enable LGE_DISPLAY_HPLUS_COMMON --disable LGE_DISPLAY_AOD_SUPPORTED
make -C "$R1_KERNEL" O="$R1_NEW_OUT" ARCH=arm64 olddefconfig
```

DT gate의 짧은 반례는 고정 project root에서 다음과 같이 재현할 수 있다. 두 번째 검사는 fresh fixture이므로 앞 변경의 영향을 받지 않는다.

```python
import copy
import importlib.util
import sys
sys.path.insert(0, "tools/kernel")
spec = importlib.util.spec_from_file_location("fixture", "tests/test_anna_audio_dtb.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
a = fixture.tree()
b = copy.deepcopy(a)
a["/soc/pins-active"]["pins"] = fixture.s("gpio91")
a["/soc/pins-active"]["function"] = fixture.s("mi2s")
b["/soc/pins-active"]["pins"] = fixture.s("gpio17")
b["/soc/pins-active"]["function"] = fixture.s("gpio")
print("physical_pin_function_change:", fixture.compare_stock(fixture.inspect(a), fixture.inspect(b)))
a = fixture.tree()
b = copy.deepcopy(a)
a["/"]["qcom,msm-id"] = fixture.u(246, 196609)
b["/"]["qcom,msm-id"] = fixture.u(305, 65536)
print("msm_id_change_only:", fixture.compare_stock(fixture.inspect(a), fixture.inspect(b)))
```

예상/실제 출력은 두 경우 모두 `[]`다. 이는 checker coverage 반례이며 DTB 전체 또는 하드웨어 전기 특성의 재현이 아니다.

오디오 A01은 pinned `platform_get_backend_index()` 원문에 host enum/table/log stub을 붙여 두 정확한 문자열을 호출하면 재현된다. A02는 원본 adapter를 include하고 7.2의 4단계 CAF 순서를 적용하면 재현된다. 감사용 harness는 scratch에 있으며 source 구현에는 넣지 않았다. 이를 후속 회귀 테스트로 옮길 때 복사한 upstream 코드의 copyright/라이선스를 보존하고 Android 실제 호출 순서와의 대응을 유지해야 한다.

### 10.7 출처 및 고정 코드 링크

외부 웹 자료는 2026-12-05 확인 기준이다. code 링크는 아래 SHA로 고정한다. 동적 웹 페이지의 현재 상태는 장래 바뀔 수 있다. upstream 별도 저장소의 같은 숫자 line을 프로젝트 코드 위치로 혼동하지 않는다.

- [SOURCE_LOCK][S01], [upstream candidates][S02]: pin 목록과 원래 기록된 지원·라이선스 범위.
- [TeamWin LG 지원 목록][S03], [공식 G6 H870D 정보][S04], [공식 V20 US996D 정보][S11]: 각 모델의 실제 공식 지원 범위. Q8 성공 증거가 아님.
- [CVE 연구자 원문][S05], [원 PoC README][S06]: 시험된 기종·부트 단계·필수 입력의 한계.
- [Octoplus/Octopus 2.8.4 공식 유통 발표][S07], [lglaf upstream][S08]: 제품이 주장하는 기능과 공개 도구 지원 범위. Q8 custom boot 검증 자료가 아님.
- [AOSP build 요구 사항][S09], [AOSP linker namespace][S10], [AOSP VINTF manifest][S12]: 인프라 규모 및 dependency/manifest 해석 기준.

[S01]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/SOURCE_LOCK.md
[S02]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/manifests/upstream-candidates.json
[S03]: https://twrp.me/Devices/LG/
[S04]: https://lineageos.github.io/lineage_wiki/devices/h870d/
[S05]: https://douevenknow.us/post/619763074822520832/an-el1el3-coldboot-vulnerability
[S06]: https://github.com/shinyquagsire23/CVE-2020-12753-PoC
[S07]: https://gsmserver.com/en/updates/octoplus-octopus-box-lg-software-v-2-8-4-is-out/
[S08]: https://github.com/Lekensteyn/lglaf
[S09]: https://source.android.com/docs/setup/start/requirements
[S10]: https://source.android.com/docs/core/architecture/vndk/linker-namespace
[S11]: https://lineageos.github.io/lineage_wiki/devices/us996d/
[S12]: https://source.android.com/docs/core/architecture/vintf/objects
[P-F]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/reports/integration/F-FINAL.md
[P-BOOT]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/BOOT_CHAIN.md
[P-UNLOCK]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/UNLOCK_FEASIBILITY.md
[P-RECOVERY]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/RECOVERY_PLAN.md
[P-HIST]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/kernel/anna/historical-board-candidates.json
[P-HWCFG]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/kernel/anna/candidates/hardware-candidate.config#L4-L11
[P-DTSPATCH]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/kernel/anna/candidates/0003-x800l-historical-dts-candidate.patch
[P-DTGATE]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/kernel/dtb_audio_gate.py#L110-L138
[P-KBUILD]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/kernel/build_kernel.sh
[P-AUDIT]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/audio/audit.py#L117-L156
[P-ADAPTER]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/audio/anna/amplifier_adapter.inc
[P-PORT]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/audio/port.py
[P-BOARD]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/device/lge/anna/BoardConfig.mk
[P-DEVICE]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/device/lge/anna/device.mk
[P-MANIFEST]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/manifests/device-anna-reference.xml
[P-BGATE]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/build/gate.py
[P-SYNC]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/build/sync.sh
[P-BUILD]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/tools/build/build.sh
[P-COMPONENT]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/.github/workflows/component-build.yml
[P-FWMATRIX]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/FIRMWARE_MATRIX.md
[P-S4]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/reports/firmware/S4-HANDOFF.md
[H-ANNA]: https://github.com/shminer/android_kernel_lge_g5/blob/88d0b6e4ed4b2540849da90c51eb776449bd2476/arch/arm64/configs/anna_common#L458-L466
[U-HPLUS-PWR]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/drivers/video/fbdev/msm/lge/hplus/lge_mdss_dsi_hplus.c
[U-HPLUS-PANEL]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/drivers/video/fbdev/msm/lge/hplus/lge_mdss_dsi_panel_hplus.c
[U-TOUCH]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/drivers/input/touchscreen/lge/lgsic/touch_sw49407.c
[U-CHG-EXT]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/drivers/power/supply/qcom/qpnp-smbcharger_extension.c
[U-CHG]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/drivers/power/supply/qcom/qpnp-smbcharger.c
[U-CHG-BIND]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/Documentation/devicetree/bindings/power/supply/qcom/qpnp-smbcharger.txt#L222-L227
[U-ES9218]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/sound/soc/codecs/es9218.c
[U-MSM-AUDIO]: https://github.com/LineageOS/android_kernel_lge_msm8996/blob/d06f8fdaba1f951e917c71965605dd3fd4dc8734/sound/soc/msm/msm8996.c
[U-PLATFORM]: https://github.com/LineageOS/android_hardware_qcom_audio/blob/560c079979144611f90e32f5a7485e631ef022c9/hal/msm8974/platform.c
[U-AUDIOHW]: https://github.com/LineageOS/android_hardware_qcom_audio/blob/560c079979144611f90e32f5a7485e631ef022c9/hal/audio_hw.c
[U-HIDL]: https://github.com/LineageOS/android_device_lge_msm8996-common/blob/45e3845fa4a663ee2ad9548fc590876a864ed3df/audio_service/service.cpp#L67-L82
[U-DAC]: https://github.com/LineageOS/android_hardware_lge/blob/9f89fe0e8b193ae8b8fce99e56bb3f53ab012696/interfaces/hardware/audio/dac/control/2.0/default/Android.bp
[U-COMMON-BOARD]: https://github.com/LineageOS/android_device_lge_msm8996-common/blob/45e3845fa4a663ee2ad9548fc590876a864ed3df/BoardConfigCommon.mk#L161
[W-G6D]: https://github.com/LineageOS/lineage_wiki/blob/0c585d86a9f212d0c0c7edd44e514dbd7a9baa9c/_data/devices/h870d.yml#L37
[W-G6S]: https://github.com/LineageOS/lineage_wiki/blob/0c585d86a9f212d0c0c7edd44e514dbd7a9baa9c/_data/devices/h873.yml




