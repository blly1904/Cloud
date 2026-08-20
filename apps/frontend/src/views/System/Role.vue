<template>
  <div class="role-page">
    <t-tabs v-model="activeTab" class="role-tabs">
      <!-- 角色清单 Tab -->
      <t-tab-panel value="role" label="角色清单">
        <div class="filter-section">
          <div class="filter-left">
            <t-space>
              <t-input v-model="roleSearch" placeholder="搜索角色名称或编码" clearable @enter="fetchRoles">
                <template #prefix-icon>
                  <SearchIcon />
                </template>
              </t-input>
              <t-select
                v-model="roleStatus"
                placeholder="按状态筛选"
                clearable
                style="width: 140px"
                :options="[
                  { label: '启用', value: 1 },
                  { label: '禁用', value: 0 },
                ]"
                @change="fetchRoles"
              />
              <t-button variant="outline" @click="handleRoleReset">重置</t-button>
            </t-space>
          </div>
          <div class="filter-right">
            <t-space>
              <t-button v-if="canImport" variant="outline" @click="showImportDialog = true">
                <template #icon><UploadIcon /></template>
                导入
              </t-button>
              <t-button v-if="canExport" variant="outline" @click="handleExport">
                <template #icon><DownloadIcon /></template>
                导出
              </t-button>
              <t-button v-if="canCreate" theme="primary" @click="handleRoleAdd">
                <template #icon><AddIcon /></template>
                新增角色
              </t-button>
            </t-space>
          </div>
        </div>

        <div class="table-card">
          <t-table
            :data="roleTableDataWithSeq"
            :columns="roleColumns"
            :loading="roleLoading"
            :pagination="rolePagination"
            row-key="id"
            @page-change="handleRolePageChange"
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
            <template #actions="{ row }">
              <t-button v-if="canAssign" size="small" variant="text" @click="handleAssignPerm(row)">分配权限</t-button>
              <t-button v-if="canEdit" size="small" variant="text" @click="handleRoleEdit(row)">编辑</t-button>
              <t-button
                v-if="canDelete && row.user_count === 0"
                size="small"
                variant="text"
                theme="danger"
                @click="handleRoleDelete(row)"
              >
                删除
              </t-button>
            </template>
          </t-table>
        </div>
      </t-tab-panel>

      <!-- 权限清单 Tab -->
      <t-tab-panel value="permission" label="权限清单">
        <div class="filter-section">
          <div class="filter-left">
            <t-space>
              <t-input v-model="permSearch" placeholder="搜索权限名称或标识" clearable @enter="fetchPerms">
                <template #prefix-icon>
                  <SearchIcon />
                </template>
              </t-input>
              <t-select
                v-model="permModule"
                placeholder="按模块筛选"
                clearable
                style="width: 160px"
                :options="moduleOptions"
                @change="fetchPerms"
              />
              <t-button variant="outline" @click="handlePermReset">重置</t-button>
            </t-space>
          </div>
          <div class="filter-right">
            <t-space>
              <t-button variant="outline" @click="showPermImportDialog = true">
                <template #icon><UploadIcon /></template>
                导入
              </t-button>
              <t-button variant="outline" @click="handlePermExport">
                <template #icon><DownloadIcon /></template>
                导出
              </t-button>
              <t-button theme="primary" @click="handlePermAdd">
                <template #icon><AddIcon /></template>
                新增权限
              </t-button>
            </t-space>
          </div>
        </div>

        <div class="table-card">
          <t-table
            :data="permTableDataWithSeq"
            :columns="permColumns"
            :loading="permLoading"
            row-key="id"
            :pagination="permPagination"
            @page-change="handlePermPageChange"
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
            <template #actions="{ row }">
              <t-button v-if="canEdit" size="small" variant="text" @click="handlePermEdit(row)">编辑</t-button>
              <t-button
                v-if="canDelete && row.used_by_roles === 0"
                size="small"
                variant="text"
                theme="danger"
                @click="handlePermDelete(row)"
              >
                删除
              </t-button>
            </template>
          </t-table>
        </div>
      </t-tab-panel>
    </t-tabs>

    <!-- 新增/编辑角色弹窗 -->
    <t-dialog
      v-model:visible="roleDialogVisible"
      :header="isRoleEdit ? '编辑角色' : '新增角色'"
      width="500px"
      :footer="false"
    >
      <t-form
        ref="roleFormRef"
        :data="roleFormData"
        :rules="roleRules"
        label-align="right"
        label-width="80px"
        colon
      >
        <t-form-item label="角色名称" name="name" style="margin-top: 12px;">
          <t-input v-model="roleFormData.name" placeholder="如：运维工程师" />
        </t-form-item>
        <t-form-item label="角色代码" name="code">
          <t-input v-model="roleFormData.code" placeholder="如：engineer" :disabled="isRoleEdit" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="roleFormData.description" placeholder="角色描述" />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-radio-group v-model="roleFormData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="roleDialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handleRoleSubmit" :loading="roleSubmitLoading">确定</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 角色导入弹窗 -->
    <t-dialog
      v-model:visible="showImportDialog"
      header="导入角色"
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

    <!-- 权限导入弹窗 -->
    <t-dialog
      v-model:visible="showPermImportDialog"
      header="导入权限"
      width="500px"
      :footer="false"
    >
      <div class="import-section">
        <div class="import-tips">
          <p>支持导入 Excel 文件（.xlsx 格式）</p>
          <t-link theme="primary" href="#" @click.prevent="downloadPermTemplate">下载导入模板</t-link>
        </div>
        <div class="import-upload">
          <t-upload
            :files="permImportFile ? [permImportFile] : []"
            accept=".xlsx"
            :abridge-name="[6, 6]"
            @change="handlePermImportFileChange"
          />
        </div>
        <div class="import-actions">
          <t-button theme="primary" :loading="permImportLoading" @click="handlePermImport" :disabled="!permImportFile">
            开始导入
          </t-button>
          <t-button variant="outline" @click="showPermImportDialog = false">取消</t-button>
        </div>
      </div>
    </t-dialog>

    <!-- 分配权限弹窗 -->
    <t-dialog
      v-model:visible="permDialogVisible"
      header="分配权限"
      width="700px"
      :footer="false"
    >
      <t-alert theme="info" message="勾选该角色拥有的权限，保存后生效" style="margin-bottom: 16px" />

      <div class="perm-tree">
        <t-checkbox v-model="checkAll" @change="handleCheckAll">全选</t-checkbox>
        <t-divider />
        <t-checkbox-group v-model="selectedPerms">
          <div v-for="group in permGroups" :key="group.name" class="perm-group">
            <div class="perm-group-title">{{ group.name }}</div>
            <div class="perm-group-items">
              <t-checkbox
                v-for="item in group.children"
                :key="item.id"
                :value="item.id"
                style="width: 150px"
              >
                {{ item.name }}
              </t-checkbox>
            </div>
          </div>
        </t-checkbox-group>
      </div>

      <div style="text-align: right; margin-top: 20px">
        <t-space>
          <t-button variant="outline" @click="permDialogVisible = false">取消</t-button>
          <t-button theme="primary" @click="handleSavePerms" :loading="permSaveLoading">保存</t-button>
        </t-space>
      </div>
    </t-dialog>

    <!-- 新增/编辑权限弹窗 -->
    <t-dialog
      v-model:visible="permEditDialogVisible"
      :header="isPermEdit ? '编辑权限' : '新增权限'"
      width="500px"
      :footer="false"
    >
      <t-form
        ref="permFormRef"
        :data="permFormData"
        :rules="permRules"
        label-align="right"
        label-width="90px"
        colon
      >
        <t-form-item label="权限名称" name="name" style="margin-top: 12px;">
          <t-input v-model="permFormData.name" placeholder="如：查看资产" />
        </t-form-item>
        <t-form-item label="权限标识" name="codename">
          <t-input v-model="permFormData.codename" placeholder="如：asset:view" />
        </t-form-item>
        <t-form-item label="所属模块" name="module">
          <t-select v-model="permFormData.module" placeholder="选择所属模块" style="width: 100%">
            <t-option v-for="m in moduleOptions" :key="m.value" :value="m.value" :label="m.label" />
            <t-option value="自定义模块" label="自定义模块" />
          </t-select>
        </t-form-item>
        <t-form-item v-if="permFormData.module === '自定义模块'" label="模块名称" name="customModule">
          <t-input v-model="permFormData.customModule" placeholder="输入模块名称" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="permFormData.description" placeholder="权限描述（可选）" />
        </t-form-item>
        <t-form-item label="排序" name="sort_order">
          <t-input-number v-model="permFormData.sort_order" :min="0" :max="9999" />
        </t-form-item>
        <t-form-item label="状态" name="status">
          <t-radio-group v-model="permFormData.status">
            <t-radio :value="1">启用</t-radio>
            <t-radio :value="0">禁用</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item style="text-align: right">
          <t-space>
            <t-button variant="outline" @click="permEditDialogVisible = false">取消</t-button>
            <t-button theme="primary" @click="handlePermSubmit" :loading="permSubmitLoading">确定</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch, inject } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { AddIcon, SearchIcon, UploadIcon, DownloadIcon } from 'tdesign-icons-vue-next'
