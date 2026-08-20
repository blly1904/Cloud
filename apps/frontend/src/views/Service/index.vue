<template>
  <div class="service-health">
    <div class="page-header">
      <h2>服务健康</h2>
    </div>

    <t-tabs v-model="activeTab" class="service-tabs">
      <!-- 服务列表 -->
      <t-tab-panel value="services" label="服务列表">
        <div class="filter-section">
          <t-space>
            <t-input v-model="filters.search" placeholder="搜索服务名称/代码" clearable style="width: 220px" @enter="handleSearch" />
            <t-select v-model="filters.environment" placeholder="环境" clearable style="width: 130px">
              <t-option value="dev" label="开发" />
              <t-option value="test" label="测试" />
              <t-option value="prod" label="生产" />
            </t-select>
            <t-select v-model="filters.team_id" placeholder="团队" clearable style="width: 180px">
              <t-option v-for="t in teamOptions" :key="t.id" :value="t.id" :label="t.name" />
            </t-select>
            <t-select v-model="filters.status" placeholder="状态" clearable style="width: 120px">
              <t-option value="active" label="启用" />
              <t-option value="inactive" label="停用" />
            </t-select>
            <t-select v-model="filters.health_status" placeholder="健康状态" clearable style="width: 130px">
              <t-option value="healthy" label="健康" />
              <t-option value="unhealthy" label="不健康" />
              <t-option value="unknown" label="未知" />
            </t-select>
            <t-button @click="handleSearch">查询</t-button>
            <t-button variant="outline" @click="handleReset">重置</t-button>
          </t-space>
        </div>

        <div class="toolbar">
          <t-space>
            <t-button variant="outline" @click="handleBatchCheck">
              <template #icon><RefreshIcon /></template>
              批量检查
            </t-button>
            <t-button theme="primary" @click="openCreateDialog">
              <template #icon><AddIcon /></template>
              新建服务
            </t-button>
          </t-space>
        </div>

        <t-table :data="services" :columns="serviceColumns" :loading="servicesLoading" row-key="id">
          <template #environment="{ row }">
            <t-tag :theme="envTheme(row.environment)" variant="light">
              {{ row.environment_display }}
            </t-tag>
          </template>
          <template #status="{ row }">
            <t-tag :theme="row.status === 'active' ? 'success' : 'default'" variant="light">
              {{ row.status_display }}
            </t-tag>
          </template>
          <template #last_check_status="{ row }">
            <t-tag :theme="healthTheme(row.last_check_status)" variant="light">
              {{ row.last_check_status_display }}
            </t-tag>
          </template>
          <template #health_rate_24h="{ row }">
            <span v-if="row.health_rate_24h === null || row.health_rate_24h === undefined" class="text-muted">-</span>
            <span v-else :class="healthRateClass(row.health_rate_24h)">
              {{ row.health_rate_24h }}%
            </span>
          </template>
          <template #last_check_time="{ row }">
            {{ formatDateTime(row.last_check_time) }}
          </template>
          <template #operation="{ row }">
            <t-space>
              <t-button size="small" variant="text" theme="primary" @click="handleCheck(row)">检查</t-button>
              <t-button size="small" variant="text" theme="primary" @click="handleViewDetail(row)">详情</t-button>
              <t-button size="small" variant="text" @click="openEditDialog(row)">编辑</t-button>
              <t-button size="small" variant="text" @click="handleToken(row)">Token</t-button>
              <t-popconfirm content="确定删除该服务？" @confirm="handleDeleteService(row)">
                <t-button size="small" variant="text" theme="danger">删除</t-button>
              </t-popconfirm>
            </t-space>
          </template>
        </t-table>

        <div class="pagination-section">
          <t-pagination
            v-model="servicesPagination.page"
            v-model:page-size="servicesPagination.pageSize"
            :total="servicesPagination.total"
            :page-size-options="[10, 20, 50]"
            :show-jumper="true"
            @change="loadServices"
          />
        </div>
      </t-tab-panel>

      <!-- 负责团队 -->
      <t-tab-panel value="teams" label="负责团队">
        <div class="filter-section teams-filter">
          <t-space align="center">
            <t-input v-model="teamFilters.search" placeholder="搜索团队名称" clearable style="width: 220px" @enter="handleTeamSearch" />
            <t-select v-model="teamFilters.status" placeholder="状态" clearable style="width: 120px">
              <t-option value="active" label="启用" />
              <t-option value="inactive" label="停用" />
            </t-select>
            <t-button @click="handleTeamSearch">查询</t-button>
            <t-button variant="outline" @click="handleTeamReset">重置</t-button>
            <div class="filter-divider"></div>
            <t-button theme="primary" @click="openCreateTeamDialog">
              <template #icon><AddIcon /></template>
              新建团队
            </t-button>
          </t-space>
        </div>

        <t-table :data="teams" :columns="teamColumns" :loading="teamsLoading" row-key="id">
          <template #status="{ row }">
            <t-tag :theme="row.status === 'active' ? 'success' : 'default'" variant="light">
              {{ row.status === 'active' ? '启用' : '停用' }}
            </t-tag>
          </template>
          <template #operation="{ row }">
            <t-space>
              <t-button size="small" variant="text" @click="openEditTeamDialog(row)">编辑</t-button>
              <t-popconfirm content="确定删除该团队？" @confirm="handleDeleteTeam(row)">
                <t-button size="small" variant="text" theme="danger">删除</t-button>
              </t-popconfirm>
            </t-space>
          </template>
        </t-table>

        <div class="pagination-section">
          <t-pagination
            v-model="teamsPagination.page"
            v-model:page-size="teamsPagination.pageSize"
            :total="teamsPagination.total"
            :page-size-options="[10, 20, 50]"
            :show-jumper="true"
            @change="loadTeams"
          />
        </div>
      </t-tab-panel>

      <!-- 检查日志 -->
      <t-tab-panel value="logs" label="检查日志">
        <div class="filter-section">
          <t-space>
            <t-select v-model="logFilters.service_id" placeholder="选择服务" filterable clearable style="width: 220px">
              <t-option v-for="s in serviceOptions" :key="s.id" :value="s.id" :label="s.name" />
            </t-select>
            <t-select v-model="logFilters.is_healthy" placeholder="状态" clearable style="width: 120px">
              <t-option :value="true" label="成功" />
              <t-option :value="false" label="失败" />
            </t-select>
            <t-date-picker v-model="logFilters.start_time" placeholder="开始时间" clearable style="width: 180px" />
            <t-date-picker v-model="logFilters.end_time" placeholder="结束时间" clearable style="width: 180px" />
            <t-button @click="handleLogSearch">查询</t-button>
            <t-button variant="outline" @click="handleLogReset">重置</t-button>
          </t-space>
        </div>

        <t-table :data="logs" :columns="logColumns" :loading="logsLoading" row-key="id">
          <template #is_healthy="{ row }">
            <t-tag :theme="row.is_healthy ? 'success' : 'danger'" variant="light">
              {{ row.is_healthy ? '成功' : '失败' }}
            </t-tag>
          </template>
          <template #response_time_ms="{ row }">
            {{ row.response_time_ms || 0 }} ms
          </template>
          <template #checked_at="{ row }">
            {{ formatDateTime(row.checked_at) }}
          </template>
          <template #error_message="{ row }">
            <span v-if="row.error_message" class="error-text">{{ row.error_message }}</span>
            <span v-else>-</span>
          </template>
        </t-table>

        <div class="pagination-section">
          <t-pagination
            v-model="logsPagination.page"
            v-model:page-size="logsPagination.pageSize"
            :total="logsPagination.total"
            :page-size-options="[10, 20, 50, 100]"
            :show-jumper="true"
            @change="loadLogs"
          />
        </div>
      </t-tab-panel>

      <!-- 健康率统计 -->
      <t-tab-panel value="stats" label="健康率统计">
        <div class="overview-cards">
          <div class="stat-card">
            <div class="card-label">服务总数</div>
            <div class="card-value">{{ overview.total_services }}</div>
          </div>
          <div class="stat-card">
            <div class="card-label">健康服务</div>
            <div class="card-value text-success">{{ overview.healthy_count }}</div>
          </div>
          <div class="stat-card">
            <div class="card-label">不健康服务</div>
            <div class="card-value text-danger">{{ overview.unhealthy_count }}</div>
          </div>
          <div class="stat-card">
            <div class="card-label">24h 平均健康率</div>
            <div class="card-value" :class="healthRateClass(overview.avg_health_rate)">
              {{ overview.avg_health_rate !== null ? overview.avg_health_rate + '%' : '-' }}
            </div>
          </div>
        </div>

        <div class="filter-section">
          <t-space>
            <t-select v-model="statsFilters.environment" placeholder="环境" clearable style="width: 130px">
              <t-option value="dev" label="开发" />
              <t-option value="test" label="测试" />
              <t-option value="prod" label="生产" />
            </t-select>
            <t-select v-model="statsFilters.team_id" placeholder="团队" clearable style="width: 180px">
              <t-option v-for="t in teamOptions" :key="t.id" :value="t.id" :label="t.name" />
            </t-select>
            <t-button @click="handleStatsSearch">查询</t-button>
            <t-button variant="outline" @click="handleStatsReset">重置</t-button>
          </t-space>
        </div>

        <div class="section">
          <h3>实时统计（最近24小时）</h3>
          <t-table :data="realtimeStats" :columns="realtimeColumns" :loading="statsLoading" row-key="service_id">
            <template #health_rate_24h="{ row }">
              <span v-if="row.health_rate_24h === null || row.health_rate_24h === undefined" class="text-muted">-</span>
              <span v-else :class="healthRateClass(row.health_rate_24h)">
                {{ row.health_rate_24h }}%
              </span>
            </template>
            <template #last_check_status="{ row }">
              <t-tag :theme="healthTheme(row.last_check_status)" variant="light">
                {{ healthText(row.last_check_status) }}
              </t-tag>
            </template>
            <template #avg_response_time_ms="{ row }">
              {{ row.avg_response_time_ms !== null ? row.avg_response_time_ms + ' ms' : '-' }}
            </template>
          </t-table>
        </div>

        <div class="section">
          <h3>历史健康率（按天）</h3>
          <div class="date-filters">
            <t-space>
              <t-date-picker v-model="statsFilters.start_date" placeholder="开始日期" clearable style="width: 160px" />
              <t-date-picker v-model="statsFilters.end_date" placeholder="结束日期" clearable style="width: 160px" />
              <t-button size="small" @click="loadHistory">查询历史</t-button>
            </t-space>
          </div>
          <t-table :data="historyStats" :columns="historyColumns" :loading="historyLoading" row-key="id">
            <template #health_rate="{ row }">
              <span :class="healthRateClass(parseFloat(row.health_rate))">
                {{ row.health_rate }}%
              </span>
            </template>
            <template #environment="{ row }">
              <t-tag :theme="envTheme(row.environment)" variant="light">
                {{ row.environment_display }}
              </t-tag>
            </template>
          </t-table>
        </div>
      </t-tab-panel>
    </t-tabs>

    <!-- 服务 新建/编辑 弹窗 -->
    <t-dialog
      v-model:visible="serviceDialogVisible"
      :header="isEditService ? '编辑服务' : '新建服务'"
      width="640px"
      :confirm-on-enter="true"
      :on-confirm="handleSubmitService"
    >
      <t-form ref="serviceFormRef" :data="serviceFormData" :rules="serviceFormRules" label-width="120px">
        <t-form-item label="服务名称" name="name">
          <t-input v-model="serviceFormData.name" placeholder="请输入服务名称" />
        </t-form-item>
        <t-form-item label="服务代码" name="code">
          <t-input v-model="serviceFormData.code" placeholder="请输入服务代码（唯一标识）" :disabled="isEditService" />
        </t-form-item>
        <t-form-item label="服务地址" name="url">
          <t-input v-model="serviceFormData.url" placeholder="如 https://api.example.com" />
        </t-form-item>
        <t-form-item label="健康检查路径" name="health_check_path">
          <t-input v-model="serviceFormData.health_check_path" placeholder="如 /health" />
        </t-form-item>
        <t-form-item label="环境" name="environment">
          <t-select v-model="serviceFormData.environment" placeholder="请选择环境">
            <t-option value="dev" label="开发环境" />
            <t-option value="test" label="测试环境" />
            <t-option value="prod" label="生产环境" />
          </t-select>
        </t-form-item>
        <t-form-item label="负责团队" name="team">
          <t-select v-model="serviceFormData.team" placeholder="请选择团队" filterable clearable>
            <t-option v-for="t in teamOptions" :key="t.id" :value="t.id" :label="t.name" />
          </t-select>
        </t-form-item>
        <t-form-item label="超时时间(秒)" name="timeout_seconds">
          <t-input-number v-model="serviceFormData.timeout_seconds" :min="1" :max="60" />
        </t-form-item>
        <t-form-item label="期望状态码" name="expected_status_codes">
          <t-input v-model="statusCodesInput" placeholder="如 200,201,204（留空表示接受所有2xx）" />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-switch v-model="serviceFormData.statusActive" :custom-value="[true, false]" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="serviceFormData.description" placeholder="请输入描述" :rows="3" />
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 团队 新建/编辑 弹窗 -->
    <t-dialog
      v-model:visible="teamDialogVisible"
      :header="isEditTeam ? '编辑团队' : '新建团队'"
      width="560px"
      :confirm-on-enter="true"
      :on-confirm="handleSubmitTeam"
    >
      <t-form ref="teamFormRef" :data="teamFormData" :rules="teamFormRules" label-width="100px">
        <t-form-item label="团队名称" name="name">
          <t-input v-model="teamFormData.name" placeholder="请输入团队名称" />
        </t-form-item>
        <t-form-item label="团队代码" name="code">
          <t-input v-model="teamFormData.code" placeholder="请输入团队代码（唯一标识）" :disabled="isEditTeam" />
        </t-form-item>
        <t-form-item label="联系邮箱" name="contact_email">
          <t-input v-model="teamFormData.contact_email" placeholder="如 team@example.com" />
        </t-form-item>
        <t-form-item label="联系电话" name="contact_phone">
          <t-input v-model="teamFormData.contact_phone" placeholder="如 13800138000" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="teamFormData.description" placeholder="请输入描述" :rows="3" />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-switch v-model="teamFormData.statusActive" :custom-value="[true, false]" />
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 详情弹窗（只读） -->
    <ServiceDetail v-model="detailVisible" :service-id="detailServiceId" />

    <!-- Token 弹窗 -->
    <t-dialog v-model:visible="tokenDialogVisible" header="Token 管理" width="520px" :footer="false">
      <t-tabs v-model="tokenTab" placement="top">
        <t-tab-panel key="view" value="view" label="查看 Token">
          <div v-if="tokenError" class="token-error">
            <t-alert theme="error" :message="tokenError" />
            <t-button size="small" variant="outline" style="margin-top: 12px" @click="revealToken">重试</t-button>
          </div>
          <div v-else-if="currentToken" class="token-display">
            <t-alert theme="warning" message="请妥善保管 Token，系统每 8 小时自动重置" />
            <div class="token-box">
              <code>{{ currentToken.token }}</code>
              <t-button size="small" @click="copyToken(currentToken.token)">复制</t-button>
            </div>
            <div class="token-info">
              <div>创建时间: {{ formatDateTime(currentToken.token_created_at) }}</div>
              <div>上次重置: {{ formatDateTime(currentToken.token_last_reset_at) }}</div>
            </div>
          </div>
        </t-tab-panel>
        <t-tab-panel key="generate" value="generate" label="生成新 Token">
          <div v-if="generatedToken" class="token-display">
            <t-alert theme="error" message="Token 已被重置，请立即更新调用方配置" />
            <div class="token-box">
              <code>{{ generatedToken.token }}</code>
              <t-button size="small" @click="copyToken(generatedToken.token)">复制</t-button>
            </div>
            <div class="token-info warning">
              <div>重置时间: {{ formatDateTime(generatedToken.reset_at) }}</div>
            </div>
          </div>
          <div v-else>
            <p>生成新 Token 后，原 Token 立即失效。系统也会在每 8 小时自动重置 Token。</p>
            <t-button theme="primary" @click="confirmGenerateToken">立即生成新 Token</t-button>
          </div>
        </t-tab-panel>
      </t-tabs>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed, watch, inject } from 'vue'
