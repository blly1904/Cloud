<template>
  <div class="page-container profile-page">
    <PageHeader title="个人中心" />

    <div class="profile-content">
      <!-- 左侧：个人信息卡片 -->
      <div class="profile-left">
        <t-card :bordered="false" class="avatar-card">
          <div class="avatar-section">
            <t-avatar
              :image="profile.avatar || undefined"
              :hideOnLoadFailed="false"
              size="96px"
              shape="circle"
            >
              <span class="avatar-fallback">{{ profile.real_name?.[0] || profile.account_name?.[0] || 'U' }}</span>
            </t-avatar>
            <div class="user-info">
              <div class="user-name">{{ profile.real_name || profile.account_name }}</div>
              <div class="user-roles">
                <t-tag
                  v-for="role in profile.roles"
                  :key="role"
                  theme="default"
                  variant="light"
                  size="small"
                >{{ role }}</t-tag>
                <t-tag v-if="profile.is_superuser" theme="default" variant="light" size="small">超级管理员</t-tag>
              </div>
            </div>
          </div>
          <t-divider />
          <div class="quick-stats">
            <div class="stat-item">
              <div class="stat-label">账户名</div>
              <div class="stat-value">{{ profile.account_name }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">用户ID</div>
              <div class="stat-value">{{ profile.id }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">管理主体</div>
              <div class="stat-value">{{ profile.tenant?.name || '—' }}</div>
            </div>
          </div>
        </t-card>
      </div>

      <!-- 右侧：信息编辑区 -->
      <div class="profile-right">
        <t-tabs v-model="activeTab">
          <!-- 基础信息 -->
          <t-tab-panel value="basic" label="基础信息">
            <t-card title="个人信息" :bordered="false">
              <t-form
                ref="formBasicRef"
                :data="formData"
                :rules="basicRules"
                label-width="100px"
                @submit="handleSaveBasic"
              >
                <t-form-item label="真实姓名" name="real_name">
                  <t-input v-model="formData.real_name" placeholder="请输入真实姓名" style="max-width: 400px" />
                </t-form-item>
                <t-form-item label="邮箱" name="email">
                  <t-input v-model="formData.email" placeholder="请输入邮箱" style="max-width: 400px" />
                </t-form-item>
                <t-form-item label="手机号" name="mobile">
                  <t-input v-model="formData.mobile" placeholder="请输入手机号" style="max-width: 400px" />
                </t-form-item>
                <t-form-item label="城市" name="city">
                  <t-input v-model="formData.city" placeholder="请输入城市" style="max-width: 400px" />
                </t-form-item>
                <t-form-item label="头像" name="avatar">
                  <div class="avatar-upload">
                    <div class="avatar-preview" v-if="profile.avatar">
                      <img :src="profile.avatar" alt="当前头像" />
                    </div>
                    <input
                      type="file"
                      ref="avatarInput"
                      accept="image/jpeg,image/png,image/gif,image/webp"
                      @change="handleAvatarChange"
                      style="display: none"
                    />
                    <t-space>
                      <t-button variant="outline" :loading="uploadingAvatar" @click="$refs.avatarInput.click()">
                        <template #icon>
                          <UploadIcon v-if="!uploadingAvatar" />
                        </template>
                        {{ uploadingAvatar ? '上传中...' : (profile.avatar ? '更换头像' : '选择图片') }}
                      </t-button>
                      <t-button v-if="profile.avatar" variant="outline" theme="danger" :loading="deletingAvatar" @click="handleDeleteAvatar">
                        清除头像
                      </t-button>
                    </t-space>
                    <span class="form-help">支持 jpg、png、gif、webp 格式，大小不超过 2MB</span>
                  </div>
                </t-form-item>
                <t-form-item>
                  <t-space>
                    <t-button theme="primary" type="submit" :loading="savingBasic">保存修改</t-button>
                  </t-space>
                </t-form-item>
              </t-form>
            </t-card>
          </t-tab-panel>

          <!-- 账户安全 -->
          <t-tab-panel value="security" label="账户安全">
            <t-card title="修改密码" :bordered="false">
              <t-form
                ref="formPwdRef"
                :data="pwdForm"
                :rules="pwdRules"
                label-width="120px"
                @submit="handleChangePassword"
              >
                <t-form-item label="当前密码" name="old_password">
                  <t-input
                    v-model="pwdForm.old_password"
                    type="password"
                    placeholder="请输入当前密码"
                    style="max-width: 400px"
                    autocomplete="current-password"
                  />
                </t-form-item>
                <t-form-item label="新密码" name="new_password">
                  <t-input
                    v-model="pwdForm.new_password"
                    type="password"
                    placeholder="请输入新密码"
                    style="max-width: 400px"
                    autocomplete="new-password"
                  />
                </t-form-item>
                <t-form-item label="确认密码" name="confirm_password">
                  <t-input
                    v-model="pwdForm.confirm_password"
                    type="password"
                    placeholder="请再次输入新密码"
                    style="max-width: 400px"
                    autocomplete="new-password"
                  />
                </t-form-item>
                <t-form-item>
                  <t-space>
                    <t-button theme="primary" type="submit" :loading="savingPwd">修改密码</t-button>
                  </t-space>
                </t-form-item>
              </t-form>
            </t-card>
          </t-tab-panel>

        </t-tabs>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { MessagePlugin } from 'tdesign-vue-next'
import { UploadIcon } from 'tdesign-icons-vue-next'
import PageHeader from '@/components/common/PageHeader.vue'
import { profileApi } from '@/api/profile'
import { authApi } from '@/api/auth'

const activeTab = ref('basic')
const profile = ref({})
const savingBasic = ref(false)
const savingPwd = ref(false)
const uploadingAvatar = ref(false)
const deletingAvatar = ref(false)

const formData = reactive({
  real_name: '',
  email: '',
  mobile: '',
  city: ''
})

const pwdForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const basicRules = {
  email: [
    { required: true, message: '请输入邮箱', type: 'error' },
    { email: true, message: '邮箱格式不正确', type: 'warning' }
  ],
  mobile: [
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', type: 'warning' }
  ]
}

const pwdRules = {
  old_password: [{ required: true, message: '请输入当前密码', type: 'error' }],
  new_password: [
    { required: true, message: '请输入新密码', type: 'error' },
    { min: 6, message: '密码长度不能少于6位', type: 'warning' }
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', type: 'error' },
    {
      validator: (val) => val === pwdForm.new_password,
      message: '两次输入的密码不一致',
      type: 'warning'
    }
  ]
}


const fetchProfile = async () => {
  try {
    const res = await profileApi.getProfile()
    if (res.code === 0) {
      profile.value = res.data || {}
      // 同步表单数据
      formData.real_name = profile.value.real_name || ''
      formData.email = profile.value.email || ''
      formData.mobile = profile.value.mobile || ''
      formData.city = profile.value.city || ''
    }
  } catch (e) {
    MessagePlugin.error('获取用户信息失败')
  }
}

const handleAvatarChange = async (e) => {
  const file = e.target.files[0]
  if (!file) return

  // 检查文件大小
  if (file.size > 2 * 1024 * 1024) {
    MessagePlugin.warning('图片大小不能超过 2MB')
    e.target.value = ''
    return
  }

  // 检查文件类型
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    MessagePlugin.warning('只支持 jpg、png、gif、webp 格式')
    e.target.value = ''
    return
  }

  uploadingAvatar.value = true
  try {
    const res = await profileApi.uploadAvatar(file)
    if (res.code === 0) {
      MessagePlugin.success('头像上传成功')
      fetchProfile()
    } else {
      MessagePlugin.error(res.message || '上传失败')
    }
  } catch (e) {
    MessagePlugin.error('上传失败')
  } finally {
    uploadingAvatar.value = false
    e.target.value = ''
  }
}

const handleDeleteAvatar = async () => {
  deletingAvatar.value = true
  try {
    const res = await profileApi.deleteAvatar()
    if (res.code === 0) {
      MessagePlugin.success('头像已清除')
      profile.value.avatar = ''
      // 更新本地存储的用户信息
      try {
        const account = JSON.parse(localStorage.getItem('account') || '{}')
        account.avatar = ''
        localStorage.setItem('account', JSON.stringify(account))
      } catch (e) {
        // ignore
      }
    } else {
      MessagePlugin.error(res.message || '清除失败')
    }
  } catch (e) {
    MessagePlugin.error('清除失败')
  } finally {
    deletingAvatar.value = false
  }
}

const handleSaveBasic = async () => {
  savingBasic.value = true
  try {
    const res = await profileApi.updateProfile({
      real_name: formData.real_name,
      email: formData.email,
      mobile: formData.mobile,
      city: formData.city
    })
    if (res.code === 0) {
      MessagePlugin.success('保存成功')
      fetchProfile()
    } else {
      MessagePlugin.error(res.message || '保存失败')
    }
  } catch (e) {
    MessagePlugin.error('保存失败')
  } finally {
    savingBasic.value = false
  }
}

const handleChangePassword = async () => {
  savingPwd.value = true
  try {
    const res = await authApi.changePassword({
      old_password: pwdForm.old_password,
      new_password: pwdForm.new_password
    })
    if (res.code === 0) {
      MessagePlugin.success('密码修改成功')
      pwdForm.old_password = ''
      pwdForm.new_password = ''
      pwdForm.confirm_password = ''
    } else {
      MessagePlugin.error(res.message || '密码修改失败')
    }
  } catch (e) {
    MessagePlugin.error('密码修改失败')
  } finally {
    savingPwd.value = false
  }
}

onMounted(() => {
  fetchProfile()
})
</script>

<style scoped lang="scss">
.profile-page {
  background: var(--td-bg-color-container);
}

.profile-content {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 24px;
  padding: 24px;
}

.profile-left {
  .avatar-card {
    border-radius: var(--border-radius-lg);

    .avatar-section {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 16px;
      padding: 8px 0 24px;

      .user-info {
        text-align: center;

        .user-name {
          font-size: 20px;
          font-weight: 600;
          color: var(--text-primary);
          margin-bottom: 8px;
        }

        .user-roles {
          display: flex;
          flex-wrap: wrap;
          justify-content: center;
          gap: 6px;
        }
      }
    }

    .quick-stats {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;

      .stat-item {
        .stat-label {
          font-size: 12px;
          color: var(--text-secondary);
          margin-bottom: 4px;
        }

        .stat-value {
          font-size: 14px;
          font-weight: 500;
          color: var(--text-primary);
          word-break: break-all;
        }
      }
    }
  }
}

.profile-right {
  :deep(.t-card) {
    border-radius: var(--border-radius-lg);
  }

  .form-help {
    font-size: 12px;
    color: var(--text-secondary);
  }

  .avatar-upload {
    display: flex;
    flex-direction: column;
    gap: 8px;

    .avatar-preview {
      width: 80px;
      height: 80px;
      border-radius: 50%;
      overflow: hidden;
      border: 2px solid var(--td-border-level-1-color);

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    }
  }

  .login-log-card {
    margin-top: 16px;
  }

  .roles-list {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }

  .permissions-card {
    margin-top: 16px;
  }

  .permissions-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .empty-log {
    padding: 32px;
    text-align: center;
    color: var(--text-secondary);
  }
}
</style>
