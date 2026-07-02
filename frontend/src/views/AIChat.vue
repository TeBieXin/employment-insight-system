<template>
    <div class="ai-chat-container">
        <!-- 页面标题 -->
        <div class="page-header">
            <h2 class="page-title">AI 就业助手</h2>
            <p class="page-subtitle">智能职业规划 · 就业市场分析 · 求职指导建议</p>
        </div>

        <!-- 聊天区域 -->
        <el-card class="chat-card" shadow="hover">
            <!-- 消息列表 -->
            <div class="message-list" ref="messageListRef">
                <!-- 欢迎消息 -->
                <div class="message-item ai-message" v-if="messages.length === 0">
                    <div class="message-avatar">
                        <el-icon :size="24">
                            <ChatDotRound />
                        </el-icon>
                    </div>
                    <div class="message-content">
                        <div class="message-text">
                            <p>你好！我是你的 AI 就业助手 👋</p>
                            <p>我可以帮你：</p>
                            <ul>
                                <li>📊 分析就业市场趋势</li>
                                <li>💰 了解薪资水平</li>
                                <li>🎯 规划职业发展</li>
                                <li>💡 提供求职建议</li>
                            </ul>
                            <p>有什么想了解的吗？</p>
                        </div>
                    </div>
                </div>

                <!-- 聊天消息 -->
                <div v-for="(msg, index) in messages" :key="index" class="message-item"
                    :class="msg.role === 'user' ? 'user-message' : 'ai-message'">
                    <div class="message-avatar">
                        <el-icon :size="24" v-if="msg.role === 'ai'">
                            <ChatDotRound />
                        </el-icon>
                        <el-icon :size="24" v-else>
                            <User />
                        </el-icon>
                    </div>
                    <div class="message-content">
                        <div class="message-text" v-html="formatMessage(msg.content)"></div>
                        <div class="message-time">{{ msg.time }}</div>
                    </div>
                </div>

                <!-- 加载中 -->
                <div class="message-item ai-message" v-if="loading">
                    <div class="message-avatar">
                        <el-icon :size="24">
                            <ChatDotRound />
                        </el-icon>
                    </div>
                    <div class="message-content">
                        <div class="typing-indicator">
                            <span></span>
                            <span></span>
                            <span></span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 输入区域 -->
            <div class="input-area">
                <el-input v-model="inputMessage" type="textarea" :rows="3" placeholder="输入您的问题，例如：Java开发需要掌握哪些技能？"
                    :disabled="loading" @keydown.enter.ctrl="handleSend" />
                <div class="input-actions">
                    <div class="quick-questions">
                        <el-tag v-for="q in quickQuestions" :key="q" size="small" @click="selectQuickQuestion(q)"
                            style="cursor: pointer; margin-right: 8px;">
                            {{ q }}
                        </el-tag>
                    </div>
                    <el-button type="primary" :icon="Position" @click="handleSend" :loading="loading"
                        :disabled="!inputMessage.trim()">
                        {{ loading ? '思考中...' : '发送 (Ctrl+Enter)' }}
                    </el-button>
                </div>
            </div>
        </el-card>
    </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, User, Position } from '@element-plus/icons-vue'
import { chatWithAI } from '@/api/ai'

const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const messageListRef = ref(null)

// 快捷问题
const quickQuestions = ref([
    'Java开发需要哪些技能？',
    '如何提升职场竞争力？',
    '转行建议',
    '薪资分析'
])

// 发送消息
const handleSend = async () => {
    if (!inputMessage.value.trim() || loading.value) return

    const userMessage = inputMessage.value.trim()

    // 添加用户消息
    messages.value.push({
        role: 'user',
        content: userMessage,
        time: formatTime(new Date())
    })

    inputMessage.value = ''
    scrollToBottom()

    // 调用 AI
    loading.value = true

    try {
        const res = await chatWithAI(userMessage)

        // 添加 AI 回复
        messages.value.push({
            role: 'ai',
            content: res.data.reply,
            time: formatTime(new Date(res.data.timestamp))
        })

        scrollToBottom()
    } catch (error) {
        ElMessage.error('AI 服务异常，请稍后重试')
        console.error('AI 对话失败:', error)
    } finally {
        loading.value = false
    }
}

