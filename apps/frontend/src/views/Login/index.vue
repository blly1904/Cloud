<template>
  <div class="login-page">
    <main class="login-main">
      <!-- SSO 加载中 -->
      <div v-if="ssoLoading" class="sso-loading">
        <div class="loading-spinner"></div>
        <p>正在登录...</p>
      </div>

      <!-- 登录表单 -->
      <section v-else class="login-form-section">
        <div class="form-inner">
          <img
            v-if="platformConfig.platform_logo"
            :src="fullLoginLogoUrl"
            alt="Company Logo"
            class="form-logo"
          />
          <img
            v-else
            src="@/assets/logo-trans.png"
            alt="Company Logo"
            class="form-logo"
          />
          <h1 class="intro-title">{{ platformConfig.login_title || platformConfig.platform_name }}</h1>
          <p v-if="platformConfig.login_subtitle" class="intro-subtitle">{{ platformConfig.login_subtitle }}</p>

          <form @submit.prevent="handleSubmit" class="login-form">
            <div class="form-item">
              <input
                v-model="formData.account_name"
                type="text"
                placeholder="请输入账户、企微账号或邮箱"
                class="custom-input"
              />
            </div>

            <div class="form-item">
              <input
                v-model="formData.password"
                type="password"
                placeholder="请输入密码"
                class="custom-input"
              />
            </div>

            <div class="form-item captcha-row">
              <input
                v-model="formData.captcha"
                type="text"
                placeholder="请输入验证码"
                class="custom-input captcha-input"
                maxlength="4"
              />
              <canvas
                ref="captchaCanvas"
                class="captcha-canvas"
                width="100"
                height="40"
                @click="refreshCaptcha"
              />
            </div>

            <div class="form-options">
              <t-checkbox v-model="formData.remember">记住账号</t-checkbox>
              <t-link theme="primary" hover="underline">忘记密码？</t-link>
            </div>

            <div class="form-submit">
              <t-button
                type="submit"
                theme="primary"
                size="large"
                block
                :loading="loading"
              >
                登录
              </t-button>
            </div>

            <div class="form-divider">
              <span>其他登录方式</span>
            </div>

          </form>
        </div>
      </section>
    </main>

    <footer class="login-footer">
      <div class="footer-center">
        <span class="copyright">{{ platformConfig.platform_copyright || 'Copyright © 2026. All Rights Reserved.' }}</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import { authApi } from '@/api/auth'
import { resetAuthState } from '@/api/request'
import { getPlatformConfig, loadPlatformConfig } from '@/utils/platformConfig'

const router = useRouter()
const route = useRoute()
const loading = ref(false)
const captchaCanvas = ref(null)
const captchaText = ref('')
const ssoLoading = ref(true)

// 平台配置
const platformConfig = reactive(getPlatformConfig())

// Logo 完整 URL
const fullLoginLogoUrl = computed(() => {
  const logo = platformConfig.platform_logo
  if (!logo) return ''
  if (logo.startsWith('http') || logo.startsWith('/api/media/')) return logo
  return `/api/media/${logo.replace(/^\//, '')}`
})

// 加载平台配置
const initPlatformConfig = async () => {
  await loadPlatformConfig()
  Object.assign(platformConfig, getPlatformConfig())
}

const formData = reactive({
  account_name: '',
  password: '',
  captcha: '',
  remember: false
})

// 监听 postMessage（wujie 嵌入时可能通过此方式传递参数）
const handleMessage = (event) => {
  console.log('收到 postMessage:', event.data)

  // 检查是否有 mobile 参数
  const data = event.data
  if (data && data.mobile) {
    console.log('从 postMessage 获取到 mobile:', data.mobile)
    handleSSOLogin(data.mobile)
  }
}

