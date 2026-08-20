import request from './request'

export const accountApi = {
  list: (params) => request.get('/v1/system/accounts', { params }),
  create: (data) => request.post('/v1/system/accounts/create', data),
  createBatch: (data) => request.post('/v1/system/accounts/create-batch', data),
  detail: (id) => request.get(`/v1/system/accounts/${id}`),
  update: (id, data) => request.put(`/v1/system/accounts/${id}`, data),
  disable: (id) => request.delete(`/v1/system/accounts/${id}`),
  enable: (id) => request.post(`/v1/system/accounts/${id}/enable`),
  assignRoles: (id, data) => request.post(`/v1/system/accounts/${id}/roles`, data),
  resetPassword: (id, password) => request.post(`/v1/system/accounts/${id}/reset-password`, { password }),
  permanentDelete: (id) => request.delete(`/v1/system/accounts/${id}/permanent-delete`),
  // 导出用户
  export: (params) => {
    return request.get('/v1/system/accounts/export/', { params, responseType: 'blob' })
  },
  // 导入用户
  importExcel: (formData) => {
    return request.post('/v1/system/accounts/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // 下载导入模板
  downloadTemplate: () => {
    return request.get('/v1/system/accounts/import/template/', { responseType: 'blob' })
  },
}

// ============ 角色管理 ============
export const systemRoleApi = {
  list: (params) => request.get('/v1/system/roles', { params }),
  create: (data) => request.post('/v1/system/roles/create', data),
  detail: (id) => request.get(`/v1/system/roles/${id}`),
  update: (id, data) => request.put(`/v1/system/roles/${id}`, data),
  delete: (id) => request.delete(`/v1/system/roles/${id}`),
  assignPermissions: (id, data) => request.post(`/v1/system/roles/${id}/permissions`, data),
  // 导出角色
  export: (params) => {
    return request.get('/v1/system/roles/export/', { params, responseType: 'blob' })
  },
  // 导入角色
  importExcel: (formData) => {
    return request.post('/v1/system/roles/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // 下载导入模板
  downloadTemplate: () => {
    return request.get('/v1/system/roles/import/template/', { responseType: 'blob' })
  },
}

// ============ 组织管理 ============
export const tenantApi = {
  list: (params) => request.get('/v1/system/tenants/', { params }),
  detail: (id) => request.get(`/v1/system/tenants/${id}/`),
  create: (data) => request.post('/v1/system/tenants/', data),
  update: (id, data) => request.put(`/v1/system/tenants/${id}/`, data),
  delete: (id) => request.delete(`/v1/system/tenants/${id}/`),
  // 导出组织
  export: (params) => {
    return request.get('/v1/system/tenants/export/', { params, responseType: 'blob' })
  },
  // 导入组织
  importExcel: (formData) => {
    return request.post('/v1/system/tenants/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // 下载导入模板
  downloadTemplate: () => {
    return request.get('/v1/system/tenants/import/template/', { responseType: 'blob' })
  },
}

// ============ 权限 ============
export const systemPermApi = {
  tree: () => request.get('/v1/system/permissions/tree'),
  list: (params) => request.get('/v1/system/permissions', { params }),
  modules: () => request.get('/v1/system/permissions/modules'),
  create: (data) => request.post('/v1/system/permissions', data),
  detail: (id) => request.get(`/v1/system/permissions/${id}`),
  update: (id, data) => request.put(`/v1/system/permissions/${id}`, data),
  delete: (id) => request.delete(`/v1/system/permissions/${id}`),
  // 导出权限
  export: (params) => {
    return request.get('/v1/system/permissions/export/', { params, responseType: 'blob' })
  },
  // 导入权限
  importExcel: (formData) => {
    return request.post('/v1/system/permissions/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // 下载导入模板
  downloadTemplate: () => {
    return request.get('/v1/system/permissions/import/template/', { responseType: 'blob' })
  },
}

// ============ 系统配置 ============
export const systemConfigApi = {
  list: (params) => request.get('/v1/system/configs', { params }),
  update: (items) => request.put('/v1/system/configs/update', { items }),
}

// ============ 平台品牌配置 ============
export const platformConfigApi = {
  get: () => request.get('/v1/system/configs/platform/'),
  update: (data) => request.put('/v1/system/configs/platform/', data),
  uploadLogo: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/v1/system/logo/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  deleteLogo: () => request.delete('/v1/system/logo/upload/'),
}

// ============ 操作日志 ============
export const systemLogApi = {
  list: (params) => request.get('/v1/system/logs', { params }),
  detail: (id) => request.get(`/v1/system/logs/${id}`),
  rawResponse: (id) => request.get(`/v1/system/logs/${id}?raw=1`),
  delete: (id) => request.delete(`/v1/system/logs/${id}/delete`),
  batchDelete: (ids) => request.post('/v1/system/logs/batch-delete', { ids }),
  clear: () => request.delete('/v1/system/logs/clear'),
  export: (params) => request.get('/v1/system/logs/export', { params, responseType: 'blob' }),
}

// ============ API Key 管理 ============
export const apiKeyApi = {
  list: (params) => request.get('/v1/system/api-keys/', { params }),
  create: (data) => request.post('/v1/system/api-keys/', data),
  update: (id, data) => request.put(`/v1/system/api-keys/${id}/`, data),
  delete: (id) => request.delete(`/v1/system/api-keys/${id}/`),
  toggle: (id) => request.post(`/v1/system/api-keys/${id}/toggle/`),
  regenerate: (id) => request.post(`/v1/system/api-keys/${id}/regenerate/`),
  statistics: () => request.get('/v1/system/api-keys/statistics/'),
}

// 导出所有 API
export default {
  accountApi,
  systemRoleApi,
  systemPermApi,
  systemLogApi,
  systemConfigApi,
  apiKeyApi,
  tenantApi,
}
