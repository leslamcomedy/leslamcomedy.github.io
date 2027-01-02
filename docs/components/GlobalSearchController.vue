<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue'
import { searchActors, searchTranscriptScenes, transcriptSceneHref, type ActorMatch, type TranscriptHit } from './transcriptSearch'

let observer: MutationObserver | undefined
let searchTimer = 0
let queryVersion = 0

function escapeHtml(text: string) {
  return text.replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]!)
}

function highlight(text: string, query: string) {
  const terms = query.normalize('NFKC').trim().toLowerCase().split(/\s+/).filter(Boolean)
  const expression = new RegExp(terms.map(term => term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi')
  let html = ''
  let offset = 0
  for (const match of text.matchAll(expression)) {
    const position = match.index ?? 0
    html += escapeHtml(text.slice(offset, position)) + `<mark>${escapeHtml(match[0])}</mark>`
    offset = position + match[0].length
  }
  return html + escapeHtml(text.slice(offset))
}

function actorCard(actor: ActorMatch) {
  const card = document.createElement('div')
  card.className = 'actor-card'
  card.innerHTML = `<span class="actor-card-avatar" aria-hidden="true">${escapeHtml(Array.from(actor.name)[0] ?? '')}</span><span class="actor-card-body"><span class="actor-card-name">${escapeHtml(actor.name)}<span class="actor-card-tag">演员</span></span><span class="actor-card-meta">共 ${actor.count} 场文字稿${actor.summary ? ` · ${escapeHtml(actor.summary)}` : ''}</span></span>`
  const link = document.createElement('a')
  link.className = 'actor-card-link'
  link.href = actor.href
  link.textContent = '查看 Ta 的全部文稿 →'
  link.addEventListener('click', () => document.querySelector<HTMLElement>('.VPLocalSearchBox .backdrop')?.click())
  card.append(link)
  return card
}

function renderMatches(container: HTMLElement, query: string, hits: TranscriptHit[], actors: ActorMatch[] = []) {
  const heading = document.createElement('div')
  heading.className = 'site-transcript-results-head'
  const count = `${hits.length}${hits.length === 8 ? '+' : ''}`
  heading.innerHTML = actors.length
    ? `<span>演员 ${actors.length} 位 · ${count} 场综艺文字稿</span>`
    : `<span>综艺逐字稿正文${hits.length ? ` · 命中 ${count} 场` : ''}</span>`
  if (hits.length) {
    const more = document.createElement('a')
    more.className = 'site-transcript-more'
    more.href = `/transcripts/all-seasons-search.html#q=${encodeURIComponent(query)}`
    more.textContent = '查看更多结果 →'
    heading.append(more)
  }
  const list = document.createElement('div')
  list.className = 'site-transcript-results-list'
  list.setAttribute('role', 'list')
  if (!hits.length) {
    const empty = document.createElement('p')
    empty.className = 'site-transcript-empty'
    empty.textContent = query.trim().length < 2 ? '输入至少两个字，查找综艺场次中的原句。' : '正文中没有匹配台词。'
    list.append(empty)
  }
  for (const hit of hits) {
    const link = document.createElement('a')
    link.className = 'site-transcript-hit'
    link.setAttribute('role', 'listitem')
    link.href = transcriptSceneHref(query, hit)
    const label = hit.matchKind === '正文' ? '正文匹配' : hit.matchKind === '演员' ? '演员匹配' : '场次匹配'
    link.innerHTML = `<span class="site-transcript-hit-title">${escapeHtml(hit.show)} · 第${hit.season}季 第${hit.episode}期 · 第${hit.actNo}场 · ${escapeHtml(hit.performer)} · ${label}</span><span class="site-transcript-hit-topic">${escapeHtml(hit.topic)}</span><span class="site-transcript-hit-excerpt">${highlight(hit.excerpt, query)}</span>`
    link.addEventListener('click', () => document.querySelector<HTMLElement>('.VPLocalSearchBox .backdrop')?.click())
    list.append(link)
  }
  container.replaceChildren(heading, ...actors.map(actorCard), list)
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
    const [hits, actors] = await Promise.all([searchTranscriptScenes(query), searchActors(query).catch(() => [])])
    if (version !== queryVersion || !container.isConnected) return
    renderMatches(container, query, hits, actors)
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
  window.setTimeout(() => document.querySelector<HTMLButtonElement>('.VPNavBarSearch .DocSearch-Button')?.click(), screenOpen ? 50 : 0)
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
.VPLocalSearchBox .site-transcript-results-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; color: var(--vp-c-text-2); font-size: .75rem; font-weight: 600; }
.VPLocalSearchBox .site-transcript-more { flex: none; font-size: .72rem; }
.VPLocalSearchBox .site-transcript-hit { display: grid; gap: 2px; padding: 7px 8px; border: 1px solid var(--vp-c-divider); border-radius: 5px; color: var(--vp-c-text-1); text-decoration: none; }
.VPLocalSearchBox .site-transcript-hit:hover, .VPLocalSearchBox .site-transcript-hit:focus-visible { border-color: var(--vp-c-brand-1); background: var(--vp-c-bg-soft); }
.VPLocalSearchBox .site-transcript-hit-title { color: var(--vp-c-brand-1); font-size: .78rem; font-weight: 600; }
.VPLocalSearchBox .site-transcript-hit-topic { color: var(--vp-c-text-2); font-size: .73rem; }
.VPLocalSearchBox .site-transcript-hit-excerpt { overflow-wrap: anywhere; font-size: .81rem; line-height: 1.45; }
.VPLocalSearchBox .site-transcript-hit mark { border-radius: 2px; background: var(--vp-local-search-highlight-bg); color: var(--vp-local-search-highlight-text); }
.VPLocalSearchBox .site-transcript-empty, .VPLocalSearchBox .site-transcript-loading, .VPLocalSearchBox .site-transcript-error { margin: 0; color: var(--vp-c-text-2); font-size: .78rem; }
.VPLocalSearchBox .site-transcript-hit:focus-visible, .VPLocalSearchBox .site-transcript-more:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
@media (max-width: 420px) { .VPLocalSearchBox .site-transcript-results { max-height: 25vh; } .VPLocalSearchBox .site-transcript-hit-title { font-size: .72rem; } }
</style>
