package com.employment.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import com.employment.dto.InterviewRequest;
import com.employment.dto.InterviewResponse;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

@Slf4j
@Service
public class AIService {

    @Value("${dashscope.api-key}")
    private String apiKey;

    @Value("${dashscope.model:qwen-plus}")
    private String model;

    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;

    public AIService() {
        this.restTemplate = new RestTemplate();
        this.objectMapper = new ObjectMapper();
    }

    /**
     * 调用通义千问 API
     */
    public String chat(String userMessage) {
        try {
            // 构建系统提示词
            String systemPrompt = buildSystemPrompt();

            // 构建请求体
            ObjectNode requestBody = objectMapper.createObjectNode();
            requestBody.put("model", model);

            // 构建消息列表
            ArrayNode messages = objectMapper.createArrayNode();

            // 系统消息
            ObjectNode systemMsg = objectMapper.createObjectNode();
            systemMsg.put("role", "system");
            systemMsg.put("content", systemPrompt);
            messages.add(systemMsg);

            // 用户消息
            ObjectNode userMsg = objectMapper.createObjectNode();
            userMsg.put("role", "user");
            userMsg.put("content", userMessage);
            messages.add(userMsg);

            // 输入参数
            ObjectNode input = objectMapper.createObjectNode();
            input.set("messages", messages);
            requestBody.set("input", input);

            // 其他参数
            ObjectNode parameters = objectMapper.createObjectNode();
            parameters.put("result_format", "message");
            requestBody.set("parameters", parameters);

            // 设置请求头
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            headers.set("Authorization", "Bearer " + apiKey);

            // 创建请求实体
            String requestBodyStr = objectMapper.writeValueAsString(requestBody);
            HttpEntity<String> entity = new HttpEntity<>(requestBodyStr, headers);

            log.info("发送请求到通义千问 API");

            // 发送请求
            String url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation";
            ResponseEntity<String> response = restTemplate.exchange(url, HttpMethod.POST, entity, String.class);

            if (!response.getStatusCode().is2xxSuccessful()) {
                log.error("AI API 调用失败: {}", response.getStatusCode());
                return "抱歉，AI 服务暂时不可用，请稍后重试。";
            }

            String responseBody = response.getBody();
            log.info("AI API 响应: {}", responseBody);

            // 解析响应
            JsonNode jsonResponse = objectMapper.readTree(responseBody);

            // 检查是否有错误
            if (jsonResponse.has("code") && jsonResponse.get("code").asText() != null
                    && !jsonResponse.get("code").asText().isEmpty()) {
                String errorMsg = jsonResponse.get("message").asText();
                log.error("AI API 返回错误: {}", errorMsg);
                return "抱歉，处理您的请求时出现问题：" + errorMsg;
            }

            // 提取回复内容
            JsonNode output = jsonResponse.get("output");
            if (output != null) {
                JsonNode choices = output.get("choices");
                if (choices != null && choices.isArray() && choices.size() > 0) {
                    JsonNode firstChoice = choices.get(0);
                    JsonNode message = firstChoice.get("message");
                    if (message != null && message.has("content")) {
                        return message.get("content").asText();
                    }
                }
            }

            return "抱歉，未能获取到有效回复。";

        } catch (Exception e) {
            log.error("调用 AI API 失败", e);
            return "抱歉，处理您的请求时出现错误：" + e.getMessage();
        }
    }

    /**
     * 构建系统提示词
     */
    private String buildSystemPrompt() {
        return "你是一个专业的就业指导助手，专门帮助用户分析就业市场、规划职业发展。\n" +
                "你的知识库包含了大量的职位信息、薪资数据、技能要求等。\n" +
                "你的任务是：\n" +
                "1. 回答用户关于就业、职位、薪资、技能等方面的问题\n" +
                "2. 提供专业的职业发展建议\n" +
                "3. 分析就业市场趋势\n" +
                "4. 推荐合适的学习路径\n\n" +
                "回答要求：\n" +
                "- 专业、准确、有条理\n" +
                "- 语言简洁明了，避免冗长\n" +
                "- 结合实际数据和案例\n" +
                "- 态度友好、耐心";
    }

