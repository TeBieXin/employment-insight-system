<template>
    <div class="ai-interview-page">
        <!-- 顶部标题卡片 -->
        <el-card class="header-card" shadow="never">
            <div class="page-title">
                <div class="title-icon">
                    <el-icon :size="32" color="#fff">
                        <ChatDotRound />
                    </el-icon>
                </div>
                <div class="title-content">
                    <h2>🎭 AI 沉浸式模拟面试</h2>
                    <p>选择目标岗位，与 AI 面试官进行多轮对话，获取专业评估报告</p>
                </div>
            </div>
        </el-card>

        <el-row :gutter="20" class="content-row">
            <!-- 左侧：面试设置 -->
            <el-col :span="8">
                <el-card class="setup-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <Setting />
                                </el-icon> 面试设置</span>
                        </div>
                    </template>

                    <el-form :model="setupForm" label-position="top" :disabled="interviewStarted">
                        <el-form-item label="目标岗位">
                            <el-input v-model="setupForm.position" placeholder="例如：Java 高级开发工程师" clearable size="large">
                                <template #prefix>
                                    <el-icon>
                                        <Briefcase />
                                    </el-icon>
                                </template>
                            </el-input>
                        </el-form-item>

                        <el-form-item label="职位描述（可选）">
                            <el-input v-model="setupForm.jdContent" type="textarea" :rows="5"
                                placeholder="粘贴职位描述，AI 将根据 JD 定制面试题..." resize="none" />
                        </el-form-item>

                        <el-button v-if="!interviewStarted" type="primary" size="large" :loading="starting"
                            :disabled="!setupForm.position.trim()" @click="handleStartInterview" class="start-btn">
                            <el-icon v-if="!starting">
                                <VideoPlay />
                            </el-icon>
                            {{ starting ? '正在准备面试...' : '开始面试' }}
                        </el-button>

                        <el-button v-else type="danger" size="large" @click="handleEndInterview" class="end-btn">
                            <el-icon>
                                <CircleClose />
                            </el-icon>
                            结束面试
                        </el-button>
                    </el-form>

                    <!-- 面试进度 -->
                    <div v-if="interviewStarted" class="interview-progress">
                        <div class="progress-header">
                            <span>面试进度</span>
                            <span class="progress-text">{{ currentRound }} / {{ totalRounds }}</span>
                        </div>
                        <el-progress :percentage="Math.round((currentRound / totalRounds) * 100)" :stroke-width="12" />
                    </div>
                </el-card>

                <!-- 面试指南 -->
                <el-card class="guide-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <InfoFilled />
                                </el-icon> 面试指南</span>
                        </div>
                    </template>

                    <div class="guide-list">
                        <div class="guide-item">
                            <span class="guide-icon">💡</span>
                            <div>
                                <h4>认真思考</h4>
                                <p>仔细阅读问题，充分思考后再回答</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <span class="guide-icon">📝</span>
                            <div>
                                <h4>结构化表达</h4>
                                <p>使用 STAR 法则，清晰阐述观点</p>
                            </div>
                        </div>
                        <div class="guide-item">
                            <span class="guide-icon">🎯</span>
                            <div>
                                <h4>突出重点</h4>
                                <p>强调核心技能和项目经验</p>
                            </div>
                        </div>
                    </div>
                </el-card>
            </el-col>

            <!-- 右侧：对话区域 -->
            <el-col :span="16">
                <el-card class="chat-card" shadow="hover">
                    <template #header>
                        <div class="card-header">
                            <span><el-icon>
                                    <ChatLineRound />
                                </el-icon> 面试对话</span>
                            <el-tag v-if="interviewStarted && !isFinished" type="success" effect="dark">
                                进行中
                            </el-tag>
                            <el-tag v-if="isFinished" type="info" effect="dark">
                                已完成
                            </el-tag>
                        </div>
                    </template>

                    <!-- 空状态 -->
                    <div v-if="!interviewStarted && messages.length === 0" class="empty-state">
                        <el-icon :size="64" color="#c0c4cc">
                            <ChatDotRound />
                        </el-icon>
                        <p class="empty-title">准备开始面试</p>
                        <p class="empty-desc">请在左侧填写目标岗位，然后点击「开始面试」</p>
                    </div>

                    <!-- 对话列表 -->
                    <div v-else-if="!isFinished" class="chat-container" ref="chatContainerRef">
                        <div v-for="(msg, index) in messages" :key="index" :class="['message-item', msg.role]">
                            <!-- 面试官消息 -->
                            <template v-if="msg.role === 'interviewer'">
                                <div class="avatar interviewer-avatar">
                                    <el-icon :size="20">
                                        <Avatar />
                                    </el-icon>
                                </div>
                                <div class="message-content">
                                    <div class="message-name">AI 面试官</div>
                                    <div class="message-bubble interviewer-bubble">{{ msg.content }}</div>
                                </div>
                            </template>

                            <!-- 用户消息 -->
                            <template v-else-if="msg.role === 'user'">
                                <div class="message-content user-content">
                                    <div class="message-name">我</div>
                                    <div class="message-bubble user-bubble">{{ msg.content }}</div>
                                </div>
                                <div class="avatar user-avatar">
                                    <el-icon :size="20">
                                        <User />
                                    </el-icon>
                                </div>
                            </template>

                            <!-- 反馈消息 -->
                            <template v-else-if="msg.role === 'feedback'">
                                <div class="feedback-card">
                                    <el-icon color="#67C23A">
                                        <CircleCheck />
                                    </el-icon>
                                    <div class="feedback-text">
                                        <strong>即时反馈：</strong>{{ msg.content }}
                                    </div>
                                </div>
                            </template>
                        </div>

                        <!-- 思考中动画 -->
                        <div v-if="thinking" class="message-item interviewer">
                            <div class="avatar interviewer-avatar">
                                <el-icon :size="20">
                                    <Avatar />
                                </el-icon>
                            </div>
                            <div class="message-content">
                                <div class="message-bubble interviewer-bubble thinking">
                                    <span class="dot"></span>
                                    <span class="dot"></span>
                                    <span class="dot"></span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 面试报告 -->
                    <div v-if="isFinished && interviewReport" class="report-container">
                        <div class="report-header">
                            <el-icon :size="48" color="#67C23A">
                                <SuccessFilled />
                            </el-icon>
                            <h2>面试已完成！</h2>
                        </div>

                        <div class="report-score">
                            <el-progress type="circle" :percentage="interviewReport.overallScore" :width="120"
                                :stroke-width="10">
                                <template #default="{ percentage }">
                                    <span class="score-value">{{ percentage }}</span>
                                    <span class="score-label">综合得分</span>
                                </template>
                            </el-progress>
                        </div>

                        <div class="report-section">
                            <h3>📊 综合评价</h3>
                            <p>{{ interviewReport.overallEvaluation }}</p>
                        </div>

                        <div class="report-section">
                            <h3>✅ 主要优势</h3>
                            <ul>
                                <li v-for="(item, i) in interviewReport.strengths" :key="i">{{ item }}</li>
                            </ul>
                        </div>

                        <div class="report-section">
                            <h3>⚠️ 待提升项</h3>
                            <ul>
                                <li v-for="(item, i) in interviewReport.weaknesses" :key="i">{{ item }}</li>
                            </ul>
                        </div>

                        <div class="report-section">
                            <h3>💡 改进建议</h3>
                            <ul>
                                <li v-for="(item, i) in interviewReport.suggestions" :key="i">{{ item }}</li>
                            </ul>
                        </div>

                        <div class="report-actions">
                            <el-button type="primary" @click="handleExportReport">
                                <el-icon>
                                    <Download />
                                </el-icon> 导出报告
                            </el-button>
                            <el-button @click="handleRestart">
                                <el-icon>
                                    <RefreshRight />
                                </el-icon> 重新面试
                            </el-button>
                        </div>
                    </div>

                    <!-- 输入区域 -->
                    <div v-if="interviewStarted && !isFinished" class="input-area">
                        <el-input v-model="userAnswer" type="textarea" :rows="3" placeholder="请输入你的回答..."
                            :disabled="submitting" @keydown.ctrl.enter="handleSubmitAnswer" />
                        <div class="input-footer">
                            <span class="input-tip">💡 Ctrl + Enter 快速提交</span>
                            <el-button type="primary" :loading="submitting" :disabled="!userAnswer.trim()"
                                @click="handleSubmitAnswer">
                                {{ submitting ? '提交中...' : '提交回答' }}
                            </el-button>
                        </div>
                    </div>
                </el-card>
            </el-col>
        </el-row>
    </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
    ChatDotRound,
    Setting,
    Briefcase,
    VideoPlay,
    CircleClose,
    InfoFilled,
    ChatLineRound,
    Avatar,
    User,
    CircleCheck,
    SuccessFilled,
    Download,
    RefreshRight
} from '@element-plus/icons-vue'
import { startInterview, continueInterview } from '@/api/ai'

