# 백승국 선생님 전용 「악기 연습 수첩」 — 배포 기록

- **확정 주소: https://jesusbonkor.github.io/Baek-practice/** (대소문자 구분: 소문자는 404)
- 저장소: https://github.com/jesusbonkor/Baek-practice (PUBLIC) — 브랜치 `main` / 루트, `.nojekyll` 포함
- 원본: 김주현 목사님의 `work/guitar-practice-web/` · `jesusbonkor/Guitar-practice` (읽기만, 원본 무수정)

## 이 수첩만의 차이
| 항목 | 값 |
|---|---|
| Supabase 키 접두어 | `baek:` (`baek:c:A:stu:0:name`, `baek:c:A:sched`, `baek:teacher:pin` …) |
| Storage 경로 | `demo-videos/baek/{반}/{timestamp}.{ext}`, `demo-videos/baek/{반}/files/…` |
| 선생님 기본 PIN | 앱 코드에 설정 (문서에는 적지 않음) |
| localStorage | `baek_guitar_*`, sessionStorage `baek:me` |
| 첫 화면 | 제목 `악기 연습 수첩`, 부제 `백승국 선생님 반 · 악기 강습` / 앱 머리글 `백승국 선생님 반 · 주간 점검` |
| manifest | `start_url`·`scope` `/Baek-practice/` |
| 시범 연주 기본 영상 | 없음 (목사님 수첩의 `demo.m4a` 미포함, 선생님이 올린 영상만) |

## 빌드
    bash assemble.sh
    # → index.html 241,852 B, md5 b1931055334a5508fe59aad50095ac05 (2026-12-09 01:4x KST)

## 검수 (모두 목 Supabase — 운영 DB 무변경)
    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-baek.py    # 32/32
- 첫 화면 제목·부제(백승국 선생님 반)·반 칩 인원(A반 2명) / 360px 가로 넘침 0
- 다른 PIN 거부, 실제 기본 PIN 으로 선생님 입장
- 학생 등록 → `baek:c:A:stu:2:name`·`:phone`, 기존 학생 이름 보존
- 오늘 연습 도장 3번 → `baek:c:A:cnt:2:2026-12-09=3`, `baek:c:A:tick:2:2026-12-09=1`
- 질문 `baek:c:A:stu:2:q` / 답변 `baek:c:A:stu:2:a` / 평가 도장 `baek:c:A:eval:2:2026-12-07:badge`
- 일정 수정 `baek:c:A:sched={"days":[0,2],"start":"19:00","end":"20:30"}` → 화면 `월·수요일 오후 7:00–8:30`
- 반 옮기기 A2→B0 (이름·도장 함께 이동, 원래 자리 삭제) / C반 내보내기(키 삭제)
- 저장된 모든 키 `baek:` 로 시작, `c:*`·`teacher:pin` 0건, localStorage `guitar_*` 0건
- 360px 선생님 화면 가로 넘침 0, JS 오류 0

    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-baek-extra.py  # 22/22
- 영상 업로드 → `…/demo-videos/baek/A/{ts}.mp4`, PDF 업로드 → `…/demo-videos/baek/A/files/{ts}_1.pdf`
- 연습 알람 .ics UID `UID:baek-practice-1200-noon@baek-practice` / `…-1800-evening@…`, 12:00·18:00 DAILY
- 월말 평가 탭(포도송이) 그려짐, 과제 설명 표시
- 320·360·390px × 라이트/다크 가로 넘침 0, JS 오류 0
- 목사님 키(`c:*`, `teacher:pin`) 조회 요청 0건 — kv_store·Storage 요청 14건 모두 `baek:` 범위

## 하위 경로(/Baek-practice/) 배포 예행
로컬 HTTP 서버로 `http://127.0.0.1:8933/Baek-practice/` 처럼 하위 경로에 올려 확인 — **8/8**
- 첫 화면 로드, `link[rel=manifest]` → `/Baek-practice/manifest.json`
- manifest `start_url`·`scope` `/Baek-practice/`, 아이콘 3종 200
- 기본 PIN 선생님 입장, 360px 가로 넘침 0, 4xx/5xx 0, JS 오류 0
- 스크린샷 `shots/baek-localpath-360.png`

