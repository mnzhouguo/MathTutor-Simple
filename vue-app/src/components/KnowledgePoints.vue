<template>
  <div class="knowledge-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1 class="page-title">七年级数学压轴题核心知识点</h1>
          <p class="page-subtitle">系统性掌握核心考点，提升解题能力</p>
        </div>
        <div class="header-actions">
          <el-button
            type="primary"
            :icon="Plus"
            @click="showAddDialog"
            class="action-btn"
          >
            添加知识点
          </el-button>
          <el-button
            type="success"
            :icon="Refresh"
            @click="refreshData"
            :loading="isLoading"
            class="action-btn"
          >
            刷新数据
          </el-button>
        </div>
      </div>
    </div>

    <!-- 模块概览 -->
    <div class="modules-overview">
      <div class="overview-header">
        <h2 class="section-title">知识模块概览</h2>
        <p class="section-desc">共 {{ knowledgePoints.length }} 个核心知识点，涵盖 {{ modules.length }} 个知识模块</p>
      </div>

      <div class="module-cards">
        <div
          v-for="module in modules"
          :key="module.name"
          class="module-card"
          :class="{ active: selectedModule === module.name }"
          @click="filterByModule(module.name)"
        >
          <div class="module-header">
            <div class="module-icon">{{ module.icon }}</div>
            <div class="module-stats">
              <span class="module-count">{{ module.count }}</span>
              <span class="module-label">个知识点</span>
            </div>
          </div>
          <h3 class="module-name">{{ module.name }}</h3>
          <div class="module-meta">
            <el-tag :type="getFrequencyType(module.avgFrequency)" size="small" effect="plain">
              {{ module.avgFrequency }}频次
            </el-tag>
          </div>
        </div>
      </div>
    </div>

  
    <!-- 搜索和筛选 -->
    <div class="search-section">
      <el-card class="search-card">
        <div class="search-content">
          <div class="search-left">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索知识点、核心要点或解题方法..."
              :prefix-icon="Search"
              clearable
              size="large"
              class="search-input"
              @keyup.enter="handleSearch"
            />
          </div>
          <div class="search-right">
            <el-select
              v-model="selectedModule"
              placeholder="选择知识模块"
              clearable
              size="large"
              class="filter-select"
              @change="handleModuleFilter"
            >
              <el-option label="全部模块" value="" />
              <el-option
                v-for="module in currentModules"
                :key="module"
                :label="module"
                :value="module"
              />
            </el-select>

            <el-select
              v-model="selectedFrequency"
              placeholder="考查频次"
              clearable
              size="large"
              class="filter-select"
              @change="handleFrequencyFilter"
            >
              <el-option label="全部频次" value="" />
              <el-option label="极高" value="极高" />
              <el-option label="高" value="高" />
              <el-option label="中等" value="中等" />
              <el-option label="低" value="低" />
            </el-select>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 知识点展示 -->
    <div class="knowledge-section">
      <div class="section-header">
        <h2 class="section-title">
          {{ selectedModule ? `${selectedModule} - 知识点详情` : '全部知识点' }}
          <span class="result-count">({{ filteredKnowledgePoints.length }})</span>
        </h2>
        <div class="view-options">
          <el-radio-group v-model="viewMode" size="small">
            <el-radio-button label="card">
              <el-icon><Grid /></el-icon>
              卡片视图
            </el-radio-button>
            <el-radio-button label="list">
              <el-icon><List /></el-icon>
              列表视图
            </el-radio-button>
          </el-radio-group>
        </div>
      </div>

      <!-- 卡片视图 -->
      <div v-if="viewMode === 'card'" class="knowledge-cards">
        <div
          v-for="knowledge in filteredKnowledgePoints"
          :key="knowledge.id"
          class="knowledge-card"
          @click="expandKnowledge(knowledge.id)"
          :class="{ expanded: expandedId === knowledge.id }"
        >
          <div class="card-header">
            <div class="card-left">
              <div class="module-badge">
                <el-tag :type="getModuleType(knowledge.module)" effect="light">
                  {{ knowledge.module }}
                </el-tag>
              </div>
              <h3 class="knowledge-title">{{ knowledge.core_point }}</h3>
            </div>
            <div class="card-right">
              <el-tag :type="getFrequencyType(knowledge.frequency)" size="small" effect="dark">
                {{ knowledge.frequency }}
              </el-tag>
            </div>
          </div>

          <div class="card-content" v-show="expandedId === knowledge.id">
            <div class="content-section">
              <div class="section-header">
                <el-icon class="section-icon"><Document /></el-icon>
                <h4 class="section-title">具体考点</h4>
              </div>
              <div class="section-content">
                <p>{{ knowledge.specific_points }}</p>
              </div>
            </div>

            <div class="content-section">
              <div class="section-header">
                <el-icon class="section-icon"><Key /></el-icon>
                <h4 class="section-title">解题方法</h4>
              </div>
              <div class="section-content">
                <p>{{ knowledge.key_methods }}</p>
              </div>
            </div>
          </div>

          <div class="card-footer">
            <div class="footer-left">
              <span class="time-text">{{ formatTime(knowledge.created_at) }}</span>
            </div>
            <div class="footer-right">
              <el-button
                type="text"
                size="small"
                @click.stop="showEditDialog(knowledge)"
              >
                <el-icon><Edit /></el-icon>
                编辑
              </el-button>
              <el-button
                type="text"
                size="small"
                @click.stop="confirmDelete(knowledge)"
                class="delete-btn"
              >
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 列表视图 -->
      <div v-else class="knowledge-list">
        <el-table :data="filteredKnowledgePoints" stripe>
          <el-table-column width="60">
            <template #default="{ row }">
              <div class="list-icon">
                {{ getModuleIcon(row.module) }}
              </div>
            </template>
          </el-table-column>

          <el-table-column label="知识点" min-width="200">
            <template #default="{ row }">
              <div class="knowledge-info">
                <h4 class="knowledge-name">{{ row.core_point }}</h4>
                <el-tag :type="getModuleType(row.module)" size="small" effect="light">
                  {{ row.module }}
                </el-tag>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="考查频次" width="120">
            <template #default="{ row }">
              <el-tag :type="getFrequencyType(row.frequency)" effect="dark">
                {{ row.frequency }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column label="具体考点" min-width="300">
            <template #default="{ row }">
              <div class="content-preview">
                {{ formatText(row.specific_points) }}
              </div>
            </template>
          </el-table-column>

          <el-table-column label="解题方法" min-width="300">
            <template #default="{ row }">
              <div class="content-preview">
                {{ formatText(row.key_methods) }}
              </div>
            </template>
          </el-table-column>

          <el-table-column label="操作" width="150">
            <template #default="{ row }">
              <el-button
                type="text"
                size="small"
                @click="showEditDialog(row)"
              >
                <el-icon><Edit /></el-icon>
                编辑
              </el-button>
              <el-button
                type="text"
                size="small"
                @click="confirmDelete(row)"
                class="delete-btn"
              >
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 添加/编辑知识点对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEditing ? '编辑知识点' : '添加知识点'"
      width="65%"
      destroy-on-close
      class="knowledge-dialog"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        class="knowledge-form"
      >
        <div class="form-row">
          <el-form-item label="知识模块" prop="module" class="form-item-half">
            <el-select v-model="formData.module" placeholder="选择知识模块" style="width: 100%">
              <el-option label="数与式的深度运算" value="数与式的深度运算" />
              <el-option label="方程与应用" value="方程与应用" />
              <el-option label="数轴与动态几何" value="数轴与动态几何" />
            </el-select>
          </el-form-item>

          <el-form-item label="考查频次" prop="frequency" class="form-item-half">
            <el-select v-model="formData.frequency" placeholder="选择考查频次" style="width: 100%">
              <el-option label="极高" value="极高" />
              <el-option label="高" value="高" />
              <el-option label="中等" value="中等" />
              <el-option label="低" value="低" />
            </el-select>
          </el-form-item>
        </div>

        <el-form-item label="核心知识点" prop="core_point">
          <el-input
            v-model="formData.core_point"
            placeholder="如：绝对值的综合应用"
            size="large"
          />
        </el-form-item>

        <el-form-item label="具体考点" prop="specific_points">
          <el-input
            v-model="formData.specific_points"
            type="textarea"
            :rows="5"
            placeholder="请详细描述具体考点与考查形式..."
            show-word-limit
            maxlength="1000"
          />
        </el-form-item>

        <el-form-item label="解题方法" prop="key_methods">
          <el-input
            v-model="formData.key_methods"
            type="textarea"
            :rows="5"
            placeholder="请详细描述解题关键与方法..."
            show-word-limit
            maxlength="1000"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="isSubmitting">
            {{ isEditing ? '更新知识点' : '添加知识点' }}
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Refresh, Search, Document, Key, Edit, Delete, Grid, List
} from '@element-plus/icons-vue'

