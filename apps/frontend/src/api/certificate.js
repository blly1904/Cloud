/**
 * 域名与SSL证书 API
 */
import request from './request'

export const certificateApi = {
  // ==================== 业务线 ====================
  /**
   * 获取业务线列表
   */
  listBusinessLines: (params) => {
    return request.get('/v1/certificate/business-lines/', { params })
  },

  /**
   * 获取业务线详情
   */
  getBusinessLine: (id) => {
    return request.get(`/v1/certificate/business-lines/${id}/`)
  },

  /**
   * 创建业务线
   */
  createBusinessLine: (data) => {
    return request.post('/v1/certificate/business-lines/', data)
  },

  /**
   * 更新业务线
   */
  updateBusinessLine: (id, data) => {
    return request.put(`/v1/certificate/business-lines/${id}/`, data)
  },

  /**
   * 删除业务线
   */
  deleteBusinessLine: (id) => {
    return request.delete(`/v1/certificate/business-lines/${id}/`)
  },

  // ==================== 域名 ====================
  /**
   * 获取域名列表
   */
  listDomains: (params) => {
    return request.get('/v1/certificate/domains/', { params })
  },

  /**
   * 获取域名详情
   */
  getDomain: (id) => {
    return request.get(`/v1/certificate/domains/${id}/`)
  },

  /**
   * 创建域名
   */
  createDomain: (data) => {
    return request.post('/v1/certificate/domains/', data)
  },

  /**
   * 更新域名
   */
  updateDomain: (id, data) => {
    return request.put(`/v1/certificate/domains/${id}/`, data)
  },

  /**
   * 删除域名
   */
  deleteDomain: (id) => {
    return request.delete(`/v1/certificate/domains/${id}/`)
  },

  /**
   * 获取域名下拉选项
   */
  getDomainOptions: () => {
    return request.get('/v1/certificate/domains/select_options/')
  },

  // ==================== 证书 ====================
  /**
   * 获取证书列表
   */
  listCertificates: (params) => {
    return request.get('/v1/certificate/certificates/', { params })
  },

  /**
   * 获取证书详情
   */
  getCertificate: (id) => {
    return request.get(`/v1/certificate/certificates/${id}/`)
  },

  /**
   * 创建证书（上传文件）
   */
  createCertificate: (data) => {
    const formData = new FormData()
    formData.append('domain_id', data.domain_id)
    formData.append('cert_type', data.cert_type)
    formData.append('cert_file', data.cert_file)
    formData.append('private_key_file', data.private_key_file)
    formData.append('auto_renew', data.auto_renew || false)
    return request.post('/v1/certificate/certificates/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  /**
   * 更新证书
   */
  updateCertificate: (id, data) => {
    return request.put(`/v1/certificate/certificates/${id}/`, data)
  },

  /**
   * 删除证书
   */
  deleteCertificate: (id) => {
    return request.delete(`/v1/certificate/certificates/${id}/`)
  },

  /**
   * 获取证书私钥（需特殊权限）
   */
  getCertificatePrivateKey: (id) => {
    return request.get(`/v1/certificate/certificates/${id}/private_key/`)
  },

  /**
   * 手动检测证书
   */
  verifyCertificate: (id) => {
    return request.post(`/v1/certificate/certificates/${id}/verify/`)
  },

  /**
   * 检测域名证书状态
   */
  checkCertificate: (domain, port = 443) => {
    return request.get('/v1/certificates/check/', { params: { domain, port } })
  },

  // ==================== 证书统计 ====================
  /**
   * 获取证书统计列表
   */
  listStats: (params) => {
    return request.get('/v1/certificate/stats/', { params })
  },

  /**
   * 获取证书统计详情
   */
  getStats: (id) => {
    return request.get(`/v1/certificate/stats/${id}/`)
  },
}

export default certificateApi
