/**
 * 定时任务管理模块 API
 */
import request from './request'

const BASE_URL = '/v1/scheduled-task'

export const scheduledTaskApi = {
  // 获取任务列表
  getList: (params) => {
    return request.get(`${BASE_URL}/`, { params })
  },

  // 获取单条任务详情
  getDetail: (id) => {
    return request.get(`${BASE_URL}/${id}/`)
  },

  // 新增任务
  create: (data) => {
    return request.post(`${BASE_URL}/`, data)
  },

  // 更新任务
  update: (id, data) => {
    return request.put(`${BASE_URL}/${id}/`, data)
  },

  // 删除任务（软删除）
  delete: (id) => {
    return request.delete(`${BASE_URL}/${id}/`)
  },

  // 启用/禁用任务
  toggle: (id) => {
    return request.post(`${BASE_URL}/${id}/toggle/`)
  },

  // 手动立即执行任务
  // kwargs: 传给 Celery 任务的 kwargs 字典（如 { instance_id: 12 }）
  runNow: (id, kwargs = {}) => {
    return request.post(`${BASE_URL}/${id}/run/`, { kwargs })
  },

  // 恢复已删除任务
  restore: (id) => {
    return request.post(`${BASE_URL}/${id}/restore/`)
  },

  // 获取任务执行日志
  getLogs: (params) => {
    return request.get(`${BASE_URL}/logs/`, { params })
  },

  // 获取执行明细日志
  getLogEntries: (params) => {
    return request.get(`${BASE_URL}/logs/entries/`, { params })
  },

  // 批量删除执行日志
  batchDeleteLogs: (data) => {
    return request.post(`${BASE_URL}/logs/delete/`, data)
  },
}
