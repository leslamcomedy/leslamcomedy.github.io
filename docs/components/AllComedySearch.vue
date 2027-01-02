<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { withBase } from 'vitepress'

declare global {
  interface Window {
    __SHOWS?: unknown
    __PEOPLE?: unknown
    __TAGMETA?: unknown
    __TIMEPOINTS?: unknown
    __MOUNT_COMEDY_SEARCH?: (root: HTMLElement) => () => void
    __COMEDY_GLOBAL_QUERY?: string
    __SEARCH_ASSET_BASE?: string
  }
}

const root = ref<HTMLElement>()
let dispose: (() => void) | undefined
const assets = [
  '/search/data/js/shows.js',
  '/search/data/js/people.js',
  '/search/data/js/tags.js',
  '/search/data/js/timepoints.js',
  '/search/data/js/episode-videos.js',
  '/search/search-engine.js',
]

function loadScript(path: string) {
  return new Promise<void>((resolve, reject) => {
    const src = withBase(path)
    const existing = document.querySelector<HTMLScriptElement>(`script[data-comedy-search-asset="${src}"]`)
    if (existing?.dataset.loaded === 'true') return resolve()
    const script = existing ?? document.createElement('script')
    if (!existing) {
      script.src = src
      script.dataset.comedySearchAsset = src
      document.head.append(script)
    }
    script.addEventListener('load', () => {
      script.dataset.loaded = 'true'
      resolve()
    }, { once: true })
    script.addEventListener('error', () => reject(new Error(`无法加载搜索数据 ${src}`)), { once: true })
  })
}

onMounted(async () => {
  if (!root.value?.isConnected) return
  window.__SEARCH_ASSET_BASE = withBase('/search/')
  try {
    await Promise.all(assets.map(loadScript))
    if (root.value?.isConnected && window.__MOUNT_COMEDY_SEARCH) {
      dispose = window.__MOUNT_COMEDY_SEARCH(root.value)
    }
  } catch (error) {
    const status = root.value?.querySelector<HTMLElement>('#stat')
    if (status) status.textContent = '文字稿搜索暂时无法加载，请刷新页面后重试。'
    console.error(error)
  }
})

onBeforeUnmount(() => dispose?.())
</script>

<template>
  <div ref="root" class="all-comedy-search">
    <details id="searchpanel" class="search-panel">
      <summary class="search-panel-summary">搜索脱口秀综艺逐字稿</summary>
      <form class="search-row" role="search" aria-label="搜索脱口秀综艺逐字稿" @submit.prevent>
        <label class="visually-hidden" for="q">搜索原文、演员、主题或节目季</label>
        <input id="q" type="search" placeholder="搜一句原话、演员、主题或节目季" autocomplete="off" enterkeyhint="search" />
        <button id="clr" class="clear-button" type="button" aria-label="清空搜索与筛选" title="清空">×</button>
        <button id="go" class="submit-button" type="submit">搜索</button>
      </form>
      <details id="filters" class="advanced-filters">
        <summary>筛选</summary>
        <div class="filter-grid">
          <label for="p">演员 <input id="p" type="text" list="pl" placeholder="输入姓名" autocomplete="off" /></label>
          <datalist id="pl"></datalist>
          <label for="c">主题
            <select id="c"><option value="">全部主题</option></select>
          </label>
          <label for="fs">节目
            <select id="fs"><option value="">全部节目</option></select>
          </label>
          <label for="fz">季
            <select id="fz"><option value="">全部季</option></select>
          </label>
        </div>
      </details>
      <details class="search-help">
        <summary>搜索帮助</summary>
        <p>多个词以空格分隔表示同时匹配；可组合原文、演员、主题、节目和季筛选。主题相关结果会标明人工标签命中。</p>
      </details>
    </details>
    <p id="stat" class="search-status" role="status" aria-live="polite"></p>
    <div id="out" class="search-output"></div>
    <span id="timing" class="visually-hidden" aria-hidden="true"></span>
  </div>
</template>