import { useRoute } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import { AddIcon, RefreshIcon } from 'tdesign-icons-vue-next'
import { serviceApi } from '@/api/service'
import ServiceDetail from './Detail.vue'

const route = useRoute()

// 从 MainLayout 注入当前 tab 名称，供面包屑使用
const setSubTabName = inject('setSubTabName', () => {})

const tabLabelMap = {
  services: '服务列表',
  logs: '检查日志',
  stats: '健康率统计',
  teams: '负责团队',
}

// 当前激活的 tab（支持 ?tab=xxx 路由参数）
const activeTab = ref('services')

function syncTabFromRoute() {
  const tab = route.query.tab
  // query 缺失或不在白名单内时，落到默认 'services'
  if (tab && ['services', 'teams', 'logs', 'stats'].includes(tab)) {
    activeTab.value = tab
  } else {
    activeTab.value = 'services'
  }
  setSubTabName('health-services', tabLabelMap[activeTab.value] || '')
}

watch(activeTab, (tab) => {
  setSubTabName('health-services', tabLabelMap[tab] || '')
}, { immediate: true })

watch(() => route.query.tab, syncTabFromRoute, { immediate: true })

// ==================== 通用 ====================
const teamOptions = ref([])
const serviceOptions = ref([])

function envTheme(env) {
  return { dev: 'primary', test: 'warning', prod: 'danger' }[env] || 'default'
}

