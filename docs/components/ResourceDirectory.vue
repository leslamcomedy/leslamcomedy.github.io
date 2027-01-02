<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { withBase } from 'vitepress'
import { data } from '../data/catalog.data'
import { groups, type Kind } from '../data/catalogGroups'
import { searchActors, searchTranscriptScenes, transcriptSceneHref, type ActorMatch, type TranscriptHit } from './transcriptSearch'
import HomeTranscriptDiscovery from './HomeTranscriptDiscovery.vue'

const props = defineProps<{ recommendedBooks: { href: string; cover?: string }[] }>()
const readingList = computed(() => props.recommendedBooks.map(({ href, cover }) => {
  const book = data.find(item => item.kind === '书籍与手册' && item.href === href)
  if (!book) throw new Error(`推荐书目缺少资料条目 ${href}`)
  return { ...book, cover: cover ?? book.cover }
}))

// Text comes first; these are the site's existing resource kinds and records.
const kinds: Kind[] = ['文字稿', '视频', '播客', '书籍与手册', '喜剧点评与创作解析']
const kindOptions: { value: Kind | ''; label: string }[] = [
  { value: '', label: '全部资料' },
  ...kinds.map(value => ({ value, label: value })),
]
const pageSize = 12
const query = ref('')
const kind = ref<Kind | ''>('文字稿')
const group = ref('')
const limit = ref(pageSize)
const resultHeading = ref<HTMLElement>()
const searchInput = ref<HTMLInputElement>()
const transcriptHits = ref<TranscriptHit[]>([])
const actorMatches = ref<ActorMatch[]>([])
const transcriptBusy = ref(false)
let transcriptTimer = 0
let transcriptQueryVersion = 0

function normalize(text: string) {
  return text.normalize('NFKC').toLowerCase().replace(/\s+/g, '')
}

watch(query, value => {
  kind.value = value.trim() ? '' : '文字稿'
  group.value = ''
  const version = ++transcriptQueryVersion
  window.clearTimeout(transcriptTimer)
  transcriptHits.value = []
  actorMatches.value = []
  transcriptBusy.value = value.trim().length >= 2
  if (!value.trim()) return
  transcriptTimer = window.setTimeout(async () => {
    try {
      const [hits, actors] = await Promise.all([searchTranscriptScenes(value), searchActors(value).catch(() => [])])
      if (version === transcriptQueryVersion) { transcriptHits.value = hits; actorMatches.value = actors }
    } catch (error) {
      if (version === transcriptQueryVersion) { transcriptHits.value = []; actorMatches.value = [] }
      console.error(error)
    } finally {
      if (version === transcriptQueryVersion) transcriptBusy.value = false
    }
  }, 180)
})

const indexed = data.map(item => ({
  item, title: normalize(item.title),
  text: normalize([item.title, item.kind, item.group, item.podcastLabel, item.platform, item.detail, item.keywords, item.source?.label].join(' ')),
}))
const terms = computed(() => query.value.trim().split(/\s+/).filter(Boolean).map(normalize))
const results = computed(() => {
  const hits = indexed.filter(({ item, text }) =>
    (!kind.value || item.kind === kind.value) && (!group.value || item.group === group.value) &&
    terms.value.every(term => text.includes(term)),
  )
  if (terms.value.length) {
    const titleHits = (title: string) => terms.value.filter(term => title.includes(term)).length
    hits.sort((left, right) => titleHits(right.title) - titleHits(left.title))
  }
  return hits.map(({ item }) => item)
})
const subgroups = computed(() => kind.value ? groups[kind.value] : [])
const singleSection = computed(() => Boolean(kind.value && (group.value || !subgroups.value.length)))
const sectionLimit = computed(() => {
  if (singleSection.value) return limit.value
  if (terms.value.length) return pageSize
  if (!kind.value) return 2
  return kind.value === '视频' ? 4 : pageSize
})

