import { readFileSync } from 'node:fs'

// 与文字稿搜索页「按主题浏览」同一份数据，构建时读取，首页不另存一份主题清单。
const source = '../public/search/data/js/tags.js'

export interface Topic { name: string; desc: string; n: number }

declare const data: Topic[]
export { data }

export default {
  watch: [source],
  load(files: string[]): Topic[] {
    const window: { __TAGMETA?: { cats: Topic[] } } = {}
    new Function('window', readFileSync(files[0], 'utf-8'))(window)
    return window.__TAGMETA!.cats.map(({ name, desc, n }) => ({ name, desc, n }))
  },
}