import { systemRoleApi, systemPermApi } from '@/api/system'

// ============ Tab 控制 ============
const activeTab = ref('role')

// 面包屑联动：把当前 Tab 名称注入到 MainLayout，用于面包屑第三级渲染
const setSubTabName = inject('setSubTabName', () => {})
const TAB_TITLE_MAP = {
  role: '角色清单',
  permission: '权限清单',
}
watch(activeTab, (val) => {
  setSubTabName('system-role', TAB_TITLE_MAP[val] || '')
}, { immediate: true })

// ============ 当前用户权限 ============
const currentUser = computed(() => {
  try {
    return JSON.parse(localStorage.getItem('account') || '{}')
  } catch {
    return {}
  }
})

const userPerms = computed(() => currentUser.value?.permissions || [])

const canCreate = computed(() => userPerms.value?.includes('role:create') || currentUser.value?.is_superuser)
const canEdit = computed(() => userPerms.value?.includes('role:update') || currentUser.value?.is_superuser)
const canDelete = computed(() => userPerms.value?.includes('role:delete') || currentUser.value?.is_superuser)
const canAssign = computed(() => userPerms.value?.includes('role:assign') || currentUser.value?.is_superuser)
const canImport = computed(() => userPerms.value?.includes('role:import') || currentUser.value?.is_superuser)
const canExport = computed(() => userPerms.value?.includes('role:export') || currentUser.value?.is_superuser)

