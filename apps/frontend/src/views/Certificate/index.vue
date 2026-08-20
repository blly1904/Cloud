<template>
  <div class="certificate-management">
    <t-tabs v-model="activeTab" @change="handleTabChange">
      <!-- SSL证书标签页 -->
      <t-tab-panel value="certificates" label="SSL证书">
        <!-- 工具栏 -->
        <div class="toolbar">
          <t-space>
            <t-button @click="loadCertificates">刷新状态</t-button>
            <t-button theme="primary" @click="showImportDialog = true">导入证书</t-button>
          </t-space>
          <t-space>
            <t-input
              v-model="searchKeyword"
              placeholder="搜索域名/序列号"
              clearable
              style="width: 200px"
              @enter="handleSearch"
            />
            <t-select
              v-model="filterBusinessLine"
              placeholder="按业务线筛选"
              clearable
              :options="businessLineOptions"
              style="width: 150px"
            />
            <t-select
              v-model="filterExpiry"
              placeholder="按过期筛选"
              clearable
              :options="expiryOptions"
              style="width: 150px"
            />
          </t-space>
        </div>

        <!-- 统计卡片 -->
        <t-row :gutter="16" class="stats-row">
          <t-col :span="3">
            <t-card hover @click="filterExpiry = 'tier7'">
              <div class="stat-card">
                <div class="stat-value danger">{{ stats.tier7 }}</div>
                <div class="stat-label">&lt;7天过期</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover @click="filterExpiry = 'tier30'">
              <div class="stat-card">
                <div class="stat-value warning">{{ stats.tier30 }}</div>
                <div class="stat-label">&lt;30天过期</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover @click="filterExpiry = 'tier90'">
              <div class="stat-card">
                <div class="stat-value primary">{{ stats.tier90 }}</div>
                <div class="stat-label">&lt;90天过期</div>
              </div>
            </t-card>
          </t-col>
          <t-col :span="3">
            <t-card hover @click="filterExpiry = ''">
              <div class="stat-card">
                <div class="stat-value success">{{ stats.total }}</div>
                <div class="stat-label">证书总数</div>
              </div>
            </t-card>
          </t-col>
        </t-row>

        <!-- 证书列表 -->
        <t-table
          :data="certificates"
          :columns="columns"
          :pagination="pagination"
          :loading="loading"
          row-key="id"
          hover
          stripe
          class="mt-4"
        >
          <template #domain="{ row }">
            <div class="domain-cell">
              <span class="domain-name">{{ row.domain_name }}</span>
              <t-tag size="small" variant="light">{{ row.business_line_name }}</t-tag>
            </div>
          </template>

          <template #cert_type="{ row }">
            <t-tag size="small">{{ certTypeMap[row.cert_type] || row.cert_type }}</t-tag>
          </template>

          <template #issuer="{ row }">
            <span class="issuer-text" :title="row.issuer">{{ formatIssuer(row.issuer) }}</span>
          </template>

          <template #days_until_expiry="{ row }">
            <span :class="getExpiryClass(row.days_until_expiry)">
              {{ row.days_until_expiry }} 天
            </span>
          </template>

          <template #not_after="{ row }">
            <span :class="getExpiryClass(row.days_until_expiry)">
              {{ row.not_after?.split('T')[0] }}
            </span>
          </template>

          <template #status="{ row }">
            <t-tag :theme="getStatusTheme(row.status)">
              {{ getStatusText(row.status) }}
            </t-tag>
          </template>

          <template #auto_renew="{ row }">
            <t-tag v-if="row.auto_renew" theme="success" size="small">自动续签</t-tag>
            <span v-else>-</span>
          </template>

          <template #last_verify_result="{ row }">
            <t-tag
              v-if="row.last_verify_result === 'valid'"
              theme="success"
              size="small"
            >有效</t-tag>
            <t-tag
              v-else-if="row.last_verify_result === 'invalid'"
              theme="danger"
              size="small"
            >异常</t-tag>
            <span v-else class="text-muted">未检测</span>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleCheck(row)">检测</t-link>
              <t-link theme="primary" @click="handleViewDetail(row)">详情</t-link>
              <t-link theme="danger" @click="handleDelete(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 域名管理标签页 -->
      <t-tab-panel value="domains" label="域名管理">
        <div class="toolbar">
          <t-space>
            <t-button theme="primary" @click="showDomainDialog = true">添加域名</t-button>
          </t-space>
          <t-space>
            <t-input
              v-model="domainSearch"
              placeholder="搜索域名"
              clearable
              style="width: 200px"
              @enter="loadDomains"
            />
            <t-select
              v-model="domainFilterLine"
              placeholder="按业务线筛选"
              clearable
              :options="businessLineOptions"
              style="width: 150px"
            />
          </t-space>
        </div>

        <t-table
          :data="domains"
          :columns="domainColumns"
          :loading="domainLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
        >
          <template #business_line_name="{ row }">
            <t-tag variant="light">{{ row.business_line_name }}</t-tag>
          </template>

          <template #domain_type="{ row }">
            <t-tag size="small">{{ domainTypeMap[row.domain_type] || row.domain_type }}</t-tag>
          </template>

          <template #is_https_enabled="{ row }">
            <t-tag v-if="row.is_https_enabled" theme="success" size="small">是</t-tag>
            <t-tag v-else theme="default" size="small">否</t-tag>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleEditDomain(row)">编辑</t-link>
              <t-link theme="danger" @click="handleDeleteDomain(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 业务线管理标签页 -->
      <t-tab-panel value="business-lines" label="业务线">
        <div class="toolbar">
          <t-space>
            <t-button theme="primary" @click="showBusinessLineDialog = true">添加业务线</t-button>
          </t-space>
        </div>

        <t-table
          :data="businessLines"
          :columns="businessLineColumns"
          :loading="businessLineLoading"
          row-key="id"
          hover
          stripe
          class="mt-4"
        >
          <template #status="{ row }">
            <t-tag :theme="row.status === 'active' ? 'success' : 'default'">
              {{ row.status === 'active' ? '启用' : '禁用' }}
            </t-tag>
          </template>

          <template #operations="{ row }">
            <t-space>
              <t-link theme="primary" @click="handleEditBusinessLine(row)">编辑</t-link>
              <t-link theme="danger" @click="handleDeleteBusinessLine(row)">删除</t-link>
            </t-space>
          </template>
        </t-table>
      </t-tab-panel>

      <!-- 统计报表标签页 -->
      <t-tab-panel value="stats" label="统计报表">
        <t-row :gutter="16" class="mt-4">
          <t-col :span="24">
            <t-card title="证书过期统计">
              <div class="stats-table">
                <t-table :data="statsData" :columns="statsColumns" row-key="id" hover>
                  <template #stat_date="{ row }">
                    {{ row.stat_date }}
                  </template>
                </t-table>
              </div>
            </t-card>
          </t-col>
        </t-row>
      </t-tab-panel>
    </t-tabs>

    <!-- 导入证书对话框 -->
    <t-dialog
      v-model:visible="showImportDialog"
      header="导入SSL证书"
      :close-on-overlay-click="false"
      width="600px"
      :confirm-on-enter="true"
    >
      <t-form :data="importForm" :rules="importRules" ref="importFormRef">
        <t-form-item label="选择域名" name="domain_id">
          <t-select v-model="importForm.domain_id" :options="domainOptions" placeholder="请选择域名" :value-type="'number'" />
        </t-form-item>
        <t-form-item label="证书类型" name="cert_type">
          <t-radio-group v-model="importForm.cert_type">
            <t-radio value="single">单域名</t-radio>
            <t-radio value="multi">多域名</t-radio>
            <t-radio value="wildcard">通配符</t-radio>
          </t-radio-group>
        </t-form-item>
        <t-form-item label="证书文件" name="cert_file">
          <t-upload
            v-model:files="certFileList"
            accept=".pem,.crt,.cer"
            :max="1"
            theme="file-input"
            :request-method="localUpload"
            @change="handleCertChange"
          >
            <t-button variant="outline">选择证书文件 (.pem/.crt/.cer)</t-button>
          </t-upload>
        </t-form-item>
        <t-form-item label="私钥文件" name="private_key_file">
          <t-upload
            v-model:files="keyFileList"
            accept=".key"
            :max="1"
            theme="file-input"
            :request-method="localUpload"
            @change="handleKeyChange"
          >
            <t-button variant="outline">选择私钥文件 (.key)</t-button>
          </t-upload>
        </t-form-item>
        <t-form-item label="自动续签">
          <t-switch v-model="importForm.auto_renew" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showImportDialog = false">取消</t-button>
        <t-button theme="primary" :loading="importing" @click="handleImport">导入</t-button>
      </template>
    </t-dialog>

    <!-- 证书详情对话框 -->
    <t-dialog
      v-model:visible="showDetailDialog"
      header="证书详情"
      width="700px"
    >
      <t-descriptions :data="detailData" :column="2" bordered>
        <t-descriptions-item label="域名">{{ currentCert?.domain_name }}</t-descriptions-item>
        <t-descriptions-item label="业务线">{{ currentCert?.business_line_name }}</t-descriptions-item>
        <t-descriptions-item label="证书类型">{{ certTypeMap[currentCert?.cert_type] }}</t-descriptions-item>
        <t-descriptions-item label="颁发机构">{{ currentCert?.issuer }}</t-descriptions-item>
        <t-descriptions-item label="序列号">{{ currentCert?.cert_serial }}</t-descriptions-item>
        <t-descriptions-item label="生效时间">{{ currentCert?.not_before?.split('T')[0] }}</t-descriptions-item>
        <t-descriptions-item label="过期时间">{{ currentCert?.not_after?.split('T')[0] }}</t-descriptions-item>
        <t-descriptions-item label="剩余天数">{{ currentCert?.days_until_expiry }} 天</t-descriptions-item>
        <t-descriptions-item label="自动续签">{{ currentCert?.auto_renew ? '是' : '否' }}</t-descriptions-item>
        <t-descriptions-item label="状态">
          <t-tag :theme="getStatusTheme(currentCert?.status)">
            {{ getStatusText(currentCert?.status) }}
          </t-tag>
        </t-descriptions-item>
        <t-descriptions-item label="最后验证时间" :span="2">
          {{ currentCert?.last_verify_time?.split('T')[0] || '从未验证' }}
        </t-descriptions-item>
        <t-descriptions-item label="备用域名" :span="2">
          <t-space v-if="currentCert?.subject_alternate_names?.length">
            <t-tag v-for="san in currentCert.subject_alternate_names" :key="san" size="small">
              {{ san }}
            </t-tag>
          </t-space>
          <span v-else>-</span>
        </t-descriptions-item>
      </t-descriptions>
      <template #footer>
        <t-button theme="primary" @click="handleCheck(currentCert)">立即检测</t-button>
        <t-button @click="showDetailDialog = false">关闭</t-button>
      </template>
    </t-dialog>

    <!-- 检测结果对话框 -->
    <t-dialog
      v-model:visible="showCheckDialog"
      header="证书检测结果"
      width="600px"
    >
      <t-alert :theme="getCheckAlertTheme()" class="mb-4">
        {{ getCheckResultText() }}
      </t-alert>
      <t-descriptions :column="1" bordered>
        <t-descriptions-item label="域名">{{ checkResult.domain }}</t-descriptions-item>
        <t-descriptions-item label="端口">{{ checkResult.port }}</t-descriptions-item>
        <t-descriptions-item label="是否可达">{{ checkResult.reachable ? '是' : '否' }}</t-descriptions-item>
        <t-descriptions-item label="证书链可信">
          <t-tag v-if="checkResult.chain_valid === true" theme="success">可信</t-tag>
          <t-tag v-else-if="checkResult.chain_valid === false" theme="danger">不可信</t-tag>
          <span v-else>-</span>
        </t-descriptions-item>
        <t-descriptions-item label="证书是否有效">{{ checkResult.valid ? '是' : '否' }}</t-descriptions-item>
        <t-descriptions-item label="剩余天数">{{ checkResult.days_until_expiry }} 天</t-descriptions-item>
        <t-descriptions-item label="颁发机构">{{ checkResult.issuer || '-' }}</t-descriptions-item>
        <t-descriptions-item label="证书主体">{{ checkResult.subject || '-' }}</t-descriptions-item>
        <t-descriptions-item label="序列号">{{ checkResult.serial_number || '-' }}</t-descriptions-item>
        <t-descriptions-item label="生效时间">{{ checkResult.not_before || '-' }}</t-descriptions-item>
        <t-descriptions-item label="远端过期时间">{{ checkResult.not_after || '-' }}</t-descriptions-item>
        <t-descriptions-item label="库内过期时间">{{ checkResult.db_not_after || '-' }}</t-descriptions-item>
        <t-descriptions-item label="库内 vs 远端">
          <t-tag v-if="checkResult.db_remote_match === true" theme="success">一致</t-tag>
          <t-tag v-else-if="checkResult.db_remote_match === false" theme="danger">不一致（疑似证书被更换）</t-tag>
          <span v-else>-</span>
        </t-descriptions-item>
        <t-descriptions-item v-if="checkResult.san?.length" label="SAN 列表">
          <t-space>
            <t-tag v-for="san in checkResult.san" :key="san" size="small">{{ san }}</t-tag>
          </t-space>
        </t-descriptions-item>
        <t-descriptions-item label="错误信息" v-if="checkResult.error">
          <t-tag theme="danger">{{ checkResult.error }}</t-tag>
        </t-descriptions-item>
      </t-descriptions>
      <template #footer>
        <t-button @click="showCheckDialog = false">关闭</t-button>
      </template>
    </t-dialog>

    <!-- 添加/编辑域名对话框 -->
    <t-dialog
      v-model:visible="showDomainDialog"
      :header="editingDomain?.id ? '编辑域名' : '添加域名'"
      width="500px"
    >
      <t-form :data="domainForm" :rules="domainRules" ref="domainFormRef">
        <t-form-item label="域名" name="domain">
          <t-input v-model="domainForm.domain" placeholder="example.com" />
        </t-form-item>
        <t-form-item label="业务线" name="business_line">
          <t-select v-model="domainForm.business_line" :options="businessLineOptions" placeholder="请选择业务线" />
        </t-form-item>
        <t-form-item label="域名类型" name="domain_type">
          <t-select v-model="domainForm.domain_type" :options="domainTypeOptions" />
        </t-form-item>
        <t-form-item label="启用HTTPS">
          <t-switch v-model="domainForm.is_https_enabled" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="domainForm.description" placeholder="描述信息" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showDomainDialog = false">取消</t-button>
        <t-button theme="primary" @click="handleSaveDomain">保存</t-button>
      </template>
    </t-dialog>

    <!-- 添加/编辑业务线对话框 -->
    <t-dialog
      v-model:visible="showBusinessLineDialog"
      :header="editingBusinessLine?.id ? '编辑业务线' : '添加业务线'"
      width="500px"
    >
      <t-form :data="businessLineForm" :rules="businessLineRules" ref="businessLineFormRef">
        <t-form-item label="业务线名称" name="name">
          <t-input v-model="businessLineForm.name" placeholder="运营业务线" />
        </t-form-item>
        <t-form-item label="业务线代码" name="code">
          <t-input v-model="businessLineForm.code" placeholder="operation" />
        </t-form-item>
        <t-form-item label="描述" name="description">
          <t-textarea v-model="businessLineForm.description" placeholder="描述信息" />
        </t-form-item>
        <t-form-item label="状态">
          <t-switch v-model="businessLineForm.status" :custom-value="['active', 'inactive']" />
        </t-form-item>
      </t-form>
      <template #footer>
        <t-button @click="showBusinessLineDialog = false">取消</t-button>
        <t-button theme="primary" @click="handleSaveBusinessLine">保存</t-button>
      </template>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, inject, watch } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { certificateApi } from '@/api/certificate'