// ==================== 响应式数据 ====================
const setupForm = ref({
    position: '',
    jdContent: ''
})

// 面试状态
const interviewStarted = ref(false)
const isFinished = ref(false)
const starting = ref(false)
const submitting = ref(false)
const thinking = ref(false)

// 面试数据
const currentRound = ref(0)
const totalRounds = ref(5)
const userAnswer = ref('')
const messages = ref([])
const conversationHistory = ref('')
const interviewReport = ref(null)

// DOM 引用
const chatContainerRef = ref(null)

// ==================== 开始面试 ====================
const handleStartInterview = async () => {
    if (!setupForm.value.position.trim()) {
        ElMessage.warning('请输入目标岗位')
        return
    }

    starting.value = true

    try {
        const res = await startInterview({
            position: setupForm.value.position,
            jdContent: setupForm.value.jdContent
        })

        if (res.code === 200) {
            interviewStarted.value = true
            currentRound.value = res.data.currentRound
            totalRounds.value = res.data.totalRounds

            // 添加第一个问题
            messages.value.push({
                role: 'interviewer',
                content: res.data.question
            })

            // 记录对话历史
            conversationHistory.value = `面试官：${res.data.question}\n`

            ElMessage.success('🎉 面试开始！请认真回答每一个问题')
            scrollToBottom()
        } else {
            ElMessage.error(res.message || '启动面试失败')
        }
    } catch (error) {
        console.error('启动面试失败', error)
        ElMessage.error('系统异常，请稍后重试')
    } finally {
        starting.value = false
    }
}