// ============ 角色管理 ============
const roleLoading = ref(false)
const roleSubmitLoading = ref(false)
const roleDialogVisible = ref(false)
const isRoleEdit = ref(false)
const roleFormRef = ref(null)
const currentRole = ref(null)
const roleTableData = ref([])
const rolePagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showJumper: true,
  pageSizeOptions: [10, 20, 50, 100],
  showFirstAndLastPageBtn: true,
})

// 计算序号
const roleTableDataWithSeq = computed(() => {
  const start = (rolePagination.value.current - 1) * rolePagination.value.pageSize
  return roleTableData.value.map((item, index) => ({
    ...item,
    sequence: start + index + 1
  }))
})

// 导入相关
const showImportDialog = ref(false)
const importFile = ref(null)
const importLoading = ref(false)

const roleFormData = reactive({
  name: '',
  code: '',
  description: '',
  status: 1
})

const roleRules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  code: [
    { required: true, message: '请输入角色代码', trigger: 'blur' },
    { pattern: /^[a-z_]+$/, message: '只能输入小写字母和下划线', trigger: 'blur' }
  ]
}

const roleColumns = [
  { colKey: 'sequence', title: '序号', width: 60 },
  { colKey: 'name', title: '角色名称', width: 150 },
  { colKey: 'code', title: '角色代码', width: 150 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'permission_count', title: '权限数', width: 80 },
  { colKey: 'user_count', title: '用户数', width: 80 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'actions', title: '操作', width: 200, cell: 'actions' }
]