const activeTab = ref('certificates')

// 面包屑联动：把当前 Tab 名称注入到 MainLayout，用于面包屑第三级渲染
const setSubTabName = inject('setSubTabName', () => {})
const tabLabelMap = {
  certificates: 'SSL证书',
  domains: '域名管理',
  'business-lines': '业务线',
  stats: '统计报表',
}
watch(activeTab, (tab) => {
  setSubTabName('certificate', tabLabelMap[tab] || '')
}, { immediate: true })

// 统计数据
const stats = reactive({
  tier7: 0,
  tier30: 0,
  tier90: 0,
  total: 0,
})

// 证书列表相关
const certificates = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const filterBusinessLine = ref(null)
const filterExpiry = ref(null)
const pagination = reactive({
  current: 1,
  pageSize: 10,
  total: 0,
})

// 业务线相关
const businessLines = ref([])
const businessLineLoading = ref(false)
const businessLineOptions = computed(() =>
  businessLines.value.map(bl => ({ label: bl.name, value: bl.id }))
)

// 域名相关
const domains = ref([])
const domainLoading = ref(false)
const domainSearch = ref('')
const domainFilterLine = ref(null)
const domainOptions = computed(() =>
  domains.value.map(d => ({ label: d.domain, value: d.id }))
)

// 统计相关
const statsData = ref([])
const statsLoading = ref(false)

