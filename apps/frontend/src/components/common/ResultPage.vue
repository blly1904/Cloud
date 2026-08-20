<template>
  <div class="result-page">
    <div class="result-icon" :class="[`icon-${type}`]">
      <CheckCircleIcon v-if="type === 'success'" />
      <ErrorIcon v-else-if="type === 'error'" />
      <BrowseOffIcon v-else />
    </div>
    <h2 class="result-title">{{ title }}</h2>
    <p v-if="description" class="result-description">{{ description }}</p>
    <div class="result-actions">
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
import { CheckCircleIcon, ErrorIcon, BrowseOffIcon } from 'tdesign-icons-vue-next'

defineProps({
  type: {
    type: String,
    default: 'empty'
  },
  title: {
    type: String,
    required: true
  },
  description: String
})
</script>

<style scoped lang="scss">
.result-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;

  .result-icon {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 24px;

    :deep(svg) {
      width: 40px;
      height: 40px;
    }

    &.icon-success {
      background: rgba(0, 168, 112, 0.1);
      color: var(--success-color);
    }

    &.icon-error {
      background: rgba(227, 77, 87, 0.1);
      color: var(--danger-color);
    }

    &.icon-empty {
      background: var(--bg-color);
      color: var(--text-secondary);
    }
  }

  .result-title {
    font-size: 20px;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0 0 8px;
  }

  .result-description {
    font-size: 14px;
    color: var(--text-secondary);
    margin: 0 0 24px;
    max-width: 400px;
  }
}
</style>