// 腾讯 SSO 自动登录
const handleSSOLogin = async (mobile, dcopsInfo = null) => {
  loading.value = true
  ssoLoading.value = true
  console.log('开始 SSO 登录，identifier:', mobile, 'dcopsInfo:', dcopsInfo)

  // 从 dcops localStorage 拿 AuthToken 和 UserId（安全机制）
  const authToken = dcopsInfo?.authToken || localStorage.getItem('AuthToken') || ''
  const userId = dcopsInfo?.userId || localStorage.getItem('UserId') || ''
  console.log('AuthToken 长度:', authToken?.length || 0)
  console.log('UserId:', userId)

  try {
    console.log('调用 SSO 登录接口...')
    const res = await authApi.ssoLogin(mobile, {
      authToken,
      userId,
    })
    console.log('SSO 登录响应:', res)

    if (!res.data?.token) {
      console.error('响应数据格式错误:', res)
      throw new Error('SSO 登录响应数据格式错误')
    }

    console.log('SSO 登录成功，保存 token...')
    localStorage.setItem('token', res.data.token)
    localStorage.setItem('account', JSON.stringify(res.data.account))

    // 重置认证状态
    resetAuthState()

    // 保存组织信息
    if (res.data.account?.tenant) {
      localStorage.setItem('tenant_id', res.data.account.tenant.id)
      localStorage.setItem('tenant_name', res.data.account.tenant.name)
      localStorage.setItem('tenant_code', res.data.account.tenant.code)
    }

    console.log('准备跳转到 /profile')
    MessagePlugin.success('登录成功，即将跳转...')

    // 检查是否需要强制修改密码
    if (res.data.account?.password_changed === false) {
      console.log('首次登录，需要修改密码')
      router.replace('/change-password')
    } else {
      router.replace('/profile')
    }
  } catch (error) {
    console.error('SSO 登录失败:', error)
    console.error('错误详情:', error.response || error.message)
    const errorMsg = error.message || 'SSO 登录失败，请手动登录'
    MessagePlugin.error(errorMsg)
    ssoLoading.value = false
  } finally {
    loading.value = false
  }
}

// 生成随机验证码
const generateCaptcha = () => {
  const chars = '0123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz'
  let code = ''
  for (let i = 0; i < 4; i++) {
    code += chars.charAt(Math.floor(Math.random() * chars.length))
  }
  return code
}

// 绘制验证码
const drawCaptcha = (code) => {
  const canvas = captchaCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  // 清空画布
  ctx.fillStyle = '#f5f5f5'
  ctx.fillRect(0, 0, canvas.width, canvas.height)

  // 绘制干扰线
  for (let i = 0; i < 8; i++) {
    ctx.strokeStyle = `rgba(${Math.random() * 255}, ${Math.random() * 255}, ${Math.random() * 255}, 0.3)`
    ctx.lineWidth = 1
    ctx.beginPath()
    ctx.moveTo(Math.random() * canvas.width, Math.random() * canvas.height)
    ctx.lineTo(Math.random() * canvas.width, Math.random() * canvas.height)
    ctx.stroke()
  }

  // 绘制文字
  const chars = code.split('')
  const charWidth = (canvas.width / chars.length) * 0.8

  chars.forEach((char, index) => {
    const x = charWidth * index + charWidth / 2 + (canvas.width - charWidth * chars.length) / 2
    const y = canvas.height / 2 + (Math.random() - 0.5) * 6

    // 随机旋转
    const angle = (Math.random() - 0.5) * 0.4
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)

    // 随机颜色
    ctx.fillStyle = `rgb(${Math.floor(Math.random() * 100)}, ${Math.floor(Math.random() * 100)}, ${Math.floor(Math.random() * 100)})`
    ctx.font = 'bold 16px Arial, sans-serif'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(char, 0, 0)
    ctx.restore()
  })

  // 绘制噪点
  for (let i = 0; i < 30; i++) {
    ctx.fillStyle = `rgba(${Math.random() * 255}, ${Math.random() * 255}, ${Math.random() * 255}, 0.3)`
    ctx.fillRect(
      Math.random() * canvas.width,
      Math.random() * canvas.height,
      2,
      2
    )
  }
}

