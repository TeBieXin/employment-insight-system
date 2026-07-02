<template>
  <div class="job-list-container">
    <!-- 搜索和筛选区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="搜索职位或公司" clearable style="width: 250px;"
            @clear="handleSearch">
            <template #prefix>
              <el-icon>
                <Search />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item label="城市">
          <el-select v-model="searchForm.city" placeholder="选择城市" clearable style="width: 150px;"
            @change="handleSearch">
            <el-option v-for="city in cityOptions" :key="city" :label="city" :value="city" />
          </el-select>
        </el-form-item>

        <el-form-item label="学历">
          <el-select v-model="searchForm.education" placeholder="选择学历" clearable style="width: 150px;"
            @change="handleSearch">
            <el-option v-for="edu in educationOptions" :key="edu" :label="edu" :value="edu" />
          </el-select>
        </el-form-item>

        <el-form-item label="经验">
          <el-select v-model="searchForm.experience" placeholder="选择经验" clearable style="width: 150px;"
            @change="handleSearch">
            <el-option v-for="exp in experienceOptions" :key="exp" :label="exp" :value="exp" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSearch" :icon="Search">
            搜索
          </el-button>
          <el-button @click="handleReset" :icon="RefreshLeft">
            重置
          </el-button>
          <el-button type="info" :icon="moreFiltersVisible ? 'ArrowUp' : 'ArrowDown'" @click="toggleMoreFilters">
            {{ moreFiltersVisible ? '收起' : '更多筛选' }}
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 高级筛选区域 -->
      <el-collapse-transition>
        <div v-show="moreFiltersVisible" class="more-filters">
          <el-divider />
          <el-form :inline="true" :model="searchForm">
            <el-form-item label="薪资范围">
              <el-input-number v-model="searchForm.minSalary" :min="0" :max="100" placeholder="最低"
                style="width: 120px;" />
              <span style="margin: 0 10px;">-</span>
              <el-input-number v-model="searchForm.maxSalary" :min="0" :max="100" placeholder="最高"
                style="width: 120px;" />
              <span style="margin-left: 10px; color: #909399;">K/月</span>
            </el-form-item>
          </el-form>
        </div>
      </el-collapse-transition>
    </el-card>

    <!-- 职位列表 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>职位列表</span>
          <el-tag type="success">共 {{ total }} 条数据</el-tag>
        </div>
      </template>

      <el-table :data="jobList" style="width: 100%" v-loading="loading" :header-cell-style="{ background: '#f5f7fa' }">
        <el-table-column type="index" label="序号" width="60" />

        <el-table-column prop="jobTitle" label="职位名称" width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="viewDetail(row)">
              {{ row.jobTitle }}
            </el-link>
          </template>
        </el-table-column>

        <el-table-column prop="companyName" label="公司名称" width="200" show-overflow-tooltip />

        <el-table-column prop="city" label="城市" width="100">
          <template #default="{ row }">
            <el-tag type="info" size="small">{{ row.city }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="salaryText" label="薪资" width="150">
          <template #default="{ row }">
            <span style="color: #f56c6c; font-weight: bold;">
              {{ row.salaryText || formatSalary(row) }}
            </span>
          </template>
        </el-table-column>

        <el-table-column prop="experience" label="经验要求" width="120" />

        <el-table-column prop="education" label="学历要求" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.education }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="companyType" label="公司类型" width="150" show-overflow-tooltip />

        <el-table-column prop="publishTime" label="发布时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.publishTime) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetail(row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination v-model:current-page="searchForm.pageNum" v-model:page-size="searchForm.pageSize"
        :page-sizes="[10, 20, 50, 100]" :total="total" layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange" @current-change="handleCurrentChange"
        style="margin-top: 20px; justify-content: center;" />
    </el-card>

    <!-- 职位详情对话框 -->
    <el-dialog v-model="detailVisible" :title="currentJob.jobTitle" width="800px" destroy-on-close>
      <el-descriptions :column="2" border v-if="currentJob">
        <el-descriptions-item label="公司名称">
          {{ currentJob.companyName }}
        </el-descriptions-item>
        <el-descriptions-item label="公司类型">
          {{ currentJob.companyType }}
        </el-descriptions-item>
        <el-descriptions-item label="公司规模">
          {{ currentJob.companySize }}
        </el-descriptions-item>
        <el-descriptions-item label="所属行业">
          {{ currentJob.industry }}
        </el-descriptions-item>
        <el-descriptions-item label="工作城市">
          {{ currentJob.city }} - {{ currentJob.district }}
        </el-descriptions-item>
        <el-descriptions-item label="薪资待遇">
          <span style="color: #f56c6c; font-weight: bold;">
            {{ currentJob.salaryText || formatSalary(currentJob) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="经验要求">
          {{ currentJob.experience }}
        </el-descriptions-item>
        <el-descriptions-item label="学历要求">
          {{ currentJob.education }}
        </el-descriptions-item>
        <el-descriptions-item label="职位类型">
          {{ currentJob.jobType }}
        </el-descriptions-item>
        <el-descriptions-item label="发布时间">
          {{ formatDate(currentJob.publishTime) }}
        </el-descriptions-item>
        <el-descriptions-item label="技能要求" :span="2">
          <el-tag v-for="skill in getSkills(currentJob.skills)" :key="skill"
            style="margin-right: 5px; margin-bottom: 5px;" type="success">
            {{ skill }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="福利待遇" :span="2">
          <el-tag v-for="welfare in getWelfares(currentJob.welfare)" :key="welfare"
            style="margin-right: 5px; margin-bottom: 5px;" type="warning">
            {{ welfare }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="职位描述" :span="2">
          <div style="white-space: pre-line; line-height: 1.8;">
            {{ currentJob.description || '暂无描述' }}
          </div>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, RefreshLeft } from '@element-plus/icons-vue'
import axios from 'axios'

const loading = ref(false)
const jobList = ref([])
const total = ref(0)
const moreFiltersVisible = ref(false)
const detailVisible = ref(false)
const currentJob = ref({})

// 筛选选项
const cityOptions = ref([])
const educationOptions = ref([])
const experienceOptions = ref([])

// 搜索表单
const searchForm = reactive({
  pageNum: 1,
  pageSize: 10,
  keyword: '',
  city: '',
  minSalary: null,
  maxSalary: null,
  education: '',
  experience: ''
})

// 获取筛选选项
const fetchFilters = async () => {
  try {
    const res = await axios.get('/api/jobs/filters')
    if (res.data.code === 200) {
      cityOptions.value = res.data.data.cities || []
      educationOptions.value = res.data.data.educations || []
      experienceOptions.value = res.data.data.experiences || []
    }
  } catch (error) {
    console.error('获取筛选条件失败:', error)
  }
}

// 获取职位列表
const fetchJobList = async () => {
  loading.value = true

  // 添加超时保护
  const controller = new AbortController()
  const timeoutId = setTimeout(() => controller.abort(), 10000)

  try {
    const params = {
      pageNum: searchForm.pageNum,
      pageSize: searchForm.pageSize
    }

    // 只添加有值的参数
    if (searchForm.keyword && searchForm.keyword.trim()) {
      params.keyword = searchForm.keyword.trim()
    }
    if (searchForm.city) {
      params.city = searchForm.city
    }
    if (searchForm.minSalary) {
      params.minSalary = searchForm.minSalary * 1000
    }
    if (searchForm.maxSalary) {
      params.maxSalary = searchForm.maxSalary * 1000
    }
    if (searchForm.education) {
      params.education = searchForm.education
    }
    if (searchForm.experience) {
      params.experience = searchForm.experience
    }

    console.log('请求参数:', params)  // 调试用，可以看到发送的参数

    const res = await axios.get('/api/jobs/list-simple', {
      params,
      signal: controller.signal
    })

    clearTimeout(timeoutId)

    if (res.data.code === 200) {
      // 数据格式转换
      jobList.value = res.data.data.records.map(item => ({
        id: item.id,
        jobTitle: item.jobTitle || item.jobtitle,
        companyName: item.companyName || item.companyname,
        city: item.city,
        district: item.district,
        salaryMin: item.salaryMin || item.salarymin,
        salaryMax: item.salaryMax || item.salarymax,
        salaryAvg: item.salaryAvg || item.salaryavg,
        salaryText: item.salaryText || item.salarytext,
        education: item.education,
        experience: item.experience,
        jobType: item.jobType || item.jobtype,
        companyType: item.companyType || item.companytype,
        companySize: item.companySize || item.companysize,
        industry: item.industry,
        skills: item.skills,
        welfare: item.welfare,
        description: item.description,
        publishTime: item.publishTime || item.publishtime
      }))
      total.value = res.data.data.total

      console.log('加载成功，共', total.value, '条数据')  // 调试用
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      ElMessage.error('请求超时，请稍后重试')
    } else {
      ElMessage.error('获取职位列表失败')
    }
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  searchForm.pageNum = 1
  fetchJobList()
}

// 重置
const handleReset = () => {
  searchForm.keyword = ''
  searchForm.city = ''
  searchForm.minSalary = null
  searchForm.maxSalary = null
  searchForm.education = ''
  searchForm.experience = ''
  searchForm.pageNum = 1
  fetchJobList()
}

// 切换更多筛选
const toggleMoreFilters = () => {
  moreFiltersVisible.value = !moreFiltersVisible.value
}

// 页码改变
const handleCurrentChange = () => {
  fetchJobList()
}

// 每页条数改变
const handleSizeChange = () => {
  searchForm.pageNum = 1
  fetchJobList()
}

// 查看详情
const viewDetail = (row) => {
  currentJob.value = row
  detailVisible.value = true
}

// 格式化薪资
const formatSalary = (job) => {
  if (job.salaryMin && job.salaryMax) {
    return `${(job.salaryMin / 1000).toFixed(0)}-${(job.salaryMax / 1000).toFixed(0)}K`
  }
  return '面议'
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取技能列表
const getSkills = (skillsStr) => {
  if (!skillsStr) return []
  return skillsStr.split(',').filter(s => s.trim())
}

// 获取福利列表
const getWelfares = (welfareStr) => {
  if (!welfareStr) return []
  return welfareStr.split(',').filter(w => w.trim())
}

onMounted(() => {
  fetchFilters()
  fetchJobList()
})
</script>

<style scoped>
.job-list-container {
  max-width: 1400px;
  margin: 0 auto;
}

/* 搜索卡片 */
.search-card {
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border: none;
}

.search-card :deep(.el-card__body) {
  padding: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.search-form {
  margin-bottom: 0;
}

.search-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.search-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: #606266;
}

.search-form :deep(.el-button) {
  border-radius: 8px;
  padding: 12px 24px;
  font-weight: 500;
}

.search-form :deep(.el-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.search-form :deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

.more-filters {
  margin-top: 10px;
  padding-top: 20px;
}

/* 列表卡片 */
.list-card {
  border-radius: 12px;
  min-height: 600px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border: none;
}

.list-card :deep(.el-card__header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 20px 24px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
}

.list-card :deep(.el-card__body) {
  padding: 24px;
}

/* 表格样式 */
.list-card :deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

.list-card :deep(.el-table th) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
  color: #606266;
  font-weight: 600;
}

.list-card :deep(.el-table tbody tr:hover > td) {
  background-color: rgba(102, 126, 234, 0.05) !important;
}

.list-card :deep(.el-link) {
  font-weight: 500;
}

.list-card :deep(.el-tag) {
  border-radius: 6px;
  font-weight: 500;
}

.list-card :deep(.el-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 6px;
}

.list-card :deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

/* 分页样式 */
.list-card :deep(.el-pagination) {
  margin-top: 20px;
  padding: 20px 0;
  display: flex;
  justify-content: center;
  background: #fafafa;
  border-radius: 8px;
}

.list-card :deep(.el-pagination button) {
  border-radius: 6px;
}

.list-card :deep(.el-pager li) {
  border-radius: 6px;
}

.list-card :deep(.el-pager li.is-active) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

/* 详情对话框 */
:deep(.el-dialog) {
  border-radius: 12px;
}

:deep(.el-dialog__header) {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  border-radius: 12px 12px 0 0;
  padding: 20px 24px;
}

:deep(.el-dialog__title) {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

:deep(.el-descriptions__label) {
  font-weight: 600;
  background: #fafafa;
}

:deep(.el-descriptions__content) {
  color: #606266;
}
</style>