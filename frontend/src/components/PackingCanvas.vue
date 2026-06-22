<template>
  <div class="canvas-container">
    <div class="canvas-header">
      <h3>牛皮排版预览</h3>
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
      <canvas ref="canvasRef" :width="canvasWidth" :height="canvasHeight"></canvas>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed } from 'vue'

const props = defineProps({
  result: {
    type: Object,
    default: null
  }
})

const canvasRef = ref(null)
const canvasWidth = 800
const canvasHeight = 600

const colors = [
  '#8B4513', '#A0522D', '#CD853F', '#D2691E',
  '#B8860B', '#DAA520', '#BC8F8F', '#C19A6B',
  '#A67B5B', '#8B7355', '#704214', '#8B7765'
]

const getColor = (index) => {
  return colors[index % colors.length]
}

const draw = () => {
  const canvas = canvasRef.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  ctx.clearRect(0, 0, canvasWidth, canvasHeight)

  if (!props.result || !props.result.parts) return

  const sheetW = props.result.sheet_width
  const sheetH = props.result.sheet_height

  const padding = 40
  const maxDrawW = canvasWidth - padding * 2
  const maxDrawH = canvasHeight - padding * 2

  const scale = Math.min(maxDrawW / sheetW, maxDrawH / sheetH)
  const drawW = sheetW * scale
  const drawH = sheetH * scale
  const offsetX = (canvasWidth - drawW) / 2
  const offsetY = (canvasHeight - drawH) / 2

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

    const displayName = part.name
    if (pw > 30 && ph > 20) {
      ctx.fillText(displayName, textX, textY - 8)
      ctx.font = `${Math.min(11, Math.min(pw, ph) / 6)}px sans-serif`
      ctx.fillText(`${part.width}×${part.height}`, textX, textY + 10)
    }
  })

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

watch(() => props.result, () => {
  draw()
}, { deep: true })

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
}

.canvas-header h3 {
  color: #5D3A1A;
  font-size: 18px;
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
  display: flex;
  justify-content: center;
  background: #f9f6f0;
  border-radius: 6px;
  padding: 10px;
}

canvas {
  display: block;
  border-radius: 4px;
}
</style>