// 映射
const certTypeMap = {
  single: '单域名',
  multi: '多域名',
  wildcard: '通配符',
}

const domainTypeMap = {
  primary: '主域名',
  subdomain: '子域名',
  wildcard: '泛域名',
}

const expiryOptions = [
  { label: '<7天过期', value: 'tier7' },
  { label: '<30天过期', value: 'tier30' },
  { label: '<90天过期', value: 'tier90' },
]

const domainTypeOptions = [
  { label: '主域名', value: 'primary' },
  { label: '子域名', value: 'subdomain' },
  { label: '泛域名', value: 'wildcard' },
]

// 表格列定义
const columns = [
  { colKey: 'domain', title: '域名', width: 220 },
  { colKey: 'cert_type', title: '类型', width: 100 },
  { colKey: 'issuer', title: '颁发机构', width: 150, ellipsis: true },
  { colKey: 'not_after', title: '过期时间', width: 120 },
  { colKey: 'days_until_expiry', title: '剩余', width: 80 },
  { colKey: 'last_verify_result', title: '校验', width: 90 },
  { colKey: 'auto_renew', title: '自动续签', width: 100 },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'operations', title: '操作', width: 150, fixed: 'right' },
]

const domainColumns = [
  { colKey: 'domain', title: '域名', width: 200 },
  { colKey: 'business_line_name', title: '业务线', width: 120 },
  { colKey: 'domain_type', title: '类型', width: 100 },
  { colKey: 'is_https_enabled', title: 'HTTPS', width: 80 },
  { colKey: 'last_check_time', title: '最后检测', width: 120 },
  { colKey: 'operations', title: '操作', width: 120, fixed: 'right' },
]

