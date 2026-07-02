<template>
    <div class="industry-trend-container">
        <!-- 页面标题 -->
        <div class="page-header">
            <h2 class="page-title">行业趋势分析</h2>
            <p class="page-subtitle">智能分析行业就业趋势 · 热门岗位 · 薪酬预测</p>
        </div>

        <!-- 输入区域 -->
        <el-card class="search-card" shadow="hover">
            <div class="search-area">
                <div class="search-input-group">
                    <el-input v-model="industry" placeholder="输入行业或专业，如：软件工程、Java开发、新能源汽车、人工智能..." size="large"
                        clearable @keyup.enter="handleAnalyze">
                        <template #prefix>
                            <el-icon>
                                <Search />
                            </el-icon>
                        </template>
                    </el-input>
                    <el-button type="primary" size="large" :loading="loading" @click="handleAnalyze"
                        :disabled="!industry.trim()">
                        <el-icon v-if="!loading">
                            <TrendCharts />
                        </el-icon>
                        {{ loading ? '分析中...' : '开始分析' }}
                    </el-button>
                </div>

                <!-- 热门行业快捷选择 -->
                <div class="hot-industries">
                    <span class="label">热门行业：</span>
                    <el-tag v-for="item in hotIndustries" :key="item" @click="selectIndustry(item)"
                        style="cursor: pointer; margin-right: 10px;">
                        {{ item }}
                    </el-tag>
                </div>
            </div>
        </el-card>

        <!-- 分析结果 -->
        <el-card v-if="analysisResult" class="result-card" shadow="hover">
            <template #header>
                <div class="result-header">
                    <div>
                        <el-icon style="font-size: 20px; color: #409eff; margin-right: 8px;">
                            <DocumentChecked />
                        </el-icon>
                        <span style="font-size: 18px; font-weight: 600;">{{ currentIndustry }} - 行业分析报告</span>
                    </div>
                    <el-tag type="success">{{ analyzeTime }}</el-tag>
                </div>
            </template>

            <!-- AI 分析内容 -->
            <div class="analysis-content" v-html="formatAnalysis(analysisResult)"></div>

            <!-- 操作按钮 -->
            <div class="result-actions">
                <el-button :icon="Download" @click="downloadReport">下载报告</el-button>
                <el-button :icon="Share" @click="shareReport">分享</el-button>
                <el-button :icon="Refresh" @click="handleAnalyze">重新分析</el-button>
            </div>
        </el-card>

        <!-- 空状态 -->
        <el-empty v-if="!analysisResult && !loading" description="输入行业名称，获取专业的就业趋势分析" :image-size="200">
            <template #image>
                <el-icon :size="120" color="#409eff">
                    <TrendCharts />
                </el-icon>
            </template>
        </el-empty>

        <!-- 加载状态 -->
        <div v-if="loading" class="loading-state">
            <el-card shadow="hover">
                <div class="loading-content">
                    <el-icon class="loading-icon" :size="60" color="#409eff">
                        <Loading />
                    </el-icon>
                    <h3>正在分析中...</h3>
                    <p>正在从数据库提取 {{ currentIndustry }} 相关数据</p>
                    <p>AI 正在生成深度分析报告</p>
                    <el-progress :percentage="loadingProgress" :indeterminate="loadingProgress >= 90"
                        style="margin-top: 20px;" />
                </div>
            </el-card>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
    Search, TrendCharts, DocumentChecked, Download, Share, Refresh, Loading
} from '@element-plus/icons-vue'
import { analyzeIndustryTrend } from '@/api/ai'

const industry = ref('')
const currentIndustry = ref('')
const analysisResult = ref('')
const loading = ref(false)
const loadingProgress = ref(0)
const analyzeTime = ref('')

// 热门行业
const hotIndustries = ref([
    'Java开发',
    'Python开发',
    '前端开发',
    '人工智能',
    '数据分析',
    '新能源汽车',
    '软件工程',
    '产品经理'
])

// 开始分析
const handleAnalyze = async () => {
    if (!industry.value.trim()) {
        ElMessage.warning('请输入行业或专业名称')
        return
    }

    loading.value = true
    loadingProgress.value = 0
    currentIndustry.value = industry.value.trim()
    analysisResult.value = ''

    // 模拟进度条
    const progressInterval = setInterval(() => {
        if (loadingProgress.value < 90) {
            loadingProgress.value += Math.random() * 15
        }
    }, 500)

    try {
        const res = await analyzeIndustryTrend(currentIndustry.value)

        clearInterval(progressInterval)
        loadingProgress.value = 100

        setTimeout(() => {
            analysisResult.value = res.data.reply
            analyzeTime.value = formatTime(new Date(res.data.timestamp))
            loading.value = false

            // 滚动到结果区域
            setTimeout(() => {
                document.querySelector('.result-card')?.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                })
            }, 100)
        }, 500)

    } catch (error) {
        clearInterval(progressInterval)
        loading.value = false
        ElMessage.error('分析失败，请稍后重试')
        console.error('行业分析失败:', error)
    }
}

