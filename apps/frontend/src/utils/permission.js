/**
 * 权限控制工具函数
 */

/**
 * 获取当前用户信息
 */
export function getCurrentUser() {
  try {
    const user = localStorage.getItem('account')
    return user ? JSON.parse(user) : {}
  } catch {
    return {}
  }
}

/**
 * 获取当前用户的所有可访问组织列表
 * [{id, name, code, is_tenant_admin}, ...]
 */
export function getUserTenants() {
  const user = getCurrentUser()
  return user.tenants || []
}

/**
 * 获取当前激活的组织信息
 * {id, name, code}
 */
export function getCurrentTenant() {
  const user = getCurrentUser()
  return user.current_tenant || user.tenant || null
}

/**
 * 当前用户是否是某组织的系统管理员
 */
export function isTenantAdmin(tenantId) {
  const tenants = getUserTenants()
  const found = tenants.find(t => t.id === tenantId)
  return found ? found.is_tenant_admin : false
}

/**
 * 当前用户的权限列表
 */
export function getUserPermissions() {
  const user = getCurrentUser()
  return user.permissions || []
}

/**
 * 获取当前用户的角色列表
 */
export function getUserRoles() {
  const user = getCurrentUser()
  return user.roles || []
}

/**
 * 检查用户是否拥有指定权限
 * @param {string|string[]} permission - 权限码或权限码数组
 * @param {string} mode - 'any' 表示拥有任一权限即可，'all' 表示需要拥有所有权限
 */
export function hasPermission(permission, mode = 'any') {
  const user = getCurrentUser()

  // 超级管理员拥有所有权限
  if (user.is_superuser) {
    return true
  }

  const userPerms = getUserPermissions()

  if (Array.isArray(permission)) {
    if (mode === 'any') {
      return permission.some(p => userPerms.includes(p))
    } else {
      return permission.every(p => userPerms.includes(p))
    }
  }

  return userPerms.includes(permission)
}

/**
 * 检查用户是否拥有指定角色
 * @param {string|string[]} role - 角色名或角色名数组
 * @param {string} mode - 'any' 表示拥有任一角色即可，'all' 表示需要拥有所有角色
 */
export function hasRole(role, mode = 'any') {
  const user = getCurrentUser()

  // 超级管理员拥有所有角色
  if (user.is_superuser) {
    return true
  }

  const userRoles = getUserRoles()

  if (Array.isArray(role)) {
    if (mode === 'any') {
      return role.some(r => userRoles.includes(r))
    } else {
      return role.every(r => userRoles.includes(r))
    }
  }

  return userRoles.includes(role)
}

/**
 * 检查用户是否已登录
 */
export function isLoggedIn() {
  return !!localStorage.getItem('token')
}

/**
 * 获取当前用户的角色 code 列表 (e.g. ['admin', 'site-region'])
 */
export function getUserRoleCodes() {
  const user = getCurrentUser()
  return user.role_codes || []
}

/**
 * 是否是超级管理员 (is_superuser = True)
 */
export function isSuperAdmin() {
  return getCurrentUser()?.is_superuser === true
}

/**
 * 是否是系统管理员 (role_code 包含 'admin')
 * 注: 超管自动满足 (后端逻辑也是这样)
 */
export function isSystemAdmin() {
  if (isSuperAdmin()) return true
  return getUserRoleCodes().includes('admin')
}

/**
 * 是否能管理整个组织内的数据 (用于显示增删改等按钮)
 * 超管 OR 系统管理员
 */
export function canManageTenant() {
  return isSuperAdmin() || isSystemAdmin()
}

/**
 * 当前用户的组织 ID（可能为 null，表示未分配组织）
 */
export function getUserTenantId() {
  const t = getCurrentTenant()
  return t?.id ?? null
}

/**
 * 当前用户所属组织名称
 */
export function getUserTenantName() {
  const t = getCurrentTenant()
  return t?.name ?? '未分配组织'
}

/**
 * 是否是 DataCenterMember 特色角色 (区域主管/现场主管/组员)
 */
export function isSpecialRole() {
  const codes = new Set(getUserRoleCodes())
  return codes.has('site-region') || codes.has('site-manager') || codes.has('employee')
}

