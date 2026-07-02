<template>
  <div class="salary-analysis">
    <el-row :gutter="20">
      <!-- 薪资分布 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>薪资区间分布</span>
          </template>
          <div ref="salaryDistRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 城市平均薪资对比 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>城市平均薪资 TOP10</span>
          </template>
          <div ref="citySalaryRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 公司类型薪资和薪资趋势 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>公司类型薪资对比 TOP10</span>
          </template>
          <div ref="companySalaryRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>薪资趋势分析</span>
          </template>
          <div ref="salaryTrendRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import {
  getSalaryStats,
  getCitySalaryStats,
  getCompanySalaryStats
} from '@/api/job'

const salaryDistRef = ref(null)
const citySalaryRef = ref(null)
const companySalaryRef = ref(null)
const salaryTrendRef = ref(null)

let salaryDistChart = null
let citySalaryChart = null
let companySalaryChart = null
let salaryTrendChart = null

// 获取数据并渲染图表
const fetchData = async () => {
  try {
    // 并行请求接口
    const [salaryRes, citySalaryRes, companySalaryRes] = await Promise.all([
      getSalaryStats(),
      getCitySalaryStats(),
      getCompanySalaryStats()
    ])

    renderSalaryDist(salaryRes.data)
    renderCitySalary(citySalaryRes.data)
    renderCompanySalary(companySalaryRes.data)
    renderSalaryTrend(salaryRes.data)
  } catch (error) {
    console.error('获取薪资数据失败:', error)
  }
}

// 1. 薪资分布饼图
const renderSalaryDist = (data) => {
  if (!salaryDistRef.value) return

  salaryDistChart = echarts.init(salaryDistRef.value)

  const order = ['5k以下', '5k-10k', '10k-15k', '15k-20k', '20k-30k', '30k以上']
  const sortedData = order.map(range => {
    const item = data.find(d => d.range === range)
    return item || { range, count: 0 }
  })

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '10%',
      top: 'center'
    },
    series: [{
      name: '薪资分布',
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['40%', '50%'],
      data: sortedData.map(item => ({
        value: item.count,
        name: item.range
      })),
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      },
      label: {
        formatter: '{b}\n{d}%'
      }
    }]
  }

  salaryDistChart.setOption(option)
}

// 2. 城市薪资柱状图
const renderCitySalary = (data) => {
  if (!citySalaryRef.value) return

  citySalaryChart = echarts.init(citySalaryRef.value)

  const top10 = data.slice(0, 10)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: '{b}<br/>平均薪资: {c}K'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: top10.map(item => item.city),
      axisLabel: { rotate: 30 }
    },
    yAxis: {
      type: 'value',
      name: '平均薪资(K)'
    },
    series: [{
      name: '平均薪资',
      type: 'bar',
      data: top10.map(item => item.avgSalary),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#f56c6c' },
          { offset: 1, color: '#e6a23c' }
        ])
      },
      label: {
        show: true,
        position: 'top',
        formatter: '{c}K'
      }
    }]
  }

  citySalaryChart.setOption(option)
}

// 3. 公司类型薪资
const renderCompanySalary = (data) => {
  if (!companySalaryRef.value || !data || data.length === 0) return

  companySalaryChart = echarts.init(companySalaryRef.value)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '15%',
      right: '5%',
      bottom: '3%',
      top: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '平均薪资(K)'
    },
    yAxis: {
      type: 'category',
      data: data.map(item => item.companyType).reverse()
    },
    series: [{
      name: '平均薪资',
      type: 'bar',
      data: data.map(item => item.avgSalary).reverse(),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#409eff' },
          { offset: 1, color: '#67c23a' }
        ])
      },
      label: {
        show: true,
        position: 'right',
        formatter: '{c}K'
      }
    }]
  }

  companySalaryChart.setOption(option)
}

// 4. 薪资趋势（基于分布数据）
const renderSalaryTrend = (data) => {
  if (!salaryTrendRef.value) return

  salaryTrendChart = echarts.init(salaryTrendRef.value)

  const order = ['5k以下', '5k-10k', '10k-15k', '15k-20k', '20k-30k', '30k以上']
  const sortedData = order.map(range => {
    const item = data.find(d => d.range === range)
    return item || { range, count: 0 }
  })

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: sortedData.map(item => item.range),
      boundaryGap: false
    },
    yAxis: {
      type: 'value',
      name: '职位数量'
    },
    series: [{
      name: '职位数',
      type: 'line',
      smooth: true,
      data: sortedData.map(item => item.count),
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
          { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
        ])
      },
      lineStyle: {
        width: 3,
        color: '#409eff'
      },
      itemStyle: {
        color: '#409eff'
      }
    }]
  }

  salaryTrendChart.setOption(option)
}

// 窗口大小改变时重绘
const handleResize = () => {
  salaryDistChart?.resize()
  citySalaryChart?.resize()
  companySalaryChart?.resize()
  salaryTrendChart?.resize()
}

onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  salaryDistChart?.dispose()
  citySalaryChart?.dispose()
  companySalaryChart?.dispose()
  salaryTrendChart?.dispose()
})
</script>

<style scoped>
.salary-analysis {
  max-width: 1400px;
  margin: 0 auto;
}

/* 卡片通用样式 */
:deep(.el-card) {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border: none;
  margin-bottom: 20px;
  transition: all 0.3s;
}

:deep(.el-card:hover) {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  transform: translateY(-4px);
}

:deep(.el-card__header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 18px 24px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

:deep(.el-card__body) {
  padding: 24px;
}

.chart-container {
  height: 400px;
}

.chart-container-large {
  height: 350px;
}

/* 行间距 */
.el-row {
  margin-bottom: 0;
}
</style>