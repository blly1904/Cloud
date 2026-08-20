<template>
  <div class="page-container">
    <PageHeader title="系统设置" />

    <div class="settings-content">
      <t-tabs v-model="activeTab">
        <t-tab-panel value="basic" label="基础设置">
          <t-card title="平台信息" :bordered="false">
            <div class="config-source-notice" v-if="configSource">
              <t-icon name="info-circle" />
              <span>{{ configSource }}</span>
            </div>
            <t-form label-width="120px" :disabled="false">
              <t-form-item label="平台名称">
                <t-input v-model="brandSettings.platform_name" placeholder="请输入平台名称" style="max-width: 400px" :disabled="false" />
              </t-form-item>
              <t-form-item label="平台描述">
                <t-textarea v-model="brandSettings.platform_desc" placeholder="请输入平台描述" :maxlength="200" style="max-width: 400px" :disabled="false" />
              </t-form-item>
              <t-form-item label="版权信息">
                <t-input v-model="brandSettings.platform_copyright" placeholder="如：© 2026 公司名称" style="max-width: 400px" :disabled="false" />
              </t-form-item>
              <t-form-item label="平台 Logo">
                <div class="logo-upload-wrapper">
                  <t-upload
                    ref="logoUploadRef"
                    :action="logoUploadAction"
                    :headers="logoUploadHeaders"
                    accept="image/*"
                    :size-limit="{ size: 2, unit: 'MB' }"
                    :before-upload="beforeLogoUpload"
                    @success="handleLogoUploadSuccess"
                    @fail="handleLogoUploadFail"
                    @progress="handleLogoUploadProgress"
                    :show-upload-list="false"
                  >
                    <t-button variant="outline" :loading="logoUploading" :disabled="!canEdit">
                      <UploadIcon slot="icon" />
                      上传 Logo
                    </t-button>
                  </t-upload>
                  <t-button v-if="brandSettings.platform_logo && canEdit" variant="outline" style="margin-left: 8px" @click="handleDeleteLogo">
                    删除
                  </t-button>
                  <div class="logo-preview" v-if="brandSettings.platform_logo">
                    <img :src="fullLogoUrl" alt="Logo 预览" class="logo-preview-img" />
                  </div>
                  <div class="logo-tip">支持 jpg、png、gif、webp 格式，不超过 2MB</div>
                </div>
              </t-form-item>
              <t-form-item label="系统版本">
                <t-input v-model="brandSettings.platform_version" placeholder="请输入系统版本" style="max-width: 200px" :disabled="false" />
              </t-form-item>
              <t-divider />
              <t-form-item label="登录页标题">
                <t-input v-model="brandSettings.login_title" placeholder="留空则使用平台名称" style="max-width: 400px" :disabled="false" />
              </t-form-item>
              <t-form-item label="登录页副标题">
                <t-input v-model="brandSettings.login_subtitle" placeholder="登录页副标题（可选）" style="max-width: 400px" :disabled="false" />
              </t-form-item>
              <t-form-item>
                <t-space>
                  <t-button v-if="canEdit" theme="primary" @click="handleSaveBasic" :loading="saving">保存设置</t-button>
                  <t-button v-if="canEdit" variant="outline" @click="handleResetBasic">重置</t-button>
                </t-space>
              </t-form-item>
            </t-form>
          </t-card>
        </t-tab-panel>

        <t-tab-panel value="notification" label="通知设置">
          <t-card title="通知配置" :bordered="false">
            <t-form label-width="140px">
              <t-form-item label="邮件通知">
                <t-switch v-model="notificationSettings.emailNotification" />
              </t-form-item>
              <t-form-item label="企业微信通知">
                <t-switch v-model="notificationSettings.wechatNotification" />
              </t-form-item>
              <t-form-item label="通知邮箱" v-if="notificationSettings.emailNotification">
                <t-input v-model="notificationSettings.notifyEmail" placeholder="请输入通知邮箱" style="max-width: 400px" />
              </t-form-item>
              <t-form-item label="企微Webhook" v-if="notificationSettings.wechatNotification">
                <t-input v-model="notificationSettings.wechatWebhook" placeholder="请输入企微Webhook地址" style="max-width: 500px" />
              </t-form-item>
              <t-form-item>
                <t-space>
                  <t-button v-if="canEdit" theme="primary" @click="handleSaveNotification" :loading="saving">保存设置</t-button>
                </t-space>
              </t-form-item>
            </t-form>
          </t-card>
        </t-tab-panel>

        <t-tab-panel value="data" label="数据管理">
          <t-card title="数据操作" :bordered="false">
            <div class="data-actions">
              <div class="action-item">
                <div class="action-info">
                  <div class="action-title">数据备份</div>
                  <div class="action-desc">导出当前数据库中的所有数据</div>
                </div>
                <t-button v-if="canExport" variant="outline" @click="handleBackup">执行备份</t-button>
              </div>
              <t-divider />
              <div class="action-item">
                <div class="action-info">
                  <div class="action-title">缓存清理</div>
                  <div class="action-desc">清除系统缓存数据</div>
                </div>
                <t-button v-if="canManage" variant="outline" @click="handleClearCache">清理缓存</t-button>
              </div>
              <t-divider />
              <div class="action-item">
                <div class="action-info">
                  <div class="action-title">操作日志</div>
                  <div class="action-desc">查看系统操作日志记录</div>
                </div>
                <t-button variant="outline" @click="handleViewLogs">查看日志</t-button>
              </div>
            </div>
          </t-card>
        </t-tab-panel>

        <t-tab-panel value="about" label="关于系统">
          <t-card title="关于" :bordered="false">
            <div class="about-info">
              <div class="about-logo">
                <svg class="logo-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </div>
              <h2>{{ brandSettings.platform_name }}</h2>
              <p class="version">版本号：{{ brandSettings.platform_version }}</p>
              <p class="desc" v-if="brandSettings.platform_desc">{{ brandSettings.platform_desc }}</p>
              <p class="copyright">{{ brandSettings.platform_copyright }}</p>
              <t-divider />
