import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'
import { setupRouterGuard } from '@/utils/routerGuard'
import { hasPermission, hasRole } from '@/utils/permission'

const routes = [
  {
    path: '/',
    redirect: '/profile'
  },
      {
        path: '/login',
        name: 'login',
        component: () => import('@/views/Login/index.vue'),
        meta: { title: '登录', requireAuth: false }
      },
      {
        path: '/change-password',
        name: 'change-password',
        component: () => import('@/views/ChangePassword/index.vue'),
        meta: { title: '修改密码', requireAuth: true }
      },
      {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '403',
        name: '403',
        component: () => import('@/views/Error/403.vue'),
        meta: { title: '没有访问权限' }
      },
      {
        path: 'system/tenant',
        name: 'system-tenant',
        component: () => import('@/views/Tenant/index.vue'),
        meta: {
          title: '组织管理',
          permission: 'tenant:view',
          roles: ['admin', 'super_admin']
        }
      },
      {
        path: 'system/account',
        name: 'system-account',
        component: () => import('@/views/System/Account.vue'),
        meta: {
          title: '系统账户',
          permission: 'account:view',
          roles: ['admin', 'super_admin']
        }
      },
      {
        path: 'system/role',
        name: 'system-role',
        component: () => import('@/views/System/Role.vue'),
        meta: {
          title: '角色权限',
          permission: 'role:view',
          roles: ['admin', 'super_admin']
        }
      },
      // 操作日志
      {
        path: 'system/log',
        name: 'system-log',
        component: () => import('@/views/SystemLog/index.vue'),
        meta: {
          title: '操作日志',
          permission: 'log:view',
          roles: ['admin', 'super_admin', 'tenant_admin']
        }
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('@/views/Settings/index.vue'),
        meta: {
          title: '系统设置',
          permission: 'settings:view',
          roles: ['admin', 'super_admin']
        }
      },
      // 定时任务管理
      {
        path: 'scheduled-task',
        name: 'scheduled-task',
        component: () => import('@/views/ScheduledTask/index.vue'),
        meta: {
          title: '定时任务',
          permission: 'scheduled_task:view',
          roles: ['admin']
        }
      },
      // API管理
      {
        path: 'system/api-key',
        name: 'system-api-key',
        component: () => import('@/views/ApiKey/index.vue'),
        meta: {
          title: 'API管理',
          permission: 'api_key:view',
          roles: ['admin', 'super_admin']
        }
      },
      // 个人中心
      {
        path: 'profile',
        name: 'profile',
        component: () => import('@/views/Profile/index.vue'),
        meta: { title: '个人中心' }
      },
      // 证书管理
      {
        path: 'certificate',
        name: 'certificate',
        component: () => import('@/views/Certificate/index.vue'),
        meta: {
          title: '证书管理',
          permission: 'certificate:view',
          roles: ['admin']
        }
      },
      // 实例管理
      {
        path: 'instance',
        name: 'instance',
        component: () => import('@/views/Instance/index.vue'),
        meta: {
          title: '实例列表',
          permission: 'instance:view',
          roles: ['admin']
        }
      },
      // 服务健康
      {
        path: 'service',
        name: 'service',
        component: () => import('@/views/Service/index.vue'),
        meta: {
          title: '服务列表',
          permission: 'service_health:view'
        }
      },
      {
        path: 'service/teams',
        redirect: '/service?tab=teams'
      },
      {
        path: 'service/logs',
        redirect: '/service?tab=logs'
      },
      {
        path: 'service/stats',
        redirect: '/service?tab=stats'
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

/**
 * 路由守卫 - 权限检查
 */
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

  // 获取当前用户
  let user = {}
  try {
    user = JSON.parse(localStorage.getItem('account') || '{}')
  } catch (e) {
    user = {}
  }

  // 检查是否首次登录未修改密码
  if (user.password_changed === false && to.path !== '/change-password') {
    console.log('首次登录，必须先修改密码')
    next('/change-password')
    return
  }

  // 超级管理员拥有所有权限
  if (user.is_superuser) {
    next()
    return
  }

  // 检查角色限制
  if (to.meta.roles && to.meta.roles.length > 0) {
    const userRoleCodes = user.role_codes || []
    const hasRequiredRole = to.meta.roles.some(role => userRoleCodes.includes(role))
    if (!hasRequiredRole) {
      console.warn(`路由守卫: 访问 ${to.name} 需要角色 ${to.meta.roles.join(', ')}，当前用户角色代码: ${userRoleCodes.join(', ')}`)
      next('/403')
      return
    }
  }

  // 检查权限码
  if (to.meta.permission) {
    const userPerms = user.permissions || []
    if (!userPerms.includes(to.meta.permission)) {
      console.warn(`路由守卫: 访问 ${to.name} 需要权限 ${to.meta.permission}，当前用户权限: ${userPerms.join(', ')}`)
      next('/403')
      return
    }
  }

  next()
})

export default router