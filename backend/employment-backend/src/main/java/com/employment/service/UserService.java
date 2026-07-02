package com.employment.service;

import com.employment.dto.LoginDTO;
import com.employment.dto.RegisterDTO;
import com.employment.vo.UserVO;

public interface UserService {

    /**
     * 用户注册
     */
    void register(RegisterDTO dto);

    /**
     * 用户登录
     */
    UserVO login(LoginDTO dto);

    /**
     * 退出登录
     */
    void logout(String token);

    /**
     * 获取用户信息
     */
    UserVO getUserInfo(Long userId);
}