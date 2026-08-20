<template>
  <div class="layout-container" :class="{ scaled: enableScale }">
    <!-- 顶部导航栏 -->
    <!-- 三层结构：左 logo 区(与侧边栏等宽) │ 右流体区(面包屑 + 动作) -->
    <header class="layout-header">
      <!-- 左 logo 区：仅折叠按钮（logo 已搬到侧栏顶部 slot） -->
      <div class="header-left" :class="{ collapsed: sidebarCollapsed }">
        <t-button
          variant="text"
          size="small"
          @click="toggleSidebarCollapsed"
          :title="sidebarCollapsed ? '展开侧边栏' : '收起侧边栏'"
          class="sidebar-toggle-btn"
        >
          <template #icon>
            <ViewListIcon v-if="sidebarCollapsed" />
            <MenuIcon v-else />
          </template>
        </t-button>
      </div>

      <!-- 右流体区：左边面包屑，右边动作组(搜索/通知/用户) -->
      <div class="header-right">
        <t-breadcrumb class="header-breadcrumb">
          <t-breadcrumb-item
            v-for="(crumb, idx) in breadcrumbs"
            :key="crumb.path + '-' + idx"
            :to="crumb.path || undefined"
            :disabled="!crumb.path || idx === breadcrumbs.length - 1"
          >
            {{ crumb.title }}
          </t-breadcrumb-item>
        </t-breadcrumb>
        <div class="header-actions">
          <!-- 最近访问标签 -->
          <div class="recent-visits" v-if="recentVisits.length > 0">
            <div
              v-for="(visit, index) in recentVisits"
              :key="visit.path"
              class="recent-visit-tag"
              :class="{ active: currentPath === visit.path }"
              @click="goToVisit(visit.path)"
            >
              <span class="visit-title">{{ visit.title }}</span>
              <span
                class="visit-close"
                @click.stop="removeVisit(index)"
                title="移除"
              >
                <CloseIcon />
              </span>
            </div>
          </div>
          <!-- 搜索框 -->
          <t-input
            v-model="searchValue"
            placeholder="搜索菜单..."
            size="small"
            clearable
            @enter="handleSearch"
            style="width: 200px;"
            class="header-search"
          >
            <template #prefix-icon>
              <SearchIcon />
            </template>
          </t-input>
          <!-- 用户下拉菜单 -->
          <t-dropdown trigger="click" :hide-on-click-outside="false">
            <div class="user-info">
              <t-avatar v-if="currentUser.avatar" size="small" :image="currentUser.avatar" />
              <t-avatar v-else size="small">
                <UserIcon />
              </t-avatar>
              <span class="user-name">{{ currentUser.real_name || currentUser.account_name || '管理员' }}</span>
              <ChevronDownIcon />
            </div>
            <template #dropdown>
              <t-dropdown-menu>
                <t-dropdown-item @click="router.push('/profile')">个人中心</t-dropdown-item>
                <t-dropdown-item @click="router.push('/settings')">系统设置</t-dropdown-item>
                <t-dropdown-item divided @click="handleLogout">退出登录</t-dropdown-item>
              </t-dropdown-menu>
            </template>
          </t-dropdown>
        </div>
      </div>
    </header>

    <!-- 主体区域 -->
    <div class="layout-body">
      <!-- 侧边栏（fixed，position 与 header 同层） -->
      <aside class="layout-sidebar" :class="{ collapsed: sidebarCollapsed }">
        <!-- 顶部 logo 区 -->
        <div class="sidebar-logo">
          <img v-if="platformLogo" :src="platformLogo" alt="Logo" class="sidebar-logo-img" />
          <img v-else :src="LogoImage" alt="Logo" class="sidebar-logo-img" />
          <span v-if="!sidebarCollapsed" class="sidebar-logo-text">Cloud</span>
        </div>
        <t-menu
          v-model:value="activeMenu"
          v-model:expanded="expandedArr"
          :collapsed="sidebarCollapsed"
          :popup-props="{ overlayInnerStyle: { minWidth: '200px' } }"
          @change="handleMenuChange"
        >

          <!-- 平台管理 -->
          <t-submenu v-if="menuHasPermission('system-account') || menuHasPermission('system-role') || menuHasPermission('system-tenant') || menuHasPermission('settings') || menuHasPermission('scheduled-task') || menuHasPermission('system-log') || menuHasPermission('system-api-key')" value="platform-menu" title="平台管理" expand-type="normal">
            <template #icon><SettingIcon /></template>

            <!-- 账户与权限 -->
            <t-submenu v-if="menuHasPermission('system-account') || menuHasPermission('system-role') || menuHasPermission('system-tenant')" value="admin-center" title="账户与权限" expand-type="normal">
              <template #icon><UserIcon /></template>
              <t-menu-item v-if="menuHasPermission('system-account')" value="system-account" to="/system/account">系统账户</t-menu-item>
              <t-menu-item v-if="menuHasPermission('system-role')" value="system-role" to="/system/role">角色权限</t-menu-item>
              <t-menu-item v-if="menuHasPermission('system-tenant')" value="system-tenant" to="/system/tenant">组织管理</t-menu-item>
            </t-submenu>

            <!-- 系统设置 -->
            <t-submenu v-if="menuHasPermission('settings') || menuHasPermission('scheduled-task')" value="system-settings-menu" title="系统设置" expand-type="normal">
              <template #icon><SettingIcon /></template>
              <t-menu-item v-if="menuHasPermission('settings')" value="settings" to="/settings">系统配置</t-menu-item>
              <t-menu-item v-if="menuHasPermission('scheduled-task')" value="scheduled-task" to="/scheduled-task">定时任务</t-menu-item>
            </t-submenu>

            <!-- 日志与 API -->
            <t-submenu v-if="menuHasPermission('system-log') || menuHasPermission('system-api-key')" value="log-management-menu" title="日志与 API" expand-type="normal">
              <template #icon><FileIcon /></template>
              <t-menu-item v-if="menuHasPermission('system-log')" value="system-log" to="/system/log">操作日志</t-menu-item>
              <t-menu-item v-if="menuHasPermission('system-api-key')" value="system-api-key" to="/system/api-key">API 管理</t-menu-item>
            </t-submenu>
          </t-submenu>

          <t-divider v-if="!sidebarCollapsed" />

          <!-- 基础设施 -->
          <t-submenu v-if="menuHasPermission('certificate') || menuHasPermission('instance') || menuHasPermission('service_health')" value="infrastructure-menu" title="基础设施" expand-type="normal">
            <template #icon><ServerIcon /></template>

            <!-- 资源管理 -->
            <t-submenu v-if="menuHasPermission('certificate') || menuHasPermission('instance')" value="resource-management" title="资源管理" expand-type="normal">
              <template #icon><CertificateIcon /></template>
              <t-menu-item v-if="menuHasPermission('certificate')" value="certificate" to="/certificate">域名证书</t-menu-item>
              <t-menu-item v-if="menuHasPermission('instance')" value="instance" to="/instance">实例管理</t-menu-item>
            </t-submenu>

            <!-- 服务健康 -->
            <t-submenu v-if="menuHasPermission('service_health')" value="service-health" title="服务健康" expand-type="normal">
              <template #icon><HeartIcon /></template>
              <t-menu-item value="service">服务列表</t-menu-item>
              <t-menu-item value="service-teams">负责团队</t-menu-item>
              <t-menu-item value="service-logs">检查日志</t-menu-item>
              <t-menu-item value="service-stats">健康率统计</t-menu-item>
            </t-submenu>
          </t-submenu>

          <t-divider v-if="!sidebarCollapsed" />

          <!-- 个人中心（底部独立入口） -->
          <t-menu-item value="profile" to="/profile" class="menu-profile">
            <template #icon><UserIcon /></template>
            个人中心
          </t-menu-item>
        </t-menu>

        <!-- 侧栏折叠切换按钮 -->
        <div class="sidebar-toggle-wrap">
          <t-tooltip :content="sidebarCollapsed ? '展开菜单' : '收起菜单'" placement="right">
            <t-button
              variant="text"
              size="small"
              @click="toggleSidebarCollapsed"
              class="sidebar-toggle-btn-bottom"
            >
              <template #icon>
                <ChevronLeftIcon v-if="!sidebarCollapsed" />
                <ChevronRightIcon v-else />
              </template>
            </t-button>
          </t-tooltip>
        </div>
      </aside>

      <!-- 内容区 -->
      <main class="layout-content" ref="contentRef">
        <Watermark
          :text="currentUser.real_name || currentUser.account_name || ''"
          :rotate="-20"
          :font-size="14"
          :font-color="'rgba(0, 0, 0, 0.06)'"
          :gap-x="60"
          :gap-y="80"
          :show-date-time="true"
        >
          <router-view v-slot="{ Component }">
            <transition name="fade" mode="out-in">
              <component :is="Component" />
            </transition>
          </router-view>
        </Watermark>
      </main>
    </div>

    <!-- 底部栏 -->
    <footer class="layout-footer" :class="{ hidden: !footerVisible }">
      <span>{{ platformConfig.platform_copyright || '© 2026 业务运营管理平台' }}</span>
      <span class="divider">|</span>
      <span>当前版本: {{ platformConfig.platform_version || 'v1.0.0' }}</span>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, provide, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getPlatformConfig } from '@/utils/platformConfig'

