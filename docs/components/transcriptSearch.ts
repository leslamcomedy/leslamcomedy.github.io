import { withBase } from 'vitepress'

interface RawAct {
  id: string
  performer: string
  topic: string
  title: string
  chang: number
}
interface SearchIndex {
  shows: Array<{
    id: string
    name: string
    seasons: Array<{
      id: string
      season: number
      label: string
      episodes: Array<{ id: string; episode: number; acts: RawAct[] }>
    }>
  }>
}
interface SearchShard {
  a: Array<[string, number]>
  b: string[]
}
interface ActRecord {
  id: string
  performer: string
  topic: string
  title: string
  actNo: number
  show: string
  season: number
  seasonId: string
  episode: number
}

declare global {
  interface Window {
    __SHOWS?: SearchIndex
    __SI?: Record<string, SearchShard>
    __PEOPLE?: Array<{ n: string; al: string[]; a: string[]; g?: number }>
  }
}

export interface TranscriptHit extends ActRecord {
  line: number
  excerpt: string
  matchKind: '正文' | '演员' | '场次'
}

const loads = new Map<string, Promise<void>>()
const acts = new Map<string, ActRecord>()
const starts = new Map<string, number>()
let indexPromise: Promise<void> | undefined

function normalize(text: string) {
  return text.normalize('NFKC').trim().toLowerCase().replace(/(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])/g, '').replace(/\s+/g, '')
}

function queryTerms(query: string) {
  return query.normalize('NFKC').trim().toLowerCase().split(/\s+/).filter(Boolean).map(normalize)
}

