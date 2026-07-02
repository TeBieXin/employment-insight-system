<template>
    <div class="resume-match-page">
        <!-- 顶部标题卡片 -->
        <el-card class="header-card" shadow="never">
            <div class="page-title">
                <div class="title-icon">
                    <el-icon :size="32" color="#fff">
                        <DocumentChecked />
                    </el-icon>
                </div>
                <div class="title-content">
                    <h2>🎯 智能简历匹配分析</h2>
                    <p>上传简历文件，输入职位描述，AI 智能分析匹配度和优化建议</p>
                </div>
            </div>
        </el-card>

        <el-row :gutter="20" class="content-row">
            <!-- 左侧：输入区域 -->
            <el-col :span="10">
                <!-- 简历上传卡片 -->
                <el-card class="input-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <Document />
                                </el-icon> 简历上传</span>
                            <el-tag v-if="resumeContent" type="success" size="small" effect="dark">
                                ✓ 已上传
                            </el-tag>
                        </div>
                    </template>

                    <el-upload ref="uploadRef" class="upload-area" drag :auto-upload="false"
                        :on-change="handleFileChange" :before-upload="beforeUpload" :limit="1" :show-file-list="false"
                        accept=".pdf,.doc,.docx,.txt">
                        <div class="upload-content">
                            <el-icon class="upload-icon" :size="48">
                                <UploadFilled />
                            </el-icon>
                            <div class="upload-text">
                                <p>将简历拖到此处，或 <em>点击上传</em></p>
                                <p class="upload-tip">支持 PDF / Word / TXT，最大 5MB</p>
                            </div>
                        </div>
                    </el-upload>

                    <!-- 简历内容预览 -->
                    <transition name="fade">
                        <div v-if="resumeContent" class="resume-preview">
                            <div class="preview-header">
                                <span>📝 内容预览（{{ resumeContent.length }} 字）</span>
                                <el-button link type="danger" size="small" @click="clearResume">
                                    <el-icon>
                                        <Delete />
                                    </el-icon> 清除
                                </el-button>
                            </div>
                            <div class="preview-content">
                                {{ resumeContent.substring(0, 500) }}{{ resumeContent.length > 500 ? '...' : '' }}
                            </div>
                        </div>
                    </transition>
                </el-card>

                <!-- JD 输入卡片 -->
                <el-card class="input-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <Briefcase />
                                </el-icon> 职位描述（JD）</span>
                        </div>
                    </template>

                    <el-form :model="matchForm" label-position="top">
                        <el-form-item label="目标职位">
                            <el-input v-model="matchForm.position" placeholder="例如：Java 高级开发工程师" clearable size="large">
                                <template #prefix>
                                    <el-icon>
                                        <Promotion />
                                    </el-icon>
                                </template>
                            </el-input>
                        </el-form-item>

                        <el-form-item label="职位描述 / 岗位要求">
                            <el-input v-model="matchForm.jdContent" type="textarea" :rows="8"
                                placeholder="请粘贴完整的职位描述（JD）内容，包括岗位职责、任职要求、技能要求等..." resize="none" />
                        </el-form-item>

                        <el-button type="primary" size="large" :loading="analyzing" :disabled="!canAnalyze"
                            @click="startAnalysis" class="analyze-btn">
                            <el-icon v-if="!analyzing">
                                <MagicStick />
                            </el-icon>
                            {{ analyzing ? 'AI 深度分析中...' : '开始智能匹配分析' }}
                        </el-button>
                    </el-form>
                </el-card>
            </el-col>

            <!-- 右侧：结果展示 -->
            <el-col :span="14">
                <el-card class="result-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <DataAnalysis />
                                </el-icon> 匹配分析报告</span>
                            <el-button v-if="analysisResult" type="primary" size="small" @click="exportReport">
                                <el-icon>
                                    <Download />
                                </el-icon> 导出
                            </el-button>
                        </div>
                    </template>

                    <!-- 空状态 -->
                    <div v-if="!analysisResult && !analyzing" class="empty-state">
                        <el-icon :size="80" color="#dcdfe6">
                            <Cpu />
                        </el-icon>
                        <p class="empty-title">等待分析</p>
                        <p class="empty-desc">上传简历并输入 JD 后，点击分析按钮</p>
                    </div>

                    <!-- 加载状态 -->
                    <div v-if="analyzing" class="loading-state">
                        <div class="loading-animation">
                            <el-icon class="is-loading" :size="60" color="#409EFF">
                                <Loading />
                            </el-icon>
                        </div>
                        <p class="loading-title">AI 正在深度分析中</p>
                        <p class="loading-desc">正在对比简历与职位要求，预计需要 15-30 秒...</p>
                        <el-progress :percentage="loadingProgress" :stroke-width="8" :show-text="false"
                            class="loading-progress" />
                    </div>

                    <!-- 分析结果 -->
                    <div v-if="analysisResult && !analyzing" class="analysis-result">
                        <!-- 快速概览 -->
                        <div class="result-overview">
                            <div class="overview-item score">
                                <div class="overview-icon">
                                    <el-icon :size="28" color="#409EFF">
                                        <TrendCharts />
                                    </el-icon>
                                </div>
                                <div class="overview-info">
                                    <span class="label">AI 智能分析</span>
                                    <span class="value">已完成</span>
                                </div>
                            </div>
                            <div class="overview-item time">
                                <div class="overview-icon">
                                    <el-icon :size="28" color="#67C23A">
                                        <Clock />
                                    </el-icon>
                                </div>
                                <div class="overview-info">
                                    <span class="label">分析时间</span>
                                    <span class="value">{{ analysisTime }}</span>
                                </div>
                            </div>
                            <div class="overview-item position">
                                <div class="overview-icon">
                                    <el-icon :size="28" color="#E6A23C">
                                        <Briefcase />
                                    </el-icon>
                                </div>
                                <div class="overview-info">
                                    <span class="label">目标职位</span>
                                    <span class="value">{{ matchForm.position || '未指定' }}</span>
                                </div>
                            </div>
                        </div>

                        <!-- 详细分析内容 -->
                        <div class="result-detail">
                            <div class="detail-content" v-html="formatResult(analysisResult)"></div>
                        </div>
                    </div>
                </el-card>
            </el-col>
        </el-row>
    </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
    DocumentChecked,
    Document,
    UploadFilled,
    Delete,
    Briefcase,
    Promotion,
    MagicStick,
    DataAnalysis,
    Download,
    Cpu,
    Loading,
    TrendCharts,
    Clock
} from '@element-plus/icons-vue'
import { uploadResume, analyzeResumeMatch } from '@/api/ai'