<style scoped>
.all-comedy-search {
  --search-border: var(--vp-c-divider);
  width: min(100%, 1120px);
  margin: 0 auto;
  padding: 8px clamp(16px, 3vw, 36px) 36px;
  color: var(--vp-c-text-1);
  font-size: .94rem;
  line-height: 1.65;
}
.all-comedy-search .visually-hidden { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
.search-panel { margin: 0; }
.search-panel-summary { display: none; }
.search-row { display: flex; align-items: center; gap: 7px; width: min(100%, 740px); margin: 0; }
.search-row input { flex: 1; min-width: 0; height: 42px; padding: 7px 10px; border: 1px solid var(--search-border); border-radius: 8px; background: var(--vp-c-bg); color: var(--vp-c-text-1); font: inherit; font-size: 16px; }
.search-row input:focus-visible, .all-comedy-search button:focus-visible, .all-comedy-search summary:focus-visible, .all-comedy-search select:focus-visible, .all-comedy-search #p:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.search-row button { min-height: 38px; border-radius: 7px; font: inherit; cursor: pointer; }
.clear-button { width: 34px; padding: 0; border: 0; background: transparent; color: var(--vp-c-text-2); font-size: 1.3rem !important; }
.submit-button { padding: 5px 15px; border: 1px solid #ffd500; background: #ffd500; color: #141414; font-weight: 700 !important; }
.advanced-filters, .search-help { display: inline-block; vertical-align: top; }
.advanced-filters { margin-top: 7px; }
.advanced-filters > summary, .search-help > summary { width: fit-content; min-height: 34px; padding: 3px 11px; border: 1px solid var(--search-border); border-radius: 7px; background: var(--vp-c-bg-soft); color: var(--vp-c-text-1); cursor: pointer; font-size: .83rem; font-weight: 600; }
.filter-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 9px; width: min(100%, 740px); padding: 10px 0 2px; }
.filter-grid label { display: grid; gap: 3px; color: var(--vp-c-text-2); font-size: .78rem; }
.filter-grid input, .filter-grid select { width: 100%; min-width: 0; min-height: 37px; padding: 5px 8px; border: 1px solid var(--search-border); border-radius: 6px; background: var(--vp-c-bg); color: var(--vp-c-text-1); font: inherit; font-size: .86rem; }
.search-help { margin: 7px 0 0 5px; }
.search-help > summary { border: 0; background: transparent; color: var(--vp-c-text-2); padding-inline: 5px; font-weight: 500; }
.search-help p { max-width: 700px; margin: 5px 0 0; color: var(--vp-c-text-2); font-size: .8rem; }
.search-status { min-height: 1.4em; margin: 5px 0 2px; color: var(--vp-c-text-2); font-size: .78rem; line-height: 1.4; }
.all-comedy-search[data-reading="true"] .search-status { display: none; }
.all-comedy-search[data-reading="true"] .search-panel-summary { display: block; width: fit-content; min-height: 32px; padding: 3px 0; color: var(--vp-c-text-2); cursor: pointer; font-size: .82rem; }
.all-comedy-search[data-reading="true"] .search-panel:not([open]) .search-panel-summary { margin-bottom: 4px; }
.search-output :deep(.res) { margin: 8px 0; padding: 9px 12px; border: 1px solid var(--search-border); border-radius: 8px; background: var(--vp-c-bg-soft); }
.search-output :deep(.res .sn) { margin-top: 4px; overflow-wrap: anywhere; }
.search-output :deep(.sum) { margin-top: 4px; font-size: .82rem; }
.search-output :deep(.bd) { display: inline-block; margin-right: 5px; padding: 0 7px; border-radius: 9px; font-size: .7rem; vertical-align: 1px; }
.search-output :deep(.k1) { background: #e3f3e8; color: #1b6b35; }
.search-output :deep(.k2) { background: #e5ecfb; color: #2b4fa8; }
.search-output :deep(.chip) { display: inline-block; margin: 2px 4px 2px 0; padding: 0 7px; border: 1px solid var(--search-border); border-radius: 9px; color: var(--vp-c-brand-1); font-size: .74rem; }
.search-output :deep(.kw) { margin-right: 6px; color: var(--vp-c-text-2); font-size: .72rem; }
.search-output :deep(.nav) { display: flex; flex-wrap: wrap; gap: 12px; margin: 2px 0 5px; font-size: .85rem; }
.search-output :deep(h2) { margin: .25em 0 .1em; font-size: clamp(1.25rem, 3vw, 1.65rem); line-height: 1.3; }
.search-output :deep(.timebox) { margin: 8px 0; padding: 7px 10px; border: 1px solid var(--search-border); border-left: 3px solid #d6b400; border-radius: 7px; background: var(--vp-c-bg-soft); font-size: .83rem; }
.search-output :deep(.timebox b), .search-output :deep(.timebox a), .search-output :deep(.timebox .mu) { display: block; }
.search-output :deep(.timebox a) { width: fit-content; max-width: 100%; overflow-wrap: anywhere; text-decoration: underline; text-underline-offset: 2px; }
.search-output :deep(.episode-videos) { display: flex; flex-wrap: wrap; gap: 4px 12px; margin: 4px 0 7px; font-size: .82rem; }
.search-output :deep(.season-video) { margin-left: .5rem; font-size: .8rem; font-weight: 500; }
.search-output :deep(.tgbox) { margin: 8px 0; padding: 0 10px; border: 1px solid var(--search-border); border-radius: 7px; background: var(--vp-c-bg-soft); font-size: .8rem; }
.search-output :deep(.tgbox summary) { width: fit-content; padding: 4px 0; color: var(--vp-c-text-2); cursor: pointer; font-weight: 600; }
.search-output :deep(.tgbox ol) { margin: 3px 0 6px; padding-left: 20px; }
.search-output :deep(#rd) { margin-top: 7px !important; }
.search-output :deep(#rd .bit) { max-width: 46rem; margin: 0 0 1.25em; font-size: clamp(1rem, 1.5vw, 1.2rem); line-height: 1.75; }
.search-output :deep(#rd .line) { margin: 0; }
.search-output :deep(#rd .line.hit) { outline: 2px solid var(--vp-c-brand-1); outline-offset: 3px; border-radius: 3px; }
.search-output :deep(mark) { border-radius: 2px; background: #ffe58a; color: inherit; padding: 0 1px; }
.all-comedy-search :deep(a) { color: var(--vp-c-brand-1); text-decoration: underline; text-underline-offset: .15em; }
.all-comedy-search :deep(a:hover) { color: var(--vp-c-text-1); }
.all-comedy-search :deep(details) { margin: 5px 0; }
.all-comedy-search :deep(summary) { cursor: pointer; }
@media (max-width: 700px) {
  .all-comedy-search { padding: 5px 16px 28px; }
  .filter-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .search-row { gap: 4px; }
  .search-row input { height: 40px; }
  .search-output :deep(.res) { padding: 8px 9px; }
  .search-output :deep(#rd .bit) { font-size: 1rem; line-height: 1.7; }
}
</style>
