<template>
  <div class="scheduled-task-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>定时任务管理</h2>
      <t-space>
        <t-button theme="default" variant="outline" @click="handleRefresh">
          <template #icon><RefreshIcon /></template>
          刷新
        </t-button>
        <t-button v-if="canCreate" theme="primary" @click="handleAdd">
          <template #icon><AddIcon /></template>
          新增任务
        </t-button>
      </t-space>
    </div>

    <!-- 筛选区域 -->
    <div class="filter-section">
      <t-space>
        <t-input
          v-model="searchForm.search"
          placeholder="任务名称 / task_key"
          clearable
          style="width: 220px"
          @enter="handleSearch"
        />
        <t-select
          v-model="searchForm.is_enabled"
          placeholder="状态"
          clearable
          style="width: 120px"
          :options="enabledOptions"
          @change="handleSearch"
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
      <t-tabs v-model="activeTab" @change="handleTabChange">
        <t-tab-panel value="active" label="任务列表" />
        <t-tab-panel value="deleted" :value="'deleted'">
            <template #label>
              <span>已删除</span>
              <t-badge v-if="deletedCount > 0" :count="deletedCount" :max="99" :offset="[8, -4]" />
            </template>
          </t-tab-panel>
        </t-tabs>

        <!-- 正常任务列表 -->
        <div v-if="activeTab === 'active'">
          <t-table
            :data="tableData"
            :columns="columns"
            :loading="loading"
            :pagination="pagination"
            row-key="id"
            @page-change="handlePageChange"
          >
            <!-- 序号 -->
            <template #row-index="{ rowIndex }">
              {{ (pagination.current - 1) * pagination.pageSize + rowIndex + 1 }}
            </template>

            <!-- 任务名称 -->
            <template #name="{ row }">
              <div>
                <div class="task-name">{{ row.name }}</div>
                <div class="task-key">{{ row.task_key }}</div>
              </div>
            </template>

            <!-- 调度规则 -->
            <template #schedule="{ row }">
              <div v-if="row.interval_seconds && row.interval_seconds > 0">
                <t-tag theme="default" variant="light" size="small">间隔</t-tag>
                <span>{{ formatInterval(row.interval_seconds) }}</span>
              </div>
              <div v-else-if="row.cron_expression">
                <t-tag theme="default" variant="light" size="small">Cron</t-tag>
                <code class="cron-text">{{ row.cron_expression }}</code>
              </div>
              <span v-else class="text-muted">未配置</span>
            </template>

            <!-- 调度方式 -->
            <template #schedule_mode="{ row }">
              <t-tag
                v-if="row.schedule_mode_badge"
                :theme="row.schedule_mode_badge.theme"
                variant="light"
                size="small"
              >
                {{ row.schedule_mode_badge.text }}
              </t-tag>
              <span v-else class="text-muted">-</span>
            </template>

            <!-- 启用状态 -->
            <template #is_enabled="{ row }">
              <t-switch
                :value="row.is_enabled"
                :label="['启用', '禁用']"
                @change="() => handleToggle(row)"
                :loading="togglingId === row.id"
              />
            </template>

            <!-- 执行状态 -->
            <template #last_run_status="{ row }">
              <t-tag
                :theme="statusTheme(row.last_run_status)"
                variant="light"
                size="small"
              >
                {{ statusText(row.last_run_status) }}
              </t-tag>
            </template>

            <!-- 上次执行时间 -->
            <template #last_run_at="{ row }">
              <span v-if="row.last_run_at">{{ formatDateTime(row.last_run_at) }}</span>
              <span v-else class="text-muted">从未执行</span>
            </template>

            <!-- 上次耗时 -->
            <template #last_run_duration="{ row }">
              <span v-if="row.last_run_duration > 0">{{ row.last_run_duration }}s</span>
              <span v-else class="text-muted">-</span>
            </template>

            <!-- 累计执行次数 -->
            <template #run_count="{ row }">
              <span>{{ row.run_count }}</span>
            </template>

            <!-- 操作列 -->
            <template #actions="{ row }">
              <t-space>
                <t-tooltip content="立即执行" :show-arrow="false">
                  <t-button
                    size="small"
                    variant="text"
                    theme="primary"
                    :loading="runningId === row.id"
                    @click="handleRunNow(row)"
                  >
                    <template #icon><PlayCircleIcon /></template>
                  </t-button>
                </t-tooltip>
                <t-tooltip content="查看日志" :show-arrow="false">
                  <t-button
                    size="small"
                    variant="text"
                    theme="primary"
                    @click="handleViewLogs(row)"
                  >
                    <template #icon><HistoryIcon /></template>
                  </t-button>
                </t-tooltip>
                <t-button
                  v-if="canEdit"
                  size="small"
                  variant="text"
                  @click="handleEdit(row)"
                >
                  编辑
                </t-button>
                <t-button
                  v-if="canDelete"
                  size="small"
                  variant="text"
                  theme="danger"
                  @click="handleDelete(row)"
                >
                  删除
                </t-button>
              </t-space>
            </template>

            <!-- 展开行：执行信息 -->
            <template #expand-row="{ row }">
              <div class="expand-content">
                <div class="expand-item">
                  <span class="expand-label">描述：</span>
                  <span class="expand-value">{{ row.description || '无' }}</span>
                </div>
                <div class="expand-item">
                  <span class="expand-label">上次执行结果：</span>
                  <span class="expand-value" :class="{ 'text-danger': row.last_run_status === 'failed' }">
                    {{ row.last_run_message || '无' }}
                  </span>
                </div>
              </div>
            </template>
          </t-table>
        </div>

        <!-- 已删除任务列表 -->
        <div v-else>
          <t-table
            :data="deletedTableData"
            :columns="deletedColumns"
            :loading="deletedLoading"
            :pagination="deletedPagination"
            row-key="id"
            @page-change="handleDeletedPageChange"
          >
            <template #row-index="{ rowIndex }">
              {{ (deletedPagination.current - 1) * deletedPagination.pageSize + rowIndex + 1 }}
            </template>
            <template #name="{ row }">
              <div>
                <div class="task-name text-deleted">{{ row.name }}</div>
                <div class="task-key text-deleted-secondary">{{ row.task_key }}</div>
              </div>
            </template>
            <template #is_deleted="{ row }">
              <t-tag theme="default" variant="light" size="small">已删除</t-tag>
            </template>
            <template #actions="{ row }">
              <t-button
                v-if="canDelete"
                size="small"
                variant="text"
                theme="success"
                @click="handleRestore(row)"
              >
                恢复
              </t-button>
            </template>
          </t-table>
        </div>
    </div>

    <!-- 新增 / 编辑弹窗 -->
    <t-dialog
      v-model:visible="dialogVisible"
      :header="isEdit ? '编辑任务' : '新增任务'"
      width="620px"
      :footer="false"
      :close-on-overlay-click="false"
    >
      <t-form
        ref="formRef"
        :data="formData"
        :rules="rules"
        label-align="right"
        label-width="110px"
        colon
        class="task-form"
      >
        <t-form-item label="任务名称" name="name">
          <t-input v-model="formData.name" placeholder="如：小楼工单解析" maxlength="128" />
        </t-form-item>

        <t-form-item label="task_key" name="task_key">
          <t-input
            v-model="formData.task_key"
            placeholder="如：v1.tasks.xiaolou_tasks.parse_xiaolou_orders_today"
            :disabled="isEdit"
          />
          <template #tips>
            <span class="form-tip">Python 模块路径格式，创建后不可修改</span>
          </template>
        </t-form-item>

        <t-form-item label="调度方式" name="scheduleType">
          <t-radio-group v-model="scheduleType" @change="handleScheduleTypeChange">
            <t-radio value="interval">间隔执行</t-radio>
            <t-radio value="cron">Cron 表达式</t-radio>
          </t-radio-group>
        </t-form-item>

        <t-form-item
          v-if="scheduleType === 'interval'"
          label="间隔秒数"
          name="interval_seconds"
        >
          <t-input-number
            v-model="formData.interval_seconds"
            :min="10"
            :step="10"
            placeholder="请输入间隔秒数，最小 10 秒"
            style="width: 100%"
          />
          <template #tips>
            <span class="form-tip">
              常用：60（1分钟）、300（5分钟）、600（10分钟）、1800（30分钟）、3600（1小时）
            </span>
          </template>
        </t-form-item>

        <t-form-item
          v-if="scheduleType === 'cron'"
          label="Cron 表达式"
          name="cron_expression"
        >
          <t-input
            v-model="formData.cron_expression"
            placeholder="分 时 日 月 周，如：*/5 * * * *"
          />
          <template #tips>
            <div class="form-tip">
              格式说明（从左到右）：
              <table class="cron-table">
                <tr><td>分</td><td>0-59</td></tr>
                <tr><td>时</td><td>0-23</td></tr>
                <tr><td>日</td><td>1-31</td></tr>
                <tr><td>月</td><td>1-12</td></tr>
                <tr><td>周</td><td>0-6（0=周日）</td></tr>
              </table>
              常用示例：
              <code v-pre>*/5 * * * *</code> 每5分钟，
              <code v-pre>0 2 * * *</code> 每天凌晨2点，
              <code v-pre>0 */1 * * *</code> 每小时
            </div>
          </template>
        </t-form-item>

        <t-form-item label="任务描述" name="description">
          <t-textarea
            v-model="formData.description"
            placeholder="任务用途说明等（可选）"
            :maxlength="500"
            rows="3"
          />
        </t-form-item>

        <t-form-item v-if="isEdit" label="启用状态" name="is_enabled">
          <t-switch v-model="formData.is_enabled" :label="['启用', '禁用']" />
        </t-form-item>

        <t-form-item class="form-actions">
          <t-space>
            <t-button theme="primary" @click="handleSubmit" :loading="submitLoading">
              {{ isEdit ? '保存' : '创建' }}
            </t-button>
            <t-button variant="outline" @click="dialogVisible = false">取消</t-button>
          </t-space>
        </t-form-item>
      </t-form>
    </t-dialog>

    <!-- 删除确认弹窗 -->
    <t-dialog
      v-model:visible="deleteDialogVisible"
      header="确认删除"
      width="400px"
      :footer="false"
    >
      <div class="delete-confirm">
        <p>确定要删除任务「<strong>{{ currentRow?.name }}</strong>」吗？</p>
        <p class="text-muted">任务将从调度器中移除，但执行记录会保留。</p>
        <t-space style="margin-top: 16px">
          <t-button theme="danger" @click="confirmDelete" :loading="deleteLoading">确认删除</t-button>
          <t-button variant="outline" @click="deleteDialogVisible = false">取消</t-button>
        </t-space>
      </div>
    </t-dialog>

    <!-- 立即执行参数弹窗（仅带参任务触发） -->
    <t-dialog
      v-model:visible="runArgsDialogVisible"
      :header="`立即执行 - ${runArgsTask?.name || ''}`"
      width="460px"
      :footer="false"
      :close-on-overlay-click="false"
    >
      <div class="run-args-form">
        <p class="text-muted" style="margin-bottom: 12px">
          该任务需要运行时参数，请填写后执行：
        </p>
        <t-form
          :data="runArgsForm"
          label-align="right"
          label-width="180px"
          colon
        >
          <t-form-item
            v-for="field in getTaskArgsSchema(runArgsTask?.task_key || '')"
            :key="field.key"
            :label="field.label"
          >
            <t-input
              v-model="runArgsForm[field.key]"
              :placeholder="field.label"
              clearable
            />
          </t-form-item>
        </t-form>
        <t-space style="margin-top: 16px; justify-content: flex-end; display: flex">
          <t-button variant="outline" @click="runArgsDialogVisible = false">取消</t-button>
          <t-button
            theme="primary"
            :loading="runArgsSubmitting"
            @click="submitRunWithArgs"
          >
            执行
          </t-button>
        </t-space>
      </div>
    </t-dialog>

    <!-- 执行日志弹窗 -->
    <t-dialog
      v-model:visible="logDialogVisible"
      :header="`执行日志 - ${logTaskRow?.name || ''}`"
      width="900px"
      :close-on-overlay-click="true"
    >
      <div class="log-filter" style="margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center">
        <t-space>
          <t-select
            v-model="logFilter.status"
            placeholder="全部状态"
            clearable
            style="width: 120px"
            :options="logStatusOptions"
            @change="handleLogFilterChange"
          />
          <t-button size="small" variant="outline" @click="handleRefreshLogs">
            <template #icon><RefreshIcon /></template>
            刷新
          </t-button>
        </t-space>
        <t-space>
          <t-button
            v-if="canDelete"
            size="small"
            theme="danger"
            variant="outline"
            @click="handleBatchDeleteLogs"
          >
            批量删除
          </t-button>
        </t-space>
      </div>
      <t-table
        :data="logTableData"
        :columns="logColumns"
        :loading="logLoading"
        :pagination="logPagination"
        row-key="id"
        @page-change="handleLogPageChange"
      >
        <template #trigger_type="{ row }">
          <t-tag
            v-if="row.trigger_type_badge"
            :theme="row.trigger_type_badge.theme"
            variant="light"
            size="small"
          >
            {{ row.trigger_type_badge.text }}
          </t-tag>
          <span v-else class="text-muted">-</span>
        </template>
        <template #status="{ row }">
          <t-tag
            :theme="logStatusTheme(row.status)"
            variant="light"
            size="small"
          >
            {{ logStatusText(row.status) }}
          </t-tag>
        </template>
        <template #duration="{ row }">
          <span>{{ row.duration }}s</span>
        </template>
        <template #run_at="{ row }">
          {{ formatDateTime(row.run_at) }}
        </template>
        <template #message="{ row }">
          <span
            class="log-message"
            :class="{ 'text-danger': row.status === 'failed' }"
            style="cursor: pointer"
            @click="handleViewEntries(row)"
          >
            {{ row.message ? (row.message.length > 100 ? row.message.slice(0, 100) + '...' : row.message) : '无' }}
          </span>
        </template>
        <template #actions="{ row }">
          <t-button size="small" variant="text" theme="primary" @click="handleViewEntries(row)">
            查看详情
          </t-button>
        </template>
      </t-table>
    </t-dialog>

    <!-- 明细日志弹窗 -->
    <t-dialog
      v-model:visible="entryDialogVisible"
      header="执行详情"
      width="860px"
      :footer="false"
    >
      <div v-if="entryLoading" style="text-align: center; padding: 40px">
        <t-loading-indicator />
      </div>
      <div v-else class="entry-container">
        <div class="entry-summary">
          <t-tag theme="default" variant="light" size="medium">
            {{ logStatusText(currentLog?.status) }}
          </t-tag>
          <span style="margin-left: 12px; color: var(--td-text-color-secondary)">
            {{ currentLog?.duration }}s &nbsp;&bull;&nbsp; {{ formatDateTime(currentLog?.run_at) }}
          </span>
        </div>
        <div class="entry-list">
          <div
            v-for="entry in entryTableData"
            :key="entry.id"
            class="entry-item"
            :class="`entry-${entry.level.toLowerCase()}`"
          >
            <span class="entry-level" :class="`level-${entry.level.toLowerCase()}`">
              {{ entry.level }}
            </span>
            <span class="entry-time">{{ formatDateTime(entry.created_at) }}</span>
            <span class="entry-message">{{ entry.message }}</span>
          </div>
          <div v-if="entryTableData.length === 0" class="entry-empty">
            暂无执行明细
          </div>
        </div>
      </div>
    </t-dialog>

    <!-- 批量删除确认弹窗 -->
    <t-dialog
      v-model:visible="logDeleteDialogVisible"
      header="批量删除日志"
      width="460px"
      :footer="false"
    >
      <div class="log-delete-form">
        <t-form label-width="100px">
          <t-form-item label="删除范围">
            <t-radio-group v-model="logDeleteType">
              <t-radio value="all">全部日志</t-radio>
              <t-radio value="days">指定天数之前</t-radio>
            </t-radio-group>
          </t-form-item>
          <t-form-item v-if="logDeleteType === 'days'" label="保留最近">
            <t-input-number
              v-model="logDeleteDays"
              :min="1"
              :max="365"
              placeholder="输入天数"
              style="width: 100%"
            />
            <template #tips>将删除该任务 {{ logDeleteDays }} 天之前的日志</template>
          </t-form-item>
          <t-form-item v-if="logDeleteType === 'days'">
            <template #label>&nbsp;</template>
            <span class="text-muted" style="font-size: 12px">共 {{ logPagination.total }} 条日志</span>
          </t-form-item>
        </t-form>
        <div style="margin-top: 16px; text-align: right">
          <t-button @click="logDeleteDialogVisible = false">取消</t-button>
          <t-button theme="danger" :loading="logDeleteLoading" style="margin-left: 8px" @click="confirmBatchDelete">
            确认删除
          </t-button>
        </div>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { PlayCircleIcon, HistoryIcon, RefreshIcon, AddIcon, SearchIcon } from 'tdesign-icons-vue-next'
