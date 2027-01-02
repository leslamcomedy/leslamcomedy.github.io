<script setup lang="ts">
import { withBase } from 'vitepress'

defineProps<{ expanded: boolean }>()

const shows = [
  { id: 'dahui', name: '脱口秀大会', seasons: [1, 2, 3, 4, 5] },
  { id: 'pengyoumen', name: '脱口秀和Ta的朋友们', seasons: [1, 2, 3] },
  { id: 'xidan', name: '喜剧之王单口季', seasons: [1, 2, 3] },
]

const picks = [
  {
    performer: '何广智',
    title: '何广智-脱口秀大会第3季第6场-长得丑、住得远和地铁座位继承法',
    id: 'dahui-s3-e06-p01',
    quote: '那种感觉就跟刮奖是一样的，就虽然说你刮奖，虽然说你戴上口罩之后就只露了一双眼睛，但你刮奖，刮出个“谢”来，还接着刮吗，就给它垃圾分类了，就不刮了。',
  },
  {
    performer: '呼兰',
    title: '呼兰-脱口秀大会第4季第1场-行业内卷和会说话的鹦鹉',
    id: 'dahui-s4-e01-p02',
    quote: '我第一次看见徐志胜\n我的感受就是\n当时我害怕极了\n我说这是三体人\n打过来了吗',
  },
  {
    performer: '翟佳宁',
    title: '翟佳宁-喜剧之王单口季第3季第10场-人工智能焦虑',
    id: 'xidan-s3-e10-p09',
    quote: '为什么特朗普\n疯狂欣赏翟佳宁\n我问了所有的人工智能',
  },
]

function showHref(id: string) {
  return withBase(`/transcripts/all-seasons-search.html#s=${id}`)
}
function seasonHref(show: string, season: number) {
  return withBase(`/transcripts/all-seasons-search.html#s=${show}&z=${show}-s${season}`)
}
function actHref(id: string) {
  return withBase(`/transcripts/all-seasons-search.html#a=${id}`)
}
</script>

<template>
  <section class="home-transcript-discovery" :class="{ expanded }" aria-label="综艺文字稿推荐">
    <div v-if="expanded" class="show-index">
      <h3>综艺逐字稿</h3>
      <div v-for="show in shows" :key="show.id" class="show-row">
        <a class="show-name" :href="showHref(show.id)">{{ show.name }}</a>
        <div class="season-links" :aria-label="`${show.name}各季`">
          <a v-for="season in show.seasons" :key="season" :href="seasonHref(show.id, season)">第{{ season }}季</a>
        </div>
      </div>
    </div>

    <div class="pick-list">
      <h3>{{ expanded ? '代表段子' : '文字稿推荐' }}</h3>
      <a v-for="pick in (expanded ? picks : picks.filter(item => item.performer !== '何广智') )" :key="pick.id" class="pick-card" :href="actHref(pick.id)">
        <span class="pick-title">{{ pick.title }}</span>
        <span v-if="expanded" class="pick-quote">“{{ pick.quote }}”</span>
      </a>
    </div>
  </section>
</template>

<style scoped>
.home-transcript-discovery { display: grid; gap: 14px; margin: 0 0 16px; }
.home-transcript-discovery h3 { margin: 0 0 7px; color: var(--vp-c-text-1); font-size: .92rem; }
.show-index, .pick-list { min-width: 0; }
.show-row { display: grid; grid-template-columns: minmax(150px, .7fr) minmax(0, 1.3fr); gap: 8px 14px; align-items: baseline; padding: 7px 0; border-top: 1px solid var(--vp-c-divider); }
.show-name { color: var(--vp-c-text-1); font-weight: 650; text-decoration: none; }
.season-links { display: flex; flex-wrap: wrap; gap: 5px 12px; }
.season-links a { font-size: .85rem; }
.pick-list { display: grid; gap: 6px; }
.pick-list h3 { margin-bottom: 0; }
.pick-card { display: grid; gap: 3px; padding: 8px 10px; border: 1px solid var(--vp-c-divider); border-radius: 8px; background: var(--vp-c-bg-soft); color: var(--vp-c-text-1); text-decoration: none; }
.pick-card:hover, .pick-card:focus-visible { border-color: var(--vp-c-brand-1); }
.pick-title { color: var(--vp-c-brand-1); font-size: .84rem; font-weight: 650; }
.pick-quote { white-space: pre-line; font-size: .84rem; line-height: 1.5; }
@media (max-width: 640px) {
  .home-transcript-discovery { gap: 11px; margin-bottom: 13px; }
  .show-row { grid-template-columns: 1fr; gap: 3px; padding: 6px 0; }
  .season-links { gap: 4px 11px; }
  .pick-card { padding: 7px 9px; }
}
</style>