export default {
  name: 'KnowledgePoints',
  setup() {
    const knowledgePoints = ref([])
    const modules = ref([])
    const currentModules = ref([])
    const isLoading = ref(false)
    const dialogVisible = ref(false)
    const isEditing = ref(false)
    const isSubmitting = ref(false)
    const formRef = ref(null)
    const expandedId = ref(null)
    const viewMode = ref('card')

    // 筛选条件
    const selectedModule = ref('')
    const selectedFrequency = ref('')
    const searchKeyword = ref('')

    // 表单数据
    const formData = ref({
      id: null,
      grade: 7,
      semester: '上册',
      module: '',
      core_point: '',
      specific_points: '',
      key_methods: '',
      frequency: ''
    })

    // 表单验证规则
    const formRules = {
      module: [
        { required: true, message: '请输入知识模块', trigger: 'blur' }
      ],
      core_point: [
        { required: true, message: '请输入核心知识点', trigger: 'blur' }
      ],
      specific_points: [
        { required: true, message: '请输入具体考点', trigger: 'blur' }
      ],
      key_methods: [
        { required: true, message: '请输入解题方法', trigger: 'blur' }
      ],
      frequency: [
        { required: true, message: '请选择考查频次', trigger: 'change' }
      ]
    }

    // 计算属性
    const filteredKnowledgePoints = computed(() => {
      let filtered = knowledgePoints.value

      // 模块筛选
      if (selectedModule.value) {
        filtered = filtered.filter(kp => kp.module === selectedModule.value)
      }

      // 频次筛选
      if (selectedFrequency.value) {
        filtered = filtered.filter(kp => kp.frequency === selectedFrequency.value)
      }

      // 关键词搜索
      if (searchKeyword.value) {
        const keyword = searchKeyword.value.toLowerCase()
        filtered = filtered.filter(kp =>
          kp.module.toLowerCase().includes(keyword) ||
          kp.core_point.toLowerCase().includes(keyword) ||
          kp.specific_points.toLowerCase().includes(keyword) ||
          kp.key_methods.toLowerCase().includes(keyword)
        )
      }

      return filtered
    })

    
    // 获取知识点数据
    const fetchKnowledgePoints = async () => {
      try {
        isLoading.value = true
        const response = await fetch('/api/knowledge')
        const data = await response.json()

        if (data.success) {
          knowledgePoints.value = data.data.data
          calculateModulesStats()
          updateCurrentModules()
        } else {
          ElMessage.error('获取知识点失败: ' + data.error)
        }
      } catch (error) {
        console.error('获取知识点异常:', error)
        ElMessage.error('获取知识点失败，请稍后重试')
      } finally {
        isLoading.value = false
      }
    }

    // 计算模块统计
    const calculateModulesStats = () => {
      const moduleMap = new Map()

      knowledgePoints.value.forEach(kp => {
        if (!moduleMap.has(kp.module)) {
          moduleMap.set(kp.module, {
            name: kp.module,
            count: 0,
            frequencies: []
          })
        }

        const module = moduleMap.get(kp.module)
        module.count++
        module.frequencies.push(kp.frequency)
      })

      // 模块图标映射
      const moduleIcons = {
        '数与式': '🔢',
        '图形与几何': '📐',
        '方程与应用': '📊',
        '思想与方法': '💡',
        '数与式的深度运算': '🔢',
        '数轴与动态几何': '📐'
      }

      // 计算平均频次
      modules.value = Array.from(moduleMap.values()).map(module => ({
        ...module,
        icon: moduleIcons[module.name] || '📚',
        avgFrequency: getMostFrequent(module.frequencies)
      }))
    }

    // 获取最高频次
    const getMostFrequent = (frequencies) => {
      const frequencyOrder = ['极高', '高', '中等', '低']
      for (const freq of frequencyOrder) {
        if (frequencies.includes(freq)) {
          return freq
        }
      }
      return '中等'
    }

    // 更新当前模块列表
    const updateCurrentModules = () => {
      const moduleSet = new Set()
      knowledgePoints.value.forEach(kp => {
        moduleSet.add(kp.module)
      })
      currentModules.value = Array.from(moduleSet).sort()
    }

    
    // 刷新数据
    const refreshData = () => {
      fetchKnowledgePoints()
    }

    // 显示添加对话框
    const showAddDialog = () => {
      isEditing.value = false
      formData.value = {
        id: null,
        module: '',
        core_point: '',
        specific_points: '',
        key_methods: '',
        frequency: ''
      }
      dialogVisible.value = true
    }

    // 显示编辑对话框
    const showEditDialog = (knowledge) => {
      isEditing.value = true
      formData.value = { ...knowledge }
      dialogVisible.value = true
    }

    // 提交表单
    const handleSubmit = async () => {
      if (!formRef.value) return

      try {
        await formRef.value.validate()
        isSubmitting.value = true

        const url = isEditing.value
          ? `/api/knowledge/${formData.value.id}`
          : '/api/knowledge'
        const method = isEditing.value ? 'PUT' : 'POST'

        const response = await fetch(url, {
          method,
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(formData.value)
        })

        const result = await response.json()

        if (result.success) {
          ElMessage.success(isEditing.value ? '更新成功！' : '添加成功！')
          dialogVisible.value = false
          await fetchKnowledgePoints()
        } else {
          ElMessage.error((isEditing.value ? '更新' : '添加') + '失败: ' + result.error)
        }
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error('操作失败，请稍后重试')
      } finally {
        isSubmitting.value = false
      }
    }

    // 确认删除
    const confirmDelete = (knowledge) => {
      ElMessageBox.confirm(
        `确定要删除知识点"${knowledge.core_point}"吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        await deleteKnowledgePoint(knowledge.id)
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
    }

    // 删除知识点
    const deleteKnowledgePoint = async (id) => {
      try {
        const response = await fetch(`/api/knowledge/${id}`, {
          method: 'DELETE'
        })

        const result = await response.json()

        if (result.success) {
          ElMessage.success('删除成功！')
          await fetchKnowledgePoints()
        } else {
          ElMessage.error('删除失败: ' + result.error)
        }
      } catch (error) {
        console.error('删除失败:', error)
        ElMessage.error('删除失败，请稍后重试')
      }
    }

    // 筛选处理
    const handleModuleFilter = () => {
      // 筛选逻辑在计算属性中处理
    }

    const handleFrequencyFilter = () => {
      // 筛选逻辑在计算属性中处理
    }

    const handleSearch = () => {
      // 搜索逻辑在计算属性中处理
    }

    const filterByModule = (moduleName) => {
      selectedModule.value = moduleName
    }

    // 格式化文本
    const formatText = (text) => {
      if (!text) return ''
      const lines = text.split('\n').filter(line => line.trim())
      return lines.slice(0, 2).join('。') + (lines.length > 2 ? '...' : '')
    }

    // 格式化时间
    const formatTime = (timeStr) => {
      if (!timeStr) return ''
      try {
        const date = new Date(timeStr)
        return date.toLocaleDateString('zh-CN')
      } catch (e) {
        return timeStr
      }
    }

    // 获取频次类型
    const getFrequencyType = (frequency) => {
      const typeMap = {
        '极高': 'danger',
        '高': 'warning',
        '中等': 'primary',
        '低': 'info'
      }
      return typeMap[frequency] || 'info'
    }

    // 获取模块类型
    const getModuleType = (module) => {
      const typeMap = {
        '数与式': 'primary',
        '图形与几何': 'success',
        '方程与应用': 'warning',
        '思想与方法': 'info',
        '数与式的深度运算': 'primary',
        '数轴与动态几何': 'success'
      }
      return typeMap[module] || 'default'
    }

    // 获取模块图标
    const getModuleIcon = (module) => {
      const iconMap = {
        '数与式': '🔢',
        '图形与几何': '📐',
        '方程与应用': '📊',
        '思想与方法': '💡',
        '数与式的深度运算': '🔢',
        '数轴与动态几何': '📐'
      }
      return iconMap[module] || '📚'
    }

    // 展开/折叠知识点
    const expandKnowledge = (id) => {
      expandedId.value = expandedId.value === id ? null : id
    }

    onMounted(() => {
      fetchKnowledgePoints()
    })

    return {
      knowledgePoints,
      modules,
      isLoading,
      dialogVisible,
      isEditing,
      isSubmitting,
      formRef,
      expandedId,
      viewMode,
      selectedModule,
      selectedFrequency,
      searchKeyword,
      formData,
      formRules,
      filteredKnowledgePoints,
      refreshData,
      showAddDialog,
      showEditDialog,
      handleSubmit,
      confirmDelete,
      handleModuleFilter,
      handleFrequencyFilter,
      handleSearch,
      filterByModule,
      expandKnowledge,
      formatText,
      formatTime,
      getFrequencyType,
      getModuleType,
      getModuleIcon,
      // 图标
      Plus,
      Refresh,
      Search,
      Document,
      Key,
      Edit,
      Delete,
      Grid,
      List
    }
  }
}
</script>

<style scoped>
.knowledge-container {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  min-height: 100vh;
  padding: 0;
}

/* 页面头部 */
.page-header {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  color: white;
  padding: 3rem 2rem 2rem;
  position: relative;
  overflow: hidden;
}

.page-header::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -10%;
  width: 600px;
  height: 600px;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
  border-radius: 50%;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

.header-title .page-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 0.5rem 0;
  background: linear-gradient(45deg, #ffffff 0%, #e0e7ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-subtitle {
  font-size: 1.1rem;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
  font-weight: 300;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

.action-btn {
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  border-color: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

/* 模块概览 */
.modules-overview {
  padding: 3rem 2rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.overview-header {
  text-align: center;
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.8rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 0.5rem 0;
}

.section-desc {
  font-size: 1rem;
  color: #64748b;
  margin: 0;
}

.module-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}

.module-card {
  background: white;
  border-radius: 20px;
  padding: 1.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  position: relative;
  overflow: hidden;
}

.module-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #4f46e5, #7c3aed, #ec4899);
  transform: scaleX(0);
  transition: transform 0.3s ease;
}

.module-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
  border-color: #4f46e5;
}

.module-card:hover::before {
  transform: scaleX(1);
}

.module-card.active {
  border-color: #4f46e5;
  background: linear-gradient(135deg, #f8faff 0%, #f0f1ff 100%);
}

.module-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.module-icon {
  font-size: 2rem;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.module-stats {
  display: flex;
  flex-direction: column;
}

.module-count {
  font-size: 1.8rem;
  font-weight: 700;
  color: #1e293b;
  line-height: 1;
}

.module-label {
  font-size: 0.85rem;
  color: #64748b;
  margin-top: 0.25rem;
}

.module-name {
  font-size: 1.2rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 0.5rem 0;
}

.module-meta {
  display: flex;
  justify-content: center;
}

/* 搜索区域 */
.search-section {
  padding: 2rem 2rem 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.search-card {
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  border: none;
}

.search-content {
  display: flex;
  gap: 1rem;
  align-items: center;
  flex-wrap: wrap;
}

.search-left {
  flex: 1;
  min-width: 300px;
}

.search-right {
  display: flex;
  gap: 1rem;
}

.search-input {
  border-radius: 12px;
}

.filter-select {
  width: 150px;
}

/* 知识点区域 */
.knowledge-section {
  padding: 0 2rem 3rem;
  max-width: 1200px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.result-count {
  color: #64748b;
  font-weight: normal;
  font-size: 1rem;
}

/* 卡片视图 */
.knowledge-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
}

.knowledge-card {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  border: 2px solid transparent;
  position: relative;
  overflow: hidden;
}

.knowledge-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #4f46e5, #7c3aed);
  transform: scaleX(0);
  transition: transform 0.3s ease;
}

.knowledge-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
  border-color: #e0e7ff;
}

.knowledge-card:hover::before {
  transform: scaleX(1);
}

.knowledge-card.expanded {
  border-color: #4f46e5;
  box-shadow: 0 8px 30px rgba(79, 70, 229, 0.15);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.card-left {
  flex: 1;
}

.module-badge {
  margin-bottom: 0.75rem;
}

.knowledge-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  line-height: 1.4;
}

.card-right {
  margin-left: 1rem;
}

.card-content {
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid #e5e7eb;
}

.content-section {
  margin-bottom: 1.5rem;
}

.content-section:last-child {
  margin-bottom: 0;
}

.content-section .section-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.section-icon {
  color: #4f46e5;
  font-size: 1.1rem;
}

.content-section .section-title {
  font-size: 1rem;
  font-weight: 600;
  color: #374151;
  margin: 0;
}

.section-content {
  color: #6b7280;
  line-height: 1.7;
  font-size: 0.95rem;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid #f3f4f6;
}

.time-text {
  color: #9ca3af;
  font-size: 0.85rem;
}

.footer-right {
  display: flex;
  gap: 0.5rem;
}

.footer-right .el-button {
  color: #6b7280;
}

.footer-right .el-button:hover {
  color: #4f46e5;
}

.delete-btn {
  color: #ef4444 !important;
}

.delete-btn:hover {
  color: #dc2626 !important;
  background: rgba(239, 68, 68, 0.1) !important;
}

/* 列表视图 */
.knowledge-list {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
}

.list-icon {
  font-size: 1.5rem;
  text-align: center;
}

.knowledge-info {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.knowledge-name {
  font-size: 1rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.content-preview {
  color: #6b7280;
  line-height: 1.6;
  font-size: 0.9rem;
}

/* 对话框样式 */
.knowledge-dialog {
  border-radius: 20px;
}

.knowledge-form {
  padding: 1rem 0;
}

.form-row {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.form-item-half {
  flex: 1;
  margin-bottom: 0;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .knowledge-cards {
    grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  }
}

@media (max-width: 992px) {
  .page-header {
    padding: 2rem 1.5rem 1.5rem;
  }

  .header-content {
    flex-direction: column;
    gap: 1.5rem;
    text-align: center;
  }

  .header-title .page-title {
    font-size: 2.2rem;
  }

  .search-content {
    flex-direction: column;
    gap: 1rem;
  }

  .search-right {
    width: 100%;
    justify-content: space-between;
  }

  .filter-select {
    flex: 1;
  }

  .knowledge-cards {
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
    gap: 1.5rem;
  }
}

@media (max-width: 768px) {
  .page-header {
    padding: 1.5rem 1rem 1rem;
  }

  .header-title .page-title {
    font-size: 1.8rem;
  }

  .modules-overview {
    padding: 2rem 1rem 1.5rem;
  }

  .module-cards {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .search-section {
    padding: 0 1rem 1.5rem;
  }

  .knowledge-section {
    padding: 0 1rem 2rem;
  }

  .section-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .knowledge-cards {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .knowledge-card {
    padding: 1.5rem;
  }

  .card-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .card-right {
    margin-left: 0;
    align-self: flex-end;
  }
}

@media (max-width: 480px) {
  .page-header {
    padding: 1rem 0.75rem 0.75rem;
  }

  .header-title .page-title {
    font-size: 1.5rem;
  }

  .page-subtitle {
    font-size: 0.9rem;
  }

  .modules-overview {
    padding: 1.5rem 0.75rem 1rem;
  }

  .search-section {
    padding: 0 0.75rem 1rem;
  }

  .knowledge-section {
    padding: 0 0.75rem 1.5rem;
  }

  .section-title {
    font-size: 1.5rem;
  }

  .action-btn {
    padding: 0.5rem 1rem;
    font-size: 0.85rem;
  }

  .module-card {
    padding: 1rem;
  }

  .knowledge-card {
    padding: 1rem;
  }

  .card-footer {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }
}
</style>