import { scheduledTaskApi } from '@/api/scheduledTask'
import { hasPermission } from '@/utils/permission'

// ========== 权限控制 ==========
const canCreate = computed(() => hasPermission('scheduled_task:create'))
const canEdit = computed(() => hasPermission('scheduled_task:edit'))
const canDelete = computed(() => hasPermission('scheduled_task:delete'))

// ========== 表格列定义 ==========
const columns = [
  { colKey: 'row-index', title: '序号', width: 70, align: 'center', cell: 'row-index' },
  {
    colKey: 'name',
    title: '任务名称',
    width: 220,
    ellipsis: { showThumbnail: false },
  },
  {
    colKey: 'schedule',
    title: '调度规则',
    width: 200,
  },
  {
    colKey: 'schedule_mode',
    title: '调度方式',
    width: 110,
    align: 'center',
  },
  {
    colKey: 'is_enabled',
    title: '状态',
    width: 100,
    align: 'center',
  },
  {
    colKey: 'last_run_status',
    title: '上次状态',
    width: 100,
    align: 'center',
  },
  {
    colKey: 'last_run_at',
    title: '上次执行时间',
    width: 170,
  },
  {
    colKey: 'last_run_duration',
    title: '耗时',
    width: 80,
    align: 'center',
  },
  {
    colKey: 'run_count',
    title: '累计',
    width: 70,
    align: 'center',
  },
  {
    colKey: 'actions',
    title: '操作',
    width: 140,
    align: 'center',
    fixed: 'right',
  },
]