const shelves = computed(() => {
  const selected = kind.value ? [kind.value] : kinds
  return selected.flatMap(key => {
    if (key === '书籍与手册' && !terms.value.length && !group.value) {
      const items = kind.value ? results.value : readingList.value
      if (!items.length) return []
      const shown = kind.value ? items.slice(0, sectionLimit.value) : items
      return [{ kind: key, bookPreview: !kind.value, sections: [{ name: '书籍', count: items.length, items: shown }] }]
    }
    const items = results.value.filter(item => item.kind === key)
    if (!items.length) return []
    const size = !kind.value && key === '喜剧点评与创作解析' ? pageSize : sectionLimit.value
    const names = new Set([...groups[key], ...items.map(item => item.group ?? '')])
    const sections = [...names].flatMap(name => {
      const matches = items.filter(item => (item.group ?? '') === name)
      return matches.length ? [{ name, count: matches.length, items: matches.slice(0, size) }] : []
    })
    return [{ kind: key, sections, bookPreview: false }]
  })
})

function selectKind(key: Kind | '', name = '') {
  kind.value = key
  group.value = name
}

const previewFilterHash = '#catalog?'
function restoreFilters() {
  const url = new URL(window.location.href)
  const params = url.protocol === 'file:' && url.hash.startsWith(previewFilterHash)
    ? new URLSearchParams(url.hash.slice(previewFilterHash.length)) : url.searchParams
  query.value = params.get('q') ?? ''
  const type = params.get('type')
  if (type === '手册' || type === '书籍') {
    selectKind('书籍与手册', type === '手册' ? '创作和表演手册' : '书籍')
    return
  }
  const key = type === '创作者' ? '喜剧点评与创作解析' : kinds.find(item => item === type)
  const name = params.get('group') ?? ''
  selectKind(key ?? '文字稿', key && groups[key].includes(name) ? name : '')
}

onMounted(() => {
  restoreFilters()
  window.addEventListener('popstate', restoreFilters)
})
onUnmounted(() => {
  window.removeEventListener('popstate', restoreFilters)
  window.clearTimeout(transcriptTimer)
  transcriptQueryVersion += 1
})

watch([query, kind, group], () => {
  limit.value = pageSize
  const url = new URL(window.location.href)
  const local = url.protocol === 'file:'
  const params = local ? new URLSearchParams() : url.searchParams
  for (const [key, value] of [['q', query.value.trim()], ['type', kind.value], ['group', group.value]]) {
    if (value) params.set(key, value)
    else params.delete(key)
  }
  if (local && (params.size || url.hash.startsWith(previewFilterHash))) {
    url.hash = params.size ? previewFilterHash + params : ''
  }
  if (url.href !== window.location.href) history.replaceState(history.state, '', url)
})

function reset() {
  query.value = ''
  selectKind('文字稿')
  searchInput.value?.focus()
}
async function showResults() {
  await nextTick()
  resultHeading.value?.focus()
  resultHeading.value?.scrollIntoView({ block: 'start' })
}
function submitSearch() {
  showResults()
}
function openSection(key: Kind, name: string) {
  selectKind(key, name)
  showResults()
}
function destination(href: string) {
  return href.startsWith('/') ? withBase(href) : href
}
</script>