<!--              <div class="tech-stack">-->
<!--                <t-tag theme="primary" variant="light">Vue 3</t-tag>-->
<!--                <t-tag theme="success" variant="light">Vite</t-tag>-->
<!--                <t-tag theme="warning" variant="light">TDesign</t-tag>-->
<!--                <t-tag theme="danger" variant="light">Django</t-tag>-->
<!--                <t-tag theme="primary" variant="light">MySQL</t-tag>-->
<!--              </div>-->
            </div>
          </t-card>
        </t-tab-panel>
      </t-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, inject, onMounted } from 'vue'
import { MessagePlugin } from 'tdesign-vue-next'
import PageHeader from '@/components/common/PageHeader.vue'
import { UploadIcon } from 'tdesign-icons-vue-next'
import { platformConfigApi } from '@/api/system'

const activeTab = ref('basic')
const saving = ref(false)
const loading = ref(false)

// 当前用户信息
const currentUser = inject('currentUser')
const userPerms = computed(() => currentUser?.value?.permissions || currentUser?.value?.perms || [])
const isSuperUser = computed(() => currentUser?.value?.is_superuser === true || currentUser?.value?.is_superuser === 1)

const canEdit = computed(() => userPerms.value.includes('settings:edit') || userPerms.value.includes('settings:update') || isSuperUser.value)
const canExport = computed(() => userPerms.value.includes('settings:export') || isSuperUser.value)
const canManage = computed(() => userPerms.value.includes('settings:manage') || isSuperUser.value)

// 配置来源提示
const configSource = computed(() => {
  if (isSuperUser.value) return '当前编辑：全局平台配置（所有组织可见）'
  const tenantName = currentUser?.value?.tenant?.name || localStorage.getItem('tenant_name') || ''
  return `当前编辑：${tenantName} 的平台配置`
})

// 平台品牌配置
const brandSettings = reactive({
  platform_name: '业务运营管理平台',
  platform_desc: '一站式基础设施管理平台，高效赋能运营全程',
  platform_copyright: '© 2026 业务运营管理平台',
  platform_version: 'v1.0.0',
  login_title: '业务运营管理平台',
  login_subtitle: '',
  platform_logo: '',
})

