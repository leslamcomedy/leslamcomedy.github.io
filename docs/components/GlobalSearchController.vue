<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue'
import { withBase } from 'vitepress'

interface SearchAct {
  id: string
  performer: string
  topic: string
  chang: number
  show: { id: string; name: string }
  sea: { id: string; season: number; label: string }
  episode: { id: string; episode: number }
}
interface SearchIndex {
  shows: Array<{
    id: string
    name: string
    seasons: Array<{
      id: string
      season: number
      label: string
      episodes: Array<{ id: string; episode: number; acts: SearchAct[] }>
    }>
  }>
}
interface SearchShard {
  a: Array<[string, number]>
  b: string[]
}

declare global {
  interface Window {
    __SHOWS?: SearchIndex
    __SI?: Record<string, SearchShard>
  }
}

let observer: MutationObserver | undefined
let searchTimer = 0
let queryVersion = 0
const loads = new Map<string, Promise<void>>()
const actById = new Map<string, SearchAct>()

function escapeHtml(text: string) {
  return text.replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]!)
}

function norm(text: string) {
  return text.trim().toLowerCase().replace(/(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])/g, '')
}

function terms(query: string) {
  return norm(query).split(/\s+/).filter(Boolean)
}

function loadAsset(path: string, isLoaded: () => boolean) {
  if (isLoaded()) return Promise.resolve()
  const existing = loads.get(path)
  if (existing) return existing
  const promise = new Promise<void>((resolve, reject) => {
    const script = document.createElement('script')
    script.src = withBase(`/search/data/js/${path}`)
    script.onload = () => resolve()
    script.onerror = () => reject(new Error(`Unable to load transcript search asset: ${path}`))
    document.head.append(script)
  })
  loads.set(path, promise)
  return promise
}

async function loadTranscriptIndex() {
  await loadAsset('shows.js', () => !!window.__SHOWS)
  const index = window.__SHOWS!
  const seasons = index.shows.flatMap((show) => show.seasons)
  seasons.forEach((season) => {
    const show = index.shows.find((entry) => entry.seasons.includes(season))!
    season.episodes.forEach((episode) => episode.acts.forEach((act) => {
      act.show = show
      act.sea = season
      act.episode = episode
      actById.set(act.id, act)
    }))
  })
  await Promise.all(seasons.map((season) => loadAsset(`search/${season.id}.js`, () => !!window.__SI?.[season.id])))
}

