<template>
  <div class="elevator-list">
    <div class="page-header">
      <h2 class="page-title"><i class="el-icon-s-platform"></i> 电梯管理</h2>
      <el-button type="primary" icon="el-icon-plus" @click="showCreateDialog">添加电梯</el-button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-input v-model="search" placeholder="搜索电梯名称或位置" prefix-icon="el-icon-search"
                clearable style="width: 300px;" @clear="loadData" @keyup.enter.native="loadData">
      </el-input>
      <el-select v-model="statusFilter" placeholder="状态筛选" clearable style="width: 150px; margin-left: 12px;"
                 @change="loadData" @clear="loadData">
        <el-option label="正常" value="normal"></el-option>
        <el-option label="预警" value="warning"></el-option>
        <el-option label="故障" value="fault"></el-option>
      </el-select>
      <el-button icon="el-icon-search" @click="loadData" style="margin-left: 12px;">搜索</el-button>
      <el-button icon="el-icon-refresh" @click="loadData">刷新</el-button>
    </div>

    <!-- 电梯列表 -->
    <div class="panel">
      <el-table :data="elevators" stripe style="width: 100%" v-loading="loading"
                @row-click="goDetail" :row-style="{cursor:'pointer'}">
        <el-table-column prop="id" label="编号" width="60"></el-table-column>
        <el-table-column prop="name" label="电梯名称" min-width="150">
          <template slot-scope="scope">
            <span style="color:#409eff; font-weight:500;">{{ scope.row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" min-width="180"></el-table-column>
        <el-table-column label="状态" width="100">
          <template slot-scope="scope">
            <el-tag :type="statusType(scope.row.status)" size="small">
              {{ statusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sensor_count" label="传感器数" width="90"></el-table-column>
        <el-table-column label="异常数据" width="90">
          <template slot-scope="scope">
            <span :class="{ 'red-text': scope.row.abnormal_count > 0 }">
              {{ scope.row.abnormal_count }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="last_maintenance" label="上次维护" width="120"></el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template slot-scope="scope">
            <el-button type="text" size="small" icon="el-icon-view"
                       @click.stop="$router.push(`/elevators/${scope.row.id}`)">详情</el-button>
            <el-button type="text" size="small" icon="el-icon-edit"
                       @click.stop="showEditDialog(scope.row)">编辑</el-button>
            <el-popconfirm title="确定删除此电梯吗？" confirmButtonText="确定"
                           cancelButtonText="取消" @confirm="handleDelete(scope.row.id)">
              <el-button slot="reference" type="text" size="small"
                         icon="el-icon-delete" style="color:#f56c6c;" @click.stop>删除</el-button>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="elevators.length === 0 && !loading" class="empty-state">
        <i class="el-icon-info" style="font-size:48px;color:#dcdfe6;"></i>
        <p>暂无电梯数据</p>
      </div>
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog :title="dialogTitle" :visible.sync="dialogVisible" width="480px" :close-on-click-modal="false">
      <el-form ref="elevatorForm" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="电梯名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入电梯名称"></el-input>
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="form.location" placeholder="请输入电梯位置"></el-input>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" style="width:100%;">
            <el-option label="正常" value="normal"></el-option>
            <el-option label="预警" value="warning"></el-option>
            <el-option label="故障" value="fault"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="上次维护" prop="last_maintenance">
          <el-date-picker v-model="form.last_maintenance" type="date" placeholder="选择日期"
                          value-format="yyyy-MM-dd" style="width:100%;"></el-date-picker>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { elevatorAPI } from '@/services/api';

export default {
  name: 'ElevatorList',
  data() {
    return {
      elevators: [],
      loading: false,
      search: '',
      statusFilter: '',
      dialogVisible: false,
      dialogMode: 'create', // create | edit
      editingId: null,
      saving: false,
      form: { name: '', location: '', status: 'normal', last_maintenance: '' },
      rules: {
        name: [{ required: true, message: '请输入电梯名称', trigger: 'blur' }],
        location: [{ required: true, message: '请输入电梯位置', trigger: 'blur' }],
        status: [{ required: true, message: '请选择状态', trigger: 'change' }],
      },
    };
  },
  computed: {
    dialogTitle() {
      return this.dialogMode === 'create' ? '添加电梯' : '编辑电梯';
    },
  },
  created() {
    // 从URL参数读取筛选条件
    if (this.$route.query.status) this.statusFilter = this.$route.query.status;
    this.loadData();
  },
  methods: {
    async loadData() {
      this.loading = true;
      try {
        const params = {};
        if (this.statusFilter) params.status = this.statusFilter;
        if (this.search) params.search = this.search;
        const res = await elevatorAPI.getAll(params);
        if (res.code === 200) this.elevators = res.data;
      } catch (err) {
        console.error('加载电梯列表失败:', err);
      } finally {
        this.loading = false;
      }
    },
    goDetail(row) {
      this.$router.push(`/elevators/${row.id}`);
    },
    showCreateDialog() {
      this.dialogMode = 'create';
      this.editingId = null;
      this.form = { name: '', location: '', status: 'normal', last_maintenance: '' };
      this.dialogVisible = true;
      this.$nextTick(() => this.$refs.elevatorForm && this.$refs.elevatorForm.clearValidate());
    },
    showEditDialog(row) {
      this.dialogMode = 'edit';
      this.editingId = row.id;
      this.form = {
        name: row.name,
        location: row.location,
        status: row.status,
        last_maintenance: row.last_maintenance || '',
      };
      this.dialogVisible = true;
      this.$nextTick(() => this.$refs.elevatorForm && this.$refs.elevatorForm.clearValidate());
    },
    handleSave() {
      this.$refs.elevatorForm.validate(async valid => {
        if (!valid) return;
        this.saving = true;
        try {
          let res;
          if (this.dialogMode === 'create') {
            res = await elevatorAPI.create(this.form);
          } else {
            res = await elevatorAPI.update(this.editingId, this.form);
          }
          if (res.code === 200 || res.code === 201) {
            this.$message.success(this.dialogMode === 'create' ? '添加成功' : '更新成功');
            this.dialogVisible = false;
            this.loadData();
          }
        } catch (err) {
          console.error('保存失败:', err);
        } finally {
          this.saving = false;
        }
      });
    },
    async handleDelete(id) {
      try {
        const res = await elevatorAPI.delete(id);
        if (res.code === 200) {
          this.$message.success('删除成功');
          this.loadData();
        }
      } catch (err) {
        console.error('删除失败:', err);
      }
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
.elevator-list { padding: 0 10px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.page-title { font-size: 22px; color: #303133; margin: 0; }
.page-title i { margin-right: 8px; color: #1a237e; }
.filter-bar { display: flex; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 8px; }
.panel {
  background: #fff; border-radius: 10px; padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.empty-state { text-align: center; padding: 60px 0; color: #909399; }
.red-text { color: #f56c6c; font-weight: bold; }
</style>
