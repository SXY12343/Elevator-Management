<template>
  <div class="elevator-detail" v-loading="loading">
    <!-- 面包屑导航 -->
    <el-breadcrumb separator="/" style="margin-bottom: 16px;">
      <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item :to="{ path: '/elevators' }">电梯管理</el-breadcrumb-item>
      <el-breadcrumb-item>{{ elevator.name || '电梯详情' }}</el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 电梯基本信息 -->
    <div class="info-panel" v-if="elevator.id">
      <div class="info-header">
        <div>
          <h2>{{ elevator.name }}</h2>
          <p>{{ elevator.location }}</p>
        </div>
        <div>
          <el-tag :type="statusType(elevator.status)" size="medium">
            {{ statusText(elevator.status) }}
          </el-tag>
        </div>
      </div>
      <el-row :gutter="20" style="margin-top: 16px;">
        <el-col :span="6">
          <div class="info-item">
            <span class="info-label">电梯编号</span>
            <span class="info-value">#{{ elevator.id }}</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="info-item">
            <span class="info-label">传感器数量</span>
            <span class="info-value">{{ sensors.length }} 个</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="info-item">
            <span class="info-label">上次维护</span>
            <span class="info-value">{{ elevator.last_maintenance || '无记录' }}</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="info-item">
            <span class="info-label">异常数据量</span>
            <span class="info-value red">{{ totalAbnormal }}</span>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- Tab切换 -->
    <el-tabs v-model="activeTab" type="card" style="margin-top: 20px;">
      <!-- Tab 1: 传感器实时数据 -->
      <el-tab-pane label="传感器监控" name="sensors">
        <div class="sensor-grid">
          <div class="sensor-card" v-for="sensor in sensors" :key="sensor.id"
               :class="{ 'sensor-abnormal': sensor.latest_is_abnormal }"
               @click="viewSensorHistory(sensor)">
            <div class="sensor-card-header">
              <span class="sensor-type">{{ sensorTypeText(sensor.type) }}</span>
              <el-tag :type="sensor.latest_is_abnormal ? 'danger' : 'success'" size="mini">
                {{ sensor.latest_is_abnormal ? '异常' : '正常' }}
              </el-tag>
            </div>
            <div class="sensor-value">
              <span class="value-num" :class="{ 'value-abnormal': sensor.latest_is_abnormal }">
                {{ sensor.latest_value !== undefined ? sensor.latest_value : '--' }}
              </span>
              <span class="value-unit">{{ sensorUnit(sensor.type) }}</span>
            </div>
            <div class="sensor-range">
              范围: {{ sensor.min_value }} ~ {{ sensor.max_value }} {{ sensorUnit(sensor.type) }}
            </div>
            <div class="sensor-time" v-if="sensor.latest_timestamp">
              {{ sensor.latest_timestamp }}
            </div>
            <div class="sensor-actions">
              <el-button type="primary" size="mini" plain @click.stop="showDataInputDialog(sensor)">
                录入数据
              </el-button>
              <el-button type="info" size="mini" plain @click.stop="viewSensorHistory(sensor)">
                历史数据
              </el-button>
            </div>
            <!-- 迷你趋势图 -->
            <div class="mini-chart" v-if="sensorChartData[sensor.id]">
              <canvas :ref="`miniChart_${sensor.id}`" style="width:100%;height:60px;"></canvas>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <!-- Tab 2: 数据趋势图 -->
      <el-tab-pane label="数据趋势" name="chart">
        <div class="panel">
          <div class="chart-controls">
            <el-select v-model="chartSensorId" placeholder="选择传感器" style="width: 250px;"
                       @change="renderTrendChart">
              <el-option v-for="s in sensors" :key="s.id"
                         :label="sensorTypeText(s.type) + ' (ID:' + s.id + ')'"
                         :value="s.id"></el-option>
            </el-select>
            <el-button type="primary" size="small" icon="el-icon-refresh"
                       @click="renderTrendChart" style="margin-left: 12px;">刷新图表</el-button>
          </div>
          <div class="chart-area">
            <canvas ref="trendChart" style="width:100%;height:350px;"></canvas>
          </div>
          <div v-if="!chartSensorId" class="chart-placeholder">
            <i class="el-icon-data-line" style="font-size:64px;color:#dcdfe6;"></i>
            <p>请选择一个传感器查看趋势图</p>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 传感器历史数据弹窗 -->
    <el-dialog :title="'传感器数据 - ' + historySensorType" :visible.sync="historyVisible"
               width="700px" :close-on-click-modal="false">
      <el-table :data="historyData" stripe max-height="400" v-loading="historyLoading">
        <el-table-column prop="id" label="编号" width="60"></el-table-column>
        <el-table-column prop="value" label="数值" width="100">
          <template slot-scope="scope">
            <span :class="{ 'red-text': scope.row.is_abnormal }">
              {{ scope.row.value }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template slot-scope="scope">
            <el-tag :type="scope.row.is_abnormal ? 'danger' : 'success'" size="mini">
              {{ scope.row.is_abnormal ? '异常' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="timestamp" label="时间" min-width="160"></el-table-column>
      </el-table>
      <div slot="footer">
        <el-button @click="historyVisible = false">关闭</el-button>
      </div>
    </el-dialog>

    <!-- 录入传感器数据弹窗 -->
    <el-dialog title="录入传感器数据" :visible.sync="dataInputVisible" width="400px"
               :close-on-click-modal="false">
      <el-form ref="dataInputForm" :model="dataInputForm" :rules="dataInputRules" label-width="80px">
        <el-form-item label="传感器">
          <span>{{ dataInputSensorType }}</span>
        </el-form-item>
        <el-form-item label="数值" prop="value">
          <el-input-number v-model="dataInputForm.value" :precision="2" :step="0.1"
                           style="width:100%;"></el-input-number>
        </el-form-item>
        <el-form-item label="异常标记" prop="is_abnormal">
          <el-switch v-model="dataInputForm.is_abnormal" active-text="异常" inactive-text="正常"></el-switch>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="dataInputVisible = false">取消</el-button>
        <el-button type="primary" :loading="dataSubmitting" @click="submitSensorData">提交</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { elevatorAPI, sensorAPI } from '@/services/api';
import Chart from 'chart.js/auto';

export default {
  name: 'ElevatorDetail',
  props: {
    id: { type: String, required: true },
  },
  data() {
    return {
      elevator: {},
      sensors: [],
      loading: false,
      activeTab: 'sensors',
      // 历史数据弹窗
      historyVisible: false,
      historyData: [],
      historyLoading: false,
      historySensorType: '',
      // 趋势图
      chartSensorId: null,
      trendChart: null,
      miniCharts: {},
      sensorChartData: {},
      // 数据录入
      dataInputVisible: false,
      dataInputSensorId: null,
      dataInputSensorType: '',
      dataSubmitting: false,
      dataInputForm: { value: 0, is_abnormal: false },
      dataInputRules: {
        value: [{ required: true, message: '请输入数值', trigger: 'blur' }],
      },
    };
  },
  computed: {
    totalAbnormal() {
      let count = 0;
      this.sensors.forEach(s => {
        if (s.latest_is_abnormal) count++;
      });
      return count;
    },
  },
  mounted() {
    this.loadData();
  },
  beforeDestroy() {
    if (this.trendChart) this.trendChart.destroy();
    Object.values(this.miniCharts).forEach(c => c.destroy());
  },
  methods: {
    async loadData() {
      this.loading = true;
      try {
        const res = await elevatorAPI.getById(Number(this.id));
        if (res.code === 200) {
          this.elevator = res.data;
          this.sensors = res.data.sensors || [];
          // 加载每个传感器的最近数据用于迷你图
          await this.loadMiniChartData();
        } else {
          this.$message.error(res.message || '获取电梯信息失败');
        }
      } catch (err) {
        console.error('加载电梯详情失败:', err);
      } finally {
        this.loading = false;
      }
    },
    async loadMiniChartData() {
      for (const sensor of this.sensors) {
        try {
          const res = await sensorAPI.getData(sensor.id, { limit: 60 });
          if (res.code === 200) {
            this.sensorChartData[sensor.id] = res.data.records;
            this.$nextTick(() => this.renderMiniChart(sensor.id));
          }
        } catch (err) {
          console.error(`加载传感器${sensor.id}数据失败:`, err);
        }
      }
    },
    renderMiniChart(sensorId) {
      const canvas = this.$refs[`miniChart_${sensorId}`];
      if (!canvas || !canvas[0]) return;
      const data = this.sensorChartData[sensorId] || [];
      if (this.miniCharts[sensorId]) this.miniCharts[sensorId].destroy();
      const labels = data.map(d => {
        const t = new Date(d.timestamp);
        return t.getHours() + ':' + String(t.getMinutes()).padStart(2,'0');
      });
      const values = data.map(d => d.value);
      const sensor = this.sensors.find(s => s.id === sensorId);
      const max = sensor ? sensor.max_value : 100;
      const min = sensor ? sensor.min_value : 0;

      this.miniCharts[sensorId] = new Chart(canvas[0], {
        type: 'line',
        data: {
          labels,
          datasets: [{
            data: values,
            borderColor: '#409eff',
            borderWidth: 1.5,
            fill: true,
            backgroundColor: 'rgba(64, 158, 255, 0.1)',
            pointRadius: 0,
            tension: 0.3,
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          animation: false,
          plugins: { legend: { display: false }, tooltip: { enabled: false } },
          scales: {
            x: { display: false },
            y: { display: false, min, max },
          },
        },
      });
    },
    async viewSensorHistory(sensor) {
      this.historySensorType = this.sensorTypeText(sensor.type) + ` (ID: ${sensor.id})`;
      this.historyVisible = true;
      this.historyLoading = true;
      try {
        const res = await sensorAPI.getData(sensor.id, { limit: 100 });
        if (res.code === 200) {
          this.historyData = res.data.records || [];
        }
      } catch (err) {
        console.error('加载传感器历史数据失败:', err);
      } finally {
        this.historyLoading = false;
      }
    },
    async renderTrendChart() {
      if (!this.chartSensorId) return;
      const res = await sensorAPI.getData(this.chartSensorId, { limit: 200 });
      if (res.code !== 200) return;
      const records = res.data.records || [];
      const labels = records.map(d => {
        const t = new Date(d.timestamp);
        return `${t.getMonth()+1}/${t.getDate()} ${t.getHours()}:${String(t.getMinutes()).padStart(2,'0')}`;
      });
      const values = records.map(d => d.value);

      if (this.trendChart) this.trendChart.destroy();
      const ctx = this.$refs.trendChart;
      if (!ctx) return;

      const sensor = this.sensors.find(s => s.id === this.chartSensorId);
      this.trendChart = new Chart(ctx, {
        type: 'line',
        data: {
          labels,
          datasets: [{
            label: this.sensorTypeText(sensor ? sensor.type : ''),
            data: values,
            borderColor: '#409eff',
            backgroundColor: 'rgba(64, 158, 255, 0.1)',
            borderWidth: 2,
            fill: true,
            pointRadius: 1,
            tension: 0.3,
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { position: 'top' } },
          scales: {
            x: { display: true, title: { display: true, text: '时间' } },
            y: { title: { display: true, text: '数值' } },
          },
        },
      });
    },
    showDataInputDialog(sensor) {
      this.dataInputSensorId = sensor.id;
      this.dataInputSensorType = this.sensorTypeText(sensor.type) + ` (范围: ${sensor.min_value}~${sensor.max_value})`;
      this.dataInputForm = { value: 0, is_abnormal: false };
      this.dataInputVisible = true;
    },
    async submitSensorData() {
      this.$refs.dataInputForm.validate(async valid => {
        if (!valid) return;
        this.dataSubmitting = true;
        try {
          const res = await sensorAPI.addData(this.dataInputSensorId, this.dataInputForm);
          if (res.code === 201) {
            this.$message.success('数据录入成功');
            this.dataInputVisible = false;
            // 刷新数据
            await this.loadData();
            if (this.chartSensorId === this.dataInputSensorId) {
              this.renderTrendChart();
            }
          }
        } catch (err) {
          console.error('数据录入失败:', err);
        } finally {
          this.dataSubmitting = false;
        }
      });
    },
    sensorTypeText(type) {
      const map = {
        temperature: '温度传感器',
        speed: '速度传感器',
        vibration: '振动传感器',
        load_weight: '载重传感器',
        door_sensor: '门状态传感器',
        power_current: '电流传感器',
      };
      return map[type] || type;
    },
    sensorUnit(type) {
      const map = {
        temperature: '°C',
        speed: 'm/s',
        vibration: 'mm/s',
        load_weight: 'kg',
        door_sensor: '',
        power_current: 'A',
      };
      return map[type] || '';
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
.elevator-detail { padding: 0 10px; }
.info-panel {
  background: linear-gradient(135deg, #1a237e, #283593);
  color: #fff;
  border-radius: 12px;
  padding: 24px 28px;
}
.info-header { display: flex; justify-content: space-between; align-items: flex-start; }
.info-header h2 { font-size: 24px; margin: 0 0 6px; }
.info-header p { color: rgba(255,255,255,0.7); font-size: 14px; margin: 0; }
.info-item { padding: 10px 0; }
.info-label { display: block; color: rgba(255,255,255,0.6); font-size: 12px; margin-bottom: 4px; }
.info-value { font-size: 16px; font-weight: 500; }
.info-value.red { color: #ff6b6b; }
.panel {
  background: #fff; border-radius: 10px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06); position: relative;
}
.chart-controls { display: flex; align-items: center; margin-bottom: 16px; }
.chart-area { height: 380px; }
.chart-placeholder { text-align: center; padding: 60px 0; color: #909399; position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); }
.sensor-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.sensor-card {
  background: #fff; border-radius: 10px; padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 2px solid transparent;
  transition: all 0.3s; cursor: pointer;
}
.sensor-card:hover { border-color: #409eff; transform: translateY(-2px); box-shadow: 0 4px 16px rgba(0,0,0,0.1); }
.sensor-card.sensor-abnormal { border-color: #f56c6c; background: #fef0f0; }
.sensor-card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.sensor-type { font-weight: 500; color: #303133; }
.sensor-value { margin: 12px 0; }
.value-num { font-size: 32px; font-weight: bold; color: #303133; }
.value-num.value-abnormal { color: #f56c6c; }
.value-unit { font-size: 14px; color: #909399; margin-left: 4px; }
.sensor-range { font-size: 12px; color: #909399; margin-bottom: 4px; }
.sensor-time { font-size: 11px; color: #c0c4cc; margin-bottom: 10px; }
.sensor-actions { display: flex; gap: 8px; margin-top: 8px; }
.mini-chart { height: 60px; margin-top: 8px; }
.red-text { color: #f56c6c; font-weight: bold; }
</style>
