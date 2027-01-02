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
    <form id="form" class="search-box" role="search" aria-label="搜索脱口秀综艺逐字稿">
      <span class="vpi-search" aria-hidden="true"></span>
      <input id="q" type="search" aria-label="搜索原话、演员、节目或主题" placeholder="搜原话、演员、节目或主题" autocomplete="off" enterkeyhint="search" />
      <button type="submit">搜索</button>
    </form>
    <div id="active" class="active-filters" aria-label="当前筛选" hidden></div>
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
.search-box { display: flex; align-items: center; gap: 10px; width: min(100%, 760px); padding: 6px 6px 6px 14px; border: 1px solid #d5d5d5; border-radius: 12px; background: var(--vp-c-bg); box-shadow: 0 4px 20px #0000000a; }
.search-box:focus-within { border-color: #b59600; box-shadow: 0 0 0 4px #ffd5002a; }
.search-box .vpi-search { flex: none; width: 19px; height: 19px; color: #777; }
.search-box input { flex: 1; min-width: 0; width: 100%; color: var(--vp-c-text-1); background: transparent; font-size: 16px; outline: none; }
.search-box input::placeholder { color: #909090; opacity: 1; }
.search-box button { flex: none; min-height: 40px; padding: 0 19px; border-radius: 8px; background: #ffd500; color: #111; font-size: .9375rem; font-weight: 700; }
.search-box button:hover { background: #ebc500; }
.active-filters { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 10px; color: var(--vp-c-text-2); font-size: .82rem; }
.active-filters[hidden] { display: none; }
.active-filters :deep(button) { min-height: 32px; padding: 2px 11px; border: 1px solid #d6b400; border-radius: 999px; background: var(--vp-c-bg-soft); color: var(--vp-c-text-1); font-weight: 600; cursor: pointer; }
.active-filters :deep(.clear-all) { border-color: transparent; background: transparent; color: var(--vp-c-brand-1); text-decoration: underline; text-underline-offset: 3px; }
.all-comedy-search :is(button, summary, a):focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
.search-status { min-height: 1.4em; margin: 5px 0 2px; color: var(--vp-c-text-2); font-size: .78rem; line-height: 1.4; }
.all-comedy-search[data-reading="true"] .search-status { display: none; }
.search-output :deep(.res) { margin: 8px 0; padding: 9px 12px; border: 1px solid var(--search-border); border-radius: 8px; background: var(--vp-c-bg-soft); }
.search-output :deep(.res .sn) { margin-top: 4px; overflow-wrap: anywhere; cursor: pointer; }
.search-output :deep(.suggest) { display: flex; flex-wrap: wrap; gap: 2px 4px; margin: 4px 0; }
.search-output :deep(.suggest .chip) { padding: 3px 11px; font-size: .82rem; }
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
/* 场次列表：每期一行，折行时与标题对齐；下划线只画在标题上 */
.search-output :deep(.al) { display: block; padding: 6px 0 6px 4em; border-bottom: 1px solid var(--search-border); text-indent: -4em; text-decoration: none; overflow-wrap: anywhere; }
.search-output :deep(.al:last-child) { border-bottom: 0; }
.search-output :deep(.al .ep) { display: inline-block; width: 4em; text-indent: 0; white-space: nowrap; }
.search-output :deep(.al .tt) { margin-right: 10px; text-decoration: underline; text-underline-offset: .15em; }
.search-output :deep(.al .mu) { display: inline-block; text-indent: 0; color: var(--vp-c-text-2); font-size: .78rem; font-weight: 400; }
/* 每期的演员名单：名字之间留空，名字本身不拆行 */
.search-output :deep(.acts:not(.full) a) { display: inline-block; max-width: 100%; margin: 2px 14px 2px 0; }
.all-comedy-search :deep(details) { margin: 5px 0; }
.all-comedy-search :deep(summary) { cursor: pointer; }
@media (max-width: 700px) {
  .all-comedy-search { padding: 5px 16px 28px; }
  .search-box { gap: 6px; padding-left: 9px; }
  .search-box button { padding-inline: 13px; }
  .search-output :deep(.res) { padding: 8px 9px; }
  .search-output :deep(#rd .bit) { font-size: 1rem; line-height: 1.7; }
}
</style>
