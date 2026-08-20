<template>
  <div class="account-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>系统账户管理</h2>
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
          新增账户
        </t-button>
      </t-space>
    </div>

    <!-- 筛选区域 -->
    <div class="filter-section">
      <t-space>
        <t-input
          v-model="searchForm.search"
          placeholder="账户名/姓名/手机"
          clearable
          style="width: 200px"
          @enter="handleSearch"
        />
        <t-select
          v-model="searchForm.status"
          placeholder="全部"
          clearable
          style="width: 120px"
          :options="statusOptions"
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
          :pagination="pagination"
          row-key="id"
          @page-change="handlePageChange"
        >
          <template #row-index="{ rowIndex }">
            {{ (pagination.current - 1) * pagination.pageSize + rowIndex + 1 }}
          </template>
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
          <template #tenant_name="{ row }">
            <span v-if="row.tenant_name">{{ row.tenant_name }}</span>
            <t-tag v-else theme="default" variant="light" size="small">无</t-tag>
          </template>
          <template #email="{ row }">
            <t-tooltip v-if="row.email" :content="row.email" placement="top">
              <span class="cell-text-ellipsis" style="max-width: 170px;">{{ row.email }}</span>
            </t-tooltip>
            <span v-else style="color: #64748b">-</span>
          </template>
          <template #roles="{ row }">
            <t-tooltip
              v-if="row.roles && row.roles.length > 0"
              :content="row.roles.join('、')"
              placement="top"
            >
              <div class="cell-text-ellipsis" style="max-width: 230px;">
                <t-tag
                  v-for="r in row.roles.slice(0, 3)"
                  :key="r"
                  variant="light"
                  theme="primary"
                  size="small"
                  style="margin-right: 4px; margin-bottom: 2px;"
                >
                  {{ r }}
                </t-tag>
                <t-tag v-if="row.roles.length > 3" variant="light" theme="default" size="small">
                  +{{ row.roles.length - 3 }}
                </t-tag>
              </div>
            </t-tooltip>
            <span v-else style="color: #64748b">-</span>
          </template>
          <template #actions="{ row }">
            <div @click.stop>
              <t-dropdown trigger="click">
                <t-button size="small" variant="text" theme="primary">
                  <template #icon><MoreIcon /></template>
                </t-button>
                <template #dropdown>
                  <t-dropdown-menu>
                    <t-dropdown-item v-if="canEdit && row.id !== currentLoginId" value="edit" @click="handleEdit(row)">
                      <EditIcon /> 编辑
                    </t-dropdown-item>
                    <t-dropdown-item v-if="canEdit && row.id !== currentLoginId" value="role" @click="handleAssignRole(row)">
                      <UserIcon /> 分配角色
                    </t-dropdown-item>
                    <t-dropdown-item v-if="canEdit && row.id !== currentLoginId" value="reset" @click="handleResetPwd(row)">
                      <LockOnIcon /> 重置密码
                    </t-dropdown-item>
                    <t-dropdown-item
                      v-if="!row.is_superuser && row.id !== currentLoginId && ((row.status === 1 && canDelete) || (row.status === 0 && canEnable))"
                      :value="row.status === 1 ? 'disable' : 'enable'"
                      @click="handleToggleStatus(row)"
                    >
                      <RemoveIcon /> {{ row.status === 1 ? '禁用' : '启用' }}
                    </t-dropdown-item>
                  </t-dropdown-menu>
                </template>
              </t-dropdown>
            </div>
          </template>
        </t-table>
    </div>

    <!-- 新增/编辑弹窗 -->
    <t-dialog
      v-model:visible="dialogVisible"
      :header="isEdit ? '编辑账户' : '新增账户'"
      width="500px"
      :footer="false"
    >
      <t-form
        ref="formRef"
        :data="formData"
        :rules="rules"
        label-align="right"
        label-width="80px"
        colon
      >
        <t-form-item label="账户名" name="account_name">
          <t-input v-model="formData.account_name" placeholder="登录账户名" :disabled="isEdit" />
        </t-form-item>
        <t-form-item label="真实姓名" name="real_name">
          <t-input v-model="formData.real_name" placeholder="真实姓名" />
        </t-form-item>
        <t-form-item label="手机号" name="mobile">
          <t-input v-model="formData.mobile" placeholder="手机号" />
        </t-form-item>
        <t-form-item label="企微" name="wx_work_id">
          <t-input v-model="formData.wx_work_id" placeholder="企微ID" />
        </t-form-item>
        <t-form-item label="邮箱" name="email">
          <t-input v-model="formData.email" placeholder="邮箱" />
        </t-form-item>
        <t-form-item v-if="!isEdit" label="密码" name="password">
          <t-input v-model="formData.password" type="password" placeholder="初始密码" />
        </t-form-item>
        <t-form-item v-if="isSuperUser" label="所属组织" name="tenant_id">
          <t-select
            v-model="formData.tenant_id"
            placeholder="请选择组织"
            clearable
            style="width: 100%"
          >
            <t-option v-for="t in tenantOptions" :key="t.id" :value="t.id" :label="t.name" />
          </t-select>
        </t-form-item>
        <t-form-item label="分配角色" name="role_ids">
          <t-checkbox-group v-model="formData.role_ids">
            <t-checkbox v-for="r in roleOptions" :key="r.id" :value="r.id">{{ r.name }}</t-checkbox>
          </t-checkbox-group>
          <div v-if="roleOptions.length === 0" style="color: #64748b; font-size: 12px">暂无可用角色</div>
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-radio-group v-model="formData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="dialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleSubmit" :loading="submitLoading">保存</t-button>
            <t-popconfirm
              v-if="isEdit && canPermanentDelete"
              content="确定要物理删除该账户吗？该操作不可恢复，历史数据中如涉及该账户，相关记录的关联字段会被置空。"
              @confirm="handlePermanentDelete(currentRow)"
            >
              <t-button variant="text" class="delete-btn" :loading="permanentDeleteLoading">
                删除
              </t-button>
            </t-popconfirm>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 分配角色弹窗 -->
    <t-dialog
      v-model:visible="roleDialogVisible"
      header="分配角色"
      width="500px"
      :footer="false"
    >
      <t-form label-align="right" label-width="80px" colon>
        <t-form-item label="账户名">
          <span>{{ currentRow?.account_name }}</span>
        </t-form-item>
        <t-form-item label="选择角色">
          <t-checkbox-group v-model="selectedRoles">
            <t-checkbox v-for="r in roleOptions" :key="r.id" :value="r.id">{{ r.name }}</t-checkbox>
          </t-checkbox-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="roleDialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleSaveRoles" :loading="roleLoading">保存</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 导入弹窗 -->
    <t-dialog
      v-model:visible="showImportDialog"
      header="导入账户"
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
            v-model:files="importFile"
            accept=".xlsx"
            :abridge-name="[6, 6]"
            @change="handleImportFileChange"
          />
        </div>
        <div class="import-actions">
          <t-button variant="outline" @click="showImportDialog = false">取消</t-button>
          <t-button theme="primary" :loading="importLoading" @click="handleImport" :disabled="!importFile || importFile.length === 0">
            开始导入
          </t-button>
        </div>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { AddIcon, SearchIcon, UploadIcon, DownloadIcon, MoreIcon, EditIcon, UserIcon, LockOnIcon, RemoveIcon } from 'tdesign-icons-vue-next'
