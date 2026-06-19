# 电梯传感器数据监控系统

基于 **Vue.js + Flask + MySQL** 的电梯传感器数据实时监控平台，支持电梯状态管理、传感器数据采集、异常自动检测与预警、可视化图表展示。

## 功能特性

- 🔐 **JWT 认证** — 登录 / 注册，角色分级（管理员 / 操作员 / 观察者）
- 📊 **仪表盘** — 电梯状态分布饼图、统计卡片、异常电梯预警列表
- 🗄️ **电梯管理** — 电梯 CRUD、状态筛选、搜索、分页
- 📡 **传感器监控** — 每部电梯 4~6 类传感器实时数据，迷你趋势图
- 📈 **数据趋势** — Chart.js 折线图，传感器历史数据可视化
- ⚠️ **异常日志** — 全局异常数据列表、超标标记、按电梯筛选
- 🎨 **Element UI** — 统一 UI 组件，响应式布局，状态标签配色

## 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| **前端框架** | Vue.js | 2.7 |
| **UI 组件** | Element UI | 2.15 |
| **图表** | Chart.js | 4.4 |
| **路由** | Vue Router | 3.6 |
| **HTTP** | Axios | 1.7 |
| **打包** | Webpack | 5.88 |
| **后端框架** | Flask (Python) | 3.1 |
| **ORM** | SQLAlchemy | 3.1 |
| **认证** | PyJWT | 2.10 |
| **数据库** | MySQL | 5.7+ |
| **跨域** | Flask-CORS | 5.0 |

## 项目架构

```
elevator-system/
├── backend/                # Flask RESTful API 后端
│   ├── app.py              # 应用入口
│   ├── models.py           # 数据库 ORM 模型
│   ├── api.py              # 业务接口（CRUD + 统计 + 异常查询）
│   ├── auth.py             # JWT 认证模块
│   └── init.sql            # 建库建表 SQL
├── frontend/               # Vue.js + Webpack 前端
│   ├── src/
│   │   ├── components/     # Vue 组件（6 个页面组件）
│   │   ├── router/         # 路由配置 + 导航守卫
│   │   └── services/       # Axios 封装 + 拦截器
│   └── webpack.config.js
├── postman_collection.json # Postman 测试集合
└── README.md
```

## 快速开始

### 环境要求

- **Python** 3.8+
- **Node.js** 16+
- **MySQL** 5.7+

### 1. 数据库准备

在 MySQL 中执行初始化脚本：

```bash
mysql -u root -p < backend/init.sql
```

该脚本会完成：创建数据库 → 建表（4 张）→ 插入测试数据（3 用户 + 6 部电梯 + 31 个传感器）。

如需自定义数据库连接，修改 `backend/config.py`：

```python
DB_USERNAME = 'root'
DB_PASSWORD = 'your_password'
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'elevator-system'
```

### 2. 启动后端

```bash
cd backend
pip install -r requirements.txt      # 安装依赖
python seed_data.py                  # 生成传感器历史模拟数据（可选）
python app.py                        # 启动 http://localhost:5000
```

验证：浏览器访问 `http://127.0.0.1:5000/api/health`，应返回 `{"code":200,"message":"Elevator Monitor API is running"}`。

### 3. 启动前端

```bash
cd frontend
npm install                          # 安装依赖
npm run dev                          # 启动 http://localhost:8080
```

前端开发服务器自动将 `/api` 请求代理到后端 `localhost:5000`，无需额外配置跨域。

### 4. 登录系统

打开 `http://localhost:8080`，使用以下测试账号登录：

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| `admin` | `admin123` | 管理员 | 全部操作 |
| `operator` | `operator123` | 操作员 | 查看 + 录入数据 |
| `viewer` | `viewer123` | 观察者 | 仅查看 |

也可点击"注册"选项卡自行创建 `viewer` 或 `operator` 角色账号。

## API 接口

所有接口（除认证外）需在 Header 中携带 `Authorization: Bearer <token>`。

### 认证

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/register` | 用户注册 |

### 电梯管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/elevators` | 电梯列表（支持 `?status=&search=`） |
| GET | `/api/elevators/{id}` | 电梯详情（含传感器列表+最新值） |
| POST | `/api/elevators` | 创建电梯 |
| PUT | `/api/elevators/{id}` | 更新电梯 |
| DELETE | `/api/elevators/{id}` | 删除电梯 |

### 传感器

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/elevators/{id}/sensors` | 获取电梯传感器列表 |
| POST | `/api/elevators/{id}/sensors` | 为电梯添加传感器 |
| GET | `/api/sensors/{id}/data` | 传感器历史数据（`?limit=&page=&per_page=`） |
| POST | `/api/sensors/{id}/data` | 录入传感器数值（自动判断异常） |

### 异常数据 & 仪表盘

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/sensors/abnormal` | 全局异常数据（`?page=&per_page=&elevator_id=`） |
| GET | `/api/dashboard/stats` | 仪表盘统计（各状态数量） |
| GET | `/api/elevators/{id}/chart` | 电梯传感器图表数据 |

> 完整测试集合见 `postman_collection.json`，可导入 Postman 使用。

## 数据库设计

### E-R 关系

```
users (用户)
  │
elevators (电梯) ──< sensors (传感器) ──< sensor_data (传感器数据)
```

### 表结构

| 表名 | 字段 | 说明 |
|------|------|------|
| **users** | id, username, password, role, created_at | 用户表，role ∈ {admin, operator, viewer} |
| **elevators** | id, name, location, status, last_maintenance | 电梯表，status ∈ {normal, warning, fault} |
| **sensors** | id, elevator_id, type, max_value, min_value | 传感器表，FK → elevators.id，级联删除 |
| **sensor_data** | id, sensor_id, value, is_abnormal, timestamp | 传感器数据表，FK → sensors.id，级联删除 |

## 页面截图说明

| 页面 | 路由 | 功能 |
|------|------|------|
| **登录/注册** | `/login` | 双模式切换，表单校验，JWT 自动登录 |
| **仪表盘** | `/dashboard` | 6 张统计卡片（可点击跳转）、状态饼图、异常电梯预警列表、全部电梯概览表 |
| **电梯管理** | `/elevators` | 搜索/状态筛选、添加/编辑/删除弹窗、点击行跳转详情 |
| **电梯详情** | `/elevators/:id` | 电梯信息面板、传感器卡片网格（迷你趋势图）、趋势 Tab（Chart.js 折线图）、数据录入弹窗 |
| **异常日志** | `/abnormal` | 全局异常记录表格（行背景变色）、按电梯筛选、分页、超上限/低于下限标记 |

## 构建部署

```bash
# 前端生产构建
cd frontend
npm run build                # 输出到 dist/

# 后端生产部署（使用 gunicorn / waitress）
cd backend
pip install waitress
python -m waitress --host=0.0.0.0 --port=5000 app:create_app
```

## License

MIT License