## 배포 완료 (2026-12-09 02:35 KST)
- 저장소 `jesusbonkor/Baek-practice` (PUBLIC) — 목사님 GitHub 웹에서 생성 (Pickle GitHub 앱에는 저장소 생성 권한 없음: `createRepository` 403)
- 첫 푸시: `main` ← 커밋 `545f81d` (이후 문서 커밋 추가)
- GitHub Pages: Settings → Pages → Source `Deploy from a branch`, Branch `main` / `(root)` 저장 → `status: built`
  (Pages API 도 `Resource not accessible by integration` 403 이라 웹에서 켰다. `Enforce HTTPS` 자동 체크)
- 배포 확인: `/`, `/index.html`, `/manifest.json`(application/json), `/icon-192.png`, `/icon-512.png`, `/apple-touch-icon.png`, `/.nojekyll` 모두 **HTTP 200**
- index.html **241,852 B**, 로컬 md5 `b1931055334a5508fe59aad50095ac05` = 배포판 md5 (curl 3회 일치)
- 배포판 읽기 전용 스모크 **13/13** (`smoke-live-readonly.py`, GET 외 전부 차단): 첫 화면·부제·manifest·360px·기본 PIN 선생님 입장·반 칩 A/B/C(0명)·빈 수첩(`미등록 빈 자리 20개`)·시범 연주 기본 영상 없음 안내·JS 오류 0·**kv_store 쓰기 요청 0건**(읽기 3건)
- Supabase 확인: `baek:*` 행 0개(아직 아무 자료 없음), 목사님 수첩 `c:*` 31키 그대로 — 이 작업으로 만든 키·파일 없음
- 스크린샷(배포판 360×800): `shots/baek-live-01-landing-360.png`, `shots/baek-live-02-teacher-360.png`

## 다시 올릴 때
    ./deploy.sh

## 스크린샷
- `shots/baek-01-landing-360.png` — 입장 화면(360×800)
- `shots/baek-02-teacher-360.png` — 선생님 모드, 학생 2명
- `shots/baek-03-teacher-360.png` — 선생님 모드, 등록·평가·일정 반영 뒤
- `shots/baek-live-01-landing-360.png` · `shots/baek-live-02-teacher-360.png` — 배포판(읽기 전용 스모크)

## 반별 입장 번호 추가 (2026-12-09 07:0x KST · `a77c9fb`)
- index.html **254,037 B**, md5 `6890a73a746eb00be993e67876d27024` (로컬 = 배포판, `curl` 일치 · HTTP 200)
  (첫 커밋 `9c9daf2` → 문서·입력칸 보호 수정 뒤 `a77c9fb`)
- 학생이 반(A/B/C)을 열 때 4자리 **반 입장 번호**: `baek:c:{반}:entry:pin` (없으면 A·B·C 기본값, 문서에 숫자 없음)
  - 넣은 번호를 `baek_guitar_entry_{반}` 에 기억 → 다음부터는 묻지 않고, 선생님이 바꾸면 자동 입장도 막혀 새 번호를 다시 묻는다.
  - 선생님 모드는 번호 없이 A·B·C반 자유 전환. 주간 수첩 반 일정 줄 옆 `🔑 입장 번호` 에서 세 반 번호 확인·변경(`baek:c:{반}:entry:pin`).
- 검수(모두 목 Supabase): **`test-entry-pin.py` 신설 125/125**(기본값·저장값·거부·기억·반 전환·등록 게이트·선생님 무질문·설정 저장·번호 변경 뒤 자동 입장 차단·`baek:` 접두어·목사님 키 `c:*` 0건·320/360 × 글꼴 125% 잘림 0), `test-baek.py` **32/32**, `test-baek-extra.py` **22/22**.
- 배포판 **읽기 전용 스모크 19/19**(`smoke-live-readonly.py`, GET 외 차단): 반 입장 번호 창·선생님 설정 창 A·B·C 세 반 번호 표시, 가로 넘침 0, JS 오류 0, **kv_store 쓰기 요청 0건**(읽기 6건).
- 스크린샷: `shots/baek-entry-pin-360.png`(학생 4자리 창), `shots/baek-teacher-entry-pins-360.png`·`-390.png`, `shots/baek-live-03-entry-pin-360.png`·`baek-live-04-teacher-entry-pins-360.png`(배포판).

