<template>
  <div class="canvas-container">
    <div class="canvas-header">
      <h3>牛皮排版预览</h3>
      <div class="canvas-tools" v-if="sheetWidth > 0">
        <button
          class="tool-btn"
          :class="{ active: drawMode }"
          @click="drawMode = !drawMode"
        >
          {{ drawMode ? '📌 标记瑕疵中' : '📌 标记瑕疵' }}
        </button>
        <button
          class="tool-btn clear-btn"
          @click="clearDeadZones"
          v-if="deadZones.length > 0"
        >
          🗑 清除死区
        </button>
      </div>
      <div class="stats" v-if="result">
        <span class="stat-item">
          <span class="stat-label">利用率：</span>
          <span class="stat-value">{{ result.utilization }}%</span>
        </span>
        <span class="stat-item">
          <span class="stat-label">已排零件：</span>
          <span class="stat-value">{{ result.packed_count }} 个</span>
        </span>
      </div>
    </div>
    <div class="canvas-wrapper">
      <canvas
        ref="canvasRef"
        :width="canvasWidth"
        :height="canvasHeight"
        :class="{ 'draw-mode': drawMode }"
        @mousedown="onMouseDown"
        @mousemove="onMouseMove"
        @mouseup="onMouseUp"
        @mouseleave="onMouseUp"
      ></canvas>
      <div class="draw-hint" v-if="drawMode">在牛皮上拖拽框选瑕疵区域，再次点击按钮退出标记模式</div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed } from 'vue'

