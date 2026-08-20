<template>
  <div class="instance-management">
    <t-tabs v-model="activeTab" @change="handleTabChange">
      <!-- 实例管理标签页 -->
      <t-tab-panel value="instances" label="实例管理">
        <!-- 统计卡片 -->
        <t-row :gutter="16" class="stats-row">
          <t-col :span="3">
            <t-card hover>
              <div class="stat-card">
                <div class="stat-value primary">{{ summary.total_instances || 0 }}</div>
                <div class="stat-label">实例总数</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover>
              <div class="stat-card">
                <div class="stat-value success">{{ summary.online_instances || 0 }}</div>
                <div class="stat-label">在线</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover>
              <div class="stat-card">
                <div class="stat-value warning">{{ summary.offline_instances || 0 }}</div>
                <div class="stat-label">离线</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover>
              <div class="stat-card">
                <div class="stat-value danger">{{ summary.error_instances || 0 }}</div>
                <div class="stat-label">故障</div>
              </div>
            </t-card>
          </t-col>
        </t-row>

        <!-- 工具栏 -->
        <div class="toolbar">
          <t-space>
            <t-button @click="handleBatchProbe">批量探测</t-button>
            <t-button @click="loadInstances">刷新状态</t-button>
            <t-button theme="primary" @click="showInstanceDialog = true">添加实例</t-button>
          </t-space>
          <t-space>
            <t-input
              v-model="searchKeyword"
              placeholder="搜索名称/编码/主机"
              clearable
              style="width: 200px"
              @enter="handleSearch"
            />
            <t-select
              v-model="filterCluster"
              placeholder="按集群筛选"
              clearable
              :options="clusterOptions"
              style="width: 150px"
            />
            <t-select
              v-model="filterDepartment"
              placeholder="按部门筛选"
              clearable
              :options="departmentOptions"
              style="width: 150px"
            />
            <t-select
              v-model="filterDbType"
              placeholder="按类型筛选"
              clearable
              :options="dbTypeOptions"
              style="width: 120px"
            />
          </t-space>
        </div>

        <!-- 实例列表 -->
        <t-table
          :data="instances"
          :columns="columns"
          :pagination="pagination"
          :loading="loading"
          row-key="id"
          hover
          stripe
          class="mt-4"
        >

          <template #serial="{ rowIndex }">
            {{ (pagination.current - 1) * pagination.pageSize + rowIndex + 1 }}
          </template>

          <template #name="{ row }">
            <span class="instance-name">{{ row.name }}</span>
            <t-tag v-if="row.cluster_name" size="small" variant="light" style="margin-left: 6px;">{{ row.cluster_name }}</t-tag>
          </template>

          <template #host="{ row }">
            <span class="host-text">{{ row.host }}:{{ row.port }}</span>
          </template>

          <template #db_type="{ row }">
            <t-tag variant="light">{{ dbTypeMap[row.db_type] || row.db_type }}</t-tag>
          </template>

          <template #status="{ row }">
            <t-tag :theme="getStatusTheme(row.status)" variant="light">
              {{ getStatusText(row.status) }}
            </t-tag>
          </template>

          <template #last_check_result="{ row }">
            <t-tag v-if="row.last_check_result === 'reachable'" theme="success" variant="light">可达</t-tag>
            <t-tag v-else-if="row.last_check_result === 'unreachable'" theme="danger" variant="light">不可达</t-tag>
            <span v-else>-</span>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleProbe(row)">探测</t-link>
              <t-link theme="primary" @click="handleViewDetail(row)">详情</t-link>
              <t-link theme="primary" @click="handleEditInstance(row)">编辑</t-link>
              <t-link theme="danger" @click="handleDelete(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 探测日志标签页 -->
      <t-tab-panel value="probe-logs" label="探测日志">
        <div class="toolbar">
          <t-space>
            <t-button @click="loadProbeLogs(true)">刷新</t-button>
          </t-space>
          <t-space>
            <t-select
              v-model="logFilterInstance"
              placeholder="按实例筛选"
              clearable
              :options="instanceOptions"
              style="width: 200px"
            />
            <t-select
              v-model="logFilterResult"
              placeholder="按结果筛选"
              clearable
              :options="probeResultOptions"
              style="width: 120px"
            />
          </t-space>
        </div>

        <t-table
          :data="probeLogs"
          :columns="probeLogColumns"
          :pagination="logPagination"
          :loading="probeLogLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
          @page-change="(pageInfo) => { logPagination.current = pageInfo.current; logPagination.pageSize = pageInfo.pageSize; loadProbeLogs() }"
        >

          <template #serial="{ rowIndex }">
            {{ (logPagination.current - 1) * logPagination.pageSize + rowIndex + 1 }}
          </template>

          <template #instance_name="{ row }">
            <span>{{ row.instance_name }}</span>
          </template>

          <template #is_reachable="{ row }">
            <t-tag :theme="row.is_reachable ? 'success' : 'danger'" variant="light">
              {{ row.is_reachable ? '可达' : '不可达' }}
            </t-tag>
          </template>

          <template #response_time_ms="{ row }">
            <span v-if="row.response_time_ms">{{ row.response_time_ms.toFixed(2) }} ms</span>
            <span v-else>-</span>
          </template>

          <template #created_at="{ row }">
            <span>{{ formatDateTime(row.created_at) }}</span>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 账号管理标签页 -->
      <t-tab-panel value="accounts" label="账号管理">
        <div class="toolbar">
          <t-space>
            <t-button theme="primary" @click="showAccountDialog = true">添加账号</t-button>
          </t-space>
          <t-space>
            <t-input
              v-model="accountSearch"
              placeholder="搜索用户名"
              clearable
              style="width: 200px"
              @enter="loadAccounts"
            />
            <t-select
              v-model="accountFilterInstance"
              placeholder="按实例筛选"
              clearable
              :options="instanceOptions"
              style="width: 150px"
            />
          </t-space>
        </div>

        <t-table
          :data="accounts"
          :columns="accountColumns"
          :pagination="accountPagination"
          :loading="accountLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
          @page-change="(p) => { accountPagination.current = p.current; accountPagination.pageSize = p.pageSize; loadAccounts() }"
        >

          <template #serial="{ rowIndex }">
            {{ (accountPagination.current - 1) * accountPagination.pageSize + rowIndex + 1 }}
          </template>

          <template #username="{ row }">
            <span class="username-text">{{ row.username }}</span>
          </template>

          <template #instance_name="{ row }">
            <t-tag variant="light">{{ row.instance_name }}</t-tag>
          </template>

          <template #rotation_interval_hours="{ row }">
            <span>{{ row.rotation_interval_hours }}h</span>
          </template>

          <template #last_rotation_time="{ row }">
            <span>{{ formatDateTime(row.last_rotation_time) }}</span>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleGetPassword(row)">查看密码</t-link>
              <t-link theme="warning" @click="handleRotatePassword(row)">轮换密码</t-link>
              <t-link theme="danger" @click="handleDeleteAccount(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 集群管理标签页 -->
      <t-tab-panel value="clusters" label="集群管理">
        <div class="toolbar">
          <t-space>
            <t-button theme="primary" @click="showClusterDialog = true">添加集群</t-button>
          </t-space>
        </div>

        <t-table
          :data="clusters"
          :columns="clusterColumns"
          :pagination="clusterPagination"
          :loading="clusterLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
          @page-change="(p) => { clusterPagination.current = p.current; clusterPagination.pageSize = p.pageSize; loadClusters() }"
        >

          <template #serial="{ rowIndex }">
            {{ (clusterPagination.current - 1) * clusterPagination.pageSize + rowIndex + 1 }}
          </template>

          <template #cluster_type="{ row }">
            <t-tag variant="light">{{ clusterTypeMap[row.cluster_type] || row.cluster_type }}</t-tag>
          </template>

          <template #status="{ row }">
            <t-tag :theme="row.status ? 'success' : 'default'" variant="light">
              {{ row.status ? '启用' : '禁用' }}
            </t-tag>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleEditCluster(row)">编辑</t-link>
              <t-link theme="danger" @click="handleDeleteCluster(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 部门管理标签页 -->
      <t-tab-panel value="departments" label="部门管理">
        <div class="toolbar">
          <t-space>
            <t-button theme="primary" @click="showDepartmentDialog = true">添加部门</t-button>
          </t-space>
        </div>

        <t-table
          :data="departments"
          :columns="departmentColumns"
          :pagination="departmentPagination"
          :loading="departmentLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
          @page-change="(p) => { departmentPagination.current = p.current; departmentPagination.pageSize = p.pageSize; loadDepartments() }"
        >

          <template #serial="{ rowIndex }">
            {{ (departmentPagination.current - 1) * departmentPagination.pageSize + rowIndex + 1 }}
          </template>

          <template #status="{ row }">
            <t-tag :theme="row.status ? 'success' : 'default'" variant="light">
              {{ row.status ? '启用' : '禁用' }}
            </t-tag>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleEditDepartment(row)">编辑</t-link>
              <t-link theme="danger" @click="handleDeleteDepartment(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>
    </t-tabs>

    <!-- 添加/编辑实例对话框 -->
    <t-dialog
      v-model:visible="showInstanceDialog"
      :header="editingInstance?.id ? '编辑实例' : '添加实例'"
      width="600px"
      :close-on-overlay-click="false"
    >
      <t-form :data="instanceForm" :rules="instanceRules" ref="instanceFormRef">
        <t-form-item label="实例名称" name="name">
          <t-input v-model="instanceForm.name" placeholder="生产库-主" />
        </t-form-item>
        <t-form-item label="实例编码" name="code">
          <t-input v-model="instanceForm.code" placeholder="prod-master-01" />
        </t-form-item>
        <t-form-item label="数据库类型" name="db_type">
          <t-select v-model="instanceForm.db_type" :options="dbTypeOptions" placeholder="请选择类型" />
        </t-form-item>
        <t-form-item label="所属集群" name="cluster">
          <t-select v-model="instanceForm.cluster" :options="clusterOptions" placeholder="请选择集群" clearable />
        </t-form-item>
        <t-form-item label="所属部门" name="department">
          <t-select v-model="instanceForm.department" :options="departmentOptions" placeholder="请选择部门" clearable />
        </t-form-item>
        <t-form-item label="主机地址" name="host">
          <t-input v-model="instanceForm.host" placeholder="192.168.1.100" />
        </t-form-item>
        <t-form-item label="端口" name="port">
          <t-input-number v-model="instanceForm.port" :min="1" :max="65535" />
        </t-form-item>
        <t-form-item label="版本" name="version">
          <t-input v-model="instanceForm.version" placeholder="8.0.32" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="instanceForm.description" placeholder="描述信息" />
        </t-form-item>
        <t-form-item label="状态">
          <t-switch v-model="instanceForm.is_active" :custom-value="[true, false]" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showInstanceDialog = false">取消</t-button>
        <t-button theme="primary" :loading="saving" @click="handleSaveInstance">保存</t-button>
      </template>
    </t-dialog>

    <!-- 实例详情对话框 -->
    <t-dialog
      v-model:visible="showDetailDialog"
      header="实例详情"
      width="600px"
    >
      <t-descriptions :column="2" bordered>
        <t-descriptions-item label="实例名称">{{ currentInstance?.name }}</t-descriptions-item>
        <t-descriptions-item label="实例编码">{{ currentInstance?.code }}</t-descriptions-item>
        <t-descriptions-item label="数据库类型">{{ dbTypeMap[currentInstance?.db_type] }}</t-descriptions-item>
        <t-descriptions-item label="所属集群">{{ currentInstance?.cluster_name || '-' }}</t-descriptions-item>
        <t-descriptions-item label="所属部门">{{ currentInstance?.department_name || '-' }}</t-descriptions-item>
        <t-descriptions-item label="版本">{{ currentInstance?.version || '-' }}</t-descriptions-item>
        <t-descriptions-item label="主机地址">{{ currentInstance?.host }}:{{ currentInstance?.port }}</t-descriptions-item>
        <t-descriptions-item label="状态">
          <t-tag :theme="getStatusTheme(currentInstance?.status)">
            {{ getStatusText(currentInstance?.status) }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="最后探测时间">
          {{ currentInstance?.last_check_time?.split('T')[0] || '从未探测' }}
        </t-descriptions-item>
        <t-descriptions-item label="探测结果">
          <t-tag v-if="currentInstance?.last_check_result === 'reachable'" theme="success" size="small">可达</t-tag>
          <t-tag v-else-if="currentInstance?.last_check_result === 'unreachable'" theme="danger" size="small">不可达</t-tag>
          <span v-else>-</span>
        </t-descriptions-item>
        <t-descriptions-item label="账号数量">{{ currentInstance?.accounts_count || 0 }}</t-descriptions-item>
        <t-descriptions-item label="描述" :span="2">{{ currentInstance?.description || '-' }}</t-descriptions-item>
      </t-descriptions>
      <template #footer>
        <t-button theme="primary" @click="handleProbe(currentInstance)">立即探测</t-button>
        <t-button @click="showDetailDialog = false">关闭</t-button>
      </template>
    </t-dialog>

    <!-- 探测结果对话框 -->
    <t-dialog
      v-model:visible="showProbeDialog"
      header="探测结果"
      width="500px"
    >
      <t-alert :theme="probeResult.is_reachable ? 'success' : 'danger'" class="mb-4">
        {{ probeResult.is_reachable ? '端口可达' : '端口不可达' }}
      </t-alert>
      <t-descriptions :column="1" bordered>
        <t-descriptions-item label="主机地址">{{ probeResult.host }}</t-descriptions-item>
        <t-descriptions-item label="端口">{{ probeResult.port }}</t-descriptions-item>
        <t-descriptions-item label="是否可达">{{ probeResult.is_reachable ? '是' : '否' }}</t-descriptions-item>
        <t-descriptions-item label="响应时间" v-if="probeResult.response_time_ms">
          {{ probeResult.response_time_ms.toFixed(2) }} ms
        </t-descriptions-item>
        <t-descriptions-item label="错误信息" v-if="probeResult.error_message">
          <t-tag theme="danger">{{ probeResult.error_message }}</t-tag>
        </t-descriptions-item>
      </t-descriptions>
      <template #footer>
        <t-button @click="showProbeDialog = false">关闭</t-button>
      </template>
    </t-dialog>

    <!-- 添加/编辑集群对话框 -->
    <t-dialog
      v-model:visible="showClusterDialog"
      :header="editingCluster?.id ? '编辑集群' : '添加集群'"
      width="500px"
      :close-on-overlay-click="false"
    >
      <t-form :data="clusterForm" :rules="clusterRules" ref="clusterFormRef">
        <t-form-item label="集群名称" name="name">
          <t-input v-model="clusterForm.name" placeholder="生产集群" />
        </t-form-item>
        <t-form-item label="集群编码" name="code">
          <t-input v-model="clusterForm.code" placeholder="prod-cluster" />
        </t-form-item>
        <t-form-item label="集群类型" name="cluster_type">
          <t-select v-model="clusterForm.cluster_type" :options="clusterTypeOptions" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="clusterForm.description" placeholder="描述信息" />
        </t-form-item>
        <t-form-item label="状态">
          <t-switch v-model="clusterForm.status" :custom-value="[true, false]" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showClusterDialog = false">取消</t-button>
        <t-button theme="primary" :loading="saving" @click="handleSaveCluster">保存</t-button>
      </template>
    </t-dialog>

    <!-- 添加/编辑部门对话框 -->
    <t-dialog
      v-model:visible="showDepartmentDialog"
      :header="editingDepartment?.id ? '编辑部门' : '添加部门'"
      width="500px"
      :close-on-overlay-click="false"
    >
      <t-form :data="departmentForm" :rules="departmentRules" ref="departmentFormRef">
        <t-form-item label="部门名称" name="name">
          <t-input v-model="departmentForm.name" placeholder="研发部" />
        </t-form-item>
        <t-form-item label="部门编码" name="code">
          <t-input v-model="departmentForm.code" placeholder="rd" />
        </t-form-item>
        <t-form-item label="上级部门" name="parent">
          <t-select v-model="departmentForm.parent" :options="departmentOptions" placeholder="请选择上级部门" clearable />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="departmentForm.description" placeholder="描述信息" />
        </t-form-item>
        <t-form-item label="状态">
          <t-switch v-model="departmentForm.status" :custom-value="[true, false]" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showDepartmentDialog = false">取消</t-button>
        <t-button theme="primary" :loading="saving" @click="handleSaveDepartment">保存</t-button>
      </template>
    </t-dialog>

    <!-- 添加账号对话框 -->
    <t-dialog
      v-model:visible="showAccountDialog"
      header="添加账号"
      width="500px"
      :close-on-overlay-click="false"
    >
      <t-form :data="accountForm" :rules="accountRules" ref="accountFormRef">
        <t-form-item label="所属实例" name="instance_id">
          <t-select v-model="accountForm.instance_id" :options="instanceOptions" placeholder="请选择实例" />
        </t-form-item>
        <t-form-item label="用户名" name="username">
          <t-input v-model="accountForm.username" placeholder="dbadmin" />
        </t-form-item>
        <t-form-item label="密码" name="password">
          <t-input v-model="accountForm.password" placeholder="留空则自动生成32位随机密码" />
          <div class="form-tip">留空则自动生成32位随机密码</div>
        </t-form-item>
        <t-form-item label="轮换间隔" name="rotation_interval_hours">
          <t-input-number v-model="accountForm.rotation_interval_hours" :min="1" :max="720" />
          <div class="form-tip">单位：小时，默认12小时</div>
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="accountForm.description" placeholder="描述信息" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showAccountDialog = false">取消</t-button>
        <t-button theme="primary" :loading="saving" @click="handleSaveAccount">保存</t-button>
      </template>
    </t-dialog>

    <!-- 查看密码对话框 -->
    <t-dialog
      v-model:visible="showPasswordDialog"
      header="账号密码"
      width="500px"
    >
      <t-alert theme="warning" class="mb-4">
        请妥善保管密码，切勿泄露给他人
      </t-alert>
      <t-form>
        <t-form-item label="用户名">
          <t-input :value="passwordInfo.username" disabled />
        </t-form-item>
        <t-form-item label="密码">
          <t-input :value="passwordInfo.password" :type="showPassword ? 'text' : 'password'" readonly>
            <template #suffix>
              <t-button variant="text" size="small" @click="showPassword = !showPassword">
                {{ showPassword ? '隐藏' : '显示' }}
              </t-button>
              <t-button variant="text" size="small" @click="copyPassword">
                复制
              </t-button>
            </template>
          </t-input>
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showPasswordDialog = false">关闭</t-button>
      </template>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch, inject } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { instanceApi } from '@/api/instance'