// ========== 分页配置 ==========
const pagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showJumper: true,
})

// ========== 搜索表单 ==========
const searchForm = reactive({
  search: '',
  is_enabled: null,
})

const enabledOptions = [
  { value: '1', label: '已启用' },
  { value: '0', label: '已禁用' },
]

// ========== 表格数据 ==========
const tableData = ref([])
const loading = ref(false)

// ========== 已删除 Tab ==========
const activeTab = ref('active')
const deletedTableData = ref([])
const deletedLoading = ref(false)
const deletedCount = ref(0)
const deletedPagination = reactive({
  current: 1,
  pageSize: 20,
  total: 0,
  showJumper: true,
})

const deletedColumns = [
  { colKey: 'row-index', title: '序号', width: 70, align: 'center', cell: 'row-index' },
  { colKey: 'name', title: '任务名称', width: 220, ellipsis: { showThumbnail: false } },
  { colKey: 'is_deleted', title: '状态', width: 100, align: 'center' },
  { colKey: 'run_count', title: '累计执行', width: 100, align: 'center' },
  { colKey: 'actions', title: '操作', width: 100, align: 'center', fixed: 'right' },
]

// ========== 弹窗状态 ==========
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const formRef = ref(null)
const scheduleType = ref('interval')

const formData = reactive({
  name: '',
  task_key: '',
  interval_seconds: null,
  cron_expression: '',
  is_enabled: true,
  description: '',
})

