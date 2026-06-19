<template>
  <div class="dashboard">
    <h2 class="page-title"><i class="el-icon-data-line"></i> 系统仪表盘</h2>

    <!-- 统计卡片 -->
    <div class="stat-cards">
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/elevators')">
            <div class="stat-icon total"><i class="el-icon-s-platform"></i></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_elevators }}</div>
              <div class="stat-label">电梯总数</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/elevators?status=normal')">
            <div class="stat-icon normal"><i class="el-icon-circle-check"></i></div>
            <div class="stat-info">
              <div class="stat-value green">{{ stats.normal_count }}</div>
              <div class="stat-label">正常运行</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/elevators?status=warning')">
            <div class="stat-icon warning"><i class="el-icon-warning"></i></div>
            <div class="stat-info">
              <div class="stat-value orange">{{ stats.warning_count }}</div>
              <div class="stat-label">预警状态</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/elevators?status=fault')">
            <div class="stat-icon fault"><i class="el-icon-circle-close"></i></div>
            <div class="stat-info">
              <div class="stat-value red">{{ stats.fault_count }}</div>
              <div class="stat-label">故障状态</div>
            </div>
          </div>
        </el-col>
      </el-row>
      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/elevators')">
            <div class="stat-icon info"><i class="el-icon-odometer"></i></div>
            <div class="stat-info">
              <div class="stat-value blue">{{ stats.total_sensors }}</div>
              <div class="stat-label">传感器总数</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" @click="$router.push('/abnormal')">
            <div class="stat-icon danger"><i class="el-icon-bell"></i></div>
            <div class="stat-info">
              <div class="stat-value red">{{ stats.abnormal_data_count }}</div>
              <div class="stat-label">异常数据</div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 状态分布图表 + 电梯列表 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <div class="panel">
          <h3 class="panel-title">电梯状态分布</h3>
          <div class="chart-container">
            <canvas ref="statusChart"></canvas>
          </div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="panel">
          <h3 class="panel-title">
            异常电梯预警
            <el-button type="text" size="small" @click="$router.push('/elevators')" style="float:right;">
              查看全部 <i class="el-icon-arrow-right"></i>
            </el-button>
          </h3>
          <div v-if="abnormalElevators.length === 0" class="empty-state">
            <i class="el-icon-success" style="font-size: 48px; color: #67c23a;"></i>
            <p>所有电梯运行正常</p>
          </div>
          <div v-else>
            <div v-for="elev in abnormalElevators" :key="elev.id"
                 class="abnormal-item" @click="$router.push(`/elevators/${elev.id}`)">
              <el-tag :type="elev.status === 'fault' ? 'danger' : 'warning'" size="small">
                {{ elev.status === 'fault' ? '故障' : '预警' }}
              </el-tag>
              <span class="abnormal-name">{{ elev.name }}</span>
              <span class="abnormal-location">{{ elev.location }}</span>
              <span class="abnormal-count">异常: {{ elev.abnormal_count }}条</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 电梯状态概览表 -->
    <div class="panel" style="margin-top: 20px;">
      <h3 class="panel-title">
        全部电梯概览
        <el-button type="text" size="small" @click="$router.push('/elevators')" style="float:right;">
          管理电梯 <i class="el-icon-arrow-right"></i>
        </el-button>
      </h3>
      <el-table :data="elevators" stripe style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="编号" width="60"></el-table-column>
        <el-table-column prop="name" label="电梯名称" min-width="140"></el-table-column>
        <el-table-column prop="location" label="位置" min-width="160"></el-table-column>
        <el-table-column label="状态" width="100">
          <template slot-scope="scope">
            <el-tag :type="statusType(scope.row.status)" size="small">
              {{ statusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sensor_count" label="传感器数" width="90"></el-table-column>
        <el-table-column prop="abnormal_count" label="异常数据" width="90">
          <template slot-scope="scope">
            <span :class="{ 'red-text': scope.row.abnormal_count > 0 }">
              {{ scope.row.abnormal_count }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="last_maintenance" label="上次维护" width="110"></el-table-column>
        <el-table-column label="操作" width="80">
          <template slot-scope="scope">
            <el-button type="text" size="small" @click="$router.push(`/elevators/${scope.row.id}`)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script>
import { dashboardAPI, elevatorAPI } from '@/services/api';
import Chart from 'chart.js/auto';

export default {
  name: 'Dashboard',
  data() {
    return {
      stats: {
        total_elevators: 0,
        normal_count: 0,
        warning_count: 0,
        fault_count: 0,
        total_sensors: 0,
        abnormal_data_count: 0,
      },
      elevators: [],
      loading: false,
      statusChart: null,
    };
  },
  computed: {
    abnormalElevators() {
      return this.elevators.filter(e => e.abnormal_count > 0 || e.status !== 'normal');
    },
  },
  mounted() {
    this.loadData();
  },
  beforeDestroy() {
    if (this.statusChart) this.statusChart.destroy();
  },
  methods: {
    async loadData() {
      this.loading = true;
      try {
        const [statsRes, elevatorsRes] = await Promise.all([
          dashboardAPI.getStats(),
          elevatorAPI.getAll(),
        ]);
        if (statsRes.code === 200) this.stats = statsRes.data;
        if (elevatorsRes.code === 200) this.elevators = elevatorsRes.data;
        this.$nextTick(() => this.renderStatusChart());
      } catch (err) {
        console.error('加载仪表盘数据失败:', err);
      } finally {
        this.loading = false;
      }
    },
    renderStatusChart() {
      if (this.statusChart) this.statusChart.destroy();
      const ctx = this.$refs.statusChart;
      if (!ctx) return;
      this.statusChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['正常运行', '预警状态', '故障状态'],
          datasets: [{
            data: [this.stats.normal_count, this.stats.warning_count, this.stats.fault_count],
            backgroundColor: ['#67c23a', '#e6a23c', '#f56c6c'],
            borderWidth: 2,
            borderColor: '#fff',
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { padding: 20, usePointStyle: true } },
          },
        },
      });
    },
    statusType(status) {
      const map = { normal: 'success', warning: 'warning', fault: 'danger' };
      return map[status] || 'info';
    },
    statusText(status) {
      const map = { normal: '正常', warning: '预警', fault: '故障' };
      return map[status] || status;
    },
  },
};
</script>