// 从 MainLayout 注入当前 tab 名称，供面包屑使用
const setSubTabName = inject('setSubTabName', () => {})

const tabLabelMap = {
  instances: '实例列表',
  'probe-logs': '探测日志',
  accounts: '账号管理',
  clusters: '集群管理',
  departments: '部门管理',
}

const activeTab = ref('instances')

watch(activeTab, (tab) => {
  setSubTabName('instance', tabLabelMap[tab] || '')
}, { immediate: true })

// 统计数据
const summary = reactive({
  total_instances: 0,
  online_instances: 0,
  offline_instances: 0,
  error_instances: 0,
})

// ==================== 实例相关 ====================
const instances = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const filterCluster = ref(null)
const filterDepartment = ref(null)
const filterDbType = ref(null)
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
})

const clusterOptions = ref([])
const departmentOptions = ref([])
const instanceOptions = computed(() =>
  instances.value.map(i => ({ label: i.name, value: i.id }))
)

const dbTypeOptions = [
  { label: 'MySQL', value: 'mysql' },
  { label: 'PostgreSQL', value: 'postgresql' },
  { label: 'MongoDB', value: 'mongodb' },
  { label: 'Redis', value: 'redis' },
  { label: 'Elasticsearch', value: 'elasticsearch' },
  { label: 'Oracle', value: 'oracle' },
  { label: 'SQL Server', value: 'sqlserver' },
]