// ============ 权限分配 ============
const permDialogVisible = ref(false)
const permSaveLoading = ref(false)
const selectedPerms = ref([])
const allPerms = ref([])

// 权限分组顺序（按侧边栏菜单顺序）
const moduleOrder = [
  '数据概览',
  '工单管理-工单', '工单管理-工单类型', '工单管理-通知',
  '资产管理-资产', '资产管理-资产类型', '资产管理-机房', '资产管理-标签', '资产管理-维保',
  '腾讯业务', '账单管理',
  '员工管理', '系统管理-机房', '排班管理', '系统管理-业务用户', '巡检管理-总览',
  '巡检管理-巡检计划', '巡检管理-巡检任务', '巡检管理-巡检记录',
  '系统管理-账户', '系统管理-角色', '系统管理-组织',
  '系统管理-日志', '系统管理-API Key', '系统管理-配置',
  '定时任务管理', '数据分析-大屏', '数据分析-统计', '数据分析-报表',
]

const permGroups = computed(() => {
  const groups = {}
  for (const p of allPerms.value) {
    const mod = p.module || '其他'
    if (!groups[mod]) {
      groups[mod] = { name: mod, children: [] }
    }
    groups[mod].children.push(p)
  }
  // 按模块顺序排序
  const ordered = []
  for (const mod of moduleOrder) {
    if (groups[mod]) {
      // 组内按权限码字母排序
      groups[mod].children.sort((a, b) => a.codename.localeCompare(b.codename))
      ordered.push(groups[mod])
    }
  }
  // 把不在订单里的也补上
  for (const mod of Object.keys(groups)) {
    if (!moduleOrder.includes(mod)) {
      groups[mod].children.sort((a, b) => a.codename.localeCompare(b.codename))
      ordered.push(groups[mod])
    }
  }
  return ordered
})

const checkAll = computed({
  get: () => selectedPerms.value.length === allPerms.value.length && allPerms.value.length > 0,
  set: (val) => {
    selectedPerms.value = val ? allPerms.value.map(p => p.id) : []
  }
})

// ============ 权限管理 ============
const permLoading = ref(false)
const permSubmitLoading = ref(false)
const permEditDialogVisible = ref(false)
const isPermEdit = ref(false)
const permFormRef = ref(null)
const currentPerm = ref(null)
const permTableData = ref([])
const permSearch = ref('')
const permModule = ref('')
const permPagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showJumper: true,
  pageSizeOptions: [10, 20, 50, 100],
  showFirstAndLastPageBtn: true,
})
// 权限分类下拉选项（按侧边栏菜单顺序排列）
const moduleOptions = ref([
  { value: '__menu_order__', label: '— 以下按侧边栏菜单顺序展示 —', disabled: true },
  { value: '数据概览',           label: '1. 数据概览（顶层）' },
  { value: '工单管理-工单',      label: '2. 工单管理 - 工单（含服务台、列表、看板、SLA）' },
  { value: '工单管理-工单类型',   label: '   └ 工单类型（创建/编辑/删除/导入/导出）' },
  { value: '工单管理-通知',      label: '   └ 通知（工单相关）' },
  { value: '资产管理-资产',      label: '3. 资产管理 - 资产' },
  { value: '资产管理-资产类型',   label: '   └ 资产类型' },
  { value: '资产管理-机房',      label: '   └ 机房' },
  { value: '资产管理-标签',      label: '   └ 标签' },
  { value: '资产管理-维保',      label: '   └ 维保' },
  { value: '腾讯业务',           label: '4. 腾讯业务（专项 9 个模块）' },
  { value: '账单管理',           label: '5. 账单管理（9 张账单）' },
  { value: '员工管理',           label: '6. 员工管理 - 人员管理' },
  { value: '系统管理-机房',      label: '   └ 机房管理（位置）' },
  { value: '排班管理',           label: '   └ 排班管理' },
  { value: '系统管理-业务用户',   label: '   └ 业务用户' },
  { value: '巡检管理-总览',      label: '   └ 巡检管理（总览）' },
  { value: '巡检管理-巡检计划',   label: '7. 巡检管理 - 巡检计划' },
  { value: '巡检管理-巡检任务',   label: '8. 巡检管理 - 巡检任务' },
  { value: '巡检管理-巡检记录',   label: '9. 巡检管理 - 巡检记录' },
  { value: '系统管理-账户',      label: '10. 系统管理 - 账户（系统账户）' },
  { value: '系统管理-角色',      label: '11. 系统管理 - 角色' },
  { value: '系统管理-组织',      label: '12. 系统管理 - 组织管理' },
  { value: '系统管理-日志',      label: '13. 系统管理 - 日志（操作日志）' },
  { value: '系统管理-API Key',   label: '14. 系统管理 - API Key' },
  { value: '系统管理-配置',      label: '15. 系统管理 - 配置（系统设置）' },
  { value: '定时任务管理',        label: '16. 定时任务' },
  { value: '数据分析-大屏',      label: '17. 数据分析 - 大屏' },
  { value: '数据分析-统计',      label: '18. 数据分析 - 统计' },
  { value: '数据分析-报表',      label: '19. 数据分析 - 报表' },
])