// 平台配置
const platformConfig = reactive(getPlatformConfig())

const apiBasePath = `${import.meta.env.BASE_URL.replace(/\/$/, '')}/api`
import {
  UserIcon,
  ChevronDownIcon,
  ViewListIcon,
  ChartBarIcon,
  SettingIcon,
  MenuIcon,
  CloseIcon,
  LayersIcon,
  LocationIcon,
  FileIcon,
  EditIcon,
  TagIcon,
  FolderIcon,
  LockOnIcon,
  KeyIcon,
  SearchIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  ServerIcon,
  CertificateIcon,
  HeartIcon,
  CloudIcon,
  CheckCircleIcon,
  WalletIcon,
} from 'tdesign-icons-vue-next'

import LogoImage from '@/assets/login-logo.png'
import Watermark from '@/components/common/Watermark.vue'

const router = useRouter()
const route = useRoute()

const sidebarCollapsed = ref(false)
const footerVisible = ref(true)
const lastScrollY = ref(0)
const SCROLL_THRESHOLD = 50
const contentRef = ref(null)
const searchValue = ref('')

// 是否启用布局缩放（嵌入 iframe 时禁用）
const enableScale = ref(false)

// 侧边栏 Logo（优先用 platform_logo，否则用默认）
const platformLogo = computed(() => {
  const logo = platformConfig.platform_logo
  if (!logo) return ''
  if (logo.startsWith('http') || logo.startsWith('/api/media/')) return logo
  return `/api/media/${logo.replace(/^\//, '')}`
})