const dbTypeMap = {
  mysql: 'MySQL',
  postgresql: 'PostgreSQL',
  mongodb: 'MongoDB',
  redis: 'Redis',
  elasticsearch: 'Elasticsearch',
  oracle: 'Oracle',
  sqlserver: 'SQL Server',
}

const clusterTypeOptions = [
  { label: '单机', value: 'standalone' },
  { label: '主从', value: 'master_slave' },
  { label: '读写分离', value: 'read_write_split' },
  { label: '分布式', value: 'distributed' },
  { label: 'MHA高可用', value: 'mha' },
  { label: 'MySQL MGR', value: 'mgr' },
]

const clusterTypeMap = {
  standalone: '单机',
  master_slave: '主从',
  read_write_split: '读写分离',
  distributed: '分布式',
  mha: 'MHA高可用',
  mgr: 'MySQL MGR',
}

const columns = [
  { colKey: 'serial', title: '序号', width: 60, fixed: 'left' },
  { colKey: 'name', title: '实例名称', width: 200 },
  { colKey: 'code', title: '编码', width: 120 },
  { colKey: 'db_type', title: '类型', width: 100 },
  { colKey: 'host', title: '地址', width: 150 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'last_check_result', title: '探测', width: 80 },
  { colKey: 'operations', title: '操作', width: 180, fixed: 'right' },
]

