import request from './request'

// 获取职位列表
export function getJobList(params) {
  return request({
    url: '/jobs/list',
    method: 'get',
    params
  })
}

// 获取职位总数
export function getJobCount() {
  return request({
    url: '/jobs/count',
    method: 'get'
  })
}

// 获取职位详情
export function getJobDetail(id) {
  return request({
    url: `/jobs/${id}`,
    method: 'get'
  })
}

// 城市统计
export function getCityStats() {
  return request({
    url: '/jobs/stats/city',
    method: 'get'
  })
}

// 薪资统计
export function getSalaryStats() {
  return request({
    url: '/jobs/stats/salary',
    method: 'get'
  })
}

// 城市薪资统计
export function getCitySalaryStats() {
  return request({
    url: '/jobs/stats/city-salary',
    method: 'get'
  })
}

// 技能统计
export function getSkillStats() {
  return request({
    url: '/jobs/stats/skills',
    method: 'get'
  })
}

// 学历薪资关系（新增）
export function getEducationSalaryStats() {
  return request({
    url: '/jobs/stats/education-salary',
    method: 'get'
  })
}

// 经验薪资关系（新增）
export function getExperienceSalaryStats() {
  return request({
    url: '/jobs/stats/experience-salary',
    method: 'get'
  })
}

// 公司类型薪资关系（新增）
export function getCompanySalaryStats() {
  return request({
    url: '/jobs/stats/company-salary',
    method: 'get'
  })
}

// 技能薪资关系（新增）
export function getSkillSalaryStats() {
  return request({
    url: '/jobs/stats/skill-salary',
    method: 'get'
  })
}

// 区域详细统计（新增）
export function getRegionDetailStats() {
  return request({
    url: '/jobs/stats/region-detail',
    method: 'get'
  })
}

// 省份统计（新增）
export function getProvinceStats() {
  return request({
    url: '/jobs/stats/province',
    method: 'get'
  })
}