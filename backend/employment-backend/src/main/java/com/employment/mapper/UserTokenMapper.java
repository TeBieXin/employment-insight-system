package com.employment.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.employment.entity.UserToken;
import org.apache.ibatis.annotations.Delete;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

@Mapper
public interface UserTokenMapper extends BaseMapper<UserToken> {

    /**
     * 根据 Token 查询
     */
    @Select("SELECT * FROM user_token WHERE token = #{token}")
    UserToken findByToken(String token);

    /**
     * 根据用户ID删除所有Token（用于退出登录）
     */
    @Delete("DELETE FROM user_token WHERE user_id = #{userId}")
    void deleteByUserId(Long userId);

    /**
     * 删除过期的Token（定时清理）
     */
    @Delete("DELETE FROM user_token WHERE expire_time < NOW()")
    void deleteExpired();
}