const props = defineProps({
  result: {
    type: Object,
    default: null
  },
  sheetWidth: {
    type: Number,
    default: 0
  },
  sheetHeight: {
    type: Number,
    default: 0
  },
  deadZones: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:deadZones'])

const canvasRef = ref(null)
const canvasWidth = 800
const canvasHeight = 600
const drawMode = ref(false)
const isDragging = ref(false)
const dragStart = ref({ x: 0, y: 0 })
const dragCurrent = ref({ x: 0, y: 0 })

const colors = [
  '#8B4513', '#A0522D', '#CD853F', '#D2691E',
  '#B8860B', '#DAA520', '#BC8F8F', '#C19A6B',
  '#A67B5B', '#8B7355', '#704214', '#8B7765'
]

const getColor = (index) => {
  return colors[index % colors.length]
}

const getLayout = () => {
  const sheetW = props.sheetWidth || (props.result ? props.result.sheet_width : 0)
  const sheetH = props.sheetHeight || (props.result ? props.result.sheet_height : 0)
  if (sheetW <= 0 || sheetH <= 0) return null

  const padding = 40
  const maxDrawW = canvasWidth - padding * 2
  const maxDrawH = canvasHeight - padding * 2
  const scale = Math.min(maxDrawW / sheetW, maxDrawH / sheetH)
  const drawW = sheetW * scale
  const drawH = sheetH * scale
  const offsetX = (canvasWidth - drawW) / 2
  const offsetY = (canvasHeight - drawH) / 2

  return { scale, drawW, drawH, offsetX, offsetY, sheetW, sheetH }
}

const canvasToSheet = (canvasX, canvasY) => {
  const layout = getLayout()
  if (!layout) return null
  const { scale, offsetX, offsetY, sheetW, sheetH } = layout
  const sx = (canvasX - offsetX) / scale
  const sy = (canvasY - offsetY) / scale
  return {
    x: Math.max(0, Math.min(sheetW, sx)),
    y: Math.max(0, Math.min(sheetH, sy))
  }
}

const onMouseDown = (e) => {
  if (!drawMode.value) return
  const rect = canvasRef.value.getBoundingClientRect()
  const cx = e.clientX - rect.left
  const cy = e.clientY - rect.top
  const sheetPos = canvasToSheet(cx, cy)
  if (!sheetPos) return
  isDragging.value = true
  dragStart.value = sheetPos
  dragCurrent.value = sheetPos
}

const onMouseMove = (e) => {
  if (!isDragging.value) return
  const rect = canvasRef.value.getBoundingClientRect()
  const cx = e.clientX - rect.left
  const cy = e.clientY - rect.top
  const sheetPos = canvasToSheet(cx, cy)
  if (sheetPos) {
    dragCurrent.value = sheetPos
    draw()
  }
}

const onMouseUp = () => {
  if (!isDragging.value) return
  isDragging.value = false

  const x1 = Math.min(dragStart.value.x, dragCurrent.value.x)
  const y1 = Math.min(dragStart.value.y, dragCurrent.value.y)
  const x2 = Math.max(dragStart.value.x, dragCurrent.value.x)
  const y2 = Math.max(dragStart.value.y, dragCurrent.value.y)
  const w = x2 - x1
  const h = y2 - y1

  if (w > 5 && h > 5) {
    const newZones = [...props.deadZones, { x: Math.round(x1), y: Math.round(y1), width: Math.round(w), height: Math.round(h) }]
    emit('update:deadZones', newZones)
  }

  draw()
}

const clearDeadZones = () => {
  emit('update:deadZones', [])
}

const draw = () => {
  const canvas = canvasRef.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  ctx.clearRect(0, 0, canvasWidth, canvasHeight)

  const layout = getLayout()
  if (!layout) return

  const { scale, drawW, drawH, offsetX, offsetY, sheetW, sheetH } = layout

  ctx.fillStyle = '#D2B48C'
  ctx.fillRect(offsetX, offsetY, drawW, drawH)

  ctx.strokeStyle = '#8B7355'
  ctx.lineWidth = 2
  ctx.strokeRect(offsetX, offsetY, drawW, drawH)

  ctx.strokeStyle = 'rgba(139, 115, 85, 0.2)'
  ctx.lineWidth = 0.5
  const gridSize = 100 * scale
  for (let x = offsetX; x <= offsetX + drawW; x += gridSize) {
    ctx.beginPath()
    ctx.moveTo(x, offsetY)
    ctx.lineTo(x, offsetY + drawH)
    ctx.stroke()
  }
  for (let y = offsetY; y <= offsetY + drawH; y += gridSize) {
    ctx.beginPath()
    ctx.moveTo(offsetX, y)
    ctx.lineTo(offsetX + drawW, y)
    ctx.stroke()
  }

  props.deadZones.forEach((dz) => {
    const dx = offsetX + dz.x * scale
    const dy = offsetY + dz.y * scale
    const dw = dz.width * scale
    const dh = dz.height * scale

    ctx.fillStyle = 'rgba(220, 50, 50, 0.4)'
    ctx.fillRect(dx, dy, dw, dh)

    ctx.strokeStyle = '#cc0000'
    ctx.lineWidth = 2
    ctx.setLineDash([6, 3])
    ctx.strokeRect(dx, dy, dw, dh)
    ctx.setLineDash([])

    ctx.strokeStyle = '#cc0000'
    ctx.lineWidth = 1.5
    ctx.beginPath()
    ctx.moveTo(dx, dy)
    ctx.lineTo(dx + dw, dy + dh)
    ctx.moveTo(dx + dw, dy)
    ctx.lineTo(dx, dy + dh)
    ctx.stroke()

    if (dw > 50 && dh > 30) {
      ctx.fillStyle = '#cc0000'
      ctx.font = `${Math.min(12, Math.min(dw, dh) / 4)}px sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText('瑕疵', dx + dw / 2, dy + dh / 2)
    }
  })

  if (isDragging.value) {
    const x1 = Math.min(dragStart.value.x, dragCurrent.value.x)
    const y1 = Math.min(dragStart.value.y, dragCurrent.value.y)
    const w = Math.abs(dragCurrent.value.x - dragStart.value.x)
    const h = Math.abs(dragCurrent.value.y - dragStart.value.y)

    const dx = offsetX + x1 * scale
    const dy = offsetY + y1 * scale
    const dw = w * scale
    const dh = h * scale

    ctx.fillStyle = 'rgba(220, 50, 50, 0.25)'
    ctx.fillRect(dx, dy, dw, dh)
    ctx.strokeStyle = '#cc0000'
    ctx.lineWidth = 2
    ctx.setLineDash([6, 3])
    ctx.strokeRect(dx, dy, dw, dh)
    ctx.setLineDash([])
  }

  if (props.result && props.result.parts) {
    props.result.parts.forEach((part, index) => {
      const px = offsetX + part.x * scale
      const py = offsetY + part.y * scale
      const pw = part.width * scale
      const ph = part.height * scale

      ctx.fillStyle = getColor(index)
      ctx.fillRect(px, py, pw, ph)

      ctx.strokeStyle = '#5D3A1A'
      ctx.lineWidth = 1.5
      ctx.strokeRect(px, py, pw, ph)

      ctx.fillStyle = '#fff'
      ctx.font = `${Math.min(14, Math.min(pw, ph) / 4)}px sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'

      const textX = px + pw / 2
      const textY = py + ph / 2

      if (pw > 30 && ph > 20) {
        ctx.fillText(part.name, textX, textY - 8)
        ctx.font = `${Math.min(11, Math.min(pw, ph) / 6)}px sans-serif`
        ctx.fillText(`${part.width}×${part.height}`, textX, textY + 10)
      }
    })
  }

  ctx.fillStyle = '#666'
  ctx.font = '12px sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText(`${sheetW} mm`, offsetX + drawW / 2, offsetY - 10)

  ctx.save()
  ctx.translate(offsetX - 15, offsetY + drawH / 2)
  ctx.rotate(-Math.PI / 2)
  ctx.fillText(`${sheetH} mm`, 0, 0)
  ctx.restore()
}

watch(() => props.result, () => { draw() }, { deep: true })
watch(() => props.deadZones, () => { draw() }, { deep: true })
watch([() => props.sheetWidth, () => props.sheetHeight], () => { draw() })

onMounted(() => {
  draw()
})
</script>

<style scoped>
.canvas-container {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 20px;
}

.canvas-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  gap: 10px;
  flex-wrap: wrap;
}

.canvas-header h3 {
  color: #5D3A1A;
  font-size: 18px;
}

.canvas-tools {
  display: flex;
  gap: 8px;
}

.tool-btn {
  padding: 6px 14px;
  border: 1px solid #c4a574;
  background: #f0e6d6;
  color: #8B4513;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
  white-space: nowrap;
}

.tool-btn:hover {
  background: #e8dcc8;
}

.tool-btn.active {
  background: #e74c3c;
  color: #fff;
  border-color: #e74c3c;
}

.clear-btn {
  border-color: #e74c3c;
  color: #e74c3c;
  background: #fff;
}

.clear-btn:hover {
  background: #fdf0f0;
}

.stats {
  display: flex;
  gap: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.stat-value {
  color: #8B4513;
  font-weight: bold;
  font-size: 16px;
}

.canvas-wrapper {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  background: #f9f6f0;
  border-radius: 6px;
  padding: 10px;
}

canvas {
  display: block;
  border-radius: 4px;
}

canvas.draw-mode {
  cursor: crosshair;
}

.draw-hint {
  margin-top: 8px;
  font-size: 13px;
  color: #e74c3c;
  text-align: center;
}
</style>
