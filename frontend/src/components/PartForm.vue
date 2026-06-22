<template>
  <div class="form-container">
    <h3>牛皮尺寸</h3>
    <div class="sheet-inputs">
      <div class="input-group">
        <label>长度 (mm)</label>
        <input type="number" v-model.number="sheetWidth" min="1" @input="emitSheetSize" />
      </div>
      <div class="input-group">
        <label>宽度 (mm)</label>
        <input type="number" v-model.number="sheetHeight" min="1" @input="emitSheetSize" />
      </div>
    </div>

    <h3 class="parts-title">零件列表</h3>
    <div class="parts-list">
      <div class="part-item" v-for="(part, index) in parts" :key="index">
        <div class="part-name">
          <label>名称</label>
          <input type="text" v-model="part.name" placeholder="如：包身正面" />
        </div>
        <div class="part-dim">
          <label>长</label>
          <input type="number" v-model.number="part.width" min="1" />
        </div>
        <div class="part-dim">
          <label>宽</label>
          <input type="number" v-model.number="part.height" min="1" />
        </div>
        <div class="part-qty">
          <label>数量</label>
          <input type="number" v-model.number="part.quantity" min="1" />
        </div>
        <button class="btn-delete" @click="removePart(index)" title="删除">
          ×
        </button>
      </div>
    </div>

    <button class="btn-add" @click="addPart">
      + 添加零件
    </button>

    <button class="btn-calculate" @click="calculate" :disabled="loading">
      {{ loading ? '计算中...' : '开始排版' }}
    </button>

    <p class="error-msg" v-if="error">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  deadZones: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['calculate', 'sheetSizeChange'])

const sheetWidth = ref(2000)
const sheetHeight = ref(1500)
const loading = ref(false)
const error = ref('')

const parts = ref([
  { name: '包身正面', width: 300, height: 250, quantity: 1 },
  { name: '包身背面', width: 300, height: 250, quantity: 1 },
  { name: '包底', width: 300, height: 100, quantity: 1 },
  { name: '侧片', width: 250, height: 100, quantity: 2 },
  { name: '提手', width: 50, height: 400, quantity: 2 },
  { name: '口袋盖', width: 150, height: 100, quantity: 1 }
])

const emitSheetSize = () => {
  emit('sheetSizeChange', { width: sheetWidth.value, height: sheetHeight.value })
}

const addPart = () => {
  parts.value.push({
    name: `零件${parts.value.length + 1}`,
    width: 100,
    height: 100,
    quantity: 1
  })
}

const removePart = (index) => {
  if (parts.value.length > 1) {
    parts.value.splice(index, 1)
  }
}

const calculate = async () => {
  error.value = ''
  loading.value = true

  try {
    const response = await fetch('/api/pack', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        sheet_width: sheetWidth.value,
        sheet_height: sheetHeight.value,
        parts: parts.value,
        dead_zones: props.deadZones
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.error || '计算失败')
    }

    emit('calculate', data)
  } catch (e) {
    error.value = e.message || '网络错误，请检查后端服务是否启动'
  } finally {
    loading.value = false
  }
}

emitSheetSize()
</script>

<style scoped>
.form-container {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 20px;
}

h3 {
  color: #5D3A1A;
  font-size: 18px;
  margin-bottom: 15px;
}

.parts-title {
  margin-top: 25px;
}

.sheet-inputs {
  display: flex;
  gap: 15px;
}

.input-group {
  flex: 1;
}

label {
  display: block;
  font-size: 13px;
  color: #666;
  margin-bottom: 5px;
}

input[type="number"],
input[type="text"] {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

input[type="number"]:focus,
input[type="text"]:focus {
  border-color: #8B4513;
}

.parts-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 400px;
  overflow-y: auto;
  padding-right: 5px;
}

.part-item {
  display: flex;
  gap: 8px;
  align-items: flex-end;
  padding: 12px;
  background: #f9f6f0;
  border-radius: 6px;
  border: 1px solid #e8e0d0;
}

.part-name {
  flex: 2;
}

.part-dim {
  flex: 1;
  min-width: 60px;
}

.part-qty {
  flex: 0.8;
  min-width: 50px;
}

.btn-delete {
  width: 28px;
  height: 28px;
  border: none;
  background: #e74c3c;
  color: #fff;
  border-radius: 4px;
  cursor: pointer;
  font-size: 18px;
  line-height: 1;
  padding: 0;
  transition: background 0.2s;
}

.btn-delete:hover {
  background: #c0392b;
}

.btn-add {
  width: 100%;
  margin-top: 12px;
  padding: 10px;
  background: #f0e6d6;
  color: #8B4513;
  border: 1px dashed #c4a574;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-add:hover {
  background: #e8dcc8;
}

.btn-calculate {
  width: 100%;
  margin-top: 20px;
  padding: 12px;
  background: #8B4513;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 500;
  transition: background 0.2s;
}

.btn-calculate:hover:not(:disabled) {
  background: #6d3610;
}

.btn-calculate:disabled {
  background: #c4a574;
  cursor: not-allowed;
}

.error-msg {
  color: #e74c3c;
  font-size: 13px;
  margin-top: 10px;
  text-align: center;
}
</style>