function healthTheme(status) {
  return { healthy: 'success', unhealthy: 'danger', unknown: 'default' }[status] || 'default'
}

function healthText(status) {
  return { healthy: '健康', unhealthy: '不健康', unknown: '未知' }[status] || '-'
}

function healthRateClass(rate) {
  if (rate === null || rate === undefined) return ''
  if (rate >= 99) return 'rate-excellent'
  if (rate >= 95) return 'rate-good'
  return 'rate-bad'
}

function formatDateTime(val) {
  if (!val) return '-'
  return new Date(val).toLocaleString('zh-CN', { hour12: false })
}

async function loadTeamOptions() {
  try {
    const res = await serviceApi.getTeamOptions()
    teamOptions.value = res.data || res || []
  } catch (e) {
    console.error(e)
  }
}

// ==================== 服务列表 ====================
const services = ref([])
const servicesLoading = ref(false)
const servicesPagination = reactive({ page: 1, pageSize: 20, total: 0 })

const filters = reactive({
  search: '',
  environment: undefined,
  team_id: undefined,
  status: undefined,
  health_status: undefined,
})

const serviceColumns = [
  { colKey: 'id', title: 'ID', width: 70 },
  { colKey: 'name', title: '服务名称', minWidth: 160 },
  { colKey: 'code', title: '代码', width: 140 },
  { colKey: 'environment', title: '环境', width: 100 },
  { colKey: 'team_name', title: '负责团队', width: 140 },
  { colKey: 'status', title: '状态', width: 100 },
  { colKey: 'last_check_status', title: '健康状态', width: 110 },
  { colKey: 'health_rate_24h', title: '24h健康率', width: 130 },
  { colKey: 'last_check_response_time', title: '响应时间(ms)', width: 130 },
  { colKey: 'last_check_time', title: '最后检查时间', width: 180 },
  { colKey: 'operation', title: '操作', width: 280, fixed: 'right' },
]

