<template>
  <div class="app">
    <header class="header">
      <h1>🧵 植鞣革套切规划工具</h1>
      <p class="subtitle">智能排版，省料省心</p>
    </header>

    <main class="main-content">
      <div class="left-panel">
        <PartForm
          :dead-zones="deadZones"
          @calculate="handleResult"
          @sheet-size-change="handleSheetSizeChange"
        />
      </div>
      <div class="right-panel">
        <PackingCanvas
          :result="packResult"
          :sheet-width="sheetWidth"
          :sheet-height="sheetHeight"
          v-model:dead-zones="deadZones"
        />
      </div>
    </main>

    <footer class="footer">
      <p>手工皮具工作室专用 · 牛皮套切优化</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import PartForm from './components/PartForm.vue'
import PackingCanvas from './components/PackingCanvas.vue'

const packResult = ref(null)
const sheetWidth = ref(2000)
const sheetHeight = ref(1500)
const deadZones = ref([])

const handleResult = (result) => {
  packResult.value = result
}

const handleSheetSizeChange = (size) => {
  sheetWidth.value = size.width
  sheetHeight.value = size.height
}

onMounted(() => {
  packResult.value = {
    sheet_width: 2000,
    sheet_height: 1500,
    utilization: 0,
    total_parts_area: 0,
    packed_count: 0,
    parts: []
  }
})
</script>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
  color: #fff;
  padding: 25px 40px;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.15);
}

.header h1 {
  font-size: 28px;
  font-weight: 600;
  margin-bottom: 5px;
}

.subtitle {
  font-size: 14px;
  opacity: 0.85;
}

.main-content {
  flex: 1;
  display: flex;
  gap: 25px;
  padding: 25px 40px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
}

.left-panel {
  width: 380px;
  flex-shrink: 0;
}

.right-panel {
  flex: 1;
  min-width: 0;
}

.footer {
  background: #e8dfd0;
  color: #8B7355;
  text-align: center;
  padding: 15px;
  font-size: 13px;
}

@media (max-width: 900px) {
  .main-content {
    flex-direction: column;
  }

  .left-panel {
    width: 100%;
  }
}
</style>
