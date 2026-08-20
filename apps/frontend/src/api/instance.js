/**
 * 数据库实例管理 API
 */
import request from './request'

export const instanceApi = {
  // ==================== 部门 ====================
  /**
   * 获取部门列表
   */
  listDepartments: (params) => {
    return request.get('/v1/instance/departments/', { params })
  },

  /**
   * 获取部门详情
   */
  getDepartment: (id) => {
    return request.get(`/v1/instance/departments/${id}/`)
  },

  /**
   * 创建部门
   */
  createDepartment: (data) => {
    return request.post('/v1/instance/departments/', data)
  },

  /**
   * 更新部门
   */
  updateDepartment: (id, data) => {
    return request.put(`/v1/instance/departments/${id}/`, data)
  },

  /**
   * 删除部门
   */
  deleteDepartment: (id) => {
    return request.delete(`/v1/instance/departments/${id}/`)
  },

  /**
   * 获取部门下拉选项
   */
  getDepartmentOptions: () => {
    return request.get('/v1/instance/departments/select_options/')
  },

  // ==================== 集群 ====================
  /**
   * 获取集群列表
   */
  listClusters: (params) => {
    return request.get('/v1/instance/clusters/', { params })
  },

  /**
   * 获取集群详情
   */
  getCluster: (id) => {
    return request.get(`/v1/instance/clusters/${id}/`)
  },

  /**
   * 创建集群
   */
  createCluster: (data) => {
    return request.post('/v1/instance/clusters/', data)
  },

  /**
   * 更新集群
   */
  updateCluster: (id, data) => {
    return request.put(`/v1/instance/clusters/${id}/`, data)
  },

  /**
   * 删除集群
   */
  deleteCluster: (id) => {
    return request.delete(`/v1/instance/clusters/${id}/`)
  },

  /**
   * 获取集群下拉选项
   */
  getClusterOptions: () => {
    return request.get('/v1/instance/clusters/select_options/')
  },

  // ==================== 实例 ====================
  /**
   * 获取实例列表
   */
  listInstances: (params) => {
    return request.get('/v1/instance/instances/', { params })
  },

  /**
   * 获取实例详情
   */
  getInstance: (id) => {
    return request.get(`/v1/instance/instances/${id}/`)
  },

  /**
   * 创建实例
   */
  createInstance: (data) => {
    return request.post('/v1/instance/instances/', data)
  },

  /**
   * 更新实例
   */
  updateInstance: (id, data) => {
    return request.put(`/v1/instance/instances/${id}/`, data)
  },

  /**
   * 删除实例
   */
  deleteInstance: (id) => {
    return request.delete(`/v1/instance/instances/${id}/`)
  },

  /**
   * 探测单个实例端口
   */
  probeInstance: (id) => {
    return request.post(`/v1/instance/instances/${id}/probe/`)
  },

  /**
   * 批量探测实例端口
   */
  probeBatch: (instanceIds) => {
    return request.post('/v1/instance/instances/probe_batch/', { instance_ids: instanceIds })
  },

  /**
   * 获取实例统计汇总
   */
  getInstanceSummary: () => {
    return request.get('/v1/instance/instances/summary/')
  },

  // ==================== 账号 ====================
  /**
   * 获取账号列表
   */
  listAccounts: (params) => {
    return request.get('/v1/instance/accounts/', { params })
  },

  /**
   * 获取账号详情
   */
  getAccount: (id) => {
    return request.get(`/v1/instance/accounts/${id}/`)
  },

  /**
   * 创建账号
   */
  createAccount: (data) => {
    return request.post('/v1/instance/accounts/', data)
  },

  /**
   * 更新账号
   */
  updateAccount: (id, data) => {
    return request.put(`/v1/instance/accounts/${id}/`, data)
  },

  /**
   * 删除账号
   */
  deleteAccount: (id) => {
    return request.delete(`/v1/instance/accounts/${id}/`)
  },

  /**
   * 获取账号密码
   */
  getAccountPassword: (id) => {
    return request.get(`/v1/instance/accounts/${id}/password/`)
  },

  /**
   * 轮换账号密码
   */
  rotateAccountPassword: (id) => {
    return request.post(`/v1/instance/accounts/${id}/rotate_password/`)
  },

  // ==================== 统计 ====================
  /**
   * 获取统计列表
   */
  listStats: (params) => {
    return request.get('/v1/instance/stats/', { params })
  },

  /**
   * 获取统计详情
   */
  getStats: (id) => {
    return request.get(`/v1/instance/stats/${id}/`)
  },

  // ==================== 探测日志 ====================
  /**
   * 获取探测日志列表
   */
  listProbeLogs: (params) => {
    return request.get('/v1/instance/probe-logs/', { params })
  },
}

export default instanceApi
