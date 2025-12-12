<template>
  <div class="ocr-management">
    <!-- 页面头部 -->
    <el-page-header>
      <template #title>
        <span class="page-title">OCR识别系统管理</span>
      </template>
      <template #extra>
        <div class="header-actions">
          <el-button
            type="success"
            :icon="Upload"
            @click="$refs.uploadRef.$el.click()"
          >
            上传图片
          </el-button>
          <el-button
            type="primary"
            :icon="Refresh"
            @click="refreshRecords"
            :loading="isLoading"
          >
            刷新数据
          </el-button>
        </div>
      </template>
    </el-page-header>

    <!-- 隐藏的文件上传组件 -->
    <el-upload
      ref="uploadRef"
      class="hidden-upload"
      :action="uploadUrl"
      :show-file-list="false"
      :on-success="handleUploadSuccess"
      :on-error="handleUploadError"
      :before-upload="beforeUpload"
      accept="image/*"
    >
      <el-button style="display: none;">上传</el-button>
    </el-upload>

    <!-- 统计信息行 -->
    <div class="stats-row">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-value">{{ records.length }}</div>
          <div class="stat-label">总记录数</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-value">{{ averageConfidence }}%</div>
          <div class="stat-label">平均识别率</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-value">{{ totalWords }}</div>
          <div class="stat-label">总识别字数</div>
        </div>
      </el-card>
    </div>

    <!-- 主要内容区域 -->
    <el-card class="main-card">
      <!-- 搜索和筛选栏 -->
      <div class="filter-bar">
        <el-row :gutter="16">
          <el-col :span="8">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索识别内容..."
              :prefix-icon="Search"
              clearable
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            />
          </el-col>
          <el-col :span="6">
            <el-select
              v-model="statusFilter"
              placeholder="识别状态"
              clearable
              @change="handleFilter"
            >
              <el-option label="全部" value="" />
              <el-option label="识别成功" value="success" />
              <el-option label="识别失败" value="failed" />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              @change="handleFilter"
            />
          </el-col>
          <el-col :span="4">
            <el-button type="primary" @click="handleSearch" :icon="Search">
              搜索
            </el-button>
          </el-col>
        </el-row>
      </div>

      <!-- 数据表格 -->
      <div class="table-container">
        <el-table
          :data="filteredRecords"
          v-loading="isLoading"
          stripe
          border
          style="width: 100%"
        >
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="filename" label="文件名" min-width="150">
            <template #default="{ row }">
              <el-tooltip :content="row.filename" placement="top">
                <span class="filename-text">{{ row.filename }}</span>
              </el-tooltip>
            </template>
          </el-table-column>
          <el-table-column label="识别内容" min-width="200">
            <template #default="{ row }">
              <div class="recognized-text">
                {{ getPreviewText(row.recognized_text) }}
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="confidence_score" label="识别率" width="100">
            <template #default="{ row }">
              <el-tag
                :type="getConfidenceType(row.confidence_score)"
                size="small"
              >
                {{ (row.confidence_score * 100).toFixed(1) }}%
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="words_count" label="字数" width="80" />
          <el-table-column prop="created_at" label="识别时间" width="180">
            <template #default="{ row }">
              {{ formatTime(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button
                type="primary"
                size="small"
                @click="showDetails(row)"
              >
                详情
              </el-button>
              <el-button
                type="info"
                size="small"
                @click="viewOriginalImage(row)"
              >
                图片
              </el-button>
              <el-button
                type="danger"
                size="small"
                @click="confirmDelete(row)"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="filteredRecords.length"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 详情抽屉 -->
    <el-drawer
      v-model="detailVisible"
      title="OCR识别记录详情"
      direction="rtl"
      size="70%"
      destroy-on-close
      class="detail-drawer"
    >
      <div v-if="selectedRecord" class="detail-content">
        <!-- 基本信息卡片 -->
        <el-card class="basic-info-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">基本信息</span>
            </div>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="记录ID">
              <el-tag type="primary" size="small">#{{ selectedRecord.id }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="文件名">
              <span class="filename-value">{{ selectedRecord.filename }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="识别率">
              <el-tag
                :type="getConfidenceType(selectedRecord.confidence_score)"
                size="small"
              >
                {{ (selectedRecord.confidence_score * 100).toFixed(1) }}%
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="识别字数">
              <span>{{ selectedRecord.words_count }} 字符</span>
            </el-descriptions-item>
            <el-descriptions-item label="识别时间" :span="2">
              <span>{{ formatTime(selectedRecord.created_at) }}</span>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- Tab页签 -->
        <el-tabs v-model="activeTab" class="detail-tabs" type="card">
          <!-- 图片与文本 -->
          <el-tab-pane label="图片与文本" name="content">
            <div class="content-tab">
              <el-row :gutter="20">
                <!-- 左侧图片 -->
                <el-col :span="12" class="image-col">
                  <div class="image-section">
                    <div class="section-header">
                      <span class="section-title">原始图片</span>
                      <el-button
                        v-if="selectedRecord.file_path"
                        type="primary"
                        size="small"
                        text
                        @click="viewOriginalImage(selectedRecord)"
                      >
                        新窗口查看
                      </el-button>
                    </div>
                    <div class="image-container" v-if="selectedRecord.file_path">
                      <el-image
                        :src="getImageUrl(selectedRecord.file_path)"
                        :alt="selectedRecord.filename"
                        fit="contain"
                        class="detail-image"
                        :preview-src-list="[getImageUrl(selectedRecord.file_path)]"
                        preview-teleported
                        :initial-index="0"
                      >
                        <template #error>
                          <div class="image-error">
                            <el-icon class="error-icon"><Picture /></el-icon>
                            <p>图片加载失败</p>
                            <small>{{ selectedRecord.file_path }}</small>
                          </div>
                        </template>
                      </el-image>
                    </div>
                    <div v-else class="no-data">
                      <el-empty description="暂无图片数据" />
                    </div>
                  </div>
                </el-col>

                <!-- 右侧文本 -->
                <el-col :span="12" class="text-col">
                  <div class="text-section">
                    <div class="section-header">
                      <span class="section-title">识别文本</span>
                      <div class="section-actions">
                        <el-button
                          type="primary"
                          size="small"
                          :icon="DocumentCopy"
                          @click="copyText"
                        >
                          复制
                        </el-button>
                        <el-button
                          type="primary"
                          size="small"
                          :icon="Download"
                          @click="downloadText"
                        >
                          下载
                        </el-button>
                      </div>
                    </div>
                    <div class="text-display">
                      {{ selectedRecord.recognized_text || '未识别到文字内容' }}
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>
          </el-tab-pane>

          <!-- 技术详情 -->
          <el-tab-pane label="技术详情" name="technical">
            <div class="technical-tab">
              <div class="json-actions">
                <el-button size="small" @click="expandAllJson">
                  <el-icon><Plus /></el-icon>
                  全部展开
                </el-button>
                <el-button size="small" @click="collapseAllJson">
                  <el-icon><Minus /></el-icon>
                  全部收起
                </el-button>
                <el-button type="primary" size="small" @click="copyJson">
                  <el-icon><DocumentCopy /></el-icon>
                  复制JSON
                </el-button>
              </div>
              <div class="json-viewer">
                <JsonNode
                  v-if="parsedJson"
                  :data="parsedJson"
                  :key="jsonKey"
                  :expanded="false"
                  :level="0"
                />
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-drawer>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Upload, Refresh, View, Document, Picture, Plus, Minus, DocumentCopy,
  Search, Download
} from '@element-plus/icons-vue'
import JsonNode from './JsonNode.vue'

export default {
  name: 'OcrRecordList',
  components: {
    JsonNode
  },
  setup() {
    const uploadRef = ref(null)
    const records = ref([])
    const isLoading = ref(false)
    const detailVisible = ref(false)
    const selectedRecord = ref(null)
    const jsonKey = ref(0)
    const searchKeyword = ref('')
    const activeCollapse = ref([])
    const activeTab = ref('image')
    const statusFilter = ref('')
    const dateRange = ref([])
    const currentPage = ref(1)
    const pageSize = ref(10)
    const uploadUrl = '/api/solve'

    const parsedJson = computed(() => {
      if (!selectedRecord.value?.raw_json) return null
      try {
        return JSON.parse(selectedRecord.value.raw_json)
      } catch (e) {
        console.error('JSON解析失败:', e)
        return { error: 'Invalid JSON', raw: selectedRecord.value.raw_json }
      }
    })

    // 计算属性
    const filteredRecords = computed(() => {
      if (!searchKeyword.value) return records.value

      const keyword = searchKeyword.value.toLowerCase()
      return records.value.filter(record =>
        record.filename?.toLowerCase().includes(keyword) ||
        record.recognized_text?.toLowerCase().includes(keyword)
      )
    })

    const averageConfidence = computed(() => {
      if (records.value.length === 0) return 0
      const total = records.value.reduce((sum, record) => sum + (record.confidence_score || 0), 0)
      return Math.round((total / records.value.length) * 100)
    })

    const totalWords = computed(() => {
      return records.value.reduce((sum, record) => sum + (record.words_count || 0), 0)
    })

    // 获取记录列表
    const fetchRecords = async () => {
      try {
        isLoading.value = true
        console.log('🔄 开始获取历史记录...')
        const response = await fetch('/api/history')
        const data = await response.json()

        console.log('📊 API响应:', data)

        if (data.success) {
          records.value = data.data.data
          console.log('✅ 获取到记录数量:', records.value.length)
          if (records.value.length > 0) {
            console.log('📝 第一条记录:', records.value[0])
          }
        } else {
          console.error('❌ 获取记录失败:', data.error)
          ElMessage.error('获取记录失败: ' + data.error)
        }
      } catch (error) {
        console.error('💥 请求失败:', error)
        ElMessage.error('请求失败，请稍后重试')
      } finally {
        isLoading.value = false
      }
    }

    // 刷新记录
    const refreshRecords = () => {
      fetchRecords()
    }

    // 上传前检查
    const beforeUpload = (file) => {
      const isImage = file.type.startsWith('image/')
      if (!isImage) {
        ElMessage.error('只能上传图片文件!')
        return false
      }
      return true
    }

    // 自定义上传
    const customUpload = async ({ file }) => {
      isLoading.value = true

      try {
        const formData = new FormData()
        formData.append('image', file)

        const response = await fetch('/api/solve', {
          method: 'POST',
          body: formData
        })

        const result = await response.json()

        if (result.success) {
          ElMessage.success('OCR识别完成!')
          // 刷新记录列表
          await fetchRecords()
        } else {
          ElMessage.error('识别失败: ' + (result.error || result.message))
        }
      } catch (error) {
        console.error('上传失败:', error)
        ElMessage.error('上传失败，请稍后重试')
      } finally {
        isLoading.value = false
      }
    }

    // 上传成功
    const handleSuccess = (response) => {
      console.log('上传成功:', response)
    }

    // 上传失败
    const handleError = (error) => {
      console.error('上传失败:', error)
      ElMessage.error('上传失败')
    }

    // 显示详情
    const showDetails = (record) => {
      selectedRecord.value = record
      jsonKey.value += 1 // 强制重新渲染JSON
      detailVisible.value = true
    }

    // 获取预览文本
    const getPreviewText = (text) => {
      if (!text) return '无识别内容'
      const lines = text.split('\n').filter(line => line.trim())
      const firstLine = lines[0] || ''
      return firstLine.length > 50 ? firstLine.substring(0, 50) + '...' : firstLine
    }

    // 格式化时间
    const formatTime = (timeStr) => {
      if (!timeStr) return ''
      try {
        const date = new Date(timeStr)
        return date.toLocaleString('zh-CN', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit'
        })
      } catch (e) {
        return timeStr
      }
    }

    // 获取置信度类型
    const getConfidenceType = (score) => {
      if (score >= 0.9) return 'success'
      if (score >= 0.7) return 'warning'
      return 'danger'
    }

    // 展开全部JSON
    const expandAllJson = () => {
      const nodes = document.querySelectorAll('.json-node .toggle')
      nodes.forEach(node => {
        const content = node.closest('.json-node').querySelector('.node-content')
        if (content && content.style.display === 'none') {
          node.click()
        }
      })
    }

    // 收起全部JSON
    const collapseAllJson = () => {
      const nodes = document.querySelectorAll('.json-node .toggle')
      nodes.forEach(node => {
        const content = node.closest('.json-node').querySelector('.node-content')
        if (content && content.style.display !== 'none') {
          node.click()
        }
      })
    }

    // 获取图片URL
    const getImageUrl = (filePath) => {
      if (!filePath) return ''

      // 如果是相对路径，转换为完整的API URL
      if (filePath.startsWith('uploads/')) {
        return `http://localhost:5000/${filePath}`
      }
      // 如果是绝对路径，直接返回
      return filePath
    }

    // 新增方法
    const copyText = async () => {
      try {
        await navigator.clipboard.writeText(selectedRecord.value?.recognized_text || '')
        ElMessage.success('文本已复制到剪贴板')
      } catch (err) {
        console.error('复制失败:', err)
        ElMessage.error('复制失败')
      }
    }

    const downloadText = () => {
      if (!selectedRecord.value?.recognized_text) return

      const element = document.createElement('a')
      const file = new Blob([selectedRecord.value.recognized_text], { type: 'text/plain' })
      element.href = URL.createObjectURL(file)
      element.download = `${selectedRecord.value.filename}_recognized.txt`
      document.body.appendChild(element)
      element.click()
      document.body.removeChild(element)
      ElMessage.success('文本文件下载中...')
    }

    const previewImage = () => {
      // 触发 el-image 的预览
      const imageElement = document.querySelector('.detail-image img')
      if (imageElement) {
        imageElement.click()
      }
    }

    // 复制JSON
    const copyJson = async () => {
      try {
        const jsonString = JSON.stringify(parsedJson.value, null, 2)
        await navigator.clipboard.writeText(jsonString)
        ElMessage.success('JSON已复制到剪贴板')
      } catch (err) {
        console.error('复制失败:', err)
        ElMessage.error('复制失败')
      }
    }

    // 搜索和筛选功能
    const handleSearch = () => {
      currentPage.value = 1
    }

    const handleFilter = () => {
      currentPage.value = 1
    }

    const handleSizeChange = (val) => {
      pageSize.value = val
      currentPage.value = 1
    }

    const handleCurrentChange = (val) => {
      currentPage.value = val
    }

    const handleSelectionChange = (selection) => {
      // 处理表格选择变化
    }

    const confirmDelete = (record) => {
      ElMessageBox.confirm(
        `确定要删除记录 "${record.filename}" 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(() => {
        // 这里添加删除逻辑
        ElMessage.success('删除成功')
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
    }

    const viewOriginalImage = (record) => {
      window.open(getImageUrl(record.file_path), '_blank')
    }

    // 导出数据
    const exportData = () => {
      if (records.value.length === 0) {
        ElMessage.warning('没有数据可以导出')
        return
      }

      const csvContent = [
        ['ID', '文件名', '识别内容', '置信度', '字数', '创建时间'].join(','),
        ...records.value.map(record => [
          record.id,
          record.filename,
          `"${record.recognized_text?.replace(/"/g, '""') || ''}"`,
          `${(record.confidence_score * 100).toFixed(1)}%`,
          record.words_count || 0,
          formatTime(record.created_at)
        ].join(','))
      ].join('\n')

      const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `OCR记录_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
      ElMessage.success('数据导出成功')
    }

    onMounted(() => {
      // 页面加载时获取记录
      fetchRecords()
    })

    return {
      uploadRef,
      records,
      isLoading,
      detailVisible,
      selectedRecord,
      parsedJson,
      jsonKey,
      searchKeyword,
      activeCollapse,
      activeTab,
      statusFilter,
      dateRange,
      currentPage,
      pageSize,
      uploadUrl,
      // 计算属性
      filteredRecords,
      averageConfidence,
      totalWords,
      // 方法
      refreshRecords,
      fetchRecords,
      beforeUpload,
      customUpload,
      handleSuccess,
      handleError,
      showDetails,
      getPreviewText,
      formatTime,
      getConfidenceType,
      expandAllJson,
      collapseAllJson,
      copyJson,
      copyText,
      downloadText,
      previewImage,
      getImageUrl,
      exportData,
      handleSearch,
      handleFilter,
      handleSizeChange,
      handleCurrentChange,
      handleSelectionChange,
      confirmDelete,
      viewOriginalImage,
      handleUploadSuccess: handleSuccess,
      handleUploadError: handleError,
      // 图标
      Upload,
      Refresh,
      View,
      Document,
      Picture,
      Plus,
      Minus,
      DocumentCopy,
      Search,
      Download
    }
  }
}
</script>

<style scoped>
.ocr-management {
  padding: 20px;
  background-color: #f5f5f5;
  min-height: 100vh;
}

.page-header {
  background-color: white;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  margin-bottom: 20px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.hidden-upload {
  display: none;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  background-color: white;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  text-align: center;
}

.stat-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #409EFF;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.main-card {
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.filter-bar {
  padding: 20px;
  border-bottom: 1px solid #EBEEF5;
}

.table-container {
  padding: 20px;
}

.filename-text {
  color: #606266;
  font-size: 13px;
}

.recognized-text {
  color: #606266;
  font-size: 13px;
  line-height: 1.4;
  max-height: 40px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.pagination-container {
  padding: 20px;
  text-align: right;
  border-top: 1px solid #EBEEF5;
}


/* 详情抽屉 */
.detail-drawer {
  background: #f5f5f5 !important;
}

.detail-drawer .el-drawer__body {
  padding: 20px;
}

.detail-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 基本信息卡片 */
.basic-info-card {
  margin-bottom: 20px;
}

.basic-info-card .card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.filename-value {
  color: #606266;
  font-size: 14px;
}

/* Tab页签 */
.detail-tabs {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.detail-tabs .el-tabs__content {
  flex: 1;
}

.detail-tabs .el-tab-pane {
  height: 100%;
}

/* 内容tab页 */
.content-tab {
  height: 100%;
}

.image-section,
.text-section {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #EBEEF5;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.section-actions {
  display: flex;
  gap: 8px;
}

/* 左右分栏 */
.image-col,
.text-col {
  height: calc(100vh - 200px);
}

/* 图片容器 */
.image-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border: 1px solid #E4E7ED;
  border-radius: 4px;
  padding: 16px;
}

.image-container .detail-image {
  max-width: 100%;
  max-height: 100%;
  border-radius: 4px;
}

.no-data {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border: 1px solid #E4E7ED;
  border-radius: 4px;
}

/* 文本显示 */
.text-display {
  flex: 1;
  background: #F5F7FA;
  border: 1px solid #E4E7ED;
  border-radius: 4px;
  padding: 16px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 12px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
  word-wrap: break-word;
  overflow-y: auto;
}

/* 技术详情tab */
.technical-tab {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.json-actions {
  margin-bottom: 16px;
  display: flex;
  gap: 8px;
}

.json-viewer {
  flex: 1;
  background: #2D3748;
  color: #E2E8F0;
  border-radius: 4px;
  padding: 12px;
  overflow-y: auto;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 12px;
}

/* 错误状态 */
.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  background: #F5F7FA;
  border-radius: 4px;
  color: #909399;
}

.error-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stats-row {
    grid-template-columns: 1fr;
  }

  .filter-bar .el-row {
    flex-direction: column;
    gap: 12px;
  }

  .detail-drawer {
    width: 100% !important;
  }

  .content-tab .el-row {
    flex-direction: column;
  }

  .content-tab .el-col {
    width: 100% !important;
    margin-bottom: 20px;
  }

  .image-col,
  .text-col {
    height: 300px;
  }

  .section-actions {
    flex-direction: column;
    gap: 8px;
  }

  .json-actions {
    flex-wrap: wrap;
  }
}
</style>