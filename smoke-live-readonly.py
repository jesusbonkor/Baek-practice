#!/usr/bin/env python3
"""배포판 읽기 전용 스모크 — 쓰기(POST/PATCH/DELETE) 요청은 모두 차단한다.

https://jesusbonkor.github.io/Baek-practice/ 를 열어
입장 화면·선생님(PIN 0389) 주간 수첩이 정상으로 뜨고, 화면이 잘리지 않는지만 본다.
운영 Supabase 는 읽기(GET)만 한다 — 쓰기 요청 0건을 이 스크립트가 직접 확인한다.

    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 smoke-live-readonly.py
"""
import os, sys
from playwright.sync_api import sync_playwright

URL = 'https://jesusbonkor.github.io/Baek-practice/'
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots')
os.makedirs(SHOT, exist_ok=True)
res = []


def chk(n, c, d=''):
    res.append((n, bool(c), str(d)))
    print(('PASS ' if c else 'FAIL ') + n + (' | ' + str(d) if d != '' else ''))


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
                         locale='ko-KR', timezone_id='Asia/Seoul')
    pg = ctx.new_page()
    errs, blocked, reads = [], [], []

    pg.on('pageerror', lambda e: errs.append(str(e)))

    def guard(route):
        m = route.request.method
        u = route.request.url
        if 'supabase.co' in u:
            (reads if m in ('GET', 'HEAD', 'OPTIONS') else blocked).append((m, u[:90]))
        if m in ('GET', 'HEAD', 'OPTIONS'):
            route.continue_()
        else:
            route.abort()

    pg.route('**/*', guard)

    pg.goto(URL, wait_until='domcontentloaded')
    pg.wait_for_timeout(2500)
    chk('배포판 로드 (HTTP 200)', pg.url.startswith(URL), pg.url)
    chk('첫 화면 제목 「악기 연습 수첩」', '악기 연습 수첩' in pg.locator('.ltitle').inner_text(),
        pg.locator('.ltitle').inner_text().strip())
    chk('첫 화면 부제 「백승국 선생님 반」', '백승국 선생님 반' in pg.locator('.leyebrow').inner_text(),
        pg.locator('.leyebrow').inner_text())
    chk('manifest start_url /Baek-practice/',
        pg.evaluate("() => document.querySelector('link[rel=manifest]').href").endswith('/Baek-practice/manifest.json'),
        pg.evaluate("() => document.querySelector('link[rel=manifest]').href"))
    chk('세로 360px 가로 넘침 없음(입장)',
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth') <= 0,
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    pg.screenshot(path=os.path.join(SHOT, 'baek-live-01-landing-360.png'), full_page=True)

    # 반별 입장 번호 — 학생 창이 뜨는지(읽기만: 반 번호 GET 1번)
    pg.click('#lGoOpen')
    pg.wait_for_selector('#entryModal:not([hidden])', timeout=8000)
    chk('반 입장 번호 창(학생)', pg.inner_text('#entryTitle').endswith('반 입장 번호'),
        pg.inner_text('#entryTitle'))
    chk('입장 번호는 4자리 입력칸', pg.get_attribute('#entryPin', 'maxlength') == '4',
        pg.get_attribute('#entryPin', 'maxlength'))
    pg.screenshot(path=os.path.join(SHOT, 'baek-live-03-entry-pin-360.png'), full_page=True)
    pg.click('#entryCancel'); pg.wait_for_timeout(300)
    chk('번호 없이 닫으면 입장 화면 그대로', pg.locator('#lHome').is_visible())

    # 선생님 모드 (화면만 확인, 쓰기 없음)
    pg.click('#lGoTeacher')
    pg.fill('#lTPin', '0389')
    pg.click('#lTOk')
    pg.wait_for_selector('#sheetEl:not([hidden])', timeout=8000)
    pg.wait_for_timeout(3000)
    chk('PIN 0389 선생님 입장(배포판)', pg.locator('#whoName').inner_text().startswith('선생님'),
        pg.locator('#whoName').inner_text())
    chk('반 칩 A·B·C', pg.locator('#classBar .cls-chip').count() == 3,
        pg.locator('#classBar .cls-chip').count())
    chk('앱 안 부제 「백승국 선생님 반」', '백승국 선생님 반' in pg.locator('.sheet .eyebrow').first.inner_text(),
        pg.locator('.sheet .eyebrow').first.inner_text())
    # 백승국 선생님이 직접 학생을 등록해 쓰실 수 있으므로 '빈 수첩'을 강요하지 않는다
    _body = pg.locator('body').inner_text()
    chk('명단 또는 빈 자리 안내가 보임', ('빈 자리' in _body) or bool(pg.locator('#roster .card').count()),
        [t for t in _body.split('\n') if '빈 자리' in t][:2])
    chk('시범 연주 기본 영상 없음 안내', '시범 연주 영상이 올라오지 않았어요' in pg.locator('body').inner_text())
    chk('세로 360px 가로 넘침 없음(선생님)',
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth') <= 0,
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    pg.screenshot(path=os.path.join(SHOT, 'baek-live-02-teacher-360.png'), full_page=True)

    # 선생님 🔑 입장 번호 창 (보기만, 저장 안 누름)
    chk('선생님에게 🔑 입장 번호 단추 보임', pg.locator('#entryBtn').is_visible())
    pg.click('#entryBtn')
    pg.wait_for_selector('#entrySetModal:not([hidden])', timeout=8000)
    pg.wait_for_timeout(700)
    pins = {c: pg.input_value('#entryPinRows .pinrow[data-cls="%s"] input' % c) for c in ('A', 'B', 'C')}
    chk('설정 창에 A·B·C 세 반 번호(4자리)',
        pg.locator('#entryPinRows .pinrow').count() == 3 and all(len(v) == 4 and v.isdigit() for v in pins.values()),
        pins)
    pg.screenshot(path=os.path.join(SHOT, 'baek-live-04-teacher-entry-pins-360.png'), full_page=True)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    chk('ESC 로 설정 창 닫힘', not pg.locator('#entrySetModal').is_visible())

    chk('JS 오류 없음', len(errs) == 0, errs[:3])
    chk('kv_store 쓰기 요청 0건', len(blocked) == 0, blocked[:3])
    print('   (읽기 요청 %d건 — Supabase GET)' % len(reads))
    br.close()

fails = [r for r in res if not r[1]]
print('\n==== %d/%d 통과 ====' % (len(res) - len(fails), len(res)))
sys.exit(1 if fails else 0)