// 最近访问页面
const recentVisits = ref([])
const currentPath = ref('')
const MAX_RECENT_VISITS = 7

// 初始化最近访问数据
function initRecentVisits() {
  try {
    const stored = localStorage.getItem('recentVisits')
    if (stored) {
      recentVisits.value = JSON.parse(stored)
    }
  } catch (e) {
    recentVisits.value = []
  }
  currentPath.value = route.path
}

// 添加最近访问
function addRecentVisit() {
  const path = route.path
  const name = route.name
  if (!name || path === '/dashboard' || path === '/login') return

  const title = route.meta?.title || menuTitleMap[name] || name
  const visit = { path, title }

  // 移除已存在的相同路径
  recentVisits.value = recentVisits.value.filter(v => v.path !== path)

  // 添加到最前面
  recentVisits.value.unshift(visit)

  // 限制数量
  if (recentVisits.value.length > MAX_RECENT_VISITS) {
    recentVisits.value = recentVisits.value.slice(0, MAX_RECENT_VISITS)
  }

  // 保存到 localStorage
  localStorage.setItem('recentVisits', JSON.stringify(recentVisits.value))

  currentPath.value = path
}

// 跳转到最近访问
function goToVisit(path) {
  router.push(path)
}

// 菜单点击统一处理见 handleMenuChange（在 menuPathMap 定义之后）

// 移除最近访问
function removeVisit(index) {
  recentVisits.value.splice(index, 1)
  localStorage.setItem('recentVisits', JSON.stringify(recentVisits.value))
}

// 菜单名到中文标题的映射
const menuTitleMap = {
  // 一级菜单
  'infrastructure-menu': '基础设施',
  'platform-menu': '平台管理',
  // 平台管理 - 二级
  'admin-center': '账户与权限',
  'system-settings-menu': '系统设置',
  'log-management-menu': '日志与 API',
  // 基础设施 - 二级
  'resource-management': '资源管理',
  'service-health': '服务健康',
  // 平台管理 - 三级
  'system-account': '系统账户',
  'system-role': '角色权限',
  'system-tenant': '组织管理',
  settings: '系统配置',
  'scheduled-task': '定时任务',
  'system-log': '操作日志',
  'system-api-key': 'API 管理',
  // 基础设施 - 三级
  certificate: '域名证书',
  instance: '实例管理',
  service: '服务列表',
  'service-teams': '负责团队',
  'service-logs': '检查日志',
  'service-stats': '健康率统计',
  // 顶级独立菜单
  profile: '个人中心',
}

// 菜单分组映射（哪些子菜单属于哪个父级）
const menuParentMap = {
  // 平台管理 - 二级
  'admin-center': 'platform-menu',
  'system-settings-menu': 'platform-menu',
  'log-management-menu': 'platform-menu',
  // 平台管理 - 三级
  'system-account': 'admin-center',
  'system-role': 'admin-center',
  'system-tenant': 'admin-center',
  settings: 'system-settings-menu',
  'scheduled-task': 'system-settings-menu',
  'system-log': 'log-management-menu',
  'system-api-key': 'log-management-menu',
  // 基础设施 - 二级
  'resource-management': 'infrastructure-menu',
  'service-health': 'infrastructure-menu',
  // 基础设施 - 三级
  certificate: 'resource-management',
  instance: 'resource-management',
  service: 'service-health',
  'service-teams': 'service-health',
  'service-logs': 'service-health',
  'service-stats': 'service-health',
}

// 祖父级映射（顶级菜单）
const menuGrandParentMap = {
  // 平台管理链路
  'admin-center': 'platform-menu',
  'system-account': 'platform-menu',
  'system-role': 'platform-menu',
  'system-tenant': 'platform-menu',
  'system-settings-menu': 'platform-menu',
  settings: 'platform-menu',
  'scheduled-task': 'platform-menu',
  'log-management-menu': 'platform-menu',
  'system-log': 'platform-menu',
  'system-api-key': 'platform-menu',
  // 基础设施链路
  'resource-management': 'infrastructure-menu',
  certificate: 'infrastructure-menu',
  instance: 'infrastructure-menu',
  'service-health': 'infrastructure-menu',
  service: 'infrastructure-menu',
  'service-teams': 'infrastructure-menu',
  'service-logs': 'infrastructure-menu',
  'service-stats': 'infrastructure-menu',
}

// 曾祖父级映射（4 级菜单专用）
// 链：active -> 三级 -> 二级 -> 一级
const menuGreatGrandParentMap = {
  // 平台管理
  'system-account': 'admin-center',
  'system-role': 'admin-center',
  'system-tenant': 'admin-center',
  settings: 'system-settings-menu',
  'scheduled-task': 'system-settings-menu',
  'system-log': 'log-management-menu',
  'system-api-key': 'log-management-menu',
  // 基础设施
  certificate: 'resource-management',
  instance: 'resource-management',
  service: 'service-health',
  'service-teams': 'service-health',
  'service-logs': 'service-health',
  'service-stats': 'service-health',
}

