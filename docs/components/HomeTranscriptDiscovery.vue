<script setup lang="ts">
import { onMounted, onUnmounted, ref, shallowRef } from 'vue'
import { withBase } from 'vitepress'
import { picksForDate } from '../data/homePicks'
import { data as topics } from '../data/topics.data'

defineProps<{ expanded: boolean }>()

const shows = [
  { id: 'dahui', name: '脱口秀大会', seasons: [1, 2, 3, 4, 5] },
  { id: 'pengyoumen', name: '脱口秀和Ta的朋友们', seasons: [1, 2, 3] },
  { id: 'xidan', name: '喜剧之王单口季', seasons: [1, 2, 3] },
]

// 构建时不知道访问日期，挂载后才换成当天的名单；挂载前先占位隐藏。
const picks = shallowRef(picksForDate(0))
const ready = ref(false)
function refresh() {
  picks.value = picksForDate(Date.now())
  ready.value = true
}
onMounted(() => {
  refresh()
  // 页面挂着过夜后切回来时换到新的一天。
  document.addEventListener('visibilitychange', refresh)
})
onUnmounted(() => document.removeEventListener('visibilitychange', refresh))

function showHref(id: string) {
  return withBase(`/transcripts/all-seasons-search.html#s=${id}`)
}
function seasonHref(show: string, season: number) {
  return withBase(`/transcripts/all-seasons-search.html#s=${show}&z=${show}-s${season}`)
}
function topicHref(name: string) {
  return withBase(`/transcripts/all-seasons-search.html#c=${encodeURIComponent(name)}`)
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

    <div v-if="expanded" class="topic-index">
      <h3>按主题浏览</h3>
      <div class="topic-links">
        <a v-for="topic in topics" :key="topic.name" :href="topicHref(topic.name)" :title="topic.desc">{{ topic.name }} {{ topic.n }}</a>
      </div>
    </div>

    <div class="pick-list" :class="{ pending: !ready }">
      <h3>{{ expanded ? '代表段子' : '文字稿推荐' }}</h3>
      <a v-for="pick in (expanded ? picks : picks.slice(0, 2))" :key="pick.id" class="pick-card" :href="actHref(pick.id)">
        <span class="pick-title">{{ pick.title }}</span>
        <span v-if="expanded" class="pick-quote">“{{ pick.quote }}”</span>
      </a>
    </div>
  </section>
</template>

<style scoped>
.home-transcript-discovery { display: grid; gap: 14px; margin: 0 0 16px; }
.home-transcript-discovery h3 { margin: 0 0 7px; color: var(--vp-c-text-1); font-size: .92rem; }
.show-index, .topic-index, .pick-list { min-width: 0; }
.show-row { display: grid; grid-template-columns: minmax(150px, .7fr) minmax(0, 1.3fr); gap: 8px 14px; align-items: baseline; padding: 7px 0; border-top: 1px solid var(--vp-c-divider); }
.show-name { color: var(--vp-c-text-1); font-weight: 650; text-decoration: none; }
.season-links { display: flex; flex-wrap: wrap; gap: 5px 12px; }
.season-links a { font-size: .85rem; }
.topic-links { display: flex; flex-wrap: wrap; }
.topic-links a { margin: 2px 4px 2px 0; padding: 0 7px; border: 1px solid var(--vp-c-divider); border-radius: 9px; color: var(--vp-c-brand-1); font-size: .74rem; line-height: 2.1; text-decoration: underline; text-underline-offset: .15em; }
.topic-links a:hover, .topic-links a:focus-visible { border-color: var(--vp-c-brand-1); color: var(--vp-c-text-1); }
.pick-list { display: grid; gap: 6px; }
.pick-list.pending { visibility: hidden; }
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
