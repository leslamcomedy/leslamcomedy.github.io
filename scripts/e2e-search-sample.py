# -*- coding: utf-8 -*-
"""用 Playwright（Chrome 渠道）以 file:// 直接打开样页，模拟真实点击并检查。脚本不含文稿内容。

用法：python -X utf8 e2e-search-sample.py <样页HTML路径> <截图输出目录>
"""
import sys, os, re, urllib.parse, time
from playwright.sync_api import sync_playwright

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print('[%s] %s %s' % ('PASS' if ok else 'FAIL', name, ('| ' + detail) if detail else ''))


def dbg(page):
    return page.evaluate('() => window.__T')


def wait_dbg(page, expr):
    page.wait_for_function('() => window.__T && (' + expr + ')', timeout=5000)


def no_overflow(page):
    return page.evaluate('() => [document.documentElement.scrollWidth, window.innerWidth, document.documentElement.scrollHeight]')


def main():
    page_path, shots = sys.argv[1], sys.argv[2]
    os.makedirs(shots, exist_ok=True)
    url = 'file:///' + urllib.parse.quote(page_path.replace('\\', '/'))
    unq = urllib.parse.unquote
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, channel='chrome')
        # ---------------- 桌面 ----------------
        ctx = b.new_context(viewport={'width': 1280, 'height': 900}, color_scheme='dark')
        page = ctx.new_page()
        errors, reqs = [], []
        page.on('request', lambda r: reqs.append(r.url))
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        t = time.time()
        page.goto(url)
        page.wait_for_selector('#q1')
        load_ms = round((time.time() - t) * 1000)
        wait_dbg(page, "window.__T.view === 'home'")
        check('打开（file://）首页', page.evaluate("() => document.body.classList.contains('home')"), '载入约 %d ms' % load_ms)
        check('首页只加载自身文件、无外部请求', all(r.startswith('file://') for r in reqs), str([r for r in reqs if not r.startswith('file://')][:3]))
        check('首页示例可见', page.locator('.ex .q').count() == 6 and page.locator('.ex .q').first.is_visible())
        check('首页入口：节目 / 演员 / 全部期 / 按期', page.locator('a[href="#s=dahui"]').count() >= 1 and page.locator('a[href="#actors"]').count() >= 1 and page.locator('a[href="#z=dahui-s3"]').count() >= 1 and page.locator('.nav a[href^="#e="]').count() == 10)
        site = page.locator('.crumbs.site')
        check('顶部站内面包屑：乐咔喜剧 › 文字稿 › 脱口秀大会 第3季（前两级回站内）', site.is_visible() and site.locator('a').all_inner_texts() == ['乐咔喜剧', '文字稿'] and site.locator('a').evaluate_all('els=>els.map(a=>a.getAttribute("href"))') == ['/', '/transcripts/'] and site.locator('b').inner_text() == '脱口秀大会 第3季', site.inner_text())
        cloud = page.locator('#actors-home .q')
        cnts = page.evaluate("() => [...document.querySelectorAll('#actors-home .q .n')].map(e => +e.textContent)")
        check('首页演员入口：60 位按场次数排序', cloud.count() == 60 and cnts == sorted(cnts, reverse=True), '前几位：' + ','.join(page.evaluate("() => [...document.querySelectorAll('#actors-home .q')].slice(0,4).map(e => e.textContent)")[:4]))
        page.screenshot(path=os.path.join(shots, 'd-home.png'))

        # 原话搜索
        page.fill('#q1', '小黄车')
        page.press('#q1', 'Enter')
        wait_dbg(page, "window.__T.query === '小黄车' && window.__T.view === 'bits'")
        d = dbg(page)
        check('输入原话回车 → 结果', d['view'] == 'bits' and d['results'] == 2, str(d))
        check('结果里命中词高亮', page.locator('.res mark').count() >= 1 and '小黄车' in page.locator('.res mark').first.inner_text())
        check('顶栏搜索框同步显示查询', page.input_value('#q2') == '小黄车')
        check('结果卡里的演员名是链接', page.locator('.res a.pn[data-act=actor]').count() == 2)
        page.screenshot(path=os.path.join(shots, 'd-results.png'))
        # 点结果 → 阅读页定位
        page.locator('.res').nth(1).click()
        page.wait_for_selector('.bit.target')
        d = dbg(page)
        rect = page.evaluate("() => { const r = document.querySelector('.bit.target').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), window.innerHeight, Math.round(window.scrollY)] }")
        check('点结果 → 打开该场并定位到该段子', d['view'] == 'reader' and d['bit'] == 4 and d['bits'] == 9 and d['act'] == 'dahui-s3-e03-p01', str(d))
        check('定位的段子在视口内', 0 <= rect[0] and rect[1] <= rect[2], 'top=%d bottom=%d vh=%d scrollY=%d' % tuple(rect))
        check('阅读页能读完整场（9 段全部渲染）', page.locator('#reader .bit').count() == 9 and page.locator('#reader .ln').count() > 20)
        check('阅读页正文高亮命中词', page.locator('#reader .txt mark').count() >= 1)
        check('阅读页正文只有文字：台词里没有任何链接，时间只出现在开头“看原片”处', page.locator('#reader .bit > a, #reader .ln a').count() == 0 and re.fullmatch(r'看原片\nYouTube \d+:\d+(:\d+)? 起\n腾讯视频（本集）', page.locator('#reader .video-box').inner_text()) is not None, page.locator('#reader .video-box').inner_text().replace('\n', ' / '))
        crumbs = page.evaluate("() => [...document.querySelectorAll('#reader .crumbs a')].map(a => a.getAttribute('href'))")
        check('阅读页面包屑：节目 › 季 › 期 › 演员', unq(' '.join(crumbs)) == '#home #s=dahui #z=dahui-s3 #e=3 #p=何广智', unq(' '.join(crumbs)))
        page.screenshot(path=os.path.join(shots, 'd-reader.png'))
        # 返回结果
        page.locator('[data-act=back]').first.click()
        wait_dbg(page, "window.__T.view === 'bits'")
        d = dbg(page)
        check('返回结果：结果还在', d['view'] == 'bits' and d['results'] == 2 and page.locator('.res').count() == 2, str(d))
        # 浏览器后退/前进
        page.go_back()
        page.wait_for_selector('.bit.target')
        check('浏览器后退 → 回到阅读页', dbg(page)['view'] == 'reader')
        page.go_forward()
        wait_dbg(page, "window.__T.view === 'bits'")
        check('浏览器前进 → 回到结果', dbg(page)['view'] == 'bits')

        # 大结果集 + 显示更多
        page.fill('#q2', '钱')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.query === '钱' && window.__T.view === 'bits'")
        n0 = dbg(page)['results']
        shown0 = page.locator('.res').count()
        page.locator('#more').click()
        shown1 = page.locator('.res').count()
        check('显示更多', shown0 == 40 and shown1 == min(80, n0), '总 %d，先 %d 后 %d' % (n0, shown0, shown1))
        # 期数筛选
        page.locator('.chip[data-act=e][data-v="3"]').click()
        wait_dbg(page, "window.__T.ep === 3")
        eps = set(page.evaluate("() => [...document.querySelectorAll('.res .rh .ep')].map(e => e.textContent)"))
        d = dbg(page)
        check('按期数收窄', d['ep'] == 3 and d['results'] < n0 and all(x.startswith('第3期') for x in eps), '%d → %d，卡片期数=%s' % (n0, d['results'], sorted(eps)))
        chip_txt = page.locator('.chip[data-act=e][data-v="10"]').inner_text()
        check('期数筛选条按当前结果计数', '第10期' in chip_txt, chip_txt)
        # 演员下拉
        opts = page.evaluate("() => [...document.querySelectorAll('select[data-act=psel] option')].map(o => o.value).filter(Boolean)")
        page.select_option('select[data-act=psel]', opts[0])
        wait_dbg(page, "window.__T.people.length === 1")
        d = dbg(page)
        pnames = set(page.evaluate("() => [...document.querySelectorAll('.res .rh .pn')].map(e => e.textContent)"))
        check('按演员下拉收窄', d['people'] == [opts[0]] and pnames == {opts[0]}, '演员=%s，卡片演员=%s，结果 %d' % (d['people'], sorted(pnames), d['results']))
        check('已选筛选以标签显示', '演员：' in page.locator('.active').inner_text() and '第3期' in page.locator('.active').inner_text())
        # 主题下拉
        copts = page.evaluate("() => [...document.querySelectorAll('select[data-act=csel] option')].map(o => o.value).filter(Boolean)")
        page.select_option('select[data-act=csel]', copts[0])
        wait_dbg(page, "window.__T.cat !== ''")
        d = dbg(page)
        check('按主题下拉收窄', d['cat'] == copts[0] and d['results'] > 0, '主题=%s，结果 %d' % (d['cat'], d['results']))
        page.screenshot(path=os.path.join(shots, 'd-results-filtered.png'))
        # 从筛选后的结果点进阅读页再返回：查询和筛选都还在
        page.locator('.res').first.click()
        page.wait_for_selector('.bit.target')
        page.locator('.fback').click()
        wait_dbg(page, "window.__T.view === 'bits'")
        d = dbg(page)
        check('筛选后点进阅读页再返回：查询和筛选还在', d['query'] == '钱' and d['ep'] == 3 and d['people'] == [opts[0]] and d['cat'] == copts[0] and page.locator('.res').count() == min(d['results'], 80), unq(page.evaluate('() => location.hash')))
        # 清除筛选
        page.locator('[data-act=clear]').click()
        wait_dbg(page, "window.__T.ep === 0 && window.__T.people.length === 0 && window.__T.cat === ''")
        d = dbg(page)
        check('清除筛选', d['people'] == [] and d['ep'] == 0 and d['cat'] == '' and d['results'] == n0, str(d))

        # 演员：别名 → 演员页（地址栏统一成本名）
        page.fill('#q2', '豪斯')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.view === 'actor'")
        d = dbg(page)
        check('别名“豪斯”→ House 演员页，地址栏为 #p=House', d['actor'] == 'House' and d['acts'] == 4 and unq(page.evaluate('() => location.hash')) == '#p=House', str(d))
        check('演员页写明本名和别名', '豪斯' in page.locator('#results .al').inner_text() and 'House' in page.locator('#results h2').inner_text())
        check('演员页显示全库/本页场次数', '全库共 7 场，本页含 4 场' in page.locator('#results .cnt').first.inner_text(), page.locator('#results .cnt').first.inner_text())
        check('演员页有搜索框', page.locator('#sf3').count() == 1 and 'House' in page.locator('#q3').get_attribute('placeholder'))
        page.screenshot(path=os.path.join(shots, 'd-actor.png'))
        page.go_back()
        wait_dbg(page, "window.__T.view === 'bits'")
        page.fill('#q2', 'House')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.view === 'actor'")
        check('本名“House”→ 同一地址 #p=House', unq(page.evaluate('() => location.hash')) == '#p=House' and dbg(page)['acts'] == 4)
        # 演员页里点场次 → 读全文；下一场
        page.locator('.act').first.click()
        page.wait_for_selector('#reader .bit')
        d = dbg(page)
        check('点场次 → 读全文', d['view'] == 'reader' and d['act'] == 'dahui-s3-e01-p01' and d['bits'] == 20, str(d))
        page.locator('.rnav [data-act=open]:has-text("下一场")').first.click()
        wait_dbg(page, "window.__T.act === 'dahui-s3-e01-p02'")
        check('下一场', dbg(page)['act'] == 'dahui-s3-e01-p02', dbg(page)['act'])
        # 段号 → 本段标签；分段概括跳转
        page.locator('.bn').nth(2).click()
        check('点段号展开本段标签', page.evaluate("() => document.querySelectorAll('.bit')[2].classList.contains('openn') && document.querySelectorAll('.bit')[2].querySelector('.binfo').offsetHeight > 0"))
        page.locator('summary').click()
        page.wait_for_timeout(50)
        page.locator('[data-act=jump][data-b="5"]').click()
        page.wait_for_timeout(50)
        rect = page.evaluate("() => { const r = document.querySelector('.bit[data-b=\"5\"]').getBoundingClientRect(); return Math.round(r.top) }")
        check('分段概括点击跳到对应段子', 0 <= rect <= 900, 'top=%d' % rect)
        page.screenshot(path=os.path.join(shots, 'd-reader-jump.png'))
        # 从演员页进入阅读页，再“返回结果”→ 回到演员页
        page.locator('.fback').click()
        wait_dbg(page, "window.__T.view === 'actor'")
        check('演员页 → 阅读页 → 返回结果：回到演员页', dbg(page)['actor'] == 'House' and page.locator('#results .act').count() == 4, unq(page.evaluate('() => location.hash')))

        # 结果卡里点演员名 → 演员页 → 页内搜索限定在该演员（顶栏搜索框会沿用演员筛选，所以先回首页）
        page.locator('#brand').click(); wait_dbg(page, "window.__T.view === 'home'")
        page.fill('#q1', '小黄车')
        page.press('#q1', 'Enter')
        wait_dbg(page, "window.__T.view === 'bits'")
        page.locator('.res a.pn[data-p=何广智]').first.click()
        wait_dbg(page, "window.__T.view === 'actor' && window.__T.actor === '何广智'")
        d = dbg(page)
        check('点结果卡演员名 → 何广智演员页（4 场）', d['actor'] == '何广智' and d['acts'] == 4 and d['cards'] == 4 and unq(page.evaluate('() => location.hash')) == '#p=何广智', str(d))
        check('何广智页：别名、全库 31 场本页 4 场', '广智' in page.locator('#results .al').inner_text() and '全库共 31 场，本页含 4 场' in page.locator('#results .cnt').first.inner_text(), page.locator('#results .cnt').first.inner_text())
        acts_eps = page.evaluate("() => [...document.querySelectorAll('#results .act .ep')].map(e => e.textContent)")
        eps_sorted = [int(x[1:x.index('期')]) for x in acts_eps]
        check('何广智页 4 场按期排列，带摘要和段数', len(acts_eps) == 4 and eps_sorted == sorted(eps_sorted) and page.locator('#results .act .sm').count() == 4 and all('段' in x for x in acts_eps), str(acts_eps))
        page.screenshot(path=os.path.join(shots, 'd-actor-he.png'))
        page.fill('#q3', '钱')
        page.press('#q3', 'Enter')
        wait_dbg(page, "window.__T.view === 'bits' && window.__T.query === '钱'")
        pnames = set(page.evaluate("() => [...document.querySelectorAll('.res .rh .pn')].map(e => e.textContent)"))
        d = dbg(page)
        check('演员页内搜索限定在该演员的场次', d['people'] == ['何广智'] and pnames == {'何广智'} and d['results'] == 12, '结果 %d，演员=%s' % (d['results'], sorted(pnames)))
        page.go_back()
        wait_dbg(page, "window.__T.view === 'actor'")

        # 面包屑：每一级都可点
        page.locator('#results .act').first.click()
        page.wait_for_selector('#reader .bit')
        page.locator('#reader .crumbs a[href^="#p="]').click()
        wait_dbg(page, "window.__T.view === 'actor'")
        check('面包屑·演员 → 演员页', dbg(page)['actor'] == '何广智')
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.locator('#reader .crumbs a[href^="#e="]').click()
        wait_dbg(page, "window.__T.view === 'episode'")
        d = dbg(page)
        check('面包屑·期 → 期页（场次正确）', d['ep'] == 2 and d['acts'] == 24 and d['cards'] == 24, str(d))
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.locator('#reader .crumbs a[href^="#z="]').click()
        wait_dbg(page, "window.__T.view === 'season'")
        d = dbg(page)
        check('面包屑·季 → 季页（10 期，各期场次数）', d['eps'] == 10 and d['epActs'] == '27,24,11,10,11,10,10,9,11,11', str(d))
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.locator('#reader .crumbs a[href^="#s="]').click()
        wait_dbg(page, "window.__T.view === 'show'")
        d = dbg(page)
        check('面包屑·节目 → 节目页（季与索引一致，只有第3季可点）', d['seasons'] == '第1季,第2季,第3季,第4季,第5季' and d['clickable'] == 1 and d['off'] == 4 and d['included'] == 'dahui-s3' and page.locator('#results .sitem').first.get_attribute('href') == '#z=dahui-s3' and page.locator('#results .off .bd').all_inner_texts() == ['本页未包含'] * 4, str(d))
        page.screenshot(path=os.path.join(shots, 'd-show.png'))
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.locator('#reader .crumbs a[href="#home"]').click()
        wait_dbg(page, "window.__T.view === 'home'")
        check('面包屑·首页 → 首页', page.evaluate("() => document.body.classList.contains('home')"))
        # 浏览器历史：首页 → 后退回阅读页 → 前进回首页；从阅读页再后退回到打开它的演员页
        page.go_back(); page.wait_for_selector('#reader .bit')
        check('首页后退 → 阅读页', dbg(page)['view'] == 'reader')
        page.go_forward(); wait_dbg(page, "window.__T.view === 'home'")
        check('再前进 → 首页', dbg(page)['view'] == 'home')
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.go_back(); wait_dbg(page, "window.__T.view === 'actor'")
        check('阅读页后退 → 打开它的演员页', dbg(page)['actor'] == '何广智')
        page.go_forward(); page.wait_for_selector('#reader .bit')
        page.go_forward(); wait_dbg(page, "window.__T.view === 'home'")
        check('前进两步 → 阅读页 → 首页', dbg(page)['view'] == 'home')

        # 节目页 → 季页 → 期页 → 阅读页（此时已在首页）
        wait_dbg(page, "window.__T.view === 'home'")
        page.locator('.nav a[href="#s=dahui"]').click()
        wait_dbg(page, "window.__T.view === 'show'")
        page.screenshot(path=os.path.join(shots, 'd-show.png'))
        page.locator('#results .sitem').click()
        wait_dbg(page, "window.__T.view === 'season'")
        check('节目页点第3季 → 季页 10 期', dbg(page)['eps'] == 10 and page.locator('#results .sitem').count() == 10)
        page.screenshot(path=os.path.join(shots, 'd-season.png'))
        page.locator('#results .sitem[href="#e=3"]').click()
        wait_dbg(page, "window.__T.view === 'episode' && window.__T.ep === 3")
        d = dbg(page)
        check('季页点第3期 → 期页 11 场，按出场顺序', d['acts'] == 11 and d['cards'] == 11 and d['order'].startswith('1:何广智,2:吴星辰,3:周奇墨'), str(d))
        check('期页里的演员名是链接', page.locator('#results .act a.pn[data-act=actor]').count() == 11)
        mini = page.locator('#results .act a.vmini').all_inner_texts()
        check('期页卡片的「▶ 原片」只是链接，不带时长', len(mini) == 11 and set(mini) == {'▶ 原片'}, str(sorted(set(mini))))
        page.screenshot(path=os.path.join(shots, 'd-episode.png'))
        page.locator('#results .act').nth(0).click()
        page.wait_for_selector('#reader .bit')
        check('期页点场次 → 阅读页', dbg(page)['act'] == 'dahui-s3-e03-p01')
        page.locator('.fback').click()
        wait_dbg(page, "window.__T.view === 'episode'")
        check('阅读页返回结果 → 期页（11 场还在）', dbg(page)['ep'] == 3 and page.locator('#results .act').count() == 11 and unq(page.evaluate('() => location.hash')) == '#e=3')
        page.locator('#results .act a.pn[data-p=何广智]').first.click()
        wait_dbg(page, "window.__T.view === 'actor'")
        check('期页点演员名 → 演员页', dbg(page)['actor'] == '何广智')
        # 历史：季 › 期(1) › 阅读页 › 期(2，“返回结果”是新的一步) › 演员；逐级后退到季页，再前进到期页
        page.go_back(); wait_dbg(page, "window.__T.view === 'episode'")
        page.go_back(); page.wait_for_selector('#reader .bit')
        page.go_back(); wait_dbg(page, "window.__T.view === 'episode'")
        page.go_back(); wait_dbg(page, "window.__T.view === 'season'")
        check('演员 › 期 › 阅读页 › 期 › 季：后退逐级正常', dbg(page)['view'] == 'season' and page.locator('#results .sitem').count() == 10)
        page.go_forward(); wait_dbg(page, "window.__T.view === 'episode'")
        check('季 › 期：前进正常', dbg(page)['view'] == 'episode' and page.locator('#results .act').count() == 11)
        # 演员列表页
        page.goto(url + '#actors')
        wait_dbg(page, "window.__T.view === 'actors'")
        d = dbg(page)
        check('直接打开 #actors：60 位按场次数排序', d['actors'] == 60 and d['top'].startswith('呼兰:7,王建国:7'), str(d))
        page.locator('#results .q', has_text='杨笠').first.click()
        wait_dbg(page, "window.__T.view === 'actor'")
        check('演员列表点名字 → 演员页', dbg(page)['actor'] == '杨笠' and dbg(page)['acts'] == 5)

        # 名字的一部分 → 提示：从首页起（演员页的明确筛选会沿用），先查“House 纸尿裤”（House 是查询词推出的演员条件），换查询“王”后 House 不残留
        page.locator('#brand').click(); wait_dbg(page, "window.__T.view === 'home'")
        page.fill('#q1', 'House 纸尿裤')
        page.press('#q1', 'Enter')
        wait_dbg(page, "window.__T.query === 'House 纸尿裤' && window.__T.view === 'bits'")
        page.fill('#q2', 'House 纸尿裤')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.query === 'House 纸尿裤' && window.__T.view === 'bits'")
        page.fill('#q2', '王')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.query === '王'")
        hint = page.locator('.hint').count()
        page.locator('.hint .chip').first.click()
        wait_dbg(page, "window.__T.view === 'actor'")
        d = dbg(page)
        check('输入“王”→ 提示可选演员，点后进入该演员页（上次查询推出的演员条件不残留）', hint >= 1 and len(d['people']) == 1 and d['query'] == '', str(d))
        # 空结果
        page.fill('#q2', 'zzzz不存在')
        page.press('#q2', 'Enter')
        wait_dbg(page, "window.__T.query === 'zzzz不存在'")
        page.wait_for_selector('.empty')
        check('无结果提示', page.locator('.empty').count() == 1)
        # 直接打开各页 hash
        for h, expr, name in [('#p=何广智', "window.__T.view==='actor' && window.__T.acts===4", '直接打开 #p=何广智'),
                              ('#p=%E8%B1%AA%E6%96%AF', "window.__T.view==='actor' && window.__T.actor==='House'", '直接打开 #p=豪斯（别名）→ House 页'),
                              ('#s=dahui', "window.__T.view==='show'", '直接打开 #s=dahui'),
                              ('#z=dahui-s3', "window.__T.view==='season'", '直接打开 #z=dahui-s3'),
                              ('#e=10', "window.__T.view==='episode' && window.__T.acts===11", '直接打开 #e=10'),
                              ('#a=dahui-s3-e10-p01', "window.__T.view==='reader'", '直接打开 #a=… 阅读页'),
                              ('#actors', "window.__T.view==='actors'", '直接打开 #actors')]:
            page.goto(url + h); wait_dbg(page, expr)
            check(name, True, unq(page.evaluate('() => location.hash')))
        page.goto(url + '#p=%E8%B1%AA%E6%96%AF'); wait_dbg(page, "window.__T.view==='actor'")
        check('分享别名地址也会改写成 #p=House', unq(page.evaluate('() => location.hash')) == '#p=House')
        # 品牌 → 首页
        page.locator('#brand').click()
        wait_dbg(page, "window.__T.view === 'home'")
        check('点品牌回首页', page.evaluate("() => document.body.classList.contains('home')"))

        # ---------------- 手机 ----------------
        ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
        m = ctx2.new_page()
        m.on('pageerror', lambda e: errors.append(str(e)))
        m.goto(url)
        m.wait_for_selector('#q1'); wait_dbg(m, "window.__T.view === 'home'")
        sw = no_overflow(m)
        check('手机首页无横向溢出', sw[0] <= sw[1], 'scrollWidth=%d innerWidth=%d' % (sw[0], sw[1]))
        check('手机首页示例可见', m.locator('.ex .q').count() == 6 and m.locator('.ex .q').first.is_visible())
        m.screenshot(path=os.path.join(shots, 'm-home.png'))
        m.fill('#q1', '失眠')
        m.press('#q1', 'Enter')
        wait_dbg(m, "window.__T.query === '失眠'")
        m.wait_for_selector('.res')
        sw = no_overflow(m)
        check('手机结果页无横向溢出', sw[0] <= sw[1], 'scrollWidth=%d innerWidth=%d' % (sw[0], sw[1]))
        check('手机结果页顶栏搜索框可用', m.locator('#q2').is_visible() and m.locator('#q2').bounding_box()['width'] > 250)
        m.screenshot(path=os.path.join(shots, 'm-results.png'))
        m.locator('.res').first.tap()
        m.wait_for_selector('.bit.target')
        rect = m.evaluate("() => { const r = document.querySelector('.bit.target').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), window.innerHeight] }")
        sw = no_overflow(m)
        check('手机阅读页定位在视口内', 0 <= rect[0] and rect[1] <= rect[2] and sw[0] <= sw[1], 'top=%d bottom=%d vh=%d' % tuple(rect))
        check('手机阅读页面包屑可见可点', m.locator('#reader .crumbs a').count() == 5 and m.locator('#reader .crumbs a').last.is_visible())
        m.screenshot(path=os.path.join(shots, 'm-reader.png'))
        # 期数筛选在手机上可点
        m.locator('[data-act=back]').first.tap()
        wait_dbg(m, "window.__T.view === 'bits'")
        m.locator('.chip[data-act=e][data-v="1"]').tap()
        wait_dbg(m, "window.__T.ep === 1")
        check('手机上点期数筛选', dbg(m)['ep'] == 1 and dbg(m)['results'] == 1)
        m.screenshot(path=os.path.join(shots, 'm-results-filtered.png'))
        m.fill('#q2', '钱')
        m.press('#q2', 'Enter')
        wait_dbg(m, "window.__T.query === '钱' && window.__T.view === 'bits'")
        m.screenshot(path=os.path.join(shots, 'm-results-many.png'), full_page=False)
        sw = no_overflow(m)
        check('手机大量结果无横向溢出', sw[0] <= sw[1], 'scrollWidth=%d' % sw[0])
        m.locator('.res').first.tap()
        m.wait_for_selector('.bit.target')
        m.screenshot(path=os.path.join(shots, 'm-reader2.png'))
        # 手机：结果卡里点演员名 → 演员页 → 点场次 → 返回
        m.locator('.fback').tap(); wait_dbg(m, "window.__T.view === 'bits'")
        m.locator('.res a.pn').first.tap()
        wait_dbg(m, "window.__T.view === 'actor'")
        sw = no_overflow(m)
        name = dbg(m)['actor']
        check('手机：点结果卡演员名 → 演员页，无横向溢出', dbg(m)['acts'] > 0 and sw[0] <= sw[1], '演员=%s 场次=%d scrollWidth=%d' % (name, dbg(m)['acts'], sw[0]))
        m.screenshot(path=os.path.join(shots, 'm-actor.png'))
        m.locator('#results .act').first.tap()
        m.wait_for_selector('#reader .bit')
        m.locator('.fback').tap()
        wait_dbg(m, "window.__T.view === 'actor'")
        check('手机：演员页 → 阅读页 → 返回演员页', dbg(m)['actor'] == name)
        for h, expr, nm in [('#s=dahui', "window.__T.view==='show'", '节目页'), ('#z=dahui-s3', "window.__T.view==='season'", '季页'), ('#e=1', "window.__T.view==='episode'", '期页'), ('#actors', "window.__T.view==='actors'", '演员列表')]:
            m.goto(url + h); wait_dbg(m, expr)
            sw = no_overflow(m)
            check('手机%s无横向溢出' % nm, sw[0] <= sw[1], 'scrollWidth=%d' % sw[0])
            m.screenshot(path=os.path.join(shots, 'm-%s.png' % {'#s=dahui': 'show', '#z=dahui-s3': 'season', '#e=1': 'episode', '#actors': 'actors'}[h]))
        m.goto(url + '#e=1'); wait_dbg(m, "window.__T.view==='episode'")
        m.locator('#results .act a.pn').first.tap()
        wait_dbg(m, "window.__T.view === 'actor'")
        check('手机：期页点演员名 → 演员页', dbg(m)['view'] == 'actor')
        check('全程无 JS 报错', not errors, '; '.join(errors[:3]))
        b.close()
    ok = sum(1 for r in results if r[1])
    print('\n通过 %d / %d' % (ok, len(results)))
    print('截图目录：' + shots)


if __name__ == '__main__':
    main()