// ==================== 提交回答 ====================
const handleSubmitAnswer = async () => {
    if (!userAnswer.value.trim()) {
        ElMessage.warning('请输入回答内容')
        return
    }

    const answer = userAnswer.value.trim()
    submitting.value = true

    // 添加用户消息
    messages.value.push({
        role: 'user',
        content: answer
    })

    // 更新对话历史
    conversationHistory.value += `候选人：${answer}\n`

    // 清空输入框
    userAnswer.value = ''
    scrollToBottom()

    // 显示思考动画
    thinking.value = true

    try {
        const res = await continueInterview({
            position: setupForm.value.position,
            jdContent: setupForm.value.jdContent,
            userAnswer: answer,
            conversationHistory: conversationHistory.value,
            currentRound: currentRound.value
        })

        thinking.value = false

        if (res.code === 200) {
            // 添加反馈
            if (res.data.feedback) {
                messages.value.push({
                    role: 'feedback',
                    content: res.data.feedback
                })
                conversationHistory.value += `反馈：${res.data.feedback}\n`
            }

            // 判断是否结束
            if (res.data.isFinished) {
                isFinished.value = true
                interviewReport.value = res.data.report
                ElMessage.success('🎉 面试完成！查看你的评估报告')
            } else {
                // 更新轮次
                currentRound.value = res.data.currentRound + 1

                // 添加下一个问题
                messages.value.push({
                    role: 'interviewer',
                    content: res.data.question
                })
                conversationHistory.value += `面试官：${res.data.question}\n`
            }

            scrollToBottom()
        } else {
            ElMessage.error(res.message || '提交失败')
        }
    } catch (error) {
        thinking.value = false
        console.error('提交回答失败', error)
        ElMessage.error('系统异常，请稍后重试')
    } finally {
        submitting.value = false
    }
}

