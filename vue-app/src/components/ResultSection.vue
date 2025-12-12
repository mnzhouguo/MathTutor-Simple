<template>
  <div class="card result-section">
    <h2>🔍 OCR识别结果</h2>

    <!-- OCR识别结果 -->
    <OCRResult :ocr-info="result.ocr_info" v-if="hasOcrInfo" />

    <div class="loading" :class="{ active: isLoading }">
      <div class="spinner"></div>
      <p class="loading-text" :class="{ typing: isTyping }">{{ loadingText }}</p>
    </div>

    <!-- 空状态提示 -->
    <div v-if="!isLoading && !hasOcrInfo" class="empty-state">
      <div class="empty-icon">📷</div>
      <p>请上传图片进行OCR文字识别</p>
      <small>支持识别中文、英文和数学公式</small>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import OCRResult from './OCRResult.vue'

export default {
  name: 'ResultSection',
  components: {
    OCRResult
  },
  props: {
    isLoading: {
      type: Boolean,
      default: false
    },
    loadingText: {
      type: String,
      default: '正在识别图片，请稍候...'
    },
    result: {
      type: Object,
      default: () => ({})
    }
  },
  setup(props) {
    const isTyping = ref(false)
    const showCursor = ref(false)

    const hasOcrInfo = computed(() => {
      return props.result && props.result.ocr_info && props.result.ocr_info.recognized_text
    })

    const hasResults = computed(() => {
      return Object.keys(props.result).length > 0
    })

    // 监听loading文本变化，添加打字效果
    watch(() => props.loadingText, (newText) => {
      if (newText && props.isLoading) {
        isTyping.value = true
        setTimeout(() => {
          isTyping.value = false
        }, 1000)
      }
    })

    return {
      isTyping,
      showCursor,
      hasOcrInfo,
      hasResults
    }
  }
}
</script>

<style scoped>
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  color: #64748b;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
  opacity: 0.7;
}

.empty-state p {
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  color: #374151;
}

.empty-state small {
  color: #9ca3af;
  font-size: 0.9rem;
}

/* 加载动画样式 */
.loading {
  text-align: center;
  padding: 3rem 2rem;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.loading.active {
  opacity: 1;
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

.loading-text {
  color: #6b7280;
  font-size: 1rem;
  margin: 0;
  transition: all 0.3s ease;
}

.loading-text.typing {
  color: #3b82f6;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .empty-state {
    padding: 3rem 1rem;
  }

  .empty-icon {
    font-size: 3rem;
  }

  .empty-state p {
    font-size: 1rem;
  }
}
</style>