const businessLineColumns = [
  { colKey: 'name', title: '名称', width: 150 },
  { colKey: 'code', title: '代码', width: 120 },
  { colKey: 'description', title: '描述', ellipsis: true },
  { colKey: 'status', title: '状态', width: 80 },
  { colKey: 'operations', title: '操作', width: 120, fixed: 'right' },
]

const statsColumns = [
  { colKey: 'business_line_name', title: '业务线', width: 150 },
  { colKey: 'stat_date', title: '统计日期', width: 120 },
  { colKey: 'tier_7_count', title: '<7天', width: 80 },
  { colKey: 'tier_30_count', title: '<30天', width: 80 },
  { colKey: 'tier_90_count', title: '<90天', width: 80 },
  { colKey: 'tier_other_count', title: '其他', width: 80 },
  { colKey: 'total_count', title: '总计', width: 80 },
]

// 导入证书相关
const showImportDialog = ref(false)
const importing = ref(false)
const importFormRef = ref()
const importForm = reactive({
  domain_id: null,
  cert_type: 'single',
  cert_file: null,
  private_key_file: null,
  auto_renew: false,
})
const certFileList = ref([])
const keyFileList = ref([])

const importRules = {
  domain_id: [{ required: true, message: '请选择域名', type: 'error' }],
  cert_file: [{ required: true, message: '请上传证书文件', type: 'error' }],
  private_key_file: [{ required: true, message: '请上传私钥文件', type: 'error' }],
}

