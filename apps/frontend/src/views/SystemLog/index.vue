<template>
  <div class="system-log">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>操作日志</h2>
      <t-space>
        <t-button
          v-if="selectedRows.length > 0 && canDelete"
          theme="danger"
          @click="handleBatchDelete"
        >
          <template #icon><DeleteIcon /></template>
          批量删除 ({{ selectedRows.length }})
        </t-button>
        <t-button v-if="canDelete" theme="danger" @click="handleClear">
          <template #icon><DeleteIcon /></template>
          清空
        </t-button>
        <t-button v-if="canExport" variant="outline" @click="handleExport">
          <template #icon><DownloadIcon /></template>
          导出
        </t-button>
      </t-space>
    </div>

    <!-- 筛选区域 -->
    <div class="filter-section">
      <t-space>
        <t-input
          v-model="searchForm.account_name"
          placeholder="账户名"
          clearable
          style="width: 160px"
        />
        <t-select
          v-model="searchForm.operation"
          placeholder="操作类型"
          clearable
          style="width: 140px"
          :options="actionOptions"
        />
        <t-select
          v-model="searchForm.status"
          placeholder="状态"
          clearable
          style="width: 120px"
          :options="statusOptions"
        />
        <t-select
          v-model="searchForm.resource_type"
          placeholder="资源类型"
          clearable
          style="width: 140px"
          :options="resourceTypeOptions"
        />
        <t-input
          v-model="searchForm.request_url"
          placeholder="模糊搜索路径"
          clearable
          style="width: 200px"
        />
        <t-date-range-picker
          v-model="dateRange"
          placeholder="选择日期范围"
          allow-input-clear
          style="width: 280px"
        />
        <t-button theme="primary" @click="handleSearch">
          <template #icon><SearchIcon /></template>
          查询
        </t-button>
        <t-button variant="outline" @click="handleReset">重置</t-button>
      </t-space>
    </div>

    <!-- 数据表格 -->
    <div class="table-section">
      <t-table
          :data="tableData"
          :columns="columns"
          :loading="loading"
          :selected-row-keys="selectedRows"
          row-key="id"
          @page-change="handlePageChange"
          @row-click="handleRowClick"
          @select-change="handleSelectionChange"
        >
          <template #action="{ row }">
            {{ getActionName(row.action) }}
          </template>

          <template #request_method="{ row }">
            {{ row.request_method || '-' }}
          </template>

          <template #request_url="{ row }">
            <span class="url-cell">{{ row.request_url || '-' }}</span>
          </template>

          <template #status_code="{ row }">
            {{ row.status_code || '-' }}
          </template>

          <template #resource_type="{ row }">
            {{ row.resource_type || '-' }}
          </template>

          <template #status="{ row }">
            <t-tag v-if="row.status !== 1" theme="danger" variant="light" size="small">
              失败
            </t-tag>
            <span v-else class="status-success">成功</span>
          </template>

          <template #description="{ row }">
            {{ row.description || '-' }}
          </template>

          <template #is_read="{ row }">
            <t-tag theme="default" variant="light" size="small">
              {{ row.is_read ? '已读' : '未读' }}
            </t-tag>
          </template>

          <template #created_at="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>

          <template #actions="{ row }">
            <t-button size="small" variant="text" @click.stop="handleViewDetail(row)">详情</t-button>
            <t-button
              size="small"
              variant="text"
              theme="danger"
              @click.stop="handleDelete(row)"
            >
              删除
            </t-button>
          </template>
        </t-table>

        <!-- 分页 -->
        <div class="pagination-section">
          <t-pagination
            v-model="pagination.current"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-size-options="[10, 20, 50]"
            :show-jumper="true"
            @change="handlePageChange"
          />
        </div>
    </div>

    <!-- 详情弹窗 -->
    <t-dialog
      v-model:visible="detailVisible"
      header="日志详情"
      width="700px"
      :footer="false"
    >
      <div v-if="currentLog" class="log-detail">
        <t-descriptions :column="2" bordered size="small">
          <t-descriptions-item label="日志ID">{{ currentLog.id }}</t-descriptions-item>
          <t-descriptions-item label="操作时间">{{ formatDateTime(currentLog.created_at) }}</t-descriptions-item>
          <t-descriptions-item label="操作账户">{{ currentLog.account_name }}</t-descriptions-item>
          <t-descriptions-item label="真实姓名">{{ currentLog.real_name || '-' }}</t-descriptions-item>
          <t-descriptions-item label="操作类型">
            <t-tag theme="default" variant="light" size="small">
              {{ getActionName(currentLog.action) }}
            </t-tag>
          </t-descriptions-item>
          <t-descriptions-item label="执行状态">
            <t-tag :theme="currentLog.status === 1 ? 'success' : 'danger'" size="small">
              {{ currentLog.status === 1 ? '成功' : '失败' }}
            </t-tag>
          </t-descriptions-item>
          <t-descriptions-item label="资源类型">{{ currentLog.resource_type || '-' }}</t-descriptions-item>
          <t-descriptions-item label="资源ID">{{ currentLog.target_id || '-' }}</t-descriptions-item>
          <t-descriptions-item label="IP地址" :span="2">{{ currentLog.ip_address || '-' }}</t-descriptions-item>
          <t-descriptions-item label="操作描述" :span="2">{{ currentLog.description || '-' }}</t-descriptions-item>
        </t-descriptions>

        <!-- 请求信息 -->
        <div class="detail-section">
          <div class="section-title">请求信息</div>
          <t-card :bordered="false" size="small">
            <t-form label-width="80px" size="small">
              <t-form-item label="请求方法">
                <t-tag :theme="getMethodTheme(currentLog.request_method)" size="small">
                  {{ currentLog.request_method || '-' }}
                </t-tag>
              </t-form-item>
              <t-form-item label="请求路径">
                <span class="url-text">{{ currentLog.request_url || '-' }}</span>
              </t-form-item>
              <t-form-item v-if="currentLog.request_params" label="请求参数">
                <JsonTree :data="currentLog.request_params" />
              </t-form-item>
            </t-form>
          </t-card>
        </div>

        <!-- 响应信息 -->
        <div class="detail-section">
          <div class="section-title">
            响应信息
            <t-button
              v-if="currentLog.raw_response === undefined && !loadingRaw"
              size="small"
              variant="outline"
              @click="loadRawResponse"
            >
              查看原始数据
            </t-button>
            <t-loading v-if="loadingRaw" size="small" style="display: inline-block; margin-left: 8px;" />
          </div>
          <t-card :bordered="false" size="small">
            <t-form label-width="80px" size="small">
              <t-form-item label="响应状态">
                <t-tag :theme="currentLog.status === 1 ? 'success' : 'danger'" size="small">
                  {{ currentLog.status === 1 ? '成功' : '失败' }}
                </t-tag>
              </t-form-item>
              <t-form-item label="响应耗时">
                <span>{{ currentLog.duration_ms ? currentLog.duration_ms + ' ms' : '-' }}</span>
              </t-form-item>
              <t-form-item v-if="currentLog.detail?.response" label="响应摘要">
                <JsonTree :data="currentLog.detail.response" />
              </t-form-item>
            </t-form>

            <!-- 原始响应数据 -->
            <div v-if="rawResponseData" class="raw-response-section">
              <div class="raw-title">原始响应数据：</div>
              <pre class="raw-content">{{ formatJson(rawResponseData) }}</pre>
            </div>
          </t-card>
        </div>

        <!-- 用户权限信息 -->
        <div v-if="currentLog.user_roles?.length || hasGroupedPermissions" class="detail-section">
          <div class="section-title">用户权限</div>
          <t-card :bordered="false" size="small">
            <div v-if="currentLog.user_roles?.length" class="permission-section">
              <div class="permission-label">角色：</div>
              <t-space>
                <t-tag
                  v-for="role in currentLog.user_roles"
                  :key="role.id"
                  theme="primary"
                  variant="light"
                  size="small"
                >
                  {{ role.name }}
                </t-tag>
              </t-space>
            </div>
            <div v-if="hasGroupedPermissions" class="permission-groups">
              <div
                v-for="(perms, module) in currentLog.user_permissions"
                :key="module"
                class="permission-group"
              >
                <div class="group-label">{{ module }}</div>
                <t-space default-size="small" wrap>
                  <t-tag
                    v-for="perm in perms"
                    :key="perm.id"
                    theme="default"
                    variant="outline"
                    size="small"
                    :title="perm.codename"
                  >
                    {{ perm.name }} <span class="perm-codename">({{ perm.codename }})</span>
                  </t-tag>
                </t-space>
              </div>
            </div>
            <div v-else-if="!currentLog.user_roles?.length" class="permission-section">
              <span class="text-muted">该用户暂无权限信息</span>
            </div>
          </t-card>
        </div>

        <!-- 错误信息 -->
        <div v-if="currentLog.error_msg" class="detail-section">
          <div class="section-title error-title">错误信息</div>
          <t-alert theme="error" :message="currentLog.error_msg" />
        </div>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, inject } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { SearchIcon, DownloadIcon, DeleteIcon } from 'tdesign-icons-vue-next'
