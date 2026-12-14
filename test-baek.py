#!/usr/bin/env python3
"""백승국 님 전용 「악기 연습 수첩」 기능 검수 (목 Supabase 전용).

운영 Supabase(kv_store·Storage)는 **절대 건드리지 않는다** — 모든 요청은
mock_supabase.MockKV 로 브라우저 안에서만 도는 가짜 저장소로 바뀐다.

확인하는 것
- 첫 화면 제목·부제(백승국 선생님 반)
- 선생님 PIN 0389 진입(예전 2561 은 거부)
- 학생 등록 → 오늘 연습 도장 3번 → 요일 도장 → 질문 → 선생님 답변
- 평가 도장 → 반 일정 수정 → 반 옮기기 → 내보내기
- 저장되는 모든 키가 baek: 로 시작(목사님 키 c:* 0건), localStorage 도 baek_
- 360px 세로 화면 가로 넘침 0, 스크린샷

    LD_LIBRARY_PATH=/workspace/.chromium-libs/root/usr/lib/x86_64-linux-gnu python3 test-baek.py
"""
import json, os, re, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from mock_supabase import MockKV
from entry_pin_util import pass_entry, pass_entry_any

BASE = os.path.dirname(os.path.abspath(__file__))
URL = 'file://' + os.path.join(BASE, 'index.html')
SHOTS = os.path.join(BASE, 'shots')
os.makedirs(SHOTS, exist_ok=True)

KST = datetime.timezone(datetime.timedelta(hours=9))
today = datetime.datetime.now(KST).date().isoformat()
# 2026-12-14부터 질문·답변은 그 주의 월요일 날짜를 붙인 주간 키에 저장된다
week = (datetime.datetime.now(KST).date() - datetime.timedelta(days=datetime.datetime.now(KST).date().weekday())).isoformat()

res = []


def chk(name, cond, detail=''):
    res.append((name, bool(cond), str(detail)))
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(detail) if detail != '' else ''))


SEED = {
    'baek:c:A:stu:0:name': '김하늘',
    'baek:c:A:stu:0:phone': '01011112222',
    'baek:c:A:stu:1:name': '박서준',
    'baek:c:A:stu:1:phone': '01033334444',
    'baek:c:C:stu:0:name': '최민준',
    'baek:c:C:stu:0:phone': '01077778888',
}

