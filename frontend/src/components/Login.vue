<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <i class="el-icon-monitor" style="font-size: 48px; color: #1a237e;"></i>
        <h1>电梯传感器数据监控系统</h1>
        <p>{{ isLoginMode ? '请登录以访问系统' : '注册新账号' }}</p>
      </div>

      <!-- 模式切换 -->
      <div class="mode-switch">
        <span :class="{ active: isLoginMode }" @click="switchMode('login')">登 录</span>
        <span :class="{ active: !isLoginMode }" @click="switchMode('register')">注 册</span>
      </div>

      <!-- ============ 登录表单 ============ -->
      <el-form v-if="isLoginMode" ref="loginForm" :model="loginForm" :rules="loginRules"
               label-position="top" size="medium">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="loginForm.username" placeholder="请输入用户名"
                    prefix-icon="el-icon-user" @keyup.enter.native="handleLogin">
          </el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码"
                    prefix-icon="el-icon-lock" show-password
                    @keyup.enter.native="handleLogin">
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loginLoading" @click="handleLogin"
                     style="width: 100%;" size="medium">
            {{ loginLoading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form-item>
      </el-form>

      <!-- ============ 注册表单 ============ -->
      <el-form v-if="!isLoginMode" ref="registerForm" :model="registerForm"
               :rules="registerRules" label-position="top" size="medium">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="registerForm.username" placeholder="4-20位字母或数字"
                    prefix-icon="el-icon-user" maxlength="20">
          </el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="registerForm.password" type="password" placeholder="至少6位"
                    prefix-icon="el-icon-lock" show-password>
          </el-input>
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="registerForm.confirmPassword" type="password"
                    placeholder="请再次输入密码" prefix-icon="el-icon-lock" show-password>
          </el-input>
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="registerForm.role" placeholder="请选择角色" style="width:100%;">
            <el-option label="观察者 (只能查看)" value="viewer"></el-option>
            <el-option label="操作员 (可录入数据)" value="operator"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="success" :loading="registerLoading" @click="handleRegister"
                     style="width: 100%;" size="medium">
            {{ registerLoading ? '注册中...' : '注 册' }}
          </el-button>
        </el-form-item>
      </el-form>

      <div class="login-footer">
        <p v-if="isLoginMode">
          测试账号: admin / admin123 &nbsp;|&nbsp; operator / operator123 &nbsp;|&nbsp; viewer / viewer123
        </p>
        <p v-else>注册成功后自动登录，管理员账号只能由数据库直接创建</p>
      </div>
    </div>
  </div>
</template>

<script>
import { authAPI } from '@/services/api';

export default {
  name: 'Login',
  data() {
    const validateConfirmPassword = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再次输入密码'));
      } else if (value !== this.registerForm.password) {
        callback(new Error('两次输入的密码不一致'));
      } else {
        callback();
      }
    };
    return {
      isLoginMode: true,

      // 登录
      loginForm: { username: '', password: '' },
      loginRules: {
        username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
        password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
      },
      loginLoading: false,

      // 注册
      registerForm: { username: '', password: '', confirmPassword: '', role: 'viewer' },
      registerRules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { min: 4, max: 20, message: '用户名长度为 4-20 位', trigger: 'blur' },
          { pattern: /^[a-zA-Z0-9_]+$/, message: '只能包含字母、数字和下划线', trigger: 'blur' },
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码至少6位', trigger: 'blur' },
        ],
        confirmPassword: [
          { required: true, message: '请确认密码', trigger: 'blur' },
          { validator: validateConfirmPassword, trigger: 'blur' },
        ],
        role: [{ required: true, message: '请选择角色', trigger: 'change' }],
      },
      registerLoading: false,
    };
  },
  methods: {
    switchMode(mode) {
      this.isLoginMode = mode === 'login';
      // 切换时清除验证状态
      this.$nextTick(() => {
        if (this.$refs.loginForm) this.$refs.loginForm.clearValidate();
        if (this.$refs.registerForm) this.$refs.registerForm.clearValidate();
      });
    },

    // 登录
    handleLogin() {
      this.$refs.loginForm.validate(valid => {
        if (!valid) return;
        this.loginLoading = true;
        authAPI.login(this.loginForm.username, this.loginForm.password)
          .then(res => {
            if (res.code === 200) {
              localStorage.setItem('token', res.data.token);
              localStorage.setItem('user', JSON.stringify(res.data.user));
              this.$message.success(res.message || '登录成功');
              const redirect = this.$route.query.redirect || '/dashboard';
              this.$router.push(redirect);
            } else {
              this.$message.error(res.message || '登录失败');
            }
          })
          .catch(() => {})
          .finally(() => { this.loginLoading = false; });
      });
    },

    // 注册
    handleRegister() {
      this.$refs.registerForm.validate(valid => {
        if (!valid) return;
        this.registerLoading = true;
        authAPI.register(
          this.registerForm.username,
          this.registerForm.password,
          this.registerForm.role
        )
          .then(res => {
            if (res.code === 200) {
              localStorage.setItem('token', res.data.token);
              localStorage.setItem('user', JSON.stringify(res.data.user));
              this.$message.success('注册成功，已自动登录');
              const redirect = this.$route.query.redirect || '/dashboard';
              this.$router.push(redirect);
            } else {
              this.$message.error(res.message || '注册失败');
            }
          })
          .catch(() => {})
          .finally(() => { this.registerLoading = false; });
      });
    },
  },
};
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  margin: -70px -20px -20px;
}
.login-card {
  width: 420px;
  background: #fff;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.2);
}
.login-header {
  text-align: center;
  margin-bottom: 24px;
}
.login-header h1 {
  font-size: 22px;
  color: #1a237e;
  margin-top: 12px;
}
.login-header p {
  color: #999;
  margin-top: 6px;
  font-size: 14px;
}
/* 模式切换 */
.mode-switch {
  display: flex;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 24px;
}
.mode-switch span {
  flex: 1;
  text-align: center;
  padding: 10px 0;
  cursor: pointer;
  font-size: 15px;
  color: #606266;
  transition: all 0.25s;
  background: #f5f7fa;
}
.mode-switch span.active {
  background: #1a237e;
  color: #fff;
  font-weight: 500;
}
.mode-switch span:not(.active):hover {
  background: #e8eaed;
}
.login-footer {
  text-align: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}
.login-footer p {
  color: #999;
  font-size: 12px;
  line-height: 1.7;
}
</style>