// 刷新验证码
const refreshCaptcha = () => {
  captchaText.value = generateCaptcha()
  drawCaptcha(captchaText.value)
}

// 初始化验证码和加载记住的账号
onMounted(async () => {
  // 先加载平台配置
  await initPlatformConfig()

  // 添加事件监听
  window.addEventListener('message', handleMessage)

  // 添加详细日志
  console.log('========== SSO 登录调试 ==========')
  console.log('当前 URL:', window.location.href)
  console.log('当前域名:', window.location.hostname)
  console.log('当前路径:', window.location.pathname)
  console.log('Referer:', document.referrer)
  console.log('=================================')

  // 输出 localStorage 调试（看 dcops 存了什么）
  console.log('localStorage 所有数据:', { ...localStorage })

  // 检查 URL 参数是否有 mobile（腾讯 SSO 登录）
  const urlParams = new URLSearchParams(window.location.search)
  let mobile = urlParams.get('mobile')
  const home = urlParams.get('home')

  console.log('URL 参数 - mobile:', mobile)
  console.log('URL 参数 - home:', home)

  // 方式二：从 wujie props 读取 mobile（dcops 嵌入场景）
  if (!mobile && window.$wujie?.props?.mobile) {
    mobile = window.$wujie.props.mobile
    console.log('从 wujie props 获取到 mobile:', mobile)
  }

  // 方式三：从 wujie bus 事件订阅（dcops 主动推送）
  if (!mobile && window.$wujie?.bus) {
    window.$wujie.bus.$on('login-success', (userInfo) => {
      console.log('从 wujie bus 收到用户信息:', userInfo)
      if (userInfo?.mobile) {
        handleSSOLogin(userInfo.mobile)
      }
    })
    console.log('已订阅 wujie bus 的 login-success 事件')
  }

  // 方式四：从父 window 读取（wujie 子应用场景下，父窗口可能是 dcops）
  if (!mobile && window.parent !== window) {
    try {
      const parentMobile = window.parent.$wujie?.props?.mobile
        || window.parent.localStorage?.getItem('mobile')
      if (parentMobile) {
        mobile = parentMobile
        console.log('从父窗口获取到 mobile:', mobile)
      }
    } catch (e) {
      console.log('跨域访问父窗口被拒绝（正常情况）:', e.message)
    }
  }

  // 方式五：从 localStorage 直接读取（wujie 子应用默认与主应用共享 localStorage）
  if (!mobile) {
    try {
      const userInfoStr = localStorage.getItem('userInfo')
      if (userInfoStr) {
        const userInfo = JSON.parse(userInfoStr)
        console.log('从 localStorage 获取到 userInfo:', userInfo)

        // 优先用 mobile 字段，没有就用 phone / phoneNum / username
        mobile = userInfo.mobile || userInfo.phone || userInfo.phoneNum
        if (!mobile) {
          // 没有手机号就用 UserId（兼容老门户模式）
          const userId = localStorage.getItem('UserId') || userInfo.username || userInfo.account_name
          if (userId) {
            console.log('从 localStorage 获取到 UserId（用户名）:', userId)
            mobile = userId  // 后端 SSO 接口已支持 username 查找
          }
        }
      }

      // 直接读 mobile 字段（如果有）
      if (!mobile) {
        const directMobile = localStorage.getItem('mobile')
        if (directMobile) {
          mobile = directMobile
          console.log('从 localStorage 直接获取到 mobile:', mobile)
        } else {
          // 兼容老门户模式：直接读 UserId
          const userId = localStorage.getItem('UserId')
          if (userId) {
            mobile = userId
            console.log('从 localStorage 直接获取到 UserId:', mobile)
          } else {
            // 兜底：读 QWUserid（企微 userid）
            const qwUserid = localStorage.getItem('QWUserid')
            if (qwUserid) {
              mobile = qwUserid
              console.log('从 localStorage 直接获取到 QWUserid:', mobile)
            }
          }
        }
      }
    } catch (e) {
      console.log('解析 localStorage userInfo 失败:', e.message)
    }
  }

  if (mobile) {
    // 腾讯 SSO 自动登录
    console.log('检测到 mobile 参数，开始 SSO 登录...')
    handleSSOLogin(mobile)
  } else {
    console.log('未检测到 mobile 参数，显示普通登录表单')
    // 正常显示登录表单
    ssoLoading.value = false

    // 加载记住的账号
    const savedAccount = localStorage.getItem('remembered_account')
    if (savedAccount) {
      try {
        const accountData = JSON.parse(savedAccount)
        formData.account_name = accountData.account_name || ''
        formData.remember = true
      } catch (e) {
        console.error('读取记住的账号失败:', e)
      }
    }
  }

  // 无论是否走 SSO，都先绘制一次验证码 canvas，避免空白
  // 等待下一个 tick，确保 canvas DOM 已挂载完成
  nextTick(() => {
    refreshCaptcha()
  })
})

