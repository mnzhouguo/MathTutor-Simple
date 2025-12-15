<template>
  <div class="json-tree-node" :class="{ 'json-root': level === 0 }">
    <!-- 对象类型 -->
    <template v-if="isObject && !isArray">
      <div class="json-tree-line">
        <!-- 展开/折叠按钮 -->
        <span
          v-if="hasChildren"
          class="json-tree-toggle"
          :class="{ 'expanded': expanded, 'collapsed': !expanded }"
          @click="toggle"
        >
          <svg viewBox="0 0 16 16" width="12" height="12">
            <path
              v-if="expanded"
              d="M12.78 6.22a.75.75 0 010 1.06l-4.25 4.25a.75.75 0 01-1.06 0L3.22 7.28a.75.75 0 010-1.06l.75-.75a.75.75 0 011.06 0L8 8.44l2.97-2.97a.75.75 0 011.06 0l.75.75z"
              fill="currentColor"
            />
            <path
              v-else
              d="M6.22 12.78a.75.75 0 010-1.06l4.25-4.25a.75.75 0 011.06 0l4.25 4.25a.75.75 0 010 1.06l-.75.75a.75.75 0 01-1.06 0L8 7.56l-2.97 2.97a.75.75 0 01-1.06 0l-.75-.75z"
              fill="currentColor"
            />
          </svg>
        </span>
        <span v-else class="json-tree-spacer"></span>

        <!-- 对象开始括号 -->
        <span class="json-tree-bracket">{</span>
        <span v-if="!expanded && hasChildren" class="json-tree-info">
          {{ Object.keys(data).length }} keys
        </span>
        <span v-if="!expanded && hasChildren" class="json-tree-bracket">}</span>
      </div>

      <!-- 子节点容器 -->
      <div v-if="expanded && hasChildren" class="json-tree-children">
        <template v-for="(value, key) in data" :key="key">
          <JsonNode
            :data="value"
            :key-prop="key"
            :level="level + 1"
            :expanded="level < 1"
          />
        </template>
        <div class="json-tree-line json-tree-close">
          <span class="json-tree-spacer"></span>
          <span class="json-tree-bracket">}</span>
        </div>
      </div>
    </template>

    <!-- 数组类型 -->
    <template v-else-if="isArray">
      <div class="json-tree-line">
        <!-- 展开/折叠按钮 -->
        <span
          v-if="hasChildren"
          class="json-tree-toggle"
          :class="{ 'expanded': expanded, 'collapsed': !expanded }"
          @click="toggle"
        >
          <svg viewBox="0 0 16 16" width="12" height="12">
            <path
              v-if="expanded"
              d="M12.78 6.22a.75.75 0 010 1.06l-4.25 4.25a.75.75 0 01-1.06 0L3.22 7.28a.75.75 0 010-1.06l.75-.75a.75.75 0 011.06 0L8 8.44l2.97-2.97a.75.75 0 011.06 0l.75.75z"
              fill="currentColor"
            />
            <path
              v-else
              d="M6.22 12.78a.75.75 0 010-1.06l4.25-4.25a.75.75 0 011.06 0l4.25 4.25a.75.75 0 010 1.06l-.75.75a.75.75 0 01-1.06 0L8 7.56l-2.97 2.97a.75.75 0 01-1.06 0l-.75-.75z"
              fill="currentColor"
            />
          </svg>
        </span>
        <span v-else class="json-tree-spacer"></span>

        <!-- 数组开始括号 -->
        <span class="json-tree-bracket">[</span>
        <span v-if="!expanded && hasChildren" class="json-tree-info">
          {{ data.length }} items
        </span>
        <span v-if="!expanded && hasChildren" class="json-tree-bracket">]</span>
      </div>

      <!-- 子节点容器 -->
      <div v-if="expanded && hasChildren" class="json-tree-children">
        <template v-for="(item, index) in data" :key="index">
          <JsonNode
            :data="item"
            :key-prop="index"
            :level="level + 1"
            :expanded="level < 1"
          />
        </template>
        <div class="json-tree-line json-tree-close">
          <span class="json-tree-spacer"></span>
          <span class="json-tree-bracket">]</span>
        </div>
      </div>
    </template>

    <!-- 基础类型（原始值） -->
    <template v-else>
      <div class="json-tree-line json-tree-primitive">
        <span class="json-tree-spacer"></span>
        <span v-if="key !== null && key !== undefined" class="json-tree-key">
          "{{ key }}":
        </span>
        <span class="json-tree-value" :class="getValueClass(data)">
          {{ formatValue(data) }}
        </span>
      </div>
    </template>
  </div>
</template>

<script>
import { computed, ref } from 'vue'

