<template>
  <div id="app">
    <!-- 顶部导航栏 -->
    <nav class="navbar">
      <div class="navbar-brand">
        <h1 class="brand-title">
          <span class="brand-icon">🧮</span>
          <span>智能题库系统</span>
        </h1>
      </div>

      <!-- 导航菜单 -->
      <div class="nav-menu">
        <div
          class="nav-item"
          :class="{ active: currentPage === 'ocr' }"
          @click="switchPage('ocr')"
        >
          <span class="nav-icon">📚</span>
          <span class="nav-text">题库</span>
        </div>

        <div
          class="nav-item"
          :class="{ active: currentPage === 'knowledge' }"
          @click="switchPage('knowledge')"
        >
          <span class="nav-icon">💡</span>
          <span class="nav-text">知识点</span>
        </div>

        <div
          class="nav-item"
          :class="{ active: currentPage === 'math' }"
          @click="switchPage('math')"
        >
          <span class="nav-icon">🧮</span>
          <span class="nav-text">数学解题</span>
        </div>

        <div
          class="nav-item"
          :class="{ active: currentPage === 'translate' }"
          @click="switchPage('translate')"
        >
          <span class="nav-icon">🌐</span>
          <span class="nav-text">文档翻译</span>
        </div>

        <div
          class="nav-item"
          :class="{ active: currentPage === 'tools' }"
          @click="switchPage('tools')"
        >
          <span class="nav-icon">🔧</span>
          <span class="nav-text">工具箱</span>
        </div>

        <div
          class="nav-item"
          :class="{ active: currentPage === 'history' }"
          @click="switchPage('history')"
        >
          <span class="nav-icon">📊</span>
          <span class="nav-text">历史记录</span>
        </div>
      </div>

      <!-- 用户区域 -->
      <div class="user-area">
        <el-tooltip content="系统设置" placement="bottom">
          <div class="user-action" @click="openSettings">
            <el-icon><Setting /></el-icon>
          </div>
        </el-tooltip>
      </div>
    </nav>

    <!-- 页面描述栏 -->
    <div class="page-header">
      <div class="header-content">
        <h2 class="page-title">{{ getPageTitle() }}</h2>
        <p class="page-description">{{ getPageDescription() }}</p>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- OCR识别页面 -->
      <div v-if="currentPage === 'ocr'" class="page-content">
        <OcrRecordList />
      </div>

      <!-- 知识点页面 -->
      <div v-else-if="currentPage === 'knowledge'" class="page-content">
        <KnowledgePoints />
      </div>

      <!-- 数学解题页面 -->
      <div v-else-if="currentPage === 'math'" class="page-content">
        <div class="coming-soon">
          <div class="coming-soon-icon">🚧</div>
          <h3>数学解题功能</h3>
          <p>智能数学题目识别与解题功能正在开发中...</p>
          <el-button type="primary" @click="switchPage('ocr')">
            先体验题库功能
          </el-button>
        </div>
      </div>

      <!-- 文档翻译页面 -->
      <div v-else-if="currentPage === 'translate'" class="page-content">
        <div class="coming-soon">
          <div class="coming-soon-icon">🌐</div>
          <h3>文档翻译功能</h3>
          <p>多语言文档翻译功能正在开发中...</p>
          <el-button type="primary" @click="switchPage('ocr')">
            先体验题库功能
          </el-button>
        </div>
      </div>

      <!-- 工具箱页面 -->
      <div v-else-if="currentPage === 'tools'" class="page-content">
        <div class="tools-grid">
          <div class="tool-card" @click="switchPage('ocr')">
            <div class="tool-icon">📚</div>
            <h4>题库管理</h4>
            <p>上传题目图片，智能识别文字内容</p>
          </div>

          <div class="tool-card disabled">
            <div class="tool-icon">📝</div>
            <h4>文档格式转换</h4>
            <p>PDF/Word/Excel格式互转</p>
            <el-tag size="small" type="warning">即将推出</el-tag>
          </div>

          <div class="tool-card disabled">
            <div class="tool-icon">🔍</div>
            <h4>文字校对</h4>
            <p>智能文本纠错和优化</p>
            <el-tag size="small" type="warning">即将推出</el-tag>
          </div>

          <div class="tool-card disabled">
            <div class="tool-icon">📊</div>
            <h4>数据提取</h4>
            <p>从文档中结构化提取数据</p>
            <el-tag size="small" type="warning">即将推出</el-tag>
          </div>

          <div class="tool-card disabled">
            <div class="tool-icon">🗜️</div>
            <h4>文件压缩</h4>
            <p>智能压缩图片和文档</p>
            <el-tag size="small" type="warning">即将推出</el-tag>
          </div>

          <div class="tool-card disabled">
            <div class="tool-icon">🔐</div>
            <h4>文档加密</h4>
            <p>保护敏感文档内容</p>
            <el-tag size="small" type="warning">即将推出</el-tag>
          </div>
        </div>
      </div>

      <!-- 历史记录页面 -->
      <div v-else-if="currentPage === 'history'" class="page-content">
        <div class="coming-soon">
          <div class="coming-soon-icon">📊</div>
          <h3>历史记录分析</h3>
          <p>详细的历史数据统计和分析功能正在开发中...</p>
          <el-button type="primary" @click="switchPage('ocr')">
            查看题库记录
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Setting } from '@element-plus/icons-vue'
import OcrRecordList from './components/OcrRecordList.vue'
import KnowledgePoints from './components/KnowledgePoints.vue'