async function loadServices() {
  servicesLoading.value = true
  try {
    const params = {
      page: servicesPagination.page,
      page_size: servicesPagination.pageSize,
      ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v !== '' && v !== undefined)),
    }
    const res = await serviceApi.listServices(params)
    const data = res.data || res
    services.value = data.results || data || []
    servicesPagination.total = data.count || services.value.length
  } catch (e) {
    console.error(e)
  } finally {
    servicesLoading.value = false
  }
}

function handleSearch() {
  servicesPagination.page = 1
  loadServices()
}

function handleReset() {
  Object.keys(filters).forEach((k) => (filters[k] = ''))
  handleSearch()
}

// 服务表单
const serviceDialogVisible = ref(false)
const isEditService = ref(false)
const editingServiceId = ref(null)
const serviceFormRef = ref(null)

const serviceFormData = reactive({
  name: '',
  code: '',
  url: '',
  health_check_path: '/health',
  environment: 'dev',
  team: undefined,
  timeout_seconds: 10,
  expected_status_codes: [],
  status: 'active',
  statusActive: true,
  description: '',
})

const statusCodesInput = ref('')
watch(statusCodesInput, (val) => {
  if (!val) {
    serviceFormData.expected_status_codes = []
    return
  }
  const codes = val.split(',').map((s) => parseInt(s.trim())).filter((n) => !isNaN(n))
  serviceFormData.expected_status_codes = codes
})