function highlight(text: string, queryTerms: string[]) {
  if (!queryTerms.length) return escapeHtml(text)
  const expression = new RegExp(queryTerms.map((term) => term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi')
  let html = ''
  let offset = 0
  for (const match of text.matchAll(expression)) {
    const position = match.index ?? 0
    html += escapeHtml(text.slice(offset, position)) + `<mark>${escapeHtml(match[0])}</mark>`
    offset = position + match[0].length
  }
  return html + escapeHtml(text.slice(offset))
}

function makeSearchHref(query: string, actId: string, line: number) {
  return `${withBase('/transcripts/all-seasons-search.html')}#q=${encodeURIComponent(query)}&a=${encodeURIComponent(actId)}&b=${line}`
}

function findMatches(query: string) {
  const queryTerms = terms(query)
  if (!queryTerms.length) return []
  const matches: Array<{ act: SearchAct; line: number; excerpt: string }> = []
  const seen = new Set<string>()
  for (const [seasonId, shard] of Object.entries(window.__SI ?? {})) {
    if (!shard?.a || !shard?.b) continue
    for (let line = 0; line < shard.b.length; line += 1) {
      const source = shard.b[line]
      const normalized = norm(source)
      if (!queryTerms.every((term) => normalized.includes(term))) continue
      let low = 0
      let high = shard.a.length - 1
      while (low < high) {
        const mid = Math.floor((low + high + 1) / 2)
        if (shard.a[mid][1] <= line) low = mid
        else high = mid - 1
      }
      const act = actById.get(shard.a[low][0])
      if (!act || act.sea.id !== seasonId || seen.has(act.id)) continue
      seen.add(act.id)
      matches.push({ act, line: line - shard.a[low][1] + 1, excerpt: source })
      if (matches.length >= 8) return matches
    }
  }
  return matches
}

function renderMatches(container: HTMLElement, query: string, matches: ReturnType<typeof findMatches>) {
  const heading = document.createElement('div')
  heading.className = 'site-transcript-results-head'
  heading.innerHTML = `<span>综艺逐字稿正文${matches.length ? ` · 命中 ${matches.length}${matches.length === 8 ? '+' : ''} 场` : ''}</span>`
  if (matches.length) {
    const more = document.createElement('a')
    more.className = 'site-transcript-more'
    more.href = `${withBase('/transcripts/all-seasons-search.html')}#q=${encodeURIComponent(query)}`
    more.textContent = '查看更多结果 →'
    heading.append(more)
  }
  const list = document.createElement('div')
  list.className = 'site-transcript-results-list'
  list.setAttribute('role', 'list')
  if (!matches.length) {
    const empty = document.createElement('p')
    empty.className = 'site-transcript-empty'
    empty.textContent = query.trim().length < 2 ? '输入至少两个字，查找综艺场次中的原句。' : '正文中没有匹配台词。'
    list.append(empty)
  }
  for (const { act, line, excerpt } of matches) {
    const link = document.createElement('a')
    link.className = 'site-transcript-hit'
    link.setAttribute('role', 'listitem')
    link.href = makeSearchHref(query, act.id, line)
    link.innerHTML = `<span class="site-transcript-hit-title">${escapeHtml(act.show.name)} · 第${act.sea.season}季 第${act.episode.episode}期 · 第${act.chang}场 · ${escapeHtml(act.performer)}</span><span class="site-transcript-hit-topic">${escapeHtml(act.topic)}</span><span class="site-transcript-hit-excerpt">${highlight(excerpt, terms(query))}</span>`
    link.addEventListener('click', () => document.querySelector<HTMLElement>('.VPLocalSearchBox .backdrop')?.click())
    list.append(link)
  }
  container.replaceChildren(heading, list)
}

async function updateTranscriptResults(container: HTMLElement, query: string, version: number) {
  if (!query.trim()) {
    container.replaceChildren()
    return
  }
  if (query.trim().length < 2) {
    renderMatches(container, query, [])
    return
  }
  container.setAttribute('aria-busy', 'true')
  container.innerHTML = '<p class="site-transcript-loading" role="status">正在检索逐字稿正文…</p>'
  try {
    await loadTranscriptIndex()
    if (version !== queryVersion || !container.isConnected) return
    renderMatches(container, query, findMatches(query))
  } catch (error) {
    if (version !== queryVersion || !container.isConnected) return
    container.innerHTML = '<p class="site-transcript-error" role="status">正文检索暂时不可用，请稍后重试。</p>'
    console.error(error)
  } finally {
    if (version === queryVersion) container.setAttribute('aria-busy', 'false')
  }
}

function installTranscriptResults() {
  const shell = document.querySelector<HTMLElement>('.VPLocalSearchBox .shell')
  const input = shell?.querySelector<HTMLInputElement>('.search-input')
  if (!shell || !input || shell.querySelector('.site-transcript-results')) return

  const panel = document.createElement('section')
  panel.className = 'site-transcript-results'
  panel.setAttribute('aria-label', '综艺逐字稿正文搜索结果')
  panel.setAttribute('aria-live', 'polite')
  panel.setAttribute('aria-busy', 'false')
  const results = shell.querySelector('.results')
  if (results) shell.insertBefore(panel, results)
  else shell.append(panel)

  input.addEventListener('input', () => {
    const query = input.value
    const version = ++queryVersion
    window.clearTimeout(searchTimer)
    searchTimer = window.setTimeout(() => void updateTranscriptResults(panel, query, version), 220)
  })
  void updateTranscriptResults(panel, input.value, ++queryVersion)
}

function openSiteSearch() {
  const screenOpen = document.querySelector('#VPNavScreen')
  if (screenOpen) document.querySelector<HTMLButtonElement>('.VPNavBarHamburger')?.click()
  window.setTimeout(() => {
    document.querySelector<HTMLButtonElement>('.VPNavBarSearch .DocSearch-Button')?.click()
  }, screenOpen ? 50 : 0)
}

onMounted(() => {
  observer = new MutationObserver(installTranscriptResults)
  observer.observe(document.body, { childList: true, subtree: true })
  installTranscriptResults()
  window.addEventListener('site-search-open', openSiteSearch)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  window.removeEventListener('site-search-open', openSiteSearch)
  window.clearTimeout(searchTimer)
})
</script>

<template><span class="site-search-controller" aria-hidden="true"></span></template>

<style>
.VPLocalSearchBox .site-transcript-results {
  display: grid;
  gap: 7px;
  max-height: min(32vh, 260px);
  overflow: auto;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  padding: 8px;
}
.VPLocalSearchBox .site-transcript-results-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 10px;
  color: var(--vp-c-text-2);
  font-size: .75rem;
  font-weight: 600;
}
.VPLocalSearchBox .site-transcript-more { flex: none; font-size: .72rem; }
.VPLocalSearchBox .site-transcript-hit {
  display: grid;
  gap: 2px;
  padding: 7px 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 5px;
  color: var(--vp-c-text-1);
  text-decoration: none;
}
.VPLocalSearchBox .site-transcript-hit:hover,
.VPLocalSearchBox .site-transcript-hit:focus-visible { border-color: var(--vp-c-brand-1); background: var(--vp-c-bg-soft); }
.VPLocalSearchBox .site-transcript-hit-title { color: var(--vp-c-brand-1); font-size: .78rem; font-weight: 600; }
.VPLocalSearchBox .site-transcript-hit-topic { color: var(--vp-c-text-2); font-size: .73rem; }
.VPLocalSearchBox .site-transcript-hit-excerpt { overflow-wrap: anywhere; font-size: .81rem; line-height: 1.45; }
.VPLocalSearchBox .site-transcript-hit mark { border-radius: 2px; background: var(--vp-local-search-highlight-bg); color: var(--vp-local-search-highlight-text); }
.VPLocalSearchBox .site-transcript-empty,
.VPLocalSearchBox .site-transcript-loading,
.VPLocalSearchBox .site-transcript-error { margin: 0; color: var(--vp-c-text-2); font-size: .78rem; }
.VPLocalSearchBox .site-transcript-hit:focus-visible,
.VPLocalSearchBox .site-transcript-more:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
@media (max-width: 420px) {
  .VPLocalSearchBox .site-transcript-results { max-height: 25vh; }
  .VPLocalSearchBox .site-transcript-hit-title { font-size: .72rem; }
}
</style>
