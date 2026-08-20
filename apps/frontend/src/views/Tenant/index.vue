<template>
  <div class="page-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>组织管理</h2>
      <t-space>
        <t-button v-if="canImport" variant="outline" @click="showImportDialog = true">
          <template #icon><UploadIcon /></template>
          导入
        </t-button>
        <t-button v-if="canExport" theme="default" variant="outline" @click="handleExport">
          <template #icon><DownloadIcon /></template>
          导出
        </t-button>
        <t-button v-if="canCreate" theme="primary" @click="handleAdd">
          <template #icon><AddIcon /></template>
          创建组织
        </t-button>
      </t-space>
    </div>

    <!-- 筛选区域 -->
    <div class="filter-section">
      <t-space>
        <t-input
          v-model="searchForm.search"
          placeholder="名称/编码/联系人/手机/邮箱"
          clearable
          style="width: 220px"
          @enter="handleSearch"
        />
        <t-select
          v-model="searchForm.status"
          placeholder="状态"
          clearable
          style="width: 120px"
          :options="statusOptions"
        />
        <t-date-range-picker
          v-model="dateRange"
          clearable
          style="width: 260px"
          @change="handleDateChange"
        />
        <t-button theme="primary" @click="handleSearch">
          <template #icon><SearchIcon /></template>
          查询
        </t-button>
        <t-button variant="outline" @click="handleReset">重置</t-button>
      </t-space>
    </div>

    <!-- 表格 -->
    <div class="table-section">
      <t-table
          :data="tableData"
          :columns="columns"
          :loading="loading"
          :pagination="pagination"
          row-key="id"
          @page-change="handlePageChange"
        >
          <template #status="{ row }">
            <t-tag
              :theme="row.status === 1 ? 'success' : 'danger'"
              variant="light"
              size="small"
            >
              {{ row.status === 1 ? '启用' : '禁用' }}
            </t-tag>
          </template>
          <template #is_active="{ row }">
            <t-tag theme="default" variant="light" size="small">{{ row.is_expired ? '已过期' : (row.status === 1 ? '正常' : '禁用') }}</t-tag>
          </template>
          <template #user_count="{ row }">
            {{ row.user_count }}
          </template>
          <template #expire_time="{ row }">
            {{ formatDateTime(row.expire_time) || '永不到期' }}
          </template>
          <template #actions="{ row }">
            <t-button size="small" variant="text" @click="handleDetail(row)">详情</t-button>
            <t-button size="small" variant="text" @click="handleUsers(row)">用户</t-button>
            <t-button v-if="canEdit" size="small" variant="text" @click="handleEdit(row)">编辑</t-button>
            <t-button
              v-if="canDelete"
              size="small"
              variant="text"
              theme="danger"
              @click="handleDelete(row)"
            >
              删除
            </t-button>
          </template>
        </t-table>
    </div>

    <!-- 新增/编辑弹窗 -->
    <t-dialog
      v-model:visible="dialogVisible"
      :header="isEdit ? '编辑组织' : '创建组织'"
      width="560px"
      :footer="false"
    >
      <t-form
        ref="formRef"
        :data="formData"
        :rules="rules"
        label-align="right"
        label-width="90px"
        colon
      >
        <t-form-item label="组织名称" name="name">
          <t-input v-model="formData.name" placeholder="如：深圳市xxx公司" />
        </t-form-item>
        <t-form-item label="组织编码" name="code">
          <t-input
            v-model="formData.code"
            :placeholder="isEdit ? '请输入唯一的组织编码' : '唯一标识，不填则自动生成'"
          />
        </t-form-item>
        <t-form-item label="联系人" name="contact">
          <t-input v-model="formData.contact" placeholder="负责人姓名" />
        </t-form-item>
        <t-form-item label="联系电话" name="mobile">
          <t-input v-model="formData.mobile" placeholder="手机号" />
        </t-form-item>
        <t-form-item label="邮箱" name="email">
          <t-input v-model="formData.email" placeholder="邮箱" />
        </t-form-item>
        <t-form-item label="到期时间" name="expire_time">
          <t-date-picker
            v-model="formData.expire_time"
            placeholder="留空表示永不到期"
            clearable
            style="width: 100%"
          />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-radio-group v-model="formData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="formData.description" placeholder="组织描述" />
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="dialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleSubmit" :loading="submitLoading">确定</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 组织详情弹窗 -->
    <t-dialog
      v-model:visible="detailVisible"
      header="组织详情"
      width="600px"
      :footer="false"
    >
      <div class="detail-section" v-if="currentRow">
        <t-row :gutter="16">
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">组织名称：</span>
              <span class="value">{{ currentRow.name }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">组织编码：</span>
              <span class="value">{{ currentRow.code || '自动生成' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">联系人：</span>
              <span class="value">{{ currentRow.contact || '—' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">联系电话：</span>
              <span class="value">{{ currentRow.mobile || '—' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">邮箱：</span>
              <span class="value">{{ currentRow.email || '—' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">访问域名：</span>
              <span class="value">{{ currentRow.domain || '—' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">状态：</span>
              <t-tag :theme="currentRow.status === 1 ? 'success' : 'danger'" size="small">
                {{ currentRow.status === 1 ? '启用' : '禁用' }}
              </t-tag>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">到期时间：</span>
              <span class="value">{{ formatDateTime(currentRow.expire_time) || '永不到期' }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">最大用户数：</span>
              <span class="value">{{ currentRow.max_users === 0 ? '无限制' : currentRow.max_users }}</span>
            </div>
          </t-col>
          <t-col :span="12">
            <div class="detail-item">
              <span class="label">创建时间：</span>
              <span class="value">{{ formatDateTime(currentRow.created_at) }}</span>
            </div>
          </t-col>
        </t-row>

        <!-- 统计信息 -->
        <t-divider>统计数据</t-divider>
        <t-row :gutter="16" v-if="statsData">
          <t-col :span="8">
            <div class="stat-card">
              <div class="stat-value">{{ statsData.user_count }}</div>
              <div class="stat-label">用户数</div>
            </div>
          </t-col>
          <t-col :span="8">
            <div class="stat-card">
              <div class="stat-value">{{ statsData.active_user_count }}</div>
              <div class="stat-label">启用用户</div>
            </div>
          </t-col>
          <t-col :span="8">
            <div class="stat-card">
              <div class="stat-value">{{ statsData.asset_count || 0 }}</div>
              <div class="stat-label">资产数</div>
            </div>
          </t-col>
          <t-col :span="8">
            <div class="stat-card">
              <div class="stat-value">{{ statsData.account_count || 0 }}</div>
              <div class="stat-label">账户数</div>
            </div>
          </t-col>
        </t-row>
        <div v-else class="stats-loading">
          <t-loading-indicator />
          <span style="margin-left: 8px">加载中...</span>
        </div>

        <!-- 描述 -->
        <template v-if="currentRow.description">
          <t-divider>描述</t-divider>
          <div class="description">{{ currentRow.description }}</div>
        </template>
      </div>
    </t-dialog>

    <!-- 账户管理弹窗 -->
    <t-dialog
      v-model:visible="usersVisible"
      :header="`${currentRow?.name || ''} - 账户管理`"
      width="800px"
      :footer="false"
    >
      <div class="users-section">
        <div class="users-header">
          <t-button size="small" theme="primary" @click="handleAddUser">
            <template #icon><AddIcon /></template>
            添加账户
          </t-button>
        </div>

        <!-- 用户搜索 -->
        <div class="users-search">
          <t-input
            v-model="userSearch"
            placeholder="搜索帐号/姓名/手机"
            clearable
            style="width: 200px"
            @enter="fetchUsers"
          />
          <t-button size="small" @click="fetchUsers">搜索</t-button>
        </div>

        <!-- 用户表格 -->
        <t-table
          :data="userTableData"
          :columns="userColumns"
          :loading="userLoading"
          :pagination="userPagination"
          row-key="id"
          stripe
          size="small"
          @page-change="handleUserPageChange"
        >
          <template #status="{ row }">
            <t-tag
              :theme="row.status === 1 ? 'success' : 'danger'"
              variant="light"
              size="small"
            >
              {{ row.status === 1 ? '启用' : '禁用' }}
            </t-tag>
          </template>
          <template #is_superuser="{ row }">
            <t-tag v-if="row.is_superuser" theme="default" size="small">超级管理员</t-tag>
            <span v-else>-</span>
          </template>
          <template #roles="{ row }">
            <t-tag
              v-for="r in row.roles"
              :key="r"
              variant="light"
              theme="primary"
              size="small"
              style="margin-right: 4px"
            >
              {{ r }}
            </t-tag>
          </template>
        </t-table>
      </div>
    </t-dialog>

    <!-- 添加账户弹窗 -->
    <t-dialog
      v-model:visible="addUserVisible"
      header="添加账户"
      width="500px"
      :footer="false"
    >
      <t-form
        ref="userFormRef"
        :data="userFormData"
        :rules="userRules"
        label-align="right"
        label-width="80px"
        colon
      >
        <t-form-item label="账户名" name="account_name">
          <t-input v-model="userFormData.account_name" placeholder="登录账户名" />
        </t-form-item>
        <t-form-item label="姓名" name="real_name">
          <t-input v-model="userFormData.real_name" placeholder="真实姓名" />
        </t-form-item>
        <t-form-item label="手机号" name="mobile">
          <t-input v-model="userFormData.mobile" placeholder="手机号" />
        </t-form-item>
        <t-form-item label="邮箱" name="email">
          <t-input v-model="userFormData.email" placeholder="邮箱" />
        </t-form-item>
        <t-form-item label="初始密码" name="password">
          <t-input v-model="userFormData.password" type="password" placeholder="初始密码，不填自动生成" />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-radio-group v-model="userFormData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="addUserVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleSubmitUser" :loading="addUserLoading">确定</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 导入弹窗 -->
    <t-dialog
      v-model:visible="showImportDialog"
      header="导入组织"
      width="500px"
      :footer="false"
    >
      <div class="import-section">
        <div class="import-tips">
          <p>支持导入 Excel 文件（.xlsx 格式）</p>
          <t-link theme="primary" href="#" @click.prevent="downloadTemplate">下载导入模板</t-link>
        </div>
        <div class="import-upload">
          <t-upload
            :files="importFile ? [importFile] : []"
            accept=".xlsx"
            :abridge-name="[6, 6]"
            @change="handleImportFileChange"
          />
        </div>
        <div class="import-actions">
          <t-button variant="outline" @click="showImportDialog = false">取消</t-button>
          <t-button theme="primary" :loading="importLoading" @click="handleImport" :disabled="!importFile">
            开始导入
          </t-button>
        </div>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { AddIcon, SearchIcon, UploadIcon, DownloadIcon } from 'tdesign-icons-vue-next'
import { tenantApi } from '@/api/tenant'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const usersVisible = ref(false)
const addUserVisible = ref(false)
const addUserLoading = ref(false)

// 导入相关
const showImportDialog = ref(false)
const importFile = ref(null)
const importLoading = ref(false)

const isEdit = ref(false)
const formRef = ref(null)
const userFormRef = ref(null)
const currentRow = ref(null)
const tableData = ref([])
const statsData = ref(null)
const dateRange = ref([])

const userTableData = ref([])
const userLoading = ref(false)
const userSearch = ref('')
const userPagination = reactive({
  current: 1,
  pageSize: 10,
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

const userPerms = computed(() => currentUser.value.permissions || [])

const canCreate = computed(() => userPerms.value.includes('tenant:create') || currentUser.value.is_superuser)
const canEdit = computed(() => userPerms.value.includes('tenant:edit') || currentUser.value.is_superuser)
const canDelete = computed(() => userPerms.value.includes('tenant:delete') || currentUser.value.is_superuser)
const canImport = computed(() => userPerms.value.includes('tenant:import') || currentUser.value.is_superuser)
const canExport = computed(() => userPerms.value.includes('tenant:export') || currentUser.value.is_superuser)

const searchForm = reactive({
  search: '',
  status: null,
  created_at_min: null,
  created_at_max: null
})

const formData = reactive({
  name: '',
  code: '',
  contact: '',
  mobile: '',
  email: '',
  expire_time: null,
  status: 1,
  description: ''
})

const userFormData = reactive({
  account_name: '',
  real_name: '',
  password: '',
  mobile: '',
  email: '',
  status: 1
})

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0
})

const statusOptions = [
  { value: 1, label: '启用' },
  { value: 0, label: '禁用' }
]

const columns = [
  { colKey: 'id', title: 'ID', width: 60 },
  { colKey: 'name', title: '组织名称', width: 180 },
  { colKey: 'code', title: '编码', width: 120 },
  { colKey: 'contact', title: '联系人', width: 100 },
  { colKey: 'mobile', title: '联系电话', width: 130 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'is_active', title: '有效性', width: 90 },
  { colKey: 'user_count', title: '用户数', width: 80 },
  { colKey: 'max_users', title: '用户上限', width: 90 },
  { colKey: 'expire_time', title: '到期时间', width: 140 },
  { colKey: 'actions', title: '操作', width: 180, fixed: 'right', cell: 'actions' }
]

const userColumns = [
  { colKey: 'id', title: 'ID', width: 60 },
  { colKey: 'account_name', title: '账户名', width: 120 },
  { colKey: 'real_name', title: '姓名', width: 100 },
  { colKey: 'mobile', title: '手机', width: 120 },
  { colKey: 'email', title: '邮箱', width: 150 },
  { colKey: 'status', title: '状态', width: 70 },
  { colKey: 'is_superuser', title: '类型', width: 100 },
  { colKey: 'roles', title: '角色', width: 150 },
  { colKey: 'created_at', title: '创建时间', width: 160 }
]

const rules = {
  name: [{ required: true, message: '请输入组织名称', trigger: 'blur' }],
  contact: [{ required: true, message: '请输入联系人', trigger: 'blur' }],
  mobile: [{ required: true, message: '请输入联系电话', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }]
}

const userRules = {
  account_name: [{ required: true, message: '请输入账户名', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入初始密码', trigger: 'blur' }],
  mobile: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }]
}

// 格式化日期为 API 所需格式
const formatDate = (date) => {
  if (!date) return null
  if (typeof date === 'string') return date
  return date.format('YYYY-MM-DDTHH:mm:ss')
}

const handleDateChange = (dates) => {
  if (dates && dates.length === 2) {
    searchForm.created_at_min = formatDate(dates[0])
    searchForm.created_at_max = formatDate(dates[1])
  } else {
    searchForm.created_at_min = null
    searchForm.created_at_max = null
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }
    if (searchForm.search) params.search = searchForm.search
    if (searchForm.status !== null) params.status = searchForm.status
    if (searchForm.created_at_min) params.created_at_min = searchForm.created_at_min
    if (searchForm.created_at_max) params.created_at_max = searchForm.created_at_max

    const res = await tenantApi.list(params)
    // DRF 返回 { count, results }，需要兼容
    tableData.value = res.results || res.data || []
    pagination.total = res.count || 0
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchStats = async (id) => {
  try {
    const res = await tenantApi.stats(id)
    statsData.value = res.data
  } catch (error) {
    console.error('获取统计失败:', error)
    statsData.value = null
  }
}

const fetchUsers = async () => {
  if (!currentRow.value) return
  userLoading.value = true
  try {
    const params = {
      page: userPagination.current,
      page_size: userPagination.pageSize
    }
    if (userSearch.value) params.search = userSearch.value

    const res = await tenantApi.listUsers(currentRow.value.id, params)
    userTableData.value = res.data || []
    userPagination.total = res.count || 0
  } catch (error) {
    console.error('获取用户失败:', error)
  } finally {
    userLoading.value = false
  }
}

const handleSearch = () => {
  pagination.current = 1
  fetchData()
}

const handleReset = () => {
  searchForm.search = ''
  searchForm.status = null
  searchForm.created_at_min = null
  searchForm.created_at_max = null
  dateRange.value = []
  handleSearch()
}

const handlePageChange = (pageInfo) => {
  pagination.current = pageInfo.current
  pagination.pageSize = pageInfo.pageSize
  fetchData()
}

const handleUserPageChange = (pageInfo) => {
  userPagination.current = pageInfo.current
  userPagination.pageSize = pageInfo.pageSize
  fetchUsers()
}

const handleAdd = () => {
  isEdit.value = false
  Object.assign(formData, {
    name: '',
    code: '',
    contact: '',
    mobile: '',
    email: '',
    expire_time: null,
    status: 1,
    description: ''
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    name: row.name,
    code: row.code,
    contact: row.contact || '',
    mobile: row.mobile || '',
    email: row.email || '',
    expire_time: row.expire_time,
    status: row.status,
    description: row.description || ''
  })
  currentRow.value = row
  dialogVisible.value = true
}

const handleDetail = async (row) => {
  currentRow.value = row
  statsData.value = null
  detailVisible.value = true
  // 异步加载统计数据
  fetchStats(row.id)
}

const handleUsers = (row) => {
  currentRow.value = row
  userPagination.current = 1
  userSearch.value = ''
  usersVisible.value = true
  fetchUsers()
}

const handleAddUser = () => {
  Object.assign(userFormData, {
    account_name: '',
    real_name: '',
    password: '',
    mobile: '',
    email: '',
    status: 1
  })
  addUserVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return

  submitLoading.value = true
  try {
    const data = { ...formData }
    if (isEdit.value) {
      await tenantApi.update(currentRow.value.id, data)
      MessagePlugin.success('编辑成功')
    } else {
      await tenantApi.create(data)
      MessagePlugin.success('新增成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    submitLoading.value = false
  }
}

const handleSubmitUser = async () => {
  const valid = await userFormRef.value.validate()
  if (!valid) return

  addUserLoading.value = true
  try {
    await tenantApi.addUser(currentRow.value.id, userFormData)
    MessagePlugin.success('添加成功')
    addUserVisible.value = false
    fetchUsers()
  } catch (error) {
    console.error('添加失败:', error)
  } finally {
    addUserLoading.value = false
  }
}

const handleDelete = (row) => {
  if (row.user_count > 0) {
    MessagePlugin.warning(`组织「${row.name}」下还有 ${row.user_count} 个用户，请先转移或删除用户`)
    return
  }

  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `删除组织「${row.name}」后无法恢复，确定继续吗？`,
    theme: 'danger',
    onConfirm: async () => {
      try {
        await tenantApi.delete(row.id)
        MessagePlugin.success('删除成功')
        fetchData()
      } catch (error) {
        console.error('删除失败:', error)
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 导出组织
const handleExport = async () => {
  try {
    const res = await tenantApi.export()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '组织导出.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
    MessagePlugin.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    MessagePlugin.error('导出失败')
  }
}

// 下载导入模板
const downloadTemplate = async () => {
  try {
    const res = await tenantApi.downloadTemplate()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '组织导入模板.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (error) {
    console.error('下载模板失败:', error)
    MessagePlugin.error('下载模板失败')
  }
}

// 导入文件选择
const handleImportFileChange = (files) => {
  importFile.value = files[0] || null
}

// 导入组织
const handleImport = async () => {
  if (!importFile.value) {
    MessagePlugin.warning('请选择导入文件')
    return
  }
  importLoading.value = true
  try {
    const formData = new FormData()
    formData.append('file', importFile.value.rawFile)
    await tenantApi.importExcel(formData)
    MessagePlugin.success('导入成功')
    showImportDialog.value = false
    importFile.value = null
    fetchData()
  } catch (error) {
    console.error('导入失败:', error)
    MessagePlugin.error(error?.message || '导入失败')
  } finally {
    importLoading.value = false
  }
}

function formatDateTime(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.page-container {
  padding: 24px;
  min-height: 100%;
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
.detail-section {
  .detail-item {
    margin-bottom: 16px;
    .label {
      color: var(--text-secondary);
      font-size: 13px;
    }
    .value {
      color: var(--text-primary);
    }
  }

  .stat-card {
    text-align: center;
    padding: 16px;
    background: var(--bg-color-container);
    border-radius: var(--border-radius);
    .stat-value {
      font-size: 24px;
      font-weight: 600;
      color: var(--brand-color);
    }
    .stat-label {
      font-size: 12px;
      color: var(--text-secondary);
      margin-top: 4px;
    }
  }

  .stats-loading {
    text-align: center;
    padding: 24px;
    color: var(--text-secondary);
  }

  .description {
    color: var(--text-primary);
    line-height: 1.6;
  }
}

.users-section {
  .users-header {
    margin-bottom: 16px;
  }

  .users-search {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
  }
}

.import-section {
  .import-tips {
    margin-bottom: 16px;
    p {
      margin-bottom: 8px;
      color: #64748b;
    }
  }
  .import-upload {
    margin-bottom: 16px;
  }
  .import-actions {
    display: flex;
    gap: 8px;
  }
}
</style>