import JsonTree from '@/components/common/JsonTree.vue'
import { systemLogApi } from '@/api/system'

// 按钮权限控制
const currentUser = inject('currentUser')
const userPerms = computed(() => currentUser?.value?.permissions || currentUser?.value?.perms || [])
const canDelete = computed(() => userPerms.value.includes('log:delete') || currentUser?.value?.is_superuser)
const canExport = computed(() => userPerms.value.includes('log:export') || currentUser?.value?.is_superuser)

const loading = ref(false)
const tableData = ref([])
const detailVisible = ref(false)
const currentLog = ref(null)
const selectedRows = ref([])
const rawResponseData = ref(null)
const loadingRaw = ref(false)

const dateRange = ref([])
const searchForm = reactive({
  account_name: '',
  operation: null,
  resource_type: null,
  status: null,
  request_url: ''
})

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0
})

const actionOptions = [
  { value: 'create', label: '新增' },
  { value: 'update', label: '更新' },
  { value: 'delete', label: '删除' },
  { value: 'login', label: '登录' },
  { value: 'logout', label: '登出' },
  { value: 'export', label: '导出' },
  { value: 'import', label: '导入' },
  { value: 'dispatch', label: '派发' },
  { value: 'process', label: '处理' },
  { value: 'approve', label: '审批' }
]