function loadAsset(path: string, isLoaded: () => boolean) {
  if (isLoaded()) return Promise.resolve()
  const cached = loads.get(path)
  if (cached) return cached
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

async function loadIndex() {
  if (indexPromise) return indexPromise
  indexPromise = (async () => {
    await loadAsset('shows.js', () => !!window.__SHOWS)
    const index = window.__SHOWS!
    const seasons = index.shows.flatMap(show => show.seasons)
    for (const show of index.shows) {
      for (const season of show.seasons) {
        for (const episode of season.episodes) {
          for (const act of episode.acts) {
            acts.set(act.id, {
              id: act.id,
              performer: act.performer,
              topic: act.topic,
              title: act.title,
              actNo: act.chang,
              show: show.name,
              season: season.season,
              seasonId: season.id,
              episode: episode.episode,
            })
          }
        }
      }
    }
    await Promise.all(seasons.map(season => loadAsset(`search/${season.id}.js`, () => !!window.__SI?.[season.id])))
    for (const season of seasons) {
      for (const [actId, start] of window.__SI![season.id].a) starts.set(actId, start)
    }
  })()
  return indexPromise
}

function firstLine(act: ActRecord) {
  const shard = window.__SI?.[act.seasonId]
  const start = starts.get(act.id)
  return shard && start !== undefined ? shard.b[start] ?? '' : ''
}

function snippet(source: string, terms: string[]) {
  if (source.length <= 220) return source
  const positions = terms.map(term => normalize(source).indexOf(term)).filter(position => position >= 0)
  const start = positions.length ? Math.max(0, Math.min(...positions) - 65) : 0
  return `${start ? '…' : ''}${source.slice(start, start + 210)}${start + 210 < source.length ? '…' : ''}`
}

function matchesAll(text: string, terms: string[]) {
  const normalized = normalize(text)
  return terms.every(term => normalized.includes(term))
}

export async function searchTranscriptScenes(query: string, limit = 8): Promise<TranscriptHit[]> {
  const terms = queryTerms(query)
  if (!query.trim() || query.trim().length < 2 || !terms.length) return []
  await loadIndex()

  const hits: TranscriptHit[] = []
  const seen = new Set<string>()
  const add = (act: ActRecord, line: number, excerpt: string, matchKind: TranscriptHit['matchKind']) => {
    if (seen.has(act.id)) return
    seen.add(act.id)
    hits.push({ ...act, line, excerpt: snippet(excerpt, terms), matchKind })
  }

  const actorHits = [...acts.values()].filter(act => matchesAll(act.performer, terms))
  for (const act of actorHits) add(act, 1, firstLine(act), '演员')
  if (hits.length >= limit) return hits.slice(0, limit)

  for (const [seasonId, shard] of Object.entries(window.__SI ?? {})) {
    if (!shard?.a || !shard?.b) continue
    for (let line = 0; line < shard.b.length; line += 1) {
      const source = shard.b[line]
      if (!matchesAll(source, terms)) continue
      let low = 0
      let high = shard.a.length - 1
      while (low < high) {
        const mid = Math.floor((low + high + 1) / 2)
        if (shard.a[mid][1] <= line) low = mid
        else high = mid - 1
      }
      const act = acts.get(shard.a[low][0])
      if (!act || act.seasonId !== seasonId) continue
      add(act, line - shard.a[low][1] + 1, source, '正文')
      if (hits.length >= limit) return hits
    }
  }

  if (hits.length < limit) {
    for (const act of acts.values()) {
      if (matchesAll(`${act.topic} ${act.title}`, terms)) add(act, 1, firstLine(act), '场次')
      if (hits.length >= limit) break
    }
  }
  return hits
}

export function transcriptSceneHref(query: string, hit: TranscriptHit) {
  return `${withBase('/transcripts/all-seasons-search.html')}#q=${encodeURIComponent(query)}&a=${encodeURIComponent(hit.id)}&b=${hit.line}`
}

export interface ActorMatch {
  name: string
  count: number
  summary: string
  href: string
}

function seasonSummary(ids: string[]) {
  const showNames = new Map((window.__SHOWS?.shows ?? []).map(show => [show.id, show.name]))
  const bySeasons = new Map<string, Set<number>>()
  for (const id of ids) {
    const [showId, season] = id.split('-')
    const number = Number(season?.slice(1))
    if (!showNames.has(showId) || !number) continue
    if (!bySeasons.has(showId)) bySeasons.set(showId, new Set())
    bySeasons.get(showId)!.add(number)
  }
  const parts = [...bySeasons].map(([showId, set]) => {
    const list = [...set].sort((a, b) => a - b)
    const ranges: string[] = []
    for (let i = 0; i < list.length;) {
      let j = i
      while (list[j + 1] === list[j] + 1) j += 1
      ranges.push(j > i ? `${list[i]}–${list[j]}` : `${list[i]}`)
      i = j + 1
    }
    return `${showNames.get(showId)} 第${ranges.join('、')}季`
  })
  return parts.length > 3 ? `${parts.slice(0, 3).join(' · ')} 等` : parts.join(' · ')
}

// 搜索词等于或包含演员名（含别名）时返回该演员；纯英文名只认完全相同，避免台词里的英文词误触发。
export async function searchActors(query: string, limit = 3): Promise<ActorMatch[]> {
  const term = normalize(query)
  if (term.length < 2) return []
  await loadIndex()
  await loadAsset('people.js', () => !!window.__PEOPLE)
  const matches = (window.__PEOPLE ?? []).flatMap(person => {
    const names = [person.n, ...person.al].map(normalize).filter(Boolean)
    const exact = names.includes(term)
    const contained = !person.g && names.some(name => name.length >= 2 && /[^\x00-\x7f]/.test(name) && term.includes(name))
    return exact || contained ? [{ person, exact }] : []
  })
  matches.sort((a, b) => Number(b.exact) - Number(a.exact) || b.person.a.length - a.person.a.length)
  return matches.slice(0, limit).map(({ person }) => ({
    name: person.n,
    count: person.a.length,
    summary: seasonSummary(person.a),
    href: `${withBase('/transcripts/all-seasons-search.html')}#p=${encodeURIComponent(person.n)}`,
  }))
}
