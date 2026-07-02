package com.employment.dto;

import lombok.Data;
import jakarta.validation.constraints.NotBlank;

@Data
public class IndustryTrendRequest {

    @NotBlank(message = "行业或专业不能为空")
    private String industry;  // 行业或专业名称
}