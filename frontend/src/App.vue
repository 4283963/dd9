<template>
  <div class="app">
    <header class="header">
      <h1>🧵 植鞣革套切规划工具</h1>
      <p class="subtitle">智能排版，省料省心</p>
    </header>

    <main class="main-content">
      <div class="left-panel">
        <PartForm @calculate="handleResult" />
      </div>
      <div class="right-panel">
        <PackingCanvas :result="packResult" />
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

const handleResult = (result) => {
  packResult.value = result
}

onMounted(() => {
  const defaultParts = [
    { name: '包身正面', width: 300, height: 250, quantity: 1 },
    { name: '包身背面', width: 300, height: 250, quantity: 1 },
    { name: '包底', width: 300, height: 100, quantity: 1 },
    { name: '侧片', width: 250, height: 100, quantity: 2 },
    { name: '提手', width: 50, height: 400, quantity: 2 },
    { name: '口袋盖', width: 150, height: 100, quantity: 1 }
  ]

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