// ========== 删除弹窗 ==========
const deleteDialogVisible = ref(false)
const deleteLoading = ref(false)
const currentRow = ref(null)

// ========== 运行状态 ==========
const runningId = ref(null)
const togglingId = ref(null)

// ========== 日志弹窗 ==========
const logDialogVisible = ref(false)
const logTaskRow = ref(null)
const logTableData = ref([])
const logLoading = ref(false)
const logFilter = reactive({ status: null })
const logPagination = reactive({ current: 1, pageSize: 20, total: 0, showJumper: true })

// ========== 明细日志弹窗 ==========
const entryDialogVisible = ref(false)
const entryLoading = ref(false)
const entryTableData = ref([])
const currentLog = ref(null)

// ========== 批量删除日志 ==========
const logDeleteDialogVisible = ref(false)
const logDeleteType = ref('all')
const logDeleteDays = ref(30)
const logDeleteLoading = ref(false)

const logStatusOptions = [
  { value: 'success', label: '成功' },
  { value: 'failed', label: '失败' },
  { value: 'running', label: '执行中' },
]

const logColumns = [
  { colKey: 'run_at', title: '执行时间', width: 180 },
  { colKey: 'trigger_type', title: '触发方式', width: 110, align: 'center' },
  { colKey: 'status', title: '状态', width: 90, align: 'center' },
  { colKey: 'duration', title: '耗时', width: 70, align: 'center' },
  { colKey: 'message', title: '执行信息' },
  { colKey: 'actions', title: '操作', width: 90, align: 'center' },
]