// 详情相关
const showDetailDialog = ref(false)
const currentCert = ref(null)
const detailData = computed(() => {
  if (!currentCert.value) return []
  return []
})

// 检测相关
const showCheckDialog = ref(false)
const checkResult = reactive({
  domain: '',
  port: 443,
  reachable: false,
  valid: false,
  chain_valid: null,
  days_until_expiry: null,
  issuer: null,
  serial_number: null,
  subject: null,
  san: null,
  not_before: null,
  not_after: null,
  db_not_after: null,
  db_remote_match: null,
  error: null,
})

// 域名表单相关
const showDomainDialog = ref(false)
const editingDomain = ref(null)
const domainFormRef = ref()
const domainForm = reactive({
  domain: '',
  business_line: null,
  domain_type: 'primary',
  is_https_enabled: true,
  description: '',
})

const domainRules = {
  domain: [{ required: true, message: '请输入域名', type: 'error' }],
  business_line: [{ required: true, message: '请选择业务线', type: 'error' }],
}

// 业务线表单相关
const showBusinessLineDialog = ref(false)
const editingBusinessLine = ref(null)
const businessLineFormRef = ref()
const businessLineForm = reactive({
  name: '',
  code: '',
  description: '',
  status: 'active',
})

const businessLineRules = {
  name: [{ required: true, message: '请输入业务线名称', type: 'error' }],
  code: [{ required: true, message: '请输入业务线代码', type: 'error' }],
}