// 展开的菜单（默认全部展开）
const expandedArr = ref([
  'infrastructure-menu',
  'platform-menu',
  'admin-center',
  'system-settings-menu',
  'log-management-menu',
  'resource-management',
  'service-health',
])

// 当前激活的菜单项（使用 ref 而不是 computed，避免只读警告）
const activeMenu = ref(null)

// 初始化时根据路径（含 query）同步激活菜单项
function syncActiveMenuFromRoute() {
  const path = route.path
  const tab = route.query.tab
  if (path === '/service') {
    if (tab === 'teams') activeMenu.value = 'service-teams'
    else if (tab === 'logs') activeMenu.value = 'service-logs'
    else if (tab === 'stats') activeMenu.value = 'service-stats'
    else activeMenu.value = 'service'
    return
  }
  // 其它路径用 route.name 兜底
  if (route.name) activeMenu.value = route.name
}

syncActiveMenuFromRoute()

// 路由变化时同步激活菜单项（path 不变但 query 变化的情况也覆盖）
watch(() => [route.path, route.query.tab].join('|'), syncActiveMenuFromRoute)

// 当前 tab 名称 Map（由子页面写入，供面包屑渲染；key 为页面 route.name，支持多页面共存）
const subTabNameMap = reactive({})

function getSubTabName(pageKey) {
  return subTabNameMap[pageKey] || ''
}

function setSubTabName(pageKey, name) {
  subTabNameMap[pageKey] = name
}

// 面包屑计算
// 层级规则：
//   1 级：active 本身就是顶级菜单（如 dashboard、profile） -> 首页 > 当前页
//   2 级：active -> parent（如 asset -> asset-menu） -> 首页 > 父级 > 子项
//   3 级：active -> parent -> grandParent（如 system-log -> log-management-menu -> system-settings-menu） -> 首页 > grand > parent > 子项
//   4 级：active -> parent -> grandParent -> greatGrandParent（如 system-log -> log-management-menu -> system-settings-menu -> platform-menu）
const breadcrumbs = computed(() => {
  const crumbs = [{ path: '/profile', title: '个人中心' }]
  const active = activeMenu.value

  if (active && menuTitleMap[active]) {
    const title = menuTitleMap[active]
    const parentKey = menuParentMap[active]
    const grandParentKey = menuGrandParentMap[active]
    const greatGrandParentKey = menuGreatGrandParentMap[active]

    // === 特殊：顶级菜单（profile）直接展示，不显示所属分组 ===
    const topLevelMenus = ['profile']
    if (topLevelMenus.includes(active)) {
      crumbs.push({ path: getMenuPath(active), title })
      return crumbs
    }

    // 构建面包屑链（从根到叶）
    const chain = []
    if (greatGrandParentKey && menuTitleMap[greatGrandParentKey]) {
      chain.push({ key: greatGrandParentKey, title: menuTitleMap[greatGrandParentKey] })
    }
    if (grandParentKey && menuTitleMap[grandParentKey]) {
      chain.push({ key: grandParentKey, title: menuTitleMap[grandParentKey] })
    }
    if (parentKey && menuTitleMap[parentKey]) {
      chain.push({ key: parentKey, title: menuTitleMap[parentKey] })
    }
    chain.push({ key: active, title })

    // 把链转换为面包屑（path 用于点击跳转）
    chain.forEach(node => {
      crumbs.push({ path: getMenuPath(node.key), title: node.title })
    })

    // === 特殊：动态 tab 名追加作为最后一级（如 system-role / instance / health-services 的子 tab） ===
    // 追加在完整链路之后
    if ((active === 'system-role') && getSubTabName(active)) {
      crumbs.push({ path: '', title: getSubTabName(active) })
    }
  }

  return crumbs
})

// 菜单 key 到实际入口路由路径的映射（用于面包屑点击跳转）
// 注意：菜单 key 不是路由名（如 system-tenant），需要翻译成 path
const menuPathMap = {
  // 一级
  'infrastructure-menu': '/service',
  'platform-menu': '/system/account',
  // 二级
  'admin-center': '/system/account',
  'system-settings-menu': '/settings',
  'log-management-menu': '/system/log',
  'resource-management': '/certificate',
  'service-health': '/service',
  // 三级
  'system-account': '/system/account',
  'system-role': '/system/role',
  'system-tenant': '/system/tenant',
  settings: '/settings',
  'scheduled-task': '/scheduled-task',
  'system-log': '/system/log',
  'system-api-key': '/system/api-key',
  certificate: '/certificate',
  instance: '/instance',
  service: '/service',
  'service-teams': '/service?tab=teams',
  'service-logs': '/service?tab=logs',
  'service-stats': '/service?tab=stats',
  // 顶级
  profile: '/profile',
}

// 菜单点击统一处理（解决 t-menu-item 的 `to` 在同 path 不同 query 时不跳转的问题）
function handleMenuChange(value) {
  // 子菜单的展开/收起也会触发 change，只在选中叶子项时处理
  if (!value || typeof value !== 'string') return
  // 仅处理叶子项（三级菜单项 key 都不带 -menu 后缀）
  if (value.endsWith('-menu')) return
  const target = menuPathMap[value]
  if (!target) {
    console.warn(`[MainLayout] 未找到菜单 key "${value}" 对应的路径，跳过跳转`)
    return
  }
  if (router.currentRoute.value.fullPath !== target) {
    router.push(target)
  }
}