const resourceTypeOptions = [
  { value: 'user', label: '用户' },
  { value: 'role', label: '角色' },
  { value: 'permission', label: '权限' },
  { value: 'asset', label: '资产' },
  { value: 'location', label: '位置' },
  { value: 'asset_type', label: '资产类型' }
]

const statusOptions = [
  { value: 'success', label: '成功' },
  { value: 'fail', label: '失败' }
]

const columns = [
  { colKey: 'row-select', type: 'multiple', width: 60 },
  { colKey: 'id', title: 'ID', width: 80 },
  { colKey: 'account_name', title: '账户名', width: 120 },
  { colKey: 'tenant_name', title: '所属组织', width: 140, ellipsis: true },
  { colKey: 'action', title: '操作类型', width: 100 },
  { colKey: 'request_method', title: '请求方法', width: 90 },
  { colKey: 'request_url', title: '请求路径', minWidth: 280 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'status_code', title: '状态码', width: 80 },
  { colKey: 'module', title: '模块', width: 100 },
  { colKey: 'resource_type', title: '资源类型', width: 100 },
  { colKey: 'ip_address', title: 'IP', width: 140 },
  { colKey: 'created_at', title: '操作时间', width: 180 },
  { colKey: 'description', title: '操作描述', ellipsis: true },
  { colKey: 'real_name', title: '真实姓名', width: 120 },
  { colKey: 'actions', title: '操作', width: 160, fixed: 'right' },
]

const getActionTheme = (action) => {
  const themes = {
    create: 'success',
    update: 'primary',
    delete: 'danger',
    login: 'warning',
    logout: 'default',
    export: 'default',
    import: 'warning',
    dispatch: 'primary',
    process: 'success',
    approve: 'success'
  }
  return themes[action] || 'default'
}