import { accountApi, systemRoleApi } from '@/api/system'
import { tenantApi } from '@/api/tenant'

const loading = ref(false)
const submitLoading = ref(false)
const roleLoading = ref(false)
const dialogVisible = ref(false)
const roleDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const currentRow = ref(null)
const tableData = ref([])
const roleOptions = ref([])
const selectedRoles = ref([])
const tenantOptions = ref([])
const isSuperUser = ref(false)  // 是否超级管理员
const permanentDeleteLoading = ref(false)  // 物理删除 loading

// 导入相关
const showImportDialog = ref(false)
const importFile = ref([])
const importLoading = ref(false)

const searchForm = reactive({
  search: '',
  status: null
})

const formData = reactive({
  account_name: '',
  real_name: '',
  mobile: '',
  wx_work_id: '',
  email: '',
  password: '',
  tenant_id: null,
  role_ids: [],
  status: 1
})

const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showJumper: true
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

const canCreate = computed(() => userPerms.value?.includes('account:create') || currentUser.value?.is_superuser)
const canEdit = computed(() => userPerms.value?.includes('account:edit') || currentUser.value?.is_superuser)
const canDelete = computed(() => userPerms.value?.includes('account:delete') || currentUser.value?.is_superuser)
const canImport = computed(() => userPerms.value?.includes('account:import') || currentUser.value?.is_superuser)
const canExport = computed(() => userPerms.value?.includes('account:export') || currentUser.value?.is_superuser)
// 启用/禁用使用专用权限（与编辑权限分离）
const canEnable = computed(() => userPerms.value?.includes('account:enable') || currentUser.value?.is_superuser)

