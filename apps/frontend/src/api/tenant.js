import request from './request'

// ============ 组织管理 ============
export const tenantApi = {
  // 组织列表
  list: (params) => request.get('/v1/system/tenants/', { params }),
  // 创建组织
  create: (data) => request.post('/v1/system/tenants/', data),
  // 组织详情
  detail: (id) => request.get(`/v1/system/tenants/${id}/`),
  // 更新组织
  update: (id, data) => request.put(`/v1/system/tenants/${id}/`, data),
  // 删除组织
  delete: (id) => request.delete(`/v1/system/tenants/${id}/`),
  // 组织统计
  stats: (id) => request.get(`/v1/system/tenants/${id}/stats/`),
  // 简单列表（用于下拉选择）
  simpleList: () => request.get('/v1/system/tenants/simple/'),
  // 组织选项
  options: () => request.get('/v1/system/tenant-options/'),
  // 获取组织用户列表
  listUsers: (id, params) => request.get(`/v1/system/tenants/${id}/accounts/`, { params }),
  // 添加组织用户
  addUser: (id, data) => request.post(`/v1/system/tenants/${id}/accounts/`, data),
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

export default tenantApi
