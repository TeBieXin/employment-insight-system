package com.employment.vo;

import lombok.Data;
import java.util.List;

@Data
public class ResumeMatchVO {

    private Integer matchScore;           // 匹配度评分 0-100
    private String matchLevel;            // 匹配等级（优秀/良好/一般/较差）
    private List<String> matchedSkills;   // 匹配的技能
    private List<String> missingSkills;   // 缺失的技能
    private List<String> advantages;      // 优势分析
    private List<String> suggestions;     // 优化建议
    private String detailAnalysis;        // 详细分析报告
    private Long timestamp;               // 分析时间
}