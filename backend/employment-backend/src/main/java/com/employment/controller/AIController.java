package com.employment.controller;

import com.employment.common.Result;
import com.employment.dto.ChatRequest;
import com.employment.dto.IndustryTrendRequest;
import com.employment.service.AIService;
import com.employment.service.JobDataService;
import com.employment.vo.ChatResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;
import com.employment.utils.FileParseUtil;
import org.springframework.web.multipart.MultipartFile;
import com.employment.dto.ResumeMatchRequest;

@Slf4j
@RestController
@RequestMapping("/api/ai")
@RequiredArgsConstructor
public class AIController {

    private final AIService aiService;
    private final JobDataService jobDataService;  // ← 新增

    /**
     * AI 对话接口
     */
    @PostMapping("/chat")
    public Result<ChatResponse> chat(@Validated @RequestBody ChatRequest request) {
        log.info("收到用户消息: {}", request.getMessage());

        try {
            String reply = aiService.chat(request.getMessage());
            ChatResponse response = new ChatResponse(reply);
            return Result.success(response);
        } catch (Exception e) {
            log.error("AI 对话失败", e);
            return Result.error("AI 服务异常，请稍后重试");
        }
    }

    /**
     * 行业趋势分析接口 ← 新增
     */
    @PostMapping("/industry-trend")
    public Result<ChatResponse> analyzeIndustryTrend(@Validated @RequestBody IndustryTrendRequest request) {
        log.info("收到行业分析请求: {}", request.getIndustry());

        try {
            // 1. 从数据库获取行业数据
            String industryData = jobDataService.getIndustryStatistics(request.getIndustry());

            // 2. 调用 AI 分析
            String analysis = aiService.analyzeIndustryTrend(request.getIndustry(), industryData);

            ChatResponse response = new ChatResponse(analysis);
            return Result.success(response);
        } catch (Exception e) {
            log.error("行业趋势分析失败", e);
            return Result.error("分析服务异常，请稍后重试");
        }
    }

    /**
     * 测试接口
     */
    @GetMapping("/test")
    public Result<String> test() {
        return Result.success("AI 服务正常运行");
    }

    /**
     * 文件上传 - 简历解析
     */
    @PostMapping("/upload-resume")
    public Result<String> uploadResume(@RequestParam("file") MultipartFile file) {
        log.info("收到简历上传: {}", file.getOriginalFilename());

        try {
            // 验证文件类型
            if (!FileParseUtil.validateFileType(file)) {
                return Result.error("不支持的文件格式，仅支持 PDF、Word、TXT");
            }

            // 验证文件大小 (5MB)
            if (!FileParseUtil.validateFileSize(file, 5 * 1024 * 1024)) {
                return Result.error("文件大小超过限制（最大5MB）");
            }

            // 解析文件内容
            String content = FileParseUtil.parseFile(file);

            if (content == null || content.trim().isEmpty()) {
                return Result.error("文件内容为空，请检查文件");
            }

            return Result.success(content);
        } catch (Exception e) {
            log.error("简历解析失败", e);
            return Result.error("文件解析失败: " + e.getMessage());
        }
    }

    /**
     * 简历-JD 匹配分析
     */
    @PostMapping("/resume-match")
    public Result<ChatResponse> analyzeResumeMatch(@Validated @RequestBody ResumeMatchRequest request) {
        log.info("收到简历匹配分析请求: {}", request.getPosition());

        try {
            // 调用 AI 分析
            String analysis = aiService.analyzeResumeMatch(
                    request.getResumeContent(),
                    request.getJdContent(),
                    request.getPosition()
            );

            ChatResponse response = new ChatResponse(analysis);
            return Result.success(response);
        } catch (Exception e) {
            log.error("简历匹配分析失败", e);
            return Result.error("分析服务异常，请稍后重试");
        }
    }
}