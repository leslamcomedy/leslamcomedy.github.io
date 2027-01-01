---
layout: page
sidebar: false
aside: false
title: 乐咔喜剧主页
titleTemplate: 资料库
description: 慕尼黑乐咔喜剧筛选推荐的演出、文字稿、视频、播客、书籍与创作手册。从乐咔的选择中，发现值得看、读、听的喜剧内容。
recommendedBooks:
  - href: https://yes1am.github.io/stand-up-comedy/
    cover: /book-covers/handbook-v1.1.png
  - href: https://weread.qq.com/web/bookDetail/13b32ff0811e7e4c5g018897
  - href: https://weread.qq.com/web/bookDetail/83432cc0813ab7406g014dbc
# 首页顶部「最近更新」：新的写在最前面，日期加引号，保留最近几条即可。label 是节目或栏目名，可省略。
# fullLoad: true 用于 public/ 下的静态页面，让链接整页加载。
recentUpdates:
  - date: '2027-01-01'
    action: 新增文字稿
    label: 脱口秀大会 第3季
    title: 全文搜索（134 场）
    href: /search/dahui-s3.html
    fullLoad: true
  - date: '2026-12-27'
    action: 新增播客
    label: 基本无害
    title: 和周奇墨石老板聊聊创作和生活
    href: /podcasts#和周奇墨石老板聊聊创作和生活
  - date: '2026-12-15'
    action: 新增播客
    label: 基本无害
    title: 脱口秀的文学性和思乡的大作家！
    href: /podcasts#脱口秀的文学性和思乡的大作家
  - date: '2026-12-14'
    action: 新增播客
    label: 玲珑塔门市部
    title: 对话纪鹏：脱口秀老中医，专治段子没前提！
    href: /podcasts#对话纪鹏-脱口秀老中医-专治段子没前提
  - date: '2026-12-14'
    action: 新增播客
    label: 日谈公园
    title: 童漠男：王医生，我可找着你了！
    href: /podcasts#童漠男-王医生-我可找着你了
---

<script setup>
import { useData } from 'vitepress'
import RecentUpdates from './components/RecentUpdates.vue'
import ResourceDirectory from './components/ResourceDirectory.vue'
import UpdateHistory from './components/UpdateHistory.vue'

const { frontmatter } = useData()
</script>

<main>
<RecentUpdates :items="frontmatter.recentUpdates" />
<ResourceDirectory :recommended-books="frontmatter.recommendedBooks" />
<UpdateHistory :initial="frontmatter.updates">

- **2026 年 11 月 22 日 19:23** · 新增[喜剧点评与创作解析](/comedy-channels)和[免费喜剧资料](/comedy-resources)，更新[书籍与手册](/books)
- **2026 年 11 月 20 日 21:45** · 添加播客[《一言不合》：你就这么用开放麦啊？](https://www.xiaoyuzhoufm.com/episode/5eff02a46d76607427667101)
- **2026 年 11 月 16 日 23:18** · 补充[邱瑞](/transcripts/qiurui)、[刁鑫](/transcripts/diaoxin)文字稿和[单立人视频合集](/danliren)
- **2026 年 11 月 16 日 22:56** · 添加播客[《一言不合》：单口喜剧废料处理厂](https://www.xiaoyuzhoufm.com/episode/5e280fab418a84a0461fac4e)

</UpdateHistory>
</main>
