<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import GlobalSearchController from '../../components/GlobalSearchController.vue'
import GlobalSearchButton from '../../components/GlobalSearchButton.vue'

const Layout = DefaultTheme.Layout
</script>

<template>
  <Layout>
    <template #layout-top><GlobalSearchController /></template>
    <template #nav-bar-content-after><GlobalSearchButton /></template>
    <template #nav-screen-content-after><GlobalSearchButton /></template>
  </Layout>
</template>
