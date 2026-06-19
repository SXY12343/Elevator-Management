import Vue from 'vue';
import VueRouter from 'vue-router';
import { isLoggedIn } from '@/services/api';

Vue.use(VueRouter);

const routes = [
  {
    path: '/',
    redirect: '/dashboard',
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/components/Login.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/components/Dashboard.vue'),
    meta: { title: '仪表盘', requireAuth: true },
  },
  {
    path: '/elevators',
    name: 'ElevatorList',
    component: () => import('@/components/ElevatorList.vue'),
    meta: { title: '电梯管理', requireAuth: true },
  },
  {
    path: '/elevators/:id',
    name: 'ElevatorDetail',
    component: () => import('@/components/ElevatorDetail.vue'),
    meta: { title: '电梯详情', requireAuth: true },
    props: true,
  },
  {
    path: '/abnormal',
    name: 'AbnormalLog',
    component: () => import('@/components/AbnormalLog.vue'),
    meta: { title: '异常数据日志', requireAuth: true },
  },
];

const router = new VueRouter({
  mode: 'hash',
  routes,
});

// 路由守卫 - 认证检查
router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 电梯监控系统` : '电梯监控系统';

  if (to.meta.requireAuth && !isLoggedIn()) {
    next({ name: 'Login', query: { redirect: to.fullPath } });
  } else if (to.name === 'Login' && isLoggedIn()) {
    next({ name: 'Dashboard' });
  } else {
    next();
  }
});

export default router;