const serviceFormRules = {
  name: [{ required: true, message: '请输入服务名称' }],
  code: [{ required: true, message: '请输入服务代码' }],
  url: [
    { required: true, message: '请输入服务地址' },
    {
      validator: (val) => !val || /^https?:\/\/.+/i.test(val),
      message: '请输入合法的URL（需以 http:// 或 https:// 开头）',
    },
  ],
  health_check_path: [
    {
      validator: (val) => !val || val.startsWith('/'),
      message: '健康检查路径需以 / 开头',
    },
  ],
  environment: [{ required: true, message: '请选择环境' }],
}

function resetServiceForm() {
  Object.assign(serviceFormData, {
    name: '',
    code: '',
    url: '',
    health_check_path: '/health',
    environment: 'dev',
    team: undefined,
    timeout_seconds: 10,
    expected_status_codes: [],
    status: 'active',
    statusActive: true,
    description: '',
  })
  statusCodesInput.value = ''
  isEditService.value = false
  editingServiceId.value = null
}

function openCreateDialog() {
  resetServiceForm()
  serviceDialogVisible.value = true
}

async function openEditDialog(row) {
  resetServiceForm()
  try {
    const res = await serviceApi.getService(row.id)
    const data = res.data || res
    Object.assign(serviceFormData, {
      name: data.name,
      code: data.code,
      url: data.url,
      health_check_path: data.health_check_path,
      environment: data.environment,
      team: data.team,
      timeout_seconds: data.timeout_seconds,
      expected_status_codes: data.expected_status_codes || [],
      status: data.status,
      statusActive: data.status === 'active',
      description: data.description || '',
    })
    statusCodesInput.value = (data.expected_status_codes || []).join(',')
    isEditService.value = true
    editingServiceId.value = row.id
    serviceDialogVisible.value = true
  } catch (e) {
    MessagePlugin.error('获取详情失败')
  }
}

async function handleSubmitService() {
  const validateResult = await serviceFormRef.value?.validate()
  if (validateResult !== true) return
  try {
    const payload = {
      ...serviceFormData,
      status: serviceFormData.statusActive ? 'active' : 'inactive',
    }
    if (isEditService.value) {
      await serviceApi.updateService(editingServiceId.value, payload)
      MessagePlugin.success('更新成功')
    } else {
      await serviceApi.createService(payload)
      MessagePlugin.success('创建成功')
    }
    serviceDialogVisible.value = false
    loadServices()
  } catch (e) {
    console.error(e)
  }
}