// 根据菜单 key 返回其默认入口路径（用于面包屑点击跳转）
function getMenuPath(menuKey) {
  if (menuPathMap[menuKey]) return menuPathMap[menuKey]
  // 兜底：去掉 -menu 后缀作为路径
  return '/' + menuKey.replace('-menu', '')
}

// 用户名首字母
const userInitials = computed(() => {
  const name = currentUser.value.real_name || currentUser.value.account_name || '管理员'
  return name.charAt(0).toUpperCase()
})

const handleScroll = () => {
  const el = contentRef.value
  if (!el) return

  const currentScrollY = el.scrollTop
  const scrollingDown = currentScrollY > lastScrollY.value
  const pastThreshold = currentScrollY > SCROLL_THRESHOLD

  if (pastThreshold) {
    if (scrollingDown && footerVisible.value) {
      footerVisible.value = false
    } else if (!scrollingDown && !footerVisible.value) {
      footerVisible.value = true
    }
  } else {
    if (!footerVisible.value) {
      footerVisible.value = true
    }
  }

  lastScrollY.value = currentScrollY
}

// 侧栏宽度：与 xboot 原生框架（tencentOrder-demo）保持一致
// 嵌入 wujie 宿主时，宿主可通过 props 覆盖；独立部署时也可通过 URL 参数调试
const DEFAULT_SIDEBAR_WIDTH = 220
const DEFAULT_SIDEBAR_COLLAPSED_WIDTH = 60

