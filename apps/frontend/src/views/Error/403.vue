<template>
  <div class="error-page">
    <div class="error-content">
      <div class="error-icon">
        <svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="24" cy="24" r="24" fill="#3C96E8"/>
          <path d="M24 14V26" stroke="white" stroke-width="3" stroke-linecap="round"/>
          <circle cx="24" cy="32" r="2.5" fill="white"/>
        </svg>
      </div>
      <div class="error-text">
        <p class="error-main">抱歉,您无权限访问此页面</p>
        <p class="error-contact">企业微信联系创建者</p>
        <p class="error-creator">leixin</p>
      </div>
      <t-button theme="primary" variant="base" @click="goHome">
        返回首页
      </t-button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goHome = () => {
  router.push('/dashboard')
}
</script>

<style scoped lang="scss">
.error-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 52px - 36px);
  background: #f0f2f5;
  padding: 20px;
}

.error-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 48px 80px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

  .error-icon {
    margin-bottom: 20px;
  }

  .error-text {
    margin-bottom: 24px;

    .error-main {
      font-size: 16px;
      font-weight: 400;
      margin: 0 0 8px;
    }

    .error-contact {
      font-size: 14px;
      margin: 0 0 4px;
    }

    .error-creator {
      font-size: 14px;
      color: #3C96E8;
      font-weight: 500;
      margin: 0;
    }
  }
}
</style>
