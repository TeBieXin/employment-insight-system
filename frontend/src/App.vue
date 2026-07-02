<template>
  <div id="app">
    <!-- 登录/注册页面直接显示 -->
    <router-view v-if="isAuthPage" />

    <!-- 其他页面使用布局 -->
    <el-container v-else class="app-container">
      <!-- 侧边栏 -->
      <el-aside width="240px" class="sidebar">
        <div class="logo">
          <div class="logo-icon">
            <el-icon :size="36" color="#fff">
              <TrendCharts />
            </el-icon>
          </div>
          <div class="logo-info">
            <div class="logo-text">就业洞察</div>
            <div class="logo-subtitle">Employment Insight</div>
          </div>
        </div>

        <el-scrollbar class="sidebar-scrollbar">
          <el-menu :default-active="activeMenu" router background-color="transparent" text-color="rgba(255,255,255,0.8)"
            active-text-color="#fff" class="sidebar-menu">
            <el-menu-item index="/dashboard" class="menu-item">
              <el-icon>
                <Odometer />
              </el-icon>
              <span>数据看板</span>
            </el-menu-item>
            <el-menu-item index="/jobs" class="menu-item">
              <el-icon>
                <Briefcase />
              </el-icon>
              <span>职位列表</span>
            </el-menu-item>
            <el-menu-item index="/salary" class="menu-item">
              <el-icon>
                <Money />
              </el-icon>
              <span>薪资分析</span>
            </el-menu-item>
            <el-menu-item index="/skills" class="menu-item">
              <el-icon>
                <Medal />
              </el-icon>
              <span>技能分析</span>
            </el-menu-item>
            <el-menu-item index="/region" class="menu-item">
              <el-icon>
                <Location />
              </el-icon>
              <span>区域分析</span>
            </el-menu-item>
            <!-- ← 新增 AI 助手菜单 -->
            <el-menu-item index="/ai-chat" class="menu-item">
              <el-icon>
                <ChatDotRound />
              </el-icon>
              <span>AI 助手</span>
            </el-menu-item>
            <!-- ✅ 新增简历匹配菜单 -->
            <el-menu-item index="/resume-match" class="menu-item">
              <el-icon>
                <DocumentChecked />
              </el-icon>
              <span>简历匹配</span>
            </el-menu-item>

            <!-- ← 新增行业趋势菜单 -->
            <el-menu-item index="/industry-trend" class="menu-item">
              <el-icon>
                <TrendCharts />
              </el-icon>
              <span>行业趋势</span>
            </el-menu-item>
            <el-menu-item index="/ai-interview">
              <el-icon>
                <ChatDotRound />
              </el-icon>
              <span>AI 模拟面试</span>
            </el-menu-item>
          </el-menu>

        </el-scrollbar>

        <!-- 底部信息 -->
        <div class="sidebar-footer">
          <div class="footer-item">
            <el-icon>
              <Database />
            </el-icon>
            <span>数据来源：51job</span>
          </div>
          <div class="footer-item">
            <el-icon>
              <Document />
            </el-icon>
            <span>数据量：{{ totalJobs }} 条</span>
          </div>
        </div>
      </el-aside>

      <!-- 右侧区域 -->
      <el-container class="main-container">
        <!-- 顶部导航 -->
        <el-header class="header">
          <div class="header-left">
            <el-breadcrumb separator="/" class="breadcrumb">
              <el-breadcrumb-item :to="{ path: '/dashboard' }">
                <el-icon>
                  <HomeFilled />
                </el-icon>
                首页
              </el-breadcrumb-item>
              <el-breadcrumb-item>{{ currentPageName }}</el-breadcrumb-item>
            </el-breadcrumb>
          </div>

          <div class="header-right">
            <el-dropdown @command="handleCommand" class="user-dropdown">
              <div class="user-info">
                <el-avatar :size="40" class="user-avatar">
                  <el-icon :size="24">
                    <User />
                  </el-icon>
                </el-avatar>
                <span class="user-name">{{ userInfo.nickname }}</span>
                <el-icon class="arrow-icon">
                  <ArrowDown />
                </el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item disabled>
                    <el-icon>
                      <User />
                    </el-icon>
                    {{ userInfo.nickname }}
                  </el-dropdown-item>
                  <el-dropdown-item disabled>
                    <el-icon>
                      <Message />
                    </el-icon>
                    {{ userInfo.email }}
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout">
                    <el-icon>
                      <SwitchButton />
                    </el-icon>
                    退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>

        <!-- 主内容区 -->
        <el-main class="main-content">
          <transition name="fade" mode="out-in">
            <router-view />
          </transition>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { DocumentChecked } from '@element-plus/icons-vue'