export default {
  name: 'App',
  components: {
    OcrRecordList,
    KnowledgePoints,
    Setting
  },
  setup() {
    const currentPage = ref('ocr')

    // 页面配置
    const pageConfig = {
      ocr: {
        title: '题库管理',
        description: '上传题目图片，智能识别文字内容，管理和查看题库记录'
      },
      knowledge: {
        title: '知识点体系',
        description: '七年级数学压轴题核心知识点，包含具体考点和解题方法'
      },
      math: {
        title: '数学解题',
        description: '智能识别数学题目并提供详细的解题步骤'
      },
      translate: {
        title: '文档翻译',
        description: '支持多语言文档翻译，保持格式和排版'
      },
      tools: {
        title: '工具箱',
        description: '丰富的文档处理工具，提升工作效率'
      },
      history: {
        title: '历史记录',
        description: '查看和管理您的文档处理历史记录'
      }
    }

    // 切换页面
    const switchPage = (page) => {
      currentPage.value = page
      console.log('切换到页面:', page)
    }

    // 获取页面标题
    const getPageTitle = () => {
      return pageConfig[currentPage.value]?.title || '智能题库系统'
    }

    // 获取页面描述
    const getPageDescription = () => {
      return pageConfig[currentPage.value]?.description || ''
    }

    // 打开设置
    const openSettings = () => {
      ElMessage.info('设置功能正在开发中...')
    }

    return {
      currentPage,
      switchPage,
      getPageTitle,
      getPageDescription,
      openSettings,
      Setting
    }
  }
}
</script>

<style scoped>
#app {
  min-height: 100vh;
  background: linear-gradient(135deg, #f0f2f5 0%, #e8edf5 100%);
}

/* 顶部导航栏 */
.navbar {
  background: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 2rem;
  height: 64px;
}

.navbar-brand {
  flex-shrink: 0;
}

.brand-title {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.5rem;
  font-weight: 700;
  color: #1e293b;
  background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.brand-icon {
  font-size: 1.8rem;
  -webkit-text-fill-color: initial;
}

/* 导航菜单 */
.nav-menu {
  display: flex;
  gap: 0.5rem;
  flex: 1;
  justify-content: center;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #64748b;
  font-weight: 500;
  position: relative;
}

.nav-item:hover {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
  transform: translateY(-1px);
}

.nav-item.active {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.nav-icon {
  font-size: 1.2rem;
}

.nav-text {
  font-size: 0.9rem;
}

/* 用户区域 */
.user-area {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.user-action {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #64748b;
}

.user-action:hover {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
}

/* 页面描述栏 */
.page-header {
  background: white;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  padding: 1.5rem 2rem;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  margin: 0 0 0.5rem 0;
  font-size: 1.8rem;
  font-weight: 600;
  color: #1e293b;
}

.page-description {
  margin: 0;
  color: #64748b;
  font-size: 1rem;
}

/* 主要内容区域 */
.main-content {
  padding: 2rem;
}

.page-content {
  max-width: 1200px;
  margin: 0 auto;
}

/* 即将推出页面 */
.coming-soon {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.coming-soon-icon {
  font-size: 4rem;
  margin-bottom: 1.5rem;
  opacity: 0.8;
}

.coming-soon h3 {
  margin: 0 0 1rem 0;
  font-size: 1.5rem;
  color: #1e293b;
  font-weight: 600;
}

.coming-soon p {
  margin: 0 0 2rem 0;
  color: #64748b;
  font-size: 1rem;
}

/* 工具箱页面 */
.tools-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
  padding: 1rem 0;
}

.tool-card {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid rgba(0, 0, 0, 0.05);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  position: relative;
}

.tool-card:hover:not(.disabled) {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: rgba(59, 130, 246, 0.2);
}

.tool-card.disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.tool-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
  display: block;
}

.tool-card h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  color: #1e293b;
  font-weight: 600;
}

.tool-card p {
  margin: 0 0 1rem 0;
  color: #64748b;
  font-size: 0.9rem;
  line-height: 1.5;
}

.tool-card .el-tag {
  position: absolute;
  top: 1rem;
  right: 1rem;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .navbar {
    padding: 0 1.5rem;
  }

  .nav-item {
    padding: 0.75rem 0.875rem;
  }
}

@media (max-width: 992px) {
  .navbar {
    padding: 0 1rem;
  }

  .nav-menu {
    gap: 0.25rem;
  }

  .nav-item {
    padding: 0.75rem 0.75rem;
  }

  .nav-text {
    font-size: 0.85rem;
  }
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    height: auto;
    padding: 1rem;
    gap: 1rem;
  }

  .navbar-brand {
    width: 100%;
  }

  .brand-title {
    font-size: 1.3rem;
    justify-content: center;
  }

  .nav-menu {
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.5rem;
  }

  .nav-item {
    flex: 1;
    min-width: 100px;
    justify-content: center;
    padding: 0.5rem 0.75rem;
  }

  .nav-text {
    font-size: 0.8rem;
  }

  .user-area {
    width: 100%;
    justify-content: center;
  }

  .page-header {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.5rem;
  }

  .main-content {
    padding: 1rem;
  }

  .tools-grid {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .tool-card {
    padding: 1.5rem;
  }

  .coming-soon {
    padding: 2rem 1rem;
  }
}

@media (max-width: 480px) {
  .brand-title {
    font-size: 1.1rem;
  }

  .nav-icon {
    font-size: 1rem;
  }

  .nav-text {
    display: none;
  }

  .nav-item {
    padding: 0.75rem;
    min-width: 60px;
  }
}
</style>