// 清理事件监听
onUnmounted(() => {
  window.removeEventListener('message', handleMessage)
})

const handleSubmit = async () => {
  if (!formData.account_name || !formData.password) {
    MessagePlugin.warning('请输入账户名和密码')
    return
  }

  // 验证验证码
  if (!formData.captcha) {
    MessagePlugin.warning('请输入验证码')
    return
  }
  if (formData.captcha.toLowerCase() !== captchaText.value.toLowerCase()) {
    MessagePlugin.warning('验证码错误')
    formData.captcha = ''
    refreshCaptcha()
    return
  }

  loading.value = true
  try {
    const res = await authApi.login(formData)
    console.log('登录响应:', res)

    if (!res.data?.token) {
      throw new Error('登录响应数据格式错误')
    }

    localStorage.setItem('token', res.data.token)
    localStorage.setItem('account', JSON.stringify(res.data.account))

    // 记住账号功能
    if (formData.remember) {
      localStorage.setItem('remembered_account', JSON.stringify({
        account_name: formData.account_name
      }))
    } else {
      localStorage.removeItem('remembered_account')
    }

    // 重置认证状态（防止登录过期标记残留）
    resetAuthState()

    // 保存组织信息（如果有的话）
    if (res.data.account?.tenant) {
      localStorage.setItem('tenant_id', res.data.account.tenant.id)
      localStorage.setItem('tenant_name', res.data.account.tenant.name)
      localStorage.setItem('tenant_code', res.data.account.tenant.code)
    }

    MessagePlugin.success('登录成功，即将跳转...')

    // 检查是否需要强制修改密码
    if (res.data.account?.password_changed === false) {
      console.log('首次登录，需要修改密码')
      router.replace('/change-password')
    } else {
      // 使用 replace 模式跳转，避免在历史记录中留下登录页
      router.replace('/profile')
    }
  } catch (error) {
    console.error('登录失败:', error)
    MessagePlugin.error(error.message || '登录失败，请检查账户名和密码')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: url('@/assets/login-bg.jpeg') center/cover no-repeat;
  background-attachment: fixed;
}

.login-header {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  padding: 0 40px;
  height: 64px;
  background: transparent;

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;

    .header-brand {
      display: flex;
      flex-direction: column;
      gap: 2px;
      padding-top: 8px;
    }

    .brand-title {
      font-size: 18px;
      font-weight: 700;
      color: #2563eb;
      margin: 0;
      line-height: 1.3;
    }

    .brand-tagline {
      font-size: 12px;
      color: #636e87;
      margin: 0;
      line-height: 1.4;
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    margin-left: auto;
    padding-right: 5px;

    .header-logo {
      height: 48px;
      width: auto;
    }
  }
}

.login-main {
  flex: 1;
  display: flex;
  min-height: 0;
  align-items: center;
  justify-content: center;
  background: transparent;
}

.login-form-section {
  flex: 0 1 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 40px 24px;
  background: transparent;
  backdrop-filter: none;
}

.form-inner {
  width: 100%;
  max-width: 360px;
  margin: 10px auto 0;
  text-align: center;

  .form-logo {
    display: block;
    height: 90px;
    width: auto;
    margin: 0 auto 30px;
    // opacity: 0.8;
  }

  .intro-title {
    font-size: 26px;
    font-weight: 500;
    color: #1d4ed8;
    margin: 0 0 30px 0;
    line-height: 1.3;
  }

  .intro-subtitle {
    font-size: 12px;
    color: #636e87;
    margin: 0 0 26px 0;
  }

  .intro-brand {
    font-size: 20px;
    font-weight: 700;
    color: #2563eb;
    margin: -8px 0 4px 0;
    line-height: 1.3;
  }

  .intro-tagline {
    font-size: 13px;
    color: #636e87;
    margin: 0 0 0 0;
    line-height: 1.5;
  }
}

.form-item {
  margin-bottom: 10px;
}

.captcha-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.captcha-input {
  width: 110px !important;
  border: none !important;
}

.captcha-canvas {
  flex-shrink: 0;
  border-radius: 6px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.captcha-canvas:hover {
  opacity: 0.8;
}

.custom-input {
  width: 360px;
  height: 40px;
  padding: 10px 14px;
  border: 1px solid #dcdcdc;
  border-radius: 6px;
  font-size: 12px;
  color: #242424;
  background-color: #fff;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  box-sizing: border-box;
}

.custom-input::placeholder {
  color: #9098a2;
}

.custom-input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(0, 82, 217, 0.1);
}

.login-form {
  width: 100%;
}

.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 12px 0 18px;
  font-size: 12px;

  :deep(.t-checkbox__label) {
    font-size: 12px;
  }

  :deep(.t-link) {
    font-size: 12px;
  }
}

