#!/usr/bin/env bash
# 백승국 선생님 전용 「악기 연습 수첩」 — GitHub Pages 배포
#   사용: ./deploy.sh
set -uo pipefail
REPO="${REPO:-jesusbonkor/Baek-practice}"
OWNER="${REPO%%/*}"; NAME="${REPO##*/}"
URL="https://${OWNER}.github.io/${NAME}/"
cd "$(dirname "$0")"

# 안전장치: 목사님의 운영 저장소(Guitar-practice)로는 절대 밀지 않는다
if [ "$NAME" != "Baek-practice" ]; then
  echo "!! REPO 가 jesusbonkor/Baek-practice 가 아닙니다: $REPO"; exit 1
fi

echo "== 1) 저장소 확인: $REPO"
if ! gh repo view "$REPO" --json name,visibility,defaultBranchRef -q '"저장소 있음: " + .name + " (" + .visibility + ", 기본 브랜치 " + (.defaultBranchRef.name // "없음") + ")"'; then
  echo "!! 저장소가 없습니다. github.com/new 에서 공개 저장소 $NAME 을 만든 뒤 다시 실행하세요."
  exit 1
fi

echo "== 2) 푸시 (main)"
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/${REPO}.git"
git push -u origin main || { echo "!! 푸시 실패"; exit 1; }

echo "== 3) GitHub Pages 켜기"
if gh api "repos/${REPO}/pages" >/dev/null 2>&1; then
  echo "   이미 켜져 있음"
else
  gh api -X POST "repos/${REPO}/pages" \
    -f "source[branch]=main" -f "source[path]=/" \
    --jq '"   생성: " + (.html_url // "?") + " / status=" + (.status // "?")' \
    || echo "!! Pages API 거부됨 — 저장소 Settings → Pages 에서 Branch: main / (root) 로 직접 켜 주세요."
fi

echo "== 4) 빌드 상태 대기"
for i in $(seq 1 20); do
  st=$(gh api "repos/${REPO}/pages" --jq '.status + " " + (.html_url // "")' 2>/dev/null)
  echo "   [$i] ${st:-<none>}"
  case "$st" in built*) break;; esac
  sleep 6
done

echo "== 5) 실제 접속 확인: $URL"
for i in $(seq 1 10); do
  code=$(curl -s -o /dev/null -w '%{http_code}' -L "$URL")
  echo "   [$i] HTTP $code"
  [ "$code" = "200" ] && break
  sleep 6
done
echo "-- 자산 확인"
for f in index.html manifest.json icon-192.png icon-512.png apple-touch-icon.png; do
  printf '   %-20s %s\n' "$f" "$(curl -s -o /dev/null -w 'HTTP %{http_code} %{size_download}B %{content_type}' -L "${URL}${f}")"
done
echo "-- 로컬/배포 md5"
printf '   local  %s\n' "$(md5sum index.html | cut -d' ' -f1)"
printf '   live   %s\n' "$(curl -s -L "${URL}index.html" | md5sum | cut -d' ' -f1)"
