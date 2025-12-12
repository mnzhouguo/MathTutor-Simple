<template>
  <div class="ocr-result card">
    <div class="ocr-header">
      <h3>🔍 OCR识别结果</h3>
      <div class="ocr-confidence" v-if="ocrInfo">
        <span class="confidence-label">识别置信度:</span>
        <div class="confidence-bar">
          <div class="confidence-fill" :style="{ width: `${confidencePercentage}%` }"></div>
        </div>
        <span class="confidence-value">{{ (ocrInfo.ocr_confidence * 100).toFixed(1) }}%</span>
      </div>
    </div>

    <div class="ocr-content" v-if="ocrInfo && ocrInfo.recognized_text">
      <div class="recognized-text-section">
        <h4>📝 识别的文字内容</h4>
        <div class="recognized-text">
          <div v-for="(line, index) in textLines" :key="index" class="text-line">
            {{ line }}
          </div>
        </div>
      </div>

      <div class="ocr-stats" v-if="ocrInfo">
        <div class="stat-item">
          <span class="stat-label">识别字数:</span>
          <span class="stat-value">{{ ocrInfo.words_count }} 个</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">处理时间:</span>
          <span class="stat-value">{{ ocrInfo.processing_time }} 秒</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">处理状态:</span>
          <span class="stat-value success">✅ 识别成功</span>
        </div>
      </div>
    </div>

    <div class="ocr-empty" v-else-if="!ocrInfo">
      <div class="empty-icon">📷</div>
      <p>请上传图片进行OCR识别</p>
    </div>

    <div class="ocr-error" v-else>
      <div class="error-icon">⚠️</div>
      <p>OCR识别失败或未识别到文字内容</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'OCRResult',
  props: {
    ocrInfo: {
      type: Object,
      default: null
    }
  },
  computed: {
    confidencePercentage() {
      return this.ocrInfo ? Math.min(this.ocrInfo.ocr_confidence * 100, 100) : 0
    },
    textLines() {
      if (!this.ocrInfo || !this.ocrInfo.recognized_text) return []

      // 按行分割文本，过滤空行
      return this.ocrInfo.recognized_text
        .split('\n')
        .filter(line => line.trim().length > 0)
    }
  }
}
</script>

<style scoped>
.ocr-result {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border: 2px solid #cbd5e1;
  margin-bottom: 2rem;
}

.ocr-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #e2e8f0;
  flex-wrap: wrap;
  gap: 1rem;
}

.ocr-header h3 {
  color: #1e293b;
  font-size: 1.3rem;
  margin: 0;
}

.ocr-confidence {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
}

.confidence-label {
  color: #64748b;
  font-weight: 500;
}

.confidence-bar {
  width: 100px;
  height: 8px;
  background: #e2e8f0;
  border-radius: 4px;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  background: linear-gradient(90deg, #ef4444 0%, #f59e0b 50%, #10b981 100%);
  transition: width 0.3s ease;
}

.confidence-value {
  color: #059669;
  font-weight: 600;
  min-width: 50px;
}

.recognized-text-section {
  margin-bottom: 1.5rem;
}

.recognized-text-section h4 {
  color: #374151;
  font-size: 1.1rem;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.recognized-text {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  border: 1px solid #d1d5db;
  font-size: 1.1rem;
  line-height: 1.8;
  color: #1f2937;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  min-height: 80px;
}

.text-line {
  margin: 0.5rem 0;
  padding: 0.25rem 0;
  border-bottom: 1px solid transparent;
}

.text-line:hover {
  background: #f9fafb;
  border-radius: 4px;
}

.ocr-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  padding: 1rem;
  background: #f1f5f9;
  border-radius: 8px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 1rem;
  background: white;
  border-radius: 6px;
  border: 1px solid #e2e8f0;
}

.stat-label {
  color: #64748b;
  font-weight: 500;
  font-size: 0.9rem;
}

.stat-value {
  color: #1e293b;
  font-weight: 600;
}

.stat-value.success {
  color: #10b981;
}

.ocr-empty, .ocr-error {
  text-align: center;
  padding: 3rem 2rem;
  color: #64748b;
}

.empty-icon, .error-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.error-icon {
  color: #f59e0b;
}

.ocr-empty p, .ocr-error p {
  margin: 0;
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ocr-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }

  .ocr-confidence {
    align-self: stretch;
  }

  .ocr-stats {
    grid-template-columns: 1fr;
  }

  .recognized-text {
    padding: 1rem;
    font-size: 1rem;
  }
}
</style>