// 选择快捷问题
const selectQuickQuestion = (question) => {
    inputMessage.value = question
}

// 格式化消息（支持 Markdown 样式）
const formatMessage = (content) => {
    if (!content) return ''

    return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')  // 粗体
        .replace(/\n/g, '<br>')  // 换行
        .replace(/✅/g, '<span style="color: #67c23a;">✅</span>')
        .replace(/🔹/g, '<span style="color: #409eff;">🔹</span>')
}

// 格式化时间
const formatTime = (date) => {
    const hours = date.getHours().toString().padStart(2, '0')
    const minutes = date.getMinutes().toString().padStart(2, '0')
    return `${hours}:${minutes}`
}

// 滚动到底部
const scrollToBottom = () => {
    nextTick(() => {
        if (messageListRef.value) {
            messageListRef.value.scrollTop = messageListRef.value.scrollHeight
        }
    })
}
</script>

<style scoped>
.ai-chat-container {
    max-width: 1000px;
    margin: 0 auto;
    height: calc(100vh - 120px);
    display: flex;
    flex-direction: column;
}

/* 页面标题 */
.page-header {
    margin-bottom: 20px;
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

/* 聊天卡片 */
.chat-card {
    flex: 1;
    display: flex;
    flex-direction: column;
    border-radius: 12px;
    overflow: hidden;
}

.chat-card :deep(.el-card__body) {
    padding: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
}

/* 消息列表 */
.message-list {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    background: #f5f7fa;
}

.message-item {
    display: flex;
    gap: 12px;
    margin-bottom: 24px;
    animation: fadeIn 0.3s;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* AI 消息 */
.ai-message {
    justify-content: flex-start;
}

.ai-message .message-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    flex-shrink: 0;
}

.ai-message .message-content {
    max-width: 70%;
}

.ai-message .message-text {
    background: white;
    padding: 16px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    line-height: 1.8;
    color: #303133;
}

/* 用户消息 */
.user-message {
    justify-content: flex-end;
}

.user-message .message-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #409eff;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    flex-shrink: 0;
    order: 2;
}

.user-message .message-content {
    max-width: 70%;
    order: 1;
    text-align: right;
}

.user-message .message-text {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 16px;
    border-radius: 12px;
    display: inline-block;
    text-align: left;
    line-height: 1.6;
}

/* 消息时间 */
.message-time {
    font-size: 12px;
    color: #909399;
    margin-top: 8px;
}

/* 打字指示器 */
.typing-indicator {
    display: flex;
    gap: 4px;
    padding: 16px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.typing-indicator span {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #909399;
    animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
    animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes typing {

    0%,
    60%,
    100% {
        transform: translateY(0);
        opacity: 0.5;
    }

    30% {
        transform: translateY(-10px);
        opacity: 1;
    }
}

/* 输入区域 */
.input-area {
    padding: 20px;
    background: white;
    border-top: 1px solid #e4e7ed;
}

.input-area :deep(.el-textarea__inner) {
    border-radius: 8px;
    font-size: 14px;
}

.input-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 12px;
}

.quick-questions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

/* 消息内容样式 */
.message-text :deep(ul) {
    margin: 12px 0;
    padding-left: 20px;
}

.message-text :deep(li) {
    margin: 8px 0;
}

.message-text :deep(p) {
    margin: 8px 0;
}

.message-text :deep(strong) {
    color: #409eff;
    font-weight: 600;
}

/* 滚动条样式 */
.message-list::-webkit-scrollbar {
    width: 6px;
}

.message-list::-webkit-scrollbar-track {
    background: transparent;
}

.message-list::-webkit-scrollbar-thumb {
    background: rgba(0, 0, 0, 0.2);
    border-radius: 3px;
}

.message-list::-webkit-scrollbar-thumb:hover {
    background: rgba(0, 0, 0, 0.3);
}
</style>