// 实例表单
const showInstanceDialog = ref(false)
const editingInstance = ref(null)
const saving = ref(false)
const instanceFormRef = ref()
const instanceForm = reactive({
  name: '',
  code: '',
  db_type: 'mysql',
  cluster: null,
  department: null,
  host: '',
  port: 3306,
  version: '',
  description: '',
  is_active: true,
})

const instanceRules = {
  name: [{ required: true, message: '请输入实例名称', type: 'error' }],
  code: [{ required: true, message: '请输入实例编码', type: 'error' }],
  db_type: [{ required: true, message: '请选择数据库类型', type: 'error' }],
  host: [{ required: true, message: '请输入主机地址', type: 'error' }],
  port: [{ required: true, message: '请输入端口', type: 'error' }],
}

// 详情
const showDetailDialog = ref(false)
const currentInstance = ref(null)

// 探测
const showProbeDialog = ref(false)
const probeResult = reactive({
  host: '',
  port: 0,
  is_reachable: false,
  response_time_ms: null,
  error_message: '',
})

// ==================== 账号相关 ====================
const accounts = ref([])
const accountLoading = ref(false)
const accountSearch = ref('')
const accountFilterInstance = ref(null)
const accountPagination = reactive({ current: 1, pageSize: 10, total: 0 })

