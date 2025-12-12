<template>
  <div class="json-viewer card">
    <div class="json-header">
      <h3>🔍 OCR原始数据</h3>
      <div class="json-actions">
        <button @click="expandAll" class="action-btn">展开全部</button>
        <button @click="collapseAll" class="action-btn">收起全部</button>
        <button @click="copyJson" class="action-btn">📋 复制</button>
      </div>
    </div>

    <div v-if="!jsonData" class="empty-state">
      <div class="empty-icon">📄</div>
      <p>请选择一条历史记录查看原始JSON数据</p>
    </div>

    <div v-else class="json-content">
      <JsonNode
        :data="jsonData"
        :key="keyUpdate"
        :expanded="true"
        :level="0"
      />
    </div>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import JsonNode from './JsonNode.vue'

export default {
  name: 'JsonViewer',
  components: {
    JsonNode
  },
  props: {
    record: {
      type: Object,
      default: null
    }
  },
  setup(props) {
    const jsonData = ref(null)
    const keyUpdate = ref(0)

    const parseJson = (jsonString) => {
      try {
        return JSON.parse(jsonString)
      } catch (e) {
        console.error('JSON解析失败:', e)
        return { error: 'Invalid JSON', raw: jsonString }
      }
    }

    const expandAll = () => {
      const nodes = document.querySelectorAll('.json-node')
      nodes.forEach(node => {
        const toggle = node.querySelector('.toggle')
        const content = node.querySelector('.node-content')
        if (toggle && content && content.style.display === 'none') {
          toggle.click()
        }
      })
    }

    const collapseAll = () => {
      const nodes = document.querySelectorAll('.json-node')
      nodes.forEach(node => {
        const toggle = node.querySelector('.toggle')
        const content = node.querySelector('.node-content')
        if (toggle && content && content.style.display !== 'none') {
          toggle.click()
        }
      })
    }

    const copyJson = async () => {
      try {
        const jsonString = JSON.stringify(jsonData.value, null, 2)
        await navigator.clipboard.writeText(jsonString)

        // 显示复制成功提示
        const button = event.target
        const originalText = button.textContent
        button.textContent = '✅ 已复制'
        button.style.background = '#10b981'

        setTimeout(() => {
          button.textContent = originalText
          button.style.background = ''
        }, 2000)
      } catch (err) {
        console.error('复制失败:', err)
      }
    }

    watch(() => props.record, (newRecord) => {
      if (newRecord && newRecord.raw_json) {
        jsonData.value = parseJson(newRecord.raw_json)
        keyUpdate.value += 1 // 强制重新渲染
      } else {
        jsonData.value = null
      }
    }, { immediate: true })

    return {
      jsonData,
      keyUpdate,
      expandAll,
      collapseAll,
      copyJson
    }
  }
}
</script>

<style scoped>
.json-viewer {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  border: 2px solid #cbd5e1;
  max-height: 600px;
  overflow-y: auto;
}

.json-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #e2e8f0;
  flex-wrap: wrap;
  gap: 1rem;
}

.json-header h3 {
  color: #1e293b;
  font-size: 1.3rem;
  margin: 0;
}

.json-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.action-btn {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 0.4rem 0.8rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
  transition: background 0.2s;
}

.action-btn:hover {
  background: #2563eb;
}

.empty-state {
  text-align: center;
  padding: 3rem 2rem;
  color: #64748b;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.7;
}

.json-content {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.9rem;
  line-height: 1.5;
  background: #1e293b;
  border-radius: 8px;
  padding: 1rem;
  overflow-x: auto;
  color: #e2e8f0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .json-header {
    flex-direction: column;
    align-items: stretch;
    gap: 1rem;
  }

  .json-actions {
    justify-content: center;
  }

  .json-content {
    font-size: 0.8rem;
    padding: 0.75rem;
  }
}
</style>