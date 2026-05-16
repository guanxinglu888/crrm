import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: Number(import.meta.env.VITE_API_TIMEOUT) || 30000
})

let isRedirecting = false
let isRefreshing = false
let failedQueue = []

const pendingRequests = new Map()

function processQueue(error, token = null) {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

function generateReqKey(config) {
  return [config.method, config.url, JSON.stringify(config.params || {}), JSON.stringify(config.data || {})].join('&')
}

const RETRY_STATUS_CODES = [408, 429, 500, 502, 503, 504]
const MAX_RETRY_COUNT = 2
const RETRY_DELAY_MS = 1000

async function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = 'Bearer ' + token
    }
    const reqKey = generateReqKey(config)
    if (pendingRequests.has(reqKey)) {
      pendingRequests.get(reqKey)?.abort()
      pendingRequests.delete(reqKey)
    }
    const controller = new AbortController()
    config.signal = controller.signal
    pendingRequests.set(reqKey, controller)

    config._retryCount = config._retryCount || 0
    config._reqKey = reqKey
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  (response) => {
    const reqKey = response.config._reqKey || generateReqKey(response.config)
    pendingRequests.delete(reqKey)
    if (response.config.responseType === 'blob') {
      return response
    }
    const res = response.data
    // Support both {code: 200} and {success: true} response formats
    const isSuccess = (res.code !== undefined && res.code === 200) || 
                      (res.success !== undefined && res.success === true)
    if (!isSuccess) {
      const errorMsg = res.message || res.detail || '请求失败'
      ElMessage.error(errorMsg)
      return Promise.reject(new Error(errorMsg))
    }
    return res
  },
  async (error) => {
    const config = error.config
    if (config) {
      const reqKey = config._reqKey || generateReqKey(config)
      pendingRequests.delete(reqKey)
    }

    if (error.code === 'ERR_CANCELED') {
      return Promise.reject(error)
    }

    if (error.name === 'CanceledError' || error.message === 'canceled') {
      return Promise.reject(error)
    }

    if (config && RETRY_STATUS_CODES.includes(error?.response?.status) && config._retryCount < MAX_RETRY_COUNT) {
      config._retryCount++
      await sleep(RETRY_DELAY_MS * config._retryCount)
      try {
        const newController = new AbortController()
        config.signal = newController.signal
        if (config._reqKey) {
          pendingRequests.set(config._reqKey, newController)
        }
        return await request(config)
      } catch (e) {
        return Promise.reject(e)
      }
    }

    if (error.response?.status === 401) {
      const originalRequest = error.config

      if (originalRequest.url && originalRequest.url.includes('/auth/refresh')) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        if (!isRedirecting) {
          isRedirecting = true
          ElMessage.warning('登录已过期，请重新登录')
          router.push('/login').finally(() => {
            setTimeout(() => { isRedirecting = false }, 3000)
          })
        }
        return Promise.reject(error)
      }

      // 正在刷新中，将请求加入队列等待
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then((token) => {
          originalRequest.headers.Authorization = 'Bearer ' + token
          return request(originalRequest)
        }).catch((err) => {
          return Promise.reject(err)
        })
      }

      // 开始刷新token
      isRefreshing = true

      try {
        const oldToken = localStorage.getItem('token')
        if (oldToken) {
          const refreshRes = await axios.post(
            (import.meta.env.VITE_API_BASE_URL || '/api') + '/auth/refresh',
            { token: oldToken },
            { timeout: 10000 }
          )

          if (refreshRes.data && refreshRes.data.code === 200) {
            const newToken = refreshRes.data.data.access_token
            localStorage.setItem('token', newToken)

            // 更新所有待重试请求的token
            originalRequest.headers.Authorization = 'Bearer ' + newToken
            processQueue(null, newToken)

            return request(originalRequest)
          }
        }
      } catch (refreshError) {
        // 刷新失败，清空队列并跳转登录
        processQueue(refreshError, null)
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        if (!isRedirecting) {
          isRedirecting = true
          ElMessage.warning('登录已过期，请重新登录')
          router.push('/login').finally(() => {
            setTimeout(() => { isRedirecting = false }, 3000)
          })
        }
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }

      // 刷新失败或无token，跳转登录
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      if (!isRedirecting) {
        isRedirecting = true
        ElMessage.warning('登录已过期，请重新登录')
        router.push('/login').finally(() => {
          setTimeout(() => { isRedirecting = false }, 3000)
        })
      }
    } else if (error.response?.status === 403) {
      ElMessage.error('没有操作权限')
    } else if (error.response?.status === 404) {
      ElMessage.error('请求的资源不存在')
    } else if (error.response?.status === 422) {
      const detail = error.response?.data?.detail
      if (Array.isArray(detail)) {
        ElMessage.error('数据验证失败: ' + detail.map(d => d.msg).join(', '))
      } else {
        ElMessage.error('数据验证失败')
      }
    } else if (error.response?.status >= 500) {
      ElMessage.error('服务器错误，请稍后重试')
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请重试')
    } else if (!error.response) {
      ElMessage.error('网络连接失败，请检查网络')
    } else {
      ElMessage.error(error.response?.data?.detail || error.response?.data?.message || '请求失败')
    }
    return Promise.reject(error)
  }
)

router.afterEach(() => {
  pendingRequests.forEach((controller) => controller.abort())
  pendingRequests.clear()
})

export function cancelPendingRequests() {
  pendingRequests.forEach((controller) => controller.abort())
  pendingRequests.clear()
}

export default request