export default {
  name: 'JsonNode',
  props: {
    data: {
      type: [Object, Array, String, Number, Boolean],
      required: true
    },
    keyProp: {
      type: [String, Number],
      default: null
    },
    level: {
      type: Number,
      default: 0
    },
    expanded: {
      type: Boolean,
      default: true
    }
  },
  setup(props) {
    const isExpanded = ref(props.expanded)

    const key = computed(() => props.keyProp)

    const isObject = computed(() => {
      return props.data !== null && typeof props.data === 'object' && !Array.isArray(props.data)
    })

    const isArray = computed(() => {
      return Array.isArray(props.data)
    })

    const hasChildren = computed(() => {
      if (isObject.value) {
        return Object.keys(props.data).length > 0
      }
      if (isArray.value) {
        return props.data.length > 0
      }
      return false
    })

    const toggle = () => {
      if (hasChildren.value) {
        isExpanded.value = !isExpanded.value
      }
    }

    const formatValue = (value) => {
      if (value === null) return 'null'
      if (value === undefined) return 'undefined'
      if (typeof value === 'string') return `"${value}"`
      if (typeof value === 'number') return value.toString()
      if (typeof value === 'boolean') return value.toString()
      return JSON.stringify(value)
    }

    const getValueClass = (value) => {
      if (value === null || value === undefined) return 'json-tree-null'
      if (typeof value === 'string') return 'json-tree-string'
      if (typeof value === 'number') return 'json-tree-number'
      if (typeof value === 'boolean') return 'json-tree-boolean'
      return 'json-tree-string'
    }

    return {
      key,
      isObject,
      isArray,
      hasChildren,
      expanded: isExpanded,
      toggle,
      formatValue,
      getValueClass
    }
  }
}
</script>

<style scoped>
/* JSON Tree 样式 - 参考VS Code和Chrome DevTools设计 */
.json-tree-node {
  font-family: 'SF Mono', 'Monaco', 'Cascadia Code', 'Roboto Mono', monospace;
  font-size: 12px;
  line-height: 1.5;
  color: #e2e8f0;
}

.json-tree-line {
  display: flex;
  align-items: center;
  min-height: 20px;
  white-space: nowrap;
  position: relative;
}

.json-tree-primitive {
  padding-left: 16px;
}

/* 缩进 - 每级缩进16px */
.json-tree-node:not(.json-root) {
  padding-left: 16px;
}

/* 展开/折叠按钮 */
.json-tree-toggle {
  width: 16px;
  height: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #60a5fa;
  background: transparent;
  border: none;
  border-radius: 3px;
  margin-right: 4px;
  transition: all 0.15s ease;
  flex-shrink: 0;
  user-select: none;
}

.json-tree-toggle:hover {
  background: rgba(96, 165, 250, 0.15);
  color: #93c5fd;
}

.json-tree-toggle svg {
  transition: transform 0.15s ease;
}

/* 占位符 - 对齐没有子节点的项目 */
.json-tree-spacer {
  width: 20px;
  display: inline-block;
  flex-shrink: 0;
}

/* 子节点容器 - 简化连接线实现 */
.json-tree-children {
  position: relative;
  margin-left: 12px;
  padding-left: 8px;
  border-left: 1px solid rgba(96, 165, 250, 0.2);
}

/* 闭合括号特殊样式 */
.json-tree-close {
  margin-left: -4px;
}

/* 语法高亮 */
.json-tree-key {
  color: #60a5fa;
  font-weight: 500;
  margin-right: 6px;
}

.json-tree-bracket {
  color: #a78bfa;
  font-weight: 500;
}

.json-tree-info {
  color: #9ca3af;
  font-style: italic;
  font-size: 11px;
  margin: 0 4px;
}

.json-tree-value {
  word-break: break-all;
}

.json-tree-string {
  color: #86efac;
}

.json-tree-number {
  color: #fbbf24;
}

.json-tree-boolean {
  color: #f87171;
}

.json-tree-null {
  color: #9ca3af;
  font-style: italic;
}

/* 折叠状态样式优化 */
.json-tree-toggle.collapsed {
  color: #64748b;
}

.json-tree-toggle.collapsed:hover {
  color: #60a5fa;
}

/* 间距调整 */
.json-tree-node:not(.json-root) + .json-tree-node:not(.json-root) {
  margin-top: 1px;
}

/* 选中状态（可选） */
.json-tree-line:hover {
  background: rgba(96, 165, 250, 0.05);
  border-radius: 3px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .json-tree-node {
    font-size: 11px;
  }

  .json-tree-toggle {
    width: 14px;
    height: 14px;
  }

  .json-tree-spacer {
    width: 18px;
  }
}

/* 动画效果 */
.json-tree-children {
  transition: all 0.2s ease;
  overflow: hidden;
}

/* 确保文本不会溢出 */
.json-tree-value {
  max-width: 100%;
  overflow-wrap: break-word;
  word-wrap: break-word;
}

/* 改善可读性的小调整 */
.json-tree-line.json-tree-primitive {
  margin-left: 4px;
}

/* 空对象/数组的特殊处理 */
.json-tree-line:has(+ .json-tree-children:empty) {
  opacity: 0.7;
}
</style>