// ==================== 响应式数据 ====================
const uploadRef = ref(null)
const resumeContent = ref('')
const analyzing = ref(false)
const analysisResult = ref('')
const analysisTime = ref('')
const loadingProgress = ref(0)
let progressTimer = null

const matchForm = ref({
    position: '',
    jdContent: ''
})

// ==================== 计算属性 ====================
const canAnalyze = computed(() => {
    return resumeContent.value.trim() && matchForm.value.jdContent.trim()
})

// ==================== 文件处理 ====================
const handleFileChange = async (file) => {
    console.log('📁 选择文件:', file.name)

    const formData = new FormData()
    formData.append('file', file.raw)

    try {
        ElMessage.info({
            message: '正在解析简历...',
            duration: 2000
        })

        const res = await uploadResume(formData)

        if (res.code === 200) {
            resumeContent.value = res.data
            ElMessage.success('✅ 简历解析成功！')
        } else {
            ElMessage.error(res.msg || '简历解析失败')
            uploadRef.value?.clearFiles()
        }
    } catch (error) {
        console.error('❌ 上传失败:', error)
        ElMessage.error('文件上传失败，请重试')
        uploadRef.value?.clearFiles()
    }
}

const beforeUpload = (file) => {
    const validTypes = [
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'text/plain'
    ]
    const isValidType = validTypes.includes(file.type)
    const isLt5M = file.size / 1024 / 1024 < 5

    if (!isValidType) {
        ElMessage.error('仅支持 PDF、Word、TXT 格式！')
    }
    if (!isLt5M) {
        ElMessage.error('文件大小不能超过 5MB！')
    }

    return isValidType && isLt5M
}

const clearResume = () => {
    ElMessageBox.confirm('确定要清除已上传的简历吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
    }).then(() => {
        resumeContent.value = ''
        uploadRef.value?.clearFiles()
        ElMessage.success('已清除')
    }).catch(() => { })
}