- 13차 배포: 2026-12-11 20:5x KST · `9dd8993` "반 10개(A~J)까지 늘리기·반 이름 짓기·입장 번호 창에서 반 고르기 (백승국 님 사본)"
  - index.html **271,276 B**, md5 `497c69c4b8c66ad90ca37e60433838ef` (로컬 = 배포판, `curl` 일치 · HTTP 200 · Pages `built`)
  - 목사님 수첩과 같은 기능을 `baek:` 이름 공간으로: `baek:classes:list`, `baek:c:{반}:name`, `baek:c:{반}:entry:pin`(기본값은 앱 코드에 정한 값 — 숫자는 여기 적지 않고 선생님 모드 `🔑 입장 번호`에서 확인). 기존 `baek:c:A:*`(백승국 선생님이 직접 등록해 쓰신 기록)는 그대로.
  - 입장 번호 창의 반 고르기 · 선생님 🏷 반 관리(반 10개·이름 짓기·빈 반 정리) · 4~10개 반에서 320/360px 잘림·넘침 0.
  - 검수(모두 목 Supabase): `test-classes.py` 신설 **165/165**, `test-entry-pin.py` **125/125**, `test-baek.py` **32/32**, `test-baek-extra.py` **22/22**.
  - 배포판 **읽기 전용 스모크 19/19**(빈 수첩 강요 문항은 '명단 또는 빈 자리 안내'로 완화 — 백승국 선생님이 직접 학생을 등록해 쓰실 수 있으므로) + **`shots-live-classes.py` 39/39**(쓰기 0건).
  - 스크린샷: `build/shots-classes/baek-entry-class-390.png`·`-360.png`, `baek-classmgr-390.png`·`-360.png`·`-320.png`.
  - **안전장치**: 운영 kv_store에 쓰는 시험은 `ALLOW_LIVE=1` 없이는 실행 거부.

- 14차 배포: 2026-12-11 23:5x KST · "시범 연주 구도 정리(목사님 수첩과 같게): 올리기 단추를 알약 칩으로, 카드 높이 절반"
  - 계기: 목사님이 자기 수첩(`Guitar-practice`)의 실기기 스크린샷을 보내 "구도 상 무슨 문제가 있을까?" — 두 수첩을 같은 모양으로 맞춘다.
  - **원인 실측**: 그 기기(삼성 브라우저)는 글자만 큰 것이 아니라 **레이아웃 폭이 약 205~215 CSS px** 로 좁아진 상태였다(1.45배 글자만 흉내 낸 360px 로는 재현 안 됨, 210px 폭에서 그대로 재현).
  - `🎬 영상 올리기` / `📎 PDF/사진 올리기` → **밑줄 없는 알약 칩**(10px·27px·`nowrap`), 340px 이하에서는 한 칸씩 쌓기. 단추 이름은 `extLabel()` + `aria-label`.
  - `이번 주 시범 연주` 카드: 제목은 여닫힘과 상관없이 한 줄, `「올린 영상」` 배지는 **부제 줄 맨 앞**으로. 아이콘 36→32px(360 이하 29, 300 이하 26), 글자 14/11→13/10.5px(360 이하 12/10, 300 이하 11/9.5). **카드 높이 94px → 44px**(360px·글자 1.45배).
  - index.html **273,676 B**, md5 `80254b603b6d44c65d3941debdbf722d`
  - headless 실측(목 Supabase): `shots-demo-fit.py` **72/72**(210·280·320·360·390 × 글자 1.0·1.45배 — 칩 한 줄·밑줄 없음, 카드 ≤64px, 제목·부제 1~2줄, 넘침 0, 펼침에서 제목/영상 단추 화면 안). 기존: `test-baek.py` 32/32, `test-baek-extra.py` 22/22, `test-classes.py` 165/165, `test-entry-pin.py` 125/125.
  - 스크린샷: `build/shots-demo/`.

