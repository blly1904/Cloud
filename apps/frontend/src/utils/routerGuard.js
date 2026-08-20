import router from '@/router'
import { getCurrentUser, hasPermission } from '@/utils/permission'
import { MessagePlugin } from 'tdesign-vue-next'

/**
 * 路由权限配置
 * 定义每个路由需要的角色代码和权限码
 * 注意：roles 使用角色代码(code)，如 admin, dispatcher, engineer 等
 */
const routePermissions = {
  // 平台管理 - 需要管理员权限
  'system-user': { permissions: ['account:view'], roles: ['admin', 'super_admin', 'tenant_admin'] },
  'system-role': { permissions: ['role:view'], roles: ['admin', 'super_admin'] },
  'system-tenant': { permissions: ['tenant:view'], roles: ['admin', 'super_admin'] },
  'system-log': { permissions: ['log:view'], roles: ['admin', 'super_admin', 'tenant_admin'] },
  'system-api-key': { permissions: ['api_key:view'], roles: ['admin', 'super_admin'] },
  'settings': { permissions: ['settings:view'], roles: ['admin', 'super_admin'] },

  // 资产管理
  'asset': { permissions: ['asset:view'], roles: [] },
  'asset-detail': { permissions: ['asset:view'], roles: [] },
  'asset-types': { permissions: ['asset:view'], roles: [] },
  'asset-locations': { permissions: ['asset:view'], roles: [] },
  'asset-tags': { permissions: ['asset:view'], roles: [] },

  // 统计分析
  'statistics': { permissions: ['statistics:view'], roles: [] },

  // 数据概览 - 所有登录用户可访问
  'dashboard': { permissions: [], roles: [] },

  // 用户名单
  'user': { permissions: ['account:view'], roles: [] },

  // 个人中心 - 所有登录用户可访问
  'profile': { permissions: [], roles: [] },
}

/**
 * 检查用户是否有权限访问指定路由
 * @param {string} routeName - 路由名称
 * @returns {object} - { allowed: boolean, reason: string }
 */
function checkRoutePermission(routeName) {
  const user = getCurrentUser()

  // 未登录
  if (!user.account_name) {
    return { allowed: false, reason: '未登录', redirect: '/login' }
  }

  // 超级管理员拥有所有权限
  if (user.is_superuser) {
    return { allowed: true }
  }

  const routeConfig = routePermissions[routeName]
  if (!routeConfig) {
    // 未配置的路由，默认允许访问
    return { allowed: true }
  }

  // 检查角色权限（使用 role_codes）
  const userRoleCodes = user.role_codes || []
  if (routeConfig.roles && routeConfig.roles.length > 0) {
    const hasRole = routeConfig.roles.some(role => userRoleCodes.includes(role))
    if (!hasRole) {
      return {
        allowed: false,
        reason: '没有访问权限（角色不符）',
        redirect: '/dashboard'
      }
    }
  }

  // 检查权限码
  if (routeConfig.permissions && routeConfig.permissions.length > 0) {
    const hasPerm = routeConfig.permissions.some(perm => hasPermission(perm))
    if (!hasPerm) {
      return {
        allowed: false,
        reason: '没有访问权限',
        redirect: '/dashboard'
      }
    }
  }

  return { allowed: true }
}

/**
 * 初始化路由守卫
 */
export function setupRouterGuard() {
  router.beforeEach((to, from, next) => {
    // 更新页面标题
    if (to.meta.title) {
      document.title = `${to.meta.title} - 业务运营管理平台`
    }

    // 不需要认证的页面直接放行
    if (to.meta.requireAuth === false) {
      next()
      return
    }

    // 检查登录状态
    const token = localStorage.getItem('token')
    if (!token) {
      next('/login')
      return
    }

    // 检查路由权限
    const permissionCheck = checkRoutePermission(to.name)
    if (!permissionCheck.allowed) {
      console.warn(`路由守卫: ${to.name} - ${permissionCheck.reason}`)
      MessagePlugin.warning(permissionCheck.reason)
      next(permissionCheck.redirect)
      return
    }

    next()
  })
}

export default setupRouterGuard