// 权限导入相关
const showPermImportDialog = ref(false)
const permImportFile = ref(null)
const permImportLoading = ref(false)

// 计算权限表格序号
const permTableDataWithSeq = computed(() => {
  const start = (permPagination.value.current - 1) * permPagination.value.pageSize
  return permTableData.value.map((item, index) => ({
    ...item,
    sequence: start + index + 1
  }))
})

const permFormData = reactive({
  name: '',
  codename: '',
  module: '系统管理',
  customModule: '',
  description: '',
  sort_order: 0,
  status: 1
})

const permRules = {
  name: [{ required: true, message: '请输入权限名称', trigger: 'blur' }],
  codename: [
    { required: true, message: '请输入权限标识', trigger: 'blur' },
    { pattern: /^[a-z_]+:[a-z_]+$/, message: '格式错误，如 asset:view', trigger: 'blur' }
  ],
  module: [{ required: true, message: '请选择所属模块', trigger: 'change' }]
}

const permColumns = [
  { colKey: 'sequence', title: '序号', width: 60 },
  { colKey: 'name', title: '权限名称', width: 140 },
  { colKey: 'codename', title: '权限标识', width: 180 },
  { colKey: 'module', title: '模块', width: 120 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'sort_order', title: '排序', width: 70 },
  { colKey: 'used_by_roles', title: '被角色使用', width: 100 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'actions', title: '操作', width: 120, cell: 'actions' }
]

// ============ 角色管理方法 ============
const fetchRoles = async () => {
  roleLoading.value = true
  try {
    const res = await systemRoleApi.list({
      page: rolePagination.value.current,
      page_size: rolePagination.value.pageSize
    })
    roleTableData.value = res.data || []
    rolePagination.value.total = res.count || 0
  } catch (error) {
    console.error('获取角色列表失败:', error)
  } finally {
    roleLoading.value = false
  }
}

const handleRolePageChange = (pageInfo) => {
  rolePagination.value.current = pageInfo.current
  rolePagination.value.pageSize = pageInfo.pageSize
  fetchRoles()
}

const handleRoleAdd = () => {
  isRoleEdit.value = false
  Object.assign(roleFormData, { name: '', code: '', description: '', status: 1 })
  roleDialogVisible.value = true
}

const handleRoleEdit = (row) => {
  isRoleEdit.value = true
  Object.assign(roleFormData, {
    name: row.name,
    code: row.code,
    description: row.description,
    status: row.status
  })
  currentRole.value = row
  roleDialogVisible.value = true
}

const handleRoleSubmit = async () => {
  const valid = await roleFormRef.value.validate()
  if (!valid) return

  roleSubmitLoading.value = true
  try {
    if (isRoleEdit.value) {
      await systemRoleApi.update(currentRole.value.id, roleFormData)
      MessagePlugin.success('编辑成功')
    } else {
      await systemRoleApi.create(roleFormData)
      MessagePlugin.success('新增成功')
    }
    roleDialogVisible.value = false
    fetchRoles()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    roleSubmitLoading.value = false
  }
}