- 15차 배포: 2026-12-12 12:1x KST · "목사님 수첩과 같은 수정(내보내기 확인 창 · 210px 요일 도장/오늘 연습/녹음 줄/주간 머리말 · 올린 영상 자동 펼침)"
  - index.html **285,596 B**, md5 `a436731bc5f99c724c32a6da50aec6f9` (로컬 = 배포판, `curl` 일치 · HTTP 200)
  - 코드는 목사님 수첩(`Guitar-practice`)과 같고 이름 공간만 `baek:` 그대로다. 백승국 선생님 수첩은 기본 영상이 없어(`DEMO_DEFAULT_CLS = ''`) 올린 영상만 펼쳐진다.
  - **① 내보내기**: `정말요?`+토스트 → `#expModal` 확인 창(`○○ 학생` · `반 명단에서 내보낼까요?` · `연습 기록도 함께 지워집니다. 되돌릴 수는 없어요.` + `[취소]`·`[내보내기]`).
  - **② 요일 도장(월~일)**: `.ring` 을 `width:min(36px,calc(100% - 3px))`·`aspect-ratio:1/1` 로, `.stampbtn` 에 `min-width:0;overflow:hidden` — 210px 에서 18px 로 줄어 겹침·넘침 0.
  - **③ 올린 영상 자동 펼침**: 그 반에 올린 영상이 있으면 처음/반 전환 때 플레이어가 펼쳐진 채로 보인다(자동 재생 없음, 직접 접으면 그 반에 머무는 동안 유지).
  - **④⑤⑥⑦ 210px 컴팩트**: 주간 날짜 `12.7 ~ 12.13`·반 줄 `일정수정/입장번호/반관리` 3칸 한 줄(높이 643→154px @글자1.9배), 오늘 연습 1·2·3번 가로 한 줄, 녹음 안내 한 줄, 제목·카드 단추 축소.
  - 검수(모두 **목 Supabase**): `test-export-confirm.py` 신설 **260/260**, `test-baek.py` **33/33**, `test-baek-extra.py` 22/22, `test-classes.py` 165/165, `test-entry-pin.py` 125/125, `shots-demo-fit.py` **80/80**.
  - 스크린샷: `build/shots-narrow/`(210·360 확인 창·카드·학생 화면), `build/shots-demo/`.
  - 배포판 읽기 전용 확인(쓰기 0건): `smoke-live-readonly.py` **19/19**, 신설 `smoke-live-210.py` **17/17**(210×460 글자 1.45배·360×800 — 주간 머리말 3~5줄, 요일 도장 7칸, 내보내기 확인 창 두 단추, JS 오류 0, kv_store 쓰기 0). 아직 올린 영상이 없어 영상 자동 펼침 항목은 건너뜀(로컬 목 검수 260/260 에서 확인).

- 16차 배포: 2026-12-12 12:5x KST · "목사님 수첩과 같은 210px(큰 글자) 시트 컴팩트 — 일정 수정·입장 번호·반 관리·평가·반 옮기기·학생 등록"
  - index.html **292,785 B**, md5 `9aa7577137d6d233f41fec04a8d5d8c4` (로컬 = 배포판, HTTP 200 · 커밋 `273027a`)
  - 목사님 수첩(`Guitar-practice`) 16차 배포와 **같은 패치**(`git apply`) — 저장소 키만 `baek:` 로 다른 것 빼고 화면은 같다.
  - 210px 에서 ① 일정 시트: 요일 4+3 두 줄(41×30px)·시간 `시작`/`종료` 위아래(칸 143~150px)로 `06:00 PM` 이 다 보이고, 제목은 `수업 일정` 한 줄 + 위 줄에 반 이름, 보조 설명은 짧은 판 또는 감춤 → 시트 높이 **310px**(글자 1.45배에서 362px), 저장 단추까지 한 화면. ② 모든 시트 공통으로 여백·제목·단추를 줄임. ③ 입장 번호·반 관리·평가 도장·반 옮기기 시트도 210px 에서 스크롤 없이 들어옴. ④ 입장 화면(학생 등록·이름 고르기)도 짧아져 한 화면.
  - 검수(모두 목 Supabase — 운영 kv_store 무변경): `test-sheets-210.py` **48/48**(210×460 × 1.0·1.45), `test-baek.py` 33/33, `test-entry-pin.py` 125/125.
  - 배포 확인(쓰기 요청 0건): `smoke-live-210.py` **21/21**(일정 시트 항목 추가 — 210×460 시트 362px·스크롤 0·단추 창 안·요일 칩 41×30), 210×460 실물: `/workspace/browser/sched210-baek-210x460-sheet.png`(310px)·`sched210-baek-210x460-big-sheet.png`.