// 仅超管 + 目标非自己 + 目标非超管 允许物理删除
const canPermanentDelete = computed(() => {
  const row = currentRow.value
  if (!row) return false
  if (!currentUser.value?.is_superuser) return false
  if (currentUser.value?.id === row.id) return false
  if (row.is_superuser) return false
  return true
})

const currentLoginId = computed(() => currentUser.value?.id)
const currentRowId = computed(() => currentRow.value?.id)

const statusOptions = [
  { value: 1, label: '启用' },
  { value: 0, label: '禁用' }
]

const columns = [
  { colKey: 'row-index', title: '序号', width: 60, align: 'center', cell: 'row-index' },
  { colKey: 'account_name', title: '账户名', width: 120 },
  { colKey: 'real_name', title: '真实姓名', width: 120 },
  { colKey: 'wx_work_id', title: '企微', width: 150 },
  { colKey: 'email', title: '邮箱', width: 180 },
  { colKey: 'mobile', title: '手机号', width: 130 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'tenant_name', title: '所属组织', width: 140 },
  { colKey: 'is_superuser', title: '类型', width: 100 },
  { colKey: 'roles', title: '角色', width: 250 },
  { colKey: 'actions', title: '操作', width: 80, fixed: 'right', cell: 'actions' }
]

const rules = {
  account_name: [{ required: true, message: '请输入账户名', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  mobile: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  wx_work_id: [{ required: true, message: '请输入企微ID', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    {
      pattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
      message: '邮箱格式不正确',
      trigger: 'blur'
    }
  ],
  role_ids: [{ required: true, message: '请至少分配一个角色', trigger: 'change' }]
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

    const res = await accountApi.list(params)
    tableData.value = res.data || []
    pagination.total = res.count || 0
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchRoles = async () => {
  try {
    const res = await systemRoleApi.list({ page_size: 100 })
    roleOptions.value = res.data || []
  } catch (error) {
    console.error('获取角色失败:', error)
  }
}

const fetchTenants = async () => {
  try {
    const res = await tenantApi.simpleList()
    tenantOptions.value = res.data || []
  } catch (error) {
    console.error('获取组织失败:', error)
  }
}

/** 与登录页一致：用户信息在 localStorage `account`，组织为 tenant.id */
const getStoredUser = () => {
  const raw = localStorage.getItem('account')
  if (!raw) return null
  try {
    return JSON.parse(raw)
  } catch (e) {
    console.error('解析用户信息失败:', e)
    return null
  }
}

const currentUserTenantId = (user) => {
  if (!user) return null
  if (user.tenant_id != null) return user.tenant_id
  if (user.tenant && user.tenant.id != null) return user.tenant.id
  const raw = localStorage.getItem('tenant_id')
  if (raw != null && raw !== '') {
    const n = parseInt(raw, 10)
    if (!Number.isNaN(n)) return n
  }
  return null
}

// 获取当前用户信息，判断是否是超级管理员
const fetchCurrentUser = () => {
  const user = getStoredUser()
  if (!user) return
  isSuperUser.value = user.is_superuser === true || user.is_superuser === 1
  const tid = currentUserTenantId(user)
  if (!isSuperUser.value && tid != null) {
    formData.tenant_id = tid
  }
}

const handleSearch = () => {
  pagination.current = 1
  fetchData()
}

const handleReset = () => {
  searchForm.search = ''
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
  formData.account_name = ''
  formData.real_name = ''
  formData.mobile = ''
  formData.wx_work_id = ''
  formData.email = ''
  formData.password = '123456'
  formData.status = 1
  formData.role_ids = []
  // 非超级管理员自动设置当前组织
  if (!isSuperUser.value) {
    const user = getStoredUser()
    const tid = currentUserTenantId(user)
    if (tid != null) {
      formData.tenant_id = tid
    }
  } else if (isSuperUser.value) {
    formData.tenant_id = null
  }
  dialogVisible.value = true
}

const handleEdit = async (row) => {
  isEdit.value = true
  formData.account_name = row.account_name
  formData.real_name = row.real_name
  formData.mobile = row.mobile || ''
  formData.wx_work_id = row.wx_work_id || ''
  formData.email = row.email || ''
  formData.password = ''
  formData.status = row.status
  formData.tenant_id = row.tenant_id || null

  // 获取用户详情，加载角色ID列表
  try {
    const res = await accountApi.detail(row.id)
    formData.role_ids = res.data?.role_ids || []
  } catch {
    formData.role_ids = []
  }

  currentRow.value = row
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return

  if (!formData.role_ids || formData.role_ids.length === 0) {
    MessagePlugin.error('请至少分配一个角色')
    return
  }

  submitLoading.value = true
  try {
    const data = { ...formData }
    if (isEdit.value) {
      await accountApi.update(currentRow.value.id, data)
      MessagePlugin.success('编辑成功')
    } else {
      await accountApi.create(data)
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

const handleAssignRole = async (row) => {
  currentRow.value = row
  // 获取用户详情（含角色）
  try {
    const res = await accountApi.detail(row.id)
    selectedRoles.value = res.data?.role_ids || []
  } catch {
    selectedRoles.value = []
  }
  roleDialogVisible.value = true
}

const handleSaveRoles = async () => {
  roleLoading.value = true
  try {
    await accountApi.assignRoles(currentRow.value.id, {
      role_ids: selectedRoles.value
    })
    MessagePlugin.success('角色分配成功')
    roleDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('分配失败:', error)
  } finally {
    roleLoading.value = false
  }
}

const handleResetPwd = (row) => {
  const dialog = DialogPlugin.confirm({
    header: '确认重置密码',
    body: `确定要重置「${row.account_name}」的密码为 123456 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await accountApi.resetPassword(row.id, '123456')
        MessagePlugin.success(`密码已重置为 123456`)
      } catch (error) {
        console.error('重置失败:', error)
      } finally {
        dialog.destroy()
      }
    }
  })
}

const handleToggleStatus = (row) => {
  const isDisable = row.status === 1
  const dialog = DialogPlugin.confirm({
    header: isDisable ? '确认禁用账户' : '确认启用账户',
    body: isDisable
      ? `确定要禁用账户「${row.account_name}」吗？禁用后该账户将无法登录，历史数据保留。`
      : `确定要启用账户「${row.account_name}」吗？`,
    theme: isDisable ? 'warning' : 'success',
    onConfirm: async () => {
      try {
        if (isDisable) {
          await accountApi.disable(row.id)
          MessagePlugin.success('禁用成功')
        } else {
          await accountApi.enable(row.id)
          MessagePlugin.success('启用成功')
        }
        fetchData()
      } catch (error) {
        console.error('操作失败:', error)
        const msg = error?.response?.data?.message || '操作失败'
        MessagePlugin.error(msg)
      } finally {
        dialog.destroy()
      }
    }
  })
}

const handlePermanentDelete = async (row) => {
  permanentDeleteLoading.value = true
  try {
    const res = await accountApi.permanentDelete(row.id)
    MessagePlugin.success(res?.message || '账户已物理删除')
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('物理删除失败:', error)
    const msg = error?.response?.data?.message || '物理删除失败'
    MessagePlugin.error(msg)
  } finally {
    permanentDeleteLoading.value = false
  }
}

// 导出用户
const handleExport = async () => {
  try {
    const params = {}
    if (searchForm.search) params.search = searchForm.search
    if (searchForm.status !== null) params.status = searchForm.status

    const res = await accountApi.export(params)
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '账户导出.xlsx'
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
    const res = await accountApi.downloadTemplate()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '账户导入模板.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (error) {
    console.error('下载模板失败:', error)
    MessagePlugin.error('下载模板失败')
  }
}

// 导入文件选择
const handleImportFileChange = (files) => {
  importFile.value = files && files.length > 0 ? files : []
}

// 导入账户
const handleImport = async () => {
  if (!importFile.value || importFile.value.length === 0) {
    MessagePlugin.warning('请选择导入文件')
    return
  }
  importLoading.value = true
  try {
    const formData = new FormData()
    formData.append('file', importFile.value[0].raw)
    await accountApi.importExcel(formData)
    MessagePlugin.success('导入成功')
    showImportDialog.value = false
    importFile.value = []
    fetchData()
  } catch (error) {
    console.error('导入失败:', error)
    MessagePlugin.error(error?.message || '导入失败')
  } finally {
    importLoading.value = false
  }
}

onMounted(() => {
  // 支持从外部链接带入搜索条件（例：人员管理页跳转过来定位某个账户）
  const route = useRoute()
  if (route.query.search) {
    searchForm.search = String(route.query.search)
  }
  fetchData()
  fetchRoles()
  fetchTenants()
  fetchCurrentUser()
})
</script>

<style scoped lang="scss">
.account-page {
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
// 单元格文本省略（单行）
.cell-text-ellipsis {
  display: inline-block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  vertical-align: middle;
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
.delete-btn {
  color: #e34d59;
}
</style>
