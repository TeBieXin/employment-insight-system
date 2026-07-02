import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { title: '登录' }
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/Register.vue'),
      meta: { title: '注册' }
    },
    {
      path: '/dashboard',
      name: 'Dashboard',
      component: () => import('@/views/Dashboard.vue'),
      meta: { title: '数据看板', requiresAuth: true }
    },
    {
      path: '/jobs',
      name: 'JobList',
      component: () => import('@/views/JobList.vue'),
      meta: { title: '职位列表', requiresAuth: true }
    },
    {
      path: '/salary',
      name: 'SalaryAnalysis',
      component: () => import('@/views/SalaryAnalysis.vue'),
      meta: { title: '薪资分析', requiresAuth: true }
    },
    {
      path: '/skills',
      name: 'SkillAnalysis',
      component: () => import('@/views/SkillAnalysis.vue'),
      meta: { title: '技能分析', requiresAuth: true }
    },
    {
      path: '/region',
      name: 'RegionAnalysis',
      component: () => import('@/views/RegionAnalysis.vue'),
      meta: { title: '区域分析', requiresAuth: true }
    },
    {
      path: '/ai-chat',
      name: 'AIChat',
      component: () => import('@/views/AIChat.vue'),
      meta: { title: 'AI 助手', requiresAuth: true }
    },

    // ✅ 新增简历匹配路由
    {
      path: '/resume-match',
      name: 'ResumeMatch',
      component: () => import('@/views/ResumeMatch.vue'),
      meta: { title: '简历匹配', requiresAuth: true }
    },

    // ← 新增行业趋势路由
    {
      path: '/industry-trend',
      name: 'IndustryTrend',
      component: () => import('@/views/IndustryTrend.vue'),
      meta: { title: '行业趋势', requiresAuth: true }
    },

    {
      path: '/ai-interview',
      name: 'AIInterview',
      component: () => import('@/views/AIInterview.vue'),
      meta: {
        title: 'AI 模拟面试',
        icon: 'ChatDotRound'
      }
    }
  ]
})

// 路由守卫
router.beforeEach((to, from) => {
  document.title = to.meta.title ? `${to.meta.title} - 就业洞察系统` : '就业洞察系统'

  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('token')
    if (!token) {
      return '/login'
    }
  } else {
    if (to.path === '/login' && localStorage.getItem('token')) {
      return '/dashboard'
    }
  }
})

export default router