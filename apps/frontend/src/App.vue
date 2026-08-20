<template>
  <router-view />
</template>

<script setup>
import { onMounted } from 'vue'
import { loadPlatformConfig } from '@/utils/platformConfig'

onMounted(async () => {
  // 应用启动时预加载平台配置
  try {
    await loadPlatformConfig()
  } catch (e) {
    console.error('加载平台配置失败:', e)
  }
})
</script>