- 17차 배포: 2026-12-12 20:2x KST · "시범 연주: 유튜브 링크를 화면에서 바로 본다(16:9 임베드) — 목사님 수첩과 같은 패치"
  - index.html **296,613 B**, md5 `325322b1a8e7d2e624e11dd2f4b20b37` (로컬 = 배포판, HTTP 200 · 커밋 `93831e3`)
  - 목사님 수첩(`Guitar-practice`) 17차(`627f8bb`)와 **같은 코드** — 저장소 키 접두사 `baek:` 만 다르다.
  - `c:{반}:demo:url` 이 유튜브 주소면 「↗ 제목」 글자 링크 대신 제목 + 16:9 플레이어(`youtube.com/embed/ID?rel=0&playsinline=1[&start=초]`) + 작은 「↗ 제목 · 유튜브에서 열기」 보조 링크를 시범 연주 칸 안에 그린다. `youtu.be`·`watch?v=`·`shorts`·`embed`·`live`·`m.youtube` 와 `t=`·`start=` 시작 시간까지 읽는다. 유튜브가 아닌 링크는 예전 그대로.
  - 검수(모두 목 Supabase — 운영 kv_store 무변경): 신설 `test-youtube-embed.py` **221/221**(210×460 ×1.0·1.45)·**221/221**(360×740 ×1.0·1.45), `test-baek.py` 33/33, `test-baek-extra.py` 22/22, `test-sheets-210.py` 48/48(REPO=baek).
  - 배포 확인(읽기 전용, 쓰기 0건): `smoke-live-youtube.py` **3/3** — A·B·C 어느 반에도 아직 시범 연주 링크가 없어 화면 변화 없음(링크를 넣으면 그때부터 플레이어로 보인다), 210×460 가로 넘침 0. 실물: `/workspace/work/browser/live-baek-youtube-210x460.png`.

- 18차 배포: 2026-12-14 21:4x KST · "주간 초기화 — 한 주가 지나면 도장·녹음·질문·답변·평가가 새로 시작된다 (목사님 수첩과 같은 패치)"
  - index.html **301,919 B**, md5 `46c5353861a7e5d95eb11639d4cc3aba` (로컬 = 배포판, `curl` 일치 · HTTP 200 · 커밋 `1152305`)
  - 목사님 수첩(`Guitar-practice`) 18차(`b3dbadb`)와 **같은 코드** — 저장소 키 접두사 `baek:` 만 다르다(`baek:c:{반}:audio:{i}:{월요일}`·`baek:c:{반}:stu:{i}:q:{월요일}`).
  - ① `refreshTodayIfNeeded()`/`refreshWeekIfNeeded()` — 화면이 다시 보일 때(`visibilitychange`·`focus`·`pageshow`)·15초 폴링·30초 확인에서 지금 날짜를 보고, 주가 바뀌면 새 월요일로 넘겨 이번 주를 새로 시작한다.
  - ② 녹음은 주간 키에 저장하고, 옛 무날짜 키는 `ameta.time` 의 날짜가 보고 있는 주에 들어 있을 때만 보여 준다. ③ 질문·답변은 주간 키, 옛 무날짜 질문·답변·과제는 첫 주(2026-12-07) 화면에서만. ④ 반 옮기기·내보내기가 주간 키까지 함께 옮기고 지운다.
  - 검수(모두 목 Supabase — 운영 kv_store 무변경): 신설 `test-week-reset.py` **50/50**, `test-baek.py` **33/33**, `test-baek-extra.py` **22/22**, `test-classes.py` **165/165**(REPO=baek), `test-entry-pin.py` **125/125**, `test-export-confirm.py` **260/260**, `test-youtube-embed.py` **221/221**(210×460)·**221/221**(360×740).
    - `test-sheets-210.py`(REPO=baek)는 **이번 수정 이전 커밋(`ccccd55`)의 index.html 로도 똑같이 실패**한다(학생 화면에서 `#weekSchedBtn` 이 숨겨져 있음 — 시험지가 목사님 수첩 판과 달라 생긴 예전 문제). 이번 배포와 무관해 그대로 두었다.
  - 배포 확인(읽기 전용, 쓰기 요청 0건·JS 오류 0): 이번 주(12/14~20) 화면이 `도장 0 · 녹음 없음` 으로 깨끗하고, ‹ 지난주(12/7~13) 로 가면 백승국 님 질문(`ai가 음악을 너무 잘 만들어요`)이 그대로 보인다.

