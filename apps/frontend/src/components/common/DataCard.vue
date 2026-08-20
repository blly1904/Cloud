<template>
  <div class="data-card" :class="[`type-${type}`]">
    <div class="card-icon-wrap">
      <div class="card-icon" :class="`icon-${type}`">
        <component :is="icon" />
      </div>
    </div>
    <div class="card-info">
      <div class="card-label">{{ label }}</div>
      <div class="card-value-row">
        <span v-if="loading" class="skeleton">--</span>
        <span v-else class="card-value" :data-value="displayValue">{{ displayValue }}</span>
        <span v-if="suffix" class="card-suffix">{{ suffix }}</span>
      </div>
      <div v-if="trend !== undefined" class="card-trend" :class="trendClass">
        <component :is="trendIcon" />
        <span>{{ Math.abs(trend) }}%</span>
        <span class="trend-label">较上周</span>
      </div>
      <div v-if="sub" class="card-sub">{{ sub }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { TrendingUpIcon, TrendingDownIcon } from 'tdesign-icons-vue-next'

const props = defineProps({
  label: String,
  value: [Number, String],
  suffix: String,
  sub: String,
  trend: Number,
  icon: Object,
  type: {
    type: String,
    default: 'primary'
  },
  loading: Boolean,
  animate: {
    type: Boolean,
    default: true
  }
})

// 数字动画
const displayValue = ref(0)
let animationFrame = null

const animateNumber = (target) => {
  if (!props.animate || typeof target !== 'number') {
    displayValue.value = target
    return
  }

  const start = displayValue.value
  const diff = target - start
  const duration = 800
  const startTime = performance.now()

  const step = (currentTime) => {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    // 缓动函数：easeOutCubic
    const easeProgress = 1 - Math.pow(1 - progress, 3)
    displayValue.value = Math.round(start + diff * easeProgress)

    if (progress < 1) {
      animationFrame = requestAnimationFrame(step)
    }
  }

  if (animationFrame) {
    cancelAnimationFrame(animationFrame)
  }
  animationFrame = requestAnimationFrame(step)
}

watch(() => props.value, (newVal) => {
  nextTick(() => {
    animateNumber(typeof newVal === 'number' ? newVal : parseInt(newVal) || 0)
  })
}, { immediate: true })

const trendClass = computed(() => {
  return props.trend >= 0 ? 'trend-up' : 'trend-down'
})

const trendIcon = computed(() => {
  return props.trend >= 0 ? TrendingUpIcon : TrendingDownIcon
})
</script>

<style scoped lang="scss">
.data-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: var(--bg-white);
  border-radius: var(--border-radius);
  border: 1px solid var(--border-color);
  transition: box-shadow var(--transition-normal);

  &:hover {
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  }

  .card-icon-wrap {
    flex-shrink: 0;
  }

  .card-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: var(--border-radius);

    :deep(svg) {
      width: 22px;
      height: 22px;
    }

    &.icon-primary {
      background: rgba(0, 82, 217, 0.1);
      color: var(--td-brand-color);
    }

    &.icon-success {
      background: rgba(46, 125, 50, 0.1);
      color: #2e7d32;
    }

    &.icon-warning {
      background: rgba(217, 119, 6, 0.1);
      color: #d97706;
    }

    &.icon-danger {
      background: rgba(220, 38, 38, 0.1);
      color: #dc2626;
    }

    &.icon-info {
      background: rgba(0, 82, 217, 0.1);
      color: var(--td-brand-color);
    }
  }

  .card-info {
    flex: 1;
    min-width: 0;

    .card-label {
      font-size: 13px;
      color: var(--text-secondary);
      margin-bottom: 4px;
      line-height: 1.4;
    }

    .card-value-row {
      display: flex;
      align-items: baseline;
      gap: 4px;

      .card-value {
        font-size: 24px;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.2;
        font-variant-numeric: tabular-nums;
      }

      .card-suffix {
        font-size: 13px;
        color: var(--text-secondary);
      }

      .skeleton {
        font-size: 24px;
        font-weight: 600;
        color: var(--text-disabled);
      }
    }

    .card-trend {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      margin-top: 4px;
      font-size: 12px;
      font-weight: 500;

      :deep(svg) {
        width: 12px;
        height: 12px;
      }

      .trend-label {
        color: var(--text-secondary);
        font-weight: 400;
        margin-left: 2px;
      }

      &.trend-up {
        color: #dc2626;
      }

      &.trend-down {
        color: #2e7d32;
      }
    }

    .card-sub {
      margin-top: 4px;
      font-size: 12px;
      color: var(--text-secondary);
    }
  }
}
</style>
