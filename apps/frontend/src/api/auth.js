import request from './request'

export const authApi = {
  login: (data) => {
    return request.post('/v1/auth/login', data)
  },
  logout: () => {
    return request.post('/v1/auth/logout')
  },
  me: () => {
    return request.get('/v1/auth/me')
  },
  changePassword: (data) => {
    return request.post('/v1/auth/change-password', data)
  },
  /**
   * 切换当前活跃组织（仅超管可用）
   * @param {number} tenantId - 要切换到的组织 ID
   */
  switchTenant: (tenantId) => {
    return request.post('/v1/auth/switch-tenant', { tenant_id: tenantId })
  },
  /**
   * SSO 单点登录
   * @param {string} identifier - 用户标识（mobile/userId/account_name）
   * @param {object} options - 可选参数
   * @param {string} options.authToken - dcops AuthToken（JWT），可选
   * @param {string} options.userId - dcops UserId（用于 dcops 验证），可选
   */
  ssoLogin: (identifier, options = {}) => {
    const { authToken, userId } = options
    const headers = {}
    if (authToken) {
      headers.authToken = authToken
    }
    const params = {}
    if (userId) {
      params.userId = userId
    }
    return request.get(`/v1/auth/sso/${encodeURIComponent(identifier)}`, {
      params,
      headers,
      silentError: true  // SSO 失败时不要全局拦截跳转
    })
  }
}