// 加载证书列表
async function loadCertificates() {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
    }
    if (searchKeyword.value) params.search = searchKeyword.value
    if (filterBusinessLine.value) params.business_line = filterBusinessLine.value

    const res = await certificateApi.listCertificates(params)
    certificates.value = res.results || res
    pagination.total = res.count || certificates.value.length
  } catch (e) {
    MessagePlugin.error('加载证书列表失败')
  } finally {
    loading.value = false
  }
}

// 加载统计数据
async function loadStats() {
  try {
    // 简单统计
    const res = await certificateApi.listCertificates({ page_size: 1000 })
    const certs = res.results || res

    stats.tier7 = certs.filter(c => c.days_until_expiry < 7).length
    stats.tier30 = certs.filter(c => c.days_until_expiry >= 7 && c.days_until_expiry < 30).length
    stats.tier90 = certs.filter(c => c.days_until_expiry >= 30 && c.days_until_expiry < 90).length
    stats.total = certs.length
  } catch (e) {
    console.error('加载统计数据失败', e)
  }
}

// 加载业务线
async function loadBusinessLines() {
  businessLineLoading.value = true
  try {
    const res = await certificateApi.listBusinessLines()
    businessLines.value = res.results || res
  } catch (e) {
    MessagePlugin.error('加载业务线失败')
  } finally {
    businessLineLoading.value = false
  }
}

// 加载域名
async function loadDomains() {
  domainLoading.value = true
  try {
    const params = {}
    if (domainSearch.value) params.search = domainSearch.value
    if (domainFilterLine.value) params.business_line = domainFilterLine.value

    const res = await certificateApi.listDomains(params)
    domains.value = res.results || res
  } catch (e) {
    MessagePlugin.error('加载域名列表失败')
  } finally {
    domainLoading.value = false
  }
}

