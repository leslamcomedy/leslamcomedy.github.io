# -*- coding: utf-8 -*-
"""生成「文字稿」栏目搜索页：单季、自包含 HTML（数据内联，无外部依赖）。

用法：
    python -I -X utf8 make-search-sample.py <脱口秀文稿汇总目录> <输出HTML路径> [季ID] [视频对照目录]

季 ID 默认 dahui-s3（脱口秀大会第3季）。视频对照目录可选：给了就把原片链接接进页面
（逐场对照表.csv、官方分期索引.csv，只读；只取链接和秒数，不取核对状态、可靠程度等说明字段，也不取任何本地路径）。
页面只在每场开头“看原片”处显示该场的起点，正文是纯文字，不带任何链接、时间或视频说明。
顶部有站内面包屑「乐咔喜剧 › 文字稿 › 本季」，前两级链接到站点首页和 /transcripts/。

页面：首页（搜索为主）、搜索结果、演员页、节目页、季页、期页、阅读页，每页都有地址栏 hash。
注意：本脚本不含任何文稿内容，只读 <脱口秀文稿汇总目录>\\data\\ 下的 JSON；生成的 HTML 内联了真实逐字稿。
目前只有第三季经负责人确认公开全文，正式页面为 docs/public/search/dahui-s3.html；其他季未经确认不要提交或上传。
重新生成后运行 scripts/test-search-sample.py、e2e-search-sample.py、test-video-links.py。
"""
import sys, os, re, csv, json, collections, datetime, urllib.parse

# 首页示例（三种查法各 2 个，均为该季真实数据里能命中的查询）
EXAMPLES = [
    ('记得一句原话', ['图我的小黄车押金', '久等了，李先生']),
    ('只记得大概主题', ['失眠', '搓澡师傅']),   # 这两个词原句里都没有，只出现在标注里
    ('记得演员', ['豪斯', '广智']),               # 都是别名
]


def _yt_id(url):
    m = re.search(r'[?&]v=([\w-]{11})', url or '')
    if not m:
        raise SystemExit('YouTube 链接格式不对: ' + url)
    return m.group(1)


def build_videos(vdir, act_ids):
    """读视频对照目录，返回 (页面用的链接数据, 统计, 抽查标记异常的文稿)；不输出对照表里的任何本地路径字段。"""
    def load(name):
        with open(os.path.join(vdir, name), encoding='utf-8-sig', newline='') as fh:
            return list(csv.DictReader(fh))
    main = load('逐场对照表.csv')
    spot = load('YouTube首末场抽查.csv') if os.path.exists(os.path.join(vdir, 'YouTube首末场抽查.csv')) else []
    eps_idx = load('官方分期索引.csv')
    acts, report, bad = {}, collections.Counter(), []
    for r in main:
        aid = r['文稿标识']
        if aid not in act_ids:
            raise SystemExit('对照表里有样页不存在的文稿 ' + aid)
        typ = r['国内版本类型']
        if typ == '官方分集正片':
            if aid in acts:
                raise SystemExit('对照表正片行重复 ' + aid)
            s, e = float(r['YouTube起点秒']), float(r['YouTube终点秒'])
            # 只带链接和秒数；核对状态、可靠程度等说明字段不进页面
            acts[aid] = {'y': _yt_id(r['YouTube准确链接']), 's': s, 'e': e, 'tx': r['国内准确链接'], 'part': r['分集'], 'ep': int(r['期'])}
            # 对照表自带的“从此看起”链接应与起点秒一致（它带 s 后缀，页面用标准的 t=秒数）
            m = re.search(r'[?&]t=(\d+)s?$', r['YouTube从此看起'])
            if not m or int(m.group(1)) != int(s) or _yt_id(r['YouTube从此看起']) != acts[aid]['y']:
                raise SystemExit('对照表“从此看起”与起点秒不一致: ' + aid)
            report['acts'] += 1
            if r['国内起点秒'] or r['国内终点秒']:
                raise SystemExit('正片行不该有腾讯单场时间: ' + aid)
        else:
            if aid not in acts:
                raise SystemExit('版本行出现在正片行之前: ' + aid)
            report['versions'] += 1
    if set(acts) != set(act_ids):
        raise SystemExit('正片与样页场次不一致')
    for y in spot:
        if y.get('文稿标识') in acts and y['核对状态'].startswith('已在线抽查'):
            if not y['抽查位置'].endswith('场'): bad.append(y['文稿标识'])
            report['spot'] += 1
    # 分集：每期的上/下/正片，顺序按索引文件
    eps = collections.OrderedDict()
    for x in eps_idx:
        title = x['YouTube版本标题']
        clean = re.sub(r'^《[^》]*》', '', title)
        clean = re.sub(r'\s*\|.*$', '', clean).strip()
        eps.setdefault(int(x['期']), []).append({'part': x['分集'], 'title': title, 'label': clean, 'y': _yt_id(x['YouTube准确链接']),
                                                  'tx': x['腾讯视频准确链接']})
        report['parts'] += 1
    return {'acts': acts, 'eps': eps}, report, bad