const getMethodTheme = (method) => {
  const themes = {
    'GET': 'primary',
    'POST': 'success',
    'PUT': 'warning',
    'PATCH': 'warning',
    'DELETE': 'danger'
  }
  return themes[method] || 'default'
}

const getStatusCodeTheme = (code) => {
  if (!code) return 'default'
  if (code >= 200 && code < 300) return 'success'
  if (code >= 400 && code < 500) return 'warning'
  if (code >= 500) return 'danger'
  return 'default'
}

const getActionName = (action) => {
  const names = {
    create: '新增',
    update: '更新',
    delete: '删除',
    query: '查询',
    login: '登录',
    logout: '登出',
    export: '导出',
    import: '导入',
    dispatch: '派发',
    process: '处理',
    approve: '审批'
  }
  return names[action] || action
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

// 检查是否有分组权限
const hasGroupedPermissions = computed(() => {
  if (!currentLog.value?.user_permissions) return false
  return Object.keys(currentLog.value.user_permissions).length > 0
})

const formatJson = (data) => {
  if (!data) return ''
  if (typeof data === 'string') {
    try {
      return JSON.stringify(JSON.parse(data), null, 2)
    } catch {
      return data
    }
  }
  return JSON.stringify(data, null, 2)
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }

    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    if (searchForm.account_name) params.account_name = searchForm.account_name
    if (searchForm.operation) params.operation = searchForm.operation
    if (searchForm.resource_type) params.resource_type = searchForm.resource_type
    if (searchForm.status !== null && searchForm.status !== undefined) params.result = searchForm.status
    if (searchForm.request_url) params.search = searchForm.request_url

    const res = await systemLogApi.list(params)
    const data = res.results || res.data?.results || res.data || []
    tableData.value = Array.isArray(data) ? data : []
    pagination.total = res.count || res.data?.count || tableData.value.length
    selectedRows.value = []
  } catch (error) {
    console.error('获取数据失败:', error)
    MessagePlugin.error('获取日志失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.current = 1
  fetchData()
}

const handleReset = () => {
  dateRange.value = []
  searchForm.account_name = ''
  searchForm.operation = null
  searchForm.resource_type = null
  searchForm.status = null
  searchForm.request_url = ''
  handleSearch()
}

const handlePageChange = (pageInfo) => {
  pagination.current = pageInfo.current
  pagination.pageSize = pageInfo.pageSize
  fetchData()
}

const handleRowClick = (e) => {
  // 行点击
}

const handleSelectionChange = (value) => {
  selectedRows.value = value
}

const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    MessagePlugin.warning('请先选择要删除的日志')
    return
  }
  const dialog = DialogPlugin.confirm({
    title: '确认批量删除',
    header: `确认删除选中的 ${selectedRows.value.length} 条日志？`,
    body: '删除后无法恢复，请谨慎操作',
    theme: 'danger',
    onConfirm: async () => {
      try {
        await systemLogApi.batchDelete(selectedRows.value)
        MessagePlugin.success('删除成功')
        selectedRows.value = []
        fetchData()
        dialog.destroy()
      } catch (error) {
        console.error('删除失败:', error)
        MessagePlugin.error('删除失败')
        dialog.destroy()
      }
    },
  })
}

const handleViewDetail = async (row) => {
  try {
    const res = await systemLogApi.detail(row.id)
    currentLog.value = res.data || res
    rawResponseData.value = null
    detailVisible.value = true
  } catch (error) {
    console.error('获取详情失败:', error)
    MessagePlugin.error('获取详情失败')
  }
}

const loadRawResponse = async () => {
  if (!currentLog.value?.id || rawResponseData.value !== null) return
  loadingRaw.value = true
  try {
    const res = await systemLogApi.rawResponse(currentLog.value.id)
    const data = res.data || res
    rawResponseData.value = data.raw_response
  } catch (error) {
    console.error('获取原始响应失败:', error)
    MessagePlugin.error('获取原始响应失败')
  } finally {
    loadingRaw.value = false
  }
}

const handleMarkRead = async (row) => {
  // 标记已读
  row.is_read = true
  MessagePlugin.success('已标记为已读')
}

