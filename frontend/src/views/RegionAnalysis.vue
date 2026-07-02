<template>
  <div class="region-analysis">
    <!-- 第一行：地图和饼图 -->
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card>
          <template #header>
            <span>全国职位分布地图</span>
          </template>
          <div ref="mapChartRef" class="map-container"></div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <span>区域职位分布</span>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第二行：城市薪资对比和详细表格 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>城市平均薪资 TOP15</span>
          </template>
          <div ref="citySalaryChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>城市职位数量 TOP15</span>
          </template>
          <div ref="cityCountChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第三行：详细数据表格 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>城市数据详情 TOP20</span>
          </template>
          <el-table :data="cityTableData" stripe style="width: 100%">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column prop="city" label="城市" width="120" />
            <el-table-column prop="jobCount" label="职位数量" width="120" sortable>
              <template #default="{ row }">
                <el-tag type="primary">{{ row.jobCount }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="avgSalary" label="平均薪资" width="120" sortable>
              <template #default="{ row }">
                <span style="color: #f56c6c; font-weight: bold;">{{ row.avgSalary }}K</span>
              </template>
            </el-table-column>
            <el-table-column prop="minSalary" label="最低薪资" width="120">
              <template #default="{ row }">
                {{ row.minSalary }}K
              </template>
            </el-table-column>
            <el-table-column prop="maxSalary" label="最高薪资" width="120">
              <template #default="{ row }">
                {{ row.maxSalary }}K
              </template>
            </el-table-column>
            <el-table-column label="薪资区间" min-width="150">
              <template #default="{ row }">
                <el-progress :percentage="getSalaryPercentage(row)" :color="getSalaryColor(row)"
                  :format="() => `${row.minSalary}-${row.maxSalary}K`" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { getCityStats, getRegionDetailStats, getProvinceStats } from '@/api/job'

const mapChartRef = ref(null)
const pieChartRef = ref(null)
const citySalaryChartRef = ref(null)
const cityCountChartRef = ref(null)
const cityTableData = ref([])

let mapChart = null
let pieChart = null
let citySalaryChart = null
let cityCountChart = null

// 城市坐标映射
const cityCoordinates = {
  '北京': [116.4074, 39.9042],
  '上海': [121.4737, 31.2304],
  '广州': [113.2644, 23.1291],
  '深圳': [114.0579, 22.5431],
  '成都': [104.0668, 30.5728],
  '杭州': [120.1551, 30.2741],
  '重庆': [106.5516, 29.5630],
  '武汉': [114.3055, 30.5931],
  '西安': [108.9398, 34.3416],
  '苏州': [120.5954, 31.2989],
  '南京': [118.7969, 32.0603],
  '天津': [117.2010, 39.0842],
  '郑州': [113.6254, 34.7466],
  '长沙': [112.9388, 28.2282],
  '东莞': [113.7518, 23.0206],
  '沈阳': [123.4328, 41.8045],
  '青岛': [120.3826, 36.0671],
  '合肥': [117.2272, 31.8206],
  '佛山': [113.1220, 23.0288],
  '济南': [117.1205, 36.6519]
}

// 获取数据
const fetchData = async () => {
  try {
    const [cityRes, detailRes, provinceRes] = await Promise.all([
      getCityStats(),
      getRegionDetailStats(),
      getProvinceStats()
    ])

    const cityData = cityRes.data || []
    const detailData = detailRes.data || []
    const provinceData = provinceRes.data || []

    cityTableData.value = detailData.slice(0, 20)

    renderMap(cityData)
    renderPieChart(provinceData)
    renderCitySalaryChart(detailData)
    renderCityCountChart(cityData)
  } catch (error) {
    console.error('获取区域数据失败:', error)
  }
}

// 渲染地图（散点图）
const renderMap = (data) => {
  if (!mapChartRef.value) return

  mapChart = echarts.init(mapChartRef.value)

  const scatterData = data
    .filter(item => cityCoordinates[item.city])
    .map(item => ({
      name: item.city,
      value: [
        cityCoordinates[item.city][0],
        cityCoordinates[item.city][1],
        item.count
      ]
    }))

  const option = {
    title: {
      text: '主要城市职位分布',
      left: 'center',
      top: 10
    },
    tooltip: {
      trigger: 'item',
      formatter: function (params) {
        return `${params.name}<br/>职位数量: ${params.value[2]}`
      }
    },
    geo: {
      map: 'china',
      roam: true,
      label: {
        emphasis: {
          show: true
        }
      },
      itemStyle: {
        normal: {
          areaColor: '#f3f3f3',
          borderColor: '#999'
        },
        emphasis: {
          areaColor: '#e0e0e0'
        }
      }
    },
    series: [{
      name: '职位数量',
      type: 'scatter',
      coordinateSystem: 'geo',
      data: scatterData,
      symbolSize: function (val) {
        return Math.max(val[2] / 50, 8)
      },
      label: {
        show: false
      },
      itemStyle: {
        color: '#409eff',
        shadowBlur: 10,
        shadowColor: 'rgba(64, 158, 255, 0.5)'
      },
      emphasis: {
        label: {
          show: true,
          formatter: '{b}',
          position: 'top'
        }
      }
    }]
  }

  // 加载中国地图
  fetch('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json')
    .then(response => response.json())
    .then(chinaJson => {
      echarts.registerMap('china', chinaJson)
      mapChart.setOption(option)
    })
    .catch(() => {
      console.error('地图加载失败，使用柱状图替代')
      renderBarChartFallback(data)
    })
}

// 地图加载失败时的备用图表
const renderBarChartFallback = (data) => {
  const option = {
    title: {
      text: '城市职位分布 TOP15',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: data.slice(0, 15).map(item => item.city),
      axisLabel: { rotate: 45 }
    },
    yAxis: {
      type: 'value',
      name: '职位数量'
    },
    series: [{
      type: 'bar',
      data: data.slice(0, 15).map(item => item.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#409eff' },
          { offset: 1, color: '#67c23a' }
        ])
      }
    }]
  }
  mapChart.setOption(option)
}

