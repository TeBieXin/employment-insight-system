<template>
  <div class="dashboard-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">数据看板</h2>
      <p class="page-subtitle">实时就业数据概览与分析</p>
    </div>

    <!-- 顶部统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card stat-card-1">
          <div class="stat-icon">
            <el-icon :size="40">
              <DataLine />
            </el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">职位总数</div>
            <div class="stat-value">{{ totalJobs }}</div>
            <div class="stat-trend">
              <el-icon>
                <CaretTop />
              </el-icon>
              <span>较昨日 +12%</span>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card stat-card-2">
          <div class="stat-icon">
            <el-icon :size="40">
              <Location />
            </el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">覆盖城市</div>
            <div class="stat-value">{{ cityCount }}</div>
            <div class="stat-trend">
              <el-icon>
                <CaretTop />
              </el-icon>
              <span>新增 3 个城市</span>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card stat-card-3">
          <div class="stat-icon">
            <el-icon :size="40">
              <Money />
            </el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">平均薪资</div>
            <div class="stat-value">{{ avgSalary }}K</div>
            <div class="stat-trend">
              <el-icon>
                <CaretTop />
              </el-icon>
              <span>环比 +8%</span>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card stat-card-4">
          <div class="stat-icon">
            <el-icon :size="40">
              <TrendCharts />
            </el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">热门技能</div>
            <div class="stat-value">{{ hotSkill }}</div>
            <div class="stat-trend">
              <el-icon>
                <Tickets />
              </el-icon>
              <span>需求最高</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :lg="14">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon">
                  <Histogram />
                </el-icon>
                <span class="header-title">城市职位分布 TOP10</span>
              </div>
              <el-tag type="info" effect="plain" size="small">实时数据</el-tag>
            </div>
          </template>
          <div ref="cityChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="10">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon">
                  <PieChart />
                </el-icon>
                <span class="header-title">薪资分布</span>
              </div>
              <el-tag type="success" effect="plain" size="small">统计分析</el-tag>
            </div>
          </template>
          <div ref="salaryChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷入口 -->
    <el-row :gutter="20" class="quick-links">
      <el-col :xs="24" :sm="12" :md="6" v-for="link in quickLinks" :key="link.path">
        <div class="quick-link-card" @click="router.push(link.path)">
          <div class="quick-icon" :style="{ background: link.color }">
            <component :is="link.icon" style="width: 32px; height: 32px;" />
          </div>
          <div class="quick-info">
            <div class="quick-title">{{ link.title }}</div>
            <div class="quick-desc">{{ link.desc }}</div>
          </div>
          <el-icon class="quick-arrow">
            <ArrowRight />
          </el-icon>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { getJobCount, getCityStats, getSalaryStats } from '@/api/job'
import axios from 'axios'
import {
  DataLine, Location, Money, TrendCharts, Histogram, PieChart,
  CaretTop, Tickets, ArrowRight,
  Briefcase, TrendCharts as TrendIcon, MapLocation, Medal
} from '@element-plus/icons-vue'

const router = useRouter()

// 统计数据
const totalJobs = ref('0')
const cityCount = ref('0')
const avgSalary = ref('0')
const hotSkill = ref('C++')

// 图表DOM引用
const cityChartRef = ref(null)
const salaryChartRef = ref(null)

// 图表实例
let cityChart = null
let salaryChart = null

// 快捷入口
const quickLinks = [
  {
    title: '职位列表',
    desc: '查看全部职位',
    icon: Briefcase,
    color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    path: '/jobs'
  },
  {
    title: '薪资分析',
    desc: '薪资水平分析',
    icon: Money,
    color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    path: '/salary'
  },
  {
    title: '技能分析',
    desc: '热门技能统计',
    icon: Medal,
    color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    path: '/skills'
  },
  {
    title: '区域分析',
    desc: '地域分布情况',
    icon: MapLocation,
    color: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    path: '/region'
  }
]

// 计算平均薪资
const calculateAvgSalary = async () => {
  try {
    const res = await axios.get('/api/jobs/stats/city-salary')
    if (res.data.code === 200 && res.data.data.length > 0) {
      let totalSalary = 0
      let totalCount = 0

      res.data.data.forEach(item => {
        totalSalary += item.avgSalary * item.count
        totalCount += item.count
      })

      avgSalary.value = totalCount > 0 ? (totalSalary / totalCount).toFixed(1) : '0'
    }
  } catch (error) {
    console.error('计算平均薪资失败:', error)
  }
}