- 19차 배포: 2026-12-15 00:2x KST · "반별 수업 요일 기준 주간 (목사님 수첩과 같은 패치)"
  - index.html **308,064 B**, md5 `3c477fbbb5b9a3a2ec344e002e9962f5` (로컬 = 배포판, `curl` + `cmp` 일치 · HTTP 200 · 커밋 `14e5deb`)
  - 목사님 수첩 19차(`11672ee`)와 **같은 코드** — 저장소 키 접두사 `baek:` 만 다르다(`baek:c:{반}:sched` 의 `days[0]`).
  - ① 한 주는 그 반의 첫 수업 요일 0시에 시작(`classStartDow`·`weekStartOf`·`baseWeekStart`). 수업 일정이 없으면 지금까지처럼 월요일 기준이다. ② 반 전환·일정 수정 직후, 그리고 자정을 넘겨 수업 요일이 되면 화면이 스스로 새 주로 넘어간다. ③ 요일 칸 글자는 날짜에서 계산한다(반마다 주 시작 요일이 달라도 맞게). ④ 주 시작 키를 먼저, 없으면 그 주의 다른 날짜 키도 읽어 직전 배포(월요일 기준)가 저장한 기록을 놓치지 않는다. ⑤ 옛 무날짜 질문·답변·과제는 2026-12-07~13 과 겹치는 주에서만 보인다.
  - 검수(모두 목 Supabase — 운영 kv_store 무변경): `test-week-reset.py` **91/91**(월·목·금요일 반 주간 + 수 23:50→목 00:05·목 23:50→금 00:05 자동 전환 + 12/14 이름 키 호환 + 일정 수정 후 재계산), `test-baek.py` **33/33**, `test-baek-extra.py` **22/22**, `test-classes.py` **165/165**(REPO=baek), `test-entry-pin.py` **125/125**, `test-export-confirm.py` **260/260**.
  - 배포 확인(읽기 전용, 쓰기 요청 0건·JS 오류 0): `smoke-live-readonly.py` **19/19**, 신설 **`smoke-live-week.py` 14/14** — 아직 `baek:c:{반}:sched` 가 없어 A·B·C 모두 월~일(12/14~12/20)로 보이고(학생이 없어 카드는 머리말만 확인), JS 오류 0. 실물: `build/shots-week/live-week-{A,B,C}.png`.
  - 운영 DB 변경 0건(이 사본은 `baek:` 키만 읽고 쓴다. 이번 배포에서 DB에 쓴 것은 목사님 수첩 쪽 `c:B:sched` 1건뿐).

