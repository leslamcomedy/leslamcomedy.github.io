import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import SiteLayout from './Layout.vue'
import TranscriptPlayer from '../../components/TranscriptPlayer.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout: SiteLayout,
  enhanceApp({ app }) {
    app.component('TranscriptPlayer', TranscriptPlayer)
  },
} satisfies Theme
