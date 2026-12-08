#!/usr/bin/env python3
"""백승국 님 전용 수첩 — 추가 검수 (목 Supabase 전용).

- 월말 평가 탭(포도송이)이 그려지고 오류가 없는지
- 연습 알람 .ics 가 내려받아지고 UID 가 baek-practice 인지
- 320·360·390px × 라이트/다크에서 가로 넘침 0
- 목사님 키(c:*)를 하나도 읽지 않는지(요청 URL 전수 확인)

    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-baek-extra.py
"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from mock_supabase import MockKV

BASE = os.path.dirname(os.path.abspath(__file__))
URL = 'file://' + os.path.join(BASE, 'index.html')
SHOTS = os.path.join(BASE, 'shots')
os.makedirs(SHOTS, exist_ok=True)
res = []


def chk(n, c, d=''):
    res.append((n, bool(c), str(d)))
    print(('PASS ' if c else 'FAIL ') + n + (' | ' + str(d) if d != '' else ''))


KST = datetime.timezone(datetime.timedelta(hours=9))
today = datetime.datetime.now(KST).date().isoformat()
SEED = {
    'baek:c:A:stu:0:name': '김하늘', 'baek:c:A:stu:0:phone': '01011112222',
    'baek:c:A:stu:1:name': '박서준', 'baek:c:A:stu:1:phone': '01033334444',
    'baek:c:A:tick:0:%s' % today: '1', 'baek:c:A:cnt:0:%s' % today: '3',
    'baek:c:A:eval:0:2026-12-07:badge': 'great',
    'baek:c:A:demo:desc': '이번 주는 스케일을 천천히 익혀 옵니다.',
    # 목사님 수첩 키(읽으면 안 되는 것) — 같은 목에 두고 요청 URL 로 확인한다
    'c:A:stu:0:name': '목사님학생', 'c:A:stu:0:phone': '01099998888',
    'teacher:pin': '2561',
}

reads = []
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for scheme in ('light', 'dark'):
        ctx = br.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
                             locale='ko-KR', timezone_id='Asia/Seoul', color_scheme=scheme)
        pg = ctx.new_page()
        kv = MockKV(SEED)
        kv.install(pg)

        def watch(route):
            u = route.request.url
            if 'kv_store' in u or 'storage/v1' in u:
                reads.append((route.request.method, u, route.request.post_data or ''))
            route.fallback()   # 다음 핸들러(MockKV)가 실제로 응답하게 넘긴다

        pg.route('**/*', watch)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL)
        pg.wait_for_timeout(1200)
        pg.click('#lGoTeacher')
        pg.fill('#lTPin', '0389')
        pg.click('#lTOk')
        pg.wait_for_selector('#sheetEl:not([hidden])', timeout=8000)
        pg.wait_for_timeout(2200)
        chk('[%s] 선생님 화면에 baek 학생 2명' % scheme,
            pg.locator('.card[data-i="0"]').count() == 1 and pg.locator('.card[data-i="1"]').count() == 1)
        chk('[%s] 목사님 학생 이름이 화면에 없음' % scheme,
            '목사님학생' not in pg.locator('body').inner_text())
        chk('[%s] 과제 설명 표시' % scheme, '스케일' in pg.locator('body').inner_text())

        if scheme == 'light':
            # 연습 알람 .ics
            with pg.expect_download() as dl:
                pg.click('#alarmBtn')
            d = dl.value
            path = str(d.path())
            text = open(path, encoding='utf-8', errors='replace').read()
            chk('.ics 내려받기', path.endswith('.ics') or 'ics' in d.suggested_filename, d.suggested_filename)
            chk('.ics UID 가 baek-practice', '@baek-practice' in text and 'guitar-practice' not in text,
                [l for l in text.splitlines() if l.startswith('UID')][:2])
            chk('.ics 에 12시·6시 알람', 'T120000' in text and 'T180000' in text and 'RRULE:FREQ=DAILY' in text)

            # 영상·자료 업로드가 baek/ 아래 경로로 가는지
            open('/tmp/baek-test.mp4', 'wb').write(b'\x00' * 2048)
            pg.click('#demoVid')
            pg.wait_for_timeout(400)
            pg.set_input_files('#demoVidFile', '/tmp/baek-test.mp4')
            pg.fill('#demoVidTitle', '시범 영상')
            pg.click('#demoVidUpload')
            pg.wait_for_timeout(1800)
            v = kv.value('baek:c:A:demo:videoUrl') or ''
            chk('영상 업로드 경로 demo-videos/baek/A/', '/demo-videos/baek/A/' in v, v)

            open('/tmp/baek-test.pdf', 'wb').write(b'%PDF-1.4\n%%EOF\n')
            pg.click('#demoFileBtn')
            pg.wait_for_timeout(400)
            pg.set_input_files('#demoFilePick', '/tmp/baek-test.pdf')
            pg.wait_for_timeout(400)
            pg.click('#demoFilesUpload')
            pg.wait_for_timeout(1800)
            fl = kv.value('baek:c:A:demo:files') or '[]'
            chk('자료 업로드 경로 demo-videos/baek/A/files/', '/demo-videos/baek/A/files/' in fl, fl[:120])

            # 월말 평가 탭
            pg.click('#tabMonth')
            pg.wait_for_timeout(900)
            chk('월말 평가 탭 그려짐', pg.locator('.grape, .grapes, .bunch, .gname').count() > 0 or
                '월말' in pg.locator('#monthSub').inner_text(), pg.locator('#monthSub').inner_text())
            pg.screenshot(path=os.path.join(SHOTS, 'baek-04-month-360.png'), full_page=True)
            pg.click('#tabWeek')
            pg.wait_for_timeout(600)

        # 폭별 가로 넘침
        for w, h in ((320, 640), (360, 800), (390, 844)):
            pg.set_viewport_size({'width': w, 'height': h})
            pg.wait_for_timeout(500)
            ov = pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
            chk('[%s] %dpx 가로 넘침 0 (선생님 주간)' % (scheme, w), ov <= 0, ov)
        chk('[%s] JS 오류 없음' % scheme, len(errs) == 0, errs[:2])
        if scheme == 'dark':
            pg.set_viewport_size({'width': 360, 'height': 800})
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(SHOTS, 'baek-05-teacher-360-dark.png'), full_page=True)
        ctx.close()
    br.close()

# 목사님 키(c:*, teacher:pin)를 읽은 요청이 한 건도 없어야 한다
def touches_guitar(u):
    dec = u
    if 'teacher%3Apin' in dec or 'teacher:pin' in dec:
        return True
    # key=like.c:* 처럼 목사님 키를 직접 가리키는 질의
    return bool(re.search(r'key=(eq|like|in)\.(%3A|c:)', dec)) or 'like.c%3A' in dec or 'like.c:' in dec


bad = [r for r in reads if touches_guitar(r[1]) or touches_guitar(r[2])]
chk('목사님 키(c:*, teacher:pin) 조회 0건', len(bad) == 0, [b[1][:70] for b in bad][:2])
def in_scope(r):
    m, u, body = r
    if 'storage/v1' in u:
        return '/demo-videos/baek/' in u
    if m in ('GET', 'HEAD'):
        return 'baek' in u or 'limit' in u
    return '"key":"baek:' in body or '"key": "baek:' in body
chk('모든 kv_store·Storage 요청이 baek: 범위', all(in_scope(r) for r in reads) if reads else False,
    [(r[0], r[1][:70], r[2][:60]) for r in reads if not in_scope(r)][:2])
print('   (kv_store·Storage 요청 %d건)' % len(reads))

fails = [r for r in res if not r[1]]
print('\n==== %d/%d 통과 ====' % (len(res) - len(fails), len(res)))
sys.exit(1 if fails else 0)
