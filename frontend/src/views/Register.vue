<template>
    <div class="register-container">
        <div class="register-box">
            <div class="register-header">
                <el-icon :size="50" color="#67c23a">
                    <UserFilled />
                </el-icon>
                <h2>用户注册</h2>
                <p>Employment Insight System</p>
            </div>

            <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules" class="register-form">
                <el-form-item prop="username">
                    <el-input v-model="registerForm.username" placeholder="请输入用户名（3-20位）" size="large" clearable>
                        <template #prefix>
                            <el-icon>
                                <User />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item prop="nickname">
                    <el-input v-model="registerForm.nickname" placeholder="请输入昵称" size="large" clearable>
                        <template #prefix>
                            <el-icon>
                                <Avatar />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item prop="email">
                    <el-input v-model="registerForm.email" placeholder="请输入邮箱" size="large" clearable>
                        <template #prefix>
                            <el-icon>
                                <Message />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item prop="password">
                    <el-input v-model="registerForm.password" type="password" placeholder="请输入密码（6-20位）" size="large"
                        show-password>
                        <template #prefix>
                            <el-icon>
                                <Lock />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item prop="confirmPassword">
                    <el-input v-model="registerForm.confirmPassword" type="password" placeholder="请确认密码" size="large"
                        show-password @keyup.enter="handleRegister">
                        <template #prefix>
                            <el-icon>
                                <Lock />
                            </el-icon>
                        </template>
                    </el-input>
                </el-form-item>

                <el-form-item>
                    <el-button type="success" size="large" :loading="loading" @click="handleRegister"
                        style="width: 100%;">
                        {{ loading ? '注册中...' : '注 册' }}
                    </el-button>
                </el-form-item>

                <div class="register-footer">
                    <span>已有账号？</span>
                    <el-link type="primary" @click="goToLogin">立即登录</el-link>
                </div>
            </el-form>
        </div>
    </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, UserFilled, Avatar, Message } from '@element-plus/icons-vue'
import { register } from '@/api/user'

const router = useRouter()
const registerFormRef = ref(null)
const loading = ref(false)

// 表单数据
const registerForm = reactive({
    username: '',
    nickname: '',
    email: '',
    password: '',
    confirmPassword: ''
})

// 自定义验证规则 - 确认密码
const validateConfirmPassword = (rule, value, callback) => {
    if (value === '') {
        callback(new Error('请再次输入密码'))
    } else if (value !== registerForm.password) {
        callback(new Error('两次输入密码不一致'))
    } else {
        callback()
    }
}

// 表单验证规则
const registerRules = {
    username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
    ],
    nickname: [
        { required: true, message: '请输入昵称', trigger: 'blur' }
    ],
    email: [
        { required: true, message: '请输入邮箱地址', trigger: 'blur' },
        { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
    ],
    password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
    ],
    confirmPassword: [
        { required: true, validator: validateConfirmPassword, trigger: 'blur' }
    ]
}

// 注册处理
const handleRegister = async () => {
    if (!registerFormRef.value) return

    await registerFormRef.value.validate(async (valid) => {
        if (!valid) return

        loading.value = true
        try {
            // 调用注册接口，不传 confirmPassword
            const { confirmPassword, ...registerData } = registerForm
            await register(registerData)

            ElMessage.success('注册成功，请登录')

            // 跳转到登录页
            setTimeout(() => {
                router.push('/login')
            }, 1500)
        } catch (error) {
            ElMessage.error(error.message || '注册失败')
        } finally {
            loading.value = false
        }
    })
}

// 跳转到登录页
const goToLogin = () => {
    router.push('/login')
}
</script>

<style scoped>
.register-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    position: relative;
    overflow: hidden;
}

.register-container::before {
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

.register-box {
    width: 450px;
    padding: 40px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    position: relative;
    z-index: 1;
}

.register-header {
    text-align: center;
    margin-bottom: 30px;
}

.register-header h2 {
    margin: 15px 0 5px;
    font-size: 28px;
    color: #303133;
    font-weight: 600;
}

.register-header p {
    margin: 0;
    font-size: 14px;
    color: #909399;
}

.register-form {
    margin-top: 30px;
}

.register-form :deep(.el-input__wrapper) {
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.register-form :deep(.el-button--success) {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    border: none;
    border-radius: 8px;
    font-weight: 500;
    letter-spacing: 1px;
}

.register-form :deep(.el-button--success:hover) {
    background: linear-gradient(135deg, #38f9d7 0%, #43e97b 100%);
}

.register-footer {
    text-align: center;
    margin-top: 20px;
    font-size: 14px;
    color: #606266;
}

.register-footer span {
    margin-right: 5px;
}

.register-footer :deep(.el-link) {
    font-weight: 500;
}
</style>