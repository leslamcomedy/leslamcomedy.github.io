# -*- coding: utf-8 -*-
"""无头 Chrome 打开样页（file://）并验证搜索交互。脚本不含文稿内容。

用法：python -I -X utf8 test-search-sample.py <样页HTML路径> [chrome路径]
"""
import sys, os, re, json, html, subprocess, urllib.parse, time

CH_DEFAULT = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


def main():
    page = sys.argv[1]
    ch = sys.argv[2] if len(sys.argv) > 2 else CH_DEFAULT
    url = 'file:///' + urllib.parse.quote(page.replace('\\', '/'))

    def open_(hash_='', budget=4000, extra=()):
        full = url + ('#' + hash_ if hash_ else '')
        t = time.time()
        r = subprocess.run([ch, '--headless=new', '--disable-gpu', '--window-size=1280,900',
                            '--virtual-time-budget=%d' % budget, '--dump-dom', *extra, full],
                           capture_output=True, timeout=120)
        return r.stdout.decode('utf8', 'replace'), time.time() - t

    def info(d):
        m = re.search(r'id="debug"[^>]*>(.*?)</script>', d, re.S)
        return json.loads(html.unescape(m.group(1))) if m else {}
    q = urllib.parse.quote
    tests = [
        # (名称, hash, 期望函数, 说明)
        ('原话·精确', 'q=' + q('图我的小黄车押金'), lambda i: i.get('view') == 'bits' and i['textHits'] >= 1 and i['topicHits'] == 0 and i['first'] == 'dahui-s3-e03-p01#4', '全部为原文命中，首条为何广智第3期第1场第4段'),
        ('原话·少打标点', 'q=' + q('久等了李先生'), lambda i: i['textHits'] >= 1 and i['first'] == 'dahui-s3-e01-p01#7', '“久等了，李先生”去掉逗号仍能对上（忽略标点）'),
        ('原话·带标点', 'q=' + q('久等了，李先生'), lambda i: i['textHits'] >= 1 and i['first'] == 'dahui-s3-e01-p01#7', '原句含逗号'),
        ('原话·多词', 'q=' + q('小黄车 押金'), lambda i: i['textHits'] >= 1 and i['first'] == 'dahui-s3-e03-p01#4', '空格分开的两个词都要出现'),
        ('主题·失眠', 'q=' + q('失眠'), lambda i: i['view'] == 'bits' and i['textHits'] == 0 and i['topicHits'] == 1 and i['first'] == 'dahui-s3-e01-p04#6', '原句没有“失眠”，靠概括命中'),
        ('主题·搓澡师傅', 'q=' + q('搓澡师傅'), lambda i: i['textHits'] == 0 and i['topicHits'] == 2 and i['first'].startswith('dahui-s3-e01-p06#'), '靠关键词命中呼兰两段'),
        ('主题·自嘲', 'q=' + q('自嘲'), lambda i: i['textHits'] == 1 and i['topicHits'] == 9, '原文 1 条排在前，主题相关 9 条在后'),
        # 演员：只写一个本名/别名时进入演员页，地址栏统一成 #p=本名（本次改版：原来是结果页里的场次列表）
        ('演员·别名 豪斯', 'q=' + q('豪斯'), lambda i: i.get('view') == 'actor' and i['people'] == ['House'] and i['acts'] == 4 and i['results'] > 0 and i['hash'] == '#p=House', '别名命中 House，4 场，进入演员页，地址栏为 #p=House'),
        ('演员·别名 广智', 'q=' + q('广智'), lambda i: i['view'] == 'actor' and i['people'] == ['何广智'] and i['acts'] == 4 and i['hash'] == '#p=何广智', '别名命中何广智，4 场，进入演员页'),
        ('演员·别名 杨磊', 'q=' + q('杨磊'), lambda i: i['view'] == 'actor' and i['people'] == ['Rock'] and i['acts'] == 4 and i['hash'] == '#p=Rock', '别名命中 Rock，4 场，进入演员页'),
        ('演员·本名 呼兰', 'q=' + q('呼兰'), lambda i: i['view'] == 'actor' and i['people'] == ['呼兰'] and i['acts'] == 7 and i['hash'] == '#p=呼兰', '本名命中，7 场，进入演员页'),
        ('演员+原话', 'q=' + q('House 纸尿裤'), lambda i: i['people'] == ['House'] and i['textHits'] >= 1 and i['results'] < 30, '演员词自动变筛选，剩下“纸尿裤”只在 House 场里找'),
        ('演员+主题', 'q=' + q('呼兰 搓澡'), lambda i: i['people'] == ['呼兰'] and i['results'] >= 2, '演员词 + 主题词'),
        ('筛选·期数', 'q=' + q('钱') + '&e=3', lambda i: i['ep'] == 3 and i['results'] > 0, '第3期内的“钱”'),
        ('筛选·期数+主题', 'q=' + q('钱') + '&e=3&c=' + q('金钱消费'), lambda i: i['cat'] == '金钱消费' and i['results'] > 0, '再按主题收窄'),
        ('筛选·演员下拉', 'q=' + q('钱') + '&p=' + q('何广智'), lambda i: i['people'] == ['何广智'] and i['results'] > 0, '查询后按演员收窄'),
        # 不输入词只选期：原来是结果页里的临时列表，现在是期页（本次改版）
        ('筛选·浏览某期', 'e=10', lambda i: i['view'] == 'episode' and i['ep'] == 10 and i['acts'] == 11, '不输入词，进入期页'),
        ('无结果', 'q=' + q('zzzz不存在'), lambda i: i['results'] == 0 and i['cards'] == 0, '给出清除筛选提示'),
        ('定位·段子', 'q=' + q('小黄车') + '&a=dahui-s3-e03-p01&b=4', lambda i: i['view'] == 'reader' and i['target'] and i['targetId'].startswith('bit-') and i['bits'] == 9 and i['marks'] > 0, '打开该场，定位第4段，整场 9 段都在'),
        ('定位·主题命中', 'q=' + q('失眠') + '&a=dahui-s3-e01-p04&b=6', lambda i: i['view'] == 'reader' and i['target'] and i['marks'] > 0, '主题相关的结果也能定位（高亮整场总结里的词）'),
        # ---------- 新增：演员页 / 节目页 / 季页 / 期页 / 面包屑 / 入口 ----------
        ('演员页·何广智', 'p=' + q('何广智'), lambda i: i['view'] == 'actor' and i['actor'] == '何广智' and i['acts'] == 4 and i['cards'] == 4 and i['total'] == 31 and i['aliases'] == ['广智'] and i['crumbs'] == 2 and i['hash'] == '#p=何广智', '列出 4 场；页首本名+别名；全库 31 场'),
        ('演员页·别名同页 p=豪斯', 'p=' + q('豪斯'), lambda i: i['view'] == 'actor' and i['actor'] == 'House' and i['hash'] == '#p=House' and i['acts'] == 4 and '豪斯' in i['aliases'], '别名地址改写为本名'),
        ('演员页·别名同页 p=House', 'p=House', lambda i: i['view'] == 'actor' and i['actor'] == 'House' and i['hash'] == '#p=House' and i['acts'] == 4, '与本名同一地址'),
        ('演员页·别名同页 q=House', 'q=House', lambda i: i['view'] == 'actor' and i['actor'] == 'House' and i['hash'] == '#p=House' and i['acts'] == 4, '搜索框输入本名也到同一地址'),
        ('演员页·别名同页 q=豪斯', 'q=' + q('豪斯'), lambda i: i['hash'] == '#p=House' and i['acts'] == 4, '搜索框输入别名也到同一地址'),
        ('演员页·按期收窄', 'p=' + q('何广智') + '&e=3', lambda i: i['view'] == 'actor' and i['acts'] == 1 and i['ep'] == 3, '演员页内按期筛选'),
        ('演员页·页内搜索', 'p=' + q('呼兰') + '&q=' + q('搓澡'), lambda i: i['view'] == 'bits' and i['people'] == ['呼兰'] and i['results'] >= 2, '演员页搜索框限定在该演员场次'),
        ('演员页·不存在', 'p=' + q('不存在的人'), lambda i: i['view'] == 'actor' and i['acts'] == 0 and i['known'] is False, '提示没有这位演员'),
        ('节目页', 's=dahui', lambda i: i['view'] == 'show' and i['seasons'] == '第1季,第2季,第3季,第4季,第5季' and i['seasonIds'] == 'dahui-s1,dahui-s2,dahui-s3,dahui-s4,dahui-s5' and i['included'] == 'dahui-s3' and i['clickable'] == 1 and i['off'] == 4 and i['crumbs'] == 1, '5 季与索引一致，只有第3季可点，其余灰掉'),
        ('节目页·其他节目', 's=xidan', lambda i: i['view'] == 'show' and i['seasons'] == '第1季,第2季,第3季' and i['clickable'] == 0 and i['off'] == 3, '索引里的其他节目也能列出（都未包含）'),
        ('季页', 'z=dahui-s3', lambda i: i['view'] == 'season' and i['eps'] == 10 and i['cards'] == 10 and i['epActs'] == '27,24,11,10,11,10,10,9,11,11' and i['crumbs'] == 2, '10 期，各期场次数正确'),
        ('季页·未包含的季', 'z=dahui-s1', lambda i: i['view'] == 'season' and i['season'] == 'dahui-s3', '改到样页包含的季'),
        ('期页·第3期', 'e=3', lambda i: i['view'] == 'episode' and i['ep'] == 3 and i['acts'] == 11 and i['bits'] == 110 and i['cards'] == 11 and i['first'] == 'dahui-s3-e03-p01' and i['last'] == 'dahui-s3-e03-p11' and i['order'].startswith('1:何广智,2:吴星辰,3:周奇墨') and i['crumbs'] == 3, '11 场 110 段，按出场顺序'),
        ('期页·第1期', 'e=1', lambda i: i['view'] == 'episode' and i['acts'] == 27 and i['cards'] == 27, '27 场'),
        ('演员列表页', 'actors', lambda i: i['view'] == 'actors' and i['actors'] == 60 and i['cards'] == 60 and i['top'].startswith('呼兰:7,王建国:7') and i['crumbs'] == 1, '60 位，按场次数排序'),
        ('面包屑·阅读页', 'a=dahui-s3-e03-p01', lambda i: i['view'] == 'reader' and i['crumbs'] == '#home | #s=dahui | #z=dahui-s3 | #e=3 | #p=何广智', '首页 › 节目 › 季 › 期 › 演员，每级可点'),
        ('结果卡·演员名可点', 'q=' + q('小黄车'), lambda i: i['view'] == 'bits' and i['cards'] == 2, '卡片里的演员名是链接'),
        ('首页·入口', '', lambda i: True, '首页有节目/演员/按期入口，60 位演员按场次数'),
    ]
    ok = 0
    for name, h, chk, desc in tests:
        d, sec = open_(h)
        i = info(d)
        if not h:
            body_home = 'class="home"' in re.search(r'<body[^>]*>', d).group(0)
            passed = body_home and 'id="q1"' in d
            if name == '首页·入口':
                m2 = re.search(r'id="actors-home"[^>]*>(.*?)</div>', d, re.S)
                passed = (passed and 'href="#s=dahui"' in d and 'href="#actors"' in d and 'href="#z=dahui-s3"' in d and d.count('href="#e=') >= 10
                          and m2 is not None and m2.group(1).count('class="q"') == 60
                          and m2.group(1).index('href="#p=' + q('呼兰')) < m2.group(1).index('href="#p=' + q('杨笠')))
            print('[%s] %s %.1fs | 首页=%s' % ('PASS' if passed else 'FAIL', name, sec, body_home))
            ok += passed
            continue
        try:
            passed = bool(chk(i))
        except Exception as e:
            passed = False
            i = {'error': repr(e), 'raw': i}
        ok += passed
        body_dom = re.sub(r'<script.*?</script>', '', d, flags=re.S)
        marks = len(re.findall(r'<mark>', body_dom))
        if name.startswith('结果卡·演员名可点'):
            cards = len(re.findall(r'<div class="res"', body_dom)); links = len(re.findall(r'<a class="pn" data-act="actor" data-p="', body_dom)); passed = passed and cards == links and cards > 0
        print('[%s] %s %.1fs | mark=%d | %s\n      debug=%s' % ('PASS' if passed else 'FAIL', name, sec, marks, desc, json.dumps(i, ensure_ascii=False)))
    print('\n通过 %d / %d' % (ok, len(tests)))
    # 无调试信息外露
    d, _ = open_('q=' + q('钱'))
    body = re.sub(r'<script.*?</script>|<style.*?</style>', '', d, flags=re.S)
    text = html.unescape(re.sub('<.*?>', '', body))
    leak = ('"textHits"' in text) or ('"view":"bits"' in text) or ('{"generated"' in text)
    print('页面可见文字里是否外露 JSON：%s' % ('是' if leak else '否'))


if __name__ == '__main__':
    main()
