// 首页文字稿推荐名单。数组顺序就是热度排名。
// 排名是编辑判断：先看公开报道里的出圈段子和话题，再看节目名次。它不是播放量榜单。
// 名单只收站内有逐字稿的演员；title 和 quote 照站内原稿，basis 只写 sources 里查得到的事。
export interface HomePick {
  performer: string
  id: string
  title: string
  quote: string
  basis: string
  sources: { label: string; href: string }[]
}

export const homePicks: HomePick[] = [
  {
    performer: '徐志胜',
    id: 'dahui-s4-e01-p09',
    title: '徐志胜-脱口秀大会第4季第1场-长相符合行业要求和直播卖面膜',
    quote: '说志胜你今天负责的产品就是\n卖面膜\n当时我都蒙了\n我说导演就我这个长相\n你让我卖面和卖馍都行',
    basis: '《脱口秀大会》第4季第四名后走红；2022年1月报道称抖音话题“徐志胜”有7.6亿次播放。',
    sources: [{ label: '刺猬公社（钛媒体转载）', href: 'https://www.tmtpost.com/5993979.html' }],
  },
  {
    performer: '李雪琴',
    id: 'dahui-s3-e09-p05',
    title: '李雪琴-脱口秀大会第3季第9场-铁岭、北京和宇宙的尽头',
    quote: '爱因斯坦怎么想的根本就不重要，在我妈眼里宇宙的尽头就是铁岭。',
    basis: '《脱口秀大会》第3季进入总决赛，界面报道称仅第9期播出后就登上四个微博热搜。',
    sources: [{ label: '界面新闻', href: 'https://m.jiemian.com/article/5029766.html' }],
  },
  {
    performer: '杨笠',
    id: 'dahui-s3-e05-p06',
    title: '杨笠-脱口秀大会第3季第5场-普通又自信的男生和友谊没有距离',
    quote: '就是他明明为什么看起来那么普通但是他却可以那么自信？',
    basis: '第3季“普通却自信”段子播出后登上微博热搜。',
    sources: [{ label: '界面新闻', href: 'https://www.jiemian.com/article/5541120.html' }],
  },
  {
    performer: '付航',
    id: 'xidan-s1-e10-p16',
    title: '付航-喜剧之王单口季第1季第16场-猴子与做自己的勇气',
    quote: '就是不管你的出身\n学历 家庭背景\n只要你敢勇敢地做自己\n就总有人会爱你',
    basis: '《喜剧之王单口季》第1季年度总冠军；夺冠两周后的报道称热度和讨论仍在上升。',
    sources: [{ label: '中华网', href: 'https://news.china.com/socialgd/10000169/20241021/47421289.html' }, { label: 'DoNews', href: 'https://www.donews.com/news/detail/9/4585481.html' }],
  },
  {
    performer: '何广智',
    id: 'dahui-s3-e06-p01',
    title: '何广智-脱口秀大会第3季第6场-长得丑、住得远和地铁座位继承法',
    quote: '那种感觉就跟刮奖是一样的，就虽然说你刮奖，虽然说你戴上口罩之后就只露了一双眼睛，但你刮奖，刮出个“谢”来，还接着刮吗，就给它垃圾分类了，就不刮了。',
    basis: '《脱口秀和Ta的朋友们》第2季年度总冠军，《脱口秀大会》第4季季军。',
    sources: [{ label: '新京报', href: 'https://www.bjnews.com.cn/detail/1757053654168739.html' }, { label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '呼兰',
    id: 'dahui-s5-e10-p03',
    title: '呼兰-脱口秀大会第5季第10场-总决赛第二轮：最后5分钟我想说、写稿和看海',
    quote: '我在海边想一天，稿没想出来，人想开了。\n我觉得做大王，有什么意思，我想做大海。',
    basis: '《脱口秀大会》第5季总冠军、第3季季军，《脱口秀和Ta的朋友们》第1季亚军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }, { label: '维基百科《脱口秀和Ta的朋友们》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%92%8CTa%E7%9A%84%E6%9C%8B%E5%8F%8B%E4%BB%AC' }],
  },
  {
    performer: '房主任',
    id: 'xidan-s2-e07-p11',
    title: '房主任-喜剧之王单口季第2季第11场-从村里的信息中心到脱口秀俱乐部客服',
    quote: '当时我们村信息中心\n要选我当下一届的村长的\n这个世界谁懂啊\n我在50岁面对的人生选择\n竟然是\n从政还是从艺',
    basis: '2025年参加《喜剧之王单口季》第2季，界面报道称她凭离婚后出走农村的段子一夜爆红。',
    sources: [{ label: '界面新闻', href: 'https://m.jiemian.com/article/13107013.html' }],
  },
  {
    performer: '王勉',
    id: 'dahui-s3-e02-p16',
    title: '王勉-脱口秀大会第3季第2场-像专业歌手一样报歌名',
    quote: '我就发现那些专业的歌手，他们在唱歌之前啊，不会直接cue（提到）歌名，而会说很长一段话，然后把名字放在最后。',
    basis: '《脱口秀大会》第3季总冠军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '周奇墨',
    id: 'dahui-s3-e06-p02',
    title: '周奇墨-脱口秀大会第3季第6场-现在的小孩和自己的学生时代',
    quote: '对，少儿编程。\n6岁的孩子就让你去学编程。\n我在想6岁的孩子学编程不会很困惑吗？',
    basis: '《脱口秀大会》第4季总冠军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '鸟鸟',
    id: 'dahui-s5-e10-p11',
    title: '鸟鸟-脱口秀大会第5季第10场-总决赛第一轮：快乐五分钟、内向和悲观',
    quote: '我平时的生活状态，只有三种，中悲 大悲 超大悲。\n甚至接受夸奖，我都很难开心，因为我更习惯于，接受批评。',
    basis: '《脱口秀大会》第5季亚军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '翟佳宁',
    id: 'xidan-s3-e10-p09',
    title: '翟佳宁-喜剧之王单口季第3季第10场-人工智能焦虑',
    quote: '为什么特朗普\n疯狂欣赏翟佳宁\n我问了所有的人工智能',
    basis: '《喜剧之王单口季》第2季年度总冠军、第3季亚军。',
    sources: [{ label: '中国网', href: 'http://ent.china.com.cn/2025-09/15/content_43227271.shtml' }, { label: '搜狐', href: 'https://www.sohu.com/a/1072292604_598700' }],
  },
  {
    performer: '庞博',
    id: 'dahui-s2-e10-p04',
    title: '庞博-脱口秀大会第2季第10场-植物人的哥哥',
    quote: '她的哥哥去年因为意外\n现在是一个植物人的一个状态\n就对周围的事情\n都没有什么反应\n但是她哥哥会笑了',
    basis: '《脱口秀大会》第1季总冠军、第4季亚军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '王建国',
    id: 'dahui-s2-e10-p08',
    title: '王建国-脱口秀大会第2季第10场-郊区明星和取悦观众',
    quote: '娱乐圈的郊区\n就是说你可以说我是个明星\n但你说的时候\n心里会非常没有底气',
    basis: '《脱口秀大会》第1、2、3季亚军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '黑灯',
    id: 'xidan-s1-e10-p02',
    title: '黑灯-喜剧之王单口季第1季第2场-盲道与无障碍出行',
    quote: '说有一个地方在修不锈钢的盲道\n不锈钢下完雨之后\n跟溜冰没有任何区别',
    basis: '不锈钢盲道段子引发讨论，报道提到多地随后拆改；《喜剧之王单口季》第3季第三名。',
    sources: [{ label: '都市快报（腾讯新闻）', href: 'https://news.qq.com/rain/a/20241217A09R5Z00' }, { label: '网易号评论', href: 'https://c.m.163.com/news/a/L65Q6MM30517DHHR.html' }],
  },
  {
    performer: '卡姆',
    id: 'dahui-s2-e10-p02',
    title: '卡姆-脱口秀大会第2季第10场-小孩衣服和沙河',
    quote: '我只要一下去\n就会有一大帮黑车司机\n沙河沙河走了走了\n我还一直以为沙河是条狗',
    basis: '《脱口秀大会》第2季总冠军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
  {
    performer: '林简七',
    id: 'xidan-s2-e04-p09',
    title: '林简七-喜剧之王单口季第2季第9场-年龄算不清、小彩旗与幼稚发小',
    quote: '因为我是一个东北孩子\n就在我的世界观里\n它就不存在一个台子上\n它能一人转',
    basis: '《喜剧之王单口季》第3季年度总冠军。',
    sources: [{ label: '搜狐', href: 'https://www.sohu.com/a/1072292604_598700' }],
  },
  {
    performer: '小奇',
    id: 'pengyoumen-s3-e10-p20',
    title: '小奇-脱口秀和Ta的朋友们第3季第163场-中专生写诗与孔雀',
    quote: '去年总决赛\n我讲我小时候想当诗人\n你们记得吗\n太荒谬了 朋友们\n今年有出版社找我出诗集\n早知道说\n想当美国总统了',
    basis: '《脱口秀和Ta的朋友们》第3季年度总冠军。',
    sources: [{ label: '维基百科《脱口秀和Ta的朋友们》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%92%8CTa%E7%9A%84%E6%9C%8B%E5%8F%8B%E4%BB%AC' }, { label: '腾讯新闻', href: 'https://news.qq.com/rain/a/20260829V064YB00' }],
  },
  {
    performer: '毛豆',
    id: 'dahui-s5-e10-p06',
    title: '毛豆-脱口秀大会第5季第10场-总决赛第一轮：学厨、当兵和中华小当家',
    quote: '我说因为热爱，因为烹饪，会给人带来幸福。\n同学都懵了，不是因为咱们，学习不好吗？',
    basis: '《脱口秀大会》第5季季军，《脱口秀和Ta的朋友们》第1季季军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }, { label: '维基百科《脱口秀和Ta的朋友们》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%92%8CTa%E7%9A%84%E6%9C%8B%E5%8F%8B%E4%BB%AC' }],
  },
  {
    performer: '赵晓卉',
    id: 'dahui-s2-e02-p08',
    title: '赵晓卉-脱口秀大会第2季第2场-工友老爸和追星的车间一枝花',
    quote: '在我妈眼里\n再火的男明星\n只要没有编制\n就配不上\n我这种车间一枝花',
    basis: '以“车间女工”身份走红，获《脱口秀大会》第2季“爆梗王”。',
    sources: [{ label: '澎湃号', href: 'https://m.thepaper.cn/newsDetail_forward_21701025' }],
  },
  {
    performer: '小鹿',
    id: 'xidan-s1-e07-p05',
    title: '小鹿-喜剧之王单口季第1季第5场-瘦脸针与普通人',
    quote: '要拍就应该去拍什么\n小普人鱼\n普少女战士',
    basis: '报道称她是《喜剧之王单口季》第1季总决赛的夺冠大热门。',
    sources: [{ label: 'DoNews', href: 'https://www.donews.com/news/detail/9/4585481.html' }],
  },
  {
    performer: '嘻哈',
    id: 'xidan-s2-e01-p17',
    title: '嘻哈-喜剧之王单口季第2季第17场-体育生考空姐与制服刻板印象',
    quote: '很多电视短剧里面\n拍的空姐就是这样\n穿着短裙 丝袜 高跟鞋\n拖着一个飞行箱\n在那个候机楼\n走过去走过来的',
    basis: '《喜剧之王单口季》第2季亚军；空姐丝袜高跟鞋段子被报道称为“爆火”。',
    sources: [{ label: 'DoNews', href: 'https://www.donews.com/news/detail/9/6115698.html' }],
  },
  {
    performer: '思文',
    id: 'dahui-s2-e10-p06',
    title: '思文-脱口秀大会第2季第10场-女厕所和空姐英语',
    quote: '为什么女厕所墙上\n就没有笑话呢\n我想这就是女性做喜剧的障碍吧',
    basis: '《脱口秀大会》第1、2季季军。',
    sources: [{ label: '维基百科《脱口秀大会》赛果表', href: 'https://zh.wikipedia.org/wiki/%E8%84%B1%E5%8F%A3%E7%A7%80%E5%A4%A7%E4%BC%9A' }],
  },
]

const perDay = 3

// 按北京时间的日期换人，和访问者所在时区无关。
export function picksForDate(now: number): HomePick[] {
  const day = Math.floor((now + 8 * 3600_000) / 86400_000)
  // 名单人数不能是 3 的倍数，否则轮换周期会缩短到三分之一。
  return Array.from({ length: perDay }, (_, i) => homePicks[(day * perDay + i) % homePicks.length])
}