    /**
     * 行业趋势分析
     */
    public String analyzeIndustryTrend(String industry, String industryData) {
        try {
            // 构建专业的行业分析提示词
            String systemPrompt = buildIndustryAnalysisPrompt();

            // 用户消息
            String userMessage = String.format(
                    "请分析【%s】行业的就业趋势。\n\n" +
                            "当前数据库中相关数据：\n%s\n\n" +
                            "请按以下结构输出分析报告：\n" +
                            "1. 行业概况（2-3句话）\n" +
                            "2. 热招岗位TOP5（岗位名称、招聘数量、平均薪资）\n" +
                            "3. 核心技能需求TOP8（技能名称、需求热度、趋势）\n" +
                            "4. 薪酬分析（平均薪资、薪资范围、增长预测）\n" +
                            "5. 就业建议（3-5条具体建议）",
                    industry,
                    industryData
            );

            // 调用 AI
            return chat(userMessage, systemPrompt);

        } catch (Exception e) {
            log.error("行业趋势分析失败", e);
            return "抱歉，分析过程中出现错误：" + e.getMessage();
        }
    }

    /**
     * 构建行业分析提示词
     */
    private String buildIndustryAnalysisPrompt() {
        return "你是一个专业的行业分析师和就业市场专家，精通各行业发展趋势和人才需求分析。\n" +
                "你的任务是：\n" +
                "1. 基于提供的真实招聘数据，进行深度分析\n" +
                "2. 识别热门岗位、核心技能和薪酬水平\n" +
                "3. 预测行业发展趋势\n" +
                "4. 给出实用的职业发展建议\n\n" +
                "分析要求：\n" +
                "- 数据驱动，结论有理有据\n" +
                "- 结构清晰，重点突出\n" +
                "- 语言专业但通俗易懂\n" +
                "- 建议具体可执行\n" +
                "- 使用表格和列表增强可读性";
    }

    /**
     * 重载 chat 方法，支持自定义系统提示词
     */
    private String chat(String userMessage, String systemPrompt) {
        try {
            // 构建请求体
            ObjectNode requestBody = objectMapper.createObjectNode();
            requestBody.put("model", model);

            // 构建消息列表
            ArrayNode messages = objectMapper.createArrayNode();

            // 系统消息
            ObjectNode systemMsg = objectMapper.createObjectNode();
            systemMsg.put("role", "system");
            systemMsg.put("content", systemPrompt);
            messages.add(systemMsg);

            // 用户消息
            ObjectNode userMsg = objectMapper.createObjectNode();
            userMsg.put("role", "user");
            userMsg.put("content", userMessage);
            messages.add(userMsg);

            // 输入参数
            ObjectNode input = objectMapper.createObjectNode();
            input.set("messages", messages);
            requestBody.set("input", input);

            // 其他参数
            ObjectNode parameters = objectMapper.createObjectNode();
            parameters.put("result_format", "message");
            requestBody.set("parameters", parameters);

            // 设置请求头
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            headers.set("Authorization", "Bearer " + apiKey);

            // 创建请求实体
            String requestBodyStr = objectMapper.writeValueAsString(requestBody);
            HttpEntity<String> entity = new HttpEntity<>(requestBodyStr, headers);

            log.info("发送行业分析请求到通义千问 API");

            // 发送请求
            String url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation";
            ResponseEntity<String> response = restTemplate.exchange(url, HttpMethod.POST, entity, String.class);

            if (!response.getStatusCode().is2xxSuccessful()) {
                log.error("AI API 调用失败: {}", response.getStatusCode());
                return "抱歉，AI 服务暂时不可用，请稍后重试。";
            }

            String responseBody = response.getBody();
            log.info("收到 AI 响应");

            // 解析响应
            JsonNode jsonResponse = objectMapper.readTree(responseBody);

            // 提取回复内容
            JsonNode output = jsonResponse.get("output");
            if (output != null) {
                JsonNode choices = output.get("choices");
                if (choices != null && choices.isArray() && choices.size() > 0) {
                    JsonNode firstChoice = choices.get(0);
                    JsonNode message = firstChoice.get("message");
                    if (message != null && message.has("content")) {
                        return message.get("content").asText();
                    }
                }
            }

            return "抱歉，未能获取到有效回复。";

        } catch (Exception e) {
            log.error("调用 AI API 失败", e);
            return "抱歉，处理您的请求时出现错误：" + e.getMessage();
        }
    }
    /**
     * 简历-JD 匹配分析
     */
    public String analyzeResumeMatch(String resumeContent, String jdContent, String position) {
        try {
            // 构建简历匹配分析提示词
            String systemPrompt = buildResumeMatchPrompt();

            // 用户消息
            String userMessage = String.format(
                    "请分析以下简历与职位描述的匹配情况：\n\n" +
                            "【目标职位】\n%s\n\n" +
                            "【职位描述（JD）】\n%s\n\n" +
                            "【候选人简历】\n%s\n\n" +
                            "请按以下结构输出分析报告：\n" +
                            "1. 匹配度评分（0-100分，给出具体分数）\n" +
                            "2. 匹配等级（优秀90+/良好70-89/一般50-69/较差50以下）\n" +
                            "3. 已匹配技能清单（列出简历中符合JD要求的技能）\n" +
                            "4. 缺失关键技能（列出JD要求但简历缺少的技能）\n" +
                            "5. 候选人优势（3-5条）\n" +
                            "6. 简历优化建议（5-8条具体建议）\n" +
                            "7. 技能提升路径（针对缺失技能给出学习建议）\n" +
                            "8. 面试准备建议（3-5条）",
                    position != null ? position : "未指定",
                    jdContent,
                    resumeContent
            );

            // 调用 AI
            return chat(userMessage, systemPrompt);

        } catch (Exception e) {
            log.error("简历匹配分析失败", e);
            return "抱歉，分析过程中出现错误：" + e.getMessage();
        }
    }