// ==================== 结束面试 ====================
const handleEndInterview = () => {
    ElMessageBox.confirm(
        '确定要提前结束面试吗？当前进度将不会保存。',
        '提示',
        {
            confirmButtonText: '确定结束',
            cancelButtonText: '继续面试',
            type: 'warning'
        }
    ).then(() => {
        resetInterview()
        ElMessage.info('已结束面试')
    }).catch(() => { })
}

// ==================== 重新面试 ====================
const handleRestart = () => {
    resetInterview()
    ElMessage.success('已重置，可以开始新的面试')
}

// ==================== 重置状态 ====================
const resetInterview = () => {
    interviewStarted.value = false
    isFinished.value = false
    currentRound.value = 0
    messages.value = []
    conversationHistory.value = ''
    interviewReport.value = null
    userAnswer.value = ''
}

// ==================== 滚动到底部 ====================
const scrollToBottom = () => {
    nextTick(() => {
        if (chatContainerRef.value) {
            chatContainerRef.value.scrollTop = chatContainerRef.value.scrollHeight
        }
    })
}

// ==================== 导出报告 ====================
const handleExportReport = () => {
    if (!interviewReport.value) return

    const content = `
╔══════════════════════════════════════════════════════════════╗
║                    AI 模拟面试评估报告                         ║
╚══════════════════════════════════════════════════════════════╝

📋 基本信息
────────────────────────────────────────
  目标岗位：${setupForm.value.position}
  面试时间：${new Date().toLocaleString()}
  面试轮次：${totalRounds.value} 轮

📊 综合得分：${interviewReport.value.overallScore} 分

📝 综合评价
────────────────────────────────────────
${interviewReport.value.overallEvaluation}

✅ 主要优势
────────────────────────────────────────
${interviewReport.value.strengths.map((item, i) => `${i + 1}. ${item}`).join('\n')}

⚠️ 待提升项
────────────────────────────────────────
${interviewReport.value.weaknesses.map((item, i) => `${i + 1}. ${item}`).join('\n')}

💡 改进建议
────────────────────────────────────────
${interviewReport.value.suggestions.map((item, i) => `${i + 1}. ${item}`).join('\n')}

────────────────────────────────────────
📌 本报告由「就业数据可视化平台 - AI 面试助手」生成
  `

    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `AI面试报告_${setupForm.value.position}_${Date.now()}.txt`
    link.click()
    URL.revokeObjectURL(url)

    ElMessage.success('📥 报告已导出')
}
</script>

<style scoped>
.ai-interview-page {
    padding: 0;
    min-height: 100vh;
}

/* ==================== 顶部标题 ==================== */
.header-card {
    margin-bottom: 20px;
    border-radius: 16px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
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

/* ==================== 卡片通用 ==================== */
.setup-card,
.guide-card,
.chat-card {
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

/* ==================== 按钮 ==================== */
.start-btn,
.end-btn {
    width: 100%;
    height: 48px;
    font-size: 16px;
    font-weight: 600;
    border-radius: 12px;
    margin-top: 8px;
}

.start-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
}

.end-btn {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    border: none;
}

.start-btn:hover:not(:disabled),
.end-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
}

/* ==================== 进度条 ==================== */
.interview-progress {
    margin-top: 24px;
    padding: 20px;
    background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
    border-radius: 12px;
}

.progress-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 12px;
    font-weight: 600;
    color: #303133;
}

.progress-text {
    color: #409EFF;
    font-size: 18px;
}

/* ==================== 面试指南 ==================== */
.guide-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.guide-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 12px;
    background: #f9fafb;
    border-radius: 8px;
    border-left: 3px solid #409EFF;
}

.guide-item:hover {
    background: #f0f5ff;
}

.guide-icon {
    font-size: 24px;
    flex-shrink: 0;
}

.guide-item h4 {
    margin: 0 0 4px 0;
    font-size: 14px;
    color: #303133;
}

.guide-item p {
    margin: 0;
    font-size: 13px;
    color: #606266;
    line-height: 1.5;
}

/* ==================== 对话卡片 ==================== */
.chat-card {
    height: calc(100vh - 200px);
    display: flex;
    flex-direction: column;
}

.chat-card :deep(.el-card__body) {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    padding: 0;
}