// ==================== 分析功能 ====================
const startAnalysis = async () => {
    if (!canAnalyze.value) {
        ElMessage.warning('⚠️ 请先上传简历并输入职位描述')
        return
    }

    analyzing.value = true
    analysisResult.value = ''
    loadingProgress.value = 0

    // 模拟进度条
    progressTimer = setInterval(() => {
        if (loadingProgress.value < 90) {
            loadingProgress.value += Math.random() * 15
        }
    }, 1000)

    const startTime = Date.now()

    try {
        const res = await analyzeResumeMatch({
            resumeContent: resumeContent.value,
            jdContent: matchForm.value.jdContent,
            position: matchForm.value.position
        })

        clearInterval(progressTimer)
        loadingProgress.value = 100

        const elapsed = ((Date.now() - startTime) / 1000).toFixed(1)
        analysisTime.value = `${elapsed} 秒`

        if (res.code === 200) {
            analysisResult.value = res.data.reply
            ElMessage.success('✅ 分析完成！')
        } else {
            ElMessage.error(res.msg || '分析失败')
        }
    } catch (error) {
        clearInterval(progressTimer)
        console.error('❌ 分析失败:', error)
        ElMessage.error('服务异常，请稍后重试')
    } finally {
        analyzing.value = false
    }
}

