# 백승국 선생님 전용 「악기 연습 수첩」 — 배포 기록

- **주소(예정)**: https://jesusbonkor.github.io/Baek-practice/
- 저장소: https://github.com/jesusbonkor/Baek-practice (PUBLIC) — 브랜치 `main` / 루트, `.nojekyll` 포함
- 원본: 김주현 목사님의 `work/guitar-practice-web/` · `jesusbonkor/Guitar-practice` (읽기만, 원본 무수정)

## 이 수첩만의 차이
| 항목 | 값 |
|---|---|
| Supabase 키 접두어 | `baek:` (`baek:c:A:stu:0:name`, `baek:c:A:sched`, `baek:teacher:pin` …) |
| Storage 경로 | `demo-videos/baek/{반}/{timestamp}.{ext}`, `demo-videos/baek/{반}/files/…` |
| 선생님 기본 PIN | `0389` (백승국 님 연락처 뒷자리) |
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
- PIN 2561 거부, PIN 0389 로 선생님 입장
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
- PIN 0389 선생님 입장, 360px 가로 넘침 0, 4xx/5xx 0, JS 오류 0
- 스크린샷 `shots/baek-localpath-360.png`

## 배포
    ./deploy.sh
(저장소가 생긴 뒤 실행. Pickle 의 GitHub 연결에는 저장소 생성·Pages 켜기 권한이 없어
 저장소 생성과 Pages 활성화는 목사님이 웹에서 하셔야 한다 — 첫 수첩 때와 같다.)

## 스크린샷
- `shots/baek-01-landing-360.png` — 입장 화면(360×800)
- `shots/baek-02-teacher-360.png` — 선생님 모드, 학생 2명
- `shots/baek-03-teacher-360.png` — 선생님 모드, 등록·평가·일정 반영 뒤
- `shots/baek-live-01-landing-360.png` · `shots/baek-live-02-teacher-360.png` — 배포판(읽기 전용 스모크)
