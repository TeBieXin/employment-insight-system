package com.employment;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@MapperScan("com.employment.mapper")  // ← 添加这行
public class EmploymentBackendApplication {

    public static void main(String[] args) {
        SpringApplication.run(EmploymentBackendApplication.class, args);
    }

}