function logStatusTheme(status) {
  const map = { success: 'success', failed: 'danger', running: 'warning' }
  return map[status] || 'default'
}

function logStatusText(status) {
  const map = { success: '成功', failed: '失败', running: '执行中' }
  return map[status] || status
}

function handleViewLogs(row) {
  logTaskRow.value = row
  logFilter.status = null
  logPagination.current = 1
  logDialogVisible.value = true
  fetchLogData()
}

function handleLogFilterChange() {
  logPagination.current = 1
  fetchLogData()
}

function handleRefreshLogs() {
  fetchLogData()
}

function handleLogPageChange(pageInfo) {
  logPagination.current = pageInfo.current
  logPagination.pageSize = pageInfo.pageSize
  fetchLogData()
}

async function fetchLogData() {
  logLoading.value = true
  try {
    const params = {
      task_id: logTaskRow.value?.id,
      page: logPagination.current,
      page_size: logPagination.pageSize,
    }
    if (logFilter.status) params.status = logFilter.status
    const res = await scheduledTaskApi.getLogs(params)
    if (res.code === 0) {
      logTableData.value = res.data.list || []
      logPagination.total = res.data.total || 0
    } else {
      MessagePlugin.error(res.msg || '获取日志失败')
    }
  } catch {
    MessagePlugin.error('获取日志失败')
  } finally {
    logLoading.value = false
  }
}

