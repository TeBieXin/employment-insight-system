package com.employment.vo;

import lombok.Data;
import java.util.List;
import java.util.Map;

@Data
public class IndustryTrendVO {

    private String industry;              // 行业名称
    private String summary;               // 趋势摘要
    private List<HotJob> hotJobs;        // 热招岗位
    private List<SkillTrend> skillTrends; // 技能趋势
    private SalaryPrediction salary;      // 薪酬预测
    private String suggestion;            // 建议

    @Data
    public static class HotJob {
        private String jobName;      // 岗位名称
        private Integer count;       // 招聘数量
        private String avgSalary;    // 平均薪资
    }

    @Data
    public static class SkillTrend {
        private String skillName;    // 技能名称
        private Integer demand;      // 需求度
        private String trend;        // 趋势（上升/平稳/下降）
    }

    @Data
    public static class SalaryPrediction {
        private String avgSalary;    // 平均薪资
        private String salaryRange;  // 薪资范围
        private String growth;       // 增长率
    }
}