// 加载统计报表
async function loadStatsData() {
  statsLoading.value = true
  try {
    const res = await certificateApi.listStats()
    statsData.value = res.results || res
  } catch (e) {
    MessagePlugin.error('加载统计数据失败')
  } finally {
    statsLoading.value = false
  }
}

// 上传处理
function handleCertChange(files) {
  certFileList.value = files
  importForm.cert_file = files.length > 0 ? files[0] : null
}

function handleKeyChange(files) {
  keyFileList.value = files
  importForm.private_key_file = files.length > 0 ? files[0] : null
}

// 本地上传方法（用于 TDesign Upload 组件）
function localUpload(file) {
  return new Promise((resolve) => {
    resolve({
      status: 'success',
      response: { file },
    })
  })
}

// 导入证书
async function handleImport() {
  // 调试日志
  console.log('certFileList:', certFileList.value)
  console.log('keyFileList:', keyFileList.value)

  try {
    await importFormRef.value.validate()
  } catch (e) {
    console.log('表单验证失败:', e)
    return
  }

  const certFile = certFileList.value?.[0]?.rawFile || certFileList.value?.[0]?.raw
  const keyFile = keyFileList.value?.[0]?.rawFile || keyFileList.value?.[0]?.raw
  console.log('certFile:', certFile)
  console.log('keyFile:', keyFile)

  if (!certFile || !keyFile) {
    MessagePlugin.warning('请上传证书文件和私钥文件')
    return
  }

  importing.value = true
  try {
    await certificateApi.createCertificate({
      ...importForm,
      domain_id: Number(importForm.domain_id),
      cert_file: certFile,
      private_key_file: keyFile,
    })
    MessagePlugin.success('证书导入成功')
    showImportDialog.value = false
    certFileList.value = []
    keyFileList.value = []
    Object.assign(importForm, {
      domain_id: null,
      cert_type: 'single',
      cert_file: null,
      private_key_file: null,
      auto_renew: false,
    })
    loadCertificates()
    loadStats()
  } catch (e) {
    MessagePlugin.error('导入失败: ' + (e.message || '未知错误'))
  } finally {
    importing.value = false
  }
}

// 检测证书
async function handleCheck(row) {
  showCheckDialog.value = true
  Object.assign(checkResult, {
    domain: row.domain_name || row.domain?.domain,
    port: 443,
    reachable: false,
    valid: false,
    chain_valid: null,
    days_until_expiry: null,
    issuer: null,
    serial_number: null,
    subject: null,
    san: null,
    not_before: null,
    not_after: null,
    db_not_after: null,
    db_remote_match: null,
    error: null,
  })

  try {
    const res = await certificateApi.checkCertificate(row.domain_name || row.domain?.domain)
    Object.assign(checkResult, res)
  } catch (e) {
    MessagePlugin.error('检测失败: ' + e.message)
  }
}

function getCheckResultText() {
  if (!checkResult.reachable) return '证书不可达'
  if (checkResult.chain_valid === false) return '证书链校验失败 — 服务端证书不可信或主机名不匹配'
  if (checkResult.db_remote_match === false) return '警告：远端证书与库内记录不一致，疑似证书被更换'
  if (!checkResult.valid) return '证书无效或已过期'
  return '证书有效'
}

function getCheckAlertTheme() {
  if (!checkResult.reachable) return 'danger'
  if (checkResult.chain_valid === false) return 'danger'
  if (checkResult.db_remote_match === false) return 'warning'
  if (!checkResult.valid) return 'warning'
  return 'success'
}

// 查看详情
function handleViewDetail(row) {
  currentCert.value = row
  showDetailDialog.value = true
}