import { TrendCharts } from '@element-plus/icons-vue'
import { computed, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ChatDotRound } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { logout } from '@/api/user'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const totalJobs = ref('18,409')

// 判断是否是登录/注册页面
const isAuthPage = computed(() => {
  return route.path === '/login' || route.path === '/register'
})

const activeMenu = computed(() => route.path)

const pageNames = {
  '/dashboard': '数据看板',
  '/jobs': '职位列表',
  '/salary': '薪资分析',
  '/skills': '技能分析',
  '/region': '区域分析',
  '/ai-chat': 'AI 助手',
  '/resume-match': '简历匹配',  // ✅ 新增
  '/industry-trend': '行业趋势'  // ← 新增
}

const currentPageName = computed(() => pageNames[route.path] || '首页')

// 获取用户信息
const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{"nickname":"用户","email":"user@example.com"}'))

// 获取职位总数
const fetchJobCount = async () => {
  try {
    const res = await axios.get('/api/jobs/count')
    if (res.data.code === 200) {
      totalJobs.value = res.data.data.toLocaleString()
    }
  } catch (error) {
    console.error('获取职位总数失败')
  }
}

// 下拉菜单命令处理
const handleCommand = async (command) => {
  if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        await logout()
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        ElMessage.success('退出成功')
        router.push('/login')
      } catch (error) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        router.push('/login')
      }
    }).catch(() => { })
  }
}

onMounted(() => {
  if (!isAuthPage.value) {
    fetchJobCount()
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'PingFang SC', 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif;
  background: #f0f2f5;
}

#app {
  height: 100vh;
  overflow: hidden;
}

.app-container {
  height: 100vh;
}

/* ==================== 侧边栏样式 ==================== */
.sidebar {
  background: linear-gradient(180deg, #1a1d29 0%, #2d3436 100%);
  display: flex;
  flex-direction: column;
  box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1);
  border-right: 1px solid rgba(255, 255, 255, 0.05);
}

.logo {
  height: 80px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  gap: 15px;
}

.logo-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.logo-info {
  flex: 1;
}

.logo-text {
  color: white;
  font-size: 20px;
  font-weight: bold;
  letter-spacing: 1px;
  line-height: 1.2;
}

.logo-subtitle {
  color: rgba(255, 255, 255, 0.6);
  font-size: 11px;
  margin-top: 2px;
  letter-spacing: 0.5px;
}

.sidebar-scrollbar {
  flex: 1;
}

.sidebar-menu {
  border-right: none;
  padding: 10px;
}

.sidebar-menu .menu-item {
  height: 50px;
  line-height: 50px;
  margin: 5px 0;
  border-radius: 10px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-size: 15px;
  position: relative;
  overflow: hidden;
}

.sidebar-menu .menu-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  width: 4px;
  height: 100%;
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  transform: scaleY(0);
  transition: transform 0.3s;
}

.sidebar-menu .menu-item:hover {
  background: rgba(255, 255, 255, 0.08) !important;
  transform: translateX(5px);
}

.sidebar-menu .menu-item.is-active {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%) !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.sidebar-menu .menu-item.is-active::before {
  transform: scaleY(1);
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(0, 0, 0, 0.2);
}

.footer-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(255, 255, 255, 0.6);
  font-size: 13px;
  margin: 8px 0;
}

.footer-item .el-icon {
  font-size: 16px;
}

/* ==================== 主容器样式 ==================== */
.main-container {
  background: #f0f2f5;
}

/* ==================== 顶部导航样式 ==================== */
.header {
  background: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  height: 64px;
  border-bottom: 1px solid #e4e7ed;
}

.header-left {
  display: flex;
  align-items: center;
}

.breadcrumb {
  font-size: 14px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-dropdown {
  cursor: pointer;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.3s;
}

.user-info:hover {
  background: #f5f7fa;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.arrow-icon {
  font-size: 12px;
  color: #909399;
  transition: transform 0.3s;
}

.user-dropdown:hover .arrow-icon {
  transform: rotate(180deg);
}

/* ==================== 主内容区样式 ==================== */
.main-content {
  padding: 24px;
  overflow-y: auto;
  min-height: calc(100vh - 64px);
}

/* 页面切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s, transform 0.3s;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

/* ==================== 滚动条样式 ==================== */
.main-content::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.main-content::-webkit-scrollbar-track {
  background: transparent;
}

.main-content::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 4px;
}

.main-content::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.3);
}
</style>