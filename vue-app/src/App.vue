<template>
  <div id="app">
    <div class="header">
      <h1>🧮 OCR文字识别系统</h1>
      <p>上传图片进行OCR文字识别，查看识别结果和原始数据</p>
    </div>

    <div class="main-content">
      <OcrRecordList />
    </div>
  </div>
</template>

<script>
import OcrRecordList from './components/OcrRecordList.vue'

export default {
  name: 'App',
  components: {
    OcrRecordList
  },
  setup() {
    return {}
  }
}
</script>

<style scoped>
#app {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 2rem;
}

.header {
  text-align: center;
  margin-bottom: 3rem;
  color: white;
}

.header h1 {
  font-size: 2.5rem;
  margin: 0 0 1rem 0;
  text-shadow: 0 2px 4px rgba(0,0,0,0.3);
}

.header p {
  font-size: 1.2rem;
  margin: 0;
  opacity: 0.9;
}

.main-content {
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  padding: 0 1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  #app {
    padding: 1rem;
  }

  .header h1 {
    font-size: 2rem;
  }

  .header p {
    font-size: 1rem;
  }
}
</style>