const accountColumns = [
  { colKey: 'serial', title: '序号', width: 60, fixed: 'left' },
  { colKey: 'username', title: '用户名', width: 150 },
  { colKey: 'instance_name', title: '所属实例', width: 150 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'rotation_interval_hours', title: '轮换间隔', width: 100 },
  { colKey: 'last_rotation_time', title: '最后轮换', width: 160 },
  { colKey: 'operations', title: '操作', width: 200, fixed: 'right' },
]

const showAccountDialog = ref(false)
const accountFormRef = ref()
const accountForm = reactive({
  instance_id: null,
  username: '',
  password: '',
  rotation_interval_hours: 12,
  description: '',
})

const accountRules = {
  instance_id: [{ required: true, message: '请选择实例', type: 'error' }],
  username: [{ required: true, message: '请输入用户名', type: 'error' }],
}

// 查看密码
const showPasswordDialog = ref(false)
const showPassword = ref(false)
const passwordInfo = reactive({
  username: '',
  password: '',
})

// ==================== 集群相关 ====================
const clusters = ref([])
const clusterLoading = ref(false)
const clusterPagination = reactive({ current: 1, pageSize: 10, total: 0 })

const clusterColumns = [
  { colKey: 'serial', title: '序号', width: 60, fixed: 'left' },
  { colKey: 'name', title: '集群名称', width: 150 },
  { colKey: 'code', title: '编码', width: 120 },
  { colKey: 'cluster_type', title: '类型', width: 100 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'operations', title: '操作', width: 120, fixed: 'right' },
]

