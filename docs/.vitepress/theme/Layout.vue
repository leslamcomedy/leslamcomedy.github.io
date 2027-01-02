<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import { useRouter } from 'vitepress'
import GlobalSearchController from '../../components/GlobalSearchController.vue'
import GlobalSearchButton from '../../components/GlobalSearchButton.vue'

const Layout = DefaultTheme.Layout
const router = useRouter()
</script>

<template>
  <Layout :class="{ 'home-search-layout': router.route.path === '/' }">
    <template #layout-top><GlobalSearchController /></template>
    <template #nav-screen-content-after><GlobalSearchButton v-if="router.route.path !== '/'" /></template>
  </Layout>
</template>

<style>
.home-search-layout .VPNavBarSearch { display: none; }
</style>
