package com.employment.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.employment.entity.JobData;

public interface JobDataService extends IService<JobData> {

    /**
     * 获取行业相关数据统计
     */
    String getIndustryStatistics(String industry);
}