import axios from 'axios'
import { MessagePlugin } from 'tdesign-vue-next'
import qs from 'qs'
import router from '@/router'

// 错误类型枚举
const ErrorType = {
  AUTH: "AUTH", // 401 - 认证错误
  PERMISSION: "PERMISSION", // 403 - 权限错误
  SERVER: "SERVER", // 500+ - 服务器错误
  NETWORK: "NETWORK", // 网络断开
  TIMEOUT: "TIMEOUT", // 请求超时
  BUSINESS: "BUSINESS", // 业务错误
  BAD_REQUEST: "BAD_REQUEST" // 400 - 参数错误
}

// 自定义 API 错误类
class ApiError extends Error {
  constructor(type, code, message, originalError) {
    super(message)
    this.type = type
    this.code = code
    this.originalError = originalError
    this.name = "ApiError"
  }
}

// 防止多次跳转登录页
let isRedirecting = false

// 重置跳转状态（当用户重新登录成功时调用）
export function resetAuthState() {
  isRedirecting = false
}

// 清除认证信息
function clearAuth() {
  localStorage.removeItem("token")
  localStorage.removeItem("account")
  localStorage.removeItem("tenant_id")
}

// 根据 HTTP 状态码和业务 code 判断错误类型
function getErrorType(status, code) {
  // 认证错误
  if (status === 401 || code === 401) return ErrorType.AUTH
  // 权限错误
  if (status === 403 || code === 403) return ErrorType.PERMISSION
  // 参数错误
  if (status === 400 || code === 400) return ErrorType.BAD_REQUEST
  // 服务器错误
  if (status >= 500) return ErrorType.SERVER
  // 网络错误
  if (status === -1 || code === "ERR_NETWORK") return ErrorType.NETWORK
  // 超时错误
  if (code === "ECONNABORTED" || status === 408) return ErrorType.TIMEOUT
  // 其他业务错误
  return ErrorType.BUSINESS
}

// 获取错误消息
function getErrorMessage(data, defaultMessage) {
  return (
    data?.message || data?.error || data?.detail || data?.msg || defaultMessage
  )
}

// 错误处理策略
const errorStrategy = {
  // 认证错误：清除登录态，跳转登录页
  [ErrorType.AUTH]: () => {
    if (!isRedirecting) {
      isRedirecting = true
      clearAuth()
      router.push("/login")
    }
    return null // 不显示提示，避免与跳转冲突
  },

  // 权限错误：显示警告
  [ErrorType.PERMISSION]: (error) => {
    MessagePlugin.warning(error.message || "没有操作权限")
    return error
  },

  // 参数错误：显示警告
  [ErrorType.BAD_REQUEST]: (error) => {
    MessagePlugin.warning(error.message || "请求参数错误")
    return error
  },

  // 服务器错误：显示错误提示
  [ErrorType.SERVER]: () => {
    MessagePlugin.error("服务器异常，请稍后重试")
    return null
  },

  // 网络错误：显示错误提示
  [ErrorType.NETWORK]: () => {
    MessagePlugin.error("网络连接异常，请检查网络")
    return null
  },

  // 超时错误：显示警告
  [ErrorType.TIMEOUT]: () => {
    MessagePlugin.warning("请求超时，请重试")
    return null
  },

  // 业务错误：显示后端返回的消息
  [ErrorType.BUSINESS]: (error) => {
    // 如果配置了 silentError，则不显示提示
    if (error.config?.silentError) {
      return error
    }
    MessagePlugin.error(error.message || "操作失败")
    return error
  }
}

const apiBaseURL = `${import.meta.env.BASE_URL.replace(/\/$/, "")}/api`

const service = axios.create({
  baseURL: apiBaseURL,
  timeout: 60000,
  paramsSerializer: (params) => {
    return qs.stringify(params, { arrayFormat: "repeat" })
  }
})

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token")
    if (token) {
      config.headers["Authorization"] = token.startsWith('Bearer ') ? token : `Bearer ${token}`
    }
    // 添加组织 ID 到请求头（如果有的话）
    const tenantId = localStorage.getItem("tenant_id")
    if (tenantId) {
      config.headers["X-Tenant-ID"] = tenantId
    }
    return config
  },
  (error) => {
    console.error("请求配置错误:", error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response) => {
    // 如果是 blob 类型，返回 response.data
    if (response.config.responseType === "blob") {
      return {
        data: response.data,
        headers: response.headers
      }
    }
    const res = response.data
    // 204 No Content 没有响应体，直接返回
    if (response.status === 204) {
      return response
    }
    // 业务层面的错误（通过 HTTP 状态码判断，2xx 为成功）
    // 注意：避免将业务数据中的 code 字段误判为错误码（如业务线的 code: "operation"）
    if (response.status >= 400) {
      console.log('[API Error] HTTP status:', response.status, res)
      const errorType = getErrorType(response.status, null)
      const apiError = new ApiError(
        errorType,
        response.status,
        res.message || res.detail || res.error || "请求失败",
        null
      )
      apiError.config = response.config

      const handler = errorStrategy[errorType]
      if (handler) {
        handler(apiError)
      }
      return Promise.reject(apiError)
    }
    return res
  },
  (error) => {
    // 判断是否为取消的请求
    if (axios.isCancel(error)) {
      return Promise.reject(error)
    }

    const status = error.response?.status || (error.code === "ECONNABORTED" ? 408 : -1)
    const businessCode = error.response?.data?.code
    const defaultMessage = error.message || "请求失败"
    const message = getErrorMessage(error.response?.data, defaultMessage)

    const errorType = getErrorType(status, businessCode)
    const apiError = new ApiError(errorType, businessCode, message, error)
    apiError.config = error.config
    apiError.status = status

    // 执行对应策略
    const handler = errorStrategy[errorType]
    if (handler) {
      handler(apiError)
    }

    return Promise.reject(apiError)
  }
)

export { service, ApiError, ErrorType }
export default service