// 删除证书
async function handleDelete(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除证书 ${row.domain_name} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await certificateApi.deleteCertificate(row.id)
        MessagePlugin.success('删除成功')
        loadCertificates()
        loadStats()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 搜索
function handleSearch() {
  pagination.current = 1
  loadCertificates()
}

// 格式化颁发机构
function formatIssuer(issuer) {
  if (!issuer) return '-'
  // 简化显示，只取CN部分
  const match = issuer.match(/CN=([^,]+)/)
  return match ? match[1] : issuer.substring(0, 30)
}

// 过期样式
function getExpiryClass(days) {
  if (days < 0) return 'expiry-danger'
  if (days < 7) return 'expiry-danger'
  if (days < 30) return 'expiry-warning'
  if (days < 90) return 'expiry-primary'
  return 'expiry-success'
}

function getStatusTheme(status) {
  const map = { active: 'success', inactive: 'default', expired: 'danger' }
  return map[status] || 'default'
}

function getStatusText(status) {
  const map = { active: '正常', inactive: '禁用', expired: '过期' }
  return map[status] || status
}

// 域名操作
function handleEditDomain(row) {
  editingDomain.value = row
  Object.assign(domainForm, {
    domain: row.domain,
    business_line: row.business_line,
    domain_type: row.domain_type,
    is_https_enabled: row.is_https_enabled,
    description: row.description,
  })
  showDomainDialog.value = true
}

async function handleSaveDomain() {
  try {
    await domainFormRef.value.validate()
  } catch (e) {
    return
  }

  try {
    if (editingDomain.value?.id) {
      await certificateApi.updateDomain(editingDomain.value.id, domainForm)
      MessagePlugin.success('更新成功')
    } else {
      await certificateApi.createDomain(domainForm)
      MessagePlugin.success('添加成功')
    }
    showDomainDialog.value = false
    loadDomains()
  } catch (e) {
    MessagePlugin.error((editingDomain.value?.id ? '更新' : '添加') + '失败')
  }
}

async function handleDeleteDomain(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除域名 ${row.domain} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await certificateApi.deleteDomain(row.id)
        MessagePlugin.success('删除成功')
        loadDomains()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 业务线操作
function handleEditBusinessLine(row) {
  editingBusinessLine.value = row
  Object.assign(businessLineForm, {
    name: row.name,
    code: row.code,
    description: row.description,
    status: row.status,
  })
  showBusinessLineDialog.value = true
}

async function handleSaveBusinessLine() {
  try {
    await businessLineFormRef.value.validate()
  } catch (e) {
    return
  }

  try {
    if (editingBusinessLine.value?.id) {
      await certificateApi.updateBusinessLine(editingBusinessLine.value.id, businessLineForm)
      MessagePlugin.success('更新成功')
    } else {
      await certificateApi.createBusinessLine(businessLineForm)
      MessagePlugin.success('添加成功')
    }
    showBusinessLineDialog.value = false
    loadBusinessLines()
  } catch (e) {
    MessagePlugin.error((editingBusinessLine.value?.id ? '更新' : '添加') + '失败')
  }
}

async function handleDeleteBusinessLine(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认删除',
    body: `确定要删除业务线 ${row.name} 吗？`,
    theme: 'warning',
    onConfirm: async () => {
      try {
        await certificateApi.deleteBusinessLine(row.id)
        MessagePlugin.success('删除成功')
        loadBusinessLines()
      } catch (e) {
        MessagePlugin.error('删除失败')
      } finally {
        dialog.destroy()
      }
    }
  })
}

// 监听标签页变化
function handleTabChange(value) {
  if (value === 'domains') loadDomains()
  if (value === 'business-lines') loadBusinessLines()
  if (value === 'stats') loadStatsData()
}

onMounted(() => {
  loadCertificates()
  loadStats()
  loadBusinessLines()
  loadDomains()
})
</script>

<style scoped lang="scss">
.certificate-management {
  padding: 16px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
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

.domain-cell {
  display: flex;
  align-items: center;
  gap: 8px;

  .domain-name {
    font-weight: 500;
  }
}

.issuer-text {
  display: inline-block;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.expiry-danger {
  color: #e34d59;
  font-weight: 500;
}

.expiry-warning {
  color: #ed7b2f;
}

.expiry-primary {
  color: #0052d9;
}

.expiry-success {
  color: #00a870;
}

.text-muted {
  color: #999;
  font-size: 12px;
}

.mt-4 {
  margin-top: 16px;
}

.stats-table {
  margin-top: 16px;
}
</style>
