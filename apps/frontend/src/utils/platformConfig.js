/**
 * 平台品牌配置管理
 * 用于管理平台名称、Logo、版权等品牌信息
 */
import { platformConfigApi } from '@/api/system'

// 默认平台配置
const DEFAULT_CONFIG = {
  platform_name: '业务运营管理平台',
  platform_desc: '一站式基础设施管理平台，高效赋能运营全程',
  platform_logo: '',
  platform_copyright: '© 2026 业务运营管理平台',
  platform_version: 'v1.0.0',
  login_title: '业务运营管理平台',  // 默认与 platform_name 一致
  login_subtitle: '',
}

const STORAGE_KEY = 'platform_config'

/**
 * 获取当前缓存中所属的组织ID
 */
export function getCachedTenantId() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      const parsed = JSON.parse(stored)
      return parsed._tenant_id ?? null
    }
  } catch (e) {
    // ignore
  }
  return null
}

/**
 * 获取平台配置（优先从 localStorage，返回默认值）
 */
export function getPlatformConfig() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      return { ...DEFAULT_CONFIG, ...JSON.parse(stored) }
    }
  } catch (e) {
    console.error('解析平台配置失败:', e)
  }
  return { ...DEFAULT_CONFIG }
}

/**
 * 保存平台配置到 localStorage（包含组织ID）
 */
export function savePlatformConfig(config, tenantId) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify({
    ...config,
    _tenant_id: tenantId,
  }))
}

/**
 * 获取当前登录用户的组织ID
 */
function getCurrentTenantId() {
  try {
    const account = JSON.parse(localStorage.getItem('account') || '{}')
    if (account?.tenant?.id != null) return account.tenant.id
    const tid = localStorage.getItem('tenant_id')
    if (tid != null && tid !== '') return parseInt(tid, 10)
  } catch (e) {
    // ignore
  }
  return null
}

/**
 * 从后端加载平台配置并缓存到 localStorage
 * - 若缓存的组织ID与当前用户组织ID不一致，视为无效缓存，重新加载
 * - 若无缓存，也重新加载
 */
export async function loadPlatformConfig(forceReload = false) {
  const currentTenantId = getCurrentTenantId()
  const cachedTenantId = getCachedTenantId()

  // 组织不一致时强制重新加载
  const shouldReload = forceReload
    || currentTenantId !== cachedTenantId
    || !localStorage.getItem(STORAGE_KEY)

  if (!shouldReload) {
    return getPlatformConfig()
  }

  try {
    const res = await platformConfigApi.get()
    if (res.code === 0 || res.code === undefined) {
      const data = res.data || res
      // 从后端返回的数据中取出组织ID
      const respTenantId = data._tenant_id ?? currentTenantId
      const config = { ...DEFAULT_CONFIG, ...data }
      savePlatformConfig(config, respTenantId)
      return config
    }
  } catch (e) {
    console.error('加载平台配置失败:', e)
  }
  return getPlatformConfig()
}

/**
 * 更新平台配置到后端
 */
export async function updatePlatformConfig(config) {
  const res = await platformConfigApi.update(config)
  if (res.code === 0 || res.code === undefined) {
    const currentTenantId = getCurrentTenantId()
    savePlatformConfig(config, currentTenantId)
  }
  return res
}

/**
 * 清除本地缓存（退出登录、切换组织时调用）
 */
export function clearLocalConfig() {
  localStorage.removeItem(STORAGE_KEY)
}

export default {
  getPlatformConfig,
  savePlatformConfig,
  loadPlatformConfig,
  updatePlatformConfig,
  clearLocalConfig,
  getCachedTenantId,
  DEFAULT_CONFIG,
}
