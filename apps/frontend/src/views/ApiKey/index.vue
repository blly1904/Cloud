<template>
  <div class="page-container">
    <PageHeader title="API Key 管理" sub-title="管理第三方系统调用的 API 密钥">
      <template #actions>
        <t-space>
          <t-button v-if="canCreate" theme="primary" @click="handleAdd">
            <template #icon><AddIcon /></template>
            新建 Key
          </t-button>
        </t-space>
      </template>
    </PageHeader>

    <!-- 搜索筛选 -->
    <div class="search-section">
      <t-card :bordered="false">
        <t-form layout="inline">
          <t-form-item label="Key 名称">
            <t-input
              v-model="searchForm.name"
              placeholder="输入名称搜索"
              clearable
              style="width: 200px"
              @enter="handleSearch"
            />
          </t-form-item>
          <t-form-item label="状态">
            <t-select
              v-model="searchForm.status"
              placeholder="全部"
              clearable
              style="width: 120px"
              :options="statusOptions"
            />
          </t-form-item>
          <t-form-item>
            <t-space>
              <t-button theme="primary" @click="handleSearch">
                <template #icon><SearchIcon /></template>
                搜索
              </t-button>
              <t-button variant="outline" @click="handleReset">重置</t-button>
            </t-space>
          </t-form-item>
        </t-form>
      </t-card>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <t-row :gutter="16">
        <t-col :span="4">
          <t-card :bordered="false" class="stat-card">
            <t-statistic title="总 Key 数" :value="statistics.total" />
          </t-card>
        </t-col>
        <t-col :span="4">
          <t-card :bordered="false" class="stat-card">
            <t-statistic title="启用中" :value="statistics.active" />
          </t-card>
        </t-col>
        <t-col :span="4">
          <t-card :bordered="false" class="stat-card">
            <t-statistic title="今日调用" :value="statistics.todayCalls" />
          </t-card>
        </t-col>
        <t-col :span="4">
          <t-card :bordered="false" class="stat-card">
            <t-statistic title="总调用量" :value="statistics.totalCalls" />
          </t-card>
        </t-col>
        <t-col :span="4">
          <t-card :bordered="false" class="stat-card warning">
            <t-statistic title="失败调用" :value="statistics.failedCalls" />
          </t-card>
        </t-col>
      </t-row>
    </div>

    <!-- 数据表格 -->
    <div class="table-section">
      <t-card :bordered="false">
        <t-table
          :data="tableData"
          :columns="columns"
          :loading="loading"
          :pagination="pagination"
          row-key="id"
          stripe
          hover
          @page-change="handlePageChange"
        >
          <template #name="{ row }">
            <t-space direction="vertical" :size="2">
              <span class="key-name">{{ row.name }}</span>
              <span class="key-desc">{{ row.description }}</span>
            </t-space>
          </template>

          <template #api_key="{ row }">
            <div class="api-key-cell">
              <span v-if="row.show_key" class="key-value">{{ row.api_key }}</span>
              <span v-else class="key-masked">{{ maskKey(row.api_key) }}</span>
              <t-button
                size="small"
                variant="text"
                @click="toggleShowKey(row)"
                :icon="row.show_key ? 'view-off' : 'view'"
              >
                <t-icon :name="row.show_key ? 'view-off' : 'view'" />
              </t-button>
              <t-button size="small" variant="text" @click="copyKey(row)">
                <t-icon name="copy" />
              </t-button>
            </div>
          </template>

          <template #permissions="{ row }">
            <t-space :size="4" style="flex-wrap: wrap">
              <t-tag
                v-for="perm in row.permissions"
                :key="perm"
                size="small"
                variant="outline"
              >
                {{ perm }}
              </t-tag>
            </t-space>
          </template>

          <template #status="{ row }">
            <t-tag :theme="row.status === 1 ? 'success' : 'default'" variant="light" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </t-tag>
          </template>

          <template #rate_limit="{ row }">
            <span>{{ row.rate_limit || '无限制' }}</span>
          </template>

          <template #call_count="{ row }">
            <span>{{ formatNumber(row.call_count) }}</span>
          </template>

          <template #last_called_at="{ row }">
            {{ row.last_called_at ? formatDateTime(row.last_called_at) : '-' }}
          </template>

          <template #actions="{ row }">
            <t-button v-if="canEdit" size="small" variant="text" @click="handleEdit(row)">编辑</t-button>
            <t-button v-if="canEdit" size="small" variant="text" theme="warning" @click="handleRegenerate(row)">重置 Key</t-button>
            <t-button
              v-if="canEdit"
              size="small"
              variant="text"
              :theme="row.status === 1 ? 'danger' : 'success'"
              @click="handleToggle(row)"
            >
              {{ row.status === 1 ? '禁用' : '启用' }}
            </t-button>
            <t-button v-if="canDelete" size="small" variant="text" theme="danger" @click="handleDelete(row)">删除</t-button>
          </template>
        </t-table>
      </t-card>
    </div>

    <!-- 新增/编辑弹窗 -->
    <t-dialog
      v-model:visible="dialogVisible"
      :header="isEdit ? '编辑 Key' : '新建 Key'"
      width="550px"
      :footer="false"
    >
      <t-form
        ref="formRef"
        :data="formData"
        :rules="rules"
        label-align="right"
        label-width="100px"
        colon
      >
        <t-form-item label="Key 名称" name="name">
          <t-input v-model="formData.name" placeholder="如：监控系统对接" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="formData.description" placeholder="Key 的用途描述" />
        </t-form-item>
        <t-form-item label="权限范围" name="permissions">
          <t-checkbox-group v-model="formData.permissions">
            <t-checkbox value="asset:read">资产 - 只读</t-checkbox>
            <t-checkbox value="asset:write">资产 - 读写</t-checkbox>
            <t-checkbox value="account:read">账户 - 只读</t-checkbox>
          </t-checkbox-group>
        </t-form-item>
        <t-form-item label="调用限制">
          <t-input-number
            v-model="formData.rate_limit"
            :min="0"
            :step="100"
            placeholder="每小时调用次数（0为无限制）"
            style="width: 100%"
          />
        </t-form-item>
        <t-form-item label="过期时间">
          <t-date-picker
            v-model="formData.expires_at"
            mode="date"
            placeholder="不设置则永久有效"
            clearable
            style="width: 100%"
          />
        </t-form-item>
        <t-form-item label="状态">
          <t-radio-group v-model="formData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="dialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleSubmit" :loading="submitLoading">确定</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 重置 Key 确认弹窗 -->
    <t-dialog
      v-model:visible="regenerateVisible"
      header="重置 Key"
      width="400px"
      :footer="false"
    >
      <t-alert theme="warning" message="重置后旧的 Key 将立即失效，请及时更新您的调用配置" style="margin-bottom: 16px" />
      <t-form label-align="right" label-width="80px">
        <t-form-item label="名称">
          <span>{{ currentRow?.name }}</span>
        </t-form-item>
        <t-form-item label="确认重置">
          <t-checkbox v-model="confirmRegenerate">我确认要重置此 Key</t-checkbox>
        </t-form-item>
      </t-form>
      <div style="text-align: right; margin-top: 16px">
        <t-space>
          <t-button variant="outline" @click="regenerateVisible = false">取消</t-button>
          <t-button theme="warning" @click="confirmRegenerateKey" :disabled="!confirmRegenerate">
            确认重置
          </t-button>
        </t-space>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { AddIcon, SearchIcon } from 'tdesign-icons-vue-next'
