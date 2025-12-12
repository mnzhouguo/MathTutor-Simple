<template>
  <div class="history-list card">
    <div class="history-header">
      <h3>📚 OCR识别历史</h3>
      <button @click="refreshHistory" class="refresh-btn" :disabled="isLoading">
        🔄 刷新
      </button>
    </div>

    <div v-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>加载历史记录中...</p>
    </div>

    <div v-else-if="historyList.length === 0" class="empty-state">
      <div class="empty-icon">📝</div>
      <p>暂无识别历史记录</p>
      <small>上传图片进行OCR识别后，历史记录将显示在这里</small>
    </div>

    <div v-else class="history-content">
      <div
        v-for="record in historyList"
        :key="record.id"
        class="history-item"
        @click="selectRecord(record)"
        :class="{ active: selectedRecord && selectedRecord.id === record.id }"
      >
        <div class="item-header">
          <span class="item-id">#{{ record.id }}</span>
          <span class="item-confidence" v-if="record.confidence_score">
            置信度: {{ (record.confidence_score * 100).toFixed(1) }}%
          </span>
        </div>
        <div class="item-filename">{{ record.filename }}</div>
        <div class="item-preview">
          {{ getPreviewText(record.recognized_text) }}
        </div>
        <div class="item-footer">
          <span class="item-time">{{ formatTime(record.created_at) }}</span>
          <span class="item-words" v-if="record.words_count">
            {{ record.words_count }} 字
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'HistoryList',
  emits: ['record-selected'],
  setup(props, { emit }) {
    const historyList = ref([])
    const selectedRecord = ref(null)
    const isLoading = ref(false)

    const fetchHistory = async () => {
      try {
        isLoading.value = true
        const response = await fetch('/api/history')
        const data = await response.json()

        if (data.success) {
          historyList.value = data.data
        } else {
          console.error('获取历史记录失败:', data.error)
        }
      } catch (error) {
        console.error('请求失败:', error)
      } finally {
        isLoading.value = false
      }
    }

    const refreshHistory = () => {
      fetchHistory()
    }

    const selectRecord = (record) => {
      selectedRecord.value = record
      emit('record-selected', record)
    }

    const getPreviewText = (text) => {
      if (!text) return '无识别内容'
      const lines = text.split('\n').filter(line => line.trim())
      const firstLine = lines[0] || ''
      return firstLine.length > 50 ? firstLine.substring(0, 50) + '...' : firstLine
    }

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

    onMounted(() => {
      fetchHistory()
    })

    return {
      historyList,
      selectedRecord,
      isLoading,
      refreshHistory,
      selectRecord,
      getPreviewText,
      formatTime
    }
  }
}
</script>

<style scoped>
.history-list {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border: 2px solid #cbd5e1;
  max-height: 600px;
  overflow-y: auto;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #e2e8f0;
}

.history-header h3 {
  color: #1e293b;
  font-size: 1.3rem;
  margin: 0;
}

.refresh-btn {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.2s;
}

.refresh-btn:hover:not(:disabled) {
  background: #2563eb;
}

.refresh-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading-state, .empty-state {
  text-align: center;
  padding: 3rem 2rem;
  color: #64748b;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e5e7eb;
  border-top: 4px solid #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem auto;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.7;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.history-item {
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 1rem;
  cursor: pointer;
  transition: all 0.2s;
}

.history-item:hover {
  background: #f9fafb;
  border-color: #3b82f6;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.history-item.active {
  background: #eff6ff;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.item-id {
  font-weight: 600;
  color: #3b82f6;
  font-size: 0.9rem;
}

.item-confidence {
  font-size: 0.8rem;
  color: #059669;
  background: #ecfdf5;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
}

.item-filename {
  font-weight: 500;
  color: #374151;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
}

.item-preview {
  color: #6b7280;
  font-size: 0.9rem;
  line-height: 1.4;
  margin-bottom: 0.5rem;
  min-height: 1.2rem;
}

.item-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.8rem;
  color: #9ca3af;
}

.item-time {
  color: #6b7280;
}

.item-words {
  background: #f3f4f6;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }

  .refresh-btn {
    align-self: center;
  }

  .history-item {
    padding: 0.75rem;
  }

  .item-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .item-footer {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
}
</style>