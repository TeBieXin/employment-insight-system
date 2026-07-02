<template>
    <div class="login-container">
        <div class="login-box">
            <div class="login-header">
                <el-icon :size="50" color="#409eff">
                    <UserFilled />
                </el-icon>
                <h2>就业洞察系统</h2>
                <p>Employment Insight System</p>
            </div>

            <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" class="login-form">
                <el-form-item prop="username">
                    <el-input v-model="loginForm.username" placeholder="请输入用户名" size="large" clearable>
                        <template #prefix>
                            <el-icon>
                                <User />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item prop="password">
                    <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" size="large"
                        show-password @keyup.enter="handleLogin">
                        <template #prefix>
                            <el-icon>
                                <Lock />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item>
                    <el-button type="primary" size="large" :loading="loading" @click="handleLogin" style="width: 100%;">
                        {{ loading ? '登录中...' : '登 录' }}
                    </el-button>
                </el-form-item>

                <div class="login-footer">
                    <span>还没有账号？</span>
                    <el-link type="primary" @click="goToRegister">立即注册</el-link>
                </div>
            </el-form>
        </div>
    </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, UserFilled } from '@element-plus/icons-vue'
import { login } from '@/api/user'

const router = useRouter()
const loginFormRef = ref(null)
const loading = ref(false)

// 表单数据
const loginForm = reactive({
    username: 'admin',
    password: '123456'
})

// 表单验证规则
const loginRules = {
    username: [
        { required: true, message: '请输入用户名', trigger: 'blur' }
    ],
    password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
    ]
}

// 登录处理
const handleLogin = async () => {
    if (!loginFormRef.value) return

    await loginFormRef.value.validate(async (valid) => {
        if (!valid) return

        loading.value = true
        try {
            const res = await login(loginForm)

            // 保存 token 和用户信息到 localStorage
            localStorage.setItem('token', res.data.token)
            localStorage.setItem('userInfo', JSON.stringify(res.data))

            ElMessage.success('登录成功')

            // 跳转到首页
            router.push('/dashboard')
        } catch (error) {
            ElMessage.error(error.message || '登录失败')
        } finally {
            loading.value = false
        }
    })
}

// 跳转到注册页
const goToRegister = () => {
    router.push('/register')
}
</script>

<style scoped>
.login-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    position: relative;
    overflow: hidden;
}

.login-container::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 1px, transparent 1px);
    background-size: 50px 50px;
    animation: moveBackground 20s linear infinite;
}

@keyframes moveBackground {
    0% {
        transform: translate(0, 0);
    }

    100% {
        transform: translate(50px, 50px);
    }
}

.login-box {
    width: 420px;
    padding: 40px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    position: relative;
    z-index: 1;
}

.login-header {
    text-align: center;
    margin-bottom: 30px;
}

.login-header h2 {
    margin: 15px 0 5px;
    font-size: 28px;
    color: #303133;
    font-weight: 600;
}

.login-header p {
    margin: 0;
    font-size: 14px;
    color: #909399;
}

.login-form {
    margin-top: 30px;
}

.login-form :deep(.el-input__wrapper) {
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.login-form :deep(.el-button--primary) {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    border-radius: 8px;
    font-weight: 500;
    letter-spacing: 1px;
}

.login-form :deep(.el-button--primary:hover) {
    background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}

.login-footer {
    text-align: center;
    margin-top: 20px;
    font-size: 14px;
    color: #606266;
}

.login-footer span {
    margin-right: 5px;
}

.login-footer :deep(.el-link) {
    font-weight: 500;
}
</style>