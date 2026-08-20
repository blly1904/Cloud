<template>
  <t-dialog
    v-model:visible="visible"
    :header="title"
    width="720px"
    :footer="false"
    @close="handleClose"
  >
    <div v-if="loading" class="loading-state">
      <t-loading text="加载中..." />
    </div>

    <div v-else-if="errorMsg" class="error-state">
      <t-alert theme="error" :message="errorMsg" />
    </div>

    <div v-else-if="detail" class="detail-content">
      <!-- 基本信息 -->
      <t-descriptions :column="2" size="small" bordered>
        <t-descriptions-item label="服务ID">{{ detail.id }}</t-descriptions-item>
        <t-descriptions-item label="服务代码">{{ detail.code }}</t-descriptions-item>
        <t-descriptions-item label="服务名称">{{ detail.name }}</t-descriptions-item>
        <t-descriptions-item label="环境">
          <t-tag :theme="envTheme(detail.environment)" variant="light">
            {{ detail.environment_display }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="状态">
          <t-tag :theme="detail.status === 'active' ? 'success' : 'default'" variant="light">
            {{ detail.status_display }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="负责团队">
          {{ detail.team_name || '-' }}
          <t-tooltip v-if="detail.team_detail" content="查看团队联系方式">
            <t-icon name="info-circle" style="margin-left: 4px; cursor: help" />
          </t-tooltip>
        </t-descriptions-item>
        <t-descriptions-item label="服务地址" :span="2">
          <a :href="detail.url" target="_blank" rel="noopener" class="url-link">
            {{ detail.url }}
          </a>
        </t-descriptions-item>
        <t-descriptions-item label="健康检查路径">{{ detail.health_check_path }}</t-descriptions-item>
        <t-descriptions-item label="超时(秒)">{{ detail.timeout_seconds }} s</t-descriptions-item>
        <t-descriptions-item label="期望状态码">
          <span v-if="detail.expected_status_codes && detail.expected_status_codes.length">
            {{ detail.expected_status_codes.join(', ') }}
          </span>
          <span v-else class="text-muted">默认接受所有 2xx</span>
        </t-descriptions-item>
        <t-descriptions-item label="所属组织">
          {{ detail.tenant_name || '共享数据' }}
        </t-descriptions-item>
      </t-descriptions>

      <!-- 最新健康状态 -->
      <div class="section-title">最新健康状态</div>
      <t-descriptions :column="2" size="small" bordered>
        <t-descriptions-item label="最后检查时间">
          {{ formatDateTime(detail.last_check_time) }}
        </t-descriptions-item>
        <t-descriptions-item label="健康状态">
          <t-tag :theme="healthTheme(detail.last_check_status)" variant="light">
            {{ detail.last_check_status_display }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="最后响应时间" :span="2">
          {{ detail.last_check_response_time != null ? `${detail.last_check_response_time} ms` : '-' }}
        </t-descriptions-item>
      </t-descriptions>

      <!-- Token 信息 -->
      <div class="section-title">Token</div>
      <t-descriptions :column="2" size="small" bordered>
        <t-descriptions-item label="是否已配置">
          <t-tag :theme="detail.has_token ? 'success' : 'default'" variant="light">
            {{ detail.has_token ? '已配置' : '未配置' }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="Token 创建时间">
          {{ formatDateTime(detail.token_created_at) }}
        </t-descriptions-item>
        <t-descriptions-item label="Token 上次重置" :span="2">
          {{ formatDateTime(detail.token_last_reset_at) }}
        </t-descriptions-item>
      </t-descriptions>

      <!-- 描述 -->
      <template v-if="detail.description">
        <div class="section-title">描述</div>
        <div class="description-box">{{ detail.description }}</div>
      </template>

      <!-- 最近 10 条日志 -->
      <div class="section-title">最近 10 条检查日志</div>
      <div v-if="logs.length === 0" class="empty-state">
        <t-empty description="暂无检查记录" />
      </div>
      <t-table v-else :data="logs" :columns="logColumns" :pagination="null" size="small" row-key="id">
        <template #is_healthy="{ row }">
          <t-tag :theme="row.is_healthy ? 'success' : 'danger'" variant="light">
            {{ row.is_healthy ? '成功' : '失败' }}
          </t-tag>
        </template>
        <template #response_time_ms="{ row }">
          {{ row.response_time_ms != null ? `${row.response_time_ms} ms` : '-' }}
        </template>
        <template #checked_at="{ row }">
          {{ formatDateTime(row.checked_at) }}
        </template>
        <template #error_message="{ row }">
          <span v-if="row.error_message" class="error-text">{{ row.error_message }}</span>
          <span v-else class="text-muted">-</span>
        </template>
      </t-table>

      <!-- 元信息 -->
      <div class="section-title">系统信息</div>
      <t-descriptions :column="2" size="small" bordered>
        <t-descriptions-item label="创建时间">
          {{ formatDateTime(detail.created_at) }}
        </t-descriptions-item>
        <t-descriptions-item label="更新时间">
          {{ formatDateTime(detail.updated_at) }}
        </t-descriptions-item>
      </t-descriptions>
    </div>
  </t-dialog>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { serviceApi } from '@/api/service'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  serviceId: { type: Number, default: null },
})
const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const loading = ref(false)
const errorMsg = ref('')
const detail = ref(null)
const logs = ref([])

const title = computed(() =>
  detail.value ? `服务详情 - ${detail.value.name}` : '服务详情',
)

const logColumns = [
  { colKey: 'is_healthy', title: '状态', width: 80 },
  { colKey: 'status_code', title: 'HTTP', width: 80 },
  { colKey: 'response_time_ms', title: '响应时间', width: 110 },
  { colKey: 'error_message', title: '错误信息', minWidth: 160 },
  { colKey: 'checked_at', title: '检查时间', width: 180 },
]

function envTheme(env) {
  return { dev: 'primary', test: 'warning', prod: 'danger' }[env] || 'default'
}

function healthTheme(status) {
  return { healthy: 'success', unhealthy: 'danger', unknown: 'default' }[status] || 'default'
}

function formatDateTime(val) {
  if (!val) return '-'
  return new Date(val).toLocaleString('zh-CN', { hour12: false })
}

async function loadData() {
  if (!props.serviceId) return
  loading.value = true
  errorMsg.value = ''
  detail.value = null
  logs.value = []
  try {
    const [detailRes, logsRes] = await Promise.all([
      serviceApi.getService(props.serviceId),
      serviceApi.listLogs({
        service_id: props.serviceId,
        page_size: 10,
        page: 1,
      }),
    ])
    detail.value = detailRes.data || detailRes
    const logsData = logsRes.data || logsRes
    logs.value = logsData.results || logsData || []
  } catch (e) {
    console.error('[Service Detail] load failed:', e)
    errorMsg.value = e?.message || '加载服务详情失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.modelValue, props.serviceId],
  ([v]) => {
    if (v && props.serviceId) loadData()
  },
)

function handleClose() {
  detail.value = null
  logs.value = []
  errorMsg.value = ''
}
</script>

<style scoped lang="scss">
.detail-content {
  max-height: 70vh;
  overflow-y: auto;
  padding-right: 4px;
}

.section-title {
  margin: 16px 0 8px;
  font-size: 13px;
  font-weight: 600;
  color: #475569;
  padding-left: 8px;
  border-left: 3px solid #3b82f6;
}

.description-box {
  padding: 10px 12px;
  background: #f8fafc;
  border-radius: 4px;
  font-size: 13px;
  color: #334155;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
}

.url-link {
  color: #2563eb;
  text-decoration: none;
  &:hover { text-decoration: underline; }
}

.text-muted {
  color: #94a3b8;
}

.error-text {
  color: #ef4444;
  font-size: 12px;
}

.loading-state,
.error-state,
.empty-state {
  padding: 32px 0;
  display: flex;
  justify-content: center;
}
</style>