// ==================== 结果格式化（修复版） ====================
// ==================== 结果格式化（清理 Markdown 版） ====================
const formatResult = (text) => {
    if (!text) return ''

    let html = text
        // 统一换行符
        .replace(/\r\n/g, '\n')
        .replace(/\r/g, '\n')

        // ========== 清理 Markdown 语法 ==========
        // 删除 ### ## # 标题符号，保留内容
        .replace(/^#{1,6}\s*/gm, '')

        // **加粗** 转为 <strong>
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')

        // *斜体* 转为 <em>
        .replace(/\*(.*?)\*/g, '<em>$1</em>')

        // `代码` 转为 code 样式
        .replace(/`(.*?)`/g, '<code class="inline-code">$1</code>')

        // 删除多余的 * 号
        .replace(/\*{1,2}/g, '')

        // 删除 --- 分隔线
        .replace(/^-{3,}$/gm, '')

        // 删除 === 分隔线
        .replace(/^={3,}$/gm, '')

        // ========== 格式化内容 ==========
        // 大标题【xxx】
        .replace(/【(.*?)】/g, '\n<div class="section-title">📌 $1</div>\n')

        // 数字列表 1. 2. 3. 或 1、2、3、
        .replace(/(\d+)[\.、]\s*/g, '\n<div class="list-item"><span class="item-num">$1</span><span class="item-text">')

        // - 或 • 开头的列表
        .replace(/\n[-•]\s*/g, '\n<div class="bullet-item">• ')

        // ========== 关键词高亮 ==========
        .replace(/(优秀|良好|匹配|符合|具备|熟练|精通|掌握|丰富|扎实)/g, '<span class="hl-good">$1</span>')
        .replace(/(缺少|不足|建议|需要|缺乏|较弱|欠缺|薄弱|补充|加强|提升)/g, '<span class="hl-warn">$1</span>')
        .replace(/(重要|关键|必须|核心|必备|强烈)/g, '<span class="hl-key">$1</span>')

        // 技能标签
        .replace(/(Java|Python|JavaScript|TypeScript|Vue|React|Angular|Spring|SpringBoot|Spring Boot|MyBatis|MySQL|PostgreSQL|MongoDB|Redis|Docker|Linux|Git|Kubernetes|AWS|Node\.js|Golang|Go|C\+\+|HTML|CSS|Webpack|Nginx|RabbitMQ|Kafka|ElasticSearch|微服务|分布式)/gi,
            '<span class="skill-tag">$1</span>')

        // 百分比和分数
        .replace(/(\d+)[%％]/g, '<span class="score-num">$1%</span>')
        .replace(/(\d+)\s*分/g, '<span class="score-num">$1分</span>')

        // 换行转换
        .replace(/\n/g, '</span></div>')

        // ========== 清理多余标签 ==========
        .replace(/<\/span><\/div>/g, '</div>')
        .replace(/<span class="item-text"><\/div>/g, '</div>')
        .replace(/^<\/div>/, '')
        .replace(/<div class="list-item"><span class="item-num">(\d+)<\/span><span class="item-text"><\/div>/g, '')
        .replace(/<div><\/div>/g, '')
        .replace(/(<div class="section-title">📌\s*<\/div>)/g, '')

        // 清理连续空 div
        .replace(/(<\/div>\s*){3,}/g, '</div></div>')

    return `<div class="result-wrapper">${html}</div>`
}

// ==================== 导出报告 ====================
const exportReport = () => {
    const content = `
  ╔══════════════════════════════════════════════════════════════╗
  ║                    智能简历匹配分析报告                        ║
  ╚══════════════════════════════════════════════════════════════╝
  
  📋 基本信息
  ────────────────────────────────────────
    目标职位：${matchForm.value.position || '未指定'}
    分析时间：${new Date().toLocaleString()}
    耗时：${analysisTime.value}
  
  📊 分析结果
  ────────────────────────────────────────
  ${analysisResult.value.replace(/<br>/g, '\n').replace(/<[^>]+>/g, '')}
  
  ────────────────────────────────────────
  📌 本报告由「就业洞察系统 - AI 助手」生成
    `

    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `简历匹配报告_${matchForm.value.position || 'Report'}_${Date.now()}.txt`
    link.click()
    URL.revokeObjectURL(url)

    ElMessage.success('📥 报告已导出')
}

// 清理定时器
onUnmounted(() => {
    if (progressTimer) {
        clearInterval(progressTimer)
    }
})
</script>

<style scoped>
.resume-match-page {
    padding: 0;
    min-height: 100%;
}

/* ==================== 顶部标题 ==================== */
.header-card {
    margin-bottom: 20px;
    border-radius: 16px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    overflow: hidden;
}

.header-card :deep(.el-card__body) {
    padding: 28px 32px;
}

.page-title {
    display: flex;
    align-items: center;
    gap: 20px;
}

.title-icon {
    width: 64px;
    height: 64px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    backdrop-filter: blur(10px);
}

.title-content h2 {
    margin: 0 0 8px 0;
    color: white;
    font-size: 26px;
    font-weight: 600;
}

.title-content p {
    margin: 0;
    color: rgba(255, 255, 255, 0.9);
    font-size: 14px;
}

/* ==================== 卡片通用样式 ==================== */
.input-card,
.result-card {
    margin-bottom: 20px;
    border-radius: 16px;
    border: none;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
    font-size: 16px;
    color: #303133;
}

.card-header .el-icon {
    margin-right: 8px;
    color: #409EFF;
}

/* ==================== 上传区域 ==================== */
.upload-area :deep(.el-upload) {
    width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
    width: 100%;
    padding: 32px 20px;
    border-radius: 12px;
    border: 2px dashed #dcdfe6;
    background: #fafafa;
    transition: all 0.3s;
}

.upload-area :deep(.el-upload-dragger:hover) {
    border-color: #409EFF;
    background: #ecf5ff;
}

.upload-content {
    text-align: center;
}

.upload-icon {
    color: #909399;
    margin-bottom: 12px;
}

.upload-text p {
    margin: 0;
    color: #606266;
    font-size: 14px;
}

.upload-text em {
    color: #409EFF;
    font-style: normal;
    cursor: pointer;
}

.upload-tip {
    color: #909399 !important;
    font-size: 12px !important;
    margin-top: 8px !important;
}

/* ==================== 简历预览 ==================== */
.resume-preview {
    margin-top: 20px;
    padding: 16px;
    background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
    border-radius: 12px;
    border: 1px solid #e4e7ed;
}

.preview-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    font-weight: 600;
    font-size: 14px;
    color: #303133;
}

.preview-content {
    background: white;
    padding: 16px;
    border-radius: 8px;
    font-size: 13px;
    color: #606266;
    line-height: 1.8;
    max-height: 150px;
    overflow-y: auto;
    border: 1px solid #ebeef5;
}

/* ==================== 分析按钮 ==================== */
.analyze-btn {
    width: 100%;
    height: 52px;
    font-size: 16px;
    font-weight: 600;
    border-radius: 12px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    transition: all 0.3s;
}

.analyze-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
}

.analyze-btn:disabled {
    background: #c0c4cc;
    box-shadow: none;
}

