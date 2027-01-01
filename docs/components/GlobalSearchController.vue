<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue'
import { withBase } from 'vitepress'

let observer: MutationObserver | undefined

function navigateToTranscriptSearch(query: string) {
  const destination = withBase('/transcripts/all-seasons-search.html')
  const hash = query.trim() ? `#q=${encodeURIComponent(query.trim())}` : ''
  window.location.assign(destination + hash)
}

function installTranscriptAction() {
  const shell = document.querySelector<HTMLElement>('.VPLocalSearchBox .shell')
  if (!shell || shell.querySelector('.site-transcript-search')) return

  const action = document.createElement('div')
  action.className = 'site-transcript-search'
  action.innerHTML = '<span>没有找到台词？</span><button type="button">搜索综艺逐字稿正文</button>'
  action.querySelector('button')?.addEventListener('click', () => {
    const query = shell.querySelector<HTMLInputElement>('.search-input')?.value ?? ''
    navigateToTranscriptSearch(query)
  })

  const results = shell.querySelector('.results')
  if (results) shell.insertBefore(action, results)
  else shell.append(action)
}

function openSiteSearch() {
  const screenOpen = document.querySelector('#VPNavScreen')
  if (screenOpen) document.querySelector<HTMLButtonElement>('.VPNavBarHamburger')?.click()
  window.setTimeout(() => {
    document.querySelector<HTMLButtonElement>('.VPNavBarSearch .DocSearch-Button')?.click()
  }, screenOpen ? 50 : 0)
}

function onOpenRequest() {
  openSiteSearch()
}

onMounted(() => {
  observer = new MutationObserver(installTranscriptAction)
  observer.observe(document.body, { childList: true, subtree: true })
  installTranscriptAction()
  window.addEventListener('site-search-open', onOpenRequest)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  window.removeEventListener('site-search-open', onOpenRequest)
})
</script>

<template><span class="site-search-controller" aria-hidden="true"></span></template>

<style>
.VPLocalSearchBox .site-transcript-search {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 10px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  color: var(--vp-c-text-2);
  font-size: .82rem;
}
.VPLocalSearchBox .site-transcript-search button {
  flex: none;
  padding: 5px 9px;
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 5px;
  background: var(--vp-c-bg-soft);
  color: var(--vp-c-brand-1);
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}
.VPLocalSearchBox .site-transcript-search button:focus-visible {
  outline: 2px solid var(--vp-c-brand-1);
  outline-offset: 2px;
}
@media (max-width: 420px) {
  .VPLocalSearchBox .site-transcript-search { align-items: flex-start; flex-direction: column; }
}
</style>
