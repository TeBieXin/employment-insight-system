package com.employment.dto;

import lombok.Data;
import jakarta.validation.constraints.NotBlank;

@Data
public class ResumeMatchRequest {

    @NotBlank(message = "简历内容不能为空")
    private String resumeContent;  // 简历内容（文本）

    @NotBlank(message = "职位描述不能为空")
    private String jdContent;      // JD 职位描述

    private String position;       // 职位名称（可选）
}