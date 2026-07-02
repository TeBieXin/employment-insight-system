package com.employment.service.impl;

import com.employment.dto.LoginDTO;
import com.employment.dto.RegisterDTO;
import com.employment.entity.User;
import com.employment.entity.UserToken;
import com.employment.exception.BusinessException;
import com.employment.mapper.UserMapper;
import com.employment.mapper.UserTokenMapper;
import com.employment.service.UserService;
import com.employment.utils.JwtUtil;
import com.employment.utils.PasswordUtil;
import com.employment.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {

    private final UserMapper userMapper;
    private final UserTokenMapper userTokenMapper;
    private final JwtUtil jwtUtil;

    @Override
    @Transactional
    public void register(RegisterDTO dto) {
        // 检查用户名是否存在
        if (userMapper.findByUsername(dto.getUsername()) != null) {
            throw new BusinessException("用户名已存在");
        }

        // 检查邮箱是否存在
        if (userMapper.findByEmail(dto.getEmail()) != null) {
            throw new BusinessException("邮箱已被注册");
        }

        // 创建用户
        User user = new User();
        user.setUsername(dto.getUsername());
        user.setPassword(PasswordUtil.encode(dto.getPassword()));
        user.setNickname(dto.getNickname());
        user.setEmail(dto.getEmail());
        user.setStatus(1);

        userMapper.insert(user);
    }

    @Override
    @Transactional
    public UserVO login(LoginDTO dto) {
        // 查询用户
        User user = userMapper.findByUsername(dto.getUsername());

        if (user == null) {
            throw new BusinessException("用户不存在");
        }

        // 验证密码
        if (!PasswordUtil.matches(dto.getPassword(), user.getPassword())) {
            throw new BusinessException("密码错误");
        }

        // 检查账号状态
        if (user.getStatus() == 0) {
            throw new BusinessException("账号已被禁用");
        }

        // 生成 token
        String token = jwtUtil.generateToken(user.getId(), user.getUsername());

        // 保存 token 到数据库
        UserToken userToken = new UserToken();
        userToken.setUserId(user.getId());
        userToken.setToken(token);
        userToken.setExpireTime(LocalDateTime.now().plusDays(7));
        userTokenMapper.insert(userToken);

        // 构建返回对象
        UserVO userVO = new UserVO();
        userVO.setId(user.getId());
        userVO.setUsername(user.getUsername());
        userVO.setNickname(user.getNickname());
        userVO.setEmail(user.getEmail());
        userVO.setAvatar(user.getAvatar());
        userVO.setToken(token);

        return userVO;
    }

    @Override
    @Transactional
    public void logout(String token) {
        // 从数据库删除 token
        UserToken userToken = userTokenMapper.findByToken(token);
        if (userToken != null) {
            userTokenMapper.deleteById(userToken.getId());
        }
    }

    @Override
    public UserVO getUserInfo(Long userId) {
        User user = userMapper.selectById(userId);
        if (user == null) {
            throw new BusinessException("用户不存在");
        }

        UserVO userVO = new UserVO();
        userVO.setId(user.getId());
        userVO.setUsername(user.getUsername());
        userVO.setNickname(user.getNickname());
        userVO.setEmail(user.getEmail());
        userVO.setAvatar(user.getAvatar());

        return userVO;
    }
}