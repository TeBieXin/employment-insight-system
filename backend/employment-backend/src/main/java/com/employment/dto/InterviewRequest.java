package com.employment.dto;

import lombok.Data;

@Data
public class InterviewRequest {
    /**
     * 目标岗位
     */
    private String position;

    /**
     * 职位描述（可选）
     */
    private String jdContent;

    /**
     * 用户回答
     */
    private String userAnswer;

    /**
     * 对话历史
     */
    private String conversationHistory;

    /**
     * 当前轮次
     */
    private Integer currentRound;
}