- 20차 배포: 2026-12-15 05:0x KST · 커밋 `f29bc25` "녹음 음질: 악기 원음을 그대로 담는다 — 통화용 가공 끄기 · 96kbps · 1MB 한도 (목사님 수첩과 같은 패치)"
  - index.html **308,680 B**, md5 `05783e1faa9ebff5c0720b9ab80e1163` (로컬 = 배포판 `/`·`/index.html`, `curl` + md5 일치 · HTTP 200 · Pages `built`)
  - 목사님 수첩(`Guitar-practice`) 20차(`1c98547`)와 **같은 세 줄** — 저장소 키 접두사 `baek:` 만 다르다.
  - **① 마이크 원음**: `getUserMedia` 를 `{audio:{echoCancellation:false, noiseSuppression:false, autoGainControl:false}}` 로 바꿔 통화용 가공(에코 제거·소음 억제·자동 음량)을 끈다. 제약을 거절하는 브라우저(`OverconstrainedError`·`TypeError`·`NotSupportedError`)는 `{audio:true}` 로 한 번 더 시도하고, 권한 거부(`NotAllowedError`)는 다시 묻지 않고 파일 고르기 안내로 간다.
  - **② 비트레이트** `audioBitsPerSecond` 32000 → **96000** · **③ 한도** `MAX_BYTES` 500KB → **1MB**(`MAX_LABEL '1MB'`).
  - 검수(목 Supabase — 운영 `baek:`/`c:` 키 무변경): 신설 **`test-rec-audio.py` 40/40**(REPO=baek, `SLOW=1`) — 제약 3종 false · 96000 · 900KB 저장/1.1MB 차단 · 제약 거절 재시도 · 권한 거부 1회 · 실제 가짜 마이크 4.1초 43,242 B ≈ 85kbps, 트랙 설정 3종 false · **45초 자동 정지 녹음 538,897 B = 526KB ≈ 96kbps**(옛 500KB 한도였다면 버려졌을 크기). 기존 `test-week-reset.py` **91/91**(REPO=baek).
  - 배포 확인(읽기 전용, 쓰기 요청 0건·JS 오류 0): 신설 `smoke-live-rec.py` **11/11** — A반 1명 카드 · 실제 마이크 제약 3종 false · 레코더 96000. 실물 `build/shots-rec/live-rec-baek.png`.

- 21차 배포: 2026-12-18 22:2x KST · `52fd48c` "녹음 음질: 리버브(방 울림) 꼬리·배경 잡음 제거 — 마른 소리 처리 · 재생 차단 · exact 제약 (목사님 수첩과 같은 패치)"
  - index.html **318,037 B**, md5 `54f40ec1bcd13e82095e93826b5dc569` (로컬 = 배포판 `/`·`/index.html`, `curl` + md5 일치 · HTTP 200 · Pages `built`)
  - **원인 진단**: 앱 코드 전체를 찾아보아도 리버브·딜레이·컨볼버·AudioContext·모니터링(녹음 중 출력) 같은 오디오 처리 코드는 없었다. 12-15 배포 뒤 저장된 최근 녹음 6건(12-16~12-18, B반)을 내려받아 확인한 결과 형식은 48kHz 모노 Opus 약 97kbps·최대 44.8초로 정상이었고 통화용 가공도 꺼져 있었다. 남아 있던 '울림(리버브)'의 실제 원인은 ① 가공을 끈 원음 마이크라 방 울림 꼬리와 배경 잡음이 그대로 담히는 것 ② Chromium 안드로이드가 echoCancellation:false 일 때 고르는 캠코더/제너럴 마이크 경로에 남는 하드웨어 AGC·잡음 억제(테일이 부풀어 울리는 것처럼 들림) ③ 녹음 시작 시 재생 중인 녹음(스피커 출력)을 멈추지 않아 새 원음 마이크로 스피커 소리가 다시 들어갈 수 있던 것.
  - **① exact 제약**: `getUserMedia` 에 `echoCancellation/noiseSuppression/autoGainControl = {exact:false}` + `channelCount:{ideal:1}` + `sampleRate:{ideal:48000}`. Chromium 계열은 echoCancellation off 에서 가공 없는 마이크 경로를 고른다. 제약을 모르는 브라우저는 plain false → `{audio:true}` 순서로 물러난다(권한 거부는 재요청 안 함).
  - **② 마른 소리 처리**: 마이크 → 고역통과(70Hz: 방 웅웅거림·손잡이 잡음) → 익스팬더(AudioWorklet `rec-dry`: 최근 최대보다 16dB 아래를 2.5배 더 내림 · 최대 -44dB · hold 20ms · gain release 90ms) → 모노 48kHz `MediaStreamAudioDestinationNode` → MediaRecorder 96000bps. AudioWorklet → ScriptProcessor → 원음 순 폴백. 이제 녹음 파일은 모노 48kHz(전에는 일부 기기·데스크톱에서 스테레오 2채널 44.1k 중복이었다).
  - **③ 재생 차단**: 녹음 시작 시 재생 중인 `#player`·시범 영상을 먼저 멈추고, 녹음 중에는 재생을 막는다(`녹음 중에는 재생할 수 없어요. 녹음을 먼저 멈춰 주세요.`).
  - 검수(모두 목 Supabase — 운영 kv_store 읽기·쓰기 0건): `test-rec-audio.py` **54/54** (`SLOW=1` **57/57**) — exact 제약·3단계 폴백·목 폴백·Web Audio 스트림(모노 48000Hz)·재생 차단·45초 538,897 B(87kbps)·**울림 실측: 꼬리 +0.45s -61.0dB · +0.55s -74.3dB · +0.65s -82.4dB · 배경 -95.9dB** (같은 입력 원본은 -41/-49/-56/-63dB) · 음 자체 레벨 -15.6dBFS 그대로.
  - 기존 검수(목) 재통과: `test-week-reset.py` 91/91 · `test-entry-pin.py` 124/124 · `test-classes.py` 165/165 · `test-export-confirm.py` 260/260 · `test-sched.py` 72/72 · `test-narrow.py` 1290/1290 · `test-ko-wrap.py` 347/347 · `test-sheets-210.py` 48/48 · `test-vertical-names.py` 127/127 · `test-youtube-embed.py` 205/205 PASS·FAIL 0(외부 유튜브 iframe 로딩이 느려 280초에 끊김 — 이번 수정과 무관한 화면).
  - 배포 확인(읽기 전용, 쓰기 요청 0건·JS 오류 0): `smoke-live-rec.py` **13/13** — 배포판 HTML 에 exact 제약·`rec-dry`·고역통과·96000·1MB, 실제 마이크 제약·Web Audio 모노 48000Hz 스트림·레코더 96000·운영 DB 쓰기 0. 실물 `build/shots-rec/live-rec-baek.png`.
  - 새로 하는 녹음부터 적용된다. 이미 저장된 녹음은 그대로 두었다(운영 DB 무변경). `build/app3.js` 조각에도 같은 수정을 넣어 두었다(조립본은 여전히 `index.html` 과 달라 배포에는 쓰지 않음).