<template>
  <div class="directory">
    <header class="directory-top">
      <p class="directory-eyebrow">慕尼黑乐咔喜剧 · 资料库</p>
      <h1>想找哪一段脱口秀？</h1>
      <p class="directory-intro"><span>脱口秀大会、脱口秀和Ta的朋友们、喜剧之王单口季文字稿、视频全集！</span><span>乐咔整理的脱口秀相关播客、书籍、视频</span></p>
      <form role="search" aria-label="搜索已收录资料" class="directory-search" @submit.prevent="submitSearch">
        <span class="vpi-search" aria-hidden="true"></span>
        <input id="recommendation-search" ref="searchInput" v-model="query" type="search" aria-label="搜索已收录的资料"
          placeholder="搜已收录的节目、演员、作品或主题" enterkeyhint="search" />
        <button type="submit">搜索</button>
      </form>
      <p class="search-hint">输入台词、演员、作品或资源名，逐字稿正文与站内资料一起显示结果。</p>
      <div class="formats" role="tablist" aria-label="资料类型筛选">
        <button v-for="option in kindOptions" :key="option.label" type="button" role="tab" :aria-selected="kind === option.value"
          :aria-controls="'catalog-panel'" @click="selectKind(option.value)">{{ option.label }}</button>
      </div>
    </header>

    <section id="catalog-panel" class="catalog" role="tabpanel" :aria-label="kind || '全部资料'">
      <div class="catalog-heading">
        <div>
          <h2 id="catalog-heading" ref="resultHeading" tabindex="-1">{{ terms.length ? `搜索结果 · ${kind || '全部资料'}` : kind }}</h2>
          <p v-if="kind === '文字稿' && !terms.length" class="catalog-intro">文字稿收录演出逐字记录。</p>
          <p v-else-if="kind">由慕尼黑乐咔喜剧筛选整理，持续补充。</p>
        </div>
        <a class="contribute-link" :href="withBase('/contribute.html')">推荐资料 ↗</a>
      </div>
      <HomeTranscriptDiscovery v-if="!terms.length && (kind === '文字稿' || !kind)" :expanded="kind === '文字稿'" />
      <div v-if="subgroups.length" class="subfilters" role="group" :aria-label="kind + '分类'">
        <button type="button" :aria-pressed="!group" @click="group = ''">全部{{ kind }}</button>
        <button v-for="name in subgroups" :key="name" type="button" :aria-pressed="group === name" @click="group = name">{{ name }}</button>
      </div>
      <div class="result-line">
        <p role="status" aria-live="polite">{{ terms.length ? `${actorMatches.length ? `演员 ${actorMatches.length} 位 · ` : `${results.length} 条站内资料 · `}${transcriptHits.length}${transcriptBusy ? '+' : ''} 场综艺文字稿` : group ? `匹配 ${results.length} 条` : `已收录 ${results.length} 条` }}</p>
        <button v-if="query || group" type="button" @click="reset">清除搜索</button>
      </div>
      <section v-if="terms.length" class="transcript-hits" aria-label="综艺文字稿正文命中" aria-live="polite" :aria-busy="transcriptBusy">
        <div v-for="actor in actorMatches" :key="actor.name" class="actor-card">
          <span class="actor-card-avatar" aria-hidden="true">{{ Array.from(actor.name)[0] }}</span>
          <span class="actor-card-body">
            <span class="actor-card-name">{{ actor.name }}<span class="actor-card-tag">演员</span></span>
            <span class="actor-card-meta">共 {{ actor.count }} 场文字稿<template v-if="actor.summary"> · {{ actor.summary }}</template></span>
          </span>
          <a class="actor-card-link" :href="actor.href">查看 Ta 的全部文稿 →</a>
        </div>
        <h3>综艺文字稿正文 <span v-if="transcriptHits.length">· 命中 {{ transcriptHits.length }} 场</span></h3>
        <p v-if="transcriptBusy" class="transcript-search-status">正在检索逐字稿正文…</p>
        <p v-else-if="!transcriptHits.length && !actorMatches.length" class="transcript-search-status">正文中没有匹配台词或演员。</p>
        <a v-for="hit in transcriptHits" :key="hit.id" class="transcript-hit" :href="transcriptSceneHref(query, hit)">
          <span class="transcript-hit-title">{{ hit.show }} · 第{{ hit.season }}季 第{{ hit.episode }}期 · 第{{ hit.actNo }}场 · {{ hit.performer }} · {{ hit.matchKind }}匹配</span>
          <span class="transcript-hit-topic">{{ hit.topic }}</span>
          <span class="transcript-hit-excerpt">{{ hit.excerpt }}</span>
        </a>
      </section>
      <section v-for="shelf in shelves" :key="shelf.kind" class="shelf" :class="{ 'book-preview': shelf.bookPreview }" :aria-label="shelf.kind">
        <div v-for="section in shelf.sections" :key="section.name" class="resource-section">
          <div v-if="section.name && !shelf.bookPreview && subgroups.length > 1" class="group-heading">
            <h3>{{ section.name }}</h3><span>{{ section.count }} 条</span>
          </div>
          <component :is="shelf.bookPreview ? 'ol' : 'ul'" class="resources" :class="{ 'book-grid': section.name === '书籍' }">
            <li v-for="item in section.items" :key="item.href">
              <a class="entry" :href="destination(item.href)">
                <img v-if="item.cover" :src="withBase(item.cover)" alt="" width="112" height="156" decoding="async" />
                <div class="entry-info">
                  <span v-if="item.podcastLabel" class="podcast-label">{{ item.podcastLabel }}</span>
                  <span class="entry-title resource-link-title">{{ item.title }}</span>
                  <template v-if="!shelf.bookPreview">
                    <p v-if="item.detail">{{ item.detail }}</p>
                    <span class="metadata">{{ item.platform }}</span>
                  </template>
                </div>
              </a>
              <a v-if="!shelf.bookPreview && item.source" class="source" :href="item.source.href">{{ item.source.label }}</a>
            </li>
          </component>
          <button v-if="!shelf.bookPreview && section.count > section.items.length && !singleSection" class="see-all" type="button"
            :aria-label="`查看${section.name || shelf.kind}的全部 ${section.count} 条资料`"
            @click="openSection(shelf.kind, section.name)">查看全部 {{ section.count }} 条 <span aria-hidden="true">→</span></button>
        </div>
      </section>
      <div v-if="!results.length && !transcriptHits.length && !transcriptBusy" class="empty">
        <h3>站内资料和综艺文字稿中暂未找到匹配项</h3>
        <p>可以换个关键词，或清除搜索继续浏览。</p>
      </div>
      <button v-if="singleSection && results.length > limit" class="load-more" type="button" @click="limit += pageSize">
        再显示 {{ Math.min(pageSize, results.length - limit) }} 条
      </button>
    </section>
  </div>
