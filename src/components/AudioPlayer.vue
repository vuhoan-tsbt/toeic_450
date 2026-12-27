<script setup lang="ts">
import { ref, watch, computed, onBeforeUnmount } from 'vue'
import { Play, Pause, RotateCcw, RotateCw, Volume2, Repeat } from 'lucide-vue-next'
import { resolveAssetUrl } from '@/utils/assets'

const props = defineProps<{
  track: number
  tracks?: number[]
  label?: string
  compact?: boolean
}>()

const activeTrack = ref<number>(props.track)
const audioRef = ref<HTMLAudioElement | null>(null)
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const playbackRate = ref(1)
const isLoop = ref(false)
const loadError = ref(false)

watch(
  () => props.track,
  (val) => {
    activeTrack.value = val
    resetPlayback()
  }
)

const audioSrc = computed(() => {
  const padded = String(activeTrack.value).padStart(2, '0')
  return resolveAssetUrl(`audio/track-${padded}.mp3`)
})

const speeds = [0.75, 0.9, 1, 1.15, 1.25]

function resetPlayback() {
  isPlaying.value = false
  currentTime.value = 0
  duration.value = 0
  loadError.value = false
  if (audioRef.value) {
    audioRef.value.pause()
    audioRef.value.currentTime = 0
    audioRef.value.load()
  }
}

function selectTrack(t: number) {
  if (activeTrack.value === t) return
  activeTrack.value = t
  resetPlayback()
}

async function togglePlay() {
  const el = audioRef.value
  if (!el) return
  if (isPlaying.value) {
    el.pause()
  } else {
    el.playbackRate = playbackRate.value
    try {
      await el.play()
    } catch {
      loadError.value = true
    }
  }
}

function seekBy(delta: number) {
  const el = audioRef.value
  if (!el) return
  const next = Math.max(0, Math.min(duration.value || 0, el.currentTime + delta))
  el.currentTime = next
  currentTime.value = next
}

function onScrub(e: Event) {
  const el = audioRef.value
  if (!el) return
  const val = Number((e.target as HTMLInputElement).value)
  el.currentTime = val
  currentTime.value = val
}

function cycleSpeed() {
  const idx = speeds.indexOf(playbackRate.value)
  const next = speeds[(idx + 1) % speeds.length]
  playbackRate.value = next
  if (audioRef.value) {
    audioRef.value.playbackRate = next
  }
}

function toggleLoop() {
  isLoop.value = !isLoop.value
  if (audioRef.value) {
    audioRef.value.loop = isLoop.value
  }
}

function formatTime(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return '00:00'
  const m = Math.floor(sec / 60)
  const s = Math.floor(sec % 60)
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

onBeforeUnmount(() => {
  audioRef.value?.pause()
})
</script>

<template>
  <div class="audio-box" :class="{ compact }">
    <audio
      ref="audioRef"
      :src="audioSrc"
      preload="metadata"
      @play="isPlaying = true"
      @pause="isPlaying = false"
      @ended="isPlaying = false"
      @loadedmetadata="duration = audioRef?.duration || 0; loadError = false"
      @timeupdate="currentTime = audioRef?.currentTime || 0"
      @error="loadError = true"
    />

    <div class="audio-top">
      <div class="audio-meta">
        <span class="track-chip">
          <Volume2 :size="14" />
          Track {{ String(activeTrack).padStart(2, '0') }}
        </span>
        <span v-if="label" class="audio-label">{{ label }}</span>
      </div>

      <div v-if="tracks && tracks.length > 1" class="track-switcher">
        <button
          v-for="t in tracks"
          :key="t"
          type="button"
          class="track-btn"
          :class="{ active: t === activeTrack }"
          @click="selectTrack(t)"
        >
          T{{ t }}
        </button>
      </div>
    </div>

    <div class="audio-controls">
      <button type="button" class="play-btn" @click="togglePlay" :title="isPlaying ? 'Tạm dừng' : 'Phát audio'">
        <Pause v-if="isPlaying" :size="18" />
        <Play v-else :size="18" />
      </button>

      <button type="button" class="icon-btn" @click="seekBy(-5)" title="Lùi 5 giây">
        <RotateCcw :size="15" />
        <span class="tiny">5s</span>
      </button>

      <button type="button" class="icon-btn" @click="seekBy(5)" title="Tua 5 giây">
        <RotateCw :size="15" />
        <span class="tiny">5s</span>
      </button>

      <div class="scrubber-wrap">
        <input
          type="range"
          min="0"
          :max="duration || 100"
          step="0.1"
          :value="currentTime"
          class="scrubber"
          @input="onScrub"
        />
        <div class="time-row mono">
          <span>{{ formatTime(currentTime) }}</span>
          <span>{{ formatTime(duration) }}</span>
        </div>
      </div>

      <button type="button" class="speed-btn mono" @click="cycleSpeed" title="Đổi tốc độ phát">
        {{ playbackRate }}x
      </button>

      <button
        type="button"
        class="icon-btn"
        :class="{ active: isLoop }"
        @click="toggleLoop"
        title="Lặp lại track"
      >
        <Repeat :size="15" />
      </button>
    </div>

    <div v-if="loadError" class="audio-error">
      Không tìm thấy file <code>{{ audioSrc }}</code>. Kiểm tra thư mục <code>public/audio</code>.
    </div>
  </div>
</template>

<style scoped>
.audio-box {
  background: linear-gradient(135deg, #f8fafc, #eff6ff);
  border: 1px solid var(--primary-border);
  border-radius: var(--radius-md);
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.audio-box.compact {
  padding: 9px 12px;
  gap: 7px;
}

.audio-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.audio-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.track-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  background: var(--primary);
  color: #fff;
  font-size: 0.76rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
}

.audio-label {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text);
}

.track-switcher {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.track-btn {
  padding: 3px 8px;
  font-size: 0.75rem;
  font-weight: 600;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: #fff;
  color: var(--text-muted);
  cursor: pointer;
}

.track-btn.active {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
}

.audio-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.play-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: none;
  background: var(--primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: transform 0.12s ease, background 0.15s ease;
}

.play-btn:hover {
  background: var(--primary-hover);
  transform: scale(1.04);
}

.icon-btn {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  height: 32px;
  padding: 0 8px;
  border-radius: 7px;
  border: 1px solid var(--border);
  background: #fff;
  color: var(--text-muted);
  cursor: pointer;
  font-size: 0.75rem;
  font-weight: 600;
}

.icon-btn:hover {
  background: var(--surface-soft);
  color: var(--text);
}

.icon-btn.active {
  background: var(--primary-soft);
  border-color: var(--primary);
  color: var(--primary);
}

.tiny {
  font-size: 0.68rem;
}

.scrubber-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 100px;
}

.scrubber {
  width: 100%;
  accent-color: var(--primary);
  cursor: pointer;
  height: 5px;
}

.time-row {
  display: flex;
  justify-content: space-between;
  font-size: 0.72rem;
  color: var(--text-light);
}

.speed-btn {
  height: 32px;
  padding: 0 9px;
  border-radius: 7px;
  border: 1px solid var(--border);
  background: #fff;
  color: var(--text);
  font-size: 0.76rem;
  font-weight: 600;
  cursor: pointer;
}

.speed-btn:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.audio-error {
  font-size: 0.8rem;
  color: var(--danger);
}
</style>
