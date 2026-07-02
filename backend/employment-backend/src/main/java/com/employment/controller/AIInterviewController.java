package com.employment.controller;

import com.employment.common.Result;
import com.employment.dto.InterviewRequest;
import com.employment.dto.InterviewResponse;
import com.employment.service.AIService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

/**
 * AI 模拟面试 Controller
 */
@RestController
@RequestMapping("/api/ai/interview")
@Slf4j
public class AIInterviewController {

    @Autowired
    private AIService aiService;

    /**
     * 开始面试
     * POST /api/ai/interview/start
     */
    @PostMapping("/start")
    public Result<InterviewResponse> startInterview(@RequestBody InterviewRequest request) {
        log.info("🎬 收到开始面试请求: {}", request.getPosition());

        try {
            // 参数校验
            if (request.getPosition() == null || request.getPosition().trim().isEmpty()) {
                return Result.error("请输入目标岗位");
            }

            InterviewResponse response = aiService.startInterview(request);
            return Result.success(response);

        } catch (Exception e) {
            log.error("开始面试失败", e);
            return Result.error("面试启动失败：" + e.getMessage());
        }
    }

    /**
     * 继续面试（提交回答，获取下一个问题或报告）
     * POST /api/ai/interview/continue
     */
    @PostMapping("/continue")
    public Result<InterviewResponse> continueInterview(@RequestBody InterviewRequest request) {
        log.info("➡️ 收到继续面试请求，轮次: {}", request.getCurrentRound());

        try {
            // 参数校验
            if (request.getUserAnswer() == null || request.getUserAnswer().trim().isEmpty()) {
                return Result.error("请输入回答内容");
            }

            if (request.getCurrentRound() == null || request.getCurrentRound() < 1) {
                return Result.error("轮次参数错误");
            }

            InterviewResponse response = aiService.continueInterview(request);
            return Result.success(response);

        } catch (Exception e) {
            log.error("继续面试失败", e);
            return Result.error("面试进行失败：" + e.getMessage());
        }
    }
}