const handleDelete = async (row) => {
  try {
    await systemLogApi.delete(row.id)
    MessagePlugin.success('删除成功')
    fetchData()
  } catch (error) {
    console.error('删除失败:', error)
    MessagePlugin.error('删除失败')
  }
}

const handleClear = async () => {
  const dialog = DialogPlugin.confirm({
    title: '确认清空',
    header: '确认清空所有操作日志？',
    body: '清空操作将删除所有日志记录，此操作不可恢复！',
    theme: 'danger',
    onConfirm: async () => {
      try {
        await systemLogApi.clear()
        MessagePlugin.success('清空成功')
        fetchData()
        dialog.destroy()
      } catch (error) {
        console.error('清空失败:', error)
        MessagePlugin.error('清空失败')
        dialog.destroy()
      }
    },
  })
}

const handleExport = async () => {
  try {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    if (searchForm.account_name) params.account_name = searchForm.account_name
    if (searchForm.operation) params.operation = searchForm.operation
    if (searchForm.resource_type) params.resource_type = searchForm.resource_type
    if (searchForm.status !== null && searchForm.status !== undefined) params.result = searchForm.status
    if (searchForm.request_url) params.search = searchForm.request_url

    const res = await systemLogApi.export(params)
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    const now = new Date()
const year = now.getFullYear()
const month = String(now.getMonth() + 1).padStart(2, '0')
a.download = `操作日志${year}年${month}月.xlsx`
    a.click()
    URL.revokeObjectURL(url)
    MessagePlugin.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    MessagePlugin.error('导出失败')
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.system-log {
  padding: 24px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}
.page-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}
.filter-section {
  background: #fff;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 16px;
}
.table-section {
  background: #fff;
  padding: 16px;
  border-radius: 8px;
}
.pagination-section {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.status-success {
  color: var(--td-success-color);
  font-weight: 500;
}

.log-detail {
  .detail-section {
    margin-top: 16px;

    .section-title {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 8px;
      padding-left: 4px;
      border-left: 3px solid var(--td-brand-color);
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .error-title {
      border-left-color: var(--td-danger-color);
    }

    .raw-response-section {
      margin-top: 16px;
      border-top: 1px dashed #e7e7e7;
      padding-top: 12px;

      .raw-title {
        font-size: 13px;
        font-weight: 500;
        color: var(--text-primary);
        margin-bottom: 8px;
      }

      .raw-content {
        background: #f5f5f5;
        padding: 12px;
        border-radius: 4px;
        font-size: 12px;
        line-height: 1.6;
        max-height: 400px;
        overflow: auto;
        white-space: pre-wrap;
        word-break: break-all;
        margin: 0;
      }
    }

    .permission-section {
      margin-bottom: 12px;

      &:last-child {
        margin-bottom: 0;
      }

      .permission-label {
        font-size: 13px;
        color: var(--text-secondary);
        margin-bottom: 8px;
      }
    }

    .permission-groups {
      margin-top: 12px;
    }

    .permission-group {
      margin-bottom: 12px;

      &:last-child {
        margin-bottom: 0;
      }

      .group-label {
        font-size: 13px;
        color: var(--text-primary);
        font-weight: 500;
        margin-bottom: 8px;
        padding-left: 4px;
        border-left: 2px solid var(--td-brand-color);
      }

      .perm-codename {
        font-size: 11px;
        color: var(--text-secondary);
        margin-left: 4px;
      }
    }

    .text-muted {
      color: var(--text-secondary);
      font-size: 13px;
    }
  }

  .json-content {
    background: #f5f5f5;
    padding: 12px;
    border-radius: 4px;
    font-size: 12px;
    line-height: 1.6;
    max-height: 300px;
    overflow: auto;
    white-space: pre-wrap;
    word-break: break-all;
    margin: 0;
  }

  .url-text {
    word-break: break-all;
    font-size: 12px;
  }

  .user-agent-text {
    word-break: break-all;
    font-size: 11px;
    color: var(--text-secondary);
  }

  .change-comparison {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;

    .change-card {
      :deep(.t-card__header) {
        padding: 8px 12px;
      }

      :deep(.t-card__body) {
        padding: 8px 12px;
      }
    }
  }
}
</style>