async function handleDeleteService(row) {
  try {
    await serviceApi.deleteService(row.id)
    MessagePlugin.success('删除成功')
    loadServices()
  } catch (e) {
    console.error(e)
  }
}

async function handleCheck(row) {
  try {
    const res = await serviceApi.healthCheck(row.id, { check_token: false })
    const data = res.data || res
    MessagePlugin.success(`${data.is_healthy ? '健康' : '不健康'} - 状态码: ${data.status_code || '-'}, 耗时: ${data.response_time_ms || 0}ms`)
    loadServices()
  } catch (e) {
    console.error(e)
  }
}

async function handleBatchCheck() {
  try {
    const params = {}
    if (filters.environment) params.environment = filters.environment
    const res = await serviceApi.batchHealthCheck(params)
    const data = res.data || res
    MessagePlugin.success(`批量检查完成: 总计 ${data.total}, 健康 ${data.healthy}, 不健康 ${data.unhealthy}`)
    loadServices()
  } catch (e) {
    console.error(e)
  }
}

// Token
const tokenDialogVisible = ref(false)
const tokenTab = ref('view')
const currentService = ref(null)
const currentToken = ref(null)
const generatedToken = ref(null)
const tokenError = ref('')

async function handleToken(row) {
  currentService.value = row
  currentToken.value = null
  generatedToken.value = null
  tokenError.value = ''
  tokenTab.value = 'view'
  tokenDialogVisible.value = true
  await revealToken()
}

async function revealToken() {
  if (!currentService.value) return
  tokenError.value = ''
  try {
    const res = await serviceApi.manageToken(currentService.value.id, 'reveal')
    currentToken.value = res.data || res
  } catch (e) {
    console.error('[Token reveal] failed:', e)
    tokenError.value = e?.message || '获取 Token 失败，请稍后重试'
    currentToken.value = null
  }
}

async function confirmGenerateToken() {
  if (!currentService.value) return
  try {
    const res = await serviceApi.manageToken(currentService.value.id, 'generate')
    const data = res.data || res
    generatedToken.value = { ...data, reset_at: new Date().toISOString() }
    MessagePlugin.success('Token 已生成')
  } catch (e) {
    console.error('[Token generate] failed:', e)
    MessagePlugin.error(e?.message || 'Token 生成失败')
  }
}

function copyToken(token) {
  navigator.clipboard.writeText(token).then(
    () => MessagePlugin.success('已复制'),
    () => MessagePlugin.error('复制失败'),
  )
}

// 详情
const detailVisible = ref(false)
const detailServiceId = ref(null)

function handleViewDetail(row) {
  detailServiceId.value = row.id
  detailVisible.value = true
}

// ==================== 团队 ====================
const teams = ref([])
const teamsLoading = ref(false)
const teamsPagination = reactive({ page: 1, pageSize: 20, total: 0 })

const teamFilters = reactive({
  search: '',
  status: undefined,
})

const teamColumns = [
  { colKey: 'id', title: 'ID', width: 70 },
  { colKey: 'name', title: '团队名称', minWidth: 140 },
  { colKey: 'code', title: '代码', width: 140 },
  { colKey: 'contact_email', title: '联系邮箱', width: 200 },
  { colKey: 'contact_phone', title: '联系电话', width: 140 },
  { colKey: 'description', title: '描述', minWidth: 180 },
  { colKey: 'status', title: '状态', width: 100 },
  { colKey: 'operation', title: '操作', width: 160, fixed: 'right' },
]

async function loadTeams() {
  teamsLoading.value = true
  try {
    const params = {
      page: teamsPagination.page,
      page_size: teamsPagination.pageSize,
      ...Object.fromEntries(Object.entries(teamFilters).filter(([_, v]) => v !== '' && v !== undefined)),
    }
    const res = await serviceApi.listTeams(params)
    const data = res.data || res
    teams.value = data.results || data || []
    teamsPagination.total = data.count || teams.value.length
  } catch (e) {
    console.error(e)
  } finally {
    teamsLoading.value = false
  }
}

function handleTeamSearch() {
  teamsPagination.page = 1
  loadTeams()
}

function handleTeamReset() {
  Object.keys(teamFilters).forEach((k) => (teamFilters[k] = ''))
  handleTeamSearch()
}

// 团队表单
const teamDialogVisible = ref(false)
const isEditTeam = ref(false)
const editingTeamId = ref(null)
const teamFormRef = ref(null)

const teamFormData = reactive({
  name: '',
  code: '',
  contact_email: '',
  contact_phone: '',
  description: '',
  status: 'active',
  statusActive: true,
})

const teamFormRules = {
  name: [{ required: true, message: '请输入团队名称' }],
  code: [{ required: true, message: '请输入团队代码' }],
}