import PageHeader from '@/components/common/PageHeader.vue'
import { apiKeyApi } from '@/api/system'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const regenerateVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const currentRow = ref(null)
const confirmRegenerate = ref(false)
const tableData = ref([])

const searchForm = reactive({
  name: '',
  status: null
})

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0
})

// 当前用户权限
const currentUser = computed(() => {
  try {
    return JSON.parse(localStorage.getItem('account') || '{}')
  } catch {
    return {}
  }
})

const userPerms = computed(() => currentUser.value?.permissions || [])

const canCreate = computed(() => userPerms.value?.includes('api_key:create') || currentUser.value?.is_superuser)
const canEdit = computed(() => userPerms.value?.includes('api_key:edit') || userPerms.value?.includes('api_key:update') || currentUser.value?.is_superuser)
const canDelete = computed(() => userPerms.value?.includes('api_key:delete') || currentUser.value?.is_superuser)

const statistics = reactive({
  total: 0,
  active: 0,
  todayCalls: 0,
  totalCalls: 0,
  failedCalls: 0
})

const statusOptions = [
  { value: 1, label: '启用' },
  { value: 0, label: '禁用' }
]

const columns = [
  { colKey: 'id', title: 'ID', width: 60 },
  { colKey: 'name', title: '名称/描述', width: 200 },
  { colKey: 'tenant_name', title: '所属组织', width: 140, ellipsis: true },
  { colKey: 'api_key', title: 'API Key', width: 350 },
  { colKey: 'permissions', title: '权限范围', width: 280 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'rate_limit', title: '调用限制', width: 100 },
  { colKey: 'call_count', title: '调用次数', width: 100 },
  { colKey: 'last_called_at', title: '最后调用', width: 160 },
  { colKey: 'created_at', title: '创建时间', width: 160 },
  { colKey: 'actions', title: '操作', width: 280, fixed: 'right' }
]

const formData = reactive({
  name: '',
  description: '',
  permissions: [],
  rate_limit: 0,
  expires_at: null,
  status: 1
})

const rules = {
  name: [{ required: true, message: '请输入 Key 名称', trigger: 'blur' }]
}