.form-submit {
  :deep(.t-button) {
    height: 40px;
    font-size: 14px;
    font-weight: 500;
    border-radius: 6px;
    background-color: #1d4ed8;
    border-color: #1d4ed8;
  }
  :deep(.t-button:hover) {
    background-color: #006299;
    border-color: #006299;
  }
}

.form-divider {
  display: flex;
  align-items: center;
  margin: 18px 0 12px;
  font-size: 12px;
  color: #9098a2;

  &::before,
  &::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #e5e7eb;
  }

  span {
    padding: 0 12px;
  }
}

.login-footer {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 24px 24px;
  background: transparent;
  .footer-center {
    display: flex;
    align-items: center;
    flex: 1;
    justify-content: center;
  }
  .footer-left {
    display: flex;
    align-items: center;
  }

  .copyright {
    font-size: 10px;
    color: #242424;
  }

  .logo-icon {
    opacity: 0.9;
  }

  .header-right .logo-icon {
    transform: rotate(90deg);
  }
  
  .footer-logo {
    transform: rotate(-90deg);
  }

}

@media (min-width: 1920px) {
  .login-form-section {
    padding: 32px 48px;
  }

  .form-inner {
    max-width: 420px;

    .intro-title {
      font-size: 28px;
    }

    .intro-subtitle {
      font-size: 15px;
    }
  }

  .custom-input {
    width: 420px;
    height: 44px;
    font-size: 14px;
  }

  .captcha-input {
    width: 120px !important;
  }

  .form-submit :deep(.t-button) {
    height: 44px;
    font-size: 15px;
  }
}

@media (max-width: 960px) {
  .login-main {
    flex-direction: column;
  }

  .login-form-section {
    max-width: none;
    flex: 0 0 auto;
    padding: 24px 24px 32px;
    background: rgba(255, 255, 255, 0.7);
  }

  .form-intro .intro-title,
  .form-intro .intro-sub {
    font-size: 28px;
  }

  .form-intro .intro-brand {
    font-size: 16px;
  }

  .form-intro .intro-tagline {
    font-size: 12px;
  }

  .copyright {
    background: rgba(0, 0, 0, 0.5);
    color: rgba(212, 175, 55, 0.9);
  }
}

.sso-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;

  p {
    color: #9098a2;
    font-size: 14px;
  }
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e5e7eb;
  border-top-color: #1d4ed8;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
