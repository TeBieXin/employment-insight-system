<template>
  <div class="skill-analysis">
    <el-row :gutter="20">
      <!-- 技能词云 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>热门技能词云</span>
              <el-tag type="info">数据来源：{{ totalSkills }} 个技能标签</el-tag>
            </div>
          </template>
          <div ref="wordCloudRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 技能排行 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>技能需求 TOP15</span>
          </template>
          <div ref="skillRankRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 技能薪资关系 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>热门技能薪资对比 TOP15</span>
          </template>
          <div ref="skillSalaryRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'
import { getSkillStats, getSkillSalaryStats } from '@/api/job'

const wordCloudRef = ref(null)
const skillRankRef = ref(null)
const skillSalaryRef = ref(null)
const totalSkills = ref(0)

let wordCloudChart = null
let skillRankChart = null
let skillSalaryChart = null

// 获取技能数据
const fetchSkillData = async () => {
  try {
    const [skillRes, skillSalaryRes] = await Promise.all([
      getSkillStats(),
      getSkillSalaryStats()
    ])

    const skillData = skillRes.data || []
    const skillSalaryData = skillSalaryRes.data || []

    totalSkills.value = skillData.length

    // 如果数据为空，使用模拟数据
    if (skillData.length === 0) {
      const mockData = generateMockSkillData()
      renderWordCloud(mockData)
      renderSkillRank(mockData)
      renderSkillSalary(mockData)
    } else {
      renderWordCloud(skillData)
      renderSkillRank(skillData)
      renderSkillSalary(skillSalaryData.length > 0 ? skillSalaryData : skillData)
    }
  } catch (error) {
    console.error('获取技能数据失败:', error)
    // 使用模拟数据
    const mockData = generateMockSkillData()
    renderWordCloud(mockData)
    renderSkillRank(mockData)
    renderSkillSalary(mockData)
  }
}

// 生成模拟数据
const generateMockSkillData = () => {
  const skills = [
    { name: 'Java', count: 2500 },
    { name: 'Python', count: 1800 },
    { name: 'JavaScript', count: 1500 },
    { name: 'Spring Boot', count: 2200 },
    { name: 'MySQL', count: 2000 },
    { name: 'Vue', count: 1200 },
    { name: 'React', count: 1100 },
    { name: 'Redis', count: 1300 },
    { name: 'Linux', count: 1400 },
    { name: 'Git', count: 1600 },
    { name: 'Docker', count: 900 },
    { name: 'Kubernetes', count: 600 },
    { name: 'MyBatis', count: 1700 },
    { name: 'Spring Cloud', count: 1000 },
    { name: 'Node.js', count: 800 },
    { name: 'MongoDB', count: 700 },
    { name: 'Elasticsearch', count: 650 },
    { name: 'Kafka', count: 580 },
    { name: 'Nginx', count: 850 },
    { name: 'TypeScript', count: 720 }
  ]
  return skills
}

// 渲染词云
const renderWordCloud = (data) => {
  if (!wordCloudRef.value) return

  wordCloudChart = echarts.init(wordCloudRef.value)

  const option = {
    tooltip: {
      show: true,
      formatter: function (params) {
        return params.name + ': ' + params.value + ' 个职位'
      }
    },
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      left: 'center',
      top: 'center',
      width: '100%',
      height: '100%',
      right: null,
      bottom: null,
      sizeRange: [14, 60],
      rotationRange: [-90, 90],
      rotationStep: 45,
      gridSize: 10,
      drawOutOfBound: false,
      layoutAnimation: true,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: function () {
          const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399', '#5470c6', '#91cc75', '#fac858']
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      emphasis: {
        focus: 'self',
        textStyle: {
          shadowBlur: 10,
          shadowColor: '#333'
        }
      },
      data: data.map(item => ({
        name: item.name || item.skillName,
        value: item.count
      }))
    }]
  }

  wordCloudChart.setOption(option)
}

// 渲染技能排行
const renderSkillRank = (data) => {
  if (!skillRankRef.value) return

  skillRankChart = echarts.init(skillRankRef.value)

  const top15 = data.slice(0, 15)  // ← 改这里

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
      name: '需求量'
    },
    yAxis: {
      type: 'category',
      data: top15.map(item => item.name || item.skillName).reverse(),  // ← 改这里
      axisLabel: {
        fontSize: 11
      }
    },
    series: [{
      name: '需求量',
      type: 'bar',
      data: top15.map(item => item.count).reverse(),  // ← 改这里
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#67c23a' },
          { offset: 1, color: '#409eff' }
        ]),
        borderRadius: [0, 5, 5, 0]
      },
      label: {
        show: true,
        position: 'right',
        formatter: '{c}'
      }
    }]
  }

  skillRankChart.setOption(option)
}
// 渲染技能薪资关系
const renderSkillSalary = (data) => {
  if (!skillSalaryRef.value || !data || data.length === 0) return

  skillSalaryChart = echarts.init(skillSalaryRef.value)

  const top15 = data.slice(0, 15)  // ← 改这里

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: ['需求量', '平均薪资']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: top15.map(item => item.name || item.skillName),  // ← 改这里
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: [
      {
        type: 'value',
        name: '需求量',
        position: 'left'
      },
      {
        type: 'value',
        name: '平均薪资(K)',
        position: 'right'
      }
    ],
    series: [
      {
        name: '需求量',
        type: 'bar',
        data: top15.map(item => item.count),  // ← 改这里
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#409eff' },
            { offset: 1, color: '#67c23a' }
          ])
        }
      },
      {
        name: '平均薪资',
        type: 'line',
        yAxisIndex: 1,
        data: top15.map(item => item.avgSalary || (item.count / 100).toFixed(1)),  // ← 改这里
        itemStyle: {
          color: '#f56c6c'
        },
        lineStyle: {
          width: 3
        },
        smooth: true
      }
    ]
  }

  skillSalaryChart.setOption(option)
}

const handleResize = () => {
  wordCloudChart?.resize()
  skillRankChart?.resize()
  skillSalaryChart?.resize()
}

onMounted(() => {
  fetchSkillData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  wordCloudChart?.dispose()
  skillRankChart?.dispose()
  skillSalaryChart?.dispose()
})
</script>

<style scoped>
.skill-analysis {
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
  display: flex;
  justify-content: space-between;
  align-items: center;
}

:deep(.el-card__body) {
  padding: 24px;
}

.chart-container {
  height: 500px;
}

.chart-container-large {
  height: 450px;
}
</style>