function resetTeamForm() {
  Object.assign(teamFormData, {
    name: '',
    code: '',
    contact_email: '',
    contact_phone: '',
    description: '',
    status: 'active',
    statusActive: true,
  })
  isEditTeam.value = false
  editingTeamId.value = null
}

function openCreateTeamDialog() {
  resetTeamForm()
  teamDialogVisible.value = true
}

function openEditTeamDialog(row) {
  resetTeamForm()
  Object.assign(teamFormData, {
    name: row.name,
    code: row.code,
    contact_email: row.contact_email || '',
    contact_phone: row.contact_phone || '',
    description: row.description || '',
    status: row.status,
    statusActive: row.status === 'active',
  })
  isEditTeam.value = true
  editingTeamId.value = row.id
  teamDialogVisible.value = true
}

async function handleSubmitTeam() {
  const validateResult = await teamFormRef.value?.validate()
  if (validateResult !== true) return
  try {
    const payload = {
      ...teamFormData,
      status: teamFormData.statusActive ? 'active' : 'inactive',
    }
    if (isEditTeam.value) {
      await serviceApi.updateTeam(editingTeamId.value, payload)
      MessagePlugin.success('更新成功')
    } else {
      await serviceApi.createTeam(payload)
      MessagePlugin.success('创建成功')
    }
    teamDialogVisible.value = false
    loadTeams()
    loadTeamOptions()
  } catch (e) {
    console.error(e)
  }
}

async function handleDeleteTeam(row) {
  try {
    await serviceApi.deleteTeam(row.id)
    MessagePlugin.success('删除成功')
    loadTeams()
    loadTeamOptions()
  } catch (e) {
    console.error(e)
  }
}

// ==================== 检查日志 ====================
const logs = ref([])
const logsLoading = ref(false)
const logsPagination = reactive({ page: 1, pageSize: 20, total: 0 })

const logFilters = reactive({
  service_id: undefined,
  is_healthy: undefined,
  start_time: '',
  end_time: '',
})

const logColumns = [
  { colKey: 'service_name', title: '服务名称', minWidth: 160 },
  { colKey: 'is_healthy', title: '状态', width: 100 },
  { colKey: 'status_code', title: 'HTTP状态码', width: 120 },
  { colKey: 'response_time_ms', title: '响应时间', width: 130 },
  { colKey: 'error_message', title: '错误信息', minWidth: 200 },
  { colKey: 'checked_at', title: '检查时间', width: 200 },
]

async function loadServiceOptions() {
  try {
    const res = await serviceApi.listServices({ page_size: 1000 })
    const data = res.data || res
    serviceOptions.value = data.results || data || []
  } catch (e) {
    console.error(e)
  }
}

async function loadLogs() {
  logsLoading.value = true
  try {
    const params = {
      page: logsPagination.page,
      page_size: logsPagination.pageSize,
    }
    if (logFilters.service_id) params.service_id = logFilters.service_id
    if (logFilters.is_healthy !== undefined && logFilters.is_healthy !== '') {
      params.is_healthy = String(logFilters.is_healthy)
    }
    if (logFilters.start_time) params.start_time = new Date(logFilters.start_time).toISOString()
    if (logFilters.end_time) params.end_time = new Date(logFilters.end_time).toISOString()

    const res = await serviceApi.listLogs(params)
    const data = res.data || res
    logs.value = data.results || data || []
    logsPagination.total = data.count || logs.value.length
  } catch (e) {
    console.error(e)
  } finally {
    logsLoading.value = false
  }
}

function handleLogSearch() {
  logsPagination.page = 1
  loadLogs()
}

function handleLogReset() {
  logFilters.service_id = undefined
  logFilters.is_healthy = undefined
  logFilters.start_time = ''
  logFilters.end_time = ''
  handleLogSearch()
}

// ==================== 健康率统计 ====================
const statsLoading = ref(false)
const historyLoading = ref(false)
const realtimeStats = ref([])
const historyStats = ref([])

const statsFilters = reactive({
  environment: undefined,
  team_id: undefined,
  start_date: '',
  end_date: '',
})

const realtimeColumns = [
  { colKey: 'service_name', title: '服务名称', minWidth: 160 },
  { colKey: 'environment', title: '环境', width: 100 },
  { colKey: 'team_name', title: '团队', width: 140 },
  { colKey: 'last_check_status', title: '当前状态', width: 110 },
  { colKey: 'total_checks_24h', title: '24h检查次数', width: 130 },
  { colKey: 'health_rate_24h', title: '24h健康率', width: 130 },
  { colKey: 'avg_response_time_ms', title: '平均响应时间', width: 150 },
]

