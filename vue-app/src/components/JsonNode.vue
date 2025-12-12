<template>
  <div class="json-node" :style="{ paddingLeft: level * 20 + 'px' }">
    <div v-if="isObject && !isArray" class="node-line">
      <span
        class="toggle"
        @click="toggle"
        :class="{ 'expanded': expanded, 'collapsed': !expanded }"
      >
        {{ expanded ? '▼' : '▶' }}
      </span>
      <span class="key-bracket">{</span>
      <span class="info-text" v-if="!expanded">
        {{ Object.keys(data).length }} keys
      </span>
      <span class="key-bracket" v-if="!expanded">}</span>
    </div>

    <div v-else-if="isArray" class="node-line">
      <span
        class="toggle"
        @click="toggle"
        :class="{ 'expanded': expanded, 'collapsed': !expanded }"
      >
        {{ expanded ? '▼' : '▶' }}
      </span>
      <span class="key-bracket">[</span>
      <span class="info-text" v-if="!expanded">
        {{ data.length }} items
      </span>
      <span class="key-bracket" v-if="!expanded">]</span>
    </div>

    <div v-else class="node-line primitive">
      <span v-if="key" class="key">"{{ key}}": </span>
      <span :class="getValueClass(data)">{{ formatValue(data) }}</span>
    </div>

    <div v-if="expanded && (isObject || isArray)" class="node-content">
      <template v-if="isObject">
        <JsonNode
          v-for="(value, key) in data"
          :key="key"
          :data="value"
          :key-prop="key"
          :level="level + 1"
          :expanded="level < 2"
        />
        <div class="node-line" :style="{ paddingLeft: level * 20 + 'px' }">
          <span class="key-bracket">}</span>
        </div>
      </template>

      <template v-else-if="isArray">
        <JsonNode
          v-for="(item, index) in data"
          :key="index"
          :data="item"
          :key-prop="index"
          :level="level + 1"
          :expanded="level < 1"
        />
        <div class="node-line" :style="{ paddingLeft: level * 20 + 'px' }">
          <span class="key-bracket">]</span>
        </div>
      </template>
    </div>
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

    const toggle = () => {
      if (isObject.value || isArray.value) {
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
      if (value === null || value === undefined) return 'value-null'
      if (typeof value === 'string') return 'value-string'
      if (typeof value === 'number') return 'value-number'
      if (typeof value === 'boolean') return 'value-boolean'
      return 'value-object'
    }

    return {
      key,
      isObject,
      isArray,
      expanded: isExpanded,
      toggle,
      formatValue,
      getValueClass
    }
  }
}
</script>

<style scoped>
.json-node {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  white-space: nowrap;
}

.node-line {
  display: flex;
  align-items: center;
  padding: 2px 0;
}

.node-line.primitive {
  padding: 2px 0;
}

.toggle {
  cursor: pointer;
  color: #60a5fa;
  margin-right: 8px;
  font-size: 12px;
  width: 16px;
  display: inline-block;
  text-align: center;
  user-select: none;
}

.toggle:hover {
  color: #93c5fd;
}

.key {
  color: #f87171;
  margin-right: 8px;
}

.key-bracket {
  color: #a78bfa;
}

.info-text {
  color: #9ca3af;
  margin-left: 8px;
  font-style: italic;
}

.value-string {
  color: #86efac;
}

.value-number {
  color: #fbbf24;
}

.value-boolean {
  color: #f472b6;
}

.value-null {
  color: #9ca3af;
}

.value-object {
  color: #60a5fa;
}

/* 滚动条样式 */
.json-viewer::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.json-viewer::-webkit-scrollbar-track {
  background: #374151;
  border-radius: 4px;
}

.json-viewer::-webkit-scrollbar-thumb {
  background: #6b7280;
  border-radius: 4px;
}

.json-viewer::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>