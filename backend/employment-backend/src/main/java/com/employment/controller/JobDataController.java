package com.employment.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.employment.common.Result;
import com.employment.entity.JobData;
import com.employment.service.JobDataService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/jobs")
public class JobDataController {

    @Autowired
    private JobDataService jobDataService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    /**
     * 分页查询职位列表（带搜索筛选）
     */
    @GetMapping("/list")
    public Result<Page<JobData>> list(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) String keyword,      // 关键词
            @RequestParam(required = false) String city,         // 城市
            @RequestParam(required = false) Integer minSalary,   // 最低薪资
            @RequestParam(required = false) Integer maxSalary,   // 最高薪资
            @RequestParam(required = false) String education,    // 学历
            @RequestParam(required = false) String experience    // 经验
    ) {
        // 限制每页最大数量，防止一次查询太多
        if (pageSize > 100) {
            pageSize = 100;
        }

        Page<JobData> page = new Page<>(pageNum, pageSize);
        QueryWrapper<JobData> wrapper = new QueryWrapper<>();

        // 关键词搜索（职位名称或公司名称）
        if (keyword != null && !keyword.trim().isEmpty()) {
            wrapper.and(w -> w.like("job_title", keyword).or().like("company_name", keyword));
        }

        // 城市筛选
        if (city != null && !city.trim().isEmpty()) {
            wrapper.eq("city", city);
        }

        // 薪资范围筛选
        if (minSalary != null) {
            wrapper.ge("salary_min", minSalary);
        }
        if (maxSalary != null) {
            wrapper.le("salary_max", maxSalary);
        }

        // 学历筛选
        if (education != null && !education.trim().isEmpty()) {
            wrapper.eq("education", education);
        }

        // 经验筛选
        if (experience != null && !experience.trim().isEmpty()) {
            wrapper.eq("experience", experience);
        }

        // 按发布时间降序排序
        wrapper.orderByDesc("publish_time");

        Page<JobData> result = jobDataService.page(page, wrapper);
        return Result.success(result);
    }

    /**
     * 根据ID查询职位详情
     */
    @GetMapping("/{id}")
    public Result<JobData> getById(@PathVariable Long id) {
        JobData job = jobDataService.getById(id);
        return Result.success(job);
    }

    /**
     * 统计职位总数
     */
    @GetMapping("/count")
    public Result<Long> count() {
        long count = jobDataService.count();
        return Result.success(count);
    }

    /**
     * 按城市统计职位数量（优化版 - 直接用SQL）
     */
    @GetMapping("/stats/city")
    public Result<List<Map<String, Object>>> statsByCity() {
        String sql = "SELECT city, COUNT(*) as count " +
                "FROM job_data " +
                "WHERE city IS NOT NULL " +
                "GROUP BY city " +
                "ORDER BY count DESC " +
                "LIMIT 20";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 薪资分布统计（优化版 - 直接用SQL）
     */
    @GetMapping("/stats/salary")
    public Result<List<Map<String, Object>>> statsBySalary() {
        String sql = "SELECT " +
                "CASE " +
                "  WHEN salary_avg < 5000 THEN '5k以下' " +
                "  WHEN salary_avg < 10000 THEN '5k-10k' " +
                "  WHEN salary_avg < 15000 THEN '10k-15k' " +
                "  WHEN salary_avg < 20000 THEN '15k-20k' " +
                "  WHEN salary_avg < 30000 THEN '20k-30k' " +
                "  ELSE '30k以上' " +
                "END as `range`, " +
                "COUNT(*) as count " +
                "FROM job_data " +
                "WHERE salary_avg IS NOT NULL " +
                "GROUP BY `range` " +
                "ORDER BY FIELD(`range`, '5k以下', '5k-10k', '10k-15k', '15k-20k', '20k-30k', '30k以上')";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 技能统计
     */
    @GetMapping("/stats/skills")
    public Result<List<Map<String, Object>>> statsBySkills() {
        String sql = "SELECT skill_name as name, job_count as count " +
                "FROM skill_tag " +
                "WHERE job_count > 0 " +
                "ORDER BY job_count DESC " +
                "LIMIT 50";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 城市平均薪资统计
     */
    @GetMapping("/stats/city-salary")
    public Result<List<Map<String, Object>>> statsByCitySalary() {
        String sql = "SELECT city, " +
                "ROUND(AVG(salary_avg)/1000, 1) as avgSalary, " +
                "COUNT(*) as count " +
                "FROM job_data " +
                "WHERE salary_avg IS NOT NULL AND city IS NOT NULL " +
                "GROUP BY city " +
                "ORDER BY avgSalary DESC " +
                "LIMIT 15";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 获取筛选条件的可选项
     */
    @GetMapping("/filters")
    public Result<Map<String, Object>> getFilters() {
        Map<String, Object> filters = new HashMap<>();

        // 获取所有城市
        String citySql = "SELECT DISTINCT city FROM job_data WHERE city IS NOT NULL ORDER BY city";
        List<String> cities = jdbcTemplate.queryForList(citySql, String.class);
        filters.put("cities", cities);

        // 获取所有学历要求
        String eduSql = "SELECT DISTINCT education FROM job_data WHERE education IS NOT NULL ORDER BY education";
        List<String> educations = jdbcTemplate.queryForList(eduSql, String.class);
        filters.put("educations", educations);

        // 获取所有经验要求
        String expSql = "SELECT DISTINCT experience FROM job_data WHERE experience IS NOT NULL ORDER BY experience";
        List<String> experiences = jdbcTemplate.queryForList(expSql, String.class);
        filters.put("experiences", experiences);

        return Result.success(filters);
    }

    /**
     * 简化版职位列表（带筛选）
     */
    @GetMapping("/list-simple")
    public Result<Map<String, Object>> listSimple(
            @RequestParam(defaultValue = "1") Integer pageNum,
            @RequestParam(defaultValue = "20") Integer pageSize,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String city,
            @RequestParam(required = false) Integer minSalary,
            @RequestParam(required = false) Integer maxSalary,
            @RequestParam(required = false) String education,
            @RequestParam(required = false) String experience
    ) {
        try {
            int offset = (pageNum - 1) * pageSize;

            // 构建 WHERE 条件
            List<String> conditions = new ArrayList<>();
            List<Object> params = new ArrayList<>();

            // 关键词搜索
            if (keyword != null && !keyword.trim().isEmpty()) {
                conditions.add("(job_title LIKE ? OR company_name LIKE ?)");
                String likeKeyword = "%" + keyword + "%";
                params.add(likeKeyword);
                params.add(likeKeyword);
            }

            // 城市筛选
            if (city != null && !city.trim().isEmpty()) {
                conditions.add("city = ?");
                params.add(city);
            }

            // 薪资范围筛选
            if (minSalary != null) {
                conditions.add("salary_min >= ?");
                params.add(minSalary);
            }
            if (maxSalary != null) {
                conditions.add("salary_max <= ?");
                params.add(maxSalary);
            }

            // 学历筛选
            if (education != null && !education.trim().isEmpty()) {
                conditions.add("education = ?");
                params.add(education);
            }

            // 经验筛选
            if (experience != null && !experience.trim().isEmpty()) {
                conditions.add("experience = ?");
                params.add(experience);
            }

            // 拼接 WHERE 子句
            String whereClause = conditions.isEmpty() ? "" : " WHERE " + String.join(" AND ", conditions);

            // 查询数据
            String sql = "SELECT " +
                    "id, job_title as jobTitle, company_name as companyName, " +
                    "city, district, " +
                    "salary_min as salaryMin, salary_max as salaryMax, " +
                    "salary_avg as salaryAvg, salary_text as salaryText, " +
                    "education, experience, job_type as jobType, " +
                    "company_type as companyType, company_size as companySize, " +
                    "industry, skills, welfare, " +
                    "description, publish_time as publishTime " +
                    "FROM job_data " +
                    whereClause +
                    " ORDER BY id DESC " +
                    "LIMIT ? OFFSET ?";

            // 添加分页参数
            params.add(pageSize);
            params.add(offset);

            List<Map<String, Object>> records = jdbcTemplate.queryForList(sql, params.toArray());

            // 查询总数（带筛选条件）
            String countSql = "SELECT COUNT(*) FROM job_data" + whereClause;
            Integer total = jdbcTemplate.queryForObject(
                    countSql,
                    Integer.class,
                    params.subList(0, params.size() - 2).toArray()
            );

            Map<String, Object> result = new HashMap<>();
            result.put("records", records);
            result.put("total", total);
            result.put("current", pageNum);
            result.put("size", pageSize);

            return Result.success(result);
        } catch (Exception e) {
            e.printStackTrace();
            return Result.error("查询失败：" + e.getMessage());
        }
    }

    /**
     * 学历与薪资关系分析
     */
    @GetMapping("/stats/education-salary")
    public Result<List<Map<String, Object>>> educationSalaryStats() {
        String sql = "SELECT " +
                "education, " +
                "COUNT(*) as count, " +
                "ROUND(AVG(salary_avg)/1000, 1) as avgSalary, " +
                "ROUND(MIN(salary_avg)/1000, 1) as minSalary, " +
                "ROUND(MAX(salary_avg)/1000, 1) as maxSalary " +
                "FROM job_data " +
                "WHERE salary_avg IS NOT NULL AND education IS NOT NULL " +
                "GROUP BY education " +
                "ORDER BY avgSalary DESC";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 经验与薪资关系分析
     */
    @GetMapping("/stats/experience-salary")
    public Result<List<Map<String, Object>>> experienceSalaryStats() {
        String sql = "SELECT " +
                "experience, " +
                "COUNT(*) as count, " +
                "ROUND(AVG(salary_avg)/1000, 1) as avgSalary, " +
                "ROUND(MIN(salary_avg)/1000, 1) as minSalary, " +
                "ROUND(MAX(salary_avg)/1000, 1) as maxSalary " +
                "FROM job_data " +
                "WHERE salary_avg IS NOT NULL AND experience IS NOT NULL " +
                "GROUP BY experience " +
                "ORDER BY avgSalary DESC";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 公司类型与薪资关系
     */
    @GetMapping("/stats/company-salary")
    public Result<List<Map<String, Object>>> companySalaryStats() {
        String sql = "SELECT " +
                "company_type as companyType, " +
                "COUNT(*) as count, " +
                "ROUND(AVG(salary_avg)/1000, 1) as avgSalary " +
                "FROM job_data " +
                "WHERE salary_avg IS NOT NULL AND company_type IS NOT NULL " +
                "GROUP BY company_type " +
                "ORDER BY avgSalary DESC " +
                "LIMIT 10";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 技能与薪资关系分析
     */
    @GetMapping("/stats/skill-salary")
    public Result<List<Map<String, Object>>> skillSalaryStats() {
        String sql = "SELECT " +
                "st.skill_name as skillName, " +
                "st.job_count as count, " +
                "ROUND(AVG(jd.salary_avg)/1000, 1) as avgSalary " +
                "FROM skill_tag st " +
                "LEFT JOIN job_data jd ON FIND_IN_SET(st.skill_name, jd.skills) > 0 " +
                "WHERE st.job_count > 10 AND jd.salary_avg IS NOT NULL " +
                "GROUP BY st.skill_name, st.job_count " +
                "ORDER BY st.job_count DESC " +
                "LIMIT 30";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            // 如果上面的 SQL 失败（可能是表结构问题），使用备用方案
            String fallbackSql = "SELECT " +
                    "SUBSTRING_INDEX(SUBSTRING_INDEX(skills, ',', numbers.n), ',', -1) as skillName, " +
                    "COUNT(*) as count, " +
                    "ROUND(AVG(salary_avg)/1000, 1) as avgSalary " +
                    "FROM job_data " +
                    "JOIN (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 " +
                    "      UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10) numbers " +
                    "ON CHAR_LENGTH(skills) - CHAR_LENGTH(REPLACE(skills, ',', '')) >= numbers.n - 1 " +
                    "WHERE skills IS NOT NULL AND skills != '' AND salary_avg IS NOT NULL " +
                    "GROUP BY skillName " +
                    "HAVING COUNT(*) > 10 " +
                    "ORDER BY count DESC " +
                    "LIMIT 30";

            try {
                List<Map<String, Object>> fallbackResult = jdbcTemplate.queryForList(fallbackSql);
                return Result.success(fallbackResult);
            } catch (Exception e2) {
                return Result.success(new ArrayList<>());
            }
        }
    }

    /**
     * 区域职位分布详细统计
     */
    @GetMapping("/stats/region-detail")
    public Result<List<Map<String, Object>>> regionDetailStats() {
        String sql = "SELECT " +
                "city, " +
                "COUNT(*) as jobCount, " +
                "ROUND(AVG(salary_avg)/1000, 1) as avgSalary, " +
                "ROUND(MIN(salary_avg)/1000, 1) as minSalary, " +
                "ROUND(MAX(salary_avg)/1000, 1) as maxSalary " +
                "FROM job_data " +
                "WHERE city IS NOT NULL AND salary_avg IS NOT NULL " +
                "GROUP BY city " +
                "ORDER BY jobCount DESC " +
                "LIMIT 30";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }

    /**
     * 省份统计（如果有省份字段）
     */
    @GetMapping("/stats/province")
    public Result<List<Map<String, Object>>> provinceStats() {
        // 从城市名推断省份的简化版本
        String sql = "SELECT " +
                "CASE " +
                "  WHEN city LIKE '%北京%' THEN '北京' " +
                "  WHEN city LIKE '%上海%' THEN '上海' " +
                "  WHEN city LIKE '%广州%' OR city LIKE '%深圳%' OR city LIKE '%东莞%' THEN '广东' " +
                "  WHEN city LIKE '%杭州%' OR city LIKE '%宁波%' THEN '浙江' " +
                "  WHEN city LIKE '%成都%' THEN '四川' " +
                "  WHEN city LIKE '%武汉%' THEN '湖北' " +
                "  WHEN city LIKE '%西安%' THEN '陕西' " +
                "  WHEN city LIKE '%重庆%' THEN '重庆' " +
                "  WHEN city LIKE '%南京%' OR city LIKE '%苏州%' THEN '江苏' " +
                "  WHEN city LIKE '%天津%' THEN '天津' " +
                "  ELSE '其他' " +
                "END as province, " +
                "COUNT(*) as count " +
                "FROM job_data " +
                "WHERE city IS NOT NULL " +
                "GROUP BY province " +
                "ORDER BY count DESC";

        try {
            List<Map<String, Object>> result = jdbcTemplate.queryForList(sql);
            return Result.success(result);
        } catch (Exception e) {
            return Result.success(new ArrayList<>());
        }
    }
}