// 获取统计数据
const fetchStats = async () => {
  try {
    // 获取总数
    const countRes = await getJobCount()
    totalJobs.value = countRes.data.toLocaleString()

    // 获取城市统计
    const cityRes = await getCityStats()
    cityCount.value = cityRes.data.length.toString()
    renderCityChart(cityRes.data)

    // 获取薪资统计
    const salaryRes = await getSalaryStats()
    renderSalaryChart(salaryRes.data)

    // 计算平均薪资
    await calculateAvgSalary()
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 渲染城市图表
const renderCityChart = (data) => {
  if (!cityChartRef.value) return

  cityChart = echarts.init(cityChartRef.value)

  const top10 = data.slice(0, 10)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(50, 50, 50, 0.9)',
      borderColor: '#333',
      textStyle: {
        color: '#fff'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: top10.map(item => item.city),
      axisLabel: {
        rotate: 30,
        fontSize: 12,
        color: '#666'
      },
      axisLine: {
        lineStyle: {
          color: '#e4e7ed'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: '职位数',
      nameTextStyle: {
        color: '#666',
        fontSize: 12
      },
      axisLabel: {
        color: '#666'
      },
      splitLine: {
        lineStyle: {
          color: '#f0f0f0',
          type: 'dashed'
        }
      }
    },
    series: [{
      name: '职位数',
      type: 'bar',
      data: top10.map(item => item.count),
      barWidth: '50%',
      itemStyle: {
        borderRadius: [8, 8, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#667eea' },
          { offset: 1, color: '#764ba2' }
        ])
      },
      emphasis: {
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#764ba2' },
            { offset: 1, color: '#667eea' }
          ])
        }
      }
    }]
  }

  cityChart.setOption(option)
}

// 渲染薪资图表
const renderSalaryChart = (data) => {
  if (!salaryChartRef.value) return

  salaryChart = echarts.init(salaryChartRef.value)

  const order = ['5k以下', '5k-10k', '10k-15k', '15k-20k', '20k-30k', '30k以上']
  const sortedData = order.map(range => {
    const item = data.find(d => d.range === range)
    return item || { range, count: 0 }
  })

  const colorMap = {
    '5k以下': '#909399',
    '5k-10k': '#67c23a',
    '10k-15k': '#409eff',
    '15k-20k': '#e6a23c',
    '20k-30k': '#f56c6c',
    '30k以上': '#f093fb'
  }

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)',
      backgroundColor: 'rgba(50, 50, 50, 0.9)',
      borderColor: '#333',
      textStyle: {
        color: '#fff'
      }
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center',
      textStyle: {
        fontSize: 12,
        color: '#666'
      },
      itemWidth: 12,
      itemHeight: 12
    },
    series: [{
      name: '薪资分布',
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: false
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 16,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      },
      labelLine: {
        show: false
      },
      data: sortedData.map(item => ({
        value: item.count,
        name: item.range,
        itemStyle: {
          color: colorMap[item.range]
        }
      }))
    }]
  }

  salaryChart.setOption(option)
}

// 窗口大小改变时重绘图表
const handleResize = () => {
  cityChart?.resize()
  salaryChart?.resize()
}

onMounted(() => {
  fetchStats()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  cityChart?.dispose()
  salaryChart?.dispose()
})
</script>

<style scoped>
.dashboard-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* ==================== 页面头部 ==================== */
.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.page-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

/* ==================== 统计卡片 ==================== */
.stat-cards {
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  position: relative;
  overflow: hidden;
  margin-bottom: 20px;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.stat-card-1::before {
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.stat-card-2::before {
  background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%);
}

.stat-card-3::before {
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
}

.stat-card-4::before {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.stat-icon {
  width: 70px;
  height: 70px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-card-1 .stat-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-card-2 .stat-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-card-3 .stat-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-card-4 .stat-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  line-height: 1.2;
  margin-bottom: 8px;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #67c23a;
}

.stat-trend .el-icon {
  font-size: 14px;
}

/* ==================== 图表卡片 ==================== */
.chart-row {
  margin-bottom: 24px;
}

.chart-card {
  border-radius: 12px;
  margin-bottom: 20px;
}

.chart-card :deep(.el-card__header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-icon {
  font-size: 20px;
  color: #667eea;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.chart-container {
  height: 350px;
}

/* ==================== 快捷入口 ==================== */
.quick-links {
  margin-top: 24px;
}

.quick-link-card {
  background: white;
  padding: 20px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s;
  cursor: pointer;
  margin-bottom: 20px;
}

.quick-link-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.quick-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.quick-info {
  flex: 1;
}

.quick-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.quick-desc {
  font-size: 13px;
  color: #909399;
}

.quick-arrow {
  font-size: 20px;
  color: #c0c4cc;
  transition: all 0.3s;
}

.quick-link-card:hover .quick-arrow {
  color: #409eff;
  transform: translateX(4px);
}

/* 响应式 */
@media (max-width: 768px) {
  .page-title {
    font-size: 24px;
  }

  .stat-value {
    font-size: 24px;
  }

  .stat-icon {
    width: 56px;
    height: 56px;
  }
}
</style>