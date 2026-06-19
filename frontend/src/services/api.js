import axios from 'axios';
import { Message } from 'element-ui';

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});

// 请求拦截器 - 自动附加Token
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  error => Promise.reject(error)
);

// 响应拦截器 - 统一错误处理
api.interceptors.response.use(
  response => {
    const res = response.data;
    if (res.code === 401) {
      Message.error('认证已过期，请重新登录');
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.hash = '#/login';
      return Promise.reject(new Error(res.message));
    }
    return res;
  },
  error => {
    if (error.response) {
      const status = error.response.status;
      if (status === 401) {
        Message.error('认证已过期，请重新登录');
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.hash = '#/login';
      } else if (status === 500) {
        Message.error('服务器内部错误');
      } else {
        Message.error(error.response.data?.message || '请求失败');
      }
    } else {
      Message.error('网络连接失败，请检查后端服务是否启动');
    }
    return Promise.reject(error);
  }
);

// ==================== 认证 API ====================
export const authAPI = {
  login(username, password) {
    return api.post('/auth/login', { username, password });
  },
  register(username, password, role) {
    return api.post('/auth/register', { username, password, role });
  },
};

// ==================== 电梯 API ====================
export const elevatorAPI = {
  getAll(params = {}) {
    return api.get('/elevators', { params });
  },
  getById(id) {
    return api.get(`/elevators/${id}`);
  },
  create(data) {
    return api.post('/elevators', data);
  },
  update(id, data) {
    return api.put(`/elevators/${id}`, data);
  },
  delete(id) {
    return api.delete(`/elevators/${id}`);
  },
};

// ==================== 传感器 API ====================
export const sensorAPI = {
  getByElevator(elevatorId) {
    return api.get(`/elevators/${elevatorId}/sensors`);
  },
  create(elevatorId, data) {
    return api.post(`/elevators/${elevatorId}/sensors`, data);
  },
  getData(sensorId, params = {}) {
    return api.get(`/sensors/${sensorId}/data`, { params });
  },
  addData(sensorId, data) {
    return api.post(`/sensors/${sensorId}/data`, data);
  },
};

// ==================== 异常数据 API ====================
export const abnormalAPI = {
  getAll(params = {}) {
    return api.get('/sensors/abnormal', { params });
  },
};

// ==================== 仪表盘 API ====================
export const dashboardAPI = {
  getStats() {
    return api.get('/dashboard/stats');
  },
  getChartData(elevatorId) {
    return api.get(`/elevators/${elevatorId}/chart`);
  },
};

// ==================== 工具函数 ====================
export function isLoggedIn() {
  return !!localStorage.getItem('token');
}

export function getCurrentUser() {
  const user = localStorage.getItem('user');
  return user ? JSON.parse(user) : null;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

export default api;