with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
                         locale='ko-KR', timezone_id='Asia/Seoul')
    pg = ctx.new_page()
    kv = MockKV(SEED)
    kv.install(pg)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)

    # ── 1. 첫 화면 ────────────────────────────────────────────────
    pg.goto(URL)
    pg.wait_for_timeout(1200)
    chk('첫 화면 제목 「악기 연습 수첩」', pg.locator('.ltitle').inner_text().strip().endswith('악기 연습 수첩'),
        pg.locator('.ltitle').inner_text().strip())
    chk('첫 화면 부제에 백승국 선생님 반', '백승국 선생님 반' in pg.locator('.leyebrow').inner_text(),
        pg.locator('.leyebrow').inner_text())
    chk('반 칩에 인원 표시(A반 2명)', '2명' in pg.locator('#lRegClassBar .cls-chip[data-cls="A"]').inner_text(),
        pg.locator('#lRegClassBar .cls-chip[data-cls="A"]').inner_text().replace('\n', ' '))
    chk('세로 360px 가로 넘침 없음(입장)',
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth') <= 0,
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    pg.screenshot(path=os.path.join(SHOTS, 'baek-01-landing-360.png'), full_page=True)

    # ── 2. 선생님 PIN ─────────────────────────────────────────────
    pg.click('#lGoTeacher')
    pg.fill('#lTPin', '2561')
    pg.click('#lTOk')
    pg.wait_for_timeout(300)
    chk('예전 PIN 2561 거부', pg.locator('#lTErr').is_visible(), pg.locator('#lTErr').inner_text())
    pg.fill('#lTPin', '0389')
    pg.click('#lTOk')
    pg.wait_for_selector('#sheetEl:not([hidden])', timeout=6000)
    pg.wait_for_timeout(800)
    chk('PIN 0389 로 선생님 입장', pg.locator('#whoName').inner_text().startswith('선생님'),
        pg.locator('#whoName').inner_text())
    chk('앱 안 부제에 백승국 선생님 반', '백승국 선생님 반' in pg.locator('.sheet .eyebrow').first.inner_text(),
        pg.locator('.sheet .eyebrow').first.inner_text())
    chk('선생님 화면에 등록 학생 2명', pg.locator('.card[data-i="0"]').count() == 1 and
        pg.locator('.card[data-i="1"]').count() == 1)
    pg.screenshot(path=os.path.join(SHOTS, 'baek-02-teacher-360.png'), full_page=True)

    # ── 3. 학생 등록 ─────────────────────────────────────────────
    pg.click('#changeMe')
    pg.wait_for_timeout(400)
    pg.click('#lGoReg'); pass_entry_any(pg)
    pg.fill('#lRegName', '이서연')
    pg.fill('#lRegPhone', '01055556666')
    pg.click('#lRegOk')
    pg.wait_for_selector('#sheetEl:not([hidden])', timeout=8000)
    pg.wait_for_timeout(700)
    chk('학생 등록 → baek:c:A:stu:2:name', kv.value('baek:c:A:stu:2:name') == '이서연',
        kv.value('baek:c:A:stu:2:name'))
    chk('학생 등록 → baek:c:A:stu:2:phone', (kv.value('baek:c:A:stu:2:phone') or '').endswith('55556666'),
        kv.value('baek:c:A:stu:2:phone'))
    chk('등록해도 기존 학생 이름 그대로', kv.value('baek:c:A:stu:0:name') == '김하늘',
        kv.value('baek:c:A:stu:0:name'))

    # ── 4. 오늘 연습 도장 (2번까지 찍힌 상태에서 3번째) ───────────
    kv.set('baek:c:A:cnt:2:%s' % today, '2')
    kv.set('baek:c:A:cntTime:2:%s' % today, str(int((time.time() - 7200) * 1000)))
    pg.reload()
    pg.wait_for_timeout(1500)
    if pg.locator('#lGoTeacher').is_visible():   # 새로고침 뒤 입장 화면이면 자동 입장 확인
        pass
    me = pg.locator('.card.me')
    chk('새로고침해도 학생으로 자동 입장', me.count() == 1, pg.locator('#whoName').inner_text())
    me.locator('.pstamp[data-k="3"]').click()
    pg.wait_for_timeout(900)
    chk('도장 3번 → baek:c:A:cnt:2:%s = 3' % today, kv.value('baek:c:A:cnt:2:%s' % today) == '3',
        kv.value('baek:c:A:cnt:2:%s' % today))
    chk('도장 3번 → 요일 도장 baek:c:A:tick:2:%s' % today, bool(kv.value('baek:c:A:tick:2:%s' % today)),
        kv.value('baek:c:A:tick:2:%s' % today))
    chk('목표(3번)를 채우면 그날 도장 완료 안내', '완료' in pg.locator('.prac-hint').inner_text(),
        pg.locator('.prac-hint').inner_text()[:80])

    # ── 5. 질문하기 ───────────────────────────────────────────────
    me.locator('.qa-ask').click()
    pg.wait_for_timeout(300)
    me.locator('#qaIn2').fill('코드 전환이 잘 안 돼요. 어떻게 연습하면 좋을까요?')
    me.locator('button', has_text='질문 보내기').click()
    pg.wait_for_timeout(900)
    chk('학생 질문 저장', '코드 전환' in (kv.value('baek:c:A:stu:2:q:%s' % week) or ''),
        kv.value('baek:c:A:stu:2:q:%s' % week))
    chk('localStorage 키도 baek_ 로 분리',
        pg.evaluate("() => Object.keys(localStorage).filter(k => k.indexOf('guitar_') === 0).length") == 0,
        pg.evaluate('() => Object.keys(localStorage)'))
    chk('localStorage 에 baek_guitar_last_role',
        pg.evaluate("() => !!localStorage.getItem('baek_guitar_last_role')"),
        pg.evaluate("() => localStorage.getItem('baek_guitar_last_role')"))

    # ── 6. 선생님: 답변·평가·일정·반 옮기기 ──────────────────────
    pg.click('#changeMe')
    pg.wait_for_timeout(400)
    pg.click('#lGoTeacher')
    pg.fill('#lTPin', '0389')
    pg.click('#lTOk')
    pg.wait_for_selector('#sheetEl:not([hidden])', timeout=6000)
    pg.wait_for_timeout(900)
    c2 = pg.locator('.card[data-i="2"]')
    c2.locator('.qa-mini.ans-add').click()
    pg.wait_for_timeout(300)
    c2.locator('#qaAnsIn2').fill('메트로놈 60에 맞춰 한 마디씩 천천히 바꿔 보세요.')
    c2.locator('#qaAnsSave2').click()
    pg.wait_for_timeout(900)
    chk('선생님 답변 저장', '메트로놈' in (kv.value('baek:c:A:stu:2:a:%s' % week) or ''),
        kv.value('baek:c:A:stu:2:a:%s' % week))

    c2.locator('.eval-btn').click()
    pg.wait_for_timeout(500)
    pg.locator('#evalGrid .ebadge').first.click()
    pg.wait_for_timeout(200)
    pg.locator('#evalSave').click()
    pg.wait_for_timeout(900)
    evalkeys = {k: v['value'] for k, v in kv.rows.items() if re.match(r'^baek:c:A:eval:2:\d{4}-\d\d-\d\d:badge$', k)}
    chk('평가 도장 저장(baek:c:A:eval:2:…)', len(evalkeys) == 1, evalkeys)

    pg.click('#weekSchedBtn')
    pg.wait_for_timeout(500)
    pg.locator('#schedDays .dchip', has_text='수').click()
    pg.fill('#schedStart', '19:00')
    pg.fill('#schedEnd', '20:30')
    pg.locator('#schedSave').click()
    pg.wait_for_timeout(900)
    sch = kv.value('baek:c:A:sched')
    chk('반 일정 저장(baek:c:A:sched)', bool(sch) and '19:00' in sch and '20:30' in sch, sch)
    chk('일정이 화면에 반영', '7:00' in pg.locator('#weekSub').inner_text() and '8:30' in pg.locator('#weekSub').inner_text(),
        pg.locator('#weekSub').inner_text())

    c2.locator('.move-btn').click()
    pg.wait_for_timeout(1200)
    pg.locator('.mlcs[data-cls="B"]').click()
    pg.wait_for_timeout(300)
    pg.locator('#moveOk').click()
    pg.wait_for_timeout(2000)
    chk('반 옮기기 → baek:c:B:stu:0:name', kv.value('baek:c:B:stu:0:name') == '이서연',
        kv.value('baek:c:B:stu:0:name'))
    chk('반 옮기기 → 원래 자리 이름 삭제', kv.value('baek:c:A:stu:2:name') is None,
        kv.value('baek:c:A:stu:2:name'))
    chk('반 옮기기 → 도장도 함께 이동', bool(kv.value('baek:c:B:tick:0:%s' % today)),
        kv.value('baek:c:B:tick:0:%s' % today))

    # ── 7. 내보내기 (C반) ────────────────────────────────────────
    pg.locator('#classBar .cls-chip[data-cls="C"]').click()
    pg.wait_for_timeout(1200)
    cc = pg.locator('.card[data-i="0"]')
    ex = cc.locator('.phone-reset')
    ex.click()
    pg.wait_for_selector('#expModal:not([hidden])', timeout=8000)
    pg.wait_for_timeout(200)
    chk('내보내기 확인 창(취소·내보내기)',
        pg.inner_text('#expCancel') == '취소' and pg.inner_text('#expOk') == '내보내기')
    pg.click('#expOk')
    pg.wait_for_timeout(1600)
    chk('내보내기 → baek:c:C:stu:0:name 삭제', kv.value('baek:c:C:stu:0:name') is None,
        kv.value('baek:c:C:stu:0:name'))

    # ── 8. 키 이름 공간 전수 확인 ────────────────────────────────
    bad = [k for k in kv.rows if not k.startswith('baek:')]
    chk('저장된 모든 키가 baek: 로 시작', len(bad) == 0, bad[:5])
    chk('목사님 키(c:*) 0건', len([k for k in kv.rows if k.startswith('c:')]) == 0,
        [k for k in kv.rows if k.startswith('c:')][:5])
    chk('teacher:pin 키 없음(기본값만)',
        all(not k.startswith('teacher:') for k in kv.rows), [k for k in kv.rows if k.startswith('teacher:')])
    chk('baek: 외 접두사 키 0건',
        len([k for k in kv.rows if re.match(r'^baek:(?!c:|teacher:)', k)]) == 0,
        [k for k in kv.rows if re.match(r'^baek:(?!c:|teacher:)', k)][:5])

    # ── 9. 선생님 모드 스크린샷 ─────────────────────────────────
    pg.locator('#classBar .cls-chip[data-cls="A"]').click()
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(SHOTS, 'baek-03-teacher-360.png'), full_page=True)
    chk('세로 360px 가로 넘침 없음(선생님)',
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth') <= 0,
        pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
    chk('JS 오류 없음', len(errs) == 0, errs[:3])

    br.close()

fails = [r for r in res if not r[1]]
print('\n==== %d/%d 통과 ====' % (len(res) - len(fails), len(res)))
sys.exit(1 if fails else 0)