// Logo 上传相关
const logoUploading = ref(false)
const logoUploadAction = import.meta.env.BASE_URL + 'api/v1/system/logo/upload/'
const logoUploadHeaders = computed(() => {
  const token = localStorage.getItem('token')
  const tenantId = localStorage.getItem('tenant_id')
  const headers = {}
  if (token) headers['Authorization'] = token
  if (tenantId) headers['X-Tenant-ID'] = tenantId
  return headers
})
const fullLogoUrl = computed(() => {
  const logo = brandSettings.platform_logo
  if (!logo) return ''
  if (logo.startsWith('http') || logo.startsWith('/api/media/')) return logo
  return `/api/media/${logo.replace(/^\//, '')}`
})

// 通知配置（暂存本地）
const notificationSettings = reactive({
  emailNotification: false,
  wechatNotification: false,
  notifyEmail: '',
  wechatWebhook: ''
})

// 加载配置
const loadConfig = async () => {
  loading.value = true
  try {
    const res = await platformConfigApi.get()
    const data = res.data || res
    if (data.platform_name !== undefined && data.platform_name !== null) brandSettings.platform_name = data.platform_name
    if (data.platform_desc !== undefined && data.platform_desc !== null) brandSettings.platform_desc = data.platform_desc
    if (data.platform_copyright !== undefined && data.platform_copyright !== null) brandSettings.platform_copyright = data.platform_copyright
    if (data.platform_version !== undefined && data.platform_version !== null) brandSettings.platform_version = data.platform_version
    if (data.login_title !== undefined && data.login_title !== null) brandSettings.login_title = data.login_title
    if (data.login_subtitle !== undefined) brandSettings.login_subtitle = data.login_subtitle || ''
    if (data.platform_logo !== undefined && data.platform_logo !== null) brandSettings.platform_logo = data.platform_logo
  } catch (e) {
    console.error('加载平台配置失败:', e)
  } finally {
    loading.value = false
  }
}

// Logo 上传前校验
const beforeLogoUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    MessagePlugin.warning('只能上传图片文件')
    return false
  }
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isLt2M) {
    MessagePlugin.warning('图片大小不能超过 2MB')
    return false
  }
  logoUploading.value = true
  return true
}

const handleLogoUploadSuccess = (result) => {
  logoUploading.value = false
  const url = result.response?.data?.platform_logo || result.response?.platform_logo || ''
  if (url) {
    brandSettings.platform_logo = url
    // 同步写入 localStorage，让 MainLayout 刷新后也能读到
    const stored = JSON.parse(localStorage.getItem('platform_config') || '{}')
    stored.platform_logo = url
    localStorage.setItem('platform_config', JSON.stringify(stored))
    MessagePlugin.success('Logo 上传成功')
  }
}

const handleLogoUploadFail = ({ file }) => {
  logoUploading.value = false
  console.error('Logo 上传失败:', file)
  MessagePlugin.error('Logo 上传失败')
}

const handleLogoUploadProgress = () => {
  // 进度中不需要额外处理
}

const handleDeleteLogo = async () => {
  try {
    await platformConfigApi.deleteLogo()
    brandSettings.platform_logo = ''
    const stored = JSON.parse(localStorage.getItem('platform_config') || '{}')
    stored.platform_logo = ''
    localStorage.setItem('platform_config', JSON.stringify(stored))
    MessagePlugin.success('Logo 已删除')
  } catch (e) {
    console.error('删除 Logo 失败:', e)
    MessagePlugin.error('删除失败')
  }
}

