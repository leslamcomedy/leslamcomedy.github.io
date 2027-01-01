<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { withBase } from 'vitepress'

const opened = ref(false)
const query = ref('')
const input = ref<HTMLInputElement>()
let previousFocus: HTMLElement | null = null

function show() {
  previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null
  opened.value = true
  nextTick(() => input.value?.focus())
}
function close() {
  opened.value = false
  nextTick(() => previousFocus?.focus())
}
function editing(target: EventTarget | null) {
  if (!(target instanceof HTMLElement)) return false
  return target.isContentEditable || ['INPUT', 'SELECT', 'TEXTAREA'].includes(target.tagName)
}
function onKeydown(event: KeyboardEvent) {
  if ((event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey)) ||
      (event.key === '/' && !editing(event.target))) {
    event.preventDefault()
    show()
  } else if (event.key === 'Escape' && opened.value) {
    close()
  }
}
function onOpenRequest() { show() }
function submit() {
  const destination = withBase('/transcripts/all-seasons-search.html')
  const hash = query.value.trim() ? `#q=${encodeURIComponent(query.value.trim())}` : ''
  window.location.assign(destination + hash)
}

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  window.addEventListener('site-search-open', onOpenRequest)
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  window.removeEventListener('site-search-open', onOpenRequest)
})
</script>

<template>
  <Teleport to="body">
    <div v-if="opened" class="global-search-overlay" @click.self="close">
      <section class="global-search-dialog" role="dialog" aria-modal="true" aria-labelledby="global-search-title">
        <div class="global-search-dialog-head">
          <h2 id="global-search-title">搜索脱口秀综艺文字稿</h2>
          <button type="button" class="global-search-close" aria-label="关闭搜索" @click="close">×</button>
        </div>
        <form role="search" aria-label="全季逐字稿全文搜索" @submit.prevent="submit">
          <label class="global-search-label" for="global-search-input">原话、演员、主题或节目季</label>
          <div class="global-search-field">
            <input id="global-search-input" ref="input" v-model="query" type="search"
              placeholder="搜一句原话、演员、主题或节目季" autocomplete="off" />
            <button type="submit">搜索</button>
          </div>
        </form>
        <p>搜索全部 11 季综艺逐字稿；结果可按演员、主题、节目和季筛选。</p>
        <span class="global-search-shortcut">Ctrl/⌘ K 打开 · Esc 关闭</span>
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.global-search-overlay { position: fixed; z-index: 1000; inset: 0; display: grid; align-items: start; justify-items: center; padding: 12vh 16px 20px; background: rgb(0 0 0 / 48%); }
.global-search-dialog { width: min(100%, 620px); padding: 18px; border: 1px solid var(--vp-c-divider); border-radius: 12px; background: var(--vp-c-bg); color: var(--vp-c-text-1); box-shadow: 0 20px 70px rgb(0 0 0 / 25%); }
.global-search-dialog-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.global-search-dialog h2 { margin: 0; font-size: 1.15rem; }
.global-search-close { width: 34px; height: 34px; border: 0; border-radius: 7px; background: var(--vp-c-bg-soft); color: var(--vp-c-text-2); font-size: 1.35rem; cursor: pointer; }
.global-search-label { display: block; margin: 12px 0 5px; color: var(--vp-c-text-2); font-size: .8rem; }
.global-search-field { display: flex; gap: 8px; }
.global-search-field input { flex: 1; min-width: 0; height: 44px; padding: 8px 11px; border: 1px solid var(--vp-c-divider); border-radius: 8px; background: var(--vp-c-bg); color: var(--vp-c-text-1); font: inherit; font-size: 16px; }
.global-search-field button { min-width: 72px; border: 1px solid #ffd500; border-radius: 8px; background: #ffd500; color: #141414; font: inherit; font-weight: 700; cursor: pointer; }
.global-search-dialog p { margin: 9px 0 0; color: var(--vp-c-text-2); font-size: .82rem; }
.global-search-shortcut { display: block; margin-top: 5px; color: var(--vp-c-text-3); font-size: .72rem; }
.global-search-dialog :is(button, input):focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 3px; }
</style>