// 渲染省份饼图
const renderPieChart = (data) => {
  if (!pieChartRef.value || !data || data.length === 0) return

  pieChart = echarts.init(pieChartRef.value)

  // 过滤掉"其他"并取前10
  const filteredData = data.filter(item => item.province !== '其他').slice(0, 10)

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center',
      textStyle: {
        fontSize: 12
      }
    },
    series: [{
      name: '职位分布',
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['35%', '50%'],
      data: filteredData.map(item => ({
        value: item.count,
        name: item.province
      })),
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  }

  pieChart.setOption(option)
}

// 渲染城市薪资对比
const renderCitySalaryChart = (data) => {
  if (!citySalaryChartRef.value || !data || data.length === 0) return

  citySalaryChart = echarts.init(citySalaryChartRef.value)

  const sortedData = [...data].sort((a, b) => b.avgSalary - a.avgSalary).slice(0, 15)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: sortedData.map(item => item.city),
      axisLabel: { rotate: 30 }
    },
    yAxis: {
      type: 'value',
      name: '平均薪资(K)'
    },
    series: [{
      name: '平均薪资',
      type: 'bar',
      data: sortedData.map(item => item.avgSalary),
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

// 渲染城市职位数量
const renderCityCountChart = (data) => {
  if (!cityCountChartRef.value) return

  cityCountChart = echarts.init(cityCountChartRef.value)

  const top15 = data.slice(0, 15)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: top15.map(item => item.city),
      axisLabel: { rotate: 30 }
    },
    yAxis: {
      type: 'value',
      name: '职位数量'
    },
    series: [{
      name: '职位数量',
      type: 'bar',
      data: top15.map(item => item.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#409eff' },
          { offset: 1, color: '#67c23a' }
        ])
      },
      label: {
        show: true,
        position: 'top'
      }
    }]
  }

  cityCountChart.setOption(option)
}

// 计算薪资百分比（用于进度条）
const getSalaryPercentage = (row) => {
  return Math.min((row.avgSalary / 50) * 100, 100)
}

// 获取薪资颜色
const getSalaryColor = (row) => {
  if (row.avgSalary >= 30) return '#f56c6c'
  if (row.avgSalary >= 20) return '#e6a23c'
  if (row.avgSalary >= 15) return '#409eff'
  return '#67c23a'
}

// 窗口大小改变时重绘
const handleResize = () => {
  mapChart?.resize()
  pieChart?.resize()
  citySalaryChart?.resize()
  cityCountChart?.resize()
}

onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  mapChart?.dispose()
  pieChart?.dispose()
  citySalaryChart?.dispose()
  cityCountChart?.dispose()
})
</script>

<style scoped>
.region-analysis {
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

.map-container {
  height: 500px;
}

.chart-container {
  height: 400px;
}

/* 表格样式 */
:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
  color: #606266;
  font-weight: 600;
}

:deep(.el-table tbody tr:hover > td) {
  background-color: rgba(102, 126, 234, 0.05) !important;
}

:deep(.el-tag) {
  border-radius: 6px;
  font-weight: 500;
}

:deep(.el-progress__text) {
  font-size: 12px !important;
}
</style>