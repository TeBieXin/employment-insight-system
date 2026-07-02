package com.employment.dto;

import lombok.Data;
import java.util.List;

@Data
public class InterviewResponse {
    /**
     * AI 提出的问题
     */
    private String question;

    /**
     * 对回答的即时反馈
     */
    private String feedback;

    /**
     * 当前轮次
     */
    private Integer currentRound;

    /**
     * 总轮次
     */
    private Integer totalRounds;

    /**
     * 面试是否结束
     */
    private Boolean isFinished;

    /**
     * 面试评估报告（结束时返回）
     */
    private InterviewReport report;

    @Data
    public static class InterviewReport {
        private Integer overallScore;
        private String overallEvaluation;
        private List<String> strengths;
        private List<String> weaknesses;
        private List<String> suggestions;
    }
}