const showClusterDialog = ref(false)
const editingCluster = ref(null)
const clusterFormRef = ref()
const clusterForm = reactive({
  name: '',
  code: '',
  cluster_type: 'standalone',
  description: '',
  status: true,
})

const clusterRules = {
  name: [{ required: true, message: '请输入集群名称', type: 'error' }],
  code: [{ required: true, message: '请输入集群编码', type: 'error' }],
}

// ==================== 部门相关 ====================
const departments = ref([])
const departmentLoading = ref(false)
const departmentPagination = reactive({ current: 1, pageSize: 10, total: 0 })

const departmentColumns = [
  { colKey: 'serial', title: '序号', width: 60, fixed: 'left' },
  { colKey: 'name', title: '部门名称', width: 150 },
  { colKey: 'code', title: '编码', width: 120 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'operations', title: '操作', width: 120, fixed: 'right' },
]

const showDepartmentDialog = ref(false)
const editingDepartment = ref(null)
const departmentFormRef = ref()
const departmentForm = reactive({
  name: '',
  code: '',
  parent: null,
  description: '',
  status: true,
})

const departmentRules = {
  name: [{ required: true, message: '请输入部门名称', type: 'error' }],
  code: [{ required: true, message: '请输入部门编码', type: 'error' }],
}

// ==================== 探测日志相关 ====================
const probeLogs = ref([])
const probeLogLoading = ref(false)
const logFilterInstance = ref(null)
const logFilterResult = ref(null)
const logPagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
})

const probeResultOptions = [
  { label: '可达', value: 'true' },
  { label: '不可达', value: 'false' },
]

const probeLogColumns = [
  { colKey: 'serial', title: '序号', width: 60, fixed: 'left' },
  { colKey: 'instance_name', title: '实例', width: 150 },
  { colKey: 'is_reachable', title: '结果', width: 80 },
  { colKey: 'response_time_ms', title: '响应时间', width: 120 },
  { colKey: 'error_message', title: '错误信息', ellipsis: true },
  { colKey: 'probe_method', title: '方式', width: 80 },
  { colKey: 'created_at', title: '探测时间', width: 160 },
]

// ==================== 方法 ====================

// 加载实例列表
async function loadInstances() {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
    }
    if (searchKeyword.value) params.search = searchKeyword.value
    if (filterCluster.value) params.cluster = filterCluster.value
    if (filterDepartment.value) params.department = filterDepartment.value
    if (filterDbType.value) params.db_type = filterDbType.value

    const res = await instanceApi.listInstances(params)
    instances.value = res.results || res
    pagination.total = res.count || instances.value.length
  } catch (e) {
    MessagePlugin.error('加载实例列表失败')
  } finally {
    loading.value = false
  }
}

// 加载统计汇总
async function loadSummary() {
  try {
    const res = await instanceApi.getInstanceSummary()
    Object.assign(summary, res)
  } catch (e) {
    console.error('加载统计汇总失败', e)
  }
}

// 加载集群选项
async function loadClusterOptions() {
  try {
    const res = await instanceApi.getClusterOptions()
    clusterOptions.value = (res.results || res).map(c => ({ label: c.name, value: c.id }))
  } catch (e) {
    console.error('加载集群选项失败', e)
  }
}

// 加载部门选项
async function loadDepartmentOptions() {
  try {
    const res = await instanceApi.getDepartmentOptions()
    departmentOptions.value = (res.results || res).map(d => ({ label: d.name, value: d.id }))
  } catch (e) {
    console.error('加载部门选项失败', e)
  }
}

// 加载账号列表
async function loadAccounts(reset = false) {
  if (reset) accountPagination.current = 1
  accountLoading.value = true
  try {
    const params = {
      page: accountPagination.current,
      page_size: accountPagination.pageSize,
    }
    if (accountSearch.value) params.search = accountSearch.value
    if (accountFilterInstance.value) params.instance = accountFilterInstance.value

    const res = await instanceApi.listAccounts(params)
    accounts.value = res.results || res
    accountPagination.total = res.count || accounts.value.length
  } catch (e) {
    MessagePlugin.error('加载账号列表失败')
  } finally {
    accountLoading.value = false
  }
}

// 加载集群列表
async function loadClusters(reset = false) {
  if (reset) clusterPagination.current = 1
  clusterLoading.value = true
  try {
    const res = await instanceApi.listClusters({
      page: clusterPagination.current,
      page_size: clusterPagination.pageSize,
    })
    clusters.value = res.results || res
    clusterPagination.total = res.count || clusters.value.length
  } catch (e) {
    MessagePlugin.error('加载集群列表失败')
  } finally {
    clusterLoading.value = false
  }
}

