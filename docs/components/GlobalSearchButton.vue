<script setup lang="ts">
function openSearch() {
  window.dispatchEvent(new Event('site-search-open'))
}
</script>

<template>
  <button type="button" class="site-search-button" aria-label="搜索全站资料与综艺逐字稿" @click="openSearch">
    <span class="vpi-search" aria-hidden="true"></span><span>搜索全站资料与台词</span>
  </button>
</template>

<style scoped>
.site-search-button { display: inline-flex; align-items: center; gap: 7px; min-height: 34px; padding: 4px 9px; border: 1px solid var(--vp-c-divider); border-radius: 7px; background: var(--vp-c-bg-soft); color: var(--vp-c-text-2); font: inherit; font-size: .79rem; white-space: nowrap; cursor: pointer; }
.site-search-button .vpi-search { width: 14px; height: 14px; }
.site-search-button:hover { border-color: var(--vp-c-brand-1); color: var(--vp-c-text-1); }
</style>