/* 空状态 */
.empty-state {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 80px 20px;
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

/* ==================== 对话容器 ==================== */
.chat-container {
    flex: 1;
    overflow-y: auto;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

/* 消息项 */
.message-item {
    display: flex;
    gap: 12px;
    animation: fadeInUp 0.3s;
}

.message-item.user {
    flex-direction: row-reverse;
}

/* 头像 */
.avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    color: white;
}

.interviewer-avatar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.user-avatar {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

/* 消息内容 */
.message-content {
    flex: 1;
    max-width: 70%;
}

.user-content {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
}

.message-name {
    font-size: 12px;
    color: #909399;
    margin-bottom: 6px;
}

.message-bubble {
    padding: 12px 16px;
    border-radius: 12px;
    line-height: 1.6;
    font-size: 14px;
    word-wrap: break-word;
}

.interviewer-bubble {
    background: linear-gradient(135deg, #f0f5ff 0%, #e8eef7 100%);
    border: 1px solid #d9e3f5;
    color: #303133;
    border-radius: 12px 12px 12px 4px;
}

.user-bubble {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 12px 12px 4px 12px;
}

/* 思考动画 */
.thinking {
    display: flex;
    gap: 6px;
    padding: 16px;
    justify-content: center;
}

.dot {
    width: 8px;
    height: 8px;
    background: #409EFF;
    border-radius: 50%;
    animation: bounce 1.4s infinite;
}

.dot:nth-child(2) {
    animation-delay: 0.2s;
}

.dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes bounce {

    0%,
    60%,
    100% {
        transform: translateY(0);
    }

    30% {
        transform: translateY(-8px);
    }
}

/* 反馈卡片 */
.feedback-card {
    display: flex;
    gap: 12px;
    padding: 14px 16px;
    background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
    border-radius: 10px;
    border: 1px solid #6ee7b7;
    align-items: flex-start;
}

.feedback-text {
    font-size: 14px;
    color: #064e3b;
    line-height: 1.6;
}

.feedback-text strong {
    color: #065f46;
}

/* ==================== 输入区域 ==================== */
.input-area {
    border-top: 1px solid #ebeef5;
    padding: 16px 20px;
}

.input-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 12px;
}

.input-tip {
    font-size: 13px;
    color: #909399;
}

/* ==================== 面试报告 ==================== */
.report-container {
    flex: 1;
    overflow-y: auto;
    padding: 40px 20px;
    text-align: center;
}

.report-header {
    margin-bottom: 32px;
}

.report-header h2 {
    margin: 16px 0 8px;
    font-size: 28px;
    color: #303133;
}

.report-score {
    margin: 40px 0;
}

.score-value {
    display: block;
    font-size: 36px;
    font-weight: 700;
    color: #67C23A;
}

.score-label {
    display: block;
    font-size: 13px;
    color: #909399;
    margin-top: 6px;
}

.report-section {
    text-align: left;
    max-width: 600px;
    margin: 24px auto;
    padding: 20px;
    background: #f9fafb;
    border-radius: 12px;
    border-left: 4px solid #409EFF;
}

.report-section h3 {
    margin: 0 0 12px 0;
    font-size: 16px;
    color: #303133;
}

.report-section p {
    margin: 0;
    line-height: 1.8;
    color: #606266;
    font-size: 14px;
}

.report-section ul {
    margin: 0;
    padding-left: 20px;
}

.report-section li {
    margin: 8px 0;
    line-height: 1.8;
    color: #606266;
    font-size: 14px;
}

.report-actions {
    display: flex;
    gap: 12px;
    justify-content: center;
    margin-top: 32px;
}

/* 滚动条美化 */
.chat-container::-webkit-scrollbar,
.report-container::-webkit-scrollbar {
    width: 6px;
}

.chat-container::-webkit-scrollbar-track,
.report-container::-webkit-scrollbar-track {
    background: #f5f5f5;
}

.chat-container::-webkit-scrollbar-thumb,
.report-container::-webkit-scrollbar-thumb {
    background: #c0c4cc;
    border-radius: 3px;
}

.chat-container::-webkit-scrollbar-thumb:hover,
.report-container::-webkit-scrollbar-thumb:hover {
    background: #909399;
}

/* 动画 */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}
</style>