<style scoped>
.dashboard { padding: 0 10px; }
.page-title { font-size: 22px; color: #303133; margin-bottom: 20px; }
.page-title i { margin-right: 8px; color: #1a237e; }
.stat-cards { margin-bottom: 10px; }
.stat-card {
  display: flex; align-items: center; gap: 16px;
  background: #fff; border-radius: 10px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  cursor: pointer; transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 4px 20px rgba(0,0,0,0.1); }
.stat-icon {
  width: 56px; height: 56px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 28px; color: #fff;
}
.stat-icon.total { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-icon.normal { background: linear-gradient(135deg, #43e97b, #38f9d7); }
.stat-icon.warning { background: linear-gradient(135deg, #f6d365, #fda085); }
.stat-icon.fault { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-icon.info { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.stat-icon.danger { background: linear-gradient(135deg, #fa709a, #fee140); }
.stat-value { font-size: 28px; font-weight: bold; color: #303133; }
.stat-value.green { color: #67c23a; }
.stat-value.orange { color: #e6a23c; }
.stat-value.red { color: #f56c6c; }
.stat-value.blue { color: #409eff; }
.stat-label { font-size: 13px; color: #909399; margin-top: 4px; }
.panel {
  background: #fff; border-radius: 10px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.panel-title { font-size: 16px; color: #303133; margin-bottom: 16px; border-bottom: 1px solid #f0f0f0; padding-bottom: 12px; }
.chart-container { height: 280px; }
.empty-state { text-align: center; padding: 40px 0; color: #909399; }
.abnormal-item {
  display: flex; align-items: center; gap: 10px;
  padding: 12px 16px; border-radius: 8px; cursor: pointer;
  transition: background 0.2s; border: 1px solid #f0f0f0; margin-bottom: 8px;
}
.abnormal-item:hover { background: #fafafa; }
.abnormal-name { font-weight: 500; flex: 1; }
.abnormal-location { color: #909399; font-size: 13px; }
.abnormal-count { color: #f56c6c; font-size: 13px; }
.red-text { color: #f56c6c; font-weight: bold; }
</style>
