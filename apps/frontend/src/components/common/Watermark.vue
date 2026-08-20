<template>
  <div class="watermark-wrapper">
    <div class="watermark-bg" :style="bgStyle" />
    <div class="watermark-content">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  text: {
    type: String,
    default: '水印'
  },
  subText: {
    type: String,
    default: ''
  },
  width: {
    type: Number,
    default: 180
  },
  height: {
    type: Number,
    default: 120
  },
  rotate: {
    type: Number,
    default: -20
  },
  fontSize: {
    type: Number,
    default: 14
  },
  fontColor: {
    type: String,
    default: 'rgba(0, 0, 0, 0.06)'
  },
  gapX: {
    type: Number,
    default: 50
  },
  gapY: {
    type: Number,
    default: 50
  },
  enable: {
    type: Boolean,
    default: true
  },
  showDateTime: {
    type: Boolean,
    default: false
  }
})

function getCurrentDateTime() {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  const seconds = String(now.getSeconds()).padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
}

const displaySubText = computed(() => {
  if (props.showDateTime) {
    return getCurrentDateTime()
  }
  return props.subText
})

const bgStyle = computed(() => {
  if (!props.enable) return { display: 'none' }

  const canvas = createWatermarkCanvas()
  const dataUrl = canvas.toDataURL('image/png')

  return {
    backgroundImage: `url(${dataUrl})`,
    backgroundPosition: '0 0',
    backgroundRepeat: 'repeat',
    backgroundSize: `${props.width + props.gapX}px ${props.height + props.gapY}px`
  }
})

function createWatermarkCanvas() {
  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')

  const dpr = window.devicePixelRatio || 1
  canvas.width = props.width * dpr
  canvas.height = props.height * dpr
  ctx.scale(dpr, dpr)

  ctx.rotate((props.rotate * Math.PI) / 180)
  ctx.font = `${props.fontSize}px "PingFang SC", "Microsoft YaHei", sans-serif`
  ctx.fillStyle = props.fontColor
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'

  const centerX = props.width / 2
  const centerY = props.height / 2

  ctx.fillText(props.text, centerX, centerY - (displaySubText.value ? 8 : 0))

  if (displaySubText.value) {
    ctx.font = `${props.fontSize - 2}px "PingFang SC", "Microsoft YaHei", sans-serif`
    ctx.fillText(displaySubText.value, centerX, centerY + 10)
  }

  return canvas
}
</script>

<style scoped>
.watermark-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
}

.watermark-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
}

.watermark-content {
  position: relative;
  width: 100%;
  height: 100%;
  z-index: 1;
}
</style>
