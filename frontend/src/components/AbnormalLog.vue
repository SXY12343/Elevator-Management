<template>
  <div class="abnormal-log">
    <div class="page-header">
      <h2 class="page-title"><i class="el-icon-bell"></i> 异常数据日志</h2>
      <el-button icon="el-icon-refresh" @click="loadData">刷新</el-button>
    </div>

    <!-- 统计条 -->
    <div class="summary-bar">
      <span>共 <b>{{ total }}</b> 条异常记录</span>
      <el-select v-model="filterElevator" placeholder="按电梯筛选" clearable
                 @change="loadData" style="width:200px; margin-left:16px;">
        <el-option v-for="e in elevators" :key="e.id"
                   :label="e.name" :value="e.id"></el-option>
      </el-select>
    </div>

    <!-- 异常数据表格 -->
    <div class="panel">
      <el-table :data="records" stripe style="width:100%" v-loading="loading"
                :row-class-name="tableRowClassName">
        <el-table-column prop="id" label="编号" width="70"></el-table-column>
        <el-table-column label="电梯" min-width="140">
          <template slot-scope="scope">
            <el-button type="text" size="small"
                       @click="$router.push(`/elevators/${scope.row.elevator_id}`)">
              {{ scope.row.elevator_name }}
            </el-button>
          </template>
        </el-table-column>
        <el-table-column label="传感器类型" width="140">
          <template slot-scope="scope">
            {{ sensorTypeText(scope.row.sensor_type) }}
          </template>
        </el-table-column>
        <el-table-column label="异常值" width="120">
          <template slot-scope="scope">
            <span class="abnormal-value">
              {{ scope.row.value }}
              <span class="normal-range">
                (正常: {{ scope.row.sensor_min }}~{{ scope.row.sensor_max }})
              </span>
            </span>
          </template>
        </el-table-column>
        <el-table-column label="超标情况" width="100">
          <template slot-scope="scope">
            <el-tag v-if="scope.row.value > scope.row.sensor_max"
                    type="danger" size="mini">超上限</el-tag>
            <el-tag v-else-if="scope.row.value < scope.row.sensor_min"
                    type="warning" size="mini">低于下限</el-tag>
            <el-tag v-else type="info" size="mini">标记异常</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="记录时间" width="170">
          <template slot-scope="scope">{{ scope.row.timestamp }}</template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template slot-scope="scope">
            <el-button type="text" size="small"
                       @click="$router.push(`/elevators/${scope.row.elevator_id}`)">
              查看电梯
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrap" v-if="total > perPage">
        <el-pagination background layout="prev, pager, next, total"
                       :total="total" :page-size="perPage"
                       :current-page.sync="currentPage"
                       @current-change="loadData">
        </el-pagination>
      </div>

      <div v-if="records.length === 0 && !loading" class="empty-state">
        <i class="el-icon-success" style="font-size:48px;color:#67c23a;"></i>
        <p>暂无异常数据，系统运行正常</p>
      </div>
    </div>
  </div>
</template>

<script>
import { abnormalAPI, elevatorAPI } from '@/services/api';

export default {
  name: 'AbnormalLog',
  data() {
    return {
      records: [],
      elevators: [],
      loading: false,
      total: 0,
      currentPage: 1,
      perPage: 20,
      filterElevator: null,
    };
  },
  mounted() {
    this.loadElevators();
    this.loadData();
  },
  methods: {
    async loadElevators() {
      try {
        const res = await elevatorAPI.getAll();
        if (res.code === 200) this.elevators = res.data;
      } catch (err) { console.error('加载电梯列表失败:', err); }
    },
    async loadData() {
      this.loading = true;
      try {
        const params = { page: this.currentPage, per_page: this.perPage };
        if (this.filterElevator) params.elevator_id = this.filterElevator;
        const res = await abnormalAPI.getAll(params);
        if (res.code === 200) {
          this.records = res.data.records;
          this.total = res.data.total;
        }
      } catch (err) {
        console.error('加载异常数据失败:', err);
      } finally {
        this.loading = false;
      }
    },
    tableRowClassName({ row }) {
      if (row.value > row.sensor_max) return 'row-danger';
      if (row.value < row.sensor_min) return 'row-warning';
      return '';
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
  },
};
</script>

<style scoped>
.abnormal-log { padding: 0 10px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.page-title { font-size: 22px; color: #303133; margin: 0; }
.page-title i { margin-right: 8px; color: #e6a23c; }
.summary-bar { display: flex; align-items: center; margin-bottom: 16px; color: #606266; font-size: 14px; }
.summary-bar b { color: #f56c6c; font-size: 18px; margin: 0 4px; }
.panel {
  background: #fff; border-radius: 10px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.abnormal-value { color: #f56c6c; font-weight: bold; }
.normal-range { color: #909399; font-size: 12px; font-weight: normal; margin-left: 6px; }
.pagination-wrap { margin-top: 20px; text-align: center; }
.empty-state { text-align: center; padding: 60px 0; color: #909399; }
::v-deep .row-danger td { background: #fef0f0 !important; }
::v-deep .row-warning td { background: #fdf6ec !important; }
</style>