def build_data(src, sid, vdir=None):
    shows = json.load(open(os.path.join(src, 'data', 'shows.json'), encoding='utf-8'))
    people = json.load(open(os.path.join(src, 'data', 'people.json'), encoding='utf-8'))
    tags = json.load(open(os.path.join(src, 'data', 'tags.json'), encoding='utf-8'))

    show = season = None
    for s in shows['shows']:
        for z in s['seasons']:
            if z['id'] == sid:
                show, season = s, z
    if not season:
        raise SystemExit('找不到季 ' + sid)

    # 节目 / 季索引（只含元数据，不含正文），用于节目页、季页和演员的全库场次
    shows_idx = []
    season_name = {}
    for s in shows['shows']:
        seas = []
        for z in s['seasons']:
            label = z.get('label') or ('第%s季' % z.get('season'))
            seas.append({'id': z['id'], 'label': label, 'eps': len(z['episodes']),
                         'acts': sum(len(e['acts']) for e in z['episodes']),
                         'bits': sum(a.get('bitCount', 0) for e in z['episodes'] for a in e['acts']),
                         'inc': z['id'] == sid})
            season_name[z['id']] = '%s %s' % (s['name'], label)
        shows_idx.append({'id': s['id'], 'name': s['name'], 'seasons': seas})

    canon = {}
    people_by_name = {}
    for p in people:
        people_by_name[p['n']] = p
        for aid in p['a']:
            canon[aid] = p['n']
    alias_of = {p['n']: list(p.get('al') or []) for p in people}

    acts, bits, eps = [], [], []
    stats = collections.Counter()
    for ep in sorted(season['episodes'], key=lambda e: e['episode']):
        d = json.load(open(os.path.join(src, 'data', 'episodes', ep['id'] + '.json'), encoding='utf-8'))
        ep_acts = []
        for a in d['acts']:
            ai = len(acts)
            ep_acts.append(ai)
            canonical = canon.get(a['id'], a['performer'])
            bit_idx = []
            for b in a['bits']:
                if vdir and b['id'] != a['id'] + '-b%02d' % (len(bit_idx) + 1):
                    raise SystemExit('段落编号与顺序不符 ' + b['id'])
                bi = len(bits)
                bit_idx.append(bi)
                bits.append([ai, b.get('text') or '\n'.join(b.get('paras') or []),
                             b.get('tags') or [], b.get('cats') or [], b.get('summary') or ''])
                stats['bits'] += 1
                stats['bits_tagged'] += bool(b.get('tags'))
                stats['bits_cats'] += bool(b.get('cats'))
                stats['bits_summary'] += bool(b.get('summary'))
            acts.append({
                'id': a['id'], 'e': ep['episode'], 'c': a.get('chang') or 0, 'p': canonical,
                'raw': a['performer'], 'topic': a.get('topic') or '', 'themes': a.get('themes') or [],
                'summary': a.get('summary') or '', 'kws': a.get('kws') or [], 'b': bit_idx,
            })
            stats['acts'] += 1
            stats['acts_summary'] += bool(a.get('summary'))
            stats['acts_kws'] += bool(a.get('kws'))
        eps.append({'n': ep['episode'], 'id': ep['id'], 'acts': ep_acts})
        stats['eps'] += 1
        stats['ep_fields'] = ','.join(sorted(ep.keys()))

    # 本季演员：规范名 + 别名 + 本季场次；若演员索引里有全库场次，带上 total（全库场次数）和 by（各季场次数）
    by_name = collections.OrderedDict()
    for ai, a in enumerate(acts):
        e = by_name.setdefault(a['p'], {'n': a['p'], 'al': [], 'acts': [], 'total': None, 'by': {}})
        e['acts'].append(ai)
        for al in alias_of.get(a['p'], []):
            if al not in e['al'] and al != a['p']:
                e['al'].append(al)
        if a['raw'] != a['p'] and a['raw'] not in e['al']:
            e['al'].append(a['raw'])
    for n, e in by_name.items():
        p = people_by_name.get(n)
        if p and p.get('a'):
            e['total'] = len(p['a'])
            for aid in p['a']:
                k = aid.rsplit('-e', 1)[0]
                e['by'][k] = e['by'].get(k, 0) + 1
    vid = None
    if vdir:
        vid, vstats, vbad = build_videos(vdir, [a['id'] for a in acts])
        stats.update({'vid_' + k: v for k, v in vstats.items()})
        stats['vid_spot_bad'] = vbad
    return {
        'show': show['name'], 'season': season['season'], 'showId': show['id'], 'seasonId': season['id'],
        'label': season.get('label') or ('第%d季' % season['season']),
        'generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
        'cats': [{'name': c['name'], 'desc': c.get('desc', '')} for c in tags['cats']],
        'shows': shows_idx, 'seasonName': season_name,
        'eps': eps, 'acts': acts, 'bits': bits, 'people': list(by_name.values()),
        'vid': vid,
    }, stats


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="dark light">
<title>__TITLE__ 文字稿搜索 | 乐咔喜剧</title>
<style>
:root{--bg:#000;--fg:#e6e6e6;--mu:#9a9a9a;--bd:#2a2a2a;--ac:#ffd500;--soft:#161616;--card:#111;
--mark:#5a4a00;--k1:#3d3200;--k1f:#ffe066;--k2:#0f2a44;--k2f:#8cc4ff;--tgt:#1b1b1b;--r:10px}
@media (prefers-color-scheme:light){:root{--bg:#fff;--fg:#1a1a1a;--mu:#6b6b6b;--bd:#e3e3e3;--ac:#b89600;--soft:#f6f6f6;--card:#fafafa;
--mark:#fff1a8;--k1:#fff0b3;--k1f:#6b5500;--k2:#e3eefb;--k2f:#1b5aa6;--tgt:#fff8d6}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 system-ui,-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
a{color:var(--ac);text-decoration:none;cursor:pointer}a:hover{text-decoration:underline}
mark{background:var(--mark);color:inherit;border-radius:3px;padding:0 1px}
.wrap{max-width:780px;margin:0 auto;padding:0 16px}
button,input,select{font:inherit;color:inherit}
/* ---------- 顶栏搜索 ---------- */
header{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--bd)}
body.home header{position:static;border:0;background:transparent}
body.home .hbar{display:none}
.hbar{display:flex;gap:10px;align-items:center;padding:8px 0}
.brand{font-weight:700;white-space:nowrap;color:var(--fg);font-size:15px}
.brand:hover{text-decoration:none;color:var(--ac)}
.sbox{display:flex;flex:1;min-width:0;border:1px solid var(--bd);border-radius:999px;background:var(--card);padding:0 0 0 16px}
.sbox:focus-within{border-color:var(--ac);box-shadow:0 0 0 3px rgba(255,213,0,.18)}
.sbox input{flex:1;min-width:0;border:0;outline:0;background:transparent;font-size:16px;padding:9px 4px;color:var(--fg)}
.sbox input::placeholder{color:var(--mu)}
.sbox input::-webkit-search-cancel-button{-webkit-appearance:none}
.sbox button{border:0;background:var(--ac);color:#000;font-weight:600;border-radius:999px;padding:6px 16px;margin:4px;cursor:pointer;white-space:nowrap}
.sbox button:hover{filter:brightness(1.06)}
/* ---------- 首页 ---------- */
#home{padding:13vh 0 60px;text-align:center}
#home h1{font-size:30px;margin:0 0 6px;letter-spacing:.5px}
#home .sub{color:var(--mu);margin:0 0 26px;font-size:15px}
#home .sbox{max-width:640px;margin:0 auto}
#home .sbox input{padding:13px 4px;font-size:17px}
#home .sbox button{padding:9px 22px;margin:5px}
.ex{margin:30px auto 0;text-align:left;max-width:640px}
.ex .row{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:flex-start;margin:10px 0}
.ex .lab{flex:0 0 6.5em;color:var(--mu);font-size:13px;padding-top:5px;text-align:right;white-space:nowrap}
.qs{display:flex;flex-wrap:wrap;gap:8px}
.q{display:inline-block;border:1px solid var(--bd);border-radius:999px;padding:4px 12px;background:var(--card);color:var(--fg);font-size:14px;cursor:pointer}
.q:hover{border-color:var(--ac);color:var(--ac);text-decoration:none}
.q .n{color:var(--mu);font-size:11px;margin-left:4px}
.nav{margin:18px auto 0;max-width:640px;text-align:left;font-size:14px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.nav .lab{flex:0 0 3em;color:var(--mu);font-size:13px}
.nav .more{font-size:13px}
.nav.cloud{padding-top:6px;border-top:1px dashed var(--bd)}
.foot{margin-top:40px;color:var(--mu);font-size:12px;line-height:1.6}
/* ---------- 列表页通用 ---------- */
#results{padding:12px 0 60px}
.crumbs{font-size:13px;color:var(--mu);margin:4px 0 10px;display:flex;flex-wrap:wrap;gap:2px 6px;align-items:center}
.crumbs a{color:var(--mu)}.crumbs a:hover{color:var(--ac)}
.crumbs b{color:var(--fg);font-weight:600}
.crumbs .sep{color:var(--mu);opacity:.7}
/* 顶部站内面包屑：乐咔喜剧 › 文字稿 › 本季，前两级回站内（链接是站点根路径，本地 file:// 打开时点不动） */
.crumbs.site{margin:10px 0 0}
h2{font-size:22px;line-height:1.4;margin:4px 0 2px}
h2 .mu{font-size:14px;font-weight:400}
.cnt{color:var(--mu);font-size:14px;margin:2px 0 10px}
.al{color:var(--mu);font-size:14px;margin:0 0 4px}
.sc{max-width:560px;margin:8px 0 10px}
.slist{list-style:none;margin:8px 0;padding:0}
.sitem,.off{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;border:1px solid var(--bd);border-radius:var(--r);background:var(--card);padding:10px 14px;margin:8px 0;color:var(--fg)}
.sitem:hover{border-color:var(--ac);text-decoration:none}
.sitem .mu,.off .mu{color:var(--mu);font-size:13px}
.sitem .bd,.off .bd{margin-left:auto}
.off{border-style:dashed;color:var(--mu);background:transparent}
.elist{list-style:none;margin:8px 0;padding:0}
.ord{color:var(--mu);font-size:12px;min-width:1.8em;display:inline-block;vertical-align:1px}
.stat{font-size:14px;margin:4px 0 10px}
.stat b{color:var(--fg)}
.hint{margin:0 0 10px;font-size:14px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.hint .lb{color:var(--mu);font-size:13px}
.facets{border:1px solid var(--bd);border-radius:var(--r);background:var(--card);padding:8px 12px;margin:8px 0 14px;font-size:14px}
.fg{display:flex;gap:8px;align-items:flex-start;padding:4px 0;flex-wrap:wrap}
.fl{flex:0 0 2.6em;color:var(--mu);font-size:13px;padding-top:5px}
.chips{display:flex;flex-wrap:wrap;gap:6px;flex:1;min-width:0}
.chip{display:inline-block;border:1px solid var(--bd);border-radius:999px;padding:2px 10px;background:transparent;color:var(--fg);font-size:13px;cursor:pointer;white-space:nowrap}
.chip .n{color:var(--mu);font-size:12px;margin-left:3px}
.chip:hover{border-color:var(--ac);color:var(--ac);text-decoration:none}
.chip.on{background:var(--ac);color:#000;border-color:var(--ac)}
.chip.on .n{color:#333}
select{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:4px 8px;font-size:14px;max-width:100%}
.active{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:4px}
.active .x{display:inline-flex;gap:6px;align-items:center;background:var(--soft);border:1px solid var(--bd);border-radius:999px;padding:2px 6px 2px 10px;font-size:13px}
.active .x i{font-style:normal;color:var(--mu);cursor:pointer;padding:0 4px}
.active .x i:hover{color:var(--ac)}
.legend{font-size:12px;color:var(--mu);margin:0 0 10px}
.bd{display:inline-block;font-size:11px;padding:0 7px;border-radius:999px;vertical-align:1px;line-height:18px;white-space:nowrap}
.k1{background:var(--k1);color:var(--k1f)}.k2{background:var(--k2);color:var(--k2f)}.k0{background:var(--soft);color:var(--mu);border:1px solid var(--bd)}
.res,.act{border:1px solid var(--bd);border-radius:var(--r);background:var(--card);padding:10px 14px;margin:8px 0;cursor:pointer}
.res:hover,.act:hover{border-color:var(--ac)}
.rh{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;font-size:13px}
.rh .pn{font-weight:700;color:var(--fg);font-size:15px}
.rh .pn:hover{color:var(--ac)}
.rh .ep{color:var(--mu)}
.rh .bd{margin-left:auto}
.rtop{font-size:13px;color:var(--mu);margin-top:2px}
.sn{margin-top:6px;font-size:15px;line-height:1.75;word-break:break-word}
.pv{color:var(--mu);font-size:13px;margin-top:4px}
.tg{margin-top:6px;font-size:12px;color:var(--mu);display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center}
.tg a{color:var(--mu)}.tg a:hover{color:var(--ac)}
.act .ah{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}
.act .pn{font-weight:700;font-size:16px;color:var(--fg)}
a.pn:hover{color:var(--ac)}
.act .tp{color:var(--fg)}
.act .ep{color:var(--mu);font-size:13px;margin-left:auto;white-space:nowrap}
.act .sm{color:var(--mu);font-size:13px;margin-top:4px}
button.more{display:block;margin:16px auto 0;border:1px solid var(--bd);background:var(--card);border-radius:999px;padding:7px 18px;cursor:pointer;font-size:14px}
button.more:hover{border-color:var(--ac);color:var(--ac)}
.empty{padding:30px 0;color:var(--mu);text-align:center}
.empty a{color:var(--ac)}
/* ---------- 阅读页 ---------- */
#reader{padding:10px 0 60px}
.rnav{display:flex;gap:14px;flex-wrap:wrap;font-size:14px;color:var(--mu);margin:6px 0}
.rnav a{color:var(--ac)}
#reader .meta{color:var(--mu);font-size:13px;margin-bottom:12px}
.tagbox{border:1px solid var(--bd);border-radius:var(--r);background:var(--card);padding:10px 14px;font-size:14px;margin:10px 0 18px}
.tagbox .row{margin:4px 0}
.tagbox .lb{color:var(--mu);font-size:13px;margin-right:6px}
.tagbox details{margin-top:6px}summary{cursor:pointer;color:var(--mu);font-size:13px}
.tagbox ol{margin:6px 0 2px;padding-left:22px;font-size:13px}
.tagbox li{margin:3px 0}
#reader .txt{font-size:17px;line-height:1.95}
.bit{position:relative;padding:6px 0 6px 14px;margin:0 0 10px;border-left:2px solid transparent}
.bn{position:absolute;left:-2.6em;top:7px;font-size:12px;color:var(--mu);cursor:pointer;user-select:none;font-variant-numeric:tabular-nums;width:2.2em;text-align:right}
.bn:hover{color:var(--ac)}
.binfo{display:none;margin:4px 0 6px;padding:6px 10px;border-radius:8px;background:var(--soft);font-size:13px;color:var(--mu);line-height:1.6}
.bit.openn .binfo{display:block}
.binfo a{color:var(--mu);margin-right:6px}.binfo a:hover{color:var(--ac)}
.bit.target{background:var(--tgt);border-left-color:var(--ac);border-radius:0 8px 8px 0;animation:flash 1.6s ease-out}
@keyframes flash{0%{background:var(--mark)}100%{background:var(--tgt)}}
.fback{position:fixed;right:14px;bottom:14px;z-index:9;border:1px solid var(--bd);border-radius:999px;background:var(--card);color:var(--ac);padding:8px 14px;font-size:14px;box-shadow:0 4px 16px rgba(0,0,0,.4)}
.fback:hover{border-color:var(--ac);text-decoration:none}
.video-box{border:1px solid var(--bd);border-radius:var(--r);background:var(--card);padding:9px 12px;margin:10px 0;font-size:14px;line-height:1.55}
.video-box .vline{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline}
.vlink{white-space:nowrap}
.vmini{font-size:13px;white-space:nowrap}
/* ---------- 窄屏 ---------- */
@media (max-width:640px){
  #home{padding-top:9vh}
  #home h1{font-size:24px}
  .brand{display:none}
  .ex .lab{flex-basis:100%;text-align:left;padding-top:0}
  .nav .lab{flex-basis:100%}
  .fg{flex-direction:column;gap:4px}
  .fl{padding-top:0;flex-basis:auto}
  .res,.act{padding:9px 12px}
  .rh .bd{margin-left:0}
  .act .ep{margin-left:0;flex-basis:100%}
  #reader .txt{font-size:16px;line-height:1.9}
  .bit{padding-left:0}
  .bn{position:static;display:block;width:auto;text-align:left;font-size:11px}
  #reader h2{font-size:19px}
  h2{font-size:19px}
  .sitem .bd,.off .bd{margin-left:0}
}
@media (min-width:641px){
  #reader .txt{padding-left:2.6em}
}
</style>
</head>
<body class="home">
<header><div class="wrap"><div class="hbar">
<a class="brand" href="#home" id="brand">乐咔喜剧 · 文字稿搜索</a>
<form class="sbox" id="sf2"><input id="q2" type="search" placeholder="一句原话、一个主题，或演员名" autocomplete="off"><button type="submit">搜索</button></form>
</div></div></header>
<nav class="crumbs site wrap" aria-label="站内位置"><a href="/">乐咔喜剧</a><span class="sep">›</span><a href="/transcripts/">文字稿</a><span class="sep">›</span><b>__TITLE__</b></nav>
<main class="wrap">
<section id="home">
  <h1>文字稿搜索</h1>
  <p class="sub"><a href="#s=__SHOWID__">__TITLE__</a> · __STATS__</p>
  <form class="sbox" id="sf1"><input id="q1" type="search" placeholder="一句原话、一个主题，或演员名" autocomplete="off" autofocus><button type="submit">搜索</button></form>
  <div class="ex">
    <div class="row"><span class="lab">记得一句原话</span><div class="qs">__EX1__</div></div>
    <div class="row"><span class="lab">只记得大概主题</span><div class="qs">__EX2__</div></div>
    <div class="row"><span class="lab">记得演员</span><div class="qs">__EX3__</div></div>
  </div>
  <div class="nav"><span class="lab">按期</span>__EPS__<a class="more" href="#z=__SEASONID__">全部 __NEPS__ 期 ›</a></div>
  <div class="nav"><span class="lab">节目</span><a href="#s=__SHOWID__">__SHOW__ ›</a><span class="lab" style="flex-basis:auto;margin-left:10px">演员</span><a href="#actors">全部 __NPEOPLE__ 位（按场次数）›</a></div>
  <div class="nav cloud" id="actors-home"></div>
  <p class="foot">原文命中＝逐字稿里有这句话；主题相关＝原句没有该词，但人工标注的主题 / 关键词 / 概括命中。</p>
</section>
<section id="results" hidden></section>
<section id="reader" hidden></section>
</main>
<script type="application/json" id="data">__DATA_JSON__</script>
<script type="application/json" id="debug">{}</script>
<script>
(function(){
'use strict';
if('scrollRestoration' in history)history.scrollRestoration='manual';
const D=JSON.parse(document.getElementById('data').textContent);
const ACTS=D.acts,BITS=D.bits,PEOPLE=D.people,CATS=D.cats,EPS=D.eps,SHOWS=D.shows;
const VID=D.vid||null;
const ACT_INDEX={};ACTS.forEach((a,i)=>{ACT_INDEX[a.id]=i});
const PI={};PEOPLE.forEach((p,i)=>{PI[p.n]=i});
const SEASON_OF={},SHOW_OF={};SHOWS.forEach(s=>{SHOW_OF[s.id]=s;s.seasons.forEach(z=>{SEASON_OF[z.id]=z})});
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const enc=encodeURIComponent;

/* ---------- 演员：本名与别名 ---------- */
const NAME_INDEX={};
PEOPLE.forEach((p,i)=>{[p.n].concat(p.al).forEach(n=>{const k=n.toLowerCase();if(!(k in NAME_INDEX))NAME_INDEX[k]=i})});
function partialPeople(t){const out=[];PEOPLE.forEach((p,i)=>{if([p.n].concat(p.al).some(n=>n.toLowerCase().includes(t)))out.push(i)});return out}
const canonOf=t=>{const pi=NAME_INDEX[t.toLowerCase()];return pi!==undefined?PEOPLE[pi].n:null};

/* ---------- 查询词：原样匹配（忽略空白）与宽松匹配（再忽略标点） ---------- */
const GAP='[\\s，。！？、；：…—“”‘’（）()~～,.!?;:·「」《》【】\\[\\]{}\\-]*';
const reEsc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const stripPunct=s=>s.replace(/[，。！？、；：…—“”‘’（）()~～,.!?;:·「」《》【()\[\]{}\-\s]/g,'');
function termPattern(t,loose){const cs=Array.from(t).map(reEsc);return cs.length?cs.join(loose?GAP:'\\s*'):null}
function buildMatchers(terms){
  const ex=terms.map(t=>termPattern(t,false)).filter(Boolean).map(p=>new RegExp(p,'gi'));
  const lo=terms.map(t=>termPattern(stripPunct(t),true)).filter(Boolean).map(p=>new RegExp(p,'gi'));
  const hl=lo.length?new RegExp(lo.map(r=>r.source).join('|'),'gi'):null;
  return {ex,lo,hl,any:ex.length>0};
}
function firstMatch(list,text){let first=Infinity;for(const r of list){r.lastIndex=0;const m=r.exec(text);if(!m)return -1;if(m.index<first)first=m.index}return first}
const annot=bi=>BITS[bi][2].concat(BITS[bi][3],[BITS[bi][4]]).join(' ');
/* 返回 null 或 {kind, rank, first}：kind 1 原文命中（rank 1＝忽略了标点才对上），2 主题相关 */
function matchBit(bi,M){
  const t=BITS[bi][1];
  let f=firstMatch(M.ex,t);if(f>=0)return {kind:1,rank:0,first:f};
  if(M.lo.length){f=firstMatch(M.lo,t);if(f>=0)return {kind:1,rank:1,first:f}}
  if(M.lo.length){f=firstMatch(M.lo,annot(bi));if(f>=0)return {kind:2,rank:0,first:f}}
  return null;
}
function mark(s,re){if(!re)return esc(s);let o='',p=0,m;re.lastIndex=0;while((m=re.exec(s))){if(!m[0]){re.lastIndex++;continue}o+=esc(s.slice(p,m.index))+'<mark>'+esc(m[0])+'</mark>';p=m.index+m[0].length}return o+esc(s.slice(p))}
/* 命中上下文：以命中句为中心，前后各最多约 60 字 */
function snippet(t,re){
  re.lastIndex=0;const m=re.exec(t);
  if(!m)return (t.length>110?'…'+esc(t.slice(0,110))+'…':esc(t)).replace(/\n/g,' ');
  const s=m.index,e=s+m[0].length,before=t.slice(0,s);
  const k=Math.max(before.lastIndexOf('。'),before.lastIndexOf('！'),before.lastIndexOf('？'),before.lastIndexOf('\n'));
  const start=(k>=0&&s-k-1<=60)?k+1:Math.max(0,s-24);
  const m2=/[。！？\n]/.exec(t.slice(e));
  const end=(m2&&m2.index<=60)?e+m2.index+1:Math.min(t.length,e+24);
  return ((start>0?'…':'')+mark(t.slice(start,end),re)+(end<t.length?'…':'')).replace(/\n/g,' ');
}

/* ---------- 状态（写进地址栏，可分享） ---------- */
function parseHash(){const o={};location.hash.slice(1).split('&').forEach(p=>{if(!p)return;const i=p.indexOf('=');if(i>0)o[p.slice(0,i)]=decodeURIComponent(p.slice(i+1).replace(/\+/g,' '));else o[p]=1});return o}
const HASH_KEYS=['q','p','e','c','a','b','s','z','actors'];
function hashStr(o){const s=[];HASH_KEYS.forEach(k=>{const v=o[k];if(k==='actors'&&v)s.push(k);else if(v!==undefined&&v!==''&&v!==0)s.push(k+'='+enc(v))});return s.length?'#'+s.join('&'):'#home'}   /* 首页用 #home：空片段在前进/后退时不会触发 hashchange */
function setHash(o){const h=hashStr(o);if(location.hash===h||(!location.hash&&h==='#home'))route();else location.hash=h}
const tok=s=>s.trim().split(/\s+/).filter(Boolean);
const isName=t=>NAME_INDEX[t.toLowerCase()]!==undefined;
/* 从地址栏参数得到查询条件。演员条件有两个来源：p＝明确选定的演员页/筛选（换查询仍保留）；
   查询里恰好是演员本名/别名的词自动算作演员条件（换查询就消失），其余词作为文本条件 */
function derive(h){
  const raw=h.q||'';const psel=(h.p||'').split(',').filter(Boolean).map(t=>canonOf(t)||t);const derived=[],pfrom={},hints=[];
  const terms=[];tok(raw).forEach(t=>{const n=canonOf(t);if(n!==null){if(!derived.includes(n))derived.push(n);if(t!==n)pfrom[n]=t}else terms.push(t.toLowerCase())});
  terms.forEach(t=>{const part=partialPeople(t);if(part.length)hints.push({t,part})});
  return {raw,terms,people:psel.concat(derived.filter(n=>!psel.includes(n))),psel,pfrom,hints,ep:+h.e||0,cat:h.c||'',a:h.a||'',b:+h.b||0,s:h.s||'',z:h.z||'',actors:!!h.actors};
}
function toHash(d,extra){return Object.assign({q:d.raw,p:d.psel.join(','),e:d.ep,c:d.cat},extra||{})}
const dropNames=(raw,names)=>tok(raw).filter(t=>!isName(t)&&!names.includes(t.toLowerCase())).join(' ');

/* ---------- 检索 ---------- */
function searchAll(terms){
  const M=buildMatchers(terms),all=[];
  if(M.any){
    for(let i=0;i<BITS.length;i++){const m=matchBit(i,M);if(m)all.push(Object.assign({i,a:BITS[i][0]},m))}
    all.sort((x,y)=>x.kind-y.kind||x.rank-y.rank||x.first-y.first||x.i-y.i);
  }else for(let i=0;i<BITS.length;i++)all.push({i,a:BITS[i][0],kind:0,rank:0,first:0});
  return {M,all};
}
/* 在检索结果上套筛选，并给三个筛选条件各算一份计数（算某个条件的计数时不算它自己） */
function facet(d,r){
  const isP=a=>!d.people.length||d.people.includes(ACTS[a].p);
  const isE=a=>!d.ep||ACTS[a].e===d.ep;
  const isC=x=>!d.cat||BITS[x.i][3].includes(d.cat);
  const res=r.all.filter(x=>isP(x.a)&&isE(x.a)&&isC(x));
  const byEp={},byCat={},byP={};
  r.all.forEach(x=>{const a=x.a;
    if(isP(a)&&isC(x))byEp[ACTS[a].e]=(byEp[ACTS[a].e]||0)+1;
    if(isP(a)&&isE(a))BITS[x.i][3].forEach(c=>{byCat[c]=(byCat[c]||0)+1});
    if(isE(a)&&isC(x))byP[ACTS[a].p]=(byP[ACTS[a].p]||0)+1;
  });
  return {res,byEp,byCat,byP};
}
const KIND={0:['k0','本场'],1:['k1','原文命中'],2:['k2','主题相关']};
/* 本季标题里的“第x场”其实就是期数，所以显示该场在本期里的出场顺序 */
const ORD={};EPS.forEach(ep=>ep.acts.forEach((ai,k)=>{ORD[ai]=k+1}));
const actLabel=a=>'第'+ACTS[a].e+'期 · 第'+ORD[a]+'场';
const epBits=ep=>ep.acts.reduce((s,ai)=>s+ACTS[ai].b.length,0);
let SHOWN=0,LAST=null,LASTDBG=null;
function debug(o){o.hash=decodeURIComponent(location.hash);$('debug').textContent=JSON.stringify(o);window.__T=o}
const actorLink=(n,cls)=>'<a class="'+(cls||'pn')+'" data-act="actor" data-p="'+esc(n)+'">'+esc(n)+'</a>';
const extLink=(url,label,cls)=>url?'<a class="'+(cls||'vlink')+'" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+label+'</a>':'';
const fmtSec=s=>{s=Number(s)||0;const m=Math.floor(s/60),sec=Math.floor(s%60);return (m>=60?Math.floor(m/60)+':'+String(m%60).padStart(2,'0'):String(m).padStart(2,'0'))+':'+String(sec).padStart(2,'0')};
function episodeVideos(numbers){return '<div class="video-box"><div><b>看整期</b></div>'+numbers.map(n=>'<div class="vline"><span>第'+n+'期</span>'+VID.eps[n].map(x=>'<span>'+esc(x.part)+'：'+extLink('https://www.youtube.com/watch?v='+x.y,'YouTube','vlink')+' '+extLink(x.tx,'腾讯视频','vlink')+'</span>').join(' · ')+'</div>').join('')+'</div>'}
function videoBox(a){
  const v=VID&&VID.acts&&VID.acts[a.id]; if(!v)return '';
  const yt=extLink(ytAt(v,v.s),'YouTube '+fmtSec(v.s)+' 起');
  const tx=extLink(v.tx,'腾讯视频（本集）');
  return '<div class="video-box"><div class="vline"><b>看原片</b>'+yt+tx+'</div></div>';
}
const ytAt=(v,t)=>'https://www.youtube.com/watch?v='+v.y+'&t='+Math.floor(t);
/* 列表卡片上的「▶ 原片」只是链接，不带时间；时间只出现在阅读页开头的“看原片”处，正文里不放任何链接 */
function miniVideo(a){
  const v=VID&&VID.acts[a.id]; if(!v)return '';
  return extLink(ytAt(v,v.s),'▶ 原片','vmini');
}

/* ---------- 视图 ---------- */
function show(id){['home','results','reader'].forEach(v=>{$(v).hidden=v!==id});document.body.classList.toggle('home',id==='home')}
function crumb(items){return '<div class="crumbs">'+items.map(it=>'<a href="'+it[1]+'">'+esc(it[0])+'</a>').join('<span class="sep">›</span>')+'</div>'}
const C_HOME=['首页','#home'],C_SHOW=[D.show,'#s='+enc(D.showId)],C_SEASON=[D.label,'#z='+enc(D.seasonId)];
const crumbShow=last=>crumb([C_HOME,C_SHOW],last);
function crumbTo(items,last){return crumb(items.concat(last?[[last,'']]:[])).replace(/<a href="">([^<]*)<\/a>/,'<b>$1</b>')}
const epCrumb=n=>['第'+n+'期','#e='+n];
function chiph(cls,act,v,inner){return '<a class="chip '+cls+'" data-act="'+act+'" data-v="'+v+'">'+inner+'</a>'}

function sortedPeople(){return PEOPLE.slice().sort((a,b)=>b.acts.length-a.acts.length||a.n.localeCompare(b.n,'zh'))}
function renderHome(){const c=$('actors-home');if(!c.firstChild)c.innerHTML=sortedPeople().map(p=>'<a class="q" href="#p='+enc(p.n)+'">'+esc(p.n)+'<span class="n">'+p.acts.length+'</span></a>').join('');$('q1').value='';show('home');debug({view:'home',actors:c.querySelectorAll('.q').length})}

/* 结果页：关键词命中（段子卡）或只按筛选列出场次 */
function renderResults(d){
  const r=searchAll(d.terms),F=facet(d,r),res=F.res,M=r.M;
  $('q1').value=d.raw;$('q2').value=d.raw;
  const n1=res.filter(x=>x.kind===1).length,n2=res.filter(x=>x.kind===2).length;
  const actSet={};res.forEach(x=>{actSet[x.a]=1});const na=Object.keys(actSet).length;
  const box=$('results');let h='';
  const scope=[];if(d.people.length)scope.push('演员 '+d.people.join('、'));if(d.ep)scope.push('第'+d.ep+'期');if(d.cat)scope.push('主题「'+d.cat+'」');
  h+=crumbTo([C_HOME],'搜索结果');
  if(d.terms.length)h+='<p class="stat">“'+esc(d.terms.join(' '))+'”'+(scope.length?' · '+esc(scope.join(' · ')):'')+'：<b>'+res.length+'</b> 个段子（原文命中 '+n1+' · 主题相关 '+n2+'），分布在 '+na+' 场。点一条结果，定位到该段子；点演员名进入演员页。</p>';
  else h+='<p class="stat">'+(scope.length?esc(scope.join(' · '))+'：':'')+'<b>'+na+'</b> 场。点一场读全文。</p>';
  /* 查询里的词是某位演员名字的一部分时，提示可以直接按演员找 */
  if(d.terms.length&&d.hints.length)d.hints.forEach(ht=>{h+='<div class="hint"><span class="lb">找演员“'+esc(ht.t)+'”？</span>'+ht.part.slice(0,6).map(pi=>'<a class="chip" data-act="p" data-p="'+esc(PEOPLE[pi].n)+'" data-t="'+esc(ht.t)+'">'+esc(PEOPLE[pi].n)+'<span class="n">'+PEOPLE[pi].acts.length+' 场</span></a>').join('')+(ht.part.length>6?'<span class="lb">等 '+ht.part.length+' 位</span>':'')+'</div>'});
  /* 筛选条：期数、演员、主题，都按当前结果计数 */
  const cats=Object.keys(F.byCat).sort((a,b)=>F.byCat[b]-F.byCat[a]);
  h+='<div class="facets" id="facets">';
  h+='<div class="fg"><span class="fl">期数</span><div class="chips">'+epChips(d,F.byEp)+'</div></div>';
  const ps=Object.keys(F.byP).sort((a,b)=>F.byP[b]-F.byP[a]||a.localeCompare(b,'zh'));
  const gone=d.people.filter(n=>!F.byP[n]);
  h+='<div class="fg"><span class="fl">演员</span><select data-act="psel"><option value="">全部演员'+(ps.length?'（'+ps.length+' 位）':'')+'</option>'+ps.map(n=>'<option value="'+esc(n)+'"'+(d.psel.includes(n)?' selected':'')+'>'+esc(n)+'（'+F.byP[n]+'）</option>').join('')+gone.map(n=>'<option value="'+esc(n)+'" selected>'+esc(n)+'（0）</option>').join('')+'</select></div>';
  h+='<div class="fg"><span class="fl">主题</span><select data-act="csel"><option value="">全部主题</option>'+(d.cat&&!F.byCat[d.cat]?'<option value="'+esc(d.cat)+'" selected>'+esc(d.cat)+'（0）</option>':'')+cats.map(c=>'<option value="'+esc(c)+'"'+(d.cat===c?' selected':'')+'>'+esc(c)+'（'+F.byCat[c]+'）</option>').join('')+'</select></div>';
  if(d.people.length||d.ep||d.cat)h+=activeChips(d);
  h+='</div>';
  if(d.terms.length)h+='<p class="legend"><span class="bd k1">原文命中</span> 逐字稿里有这句话　<span class="bd k2">主题相关</span> 原句没有该词，但人工标注的主题 / 关键词 / 概括命中</p>';
  if(!res.length){
    h+='<div class="empty">没有找到'+(d.terms.length?'“'+esc(d.terms.join(' '))+'”':'')+(scope.length?'在 '+esc(scope.join(' · '))+' 里':'')+'的内容。'+((d.people.length||d.ep||d.cat)?'<br><a data-act="clear">清除筛选再试</a>':'')+'</div>';
  }else if(d.terms.length){
    h+='<div id="list"></div>';
  }else{
    const seen={};res.forEach(x=>{if(seen[x.a])return;seen[x.a]=1;h+=actCard(x.a,M.hl,d.cat)});
  }
  box.innerHTML=h;show('results');
  SHOWN=0;LAST=null;
  if(d.terms.length&&res.length){LAST={d,res,M};more()}
  LASTDBG={view:d.terms.length?'bits':'acts',query:d.raw,terms:d.terms,people:d.people,ep:d.ep,cat:d.cat,results:res.length,textHits:n1,topicHits:n2,acts:na,
    shown:d.terms.length?SHOWN:na,marks:box.querySelectorAll('mark').length,cards:box.querySelectorAll('.res').length,first:res.length?ACTS[res[0].a].id+'#'+(ACTS[res[0].a].b.indexOf(res[0].i)+1):''};
  debug(LASTDBG);
}
function epChips(d,byEp){return chiph(d.ep?'':'on','e','0','全部')+EPS.map(ep=>chiph(d.ep===ep.n?'on':'','e',ep.n,'第'+ep.n+'期'+(byEp[ep.n]?'<span class="n">'+byEp[ep.n]+'</span>':''))).join('')}
function activeChips(d,clearAct){clearAct=clearAct||'clear';return '<div class="active">'+d.people.map(n=>'<span class="x">演员：<a data-act="actor" data-p="'+esc(n)+'" style="color:var(--ac)">'+esc(n)+'</a>'+(d.pfrom[n]?' ← '+esc(d.pfrom[n]):'')+'<i data-act="rp" data-p="'+esc(n)+'" title="移除">×</i></span>').join('')+(d.ep?'<span class="x">第'+d.ep+'期<i data-act="e" data-v="0">×</i></span>':'')+(d.cat?'<span class="x">主题：'+esc(d.cat)+'<i data-act="c" data-v="">×</i></span>':'')+'<a data-act="'+clearAct+'" style="font-size:13px">清除筛选</a></div>'}
function actCard(a,hl,skipCat){const act=ACTS[a],th=act.themes.filter(c=>c!==skipCat).slice(0,3);
  return '<div class="act" data-act="open" data-a="'+act.id+'" data-b="1"><div class="ah"><span class="pn">'+esc(act.p)+'</span><span class="tp">'+esc(act.topic)+'</span><span class="ep">'+actLabel(a)+' · '+act.b.length+' 段</span>'+miniVideo(act)+'</div>'+(act.summary?'<div class="sm">'+mark(act.summary,hl)+'</div>':'')+(th.length?'<div class="tg">'+th.map(c=>'<a data-act="c" data-v="'+esc(c)+'">#'+esc(c)+'</a>').join('')+'</div>':'')+'</div>'}
function more(){
  if(!LAST)return;const {d,res,M}=LAST,list=$('list');if(!list)return;
  const btn=$('more');if(btn)btn.remove();let h='';
  for(let n=0;n<40&&SHOWN<res.length;n++,SHOWN++){
    const x=res[SHOWN],a=ACTS[x.a],b=BITS[x.i],no=a.b.indexOf(x.i)+1;
    h+='<div class="res" data-act="open" data-a="'+a.id+'" data-b="'+no+'"><div class="rh">'+actorLink(a.p)+'<span class="ep">'+actLabel(x.a)+'</span><span class="bd '+KIND[x.kind][0]+'">'+KIND[x.kind][1]+(x.kind===1&&x.rank?'（忽略标点）':'')+'</span>'+miniVideo(a)+'</div>';
    h+='<div class="rtop">'+esc(a.topic)+' · 第 '+no+' 段</div>';
    if(x.kind===1)h+='<div class="sn">'+snippet(b[1],M.hl)+'</div>';
    else h+='<div class="sn">'+mark(b[4],M.hl)+'</div><div class="pv">原文开头：'+esc(b[1].split('\n')[0]).slice(0,60)+'…</div>';
    h+='<div class="tg">'+b[3].map(c=>'<a data-act="c" data-v="'+esc(c)+'">#'+esc(c)+'</a>').join('')+b[2].map(t=>'<a data-act="q" data-v="'+esc(t)+'">'+mark(t,M.hl)+'</a>').join('')+'</div></div>';
  }
  list.insertAdjacentHTML('beforeend',h);
  if(SHOWN<res.length)list.insertAdjacentHTML('afterend','<button class="more" id="more" data-act="more">显示更多（还有 '+(res.length-SHOWN)+' 条）</button>');
  if(window.__T)window.__T.shown=SHOWN;
}

/* 演员页：本名、别名、全库/本页场次数、限定在该演员场次里的搜索框、按期排列的场次 */
function renderActorPage(d){
  const r=searchAll([]),F=facet(d,r),res=F.res;const names=d.people,known=names.filter(n=>PI[n]!==undefined),one=known.length===1&&names.length===1?PEOPLE[PI[known[0]]]:null;
  const box=$('results');let h=crumbTo([C_HOME,['演员','#actors']],names.join('、'));
  if(!known.length){h+='<div class="empty">本页里没有叫「'+esc(names.join('、'))+'」的演员。<a href="#actors">看全部演员</a></div>';box.innerHTML=h;show('results');LAST=null;LASTDBG={view:'actor',actor:names.join('、'),acts:0,cards:0,known:false};debug(LASTDBG);return}
  h+='<h2>'+names.map(n=>actorLink(n,'pn plain')).join('、')+(one&&one.g?' <span class="mu">（组合）</span>':'')+'</h2>';
  if(one&&one.al.length)h+='<p class="al">别名：'+one.al.map(esc).join('、')+'</p>';
  if(one){
    if(one.total!==null&&one.total!==undefined){
      const others=Object.keys(one.by).filter(s=>s!==D.seasonId);
      h+='<p class="cnt">全库共 '+one.total+' 场，本页含 '+(one.by[D.seasonId]||one.acts.length)+' 场'+(others.length?'；其他季（本页未包含）：'+others.map(s=>esc(D.seasonName[s]||s)+' '+one.by[s]+' 场').join('、'):'')+'</p>';
    }else h+='<p class="cnt">本页只含 '+esc(D.show)+' '+esc(D.label)+'</p>';
  }else h+='<p class="cnt">本页只含 '+esc(D.show)+' '+esc(D.label)+'</p>';
  h+='<form class="sbox sc" id="sf3"><input id="q3" type="search" placeholder="在 '+esc(names.join('、'))+' 的场次里搜索" autocomplete="off"><button type="submit">搜索</button></form>';
  const seen={};res.forEach(x=>{seen[x.a]=1});const list=Object.keys(seen).map(Number).sort((x,y)=>x-y);
  h+='<div class="facets"><div class="fg"><span class="fl">期数</span><div class="chips">'+epChips(d,F.byEp)+'</div></div>'+(d.ep||d.cat?activeChips(d,'clearep'):'')+'</div>';
  if(!list.length)h+='<div class="empty">这个范围里没有场次。<a data-act="clearep">清除筛选</a></div>';
  else h+=list.map(a=>actCard(a,null,d.cat)).join('');
  box.innerHTML=h;show('results');$('q1').value=d.raw;$('q2').value=d.raw;
  LAST=null;LASTDBG={view:'actor',actor:one?names[0]:names.join('、'),actors:names.length,people:names,query:d.raw,ep:d.ep,cat:d.cat,acts:list.length,results:res.length,
    total:one?one.total:null,aliases:one?one.al:[],cards:box.querySelectorAll('.act').length,crumbs:box.querySelectorAll('.crumbs a').length};
  debug(LASTDBG);
}
/* 期页：按出场顺序列出该期所有场次 */
function renderEpisodePage(d){
  const ep=EPS[d.ep-1],box=$('results');if(!ep){setHash({});return}
  let h=crumbTo([C_HOME,C_SHOW,C_SEASON],'第'+ep.n+'期');
  h+='<h2>'+esc(D.show)+' '+esc(D.label)+' 第'+ep.n+'期</h2><p class="cnt">'+ep.acts.length+' 场 · '+epBits(ep)+' 段，按出场顺序</p>'+(VID?episodeVideos([ep.n]):'')+'<ol class="elist">'+ep.acts.map((ai,k)=>{const a=ACTS[ai];return '<li><div class="act" data-act="open" data-a="'+a.id+'" data-b="1"><div class="ah"><span class="ord">'+(k+1)+'</span>'+actorLink(a.p)+'<span class="tp">'+esc(a.topic)+'</span><span class="ep">'+a.b.length+' 段</span>'+miniVideo(a)+'</div>'+(a.summary?'<div class="sm">'+esc(a.summary)+'</div>':'')+'</div></li>'}).join('')+'</ol>';
  box.innerHTML=h;show('results');$('q1').value='';$('q2').value='';LAST=null;
  LASTDBG={view:'episode',ep:d.ep,acts:ep.acts.length,bits:epBits(ep),cards:box.querySelectorAll('.act').length,order:ep.acts.map((ai,k)=>(k+1)+':'+ACTS[ai].p).join(','),first:ACTS[ep.acts[0]].id,last:ACTS[ep.acts[ep.acts.length-1]].id,crumbs:box.querySelectorAll('.crumbs a').length};
  debug(LASTDBG);
}
/* 季页：列出全部期（数据索引里没有期标题和日期，只显示期号、场数、段数） */
function renderSeasonPage(d){
  const z=SEASON_OF[d.z];if(!z||!z.inc){setHash({z:D.seasonId});return}
  const box=$('results');let h=crumbTo([C_HOME,C_SHOW],D.label);
  h+='<h2>'+esc(D.show)+' '+esc(D.label)+'</h2><p class="cnt">'+EPS.length+' 期 · '+ACTS.length+' 场 · '+BITS.length+' 段（本页包含的全部内容）</p>';
  if(VID)h+=episodeVideos(Object.keys(VID.eps).sort((a,b)=>a-b));
  h+='<ul class="slist">'+EPS.map(ep=>'<li><a class="sitem" href="#e='+ep.n+'"><b>第'+ep.n+'期</b><span class="mu">'+ep.acts.length+' 场 · '+epBits(ep)+' 段</span></a></li>').join('')+'</ul>';
  box.innerHTML=h;show('results');$('q1').value='';$('q2').value='';LAST=null;
  LASTDBG={view:'season',season:d.z,eps:EPS.length,epActs:EPS.map(ep=>ep.acts.length).join(','),cards:box.querySelectorAll('.sitem').length,crumbs:box.querySelectorAll('.crumbs a').length};
  debug(LASTDBG);
}
/* 节目页：从数据索引列出该节目实际有的所有季，只有本页包含的季可点 */
function renderShowPage(d){
  const s=SHOW_OF[d.s];if(!s){setHash({});return}
  const box=$('results');let h=crumbTo([C_HOME],s.name);
  h+='<h2>'+esc(s.name)+'</h2><p class="cnt">共 '+s.seasons.length+' 季 · '+s.seasons.reduce((n,z)=>n+z.acts,0)+' 场；本页只包含 '+esc(D.label)+'</p><ul class="slist">'+s.seasons.map(z=>z.inc?'<li><a class="sitem" href="#z='+enc(z.id)+'"><b>'+esc(s.name+' '+z.label)+'</b><span class="mu">'+z.eps+' 期 · '+z.acts+' 场 · '+z.bits+' 段</span><span class="bd k1">本页包含</span></a></li>':'<li class="off"><b>'+esc(s.name+' '+z.label)+'</b><span class="mu">'+z.eps+' 期 · '+z.acts+' 场 · '+z.bits+' 段</span><span class="bd k0">本页未包含</span></li>').join('')+'</ul>';
  const others=SHOWS.filter(x=>x.id!==s.id);
  if(others.length)h+='<p class="cnt" style="margin-top:16px">其他节目（本页未包含）：'+others.map(x=>esc(x.name)+'（'+x.seasons.length+' 季）').join('、')+'</p>';
  box.innerHTML=h;show('results');$('q1').value='';$('q2').value='';LAST=null;
  LASTDBG={view:'show',show:s.id,seasons:s.seasons.map(z=>z.label).join(','),seasonIds:s.seasons.map(z=>z.id).join(','),included:s.seasons.filter(z=>z.inc).map(z=>z.id).join(','),clickable:box.querySelectorAll('.sitem').length,off:box.querySelectorAll('.off').length,crumbs:box.querySelectorAll('.crumbs a').length};
  debug(LASTDBG);
}
/* 演员列表：按场次数排序 */
function renderActorsPage(){
  const sorted=PEOPLE.slice().sort((a,b)=>b.acts.length-a.acts.length||a.n.localeCompare(b.n,'zh'));
  const box=$('results');let h=crumbTo([C_HOME],'演员');
  h+='<h2>演员 <span class="mu">('+PEOPLE.length+' 位)</span></h2><p class="cnt">'+esc(D.show)+' '+esc(D.label)+'，按场次数排序</p><div class="qs">'+sorted.map(p=>'<a class="q" href="#p='+enc(p.n)+'">'+esc(p.n)+'<span class="n">'+p.acts.length+'</span></a>').join('')+'</div>';
  box.innerHTML=h;show('results');$('q1').value='';$('q2').value='';LAST=null;
  LASTDBG={view:'actors',actors:PEOPLE.length,cards:box.querySelectorAll('.q').length,top:sorted.slice(0,3).map(p=>p.n+':'+p.acts.length).join(','),crumbs:box.querySelectorAll('.crumbs a').length};
  debug(LASTDBG);
}

/* ---------- 阅读页：面包屑，定位到段子，并读完整场 ---------- */
function renderReader(d){
  const ai=ACT_INDEX[d.a];if(ai===undefined){setHash(toHash(d,{a:'',b:0}));return}
  const a=ACTS[ai],M=buildMatchers(d.terms),ep=EPS[a.e-1],pos=ep.acts.indexOf(ai);
  const chars=a.b.reduce((s,bi)=>s+BITS[bi][1].replace(/\s/g,'').length,0);
  const prev=ep.acts[pos-1],next=ep.acts[pos+1];
  const nav='<a data-act="back">← 返回结果</a>'+(prev!==undefined?'<a data-act="open" data-a="'+ACTS[prev].id+'">← 上一场</a>':'')+(next!==undefined?'<a data-act="open" data-a="'+ACTS[next].id+'">下一场 →</a>':'');
  let h='<div class="rnav">'+nav+'</div>';
  h+=crumb([C_HOME,C_SHOW,C_SEASON,epCrumb(a.e),[a.p,'#p='+enc(a.p)]]);
  h+='<h2>'+esc(a.p)+' · '+esc(a.topic)+'</h2><div class="meta">'+esc(D.show)+' '+esc(D.label)+' 第'+a.e+'期 · 本期第'+ORD[ai]+'场 · '+a.b.length+' 个段子 · '+chars+' 字'+(a.raw!==a.p?' · 原稿写法「'+esc(a.raw)+'」':'')+'</div>'+videoBox(a);
  h+='<div class="tagbox"><div class="row"><span class="lb">本场主题</span>'+a.themes.map(c=>'<a class="chip" data-act="c" data-v="'+esc(c)+'">'+esc(c)+'</a>').join(' ')+'</div>'+(a.summary?'<div class="row"><span class="lb">整场总结</span>'+mark(a.summary,M.hl)+'</div>':'')+(a.kws.length?'<div class="row"><span class="lb">代表标签</span>'+a.kws.map(k=>'<a data-act="q" data-v="'+esc(k)+'">#'+esc(k)+'</a>').join(' ')+'</div>':'');
  h+='<details><summary>分段概括（点击跳到对应段子）</summary><ol>'+a.b.map((bi,k)=>'<li><a data-act="jump" data-b="'+(k+1)+'">'+mark(BITS[bi][4],M.hl)+'</a></li>').join('')+'</ol></details></div>';
  h+='<div class="txt">'+a.b.map((bi,k)=>'<div class="bit" id="bit-'+bi+'" data-b="'+(k+1)+'"><span class="bn" data-act="anno" title="第 '+(k+1)+' 段：点看本段标签">'+(k+1)+'</span>'+BITS[bi][1].split('\n').map(l=>'<div class="ln">'+mark(l,M.hl)+'</div>').join('')+'<div class="binfo">'+BITS[bi][3].concat(BITS[bi][2]).map(c=>'<a data-act="q" data-v="'+esc(c)+'">#'+esc(c)+'</a>').join('')+(BITS[bi][4]?'<div>'+mark(BITS[bi][4],M.hl)+'</div>':'')+'</div></div>').join('')+'</div>';
  h+='<div class="rnav">'+nav+'</div>';
  $('reader').innerHTML=h;show('reader');
  const fb=document.createElement('a');fb.className='fback';fb.dataset.act='back';fb.textContent='← 返回结果';$('reader').appendChild(fb);
  const tgt=d.b&&$('bit-'+a.b[d.b-1]);
  if(tgt){tgt.classList.add('target');tgt.scrollIntoView({block:'center'})}else scrollTo(0,0);
  debug({view:'reader',act:a.id,actor:a.p,ep:a.e,bit:d.b,target:!!tgt,targetId:tgt?tgt.id:'',bits:a.b.length,marks:$('reader').querySelectorAll('.txt mark').length,terms:d.terms,
    crumbs:[].map.call($('reader').querySelectorAll('.crumbs a'),x=>decodeURIComponent(x.getAttribute('href'))).join(' | ')});
}

/* ---------- 路由 ---------- */
let LAST_KEY='',SCROLLS={};
function route(){
  let h=parseHash();let d=derive(h);
  /* 查询只写了一个演员的本名/别名：直接进入该演员页，地址栏统一成 #p=本名（别名和本名同一地址） */
  if(!h.a&&!h.p&&!h.e&&!h.c&&!h.s&&!h.z&&!h.actors&&tok(h.q||'').length===1&&isName(tok(h.q)[0])){
    location.replace('#p='+enc(canonOf(tok(h.q)[0])));return   /* file:// 下不能用 replaceState，用 replace 改地址后重新路由 */
  }
  if(h.p&&(h.p||'').split(',').some(t=>canonOf(t)&&canonOf(t)!==t)){location.replace(hashStr(toHash(d,h.a?{a:h.a,b:h.b}:{})));return}
  if(h.a){SCROLLS[LAST_KEY]=SCROLLS[LAST_KEY]||0;renderReader(d);return}
  const key=pageKey(h,d);
  if(key.type==='home'){const back=LAST_KEY!=='home';renderHome();LAST_KEY='home';if(back)scrollTo(0,SCROLLS.home||0);return}
  if(key.str===LAST_KEY){if($('results').hidden){show('results');scrollTo(0,SCROLLS[key.str]||0);if(LASTDBG)debug(LASTDBG)}return}   /* 从阅读页回到同一列表页：结果原样还在 */
  if(key.type==='results'){renderResults(d)}
  else if(key.type==='actor'){renderActorPage(d)}
  else if(key.type==='episode'){renderEpisodePage(d)}
  else if(key.type==='show'){renderShowPage(d)}
  else if(key.type==='season'){renderSeasonPage(d)}
  else if(key.type==='actors'){renderActorsPage()}
  else return;
  LAST_KEY=key.str;scrollTo(0,SCROLLS[key.str]||0)
}
/* 决定当前地址对应哪个页面 */
function pageKey(h,d){
  if(d.a)return {type:'reader',str:'r|'+d.a+'|'+d.b};
  if(h.s)return {type:'show',str:'s|'+h.s};
  if(h.z)return {type:'season',str:'z|'+h.z};
  if(h.actors)return {type:'actors',str:'actors'};
  if(d.terms.length)return {type:'results',str:'q|'+d.terms.join(' ')+'|'+d.people.join(',')+'|'+d.ep+'|'+d.cat};
  if(d.people.length)return {type:'actor',str:'p|'+d.people.join(',')+'|'+d.ep+'|'+d.cat};
  if(d.ep&&!d.cat)return {type:'episode',str:'e|'+d.ep};
  if(d.ep||d.cat)return {type:'results',str:'f|'+d.ep+'|'+d.cat};
  return {type:'home',str:'home'};
}
addEventListener('hashchange',route);

/* ---------- 交互 ---------- */
function submit(v){const d=derive(parseHash());setHash(toHash(Object.assign(d,{raw:v}),{a:'',b:0}))}
['sf1','sf2'].forEach(id=>{$(id).addEventListener('submit',e=>{e.preventDefault();submit($(id==='sf1'?'q1':'q2').value)})});
$('brand').addEventListener('click',e=>{e.preventDefault();setHash({})});
document.addEventListener('click',e=>{
  if(e.target.closest('a[target=_blank]'))return;
  const el=e.target.closest('[data-act]');if(!el)return;const act=el.dataset.act,v=el.dataset.v||'';const d=derive(parseHash());
  if(act==='q'){setHash(toHash(Object.assign(d,{raw:v}),{a:'',b:0}));return}              /* 用标签重新搜索 */
  if(act==='p'){setHash(toHash(Object.assign(d,{raw:dropNames(d.raw,[el.dataset.t.toLowerCase()]),psel:d.psel.concat(el.dataset.p)}),{a:'',b:0}));return}   /* 按提示的演员找 */
  if(act==='actor'){setHash({p:el.dataset.p});return}                                      /* 进入演员页 */
  if(act==='e'){setHash(toHash(Object.assign(d,{ep:+v}),{a:'',b:0}));return}
  if(act==='c'){setHash(toHash(Object.assign(d,{cat:v}),{a:'',b:0}));return}
  if(act==='rp'){setHash(toHash(Object.assign(d,{raw:dropNames(d.raw,[el.dataset.p.toLowerCase(),d.pfrom[el.dataset.p]||'']),psel:d.psel.filter(n=>n!==el.dataset.p)}),{a:'',b:0}));return}   /* 移除演员条件（查询里的别名一并去掉） */
  if(act==='clear'){setHash(toHash(Object.assign(d,{raw:dropNames(d.raw,d.people),psel:[],ep:0,cat:''}),{a:'',b:0}));return}
  if(act==='clearep'){setHash({p:d.psel.join(','),e:0});return}
  if(act==='more'){more();return}
  if(act==='back'){setHash(toHash(d,{a:'',b:0}));return}
  if(act==='open'){SCROLLS[LAST_KEY]=scrollY;setHash(toHash(d,{a:el.dataset.a,b:+el.dataset.b||1}));return}
  if(act==='jump'){const t=$('reader').querySelector('.bit[data-b="'+el.dataset.b+'"]');if(t)t.scrollIntoView({block:'center'});return}
  if(act==='anno'){el.closest('.bit').classList.toggle('openn');return}
});
document.addEventListener('change',e=>{
  const el=e.target.closest('select[data-act]');if(!el)return;const d=derive(parseHash());
  if(el.dataset.act==='psel')setHash(toHash(Object.assign(d,{raw:dropNames(d.raw,d.people),psel:el.value?[el.value]:[]}),{a:'',b:0}));   /* 下拉选演员后，查询里的演员名不再当条件 */
  if(el.dataset.act==='csel')setHash(toHash(Object.assign(d,{cat:el.value}),{a:'',b:0}));
});
/* 离开列表页去别的页面时记住滚动位置，回来时恢复 */
document.addEventListener('click',e=>{if(e.target.closest('a[href^="#"]'))SCROLLS[LAST_KEY]=scrollY});
/* 演员页里的搜索框：范围限定在该演员的场次 */
document.addEventListener('submit',e=>{if(e.target.id==='sf3'){e.preventDefault();const d=derive(parseHash());setHash(toHash(Object.assign(d,{raw:$('q3').value}),{a:'',b:0}))}});
route();
})();
</script>
</body>
</html>
'''


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, out = sys.argv[1], sys.argv[2]
    sid = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else 'dahui-s3'
    vdir = sys.argv[4] if len(sys.argv) > 4 else None
    data, stats = build_data(src, sid, vdir)
    title = '%s %s' % (data['show'], data['label'])
    data_json = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    q = lambda s: urllib.parse.quote(s)

    def qs(items):
        return ''.join('<a class="q" href="#q=%s">%s</a>' % (q(x), x) for x in items)
    eps = ''.join('<a class="q" href="#e=%d">第%d期</a>' % (n, n) for n in range(1, stats['eps'] + 1))
    html = (HTML.replace('__TITLE__', title)
            .replace('__STATS__', '%d 期 · %d 场 · %d 个段子' % (stats['eps'], stats['acts'], stats['bits']))
            .replace('__DATA_JSON__', data_json)
            .replace('__EX1__', qs(EXAMPLES[0][1])).replace('__EX2__', qs(EXAMPLES[1][1])).replace('__EX3__', qs(EXAMPLES[2][1]))
            .replace('__EPS__', eps)
            .replace('__SHOW__', data['show']).replace('__SHOWID__', data['showId']).replace('__SEASONID__', data['seasonId'])
            .replace('__NEPS__', str(stats['eps'])).replace('__NPEOPLE__', str(len(data['people']))))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    print('季：%s（%s）  期 %d · 场 %d · 段子 %d' % (sid, title, stats['eps'], stats['acts'], stats['bits']))
    print('段子有标签 %d / 大类 %d / 概括 %d；场次有总结 %d / 关键词 %d' % (
        stats['bits_tagged'], stats['bits_cats'], stats['bits_summary'], stats['acts_summary'], stats['acts_kws']))
    print('演员 %d 位，其中带别名 %d 位，索引里有全库场次数 %d 位' % (len(data['people']), sum(1 for p in data['people'] if p['al']), sum(1 for p in data['people'] if p['total'] is not None)))
    print('节目索引：%s' % '；'.join('%s（%s）' % (s['name'], '、'.join(z['label'] for z in s['seasons'])) for s in data['shows']))
    print('期字段：%s（无标题/日期字段）' % stats['ep_fields'] if 'title' not in stats['ep_fields'] and 'date' not in stats['ep_fields'] else '期字段：%s' % stats['ep_fields'])
    if data['vid']:
        print('原片链接：场次 %d（另含版本行 %d，抽查标记 %d）；分集 %d' % (
            stats['vid_acts'], stats['vid_versions'], stats['vid_spot'], stats['vid_parts']))
        if stats['vid_spot_bad']: print('抽查标记异常：', stats['vid_spot_bad'])
    print('输出：%s（%.0f KB）' % (out, os.path.getsize(out) / 1024))


if __name__ == '__main__':
    main()