- 22차 배포: 2026-12-19 09:xx KST · "전송량 절감 — 시범 연주 영상은 누를 때만 받는다 · 한 주일 지난 녹음은 자동 정리 (목사님 수첩과 같은 패치)"
  - index.html **325,142 B**, md5 `aefb2599a79626fc72d1496cacf69bba` (로컬 = 배포판 `/`·`/index.html`, `curl` + md5 일치 · HTTP 200 · Pages `built`) — 커밋 `86b41d1`+`1c7cc0b`
  - 목사님 수첩(`Guitar-practice`) 22차와 같은 수정을 이 사본에도 넣었다. Supabase 조직 `jesusbon` 의 Cached Egress 5.5GB 초과 원인은 올린 시범 연주 영상을 앱을 열 때마다 통째로 내려받던 것이었고(이 사본은 아직 올린 영상이 없지만 같은 코드), 이제 `<video>` 를 영상 주소마다 하나만 두고 **재생 단추를 누를 때만** `src` 를 걸어 내려받는다. 화면을 다시 그려도 같은 요소를 다시 넣기만 해 재생이 끊기지 않고 영상을 또 받지 않는다.
  - **한 주일 지난 녹음 자동 정리**: 선생님 화면(`PIN 0389`)을 열 때 그 반의 이번 주(수업 요일 0시 기준)가 아닌 녹음만 지운다. 이번 주 녹음·도장·연습 횟수·질문·답변·평가·월말 포도알·학생 명단·일정·시범 연주는 그대로. 키 접두어는 `baek:` 그대로다.
  - 검수(모두 목 Supabase): 신설 `test-egress.py` **24/24**(영상 0 B → 누르면 1회 · 녹음 본문 0건 → 재생 시 1건 · 지난 주 녹음만 삭제) · `test-week-reset.py` **91/91** · `test-baek.py` **33/33** · `test-classes.py` **165/165** · `test-rec-audio.py` **54/54**.
  - 이 사본의 운영 데이터(`baek:c:A:…`)는 녹음이 없어 지운 것이 없다.