// 加载部门列表
async function loadDepartments(reset = false) {
  if (reset) departmentPagination.current = 1
  departmentLoading.value = true
  try {
    const res = await instanceApi.listDepartments({
      page: departmentPagination.current,
      page_size: departmentPagination.pageSize,
    })
    departments.value = res.results || res
    departmentPagination.total = res.count || departments.value.length
  } catch (e) {
    MessagePlugin.error('加载部门列表失败')
  } finally {
    departmentLoading.value = false
  }
}

// 加载探测日志
async function loadProbeLogs(reset = false) {
  if (reset) logPagination.current = 1
  probeLogLoading.value = true
  try {
    const params = {
      page: logPagination.current,
      page_size: logPagination.pageSize,
    }
    if (logFilterInstance.value) params.instance = logFilterInstance.value
    if (logFilterResult.value !== null) params.is_reachable = logFilterResult.value === 'true'

    const res = await instanceApi.listProbeLogs(params)
    probeLogs.value = res.results || res
    logPagination.total = res.count || probeLogs.value.length
  } catch (e) {
    MessagePlugin.error('加载探测日志失败')
  } finally {
    probeLogLoading.value = false
  }
}

// 探测日志过滤筛选
watch([logFilterInstance, logFilterResult], () => {
  loadProbeLogs(true)
})

// 账号过滤筛选
watch([accountSearch, accountFilterInstance], () => {
  loadAccounts(true)
})

// 搜索
function handleSearch() {
  pagination.current = 1
  loadInstances()
}

// 探测单个实例
async function handleProbe(row) {
  try {
    const res = await instanceApi.probeInstance(row.id)
    Object.assign(probeResult, res)
    showProbeDialog.value = true
    loadInstances()
    loadSummary()
  } catch (e) {
    MessagePlugin.error('探测失败: ' + e.message)
  }
}

// 批量探测
async function handleBatchProbe() {
  if (instances.value.length === 0) {
    MessagePlugin.warning('没有可探测的实例')
    return
  }

  const instanceIds = instances.value.map(i => i.id)
  try {
    await instanceApi.probeBatch(instanceIds)
    MessagePlugin.success('批量探测完成')
    loadInstances()
    loadSummary()
  } catch (e) {
    MessagePlugin.error('批量探测失败: ' + e.message)
  }
}

// 查看详情
function handleViewDetail(row) {
  currentInstance.value = row
  showDetailDialog.value = true
}

// 编辑实例
function handleEditInstance(row) {
  editingInstance.value = row
  Object.assign(instanceForm, {
    name: row.name,
    code: row.code,
    db_type: row.db_type,
    cluster: row.cluster,
    department: row.department,
    host: row.host,
    port: row.port,
    version: row.version,
    description: row.description,
    is_active: row.is_active,
  })
  showInstanceDialog.value = true
}

// 保存实例
async function handleSaveInstance() {
  try {
    await instanceFormRef.value.validate()
  } catch (e) {
    return
  }

  saving.value = true
  try {
    if (editingInstance.value?.id) {
      await instanceApi.updateInstance(editingInstance.value.id, instanceForm)
      MessagePlugin.success('更新成功')
    } else {
      await instanceApi.createInstance(instanceForm)
      MessagePlugin.success('添加成功')
    }
    showInstanceDialog.value = false
    loadInstances()
    loadSummary()
    loadClusterOptions()
    loadDepartmentOptions()
  } catch (e) {
    MessagePlugin.error((editingInstance.value?.id ? '更新' : '添加') + '失败: ' + e.message)
  } finally {
    saving.value = false
  }
}

