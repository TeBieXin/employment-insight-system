import request from './request'

/**
 * AI 对话
 */
export function chatWithAI(message) {
  return request({
    url: '/ai/chat',
    method: 'post',
    data: { message }
  })
}

/**
 * 行业趋势分析
 */
export function analyzeIndustryTrend(industry) {
  return request({
    url: '/ai/industry-trend',
    method: 'post',
    data: { industry }
  })
}

/**
 * 测试 AI 服务
 */
export function testAI() {
  return request({
    url: '/ai/test',
    method: 'get'
  })
}

// ✅ ========== 新增简历匹配接口 ==========

/**
 * 上传简历文件
 */
export function uploadResume(formData) {
  return request({
    url: '/ai/upload-resume',
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    data: formData
  })
}

/**
 * 简历-JD 匹配分析
 */
export function analyzeResumeMatch(data) {
  return request({
    url: '/ai/resume-match',
    method: 'post',
    data
  })
}

// ==================== AI 模拟面试 ====================

/**
 * 开始面试
 */
export function startInterview(data) {
  return request({
    url: '/ai/interview/start',
    method: 'post',
    data
  })
}

/**
 * 继续面试（提交回答）
 */
export function continueInterview(data) {
  return request({
    url: '/ai/interview/continue',
    method: 'post',
    data
  })
}