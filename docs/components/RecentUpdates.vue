<script setup lang="ts">
import { computed } from 'vue'
import { withBase } from 'vitepress'

export interface RecentUpdate {
  /** 'YYYY-MM-DD', quoted in frontmatter so YAML keeps it a string. */
  date: string
  action: string
  label?: string
  title: string
  href: string
  /** Link to a static page under public/: load it in full instead of letting the VitePress router take over. */
  fullLoad?: boolean
}

const props = defineProps<{ items: RecentUpdate[] }>()

// Consecutive items with the same date and action share one "12 月 14 日 新增播客：" lead-in.
const groups = computed(() => {
  const result: { date: string; action: string; items: RecentUpdate[] }[] = []
  for (const item of props.items ?? []) {
    const last = result.at(-1)
    if (last && last.date === item.date && last.action === item.action) last.items.push(item)
    else result.push({ date: item.date, action: item.action, items: [item] })
  }
  return result
})

function shortDate(date: string) {
  const [, month, day] = String(date).split('-').map(Number)
  return `${month} 月 ${day} 日`
}
function destination(href: string) {
  return href.startsWith('/') ? withBase(href) : href
}
</script>

<template>
  <section v-if="groups.length" class="recent-updates" aria-labelledby="recent-updates-heading">
    <h2 id="recent-updates-heading">最近更新</h2>
    <div class="scroller">
      <p v-for="group in groups" :key="group.date + group.action">
        <time :datetime="group.date">{{ shortDate(group.date) }}</time>
        <span class="action">{{ group.action }}：</span>
        <template v-for="(item, index) in group.items" :key="item.href"><span v-if="index" class="sep" aria-hidden="true">·</span><a :href="destination(item.href)" :target="item.fullLoad ? '_self' : undefined"><span v-if="item.label" class="label">{{ item.label }}｜</span>{{ item.title }}</a></template>
      </p>
    </div>
  </section>
</template>

<style scoped>
.recent-updates {
  display: flex;
  align-items: center;
  gap: 10px;
  width: calc(min(100%, 1184px) - 2 * clamp(20px, 4vw, 56px));
  margin: 10px auto 0;
  padding: 6px 0;
  border-bottom: 1px solid var(--vp-c-divider);
  font-size: .9375rem;
  line-height: 1.6;
  white-space: nowrap;
}
h2 { flex: none; margin: 0; padding: 1px 8px; border-radius: 4px; background: #FFD500; color: #000; font-size: .8125rem; font-weight: 750; line-height: 1.6; }
/* Scroll sideways for the rest; the fade hints there is more. */
.scroller { display: flex; gap: 20px; min-width: 0; padding-right: 24px; overflow-x: auto; scrollbar-width: none; mask-image: linear-gradient(to right, #000 calc(100% - 24px), transparent); }
.scroller::-webkit-scrollbar { display: none; }
p { margin: 0; }
time { margin-inline-end: 10px; color: var(--vp-c-text-2); font-size: .875rem; font-variant-numeric: tabular-nums; }
.action { color: var(--vp-c-text-2); }
.sep { margin-inline: 8px; color: var(--vp-c-text-2); }
a { color: var(--vp-c-text-1); font-weight: 600; text-decoration: underline; text-decoration-color: #FFD500; text-decoration-thickness: 2px; text-underline-offset: 4px; }
a:hover { color: var(--vp-c-brand-1); }
a:focus-visible { outline: 2px solid var(--vp-c-brand-1); outline-offset: 2px; }
@media (max-width: 760px) {
  .recent-updates { width: calc(100% - 32px); font-size: .875rem; }
  .label { display: none; }
}
</style>