async function handleViewEntries(row) {
  currentLog.value = row
  entryLoading.value = true
  entryDialogVisible.value = true
  try {
    const res = await scheduledTaskApi.getLogEntries({ log_id: row.id })
    if (res.code === 0) {
      entryTableData.value = res.data.list || []
    } else {
      MessagePlugin.error(res.msg || '获取详情失败')
    }
  } catch {
    MessagePlugin.error('获取详情失败')
  } finally {
    entryLoading.value = false
  }
}

function handleBatchDeleteLogs() {
  logDeleteType.value = 'all'
  logDeleteDays.value = 30
  logDeleteDialogVisible.value = true
}

async function confirmBatchDelete() {
  logDeleteLoading.value = true
  try {
    const data = { task_id: logTaskRow.value?.id }
    if (logDeleteType.value === 'days') {
      data.days = logDeleteDays.value
    }
    const res = await scheduledTaskApi.batchDeleteLogs(data)
    if (res.code === 0) {
      MessagePlugin.success(res.msg)
      logDeleteDialogVisible.value = false
      fetchLogData()
    } else {
      MessagePlugin.error(res.msg || '删除失败')
    }
  } catch {
    MessagePlugin.error('删除失败')
  } finally {
    logDeleteLoading.value = false
  }
}

// ========== 表单校验规则 ==========
const rules = {
  name: [{ required: true, message: '请输入任务名称', type: 'error' }],
  task_key: [{ required: true, message: '请输入 task_key', type: 'error' }],
  interval_seconds: [
    {
      validator: (val) => {
        if (scheduleType.value === 'interval' && (!val || val < 10)) {
          return false
        }
        return true
      },
      message: '间隔秒数最小为 10',
      type: 'error',
    },
  ],
  cron_expression: [
    {
      validator: (val) => {
        if (scheduleType.value === 'cron' && !val) {
          return false
        }
        return true
      },
      message: '请输入 Cron 表达式',
      type: 'error',
    },
  ],
}

// ========== 生命周期 ==========
onMounted(() => {
  fetchData()
})