// 删除实例
async function handleDelete(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除实例 ${row.name} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await instanceApi.deleteInstance(row.id)
        MessagePlugin.success('删除成功')
        loadInstances()
        loadSummary()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 编辑集群
function handleEditCluster(row) {
  editingCluster.value = row
  Object.assign(clusterForm, {
    name: row.name,
    code: row.code,
    cluster_type: row.cluster_type,
    description: row.description,
    status: row.status,
  })
  showClusterDialog.value = true
}

// 保存集群
async function handleSaveCluster() {
  try {
    await clusterFormRef.value.validate()
  } catch (e) {
    return
  }

  saving.value = true
  try {
    if (editingCluster.value?.id) {
      await instanceApi.updateCluster(editingCluster.value.id, clusterForm)
      MessagePlugin.success('更新成功')
    } else {
      await instanceApi.createCluster(clusterForm)
      MessagePlugin.success('添加成功')
    }
    showClusterDialog.value = false
    loadClusters()
    loadClusterOptions()
  } catch (e) {
    MessagePlugin.error((editingCluster.value?.id ? '更新' : '添加') + '失败')
  } finally {
    saving.value = false
  }
}

// 删除集群
async function handleDeleteCluster(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除集群 ${row.name} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await instanceApi.deleteCluster(row.id)
        MessagePlugin.success('删除成功')
        loadClusters()
        loadClusterOptions()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 编辑部门
function handleEditDepartment(row) {
  editingDepartment.value = row
  Object.assign(departmentForm, {
    name: row.name,
    code: row.code,
    parent: row.parent,
    description: row.description,
    status: row.status,
  })
  showDepartmentDialog.value = true
}

// 保存部门
async function handleSaveDepartment() {
  try {
    await departmentFormRef.value.validate()
  } catch (e) {
    return
  }

  saving.value = true
  try {
    if (editingDepartment.value?.id) {
      await instanceApi.updateDepartment(editingDepartment.value.id, departmentForm)
      MessagePlugin.success('更新成功')
    } else {
      await instanceApi.createDepartment(departmentForm)
      MessagePlugin.success('添加成功')
    }
    showDepartmentDialog.value = false
    loadDepartments()
    loadDepartmentOptions()
  } catch (e) {
    MessagePlugin.error((editingDepartment.value?.id ? '更新' : '添加') + '失败')
  } finally {
    saving.value = false
  }
}

// 删除部门
async function handleDeleteDepartment(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除部门 ${row.name} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await instanceApi.deleteDepartment(row.id)
        MessagePlugin.success('删除成功')
        loadDepartments()
        loadDepartmentOptions()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 保存账号
async function handleSaveAccount() {
  try {
    await accountFormRef.value.validate()
  } catch (e) {
    return
  }

  saving.value = true
  try {
    const data = { ...accountForm }
    if (!data.password) delete data.password
    await instanceApi.createAccount(data)
    MessagePlugin.success('添加成功')
    showAccountDialog.value = false
    Object.assign(accountForm, {
      instance_id: null,
      username: '',
      password: '',
      rotation_interval_hours: 12,
      description: '',
    })
    loadAccounts()
  } catch (e) {
    MessagePlugin.error('添加失败: ' + e.message)
  } finally {
    saving.value = false
  }
}

// 删除账号
async function handleDeleteAccount(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除账号 ${row.username} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await instanceApi.deleteAccount(row.id)
        MessagePlugin.success('删除成功')
        loadAccounts()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 查看密码
async function handleGetPassword(row) {
  try {
    const res = await instanceApi.getAccountPassword(row.id)
    passwordInfo.username = res.username
    passwordInfo.password = res.password
    showPassword.value = false
    showPasswordDialog.value = true
  } catch (e) {
    MessagePlugin.error('获取密码失败: ' + e.message)
  }
}

// 复制密码
function copyPassword() {
  navigator.clipboard.writeText(passwordInfo.password)
  MessagePlugin.success('密码已复制到剪贴板')
}

// 轮换密码
async function handleRotatePassword(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认轮换',
    body: `确定要轮换账号 ${row.username} 的密码吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        const res = await instanceApi.rotateAccountPassword(row.id)
        MessagePlugin.success('密码轮换成功')
        passwordInfo.username = res.username
        passwordInfo.password = res.password
        showPassword.value = true
        showPasswordDialog.value = true
        loadAccounts()
      } catch (e) {
        MessagePlugin.error('轮换失败: ' + e.message)
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 时间格式化：把 ISO 时间串压成 'YYYY-MM-DD HH:mm:ss'，避免在列宽内换行撑高行高
function formatDateTime(s) {
  if (!s) return '-'
  const d = new Date(s)
  if (Number.isNaN(d.getTime())) return s
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

// 状态映射
function getStatusTheme(status) {
  const map = { online: 'success', offline: 'warning', maintenance: 'primary', error: 'danger' }
  return map[status] || 'default'
}

function getStatusText(status) {
  const map = { online: '在线', offline: '离线', maintenance: '维护', error: '故障' }
  return map[status] || status
}

// 监听标签页变化
function handleTabChange(value) {
  if (value === 'accounts') loadAccounts()
  if (value === 'clusters') loadClusters()
  if (value === 'departments') loadDepartments()
  if (value === 'probe-logs') loadProbeLogs()
}

onMounted(() => {
  loadInstances()
  loadSummary()
  loadClusterOptions()
  loadDepartmentOptions()
})
</script>

<style scoped lang="scss">
.instance-management {
  padding: 16px;
  background: #f1f5f9;
  min-height: 100%;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 12px 16px;
  border-radius: 6px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.stats-row {
  margin-bottom: 16px;

  .stat-card {
    text-align: center;
    padding: 8px 0;

    .stat-value {
      font-size: 28px;
      font-weight: 600;
      margin-bottom: 4px;

      &.danger {
        color: #e34d59;
      }

      &.warning {
        color: #ed7b2f;
      }

      &.primary {
        color: #0052d9;
      }

      &.success {
        color: #00a870;
      }
    }

    .stat-label {
      font-size: 13px;
      color: #666;
    }
  }
}

.instance-name {
  font-weight: 500;
}

.host-text {
  font-family: monospace;
  color: #666;
}

.username-text {
  font-family: monospace;
}

.form-tip {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.mt-4 {
  margin-top: 16px;
}

.mb-4 {
  margin-bottom: 16px;
}
</style>