const historyColumns = [
  { colKey: 'service_name', title: '服务名称', minWidth: 160 },
  { colKey: 'environment', title: '环境', width: 100 },
  { colKey: 'team_name', title: '团队', width: 140 },
  { colKey: 'stats_date', title: '统计日期', width: 140 },
  { colKey: 'total_checks', title: '总巡检', width: 100 },
  { colKey: 'successful_checks', title: '成功', width: 100 },
  { colKey: 'failed_checks', title: '失败', width: 100 },
  { colKey: 'health_rate', title: '健康率', width: 130 },
  { colKey: 'avg_response_time_ms', title: '平均响应', width: 130 },
]

const overview = computed(() => {
  const total = realtimeStats.value.length
  const healthy = realtimeStats.value.filter((r) => r.last_check_status === 'healthy').length
  const unhealthy = realtimeStats.value.filter((r) => r.last_check_status === 'unhealthy').length
  const rates = realtimeStats.value
    .filter((r) => r.health_rate_24h !== null && r.health_rate_24h !== undefined)
    .map((r) => parseFloat(r.health_rate_24h))
  const avg = rates.length > 0 ? Math.round((rates.reduce((a, b) => a + b, 0) / rates.length) * 100) / 100 : null
  return {
    total_services: total,
    healthy_count: healthy,
    unhealthy_count: unhealthy,
    avg_health_rate: avg,
  }
})

async function loadRealtime() {
  statsLoading.value = true
  try {
    const params = {}
    if (statsFilters.environment) params.environment = statsFilters.environment
    if (statsFilters.team_id) params.team_id = statsFilters.team_id
    const res = await serviceApi.getServiceStats(params)
    realtimeStats.value = res.data || res || []
  } catch (e) {
    console.error(e)
  } finally {
    statsLoading.value = false
  }
}

async function loadHistory() {
  historyLoading.value = true
  try {
    const params = {}
    if (statsFilters.environment) params.environment = statsFilters.environment
    if (statsFilters.team_id) params.team_id = statsFilters.team_id
    if (statsFilters.start_date) params.start_date = statsFilters.start_date
    if (statsFilters.end_date) params.end_date = statsFilters.end_date
    const res = await serviceApi.listStats(params)
    const data = res.data || res
    historyStats.value = data.results || data || []
  } catch (e) {
    console.error(e)
  } finally {
    historyLoading.value = false
  }
}

function handleStatsSearch() {
  loadRealtime()
  loadHistory()
}

function handleStatsReset() {
  statsFilters.environment = undefined
  statsFilters.team_id = undefined
  statsFilters.start_date = ''
  statsFilters.end_date = ''
  handleStatsSearch()
}

onMounted(() => {
  loadTeamOptions()
  loadServices()
  loadTeams()
  loadServiceOptions()
  loadLogs()
  loadRealtime()
  loadHistory()
})
</script>

<style scoped lang="scss">
.service-health {
  padding: 16px;
  background: #f1f5f9;
  min-height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;

  h2 {
    margin: 0;
    font-size: 20px;
    font-weight: 600;
  }
}

.filter-section {
  background: #fff;
  padding: 16px;
  border-radius: 6px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.teams-filter {
  display: flex;
  justify-content: flex-start;
}

.filter-divider {
  width: 1px;
  height: 24px;
  background: #e2e8f0;
  margin: 0 8px;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 12px;
}

.pagination-section {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

.text-muted {
  color: #94a3b8;
}

.rate-excellent {
  color: #10b981;
  font-weight: 600;
}

.rate-good {
  color: #f59e0b;
  font-weight: 600;
}

.rate-bad {
  color: #ef4444;
  font-weight: 600;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card {
  background: #fff;
  padding: 20px;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);

  .card-label {
    font-size: 13px;
    color: #64748b;
    margin-bottom: 8px;
  }

  .card-value {
    font-size: 28px;
    font-weight: 600;
    color: #1e293b;
  }

  .text-success {
    color: #10b981;
  }

  .text-danger {
    color: #ef4444;
  }
}

.section {
  background: #fff;
  padding: 16px;
  border-radius: 6px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);

  h3 {
    margin: 0 0 12px;
    font-size: 15px;
    font-weight: 600;
  }
}

.date-filters {
  margin-bottom: 12px;
}

.error-text {
  color: #ef4444;
  font-size: 12px;
}

.token-display {
  padding: 8px 0;
}

.token-error {
  padding: 8px 0;
}

.token-box {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #f8fafc;
  padding: 12px;
  border-radius: 4px;
  margin: 12px 0;

  code {
    flex: 1;
    font-family: 'Courier New', monospace;
    font-size: 13px;
    color: #1e293b;
    word-break: break-all;
  }
}

.token-info {
  font-size: 12px;
  color: #64748b;
  line-height: 1.8;

  &.warning {
    color: #f59e0b;
    font-weight: 500;
  }
}
</style>
