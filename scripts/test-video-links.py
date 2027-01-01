"""视频对照接入验收：不读取逐字稿正文，只检查内嵌元数据和页面链接。
按最新要求：时点只保留在每场开头“看原片”处，正文是纯文字（无链接、无时间），页面和内嵌数据都不带核对状态、可靠度、OCR 等说明。
用法：python -X utf8 test-video-links.py <页面HTML路径> [视频对照目录]"""
import csv, json, re, sys, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    page_path = Path(sys.argv[1])
    text = page_path.read_text(encoding='utf-8')
    m = re.search(r'<script type="application/json" id="data">(.*?)</script>', text, re.S)
    data = json.loads(m.group(1))
    vid = data['vid']
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else page_path.parents[1]/'交付/脱口秀大会第三季视频对照'
    def rows(name):
        with (folder/(name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))
    main_rows = rows('逐场对照表')
    acts = {r['文稿标识']:r for r in main_rows if r['国内版本类型']=='官方分集正片'}
    assert len(acts)==134 and acts.keys()==vid['acts'].keys()=={a['id'] for a in data['acts']}
    assert not re.search(r'C:[/\\]Users',text,re.I)
    expected = {}
    for aid,r in acts.items():
        expected[aid] = r['YouTube准确链接']+'&t='+str(int(float(r['YouTube起点秒'])))
        assert re.fullmatch(r'https://www[.]youtube[.]com/watch[?]v=[A-Za-z0-9_-]{11}&t=[0-9]+', expected[aid])
        assert not r['国内起点秒'] and not r['国内终点秒']
        assert vid['acts'][aid]['tx']==r['国内准确链接']
    assert expected['dahui-s3-e03-p01'].endswith('&t=2415')
    parts = rows('官方分期索引')
    assert len(parts)==12 and len(vid['eps'])==10
    print('[PASS] 134 场原片链接与 CSV 一致，无本地路径')
    # 内嵌数据只带链接和秒数，不带段首锚点时间；整个文件不含说明字样和原型说法（“可靠”“时长”等词会出现在台词里，所以只查完整短语）
    assert all(set(v)=={'y','s','e','tx','part','ep'} for v in vid['acts'].values()) and all('obs' not in x for eps in vid['eps'].values() for x in eps) and set(vid)=={'acts','eps'}
    assert not [w for w in ['时点按对照表','首末可见','可靠度','字幕轨','待核对','腾讯单场','OCR','截图估时','估时','vnote','时长约','样页','仅供本地试用'] if w in text]
    print('[PASS] 内嵌数据只有链接和秒数，页面不带核对状态、可靠度、OCR 等说明')
    META = r'对照表|首末可见|可靠|字幕轨|核对|OCR|估时|抽查'
    def mmss(s):   # 与页面 fmtSec 一致：分:秒，超过一小时为 时:分:秒
        m, sec = s//60, s%60
        return ('%d:%02d' % (m//60, m%60) if m>=60 else '%02d' % m)+':%02d' % sec
    url = 'file:///' + urllib.parse.quote(str(page_path).replace('\\', '/'))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel='chrome')
        page = browser.new_page(viewport=dict(width=360,height=800))
        requests = []
        page.on('request', lambda r: requests.append(r.url))
        page.goto(url + '#a=dahui-s3-e03-p01')
        page.wait_for_selector('#reader .video-box')
        assert page.locator('#reader .video-box a[target="_blank"]').count() >= 2
        yt = page.locator('#reader .video-box a').first.get_attribute('href')
        assert yt.endswith('watch?v=c6EOB0hZ8C4&t=2415')
        def check_page():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('a[href^="https"]:not([target="_blank"])').count()==0
            # 顶部站内面包屑在各个视图都在：乐咔喜剧 › 文字稿 › 本季，前两级同窗口回站内
            assert page.locator('.crumbs.site a').evaluate_all('els=>els.map(a=>[a.textContent,a.getAttribute("href"),a.getAttribute("target")])')==[['乐咔喜剧','/',None],['文字稿','/transcripts/',None]]
            if page.locator('.video-box').count():   # 隐藏区块里可能还留着上一页的框，逐个查
                assert all(not re.search(META, t) for t in page.locator('.video-box').all_inner_texts()) and page.locator('.video-box .vnote').count()==0
        for n in range(1,11):
            page.goto(url+'#e='+str(n))
            page.wait_for_selector(f'#results .elist [data-a^="dahui-s3-e{n:02}-"]')
            links=page.locator('#results .video-box a').evaluate_all('els=>els.map(a=>a.href)')
            assert links==[r[k] for r in parts if int(r['期'])==n for k in ('YouTube准确链接','腾讯视频准确链接')]
            cards=page.locator('.elist .act').evaluate_all('els=>els.map(e=>[e.dataset.a,e.querySelector("a.vmini").href])')
            assert dict(cards)=={aid:expected[aid] for aid,r in acts.items() if int(r['期'])==n}
            check_page()
        print('[PASS] 10 期 12 分集、134 场实际链接')
        for aid in ['dahui-s3-e03-p01','dahui-s3-e01-p09','dahui-s3-e01-p07']:
            page.goto(url+'#a='+aid)
            page.wait_for_function('href=>document.querySelector("#reader .video-box a")?.href===href',arg=expected[aid])
            box=page.locator('#reader .video-box')
            # 开头只有“看原片”+ 两个链接和该场起点：不带核对状态等说明，版本行及其备注也不再列出
            assert box.locator('a').all_inner_texts()==['YouTube '+mmss(int(float(acts[aid]['YouTube起点秒'])))+' 起','腾讯视频（本集）']
            assert box.locator('a').evaluate_all('els=>els.map(a=>a.href)')==[expected[aid],acts[aid]['国内准确链接']]
            assert box.evaluate('e=>e.querySelectorAll(":scope > *").length==1 && e.querySelector(".vline").querySelectorAll(":scope > *").length==3')
            assert not re.search(META,box.inner_text())
            # 正文是纯文字：台词行和段的直接子节点里没有任何链接（点段号展开的“本段标签”面板除外）；台词行里除高亮 <mark> 外没有别的元素
            assert page.locator('#reader .bit > a, #reader .ln a').count()==0
            assert page.evaluate('()=>[...document.querySelectorAll("#reader .ln")].every(l=>[...l.querySelectorAll("*")].every(e=>e.tagName==="MARK"))')
            assert page.evaluate('()=>[...document.querySelectorAll("#reader .bit")].every(b=>[...b.childNodes].filter(n=>!(n.classList&&["ln","binfo"].includes(n.classList[0]))).every(n=>/^\\s*(\\d+)?\\s*$/.test(n.textContent)))')
            print('[PASS]',aid,'开头只有原片链接和起点，正文纯文字、无链接，共',page.locator('#reader .bit').count(),'段')
            check_page()
        print('[PASS] 3 场阅读页')
        for route,selector in [('q=失眠','.res'),('p=何广智','.act')]:
            page.goto(url+'#'+route)
            page.wait_for_selector('#results '+selector+' a.vmini')
            check_page()
        page.goto(url + '#z=dahui-s3')
        page.wait_for_selector('#results .video-box')
        box = page.locator('#results .video-box')
        assert box.inner_text().count('YouTube') == 12
        assert box.inner_text().count('腾讯视频') == 12
        print('[PASS] 季页看整期包含12个官方分集双平台链接')
        check_page()
        assert all(u.startswith('file://') for u in requests)
        print('[PASS] 手机无溢出，新标签，零外部请求')
        browser.close()

if __name__ == '__main__':
    main()