// 选择热门行业
const selectIndustry = (item) => {
    industry.value = item
    handleAnalyze()
}

// 格式化分析结果
const formatAnalysis = (content) => {
    if (!content) return ''

    return content
        // Markdown 标题
        .replace(/## (.*?)(\n|$)/g, '<h3 style="color: #303133; margin: 24px 0 16px; font-size: 20px; font-weight: 600;">$1</h3>')
        .replace(/### (.*?)(\n|$)/g, '<h4 style="color: #606266; margin: 20px 0 12px; font-size: 16px; font-weight: 600;">$1</h4>')

        // Markdown 粗体
        .replace(/\*\*(.*?)\*\*/g, '<strong style="color: #409eff;">$1</strong>')

        // 列表项
        .replace(/^- (.*?)$/gm, '<li style="margin: 8px 0; line-height: 1.8;">$1</li>')
        .replace(/^(\d+)\. (.*?)$/gm, '<li style="margin: 8px 0; line-height: 1.8;">$2</li>')

        // 包裹列表
        .replace(/((?:<li.*?<\/li>\s*)+)/g, '<ul style="padding-left: 20px; margin: 12px 0;">$1</ul>')

        // 换行
        .replace(/\n/g, '<br>')

        // 美化表格区域标记
        .replace(/【(.*?)】/g, '<div class="section-tag">$1</div>')

        // emoji 高亮
        .replace(/(✅|📊|💰|🔥|📈|💡|⚠️|🎯)/g, '<span style="font-size: 18px;">$1</span>')
}

// 格式化时间
const formatTime = (date) => {
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    })
}

// 下载报告
const downloadReport = () => {
    const blob = new Blob([analysisResult.value], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${currentIndustry.value}_行业分析报告_${new Date().toLocaleDateString()}.txt`
    link.click()
    URL.revokeObjectURL(url)
    ElMessage.success('报告已下载')
}

// 分享报告
const shareReport = () => {
    ElMessage.info('分享功能开发中...')
}
</script>

<style scoped>
.industry-trend-container {
    max-width: 1200px;
    margin: 0 auto;
}

/* 页面标题 */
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

/* 搜索卡片 */
.search-card {
    border-radius: 12px;
    margin-bottom: 24px;
}

.search-area {
    padding: 10px;
}

.search-input-group {
    display: flex;
    gap: 12px;
    margin-bottom: 20px;
}

.search-input-group .el-input {
    flex: 1;
}

.search-input-group :deep(.el-input__wrapper) {
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.search-input-group .el-button {
    padding: 12px 32px;
    border-radius: 10px;
    font-weight: 500;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
}

.hot-industries {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
}

.hot-industries .label {
    color: #606266;
    font-size: 14px;
    font-weight: 500;
}

/* 结果卡片 */
.result-card {
    border-radius: 12px;
    margin-bottom: 24px;
}

.result-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.analysis-content {
    line-height: 1.8;
    color: #303133;
    font-size: 15px;
    min-height: 200px;
    max-height: 800px;
    overflow-y: auto;
    padding: 20px;
    background: #fafafa;
    border-radius: 8px;
}

.analysis-content :deep(.section-tag) {
    display: inline-block;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 4px 12px;
    border-radius: 6px;
    font-weight: 600;
    margin: 16px 0 8px;
    font-size: 14px;
}

.analysis-content :deep(h3) {
    border-left: 4px solid #409eff;
    padding-left: 12px;
}

.analysis-content :deep(ul) {
    background: white;
    padding: 16px 20px 16px 40px;
    border-radius: 6px;
    margin: 12px 0;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.result-actions {
    display: flex;
    gap: 12px;
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid #e4e7ed;
}

/* 加载状态 */
.loading-state {
    margin-top: 24px;
}

.loading-content {
    text-align: center;
    padding: 40px;
}

.loading-icon {
    animation: rotate 2s linear infinite;
}

@keyframes rotate {
    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}

.loading-content h3 {
    margin: 20px 0 10px;
    color: #303133;
    font-size: 20px;
}

.loading-content p {
    color: #909399;
    margin: 8px 0;
}

/* 滚动条 */
.analysis-content::-webkit-scrollbar {
    width: 6px;
}

.analysis-content::-webkit-scrollbar-track {
    background: #f0f0f0;
    border-radius: 3px;
}

.analysis-content::-webkit-scrollbar-thumb {
    background: #409eff;
    border-radius: 3px;
}
</style>