function parseWidth(value, fallback) {
  if (value == null) return fallback
  const n = parseInt(String(value).replace(/px$/i, ''), 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

function applySidebarWidth() {
  // 1. 宿主 props（wujie 嵌入场景，最高优先级）
  const props = (typeof window !== 'undefined' && window.$wujie?.props) || {}
  // 2. URL 参数（独立部署调试用）
  const urlParams = new URLSearchParams(window.location.search)
  // 3. localStorage（用户改过则记住）
  const storedWidth = parseInt(localStorage.getItem('sidebar_width') || '', 10)
  const storedCollapsed = parseInt(localStorage.getItem('sidebar_collapsed_width') || '', 10)

  const width = parseWidth(
    props.sidebarWidth ?? urlParams.get('sidebar') ?? (Number.isFinite(storedWidth) ? storedWidth : null),
    DEFAULT_SIDEBAR_WIDTH
  )
  const collapsedWidth = parseWidth(
    props.collapsedWidth ?? urlParams.get('collapsed') ?? (Number.isFinite(storedCollapsed) ? storedCollapsed : null),
    DEFAULT_SIDEBAR_COLLAPSED_WIDTH
  )

  document.documentElement.style.setProperty('--sidebar-width', `${width}px`)
  document.documentElement.style.setProperty('--sidebar-collapsed-width', `${collapsedWidth}px`)

  // 宿主传值则不持久化（每次启动跟宿主走），否则保留用户偏好
  if (props.sidebarWidth == null && urlParams.get('sidebar') == null) {
    localStorage.setItem('sidebar_width', String(width))
  }
  if (props.collapsedWidth == null && urlParams.get('collapsed') == null) {
    localStorage.setItem('sidebar_collapsed_width', String(collapsedWidth))
  }
}

// 订阅宿主运行时切换（例如宿主收起/展开）
function watchHostSidebarChange() {
  const props = window.$wujie?.props
  if (!props) return
  // 宿主如果用 wujie bus 推 'sidebar-change' 事件，格式 { width, collapsedWidth }
  const bus = window.$wujie?.bus
  if (bus && typeof bus.$on === 'function') {
    bus.$on('sidebar-change', (cfg) => {
      if (cfg?.width) document.documentElement.style.setProperty('--sidebar-width', `${parseWidth(cfg.width, DEFAULT_SIDEBAR_WIDTH)}px`)
      if (cfg?.collapsedWidth) document.documentElement.style.setProperty('--sidebar-collapsed-width', `${parseWidth(cfg.collapsedWidth, DEFAULT_SIDEBAR_COLLAPSED_WIDTH)}px`)
    })
  }
}

onMounted(async () => {
  // 加载平台配置
  const { loadPlatformConfig: loadConfig } = await import('@/utils/platformConfig')
  await loadConfig()
  Object.assign(platformConfig, getPlatformConfig())

  // 应用侧栏宽度（默认 220/60，宿主或 URL 可覆盖）
  applySidebarWidth()
  watchHostSidebarChange()

  // 检测是否嵌入到 iframe 中，如果是则禁用布局缩放
  const isEmbedded = window !== window.parent
  if (!isEmbedded) {
    // 仅在独立部署（非嵌入）时启用缩放
    enableScale.value = true
  }

  contentRef.value?.addEventListener('scroll', handleScroll, { passive: true })
  initRecentVisits()
})

onUnmounted(() => {
  contentRef.value?.removeEventListener('scroll', handleScroll)
})

// 展开当前菜单的所有祖先菜单
function expandMenuAncestors(menuValue) {
  if (!menuValue) return
  
  const ancestors = []
  let current = menuValue
  
  // 遍历父级菜单链
  while (menuParentMap[current]) {
    const parent = menuParentMap[current]
    if (!expandedArr.value.includes(parent)) {
      ancestors.push(parent)
    }
    current = parent
  }
  
  // 遍历祖父级菜单链（四级菜单）
  while (menuGrandParentMap[current]) {
    const grandParent = menuGrandParentMap[current]
    if (!expandedArr.value.includes(grandParent)) {
      ancestors.push(grandParent)
    }
    current = grandParent
  }
  
  // 添加所有祖先菜单
  if (ancestors.length > 0) {
    expandedArr.value = [...expandedArr.value, ...ancestors]
  }
}

// 监听路由变化更新菜单激活状态
watch(() => [route.path, route.query.tab], ([newPath, newTab]) => {
  if (newPath) {
    if (route.name) {
      // service 页面根据 tab 参数决定高亮哪一个菜单项
      if (route.name === 'service' && newTab) {
        activeMenu.value = `service-${newTab}`
      } else {
        activeMenu.value = route.name
      }
      expandMenuAncestors(activeMenu.value)
    }
    addRecentVisit()
  }
}, { immediate: true })

const currentUser = computed(() => {
  try {
    const account = localStorage.getItem('account')
    return account ? JSON.parse(account) : {}
  } catch {
    return {}
  }
})

// 用户权限列表
const userPerms = computed(() => {
  return currentUser.value.permissions || []
})

// 超级管理员拥有所有权限
const isSuperUser = computed(() => {
  return currentUser.value.is_superuser
})

// 检查是否有指定权限
function hasPermission(perm) {
  if (isSuperUser.value) return true
  return userPerms.value.includes(perm)
}

// 菜单权限映射：菜单value -> 所需权限
// 注意：key 必须严格对应模板里 menuHasPermission('xxx') 的 xxx
const menuPermissionMap = {
  // === 平台管理 ===
  'system-account': 'account:view',
  'system-role': 'role:view',
  'system-tenant': 'tenant:view',
  settings: 'settings:view',
  'scheduled-task': 'scheduled_task:view',
  'system-log': 'log:view',
  'system-api-key': 'api_key:view',
  // === 基础设施 ===
  certificate: 'certificate:view',
  instance: 'instance:view',
  service: 'service_health:view',
}

// 检查菜单项是否有权限
function menuHasPermission(menuValue) {
  const perm = menuPermissionMap[menuValue]
  if (!perm) return true  // 没有配置权限要求的菜单默认显示
  return hasPermission(perm)
}

// 向子组件提供 currentUser
provide('currentUser', currentUser)
// 向子组件提供当前 tab 名称，供面包屑渲染（传入页面 key 供隔离）
provide('setSubTabName', setSubTabName)

const toggleSidebarCollapsed = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
  if (sidebarCollapsed.value) {
    expandedArr.value = []
  } else {
    expandedArr.value = [
      'infrastructure-menu',
      'platform-menu',
      'admin-center',
      'system-settings-menu',
      'log-management-menu',
      'resource-management',
      'service-health',
    ]
  }
}

const handleSearch = () => {
  if (!searchValue.value.trim()) return
  // 简单的搜索跳转：按名称模糊匹配
  const query = searchValue.value.toLowerCase()
  for (const [key, title] of Object.entries(menuTitleMap)) {
    if (title.toLowerCase().includes(query)) {
      router.push('/' + key.replace('-menu', ''))
      searchValue.value = ''
      return
    }
  }
}

// 打开接口文档
const openApiDocs = () => {
  window.open('/api/redoc/', '_blank')
}

const handleLogout = async () => {
  try {
    const { authApi } = await import('@/api/auth')
    await authApi.logout()
  } catch (e) {
    // 忽略错误
  }
  localStorage.removeItem('token')
  localStorage.removeItem('account')
  window.location.href = '/login'
}
</script>

<style scoped lang="scss">
// 布局缩放配置
// 默认不缩放（嵌入友好），独立部署时可移除 .no-scale 类或调整 scale
$scale: 0.85;

.layout-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100%;
  overflow: hidden;

  // 缩放模式（默认关闭，嵌入时更友好）
  &.scaled {
    transform: scale($scale);
    transform-origin: top left;
    width: calc(100% / $scale);
    height: calc(100vh / $scale);
  }
}

