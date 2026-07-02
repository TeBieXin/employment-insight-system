package com.employment.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.employment.entity.JobData;
import com.employment.mapper.JobDataMapper;
import com.employment.service.JobDataService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

@Service
public class JobDataServiceImpl extends ServiceImpl<JobDataMapper, JobData> implements JobDataService {

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @Override
    public String getIndustryStatistics(String industry) {
        StringBuilder result = new StringBuilder();

        try {
            // 1. 统计总职位数
            String countSql = "SELECT COUNT(*) as total FROM job_data " +
                    "WHERE job_title LIKE ? OR industry LIKE ? OR description LIKE ?";
            String keyword = "%" + industry + "%";

            Map<String, Object> countData = jdbcTemplate.queryForMap(countSql, keyword, keyword, keyword);
            long totalJobs = ((Number) countData.get("total")).longValue();

            result.append("【数据概况】\n");
            result.append("- 相关职位数量：").append(totalJobs).append(" 个\n\n");

            if (totalJobs == 0) {
                result.append("暂无相关数据，建议扩大搜索范围。");
                return result.toString();
            }

            // 2. 热门岗位 TOP5
            String hotJobsSql = "SELECT job_title, COUNT(*) as count, " +
                    "ROUND(AVG(salary_avg)/1000, 1) as avgSalary " +
                    "FROM job_data " +
                    "WHERE (job_title LIKE ? OR industry LIKE ? OR description LIKE ?) " +
                    "AND salary_avg IS NOT NULL " +
                    "GROUP BY job_title " +
                    "ORDER BY count DESC " +
                    "LIMIT 5";

            List<Map<String, Object>> hotJobs = jdbcTemplate.queryForList(
                    hotJobsSql, keyword, keyword, keyword
            );

            result.append("【热招岗位】\n");
            for (int i = 0; i < hotJobs.size(); i++) {
                Map<String, Object> job = hotJobs.get(i);
                result.append(String.format("%d. %s - %s个职位 - 平均薪资%sK\n",
                        i + 1,
                        job.get("job_title"),
                        job.get("count"),
                        job.get("avgSalary")
                ));
            }
            result.append("\n");

            // 3. 技能需求统计
            String skillsSql = "SELECT skill_name, job_count " +
                    "FROM skill_tag " +
                    "WHERE job_count > 5 " +
                    "ORDER BY job_count DESC " +
                    "LIMIT 8";

            try {
                List<Map<String, Object>> skills = jdbcTemplate.queryForList(skillsSql);
                result.append("【核心技能需求】\n");
                for (Map<String, Object> skill : skills) {
                    result.append("- ").append(skill.get("skill_name"))
                            .append("：").append(skill.get("job_count")).append(" 个岗位需求\n");
                }
                result.append("\n");
            } catch (Exception e) {
                result.append("【核心技能需求】\n暂无详细技能数据\n\n");
            }

            // 4. 薪资分析
            String salarySql = "SELECT " +
                    "ROUND(AVG(salary_avg)/1000, 1) as avgSalary, " +
                    "ROUND(MIN(salary_avg)/1000, 1) as minSalary, " +
                    "ROUND(MAX(salary_avg)/1000, 1) as maxSalary " +
                    "FROM job_data " +
                    "WHERE (job_title LIKE ? OR industry LIKE ? OR description LIKE ?) " +
                    "AND salary_avg IS NOT NULL";

            Map<String, Object> salaryData = jdbcTemplate.queryForMap(
                    salarySql, keyword, keyword, keyword
            );

            result.append("【薪酬水平】\n");
            result.append("- 平均薪资：").append(salaryData.get("avgSalary")).append("K/月\n");
            result.append("- 薪资范围：").append(salaryData.get("minSalary"))
                    .append("-").append(salaryData.get("maxSalary")).append("K\n\n");

            // 5. 城市分布
            String citySql = "SELECT city, COUNT(*) as count " +
                    "FROM job_data " +
                    "WHERE (job_title LIKE ? OR industry LIKE ? OR description LIKE ?) " +
                    "AND city IS NOT NULL " +
                    "GROUP BY city " +
                    "ORDER BY count DESC " +
                    "LIMIT 5";

            List<Map<String, Object>> cities = jdbcTemplate.queryForList(
                    citySql, keyword, keyword, keyword
            );

            result.append("【热门城市】\n");
            for (Map<String, Object> city : cities) {
                result.append("- ").append(city.get("city"))
                        .append("：").append(city.get("count")).append(" 个职位\n");
            }

        } catch (Exception e) {
            result.append("数据查询出错：").append(e.getMessage());
        }

        return result.toString();
    }
}