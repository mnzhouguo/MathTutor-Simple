<template>
  <div class="ocr-management">
    <!-- 页面头部 -->
    <el-page-header>
      <template #title>
        <span class="page-title">题库管理系统</span>
      </template>
      <template #extra>
        <div class="header-actions">
          <el-button
            type="success"
            :icon="Upload"
            @click="triggerUpload"
          >
            上传图片
          </el-button>
          <el-tooltip content="Ctrl+V 粘贴剪贴板图片" placement="top">
            <el-button
              type="primary"
              :icon="Document"
              @click="pasteFromClipboard"
            >
              粘贴图片
            </el-button>
          </el-tooltip>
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
    <input
      ref="fileInput"
      type="file"
      style="display: none"
      accept="image/*"
      @change="handleFileChange"
    />

    <!-- 统计信息行 -->
    <div class="stats-row">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-value">{{ records.length }}</div>
          <div class="stat-label">题目总数</div>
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
          <div class="stat-label">总文字数</div>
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
          <el-table-column label="题目内容" min-width="200">
            <template #default="{ row }">
              <div class="recognized-text">
                {{ getPreviewText(row.recognized_text) }}
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="confidence_score" label="识别准确率" width="100">
            <template #default="{ row }">
              <el-tag
                :type="getConfidenceType(row.confidence_score)"
                size="small"
              >
                {{ (row.confidence_score * 100).toFixed(1) }}%
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="添加时间" width="180">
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
      title=""
      direction="rtl"
      size="70%"
      destroy-on-close
      class="detail-drawer"
    >
      <!-- 自定义标题 -->
      <template #header>
        <div class="drawer-header">
          <div class="header-content">
            <span class="header-icon">📋</span>
            <span class="header-title">OCR识别记录详情</span>
          </div>
        </div>
      </template>
      <div v-if="selectedRecord" class="detail-content">
        <!-- 基本信息条 - 一行显示 -->
        <div class="basic-info-bar">
          <div class="info-item">
            <span class="info-label">ID:</span>
            <el-tag type="primary" size="small">#{{ selectedRecord.id }}</el-tag>
          </div>
          <div class="info-item">
            <span class="info-label">文件:</span>
            <span class="filename-value">{{ selectedRecord.filename }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">识别率:</span>
            <el-tag
              :type="getConfidenceType(selectedRecord.confidence_score)"
              size="small"
            >
              {{ (selectedRecord.confidence_score * 100).toFixed(1) }}%
            </el-tag>
          </div>
          <div class="info-item">
            <span class="info-label">字数:</span>
            <span>{{ selectedRecord.words_count }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">时间:</span>
            <span class="time-value">{{ formatTime(selectedRecord.created_at) }}</span>
          </div>
        </div>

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
                <el-button size="small" @click="copyJson">
                  <el-icon><DocumentCopy /></el-icon>
                  复制JSON
                </el-button>
              </div>
              <div class="json-simple-display">
                <pre v-if="selectedRecord && selectedRecord.raw_json" class="json-content">{{ formatRawJson(selectedRecord.raw_json) }}</pre>
                <div v-else class="json-empty">
                  <p>请选择一条历史记录查看JSON数据</p>
                </div>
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
  Upload, Refresh, View, Document, Picture, DocumentCopy,
  Search, Download
} from '@element-plus/icons-vue'

export default {
  name: 'OcrRecordList',
  setup() {
    const fileInput = ref(null)
    const records = ref([])
    const isLoading = ref(false)
    const detailVisible = ref(false)
    const selectedRecord = ref(null)
    const searchKeyword = ref('')
    const activeTab = ref('content')
    const statusFilter = ref('')
    const dateRange = ref([])
    const currentPage = ref(1)
    const pageSize = ref(10)

  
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

    // 触发文件上传
    const triggerUpload = () => {
      fileInput.value?.click()
    }

    // 处理文件选择
    const handleFileChange = async (event) => {
      const file = event.target.files[0]
      if (!file) return

      // 验证文件类型
      const isImage = file.type.startsWith('image/')
      if (!isImage) {
        ElMessage.error('只能上传图片文件!')
        return
      }

      // 调用自定义上传方法
      await customUpload({ file })

      // 清空input值，允许重复选择同一文件
      event.target.value = ''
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
          ElMessage.success('题目识别完成!')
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
      ElMessage.error('上传失败，请检查网络连接')
    }

    // 显示详情
    const showDetails = (record) => {
      selectedRecord.value = record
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

    // 格式化原始JSON
    const formatRawJson = (rawJson) => {
      if (!rawJson) return ''

      // 如果是对象，直接格式化
      if (typeof rawJson === 'object') {
        return JSON.stringify(rawJson, null, 2)
      }

      // 如果是字符串，尝试解析后再格式化
      try {
        const parsed = JSON.parse(rawJson)
        return JSON.stringify(parsed, null, 2)
      } catch (e) {
        // 解析失败，直接返回原始字符串
        return rawJson
      }
    }

  // 复制JSON
    const copyJson = async () => {
      try {
        const jsonString = formatRawJson(selectedRecord.value?.raw_json)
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

    // 剪贴板粘贴功能
    const pasteFromClipboard = async () => {
      try {
        // 读取剪贴板内容
        const clipboardItems = await navigator.clipboard.read()

        for (const clipboardItem of clipboardItems) {
          for (const type of clipboardItem.types) {
            if (type.startsWith('image/')) {
              const blob = await clipboardItem.getType(type)
              const file = new File([blob], `clipboard_${Date.now()}.png`, { type })

              // 直接调用上传处理
              await customUpload({ file })
              return
            }
          }
        }

        ElMessage.warning('剪贴板中没有找到图片')
      } catch (err) {
        console.error('读取剪贴板失败:', err)

        // 备用方案：使用传统的paste事件
        ElMessage.info('请使用 Ctrl+V 快捷键粘贴图片')
      }
    }

    // 全局键盘事件监听
    const setupKeyboardShortcuts = () => {
      document.addEventListener('keydown', async (e) => {
        // Ctrl+V 粘贴
        if (e.ctrlKey && e.key === 'v') {
          e.preventDefault()
          await pasteFromClipboard()
        }
      })
    }

    onMounted(() => {
      // 页面加载时获取记录
      fetchRecords()
      // 设置键盘快捷键
      setupKeyboardShortcuts()
    })

    return {
      fileInput,
      records,
      isLoading,
      detailVisible,
      selectedRecord,
      searchKeyword,
      activeTab,
      statusFilter,
      dateRange,
      currentPage,
      pageSize,
      // 计算属性
      filteredRecords,
      averageConfidence,
      totalWords,
      // 方法
      refreshRecords,
      fetchRecords,
      customUpload,
      handleSuccess,
      handleError,
      showDetails,
      getPreviewText,
      formatTime,
      getConfidenceType,
      formatRawJson,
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
      pasteFromClipboard,
      triggerUpload,
      handleFileChange,
      // 图标
      Upload,
      Refresh,
      View,
      Document,
      Picture,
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


/* 详情抽屉 - 紧凑优化设计 */
.detail-drawer {
  background: linear-gradient(135deg, #fafbfc 0%, #f6f8fb 100%) !important;
}

.detail-drawer .el-drawer__body {
  padding: 0px 16px 16px 16px;
  background: transparent;
}

/* 自定义抽屉标题 */
.drawer-header {
  padding: 12px 20px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  margin: -16px -16px 0 -16px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.header-icon {
  font-size: 20px;
  opacity: 0.8;
}

.header-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  letter-spacing: -0.01em;
}

.header-subtitle {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
  margin-left: 30px;
}

.detail-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 0px;
}

/* 基本信息条 - 一行紧凑设计 */
.basic-info-bar {
  display: flex;
  align-items: center;
  gap: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
  border: 1px solid rgba(59, 130, 246, 0.08);
  border-radius: 6px;
  padding: 10px 14px;
  flex-wrap: wrap;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
  transition: all 0.3s ease;
}

.basic-info-bar:hover {
  border-color: rgba(59, 130, 246, 0.12);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.info-label {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
  white-space: nowrap;
}

.filename-value {
  color: #334155;
  font-size: 12px;
  font-weight: 500;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.time-value {
  color: #334155;
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
}

/* Tab页签 - 紧凑优化设计 */
.detail-tabs {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

.detail-tabs .el-tabs__header {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  margin: 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  padding: 0 16px;
}

.detail-tabs .el-tabs__nav-wrap {
  padding: 8px 0;
}

.detail-tabs .el-tabs__item {
  border-radius: 8px 8px 0 0;
  border: none;
  background: transparent;
  color: #64748b;
  font-weight: 500;
  padding: 8px 16px;
  margin-right: 6px;
  font-size: 14px;
  transition: all 0.3s ease;
}

.detail-tabs .el-tabs__item:hover {
  background: rgba(59, 130, 246, 0.08);
  color: #3b82f6;
}

.detail-tabs .el-tabs__item.is-active {
  background: white;
  color: #3b82f6;
  box-shadow: 0 -1px 4px rgba(0, 0, 0, 0.08);
}

.detail-tabs .el-tabs__content {
  flex: 1;
  padding: 16px;
  background: white;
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
  padding: 10px 14px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
  letter-spacing: -0.01em;
}

.section-actions {
  display: flex;
  gap: 6px;
}

.section-actions .el-button {
  border-radius: 6px;
  font-weight: 500;
  padding: 6px 12px;
  font-size: 13px;
  transition: all 0.3s ease;
}

.section-actions .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.2);
}

/* 左右分栏 - 大幅增加内容空间 */
.image-col,
.text-col {
  height: calc(100vh - 120px);
}

.image-col {
  padding-right: 8px;
}

.text-col {
  padding-left: 8px;
}

/* 图片容器 - 紧凑优化设计 */
.image-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border: 2px dashed rgba(59, 130, 246, 0.1);
  border-radius: 12px;
  padding: 12px;
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
}

.image-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(circle at center, rgba(59, 130, 246, 0.02) 0%, transparent 70%);
  pointer-events: none;
}

.image-container:hover {
  border-color: rgba(59, 130, 246, 0.3);
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
}

.image-container .detail-image {
  max-width: 100%;
  max-height: 100%;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.image-container .detail-image:hover {
  transform: scale(1.01);
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.15);
}

.no-data {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border: 2px dashed rgba(148, 163, 184, 0.2);
  border-radius: 12px;
  padding: 20px;
}

/* 文本显示 - 紧凑优化设计 */
.text-display {
  flex: 1;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border: 2px solid rgba(59, 130, 246, 0.08);
  border-radius: 12px;
  padding: 16px;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #334155;
  white-space: pre-wrap;
  word-wrap: break-word;
  overflow-y: auto;
  position: relative;
  box-shadow: inset 0 1px 4px rgba(0, 0, 0, 0.03);
  transition: all 0.3s ease;
}

.text-display:hover {
  border-color: rgba(59, 130, 246, 0.2);
  box-shadow: inset 0 1px 6px rgba(0, 0, 0, 0.04);
}

.text-display::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
  background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
  border-radius: 2px 0 0 2px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.text-display:hover::before {
  opacity: 1;
}

/* 技术详情tab - 紧凑优化设计 */
.technical-tab {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.json-actions {
  margin-bottom: 8px;
  display: flex;
  gap: 6px;
  padding: 8px 12px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 6px;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.json-actions .el-button {
  border-radius: 4px;
  font-weight: 500;
  padding: 4px 8px;
  font-size: 11px;
  transition: all 0.3s ease;
}

.json-actions .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.2);
}

/* 简单JSON显示样式 */
.json-simple-display {
  flex: 1;
  background: #1e293b;
  border-radius: 8px;
  padding: 16px;
  overflow: auto;
  max-height: 500px;
}

.json-content {
  font-family: 'SF Mono', 'Monaco', 'Cascadia Code', 'Roboto Mono', monospace;
  font-size: 12px;
  line-height: 1.5;
  color: #e2e8f0;
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
}

.json-empty {
  text-align: center;
  padding: 40px;
  color: #9ca3af;
}

/* 错误状态 - 现代化设计 */
.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border: 2px dashed rgba(239, 68, 68, 0.2);
  border-radius: 16px;
  color: #dc2626;
  padding: 24px;
  transition: all 0.3s ease;
}

.image-error:hover {
  border-color: rgba(239, 68, 68, 0.3);
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
}

.error-icon {
  font-size: 32px;
  margin-bottom: 12px;
  opacity: 0.8;
}

.image-error p {
  font-weight: 500;
  margin: 8px 0;
  font-size: 16px;
}

.image-error small {
  color: #ef4444;
  font-size: 12px;
  opacity: 0.8;
}

/* 整体布局优化 */
.ocr-management {
  padding: 16px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  min-height: 100vh;
}

/* 统计卡片 - 紧凑优化设计 */
.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(0, 0, 0, 0.05);
  overflow: hidden;
  transition: all 0.3s ease;
  position: relative;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%);
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.stat-content {
  padding: 16px;
  text-align: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #3b82f6;
  margin-bottom: 6px;
  letter-spacing: -0.02em;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
  font-weight: 500;
}

/* 主卡片 - 现代化设计 */
.main-card {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

/* 筛选栏 - 紧凑优化设计 */
.filter-bar {
  padding: 16px 20px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.filter-bar .el-input__wrapper {
  border-radius: 6px;
  border: 1px solid rgba(59, 130, 246, 0.1);
  transition: all 0.3s ease;
}

.filter-bar .el-input__wrapper:hover {
  border-color: rgba(59, 130, 246, 0.3);
}

.filter-bar .el-input__wrapper.is-focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1);
}

/* 表格容器 - 紧凑优化设计 */
.table-container {
  padding: 20px;
}

.table-container .el-table {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.03);
}

.table-container .el-table__header {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
}

.table-container .el-table th {
  background: transparent;
  border-bottom: 1px solid rgba(59, 130, 246, 0.1);
  color: #334155;
  font-weight: 600;
  font-size: 13px;
  padding: 12px 8px;
}

.table-container .el-table td {
  padding: 10px 8px;
}

.table-container .el-table tr:hover > td {
  background: rgba(59, 130, 246, 0.04);
}

/* 分页容器 - 紧凑优化设计 */
.pagination-container {
  padding: 16px 20px;
  text-align: right;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
}

/* 页面头部 - 紧凑优化设计 */
.page-header {
  background: white;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(0, 0, 0, 0.05);
  margin-bottom: 16px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
  letter-spacing: -0.01em;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.header-actions .el-button {
  border-radius: 6px;
  font-weight: 500;
  padding: 8px 16px;
  font-size: 14px;
  transition: all 0.3s ease;
}

.header-actions .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(59, 130, 246, 0.25);
}

/* 响应式设计 - 现代化优化 */
@media (max-width: 768px) {
  .ocr-management {
    padding: 16px;
  }

  .stats-row {
    grid-template-columns: 1fr;
    gap: 16px;
    margin-bottom: 20px;
  }

  .stat-content {
    padding: 20px;
  }

  .stat-value {
    font-size: 28px;
  }

  .page-header {
    padding: 20px;
    margin-bottom: 20px;
  }

  .page-title {
    font-size: 20px;
  }

  .header-actions {
    flex-direction: column;
    gap: 8px;
    width: 100%;
  }

  .header-actions .el-button {
    width: 100%;
    justify-content: center;
  }

  .filter-bar {
    padding: 20px;
  }

  .filter-bar .el-row {
    flex-direction: column;
    gap: 12px;
  }

  .filter-bar .el-col {
    width: 100% !important;
  }

  .table-container {
    padding: 20px;
  }

  .pagination-container {
    padding: 20px;
    text-align: center;
  }

  .detail-drawer {
    width: 100% !important;
  }

  .detail-drawer .el-drawer__body {
    padding: 8px 12px 12px 12px;
  }

  .drawer-header {
    padding: 12px 16px;
    margin: -12px -12px 0 -12px;
  }

  .header-content {
    gap: 8px;
    margin-bottom: 2px;
  }

  .header-icon {
    font-size: 16px;
  }

  .header-title {
    font-size: 16px;
  }

  .header-subtitle {
    font-size: 11px;
    margin-left: 24px;
  }

  .detail-content {
    gap: 16px;
  }

  .basic-info-bar {
    gap: 12px;
    padding: 10px 12px;
  }

  .info-item {
    gap: 4px;
  }

  .info-label {
    font-size: 11px;
  }

  .filename-value {
    font-size: 11px;
    max-width: 120px;
  }

  .time-value {
    font-size: 11px;
  }

  .content-tab .el-row {
    flex-direction: column;
  }

  .content-tab .el-col {
    width: 100% !important;
    margin-bottom: 16px;
  }

  .image-col,
  .text-col {
    height: 400px;
    padding: 0 !important;
  }

  .section-header {
    padding: 12px 16px;
    margin-bottom: 12px;
  }

  .section-title {
    font-size: 14px;
  }

  .section-actions {
    flex-direction: column;
    gap: 6px;
  }

  .section-actions .el-button {
    font-size: 12px;
    padding: 6px 12px;
  }

  .json-actions {
    flex-wrap: wrap;
    padding: 12px 16px;
    gap: 8px;
    margin-bottom: 16px;
  }

  .json-actions .el-button {
    font-size: 12px;
    padding: 6px 12px;
  }

  .json-viewer {
    padding: 16px;
    font-size: 12px;
  }

  .text-display {
    padding: 16px;
    font-size: 13px;
  }

  .image-container {
    padding: 16px;
  }

  .basic-info-card .card-header {
    padding: 16px 20px;
  }

  .detail-tabs .el-tabs__header {
    padding: 0 20px;
  }

  .detail-tabs .el-tabs__content {
    padding: 20px;
  }

  .detail-tabs .el-tabs__item {
    padding: 10px 16px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .ocr-management {
    padding: 12px;
  }

  .stat-value {
    font-size: 24px;
  }

  .page-header {
    padding: 16px;
  }

  .page-title {
    font-size: 18px;
  }

  .filter-bar,
  .table-container,
  .pagination-container {
    padding: 16px;
  }

  .image-col,
  .text-col {
    height: 350px;
  }
}
</style>