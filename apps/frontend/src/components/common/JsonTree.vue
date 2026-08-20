<template>
  <div class="json-tree">
    <template v-if="isObject || isArray">
      <span class="json-toggle" @click="toggle">
        <t-icon :name="collapsed ? 'caret-right' : 'caret-down'" size="12px" />
      </span>
      <span class="json-bracket">{{ collapsed ? (isArray ? '[' : '{') : (isArray ? '[' : '{') }}</span>
      <span v-if="collapsed" class="json-collapsed">...{{ getCollapsedText() }}</span>
      <span v-if="!collapsed" class="json-content">
        <template v-if="isArray">
          <div v-for="(item, index) in displayItems" :key="index" class="json-item">
            <JsonTree :data="item" :depth="depth + 1" :path="`${path}[${index}]`" />
            <span v-if="index < displayItems.length - 1" class="json-comma">,</span>
          </div>
          <div v-if="items.length > displayCount" class="json-more" @click="showAll = !showAll">
            <span class="json-toggle-btn">{{ showAll ? '收起' : `展开更多 (${items.length - displayCount})` }}</span>
          </div>
        </template>
        <template v-else>
          <div v-for="(value, key) in displayItems" :key="key" class="json-item">
            <span class="json-key">"{{ key }}"</span>
            <span class="json-colon">: </span>
            <JsonTree :data="value" :depth="depth + 1" :path="`${path}.${key}`" />
            <span class="json-comma">,</span>
          </div>
          <div v-if="items.length > displayCount" class="json-more" @click="showAll = !showAll">
            <span class="json-toggle-btn">{{ showAll ? '收起' : `展开更多 (${items.length - displayCount})` }}</span>
          </div>
        </template>
      </span>
      <span class="json-bracket">{{ isArray ? ']' : '}' }}</span>
    </template>
    <template v-else>
      <span :class="getValueClass">{{ formatValue(data) }}</span>
    </template>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Icon } from 'tdesign-vue-next'

const props = defineProps({
  data: {
    type: [Object, Array, String, Number, Boolean, null],
    default: null
  },
  depth: {
    type: Number,
    default: 0
  },
  path: {
    type: String,
    default: ''
  }
})

const collapsed = ref(props.depth > 1)
const showAll = ref(false)
const displayCount = 10

const isObject = computed(() => props.data !== null && typeof props.data === 'object' && !Array.isArray(props.data))
const isArray = computed(() => Array.isArray(props.data))

const items = computed(() => {
  if (isObject.value) return props.data
  if (isArray.value) return props.data
  return {}
})

const displayItems = computed(() => {
  if (showAll.value) return items.value
  if (isArray.value) return items.value.slice(0, displayCount)
  const keys = Object.keys(items.value)
  return keys.slice(0, displayCount).reduce((obj, key) => {
    obj[key] = items.value[key]
    return obj
  }, {})
})

const toggle = () => {
  collapsed.value = !collapsed.value
}

const getCollapsedText = () => {
  if (isArray.value) return `${items.value.length} 项]`
  const count = Object.keys(items.value).length
  return `${count} 个属性}`
}

const getValueClass = computed(() => {
  if (props.data === null || props.data === undefined) return 'json-null'
  if (typeof props.data === 'string') return 'json-string'
  if (typeof props.data === 'number') return 'json-number'
  if (typeof props.data === 'boolean') return 'json-boolean'
  return ''
})

const formatValue = (val) => {
  if (val === null || val === undefined) return 'null'
  if (typeof val === 'string') return `"${val}"`
  if (typeof val === 'boolean') return val ? 'true' : 'false'
  return String(val)
}
</script>

<style scoped lang="scss">
.json-tree {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 12px;
  line-height: 1.6;
  background: #f5f5f5;
  padding: 3px 6px;
  border-radius: 4px;
  max-height: 300px;
  overflow: auto;

  .json-toggle {
    cursor: pointer;
    display: inline-block;
    width: 16px;
    color: #666;
    user-select: none;

    &:hover {
      color: var(--td-brand-color);
    }
  }

  .json-bracket {
    color: #666;
  }

  .json-key {
    color: #881391;
  }

  .json-colon {
    color: #333;
  }

  .json-comma {
    color: #666;
  }

  .json-string {
    color: #c41a1a;
  }

  .json-number {
    color: #1c00cf;
  }

  .json-boolean {
    color: #0d22aa;
  }

  .json-null {
    color: #999;
    font-style: italic;
  }

  .json-collapsed {
    color: #999;
    cursor: pointer;
  }

  .json-content {
    display: block;
    padding-left: 16px;
    margin-left: 8px;
    border-left: 1px solid #ddd;
  }

  .json-item {
    white-space: nowrap;
  }

  .json-more {
    padding: 4px 0;
    cursor: pointer;

    .json-toggle-btn {
      color: var(--td-brand-color);
      font-size: 12px;

      &:hover {
        text-decoration: underline;
      }
    }
  }
}
</style>