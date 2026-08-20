/**
 * 服务健康 API
 */
import request from './request'

export const serviceApi = {
  // ==================== 团队 ====================
  /**
   * 获取团队列表
   */
  listTeams: (params) => {
    return request.get('/v1/health/teams/', { params })
  },

  /**
   * 获取团队下拉选项
   */
  getTeamOptions: () => {
    return request.get('/v1/health/teams/options/')
  },

  /**
   * 创建团队
   */
  createTeam: (data) => {
    return request.post('/v1/health/teams/', data)
  },

  /**
   * 更新团队
   */
  updateTeam: (id, data) => {
    return request.put(`/v1/health/teams/${id}/`, data)
  },

  /**
   * 删除团队
   */
  deleteTeam: (id) => {
    return request.delete(`/v1/health/teams/${id}/`)
  },

  // ==================== 服务 ====================
  /**
   * 获取服务列表
   */
  listServices: (params) => {
    return request.get('/v1/health/services/', { params })
  },

  /**
   * 获取服务详情
   */
  getService: (id) => {
    return request.get(`/v1/health/services/${id}/`)
  },

  /**
   * 创建服务
   */
  createService: (data) => {
    return request.post('/v1/health/services/', data)
  },

  /**
   * 更新服务
   */
  updateService: (id, data) => {
    return request.put(`/v1/health/services/${id}/`, data)
  },

  /**
   * 删除服务
   */
  deleteService: (id) => {
    return request.delete(`/v1/health/services/${id}/`)
  },

  /**
   * 手动触发健康检查
   */
  healthCheck: (id, data = {}) => {
    return request.post(`/v1/health/services/${id}/health_check/`, data)
  },

  /**
   * Token 管理（生成/查看）
   */
  manageToken: (id, action) => {
    return request.post(`/v1/health/services/${id}/token/`, { action })
  },

  /**
   * 获取所有服务的健康率统计
   */
  getServiceStats: (params) => {
    return request.get('/v1/health/services/stats/', { params })
  },

  // ==================== 日志 ====================
  /**
   * 获取健康检查日志列表
   */
  listLogs: (params) => {
    return request.get('/v1/health/logs/', { params })
  },

  /**
   * 获取日志详情
   */
  getLog: (id) => {
    return request.get(`/v1/health/logs/${id}/`)
  },

  // ==================== 统计 ====================
  /**
   * 获取健康率统计
   */
  listStats: (params) => {
    return request.get('/v1/health/stats/', { params })
  },

  // ==================== 批量 ====================
  /**
   * 批量健康检查
   */
  batchHealthCheck: (data) => {
    return request.post('/v1/health/batch-check/', data)
  },
}