// ========== 数据获取 ==========
async function fetchData() {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize,
    }
    if (searchForm.search) params.search = searchForm.search
    if (searchForm.is_enabled) params.is_enabled = searchForm.is_enabled

    const res = await scheduledTaskApi.getList(params)
    if (res.code === 0) {
      tableData.value = res.data.list || []
      pagination.total = res.data.total || 0
    } else {
      MessagePlugin.error(res.msg || '获取数据失败')
    }
  } catch (err) {
    MessagePlugin.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

async function fetchDeletedData() {
  deletedLoading.value = true
  try {
    const params = {
      page: deletedPagination.current,
      page_size: deletedPagination.pageSize,
      include_deleted: 1,
    }
    if (searchForm.search) params.search = searchForm.search

    const res = await scheduledTaskApi.getList(params)
    if (res.code === 0) {
      deletedTableData.value = res.data.list || []
      deletedPagination.total = res.data.total || 0
      deletedCount.value = res.data.total || 0
    }
  } catch (err) {
    MessagePlugin.error('获取已删除数据失败')
  } finally {
    deletedLoading.value = false
  }
}

// ========== 搜索 & 重置 ==========
function handleSearch() {
  pagination.current = 1
  fetchData()
}

function handleReset() {
  searchForm.search = ''
  searchForm.is_enabled = null
  pagination.current = 1
  fetchData()
}

function handlePageChange(pageInfo) {
  pagination.current = pageInfo.current
  pagination.pageSize = pageInfo.pageSize
  fetchData()
}

function handleRefresh() {
  if (activeTab.value === 'active') {
    fetchData()
  } else {
    fetchDeletedData()
  }
}

// ========== Tab 切换 ==========
function handleTabChange() {
  if (activeTab.value === 'deleted') {
    fetchDeletedData()
  }
}

// ========== 已删除分页 ==========
function handleDeletedPageChange(pageInfo) {
  deletedPagination.current = pageInfo.current
  deletedPagination.pageSize = pageInfo.pageSize
  fetchDeletedData()
}

// ========== 恢复 ==========
function handleRestore(row) {
  const dialog = DialogPlugin.confirm({
    header: '确认恢复',
    body: `确定要恢复任务「${row.name}」吗？`,
    theme: 'success',
    onConfirm: async () => {
      try {
        const res = await scheduledTaskApi.restore(row.id)
        if (res.code === 0) {
          MessagePlugin.success('恢复成功')
          fetchDeletedData()
        } else {
          MessagePlugin.error(res.msg || '恢复失败')
        }
      } catch {
        MessagePlugin.error('恢复失败')
      } finally {
        dialog.destroy()
      }
    },
  })
}

// ========== 新增 / 编辑 ==========
function handleAdd() {
  isEdit.value = false
  scheduleType.value = 'interval'
  Object.assign(formData, {
    name: '',
    task_key: '',
    interval_seconds: null,
    cron_expression: '',
    is_enabled: true,
    description: '',
  })
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true
  // 判断调度方式
  if (row.interval_seconds && row.interval_seconds > 0) {
    scheduleType.value = 'interval'
  } else {
    scheduleType.value = 'cron'
  }
  Object.assign(formData, {
    id: row.id,
    name: row.name,
    task_key: row.task_key,
    interval_seconds: row.interval_seconds || null,
    cron_expression: row.cron_expression || '',
    is_enabled: row.is_enabled,
    description: row.description || '',
  })
  dialogVisible.value = true
}

function handleScheduleTypeChange() {
  if (scheduleType.value === 'interval') {
    formData.cron_expression = ''
  } else {
    formData.interval_seconds = null
  }
}

async function handleSubmit() {
  const validate = await formRef.value?.validate()
  if (validate === true) {
    submitLoading.value = true
    try {
      // 构建提交数据（interval_seconds 为 0 时传 None）
      const payload = {
        name: formData.name,
        task_key: formData.task_key,
        interval_seconds: formData.interval_seconds || 0,
        cron_expression: formData.cron_expression || null,
        is_enabled: formData.is_enabled,
        description: formData.description || null,
      }

      let res
      if (isEdit.value) {
        res = await scheduledTaskApi.update(formData.id, payload)
      } else {
        res = await scheduledTaskApi.create(payload)
      }

      if (res.code === 0) {
        MessagePlugin.success(isEdit.value ? '更新成功' : '创建成功')
        dialogVisible.value = false
        fetchData()
      } else {
        MessagePlugin.error(res.msg || '操作失败')
      }
    } catch (err) {
      MessagePlugin.error('操作失败')
    } finally {
      submitLoading.value = false
    }
  }
}

// ========== 启用 / 禁用 ==========
async function handleToggle(row) {
  togglingId.value = row.id
  try {
    const res = await scheduledTaskApi.toggle(row.id)
    if (res.code === 0) {
      MessagePlugin.success(res.msg)
      fetchData()
    } else {
      MessagePlugin.error(res.msg || '操作失败')
    }
  } catch {
    MessagePlugin.error('操作失败')
  } finally {
    togglingId.value = null
  }
}

// ========== 立即执行 ==========
// 需要运行时参数的任务（手动触发时弹窗让用户输入参数）
const TASKS_NEED_ARGS = {
  'v1.tasks.instance_tasks.probe_single_instance': [
    { key: 'instance_id', label: '实例 ID（留空则探测全部）', type: 'number' },
  ],
}

function getTaskArgsSchema(taskKey) {
  return TASKS_NEED_ARGS[taskKey] || []
}

const runArgsDialogVisible = ref(false)
const runArgsForm = reactive({})
const runArgsTask = ref(null)
const runArgsSubmitting = ref(false)

function openRunArgsDialog(row) {
  runArgsTask.value = row
  runArgsForm.value = {}
  // 初始化默认值
  const schema = getTaskArgsSchema(row.task_key)
  schema.forEach((f) => {
    runArgsForm.value[f.key] = ''
  })
  runArgsDialogVisible.value = true
}

async function submitRunWithArgs() {
  if (!runArgsTask.value) return
  runArgsSubmitting.value = true
  try {
    const schema = getTaskArgsSchema(runArgsTask.value.task_key)
    const kwargs = {}
    schema.forEach((f) => {
      const raw = runArgsForm.value[f.key]
      if (raw === '' || raw === null || raw === undefined) return
      if (f.type === 'number') kwargs[f.key] = Number(raw)
      else kwargs[f.key] = raw
    })
    runningId.value = runArgsTask.value.id
    const res = await scheduledTaskApi.runNow(runArgsTask.value.id, kwargs)
    if (res.code === 0) {
      MessagePlugin.success(res.msg)
      runArgsDialogVisible.value = false
    } else {
      MessagePlugin.error(res.msg || '执行失败')
    }
  } catch {
    MessagePlugin.error('执行失败')
  } finally {
    runningId.value = null
    runArgsSubmitting.value = false
  }
}

function handleRunNow(row) {
  // 带参任务：先弹参数框
  if (getTaskArgsSchema(row.task_key).length > 0) {
    openRunArgsDialog(row)
    return
  }
  // 无参任务：走原逻辑直接确认执行
  const dialog = DialogPlugin.confirm({
    header: '确认立即执行',
    body: `确定要立即执行任务「${row.name}」吗？`,
    theme: 'primary',
    onConfirm: async () => {
      runningId.value = row.id
      try {
        const res = await scheduledTaskApi.runNow(row.id)
        if (res.code === 0) {
          MessagePlugin.success(res.msg)
        } else {
          MessagePlugin.error(res.msg || '执行失败')
        }
      } catch {
        MessagePlugin.error('执行失败')
      } finally {
        runningId.value = null
        dialog.destroy()
      }
    },
  })
}

// ========== 删除 ==========
function handleDelete(row) {
  currentRow.value = row
  deleteDialogVisible.value = true
}

async function confirmDelete() {
  deleteLoading.value = true
  try {
    const res = await scheduledTaskApi.delete(currentRow.value.id)
    if (res.code === 0) {
      MessagePlugin.success('删除成功')
      deleteDialogVisible.value = false
      fetchData()
    } else {
      MessagePlugin.error(res.msg || '删除失败')
    }
  } catch {
    MessagePlugin.error('删除失败')
  } finally {
    deleteLoading.value = false
  }
}

// ========== 辅助函数 ==========
function statusTheme(status) {
  const map = { success: 'success', failed: 'danger', running: 'warning', '': 'default' }
  return map[status] || 'default'
}

function statusText(status) {
  const map = { success: '成功', failed: '失败', running: '执行中', '': '未执行' }
  return map[status] || '未知'
}

function formatInterval(seconds) {
  if (seconds < 60) return `${seconds}秒`
  if (seconds < 3600) return `${Math.floor(seconds / 60)}分${seconds % 60 > 0 ? (seconds % 60) + '秒' : ''}`
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  return `${h}小时${m > 0 ? m + '分' : ''}`
}

function formatDateTime(dt) {
  if (!dt) return ''
  const d = new Date(dt)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}
</script>

<style scoped>
.scheduled-task-page {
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
.task-name {
  font-weight: 500;
  color: var(--td-text-color-primary);
}
.task-key {
  font-size: 12px;
  color: var(--td-text-color-secondary);
  margin-top: 2px;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.cron-text {
  font-size: 12px;
  background: var(--td-bg-color-container-hover);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
}
.text-muted {
  color: var(--td-text-color-secondary);
  font-size: 12px;
}
.text-danger {
  color: var(--td-text-color-danger);
}
.expand-content {
  padding: 8px 16px;
}
.expand-item {
  display: flex;
  margin-bottom: 4px;
  line-height: 1.6;
}
.expand-label {
  font-weight: 500;
  color: var(--td-text-color-secondary);
  min-width: 100px;
}
.expand-value {
  flex: 1;
  word-break: break-all;
  font-size: 13px;
}
.form-tip {
  font-size: 12px;
  color: var(--td-text-color-secondary);
  line-height: 1.5;
}
.cron-table {
  border-collapse: collapse;
  margin: 4px 0;
  font-size: 12px;
}
.cron-table td {
  border: 1px solid var(--td-border-level-1-color);
  padding: 2px 8px;
}
.cron-table td:first-child {
  background: var(--td-bg-color-container-hover);
  font-weight: 500;
}
.form-actions {
  margin-bottom: 0;
}
.delete-confirm p {
  margin: 0 0 8px;
}
.log-message {
  cursor: default;
}
.entry-container {
  max-height: 500px;
  overflow-y: auto;
}
.entry-summary {
  padding: 8px 12px;
  background: var(--td-bg-color-container-hover);
  border-radius: 6px;
  margin-bottom: 12px;
}
.entry-list {
  font-family: 'Monaco', 'Menlo', 'Courier New', monospace;
  font-size: 13px;
}
.entry-item {
  display: flex;
  align-items: flex-start;
  padding: 4px 8px;
  border-radius: 4px;
  margin-bottom: 2px;
  gap: 8px;
}
.entry-item:hover {
  background: var(--td-bg-color-container-hover);
}
.entry-level {
  font-weight: 600;
  min-width: 52px;
  flex-shrink: 0;
}
.level-debug { color: #909399; }
.level-info { color: #409eff; }
.level-warning { color: #e6a23c; }
.level-error { color: #f56c6c; }
.entry-time {
  color: var(--td-text-color-secondary);
  flex-shrink: 0;
  min-width: 160px;
}
.entry-message {
  color: var(--td-text-color-primary);
  word-break: break-all;
  flex: 1;
}
.entry-empty {
  text-align: center;
  color: var(--td-text-color-secondary);
  padding: 32px;
}
.log-delete-form {
  padding: 8px 0;
}
</style>
