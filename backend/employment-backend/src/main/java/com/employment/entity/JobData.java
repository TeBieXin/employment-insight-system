package com.employment.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.time.LocalDateTime;

@Data
@TableName("job_data")
public class JobData {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String jobTitle;
    private String companyName;
    private String companyType;
    private String companySize;
    private String industry;
    private String city;
    private String district;

    private Integer salaryMin;
    private Integer salaryMax;
    private Integer salaryAvg;
    private String salaryText;
    private Integer salaryMonths;

    private String experience;
    private String education;
    private String jobType;
    private String skills;
    private String description;
    private String welfare;

    private String source;
    private String sourceUrl;
    private String sourceId;

    private LocalDateTime publishTime;
    private LocalDateTime crawlTime;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}