    /**
     * 构建简历匹配分析提示词
     */
    private String buildResumeMatchPrompt() {
        return "你是一个专业的HR和职业规划专家，精通简历分析和人才评估。\n" +
                "你的任务是：\n" +
                "1. 深度分析简历内容与职位要求的匹配程度\n" +
                "2. 识别候选人的优势和不足\n" +
                "3. 提供专业的简历优化建议\n" +
                "4. 给出技能提升路径规划\n\n" +
                "分析要求：\n" +
                "- 评分要客观准确，有理有据\n" +
                "- 技能识别要全面（包括硬技能和软技能）\n" +
                "- 建议要具体可执行，避免空泛\n" +
                "- 考虑行业标准和市场需求\n" +
                "- 给出的学习路径要循序渐进\n" +
                "- 使用专业术语但保持易懂\n" +
                "- 结构清晰，重点突出";
    }
    // ==================== 面试相关方法 ====================

    /**
     * 开始面试 - 生成第一个问题
     */
    public InterviewResponse startInterview(InterviewRequest request) {
        log.info("🎯 开始模拟面试: {}", request.getPosition());

        String prompt = String.format(
                "你是一位资深的【%s】岗位面试官，现在要对候选人进行模拟面试。\n\n" +
                        "职位要求：\n%s\n\n" +
                        "请提出第一个面试问题。要求：\n" +
                        "1. 问题要有针对性，符合该岗位的技术栈\n" +
                        "2. 第一个问题可以是自我介绍或基础技术问题\n" +
                        "3. 问题要清晰具体\n\n" +
                        "请直接输出问题，不要有其他内容。",
                request.getPosition(),
                request.getJdContent() != null ? request.getJdContent() : "标准岗位要求"
        );

        String question = chat(prompt);

        InterviewResponse response = new InterviewResponse();
        response.setQuestion(question);
        response.setCurrentRound(1);
        response.setTotalRounds(5);
        response.setIsFinished(false);

        return response;
    }

    /**
     * 继续面试 - 评估回答并生成下一个问题
     */
    public InterviewResponse continueInterview(InterviewRequest request) {
        log.info("📝 继续面试，当前轮次: {}", request.getCurrentRound());

        Integer currentRound = request.getCurrentRound();
        Integer totalRounds = 5;

        InterviewResponse response = new InterviewResponse();
        response.setCurrentRound(currentRound);
        response.setTotalRounds(totalRounds);

        // 1. 评估当前回答
        String feedbackPrompt = String.format(
                "作为【%s】岗位的面试官，请评估候选人的回答：\n\n" +
                        "候选人回答：%s\n\n" +
                        "请给出简短评价（2-3句话），指出回答的优点和可以改进的地方。",
                request.getPosition(),
                request.getUserAnswer()
        );

        String feedback = chat(feedbackPrompt);
        response.setFeedback(feedback);

        // 2. 判断是否结束
        if (currentRound >= totalRounds) {
            // 面试结束，生成报告
            response.setIsFinished(true);
            response.setReport(generateInterviewReport(request));
            log.info("✅ 面试结束，生成报告");
        } else {
            // 生成下一个问题
            response.setIsFinished(false);

            String nextQuestionPrompt = String.format(
                    "继续【%s】岗位的面试，现在是第 %d 轮（共 %d 轮）。\n\n" +
                            "之前的对话：\n%s\n\n" +
                            "请提出下一个面试问题，要求：\n" +
                            "1. 与之前的问题不重复\n" +
                            "2. 可以基于候选人的回答进行追问\n" +
                            "3. 第%d轮建议考察：%s\n\n" +
                            "请直接输出问题。",
                    request.getPosition(),
                    currentRound + 1,
                    totalRounds,
                    request.getConversationHistory(),
                    currentRound + 1,
                    getQuestionTypeByRound(currentRound + 1)
            );

            String nextQuestion = chat(nextQuestionPrompt);
            response.setQuestion(nextQuestion);
        }

        return response;
    }

