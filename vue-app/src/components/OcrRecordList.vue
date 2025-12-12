<template>
  <div class="ocr-record-list">
    <!-- 上传按钮区域 -->
    <div class="upload-section">
      <el-upload
        ref="uploadRef"
        action="/api/solve"
        :show-file-list="false"
        :before-upload="beforeUpload"
        :on-success="handleSuccess"
        :on-error="handleError"
        :disabled="isLoading"
        accept="image/*"
        :http-request="customUpload"
      >
        <el-button
          type="primary"
          size="large"
          :loading="isLoading"
          :icon="Upload"
        >
          上传图片进行OCR识别
        </el-button>
      </el-upload>
    </div>

    <!-- 记录列表 -->
    <el-card class="records-card">
      <template #header>
        <div class="card-header">
          <span>📋 OCR识别记录</span>
          <el-button
            type="success"
            :icon="Refresh"
            @click="refreshRecords"
            :loading="isLoading"
            size="small"
          >
            刷新
          </el-button>
        </div>
      </template>

      <el-table
        :data="records"
        v-loading="isLoading"
        element-loading-text="正在加载..."
        stripe
        style="width: 100%"
        empty-text="暂无OCR识别记录"
      >
        <el-table-column prop="id" label="ID" width="80">
          <template #default="scope">
            <el-tag type="primary" size="small">#{{ scope.row.id }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="filename" label="文件名" min-width="150" show-overflow-tooltip />

        <el-table-column label="识别内容预览" min-width="200">
          <template #default="scope">
            <div class="preview-text">{{ getPreviewText(scope.row.recognized_text) }}</div>
          </template>
        </el-table-column>

        <el-table-column label="置信度" width="120" align="center">
          <template #default="scope">
            <el-tag
              :type="getConfidenceType(scope.row.confidence_score)"
              size="small"
            >
              {{ (scope.row.confidence_score * 100).toFixed(1) }}%
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="words_count" label="字数" width="80" align="center">
          <template #default="scope">
            <el-text type="info">{{ scope.row.words_count }}</el-text>
          </template>
        </el-table-column>

        <el-table-column label="创建时间" width="160">
          <template #default="scope">
            <el-text size="small" type="info">{{ formatTime(scope.row.created_at) }}</el-text>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="100" align="center">
          <template #default="scope">
            <el-button
              type="info"
              size="small"
              :icon="View"
              @click="showDetails(scope.row)"
              link
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 详情抽屉 -->
    <el-drawer
      v-model="detailVisible"
      :title="`📋 OCR识别详情 - 记录 #${selectedRecord?.id}`"
      direction="rtl"
      size="50%"
      destroy-on-close
    >
      <div v-if="selectedRecord" class="detail-content">
        <!-- 基本信息 -->
        <el-descriptions title="📝 基本信息" :column="2" border>
          <el-descriptions-item label="文件名">
            <el-text>{{ selectedRecord.filename }}</el-text>
          </el-descriptions-item>
          <el-descriptions-item label="置信度">
            <el-tag
              :type="getConfidenceType(selectedRecord.confidence_score)"
            >
              {{ (selectedRecord.confidence_score * 100).toFixed(1) }}%
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="识别字数">
            <el-text>{{ selectedRecord.words_count }} 字</el-text>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            <el-text>{{ formatTime(selectedRecord.created_at) }}</el-text>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 识别文本 -->
        <el-divider content-position="left">
          <el-icon><Document /></el-icon>
          识别文本内容
        </el-divider>
        <el-card class="text-card">
          <pre class="recognized-text">{{ selectedRecord.recognized_text || '无识别内容' }}</pre>
        </el-card>

        <!-- 原始图片 -->
        <el-divider content-position="left">
          <el-icon><Picture /></el-icon>
          原始图片
        </el-divider>
        <el-empty
          description="原始图片信息"
          :image-size="100"
        >
          <template #description>
            <p>📁 {{ selectedRecord.filename }}</p>
            <small>原始图片存储路径: {{ selectedRecord.file_path || '未知' }}</small>
          </template>
        </el-empty>

        <!-- 原始JSON数据 -->
        <el-divider content-position="left">
          <el-icon><DataAnalysis /></el-icon>
          原始OCR JSON数据
        </el-divider>
        <div class="json-actions">
          <el-button size="small" @click="expandAllJson">
            <el-icon><Plus /></el-icon>
            展开全部
          </el-button>
          <el-button size="small" @click="collapseAllJson">
            <el-icon><Minus /></el-icon>
            收起全部
          </el-button>
          <el-button type="primary" size="small" @click="copyJson">
            <el-icon><DocumentCopy /></el-icon>
            复制JSON
          </el-button>
        </div>
        <el-card class="json-card">
          <JsonNode
            v-if="parsedJson"
            :data="parsedJson"
            :key="jsonKey"
            :expanded="true"
            :level="0"
          />
        </el-card>
      </div>
    </el-drawer>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Refresh, View, Document, Picture, DataAnalysis, Plus, Minus, DocumentCopy } from '@element-plus/icons-vue'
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

    const parsedJson = computed(() => {
      if (!selectedRecord.value?.raw_json) return null
      try {
        return JSON.parse(selectedRecord.value.raw_json)
      } catch (e) {
        console.error('JSON解析失败:', e)
        return { error: 'Invalid JSON', raw: selectedRecord.value.raw_json }
      }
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
          records.value = data.data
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

    onMounted(() => {
      // 添加一些模拟数据用于测试表格显示
      const mockData = [
        {
          id: 1,
          filename: 'test_image_1.jpg',
          recognized_text: '这是第一张测试图片的识别内容\n包含数学公式：x² + y² = z²',
          confidence_score: 0.95,
          words_count: 15,
          created_at: new Date().toISOString(),
          raw_json: '{"test": "mock data 1"}'
        },
        {
          id: 2,
          filename: 'test_image_2.png',
          recognized_text: '第二张图片的文字内容\n包含英文和数字: Example 123',
          confidence_score: 0.87,
          words_count: 8,
          created_at: new Date(Date.now() - 3600000).toISOString(),
          raw_json: '{"test": "mock data 2"}'
        },
        {
          id: 3,
          filename: 'document.pdf',
          recognized_text: '这是一段较长的识别文本内容，用于测试表格中的文字预览功能是否正常工作。当文字内容过长时应该显示省略号。',
          confidence_score: 0.72,
          words_count: 25,
          created_at: new Date(Date.now() - 7200000).toISOString(),
          raw_json: '{"test": "mock data 3"}'
        }
      ]

      // 先尝试获取真实数据
      fetchRecords().then(() => {
        // 如果没有数据，使用模拟数据
        if (records.value.length === 0) {
          console.log('📝 使用模拟数据进行测试')
          records.value = mockData
        }
      })
    })

    return {
      uploadRef,
      records,
      isLoading,
      detailVisible,
      selectedRecord,
      parsedJson,
      jsonKey,
      refreshRecords,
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
      // 图标
      Upload,
      Refresh,
      View,
      Document,
      Picture,
      DataAnalysis,
      Plus,
      Minus,
      DocumentCopy
    }
  }
}
</script>

<style scoped>
.ocr-record-list {
  padding: 1.5rem;
  background: #f5f7fa;
  min-height: 100vh;
}

/* 上传区域 */
.upload-section {
  text-align: center;
  margin-bottom: 2rem;
}

/* 记录卡片 */
.records-card {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 1.1rem;
}

/* 预览文本 */
.preview-text {
  color: #606266;
  font-size: 0.9rem;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

/* 详情内容 */
.detail-content {
  padding: 0 1rem;
}

.text-card {
  margin: 1rem 0;
}

.recognized-text {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.9rem;
  line-height: 1.6;
  color: #303133;
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 4px;
}

/* JSON操作 */
.json-actions {
  margin: 1rem 0;
  display: flex;
  gap: 0.5rem;
}

.json-card {
  background: #1e293b;
  color: #e2e8f0;
  max-height: 400px;
  overflow-y: auto;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ocr-record-list {
    padding: 1rem;
  }

  .card-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }
}
</style>