const maskKey = (key) => {
  if (!key) return ''
  if (key.length <= 12) return '*'.repeat(key.length)
  return key.substring(0, 8) + '*'.repeat(key.length - 12) + key.substring(key.length - 4)
}

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  if (num >= 1000) return (num / 1000).toFixed(1) + 'k'
  return num.toString()
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const toggleShowKey = (row) => {
  row.show_key = !row.show_key
}

const copyKey = async (row) => {
  try {
    await navigator.clipboard.writeText(row.api_key)
    MessagePlugin.success('Key 已复制到剪贴板')
  } catch {
    MessagePlugin.error('复制失败')
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }
    if (searchForm.name) params.name = searchForm.name
    if (searchForm.status !== null) params.status = searchForm.status

    const res = await apiKeyApi.list(params)
    const data = res.results || res.data?.results || res.data || []
    tableData.value = Array.isArray(data) ? data : []
    tableData.value.forEach(item => item.show_key = false)
    pagination.total = res.count || res.data?.count || tableData.value.length

    // 从后端获取真实统计数据
    try {
      const statsRes = await apiKeyApi.statistics()
      const stats = statsRes.data || statsRes
      statistics.total = stats.total || pagination.total
      statistics.active = stats.active || tableData.value.filter(item => item.status === 1).length
      statistics.todayCalls = stats.today_calls || 0
      statistics.totalCalls = stats.total_calls || 0
      statistics.failedCalls = stats.today_failed || 0
    } catch (e) {
      // 如果统计接口失败，使用表格数据计算
      statistics.total = pagination.total
      statistics.active = tableData.value.filter(item => item.status === 1).length
      statistics.todayCalls = 0
      statistics.totalCalls = 0
      statistics.failedCalls = 0
    }
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.current = 1
  fetchData()
}

const handleReset = () => {
  searchForm.name = ''
  searchForm.status = null
  handleSearch()
}

const handlePageChange = (pageInfo) => {
  pagination.current = pageInfo.current
  pagination.pageSize = pageInfo.pageSize
  fetchData()
}

const handleAdd = () => {
  isEdit.value = false
  Object.assign(formData, {
    name: '',
    description: '',
    permissions: [],
    rate_limit: 0,
    expires_at: null,
    status: 1
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentRow.value = row
  Object.assign(formData, {
    name: row.name,
    description: row.description,
    permissions: row.permissions || [],
    rate_limit: row.rate_limit,
    expires_at: row.expires_at,
    status: row.status
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return

  submitLoading.value = true
  try {
    const data = { ...formData }
    if (isEdit.value) {
      await apiKeyApi.update(currentRow.value.id, data)
      MessagePlugin.success('编辑成功')
    } else {
      await apiKeyApi.create(data)
      MessagePlugin.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('保存失败:', error)
    MessagePlugin.error('保存失败')
  } finally {
    submitLoading.value = false
  }
}

const handleRegenerate = (row) => {
  currentRow.value = row
  confirmRegenerate.value = false
  regenerateVisible.value = true
}

const confirmRegenerateKey = async () => {
  try {
    const res = await apiKeyApi.regenerate(currentRow.value.id)
    MessagePlugin.success('Key 重置成功')
    regenerateVisible.value = false
    fetchData()
  } catch (error) {
    console.error('重置失败:', error)
    MessagePlugin.error('重置失败')
  }
}

const handleToggle = async (row) => {
  const action = row.status === 1 ? '禁用' : '启用'
  const dialog = DialogPlugin.confirm({
    header: `确认${action}`,
    body: `确定要${action} Key「${row.name}」吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await apiKeyApi.toggle(row.id)
        MessagePlugin.success(`${action}成功`)
        fetchData()
      } catch (error) {
        console.error(`${action}失败:`, error)
        MessagePlugin.error(`${action}失败`)
      } finally {
        dialog.destroy()
      }
    }
  })
}

const handleDelete = (row) => {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除 Key「${row.name}」吗？删除后不可恢复！`,
    theme: 'danger',
    onConfirm: async () => {
      try {
        await apiKeyApi.delete(row.id)
        MessagePlugin.success('删除成功')
        fetchData()
      } catch (error) {
        console.error('删除失败:', error)
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.search-section {
  margin-bottom: 16px;
}

.stats-section {
  margin-bottom: 16px;

  .stat-card {
    text-align: center;

    &.warning :deep(.t-statistic__content-value) {
      color: var(--td-warning-color);
    }
  }
}

.table-section {
  :deep(.t-card) {
    border-radius: var(--border-radius-lg);
  }
}

.api-key-cell {
  display: flex;
  align-items: center;
  gap: 4px;

  .key-value {
    font-family: monospace;
    font-size: 12px;
    background: #f5f5f5;
    padding: 2px 6px;
    border-radius: 4px;
    max-width: 240px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .key-masked {
    font-family: monospace;
    font-size: 12px;
    color: var(--text-secondary);
  }
}

.key-name {
  font-weight: 500;
}

.key-desc {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