    /**
     * 生成面试评估报告
     */
    private InterviewResponse.InterviewReport generateInterviewReport(InterviewRequest request) {
        log.info("📊 生成面试评估报告");

        String reportPrompt = String.format(
                "作为【%s】岗位的面试官，请对整场面试进行综合评估。\n\n" +
                        "完整对话记录：\n%s\n\n" +
                        "请生成评估报告，严格按照以下JSON格式输出（不要输出其他内容）：\n" +
                        "{\n" +
                        "  \"overallScore\": 85,\n" +
                        "  \"overallEvaluation\": \"对候选人的综合评价，100字左右\",\n" +
                        "  \"strengths\": [\"优势1\", \"优势2\", \"优势3\"],\n" +
                        "  \"weaknesses\": [\"不足1\", \"不足2\", \"不足3\"],\n" +
                        "  \"suggestions\": [\"建议1\", \"建议2\", \"建议3\"]\n" +
                        "}",
                request.getPosition(),
                request.getConversationHistory()
        );

        String reportJson = chat(reportPrompt);

        try {
            // 提取 JSON 部分（防止 AI 输出额外内容）
            String jsonStr = extractJson(reportJson);

            ObjectMapper mapper = new ObjectMapper();
            JsonNode root = mapper.readTree(jsonStr);

            InterviewResponse.InterviewReport report = new InterviewResponse.InterviewReport();
            report.setOverallScore(root.path("overallScore").asInt(75));
            report.setOverallEvaluation(root.path("overallEvaluation").asText("表现良好"));
            report.setStrengths(parseJsonArray(root.path("strengths")));
            report.setWeaknesses(parseJsonArray(root.path("weaknesses")));
            report.setSuggestions(parseJsonArray(root.path("suggestions")));

            return report;

        } catch (Exception e) {
            log.error("解析面试报告失败", e);
            return getDefaultReport();
        }
    }

    /**
     * 根据轮次返回建议考察的方向
     */
    private String getQuestionTypeByRound(int round) {
        switch (round) {
            case 1: return "自我介绍或基础知识";
            case 2: return "核心技术能力";
            case 3: return "项目经验深挖";
            case 4: return "场景题或问题解决能力";
            case 5: return "职业规划或综合素质";
            default: return "综合能力";
        }
    }

    /**
     * 从文本中提取 JSON
     */
    private String extractJson(String text) {
        int start = text.indexOf("{");
        int end = text.lastIndexOf("}");
        if (start != -1 && end != -1 && end > start) {
            return text.substring(start, end + 1);
        }
        return text;
    }

    /**
     * 解析 JSON 数组
     */
    private List<String> parseJsonArray(JsonNode arrayNode) {
        List<String> result = new ArrayList<>();
        if (arrayNode != null && arrayNode.isArray()) {
            for (JsonNode node : arrayNode) {
                result.add(node.asText());
            }
        }
        return result;
    }

    /**
     * 默认报告（解析失败时使用）
     */
    private InterviewResponse.InterviewReport getDefaultReport() {
        InterviewResponse.InterviewReport report = new InterviewResponse.InterviewReport();
        report.setOverallScore(75);
        report.setOverallEvaluation("候选人完成了本次模拟面试，整体表现良好。");
        report.setStrengths(Arrays.asList("态度积极", "表达清晰", "有一定技术基础"));
        report.setWeaknesses(Arrays.asList("部分问题回答可以更深入", "需要更多项目实践"));
        report.setSuggestions(Arrays.asList("加强核心技术学习", "多做实际项目", "提升问题分析能力"));
        return report;
    }
}