const handleRoleDelete = (row) => {
  DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除角色「${row.name}」吗？`,
    theme: 'danger',
    onConfirm: async () => {
      try {
        await systemRoleApi.delete(row.id)
        MessagePlugin.success('删除成功')
        fetchRoles()
      } catch (error) {
        console.error('删除失败:', error)
      }
    }
  })
}

// 导出角色
const handleExport = async () => {
  try {
    const res = await systemRoleApi.export()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '角色导出.xlsx'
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
    const res = await systemRoleApi.downloadTemplate()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '角色导入模板.xlsx'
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

// 导入角色
const handleImport = async () => {
  if (!importFile.value) {
    MessagePlugin.warning('请选择导入文件')
    return
  }
  importLoading.value = true
  try {
    const formData = new FormData()
    formData.append('file', importFile.value.rawFile)
    await systemRoleApi.importExcel(formData)
    MessagePlugin.success('导入成功')
    showImportDialog.value = false
    importFile.value = null
    fetchRoles()
  } catch (error) {
    console.error('导入失败:', error)
    MessagePlugin.error(error?.message || '导入失败')
  } finally {
    importLoading.value = false
  }
}

// ============ 权限导入导出 ============
// 导出权限
const handlePermExport = async () => {
  try {
    const params = {}
    if (permSearch.value) params.search = permSearch.value
    if (permModule.value) params.module = permModule.value

    const res = await systemPermApi.export(params)
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '权限导出.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
    MessagePlugin.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    MessagePlugin.error('导出失败')
  }
}

// 下载权限导入模板
const downloadPermTemplate = async () => {
  try {
    const res = await systemPermApi.downloadTemplate()
    const blob = new Blob([res.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = '权限导入模板.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (error) {
    console.error('下载模板失败:', error)
    MessagePlugin.error('下载模板失败')
  }
}

// 权限导入文件选择
const handlePermImportFileChange = (files) => {
  permImportFile.value = files[0] || null
}

// 导入权限
const handlePermImport = async () => {
  if (!permImportFile.value) {
    MessagePlugin.warning('请选择导入文件')
    return
  }
  permImportLoading.value = true
  try {
    const formData = new FormData()
    formData.append('file', permImportFile.value.rawFile)
    await systemPermApi.importExcel(formData)
    MessagePlugin.success('导入成功')
    showPermImportDialog.value = false
    permImportFile.value = null
    fetchPerms()
  } catch (error) {
    console.error('导入失败:', error)
    MessagePlugin.error(error?.message || '导入失败')
  } finally {
    permImportLoading.value = false
  }
}

// ============ 权限分配方法 ============
const fetchPermsForAssign = async () => {
  try {
    const res = await systemPermApi.tree()
    allPerms.value = res.data || []
  } catch (error) {
    console.error('获取权限列表失败:', error)
  }
}

const handleAssignPerm = async (row) => {
  currentRole.value = row
  try {
    const res = await systemRoleApi.detail(row.id)
    selectedPerms.value = res.data?.permissions || []
  } catch {
    selectedPerms.value = []
  }
  permDialogVisible.value = true
}

const handleCheckAll = (checked) => {
  selectedPerms.value = checked ? allPerms.value.map(p => p.id) : []
}

const handleSavePerms = async () => {
  permSaveLoading.value = true
  try {
    await systemRoleApi.assignPermissions(currentRole.value.id, {
      permission_ids: selectedPerms.value
    })
    MessagePlugin.success('权限分配成功')
    permDialogVisible.value = false
    fetchRoles()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    permSaveLoading.value = false
  }
}

// ============ 权限管理方法 ============
const fetchPerms = async () => {
  permLoading.value = true
  try {
    const params = {
      page: permPagination.value.current,
      page_size: permPagination.value.pageSize
    }
    if (permSearch.value) params.search = permSearch.value
    if (permModule.value) params.module = permModule.value
    const res = await systemPermApi.list(params)
    // 后端返回格式: { code: 0, data: [], count: xxx }
    const response = res || {}
    const responseData = response.data || []
    permTableData.value = responseData
    permPagination.value.total = response.count || 0
  } catch (error) {
    console.error('获取权限列表失败:', error)
  } finally {
    permLoading.value = false
  }
}

const handlePermPageChange = (pageInfo) => {
  permPagination.value.current = pageInfo.current
  permPagination.value.pageSize = pageInfo.pageSize
  fetchPerms()
}

const handlePermReset = () => {
  permSearch.value = ''
  permModule.value = ''
  permPagination.value.current = 1
  fetchPerms()
}

const fetchModules = async () => {
  try {
    const res = await systemPermApi.modules()
    if (res.data && res.data.length > 0) {
      // 清空静态选项，使用后端返回的模块列表
      moduleOptions.value = res.data.map(m => ({ value: m.id, label: m.name }))
    }
  } catch (error) {
    console.error('获取模块列表失败:', error)
  }
}

const handlePermAdd = () => {
  isPermEdit.value = false
  Object.assign(permFormData, {
    name: '',
    codename: '',
    module: '系统管理',
    customModule: '',
    description: '',
    sort_order: 0,
    status: 1
  })
  permEditDialogVisible.value = true
}

const handlePermEdit = (row) => {
  isPermEdit.value = true
  Object.assign(permFormData, {
    name: row.name,
    codename: row.codename,
    module: row.module,
    customModule: '',
    description: row.description || '',
    sort_order: row.sort_order || 0,
    status: row.status
  })
  currentPerm.value = row
  permEditDialogVisible.value = true
}

const handlePermSubmit = async () => {
  const valid = await permFormRef.value.validate()
  if (!valid) return

  const submitData = { ...permFormData }
  if (submitData.module === '自定义模块') {
    submitData.module = submitData.customModule || '其他'
  }
  delete submitData.customModule

  permSubmitLoading.value = true
  try {
    if (isPermEdit.value) {
      await systemPermApi.update(currentPerm.value.id, submitData)
      MessagePlugin.success('编辑成功')
    } else {
      await systemPermApi.create(submitData)
      MessagePlugin.success('新增成功')
    }
    permEditDialogVisible.value = false
    fetchPerms()
    fetchPermsForAssign()
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    permSubmitLoading.value = false
  }
}

const handlePermDelete = (row) => {
  DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除权限「${row.name}」吗？`,
    theme: 'danger',
    onConfirm: async () => {
      try {
        await systemPermApi.delete(row.id)
        MessagePlugin.success('删除成功')
        fetchPerms()
      } catch (error) {
        console.error('删除失败:', error)
      }
    }
  })
}

