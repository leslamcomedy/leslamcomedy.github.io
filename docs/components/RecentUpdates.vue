<script setup lang="ts">
import { withBase } from 'vitepress'

export interface RecentUpdate {
  /** 'YYYY-MM-DD', quoted in frontmatter so YAML keeps it a string. */
  date: string
  action: string
  title: string
  href: string
}

defineProps<{ items: RecentUpdate[] }>()

function shortDate(date: string) {
  const [, month, day] = String(date).split('-').map(Number)
  return `${month} 月 ${day} 日`
}
function destination(href: string) {
  return href.startsWith('/') ? withBase(href) : href
}
</script>

<template>
  <section v-if="items?.length" class="recent-updates" aria-labelledby="recent-updates-heading">
    <h2 id="recent-updates-heading">最近更新</h2>
    <ul>
      <li v-for="item in items" :key="item.href">
        <time :datetime="item.date">{{ shortDate(item.date) }}</time>
        <span>{{ item.action }}<a :href="destination(item.href)">{{ item.title }}</a></span>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.recent-updates {
  width: calc(min(100%, 1184px) - 2 * clamp(20px, 4vw, 56px));
  margin: 16px auto 0;
  padding: 10px 16px 12px;
  border-left: 4px solid #ffda38;
  border-radius: 0 8px 8px 0;
  background: var(--vp-c-bg-soft);
}
h2 { margin: 0 0 4px; font-size: 1rem; font-weight: 750; line-height: 1.6; }
ul { margin: 0; padding: 0; list-style: none; }
li { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 0 14px; padding: 2px 0; font-size: .9375rem; line-height: 1.6; }
time { color: var(--vp-c-text-2); font-size: .875rem; font-variant-numeric: tabular-nums; }
a { margin-inline-start: .35em; color: var(--vp-c-brand-1); font-weight: 600; text-decoration: underline; text-underline-offset: 3px; overflow-wrap: anywhere; }
a:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 3px; }
@media (max-width: 760px) {
  .recent-updates { width: calc(100% - 32px); margin-top: 14px; }
}
@media (max-width: 520px) {
  li { grid-template-columns: 1fr; padding: 4px 0; }
}
</style>