/* ==================== 结果卡片（修复版） ==================== */
.result-card {
    min-height: 750px;
    /* ❌ 删除固定高度
    height: calc(100vh - 200px); 
    */
    max-height: calc(100vh - 200px);
    /* ✅ 改用最大高度 */
    display: flex;
    flex-direction: column;
}

.result-card :deep(.el-card__body) {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    /* 保留，让滚动在内容区 */
}


/* 空状态 */
.empty-state {
    text-align: center;
    padding: 100px 20px;
}

.empty-title {
    font-size: 18px;
    font-weight: 600;
    color: #909399;
    margin: 20px 0 8px;
}

.empty-desc {
    font-size: 14px;
    color: #c0c4cc;
    margin: 0;
}

/* 加载状态 */
.loading-state {
    text-align: center;
    padding: 80px 40px;
}

.loading-animation {
    margin-bottom: 24px;
}

.loading-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 8px;
}

.loading-desc {
    font-size: 14px;
    color: #909399;
    margin: 0 0 24px;
}

.loading-progress {
    max-width: 300px;
    margin: 0 auto;
}

/* ==================== 分析结果容器 ==================== */
.analysis-result {
    display: flex;
    flex-direction: column;
    height: 100%;
    overflow: hidden;
}

/* 概览区域 */
.result-overview {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
    padding: 20px;
    background: linear-gradient(135deg, #f5f7fa 0%, #e8eaed 100%);
    border-radius: 12px;
}

.overview-item {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: white;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.overview-icon {
    width: 50px;
    height: 50px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.overview-item.score .overview-icon {
    background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
}

.overview-item.time .overview-icon {
    background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
}

.overview-item.position .overview-icon {
    background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
}

.overview-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.overview-info .label {
    font-size: 12px;
    color: #909399;
}

.overview-info .value {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
}

/* ==================== 详细内容区域 ==================== */
.result-detail {
    background: #fff;
    border-radius: 12px;
    border: 1px solid #ebeef5;
    overflow: hidden;
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
}

.detail-content {
    padding: 24px;
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    max-height: none !important;
    height: auto !important;
}

/* 内容包装器 */
.detail-content :deep(.result-wrapper) {
    display: flex;
    flex-direction: column;
    gap: 8px;
    width: 100%;
}

/* 确保所有子元素不受高度限制 */
.detail-content :deep(*) {
    max-height: none !important;
}

/* 滚动条美化 */
.detail-content::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

.detail-content::-webkit-scrollbar-track {
    background: #f5f7fa;
    border-radius: 4px;
}

.detail-content::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #c0c4cc 0%, #909399 100%);
    border-radius: 4px;
    transition: background 0.3s;
}

.detail-content::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #909399 0%, #606266 100%);
}

/* Firefox */
.detail-content {
    scrollbar-width: thin;
    scrollbar-color: #c0c4cc #f5f7fa;
}

/* 大标题样式 */
.detail-content :deep(.section-title) {
    display: block;
    font-size: 17px;
    font-weight: 700;
    color: #303133;
    padding: 14px 18px;
    margin: 20px 0 12px 0;
    background: linear-gradient(90deg, #f0f5ff 0%, #fff 100%);
    border-left: 4px solid #409EFF;
    border-radius: 0 8px 8px 0;
}

.detail-content :deep(.section-title:first-child) {
    margin-top: 0;
}

/* 数字列表项 - 垂直排列 */
.detail-content :deep(.list-item) {
    display: flex;
    flex-direction: row;
    align-items: flex-start;
    gap: 12px;
    padding: 14px 16px;
    margin: 8px 0;
    background: #fafbfc;
    border-radius: 8px;
    border-left: 3px solid #e4e7ed;
    line-height: 1.8;
    font-size: 14px;
    color: #303133;
    transition: all 0.2s;
}

.detail-content :deep(.list-item:hover) {
    background: #f0f5ff;
    border-left-color: #409EFF;
}

/* 数字序号 */
.detail-content :deep(.item-num) {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 26px;
    height: 26px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 13px;
    font-weight: 600;
    border-radius: 6px;
    flex-shrink: 0;
}

/* 列表内容文本 */
.detail-content :deep(.item-text) {
    flex: 1;
    word-break: break-word;
}

/* 圆点列表项 */
.detail-content :deep(.bullet-item) {
    display: block;
    padding: 10px 16px 10px 28px;
    margin: 6px 0;
    background: #f9fafb;
    border-radius: 6px;
    font-size: 14px;
    color: #606266;
    line-height: 1.8;
}

/* 普通段落文本 */
.detail-content :deep(div:not([class])) {
    display: block;
    padding: 8px 0;
    line-height: 1.8;
    font-size: 14px;
    color: #606266;
}

/* 关键词高亮 */
.detail-content :deep(.hl-good) {
    color: #67C23A;
    font-weight: 600;
}

.detail-content :deep(.hl-warn) {
    color: #E6A23C;
    font-weight: 600;
}

.detail-content :deep(.hl-key) {
    color: #F56C6C;
    font-weight: 600;
}

/* 技能标签 */
.detail-content :deep(.skill-tag) {
    display: inline-block;
    padding: 2px 10px;
    margin: 2px 4px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 12px;
    font-weight: 500;
    border-radius: 4px;
    vertical-align: middle;
}

/* 分数高亮 */
.detail-content :deep(.score-num) {
    color: #409EFF;
    font-weight: 700;
    font-size: 16px;
}

/* 滚动条美化 */
.detail-content::-webkit-scrollbar {
    width: 6px;
}

.detail-content::-webkit-scrollbar-track {
    background: #f5f5f5;
    border-radius: 3px;
}

.detail-content::-webkit-scrollbar-thumb {
    background: #c0c4cc;
    border-radius: 3px;
}

.detail-content::-webkit-scrollbar-thumb:hover {
    background: #909399;
}

/* 格式化样式 */
.detail-content :deep(.section-block) {
    margin: 24px 0 16px;
}

.detail-content :deep(.section-title) {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    padding: 12px 16px;
    background: linear-gradient(90deg, #f0f5ff 0%, transparent 100%);
    border-left: 4px solid #409EFF;
    border-radius: 0 8px 8px 0;
    margin: 0;
}

.detail-content :deep(.title-icon) {
    font-size: 16px;
}

.detail-content :deep(.list-item) {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    margin: 12px 0;
    padding: 12px 16px;
    background: #fafafa;
    border-radius: 8px;
    border-left: 3px solid #e4e7ed;
    transition: all 0.3s;
}

.detail-content :deep(.list-item:hover) {
    background: #f0f5ff;
    border-left-color: #409EFF;
}

.detail-content :deep(.item-number) {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 24px;
    height: 24px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 12px;
    font-weight: 600;
    border-radius: 6px;
}

.detail-content :deep(.bullet-item) {
    margin: 8px 0 8px 20px;
    color: #606266;
}

.detail-content :deep(.highlight-good) {
    color: #67C23A;
    font-weight: 600;
}

.detail-content :deep(.highlight-warn) {
    color: #E6A23C;
    font-weight: 600;
}

.detail-content :deep(.highlight-key) {
    color: #F56C6C;
    font-weight: 600;
}

.detail-content :deep(.skill-tag) {
    display: inline-block;
    padding: 2px 8px;
    margin: 2px 4px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 12px;
    font-weight: 500;
    border-radius: 4px;
}

.detail-content :deep(.score-text) {
    color: #409EFF;
    font-weight: 700;
    font-size: 16px;
}

/* 滚动条美化 */
.detail-content::-webkit-scrollbar {
    width: 6px;
}

.detail-content::-webkit-scrollbar-track {
    background: #f0f0f0;
    border-radius: 3px;
}

.detail-content::-webkit-scrollbar-thumb {
    background: #c0c4cc;
    border-radius: 3px;
}

.detail-content::-webkit-scrollbar-thumb:hover {
    background: #909399;
}

/* 动画 */
.fade-enter-active,
.fade-leave-active {
    transition: all 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
    transform: translateY(-10px);
}

/* 行内代码样式 */
.detail-content :deep(.inline-code) {
    padding: 2px 6px;
    margin: 0 2px;
    background: #f5f5f5;
    border: 1px solid #e4e7ed;
    border-radius: 4px;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 13px;
    color: #e6a23c;
}

/* 加粗文本 */
.detail-content :deep(strong) {
    color: #303133;
    font-weight: 700;
}

/* 斜体文本 */
.detail-content :deep(em) {
    color: #606266;
    font-style: italic;
}
</style>