// ============ 初始化 ============
onMounted(() => {
  fetchRoles()
  fetchPermsForAssign()
  fetchPerms()
  fetchModules()
})
</script>

<style scoped lang="scss">
.role-page {
  padding: 16px;
  background: #f1f5f9;
  min-height: 100%;
}

.role-tabs {
  :deep(.t-tabs__nav) {
    background: #fff;
    padding: 0 16px;
    border-radius: 6px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    margin-bottom: 12px;
  }

  :deep(.t-tabs__content) {
    padding-top: 0;
  }
}

.filter-section {
  background: #fff;
  padding: 16px;
  border-radius: 6px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.filter-right {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: flex-end;
}

.toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 12px;
}

.table-card {
  background: #fff;
  padding: 16px;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.perm-tree {
  max-height: 450px;
  overflow-y: auto;
}

.perm-group {
  margin-bottom: 16px;
}

.perm-group-title {
  font-weight: 600;
  font-size: 13px;
  color: var(--td-text-color-primary);
  margin-bottom: 8px;
  padding-left: 4px;
}

.perm-group-items {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding-left: 16px;
}

/* 表单规则提示 */
.rule-tip-box {
  background: var(--td-bg-color-secondary);
  border-radius: 4px;
  padding: 8px 12px;
  margin-top: 4px;
  width: 100%;
  box-sizing: border-box;
}

.rule-tip-item {
  font-size: 13px;
  line-height: 1.6;
  color: var(--td-text-color-secondary);
}

.rule-tip-label {
  font-weight: 500;
  color: var(--td-text-color-primary);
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