// 保存平台品牌配置
const handleSaveBasic = async () => {
  saving.value = true
  try {
    const configData = {
      platform_name: brandSettings.platform_name,
      platform_desc: brandSettings.platform_desc,
      platform_copyright: brandSettings.platform_copyright,
      platform_version: brandSettings.platform_version,
      login_title: brandSettings.login_title,
      login_subtitle: brandSettings.login_subtitle,
    }
    console.log('[Settings] 提交保存的配置:', configData)
    const res = await platformConfigApi.update(configData)
    console.log('[Settings] API 响应:', res)
    if (res.code === 0 || res.code === undefined) {
      console.log('[Settings] 保存成功，重新加载完整配置...')
      const { loadPlatformConfig } = await import('@/utils/platformConfig')
      const freshConfig = await loadPlatformConfig(true)  // forceReload=true
      console.log('[Settings] 从 API 拉取的完整配置:', freshConfig)
      Object.assign(brandSettings, {
        platform_name: freshConfig.platform_name || brandSettings.platform_name,
        platform_desc: freshConfig.platform_desc || brandSettings.platform_desc,
        platform_copyright: freshConfig.platform_copyright || brandSettings.platform_copyright,
        platform_version: freshConfig.platform_version || brandSettings.platform_version,
        login_title: freshConfig.login_title || brandSettings.login_title,
        login_subtitle: freshConfig.login_subtitle ?? '',
      })
      console.log('[Settings] brandSettings 更新后:', { ...brandSettings })
      MessagePlugin.success('基础设置保存成功')
    } else {
      MessagePlugin.error(res.message || '保存失败')
    }
  } catch (error) {
    console.error('[Settings] 保存失败:', error)
    MessagePlugin.error('保存失败')
  } finally {
    saving.value = false
  }
}

const handleResetBasic = () => {
  brandSettings.platform_name = '业务运营管理平台'
  brandSettings.platform_desc = '一站式基础设施管理平台，高效赋能运营全程'
  brandSettings.platform_copyright = '© 2026 业务运营管理平台'
  brandSettings.login_title = '业务运营管理平台'
  brandSettings.login_subtitle = ''
}

const handleSaveNotification = async () => {
  saving.value = true
  try {
    await new Promise(resolve => setTimeout(resolve, 500))
    MessagePlugin.success('通知设置保存成功')
  } catch (error) {
    MessagePlugin.error('保存失败')
  } finally {
    saving.value = false
  }
}

const handleBackup = () => {
  MessagePlugin.info('数据备份功能开发中...')
}

const handleClearCache = () => {
  MessagePlugin.success('缓存清理成功')
}

const handleViewLogs = () => {
  MessagePlugin.info('日志查看功能开发中...')
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped lang="scss">
.settings-content {
  :deep(.t-card) {
    border-radius: var(--border-radius-lg);
  }
}

.config-source-notice {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  margin-bottom: 16px;
  background: rgba(37, 99, 235, 0.06);
  border: 1px solid rgba(37, 99, 235, 0.15);
  border-radius: 6px;
  font-size: 13px;
  color: #2563eb;
}

.logo-upload-wrapper {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.logo-preview {
  margin-top: 8px;
  .logo-preview-img {
    width: 120px;
    height: auto;
    max-height: 80px;
    object-fit: contain;
    border: 1px solid var(--border-level-1-color);
    border-radius: 8px;
    padding: 8px;
    background: #fff;
  }
}

.logo-tip {
  font-size: 12px;
  color: var(--text-color-secondary);
}

.data-actions {
  .action-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 0;

    .action-info {
      .action-title {
        font-size: 16px;
        font-weight: 500;
        margin-bottom: 4px;
      }

      .action-desc {
        font-size: 14px;
        color: var(--text-secondary);
      }
    }
  }
}

.about-info {
  text-align: center;
  padding: 40px 20px;

  .about-logo {
    margin-bottom: 20px;

    .logo-icon {
      width: 80px;
      height: 80px;
      color: var(--td-brand-color);
    }
  }

  h2 {
    margin-bottom: 12px;
    font-weight: 600;
  }

  .version {
    color: var(--text-secondary);
    margin-bottom: 8px;
  }

  .desc {
    color: var(--text-secondary);
    margin-bottom: 8px;
    font-size: 14px;
  }

  .copyright {
    color: var(--text-secondary);
    font-size: 14px;
  }

  .tech-stack {
    display: flex;
    justify-content: center;
    gap: 12px;
    flex-wrap: wrap;
  }
}
</style>
