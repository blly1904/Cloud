<template>
  <div class="change-password-page">
    <div class="change-password-card">
      <div class="card-header">
        <img src="@/assets/logo-trans.png" alt="Company Logo" class="card-logo" />
        <h1 class="card-title">{{ platformConfig.platform_name }}</h1>
        <p class="card-subtitle">为保障账户安全，请设置新的登录密码</p>
      </div>

      <form @submit.prevent="handleSubmit" class="change-form">
        <div class="form-item">
          <label class="form-label">用户名</label>
          <input
            v-model="accountName"
            type="text"
            disabled
            placeholder="用户名"
            class="custom-input"
          />
        </div>

        <div class="form-item">
          <label class="form-label">当前密码</label>
          <input
            v-model="formData.old_password"
            type="password"
            placeholder="请输入当前密码"
            class="custom-input"
            autocomplete="current-password"
          />
        </div>

        <div class="form-item">
          <label class="form-label">新密码</label>
          <input
            v-model="formData.new_password"
            type="password"
            placeholder="请输入新密码（至少6位）"
            class="custom-input"
            autocomplete="new-password"
          />
        </div>

        <div class="form-item">
          <label class="form-label">确认密码</label>
          <input
            v-model="formData.confirm_password"
            type="password"
            placeholder="请再次输入新密码"
            class="custom-input"
            autocomplete="new-password"
          />
        </div>

        <div class="form-submit">
          <t-button
            type="submit"
            theme="primary"
            size="large"
            block
            :loading="loading"
          >
            确认修改
          </t-button>
        </div>
      </form>
    </div>

    <footer class="page-footer">
      <span class="copyright">Copyright © 2026. All Rights Reserved.</span>
    </footer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import { authApi } from '@/api/auth'
import { getPlatformConfig } from '@/utils/platformConfig'

const router = useRouter()
const loading = ref(false)
const accountName = ref('')

// 平台配置
const platformConfig = getPlatformConfig()

const formData = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

onMounted(() => {
  // 获取当前用户信息
  try {
    const account = JSON.parse(localStorage.getItem('account') || '{}')
    accountName.value = account.account_name || ''
    formData.old_password = ''
  } catch (e) {
    console.error('获取用户信息失败:', e)
  }
})

const handleSubmit = async () => {
  if (!formData.old_password) {
    MessagePlugin.warning('请输入当前密码')
    return
  }

  if (!formData.new_password) {
    MessagePlugin.warning('请输入新密码')
    return
  }

  if (formData.new_password.length < 6) {
    MessagePlugin.warning('密码长度至少6位')
    return
  }

  if (formData.new_password !== formData.confirm_password) {
    MessagePlugin.warning('两次输入的密码不一致')
    return
  }

  loading.value = true
  try {
    // 调用修改密码接口
    await authApi.changePassword({
      old_password: formData.old_password,
      new_password: formData.new_password
    })

    // 更新本地存储的 account 信息
    try {
      const account = JSON.parse(localStorage.getItem('account') || '{}')
      account.password_changed = true
      localStorage.setItem('account', JSON.stringify(account))
    } catch (e) {
      console.error('更新本地存储失败:', e)
    }

    MessagePlugin.success('密码修改成功，即将跳转...')

    // 延迟跳转，让用户看到成功提示
    setTimeout(() => {
      router.replace('/profile')
    }, 1500)
  } catch (error) {
    console.error('修改密码失败:', error)
    MessagePlugin.error(error.message || '修改密码失败，请重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.change-password-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fff;
}

.change-password-card {
  width: 100%;
  max-width: 360px;
  text-align: center;
  padding: 0 10px;
}

.card-header {
  margin-bottom: 30px;

  .card-logo {
    display: block;
    height: 90px;
    width: auto;
    margin: 0 auto 20px;
  }

  .card-title {
    font-size: 26px;
    font-weight: 500;
    color: #1d4ed8;
    margin: 0 0 8px 0;
    line-height: 1.3;
  }

  .card-subtitle {
    font-size: 12px;
    color: #636e87;
    margin: 0;
  }
}

.change-form {
  width: 100%;
}

.form-item {
  margin-bottom: 10px;
  text-align: left;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #333;
  margin-bottom: 6px;
  text-align: left;
}

.custom-input {
  width: 100%;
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
  text-align: left;

  &::placeholder {
    color: #9098a2;
  }

  &:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 2px rgba(0, 82, 217, 0.1);
  }

  &:disabled {
    background-color: #f5f5f5;
    color: #999;
    cursor: not-allowed;
  }
}

.form-submit {
  margin-top: 20px;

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

.page-footer {
  margin-top: 40px;
  text-align: center;

  .copyright {
    font-size: 10px;
    color: #242424;
  }
}

@media (max-width: 480px) {
  .change-password-card {
    padding: 0 20px;
  }
}
</style>
