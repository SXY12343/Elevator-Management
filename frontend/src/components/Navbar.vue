<template>
  <header class="navbar">
    <div class="navbar-inner">
      <div class="navbar-brand" @click="$router.push('/dashboard')">
        <i class="el-icon-monitor"></i>
        <span>电梯传感器数据监控系统</span>
      </div>
      <nav class="navbar-nav" v-if="isAuth">
        <router-link to="/dashboard" class="nav-item" active-class="nav-active">
          <i class="el-icon-data-line"></i> 仪表盘
        </router-link>
        <router-link to="/elevators" class="nav-item" active-class="nav-active">
          <i class="el-icon-s-platform"></i> 电梯管理
        </router-link>
        <router-link to="/abnormal" class="nav-item" active-class="nav-active">
          <i class="el-icon-bell"></i> 异常日志
          <span class="nav-badge" v-if="abnormalBadge > 0">{{ abnormalBadge }}</span>
        </router-link>
      </nav>
      <div class="navbar-user" v-if="isAuth">
        <el-dropdown trigger="click">
          <span class="user-info">
            <i class="el-icon-user-solid"></i>
            {{ currentUser ? currentUser.username : '' }}
            <span class="role-tag" :class="roleClass">{{ roleText }}</span>
          </span>
          <el-dropdown-menu slot="dropdown">
            <el-dropdown-item disabled>
              <i class="el-icon-user"></i> {{ currentUser ? currentUser.username : '' }}
            </el-dropdown-item>
            <el-dropdown-item disabled>
              <i class="el-icon-star-off"></i> 角色: {{ roleText }}
            </el-dropdown-item>
            <el-dropdown-item divided @click.native="handleLogout">
              <i class="el-icon-switch-button"></i> 退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </el-dropdown>
      </div>
    </div>
  </header>
</template>

<script>
import { getCurrentUser, logout } from '@/services/api';
import { abnormalAPI } from '@/services/api';

export default {
  name: 'Navbar',
  data() {
    return {
      currentUser: null,
      abnormalBadge: 0,
    };
  },
  computed: {
    isAuth() {
      return !!localStorage.getItem('token');
    },
    roleText() {
      if (!this.currentUser) return '';
      const map = { admin: '管理员', operator: '操作员', viewer: '观察者' };
      return map[this.currentUser.role] || this.currentUser.role;
    },
    roleClass() {
      if (!this.currentUser) return '';
      return 'role-' + this.currentUser.role;
    },
  },
  watch: {
    '$route'() {
      this.currentUser = getCurrentUser();
      this.fetchAbnormalCount();
    },
  },
  created() {
    this.currentUser = getCurrentUser();
    this.fetchAbnormalCount();
  },
  methods: {
    async fetchAbnormalCount() {
      if (!this.isAuth) return;
      try {
        const res = await abnormalAPI.getAll({ per_page: 1 });
        if (res.code === 200) this.abnormalBadge = res.data.total;
      } catch (err) { /* 忽略 */ }
    },
    handleLogout() {
      this.$confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }).then(() => {
        logout();
        this.$router.push('/login');
        this.$message.success('已退出登录');
      }).catch(() => {});
    },
  },
};
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: linear-gradient(135deg, #1a237e, #283593);
  box-shadow: 0 2px 12px rgba(0,0,0,0.15);
  height: 56px;
}
.navbar-inner {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  height: 100%;
  padding: 0 20px;
}
.navbar-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  cursor: pointer;
  margin-right: 40px;
  white-space: nowrap;
}
.navbar-brand i { font-size: 24px; }
.navbar-nav {
  display: flex;
  gap: 4px;
  flex: 1;
}
.nav-item {
  color: rgba(255,255,255,0.75);
  text-decoration: none;
  padding: 8px 18px;
  border-radius: 6px;
  transition: all 0.3s;
  font-size: 14px;
}
.nav-item:hover { color: #fff; background: rgba(255,255,255,0.1); }
.nav-active { color: #fff; background: rgba(255,255,255,0.2); }
.nav-badge {
  display: inline-block;
  background: #f56c6c;
  color: #fff;
  font-size: 11px;
  min-width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: 9px;
  margin-left: 6px;
  padding: 0 5px;
}
.navbar-user { margin-left: auto; }
.user-info {
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  transition: background 0.3s;
}
.user-info:hover { background: rgba(255,255,255,0.1); }
.role-tag {
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
  background: rgba(255,255,255,0.2);
}
</style>
