<template>
  <div class="card upload-section">
    <h2>📷 上传题目</h2>

    <div
      class="upload-area"
      :class="{ dragover: isDragOver }"
      @click="triggerFileInput"
      @dragover.prevent="handleDragOver"
      @dragleave="handleDragLeave"
      @drop.prevent="handleDrop"
    >
      <div class="upload-icon">📸</div>
      <div class="upload-text">点击或拖拽图片到此处</div>
      <div class="upload-hint">支持 JPG、PNG 格式，最大 16MB</div>
      <input
        ref="fileInput"
        type="file"
        class="file-input"
        accept="image/*"
        @change="handleFileSelect"
      >
    </div>

    <div v-if="previewUrl" class="image-preview">
      <img :src="previewUrl" class="preview-img" alt="题目预览">
    </div>

    <div class="text-input">
      <textarea
        v-model="problemText"
        placeholder="可选：如果图片中有不清楚的文字，可以在这里补充..."
      ></textarea>
    </div>

    <button
      class="solve-button"
      :disabled="!selectedFile || isLoading"
      @click="handleSolve"
    >
      🚀 开始解题
    </button>

    <div
      v-if="errorMessage"
      class="error-message active"
    >
      {{ errorMessage }}
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'UploadSection',
  emits: ['solve'],
  setup(props, { emit }) {
    const fileInput = ref(null)
    const selectedFile = ref(null)
    const previewUrl = ref('')
    const problemText = ref('')
    const isDragOver = ref(false)
    const errorMessage = ref('')
    const isLoading = ref(false)

    const triggerFileInput = () => {
      fileInput.value.click()
    }

    const handleFileSelect = (event) => {
      const file = event.target.files[0]
      handleFile(file)
    }

    const handleDragOver = () => {
      isDragOver.value = true
    }

    const handleDragLeave = () => {
      isDragOver.value = false
    }

    const handleDrop = (event) => {
      isDragOver.value = false
      const file = event.dataTransfer.files[0]
      if (file && file.type.startsWith('image/')) {
        handleFile(file)
      }
    }

    const handleFile = (file) => {
      if (!file || !file.type.startsWith('image/')) {
        showError('请选择图片文件')
        return
      }

      if (file.size > 16 * 1024 * 1024) {
        showError('文件大小不能超过 16MB')
        return
      }

      selectedFile.value = file
      errorMessage.value = ''

      // 显示预览
      const reader = new FileReader()
      reader.onload = (e) => {
        previewUrl.value = e.target.result
      }
      reader.readAsDataURL(file)
    }

    const showError = (message) => {
      errorMessage.value = message
      setTimeout(() => {
        errorMessage.value = ''
      }, 5000)
    }

    const handleSolve = () => {
      if (!selectedFile.value) {
        showError('请先选择图片')
        return
      }

      emit('solve', {
        file: selectedFile.value,
        text: problemText.value
      })
    }

    const setLoading = (loading) => {
      isLoading.value = loading
    }

    return {
      fileInput,
      selectedFile,
      previewUrl,
      problemText,
      isDragOver,
      errorMessage,
      isLoading,
      triggerFileInput,
      handleFileSelect,
      handleDragOver,
      handleDragLeave,
      handleDrop,
      handleSolve,
      setLoading
    }
  }
}
</script>