</template>

<style scoped>
.directory { --ink: #20211e; --rule: var(--vp-c-divider); width: min(100%, 1184px); margin-inline: auto; padding: 27px clamp(20px, 4vw, 56px) 28px; color: var(--vp-c-text-1); }
.directory-top { display: flex; flex-direction: column; align-items: flex-start; }
.directory-eyebrow { margin: 0 0 7px; color: var(--vp-c-brand-1); font-size: .75rem; font-weight: 750; letter-spacing: .08em; }
.directory-top h1 { margin: 0; font-size: clamp(1.8rem, 4vw, 2.5rem); line-height: 1.2; letter-spacing: -.04em; }
.directory-intro { max-width: 660px; margin: 10px 0 0; color: var(--vp-c-text-2); }
.directory-intro span { display: block; white-space: nowrap; }
.directory-search { width: min(100%, 760px); margin-top: 21px; border: 1px solid #d5d5d5; display: flex; align-items: center; gap: 10px; padding: 6px 6px 6px 14px; background: var(--vp-c-bg); color: var(--ink); border-radius: 12px; box-shadow: 0 4px 20px #0000000a; }
.directory-search:focus-within { border-color: #b59600; box-shadow: 0 0 0 4px #ffd5002a; }
.directory-search .vpi-search { flex: none; width: 19px; height: 19px; color: #777; }
.directory-search input { flex: 1; min-width: 0; width: 100%; color: var(--vp-c-text-1); background: transparent; font-size: 16px; outline: none; }
.directory-search input::placeholder { color: #909090; opacity: 1; }
.directory-search button { flex: none; min-height: 40px; padding: 0 19px; border-radius: 8px; background: #ffd500; color: #111; font-size: .9375rem; font-weight: 700; }
.directory-search button:hover { background: #ebc500; }
.search-hint { margin: 7px 0 0; color: var(--vp-c-text-2); font-size: .78rem; }
.search-hint a { margin-left: .5rem; color: var(--vp-c-brand-1); text-decoration: underline; text-underline-offset: 3px; }
.catalog { margin-top: 23px; }
.catalog-heading { display: flex; align-items: end; justify-content: space-between; gap: 12px; }
.catalog-heading h2 { margin: 0; font-size: clamp(1.2rem, 2vw, 1.5rem); font-weight: 750; line-height: 1.4; letter-spacing: -.02em; scroll-margin-top: 90px; }
.catalog-heading p { margin: 4px 0 0; color: var(--vp-c-text-2); font-size: .82rem; }
.contribute-link, .result-line button, .source { font-size: .875rem; text-decoration: underline; text-underline-offset: 4px; }
.formats { display: flex; flex-wrap: nowrap; gap: 4px; margin: 17px 0 0; border-bottom: 1px solid var(--rule); overflow-x: auto; scrollbar-width: none; }
.formats button { flex: none; border: 0; border-bottom: 2px solid transparent; border-radius: 0; background: transparent; min-height: 42px; padding: 7px 14px; color: var(--vp-c-text-2); font-size: .9rem; font-weight: 550; }
.formats button:hover { color: var(--vp-c-text-1); }
.formats button[aria-selected=true] { border-bottom-color: #d6b400; color: var(--vp-c-text-1); font-weight: 700; }
.subfilters { display: flex; flex-wrap: wrap; gap: 0 14px; padding: 3px 0; }
.subfilters button { min-height: 40px; border-bottom: 2px solid transparent; color: var(--vp-c-text-2); font-size: .875rem; }
.subfilters button:hover { color: var(--vp-c-text-1); }
.subfilters button[aria-pressed=true] { border-color: var(--vp-c-brand-1); color: var(--vp-c-text-1); font-weight: 650; }
.result-line { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 34px; color: var(--vp-c-text-2); font-size: .8rem; }
.result-line p { margin: 0; }
.transcript-hits { display: grid; gap: 8px; margin: 4px 0 18px; }
.transcript-hits h3 { margin: 0; font-size: .96rem; }
.transcript-hits h3 span { color: var(--vp-c-text-2); font-size: .78rem; font-weight: 500; }
.transcript-search-status { margin: 0; color: var(--vp-c-text-2); font-size: .82rem; }
.transcript-hit { display: grid; gap: 3px; padding: 11px 13px; border: 1px solid var(--rule); border-radius: 9px; background: var(--vp-c-bg); color: var(--vp-c-text-1); text-decoration: none; }
.transcript-hit:hover, .transcript-hit:focus-visible { border-color: var(--vp-c-brand-1); background: var(--vp-c-bg-soft); }
.transcript-hit-title { color: var(--vp-c-brand-1); font-size: .82rem; font-weight: 700; }
.transcript-hit-topic { color: var(--vp-c-text-2); font-size: .76rem; }
.transcript-hit-excerpt { overflow-wrap: anywhere; font-size: .9rem; line-height: 1.55; }
.shelf { margin: 2px 0 20px; }
.resource-section + .resource-section { margin-top: 17px; }
.group-heading { display: flex; align-items: baseline; gap: 10px; padding: 10px 0 3px; }
.group-heading h3 { margin: 0; font-size: .95rem; line-height: 1.5; font-weight: 700; }
.group-heading span, .metadata { color: var(--vp-c-text-2); font-size: .78rem; }
.resources { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 12px; }
.resources li { min-width: 0; list-style: none; }
.resources li:not(.feature-wrap) { border: 1px solid var(--rule); border-radius: 11px; background: var(--vp-c-bg); padding: 0 16px; box-shadow: 0 2px 6px #00000005; transition: border-color .15s, transform .15s; }
.resources li:not(.feature-wrap):hover { border-color: #d2b000; transform: translateY(-1px); }
.entry { display: flex; gap: 12px; align-items: flex-start; min-height: 100px; padding: 14px 0 11px; }
.entry-info { min-width: 0; }
.podcast-label { display: block; margin-bottom: 4px; color: var(--vp-c-text-2); font-size: .8rem; font-weight: 600; }
.entry-title { display: block; font-weight: 650; font-size: 1rem; line-height: 1.5; overflow-wrap: anywhere; }
.metadata { display: block; margin-top: 4px; line-height: 1.5; }
.entry p { margin: 5px 0 0; color: var(--vp-c-text-2); font-size: .8rem; line-height: 1.5; }
.source { display: inline-flex; align-items: center; min-height: 28px; color: var(--vp-c-brand-1); }
.feature-card { display: flex; flex-direction: column; align-items: flex-start; min-height: 146px; padding: 17px 20px; border: 1px solid #eadb89; border-radius: 11px; background: linear-gradient(112deg, #fff9d8, var(--vp-c-bg) 70%); color: var(--vp-c-text-1); box-shadow: 0 2px 6px #00000005; }
.feature-badge { padding: 2px 8px; border-radius: 999px; background: #fff1a8; color: #5a4900; font-size: .7rem; font-weight: 700; }
.feature-title { margin-top: 7px; font-size: 1.08rem; font-weight: 700; line-height: 1.4; }
.feature-detail { margin-top: 5px; color: var(--vp-c-text-2); font-size: .8rem; line-height: 1.5; }
.feature-action { margin-top: auto; padding-top: 8px; color: var(--vp-c-brand-1); font-size: .8rem; font-weight: 650; }
.book-grid { grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px clamp(12px, 2vw, 24px); }
.book-grid .entry { flex-direction: column; justify-content: flex-start; gap: 10px; }
.book-grid img { display: block; width: 100%; height: clamp(138px, 15vw, 172px); padding: 8px; object-fit: contain; border-radius: 6px; background: var(--vp-c-bg-soft); }
.book-grid .entry-title { font-size: .9rem; }
.book-preview { margin: 8px 0 16px; }
.book-preview .book-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: clamp(6px, 2vw, 20px); }
.book-preview li { padding-bottom: 0; }
.book-preview .entry { flex-direction: row; align-items: center; justify-content: flex-start; gap: 8px; min-height: 0; padding: 6px 0; }
.book-preview img { flex: none; width: 46px; height: 62px; padding: 0; border-radius: 2px; background: transparent; }
.book-preview .entry-title { font-size: .84rem; line-height: 1.35; }
.see-all { min-height: 36px; padding: 4px 0; color: var(--vp-c-brand-1); font-size: .85rem; font-weight: 600; text-decoration: underline; text-underline-offset: .2em; }
.load-more { display: block; margin: 22px auto 0; padding: 6px 28px; border: 1px solid var(--rule); border-radius: 7px; background: var(--vp-c-bg); }
.empty { padding: 30px 0; border-block: 1px solid var(--rule); }
.empty h3 { font-weight: 650; }
.empty p { margin-top: 6px; color: var(--vp-c-text-2); }
.directory :is(a, button, h2):focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 3px; }
@media (max-width: 760px) {
  .directory { padding: 21px 16px 20px; }
  .directory-intro { font-size: clamp(.56rem, 2.8vw, .7rem); }
  .resources { grid-template-columns: 1fr; gap: 8px; }
  .book-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .formats { margin-top: 14px; margin-inline: -16px; padding-inline: 8px; }
  .formats button { padding-inline: 11px; }
  .directory-search { padding-left: 9px; gap: 6px; }
  .directory-search button { padding-inline: 13px; }
  .catalog-heading { align-items: flex-start; }
  .catalog-heading p { font-size: .76rem; }
  .resources li:not(.feature-wrap) { padding-inline: 14px; }
  .entry { min-height: 0; }
  .feature-card { min-height: 0; padding: 16px; }
}
@media (max-width: 520px) {
  .book-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .catalog { margin-top: 16px; }
  .contribute-link { font-size: .78rem; }
  .search-hint { line-height: 1.5; }
  .search-hint a { display: inline-block; margin-left: 0; }
}
</style>