/* ===================== 顶部导航栏 ===================== */
.layout-header {
  display: flex;
  align-items: stretch;
  height: 52px;
  padding: 0;
  background: #ffffff;
  border-bottom: 1px solid #e2e8f0;
  flex-shrink: 0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  position: relative;
  z-index: 100;

  .header-left {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
    width: var(--sidebar-width);
    min-width: var(--sidebar-width);
    padding: 0 0 0 16px;
    transition: width 0.28s cubic-bezier(0.4, 0, 0.2, 1),
                min-width 0.28s cubic-bezier(0.4, 0, 0.2, 1);
    overflow: hidden;
  }

  .header-left.collapsed {
    width: var(--sidebar-collapsed-width);
    min-width: var(--sidebar-collapsed-width);
    padding: 0;
    justify-content: center;
  }

  .logo-image {
    height: 28px;
    width: auto;
    object-fit: contain;
    flex-shrink: 0;
    transition: opacity 0.3s ease;
    overflow: hidden;

    &.collapsed {
      opacity: 0;
      width: 0;
    }
  }

  .logo-text {
    font-size: 16px;
    font-weight: 700;
    color: var(--primary-color, #3b82f6);
    letter-spacing: 0.5px;
    white-space: nowrap;
    flex-shrink: 0;
    transition: opacity 0.3s ease, width 0.3s ease;
    overflow: hidden;

    &.is-collapsed {
      opacity: 0;
      width: 0;
    }
  }

  .sidebar-toggle-btn {
    flex-shrink: 0;
    color: rgba(255, 255, 255, 0.7);
  }

  /* 右流体区：内部左边面包屑、右边动作组 */
  .header-right {
    flex: 1 1 0;
    min-width: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 0 16px 0 20px;
    overflow: hidden;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }

  .header-breadcrumb {
    flex: 1 1 0;
    min-width: 0;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;

    :deep(.t-breadcrumb) {
      overflow: hidden;
      white-space: nowrap;
      text-overflow: ellipsis;
    }

    :deep(.t-breadcrumb__item) {
      font-size: 12px;
      color: #64748b;

      a {
        color: #64748b;
        text-decoration: none;

        &:hover {
          color: var(--primary-color, #3b82f6);
        }
      }

      &.t-breadcrumb--clickable:hover a {
        color: var(--primary-color, #3b82f6);
      }
    }
    :deep(.t-breadcrumb__separator) {
      color: #cbd5e1;
    }
  }

  .recent-visits {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
    max-width: 500px;
    overflow: hidden;
  }

  .recent-visit-tag {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    background: #f1f5f9;
    border-radius: 4px;
    font-size: 12px;
    color: #64748b;
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      background: #e2e8f0;
      color: #475569;
    }

    .visit-title {
      max-width: 60px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .visit-close {
      display: flex;
      align-items: center;
      color: #94a3b8;
      transition: color 0.2s;

      &:hover {
        color: #64748b;
      }

      :deep(.t-icon) {
        font-size: 12px;
      }
    }
  }


  .user-info {
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 4px;
    transition: background 0.2s;

    &:hover {
      background: rgba(0, 0, 0, 0.05);
    }

    .user-name {
      font-size: 13px;
      color: #334155;
      max-width: 80px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}

/* ===================== 主体区域（给 fixed 侧栏留空） ===================== */
.layout-body {
  display: flex;
  flex: 1;
  overflow: hidden;
  background: #f8fafc;
  padding-left: var(--sidebar-width);
  transition: padding-left 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  box-sizing: border-box;
}

.layout-body.collapsed {
  padding-left: var(--sidebar-collapsed-width);
}

/* ===================== 侧边栏（fixed，深色沉稳风格） ===================== */
.layout-sidebar {
  --sidebar-bg: #1e293b;
  --sidebar-hover: #334155;
  --sidebar-active-bg: #3b82f6;
  --sidebar-active-text: #ffffff;
  --sidebar-text: #e2e8f0;
  --sidebar-text-sub: #94a3b8;

  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  background: var(--sidebar-bg);
  border-right: 1px solid #374151;
  display: flex;
  flex-direction: column;
  transition: width 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  flex-shrink: 0;
  z-index: 200;
  padding-bottom: 0;
  font-family:
    -apple-system,
    BlinkMacSystemFont,
    'Segoe UI',
    Roboto,
    'PingFang SC',
    'Hiragino Sans GB',
    'Microsoft YaHei',
    sans-serif;
  font-size: 13px;
  -webkit-font-smoothing: antialiased;

  /* 侧栏顶部 logo 区 */
  .sidebar-logo {
    display: flex;
    align-items: stretch;
    justify-content: center;
    height: 52px;
    flex-shrink: 0;
    overflow: hidden;
    background: #ffffff;
  }

  .sidebar-logo-img {
    height: 100%;
    width: 100%;
    object-fit: contain;
    flex-shrink: 0;
  }

  .sidebar-logo-text {
    display: none;
  }

  :deep(.t-default-menu) {
    background: transparent;
  }

  /* 子菜单展开/收起：略柔和一点（与 TDesign 内置高度动画配合） */
  :deep(.t-slide-down-enter-active),
  :deep(.t-slide-down-leave-active) {
    transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  }

  :deep(.t-divider) {
    margin: 8px 12px;
    border-color: rgba(255, 255, 255, 0.1);
  }

  &.collapsed {
    width: var(--sidebar-collapsed-width);

    .sidebar-logo {
      padding: 0;
    }
    .sidebar-logo-text {
      display: none;
    }

    :deep(.t-menu__item) {
      padding-left: 0 !important;
      padding-right: 0 !important;
      justify-content: center;
    }
    :deep(.t-submenu > .t-menu__item) {
      padding-left: 0 !important;
      justify-content: center;
    }
    :deep(.t-menu__item .t-menu__content) {
      opacity: 0;
    }
    // 折叠时父级菜单图标白色
    :deep(.t-submenu > .t-menu__item) {
      color: var(--sidebar-text) !important;
      .t-icon, svg {
        color: var(--sidebar-text) !important;
      }
    }
  }

  :deep(.t-menu) {
    height: 100%;
    background: transparent;
    border-right: none;
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    max-height: calc(100vh - 52px);
  }

  :deep(.t-menu__item) {
    border-radius: 4px;
    margin: 2px 10px;
    padding-left: 14px;
    padding-right: 10px;
    color: var(--sidebar-text);
    font-size: 13px;
    font-weight: 400;
    transition:
      background-color 0.2s ease,
      color 0.2s ease;
    height: 36px;
    line-height: 36px;

    .t-icon, svg {
      color: var(--sidebar-text);
    }

    &:hover:not(.t-is-active):not(.t-menu__item--active) {
      background-color: var(--sidebar-hover) !important;
      color: var(--sidebar-text) !important;

      .t-icon,
      svg {
        color: var(--sidebar-text) !important;
      }
    }
  }

  :deep(.t-menu__item--active),
  :deep(.t-menu__item.t-is-active:not(.t-is-opened)) {
    background-color: var(--sidebar-active-bg) !important;
    color: var(--sidebar-active-text) !important;
    font-weight: 500;

    .t-icon,
    svg {
      color: var(--sidebar-active-text) !important;
    }
  }

  :deep(.t-menu .t-submenu.t-is-active > .t-menu__item) {
    color: var(--sidebar-active-text);

    .t-icon,
    svg {
      color: var(--sidebar-active-text) !important;
    }
  }

  /* 子项：沿用组件注入的 --padding-left，与父级文字对齐；字色略浅 */
  :deep(.t-menu__sub .t-menu__item) {
    padding-left: var(--padding-left, 44px) !important;
    font-size: 13px;
    color: var(--sidebar-text-sub);

    .t-icon, svg {
      color: var(--sidebar-text-sub);
    }

    &:hover:not(.t-is-active):not(.t-menu__item--active) {
      color: var(--sidebar-text) !important;
      .t-icon, svg {
        color: var(--sidebar-text) !important;
      }
    }

    &.t-menu__item--active,
    &.t-is-active {
      color: var(--sidebar-active-text) !important;
      .t-icon, svg {
        color: var(--sidebar-active-text) !important;
      }
    }
  }

  :deep(.t-submenu > .t-menu__item) {
    color: var(--sidebar-text);

    .t-icon, svg {
      color: var(--sidebar-text);
    }

    &:hover:not(.t-is-active) {
      background-color: var(--sidebar-hover) !important;
      color: var(--sidebar-text) !important;

      .t-icon,
      svg {
        color: var(--sidebar-text) !important;
      }
    }
  }

  :deep(.t-fake-arrow) {
    color: rgba(255, 255, 255, 0.45);
  }

  :deep(.t-submenu.t-is-opened > .t-menu__item .t-fake-arrow) {
    color: rgba(255, 255, 255, 0.7);
  }

  /* 展开的子菜单背景 */
  :deep(.t-submenu__popup) {
    background: #1e293b;
    border-radius: 8px;
    border: 1px solid #374151;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);

    .t-menu__item {
      background: transparent;
      border-radius: 4px;
      margin: 2px 8px;
      color: var(--sidebar-text-sub);
      font-size: 14px;

      .t-icon, svg {
        color: var(--sidebar-text-sub);
      }

      &:hover:not(.t-is-active):not(.t-menu__item--active) {
        background-color: var(--sidebar-hover) !important;
        color: var(--sidebar-text) !important;
        .t-icon, svg {
          color: var(--sidebar-text) !important;
        }
      }
    }

    .t-menu__item--active {
      background-color: var(--sidebar-active-bg) !important;
      color: var(--sidebar-active-text) !important;
      font-weight: 500;
      .t-icon, svg {
        color: var(--sidebar-active-text) !important;
      }
    }
  }

  /* 折叠态下子菜单 popup 位置 */
  &.collapsed :deep(.t-submenu__popup) {
    left: 64px !important;
  }

  .menu-logo {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.5);
    padding: 8px 16px 4px;
    display: block;
  }

  .menu-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 18px;
    height: 18px;
    padding: 0 5px;
    border-radius: 9px;
    background-color: #ef4444;
    color: #fff;
    font-size: 11px;
    font-weight: 500;
    line-height: 1;
  }

  .sidebar-toggle-wrap {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 8px 12px 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    display: flex;
    justify-content: center;
    background: #1e293b;
    z-index: 10;
  }

  .sidebar-toggle-btn-bottom {
    color: rgba(255, 255, 255, 0.8) !important;

    &:hover {
      color: #ffffff !important;
      background: rgba(255, 255, 255, 0.1) !important;
    }
  }
}

/* ===================== 内容区 ===================== */
/* flex: 1 1 0 + min-width:0：主区域始终占满「侧栏以外」的宽度，不随子页面内容宽窄收缩；
   否则内容很少/无图时整列会像只占半屏，有宽图时又像被撑满。 */
.layout-content {
  flex: 1 1 0;
  min-width: 0;
  overflow-x: hidden;
  overflow-y: auto;
  background-color: #f1f5f9;
  position: relative;
}

/* ===================== 底部栏 ===================== */
.layout-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 36px;
  background: #ffffff;
  border-top: 1px solid #e2e8f0;
  font-size: 12px;
  color: #94a3b8;
  flex-shrink: 0;
  transition: transform 0.15s ease;

  &.hidden {
    transform: translateY(100%);
  }

  .divider {
    margin: 0 12px;
    opacity: 0.5;
  }
}

/* ===================== 路由动画 ===================== */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
