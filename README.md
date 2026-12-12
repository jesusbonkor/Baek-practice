# 악기 연습 수첩 — 백승국 선생님 반 (웹판 · GitHub Pages)

김주현 목사님의 「악기 연습 수첩」(`jesusbonkor/Guitar-practice`)을 **백승국 선생님 전용**으로
하나 더 만든 판입니다. 화면·기능은 같고, **저장되는 자료는 목사님 수첩과 완전히 분리**되어 있습니다.

▶ 주소: **https://jesusbonkor.github.io/Baek-practice/**
▶ 선생님 로그인: `👨‍🏫 선생님` → 선생님 PIN 입력 (기본 PIN은 앱 코드에 들어 있고 문서에는 적지 않습니다)

## 목사님 수첩과 섞이지 않는 방법 (핵심)
같은 Supabase 프로젝트(`iprekzbmihikvpabeems`)의 `kv_store` 테이블을 쓰지만,
**모든 키 앞에 `baek:` 를 붙입니다.**

| 이 수첩 | 목사님 수첩 |
|---|---|
| `baek:c:A:stu:0:name` | `c:A:stu:0:name` |
| `baek:c:A:sched` | `c:A:sched` |
| `baek:c:A:entry:pin` | `c:A:entry:pin` |
| `baek:teacher:pin` | `teacher:pin` |
| Storage `demo-videos/baek/A/…` | `demo-videos/A/…` |

- 코드에서 접두어는 `build/app1.js` 의 `var NS = 'baek:';` 한 곳과 `clsPrefix()`·`schedKey()`·
  `classPrefixOf()`·`classCounts` 조회에 들어 있습니다.
- 브라우저 저장소(localStorage)도 같은 github.io 주소를 쓰기 때문에 `baek_guitar_*` 로 따로 저장합니다.
- 목사님 수첩의 `c:*`·`teacher:pin` 키와 `demo-videos` 최상위 파일은 **읽지도 쓰지도 않습니다.**
  (선생님 화면의 반별 인원 세기도 `baek:c:*` 만 셉니다.)

## 첫 화면
- 제목은 그대로 `악기 연습 수첩`, 부제에 `백승국 선생님 반 · 악기 강습`, 앱 안 머리글에도
  `백승국 선생님 반 · 주간 점검` 이 보입니다.
- 시범 연주 기본 영상(목사님 수첩의 `demo.m4a`)은 넣지 않았습니다. 선생님이 `🎬 영상 올리기` 로
  올린 영상만 보입니다.

## 쓰는 법 (목사님 수첩과 같습니다)
- **입장 화면**: `📝 처음 왔어요 · 내 이름 등록하기` / `🙋 이미 등록했어요 · 내 수첩 열기` /
  `👨‍🏫 선생님`(선생님 PIN 입력)
- 반은 A·B·C 세 개, 반마다 20자리. 반별 수업 일정·시범 연주 영상·PDF/사진 자료·학생 질문/답변·
  평가 도장·월말 포도송이까지 그대로 있습니다.
- 선생님 화면의 학생 카드: `전화 …` → `평가 도장 찍기` → `반 옮기기`·`내보내기`.
  `내보내기`는 확인 창(`반 명단에서 내보낼까요?` + `[취소]`·`[내보내기]`)에서 한 번 더 묻습니다.
  210px(삼성 브라우저 큰 글자)처럼 좁은 화면에서는 세 단추를 한 칸씩 쌓고, 요일 도장·오늘 연습·녹음 줄·주간 날짜도 컴팩트하게 줄어듭니다.
- **반별 입장 번호**: 학생이 `처음 왔어요`·`이미 등록했어요` 로 반(A/B/C)을 열 때 4자리 **반 입장 번호**를 넣습니다.
  반마다 번호가 따로 있고(`baek:c:{반}:entry:pin`), 저장된 값이 없으면 앱 코드에 정한 기본값(반마다 다르고 문서에는 적지 않음)을 씁니다.
  지금 쓰는 번호는 선생님 모드 `🔑 입장 번호` 에서 그대로 보입니다.
  한 번 맞게 넣은 기기는 그 번호를 기억해 다음부터는 묻지 않고, 선생님이 번호를 바꾸면 그 기기도 새 번호를 다시 넣습니다.
  선생님 모드에서는 번호를 묻지 않고 A·B·C반을 자유롭게 오가고, 주간 수첩의 반 일정 줄 옆 `🔑 입장 번호` 에서
  세 반 번호를 한 화면에서 보고 고칩니다(4자리 숫자만).
  ※ 이 번호는 학생 화면을 가리는 잠금장치이고, 공용 키로 열려 있는 학급 수첩이라 DB 자체를 지키는 암호는 아닙니다.

## 반 늘리기(최대 10개) · 반 이름 짓기
- 반은 처음에 A·B·C 세 개이고, 선생님 모드의 `🏷 반 관리`에서 **D~J까지 최대 10개**로 늘릴 수 있습니다.
  - 반 목록은 `baek:classes:list`(없으면 A·B·C), 반 이름은 `baek:c:{반}:name`(없으면 `A반`).
  - 새 반도 학생 20자리·시범 연주·수업 일정·입장 번호(`baek:c:{반}:entry:pin`, 기본값 D 4444 … I 9999 · J 0000)를 따로 가집니다.
  - `＋ 반 추가`로 이름을 바로 적고 `저장`. `지우기`는 학생이 없는 빈 반만 되고, 지운 반의 값은 지우지 않습니다.
- 반 이름은 반 탭·입장 번호 창·주간 머리말·시범 연주 제목·반 옮기기 목록·`🔑 입장 번호` 목록에 그대로 보입니다.

## 입장 번호 창에서 반 고르기
- `처음 왔어요`·`이미 등록했어요`를 누르면 번호 창 위에 지금 쓰는 반 단추가 함께 나옵니다. 창에서 반을 눌러 그 반 번호를 넣으면 그 반으로 들어가고, 이미 열어 둔 반이면 번호를 다시 묻지 않습니다.

## 빌드·배포
    ./assemble.sh     # build/ 조각(head.part·extra.css·body.html·app1~4.js·stamp.js) → index.html
    ./deploy.sh       # jesusbonkor/Baek-practice main 브랜치로 push + Pages 확인

수정은 `build/` 조각 파일에서 하고 `assemble.sh` 로 합친 뒤 push 합니다.

## 검수
    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-baek.py       # 목 Supabase, 32항목
    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-entry-pin.py  # 반별 입장 번호, 125항목
    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 smoke-live-readonly.py  # 배포판 GET 전용

`mock_supabase.py` 는 브라우저 안에서만 도는 가짜 저장소입니다. 운영 DB는 건드리지 않습니다.

## 홈 화면에 추가 (앱처럼 열기)
`manifest.json` — 이름 `악기 연습 수첩`, `start_url`·`scope` `/Baek-practice/`, `display: standalone`,
아이콘 3종(`icon-192.png`·`icon-512.png`·`apple-touch-icon.png`). Service Worker 는 넣지 않습니다.
