<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import {
  CheckCircle2,
  XCircle,
  HelpCircle,
  RotateCcw,
  Send,
  Eye,
  EyeOff,
  Clock,
  Sparkles,
  FileText,
  KeyRound,
  AlertCircle
} from 'lucide-vue-next'
import type { ExerciseSet, QuestionItem, PassageBlock } from '@/types/toeic'
import {
  useProgress,
  isQuestionCorrect,
  getEffectiveAnswer
} from '@/composables/useProgress'
import AudioPlayer from './AudioPlayer.vue'
import { resolveAssetUrl } from '@/utils/assets'

const props = defineProps<{
  unitId: string
  exercise: ExerciseSet
}>()

const {
  getAttempt,
  saveDraftAnswer,
  submitExercise,
  resetExercise,
  setCustomKey,
  customKeys
} = useProgress()

const answers = ref<Record<string, string>>({})
const submitted = ref(false)
const instantMode = ref(false)
const showTranscripts = ref(false)
const filterMode = ref<'all' | 'wrong' | 'correct'>('all')
const retryOnlyIds = ref<Set<string> | null>(null)
const elapsedSec = ref(0)
const activePassageId = ref<string>('')
const lightboxImage = ref<string | null>(null)
let timerHandle: number | null = null

function startTimer() {
  stopTimer()
  timerHandle = window.setInterval(() => {
    if (!submitted.value) {
      elapsedSec.value++
    }
  }, 1000)
}

function stopTimer() {
  if (timerHandle !== null) {
    clearInterval(timerHandle)
    timerHandle = null
  }
}

function hydrateFromAttempt() {
  const prev = getAttempt(props.exercise.id)
  answers.value = prev ? { ...prev.answers } : {}
  submitted.value = prev ? prev.submitted : false
  elapsedSec.value = prev?.durationSeconds || 0
  filterMode.value = 'all'
  retryOnlyIds.value = null
  showTranscripts.value = submitted.value
  activePassageId.value = props.exercise.passages?.[0]?.id || ''
  if (!submitted.value) {
    startTimer()
  } else {
    stopTimer()
  }
}

watch(() => props.exercise.id, hydrateFromAttempt, { immediate: true })
onMounted(() => {
  if (!submitted.value) startTimer()
})
onBeforeUnmount(stopTimer)

const isReadingSplit = computed(
  () =>
    (props.exercise.kind === 'part6' || props.exercise.kind === 'part7') &&
    props.exercise.passages &&
    props.exercise.passages.length > 0
)

const activePassage = computed<PassageBlock | undefined>(() => {
  if (!props.exercise.passages || props.exercise.passages.length === 0) return undefined
  return (
    props.exercise.passages.find((p) => p.id === activePassageId.value) ||
    props.exercise.passages[0]
  )
})

const answeredCount = computed(() => {
  return props.exercise.questions.filter((q) => (answers.value[q.id] || '').trim().length > 0).length
})

const gradingStats = computed(() => {
  // Touch customKeys reactively
  void Object.keys(customKeys).length
  let correct = 0
  let wrong = 0
  let ungraded = 0
  let gradable = 0
  for (const q of props.exercise.questions) {
    const v = isQuestionCorrect(q, answers.value[q.id])
    if (v === null) {
      ungraded++
    } else {
      gradable++
      if (v) correct++
      else wrong++
    }
  }
  const accuracy = gradable > 0 ? Math.round((correct / gradable) * 100) : null
  return { correct, wrong, ungraded, gradable, total: props.exercise.questions.length, accuracy }
})

const visibleQuestions = computed(() => {
  let list = props.exercise.questions
  if (isReadingSplit.value && activePassage.value) {
    const pid = activePassage.value.id
    const scoped = list.filter((q) => q.passageId === pid)
    if (scoped.length > 0) list = scoped
  }
  if (retryOnlyIds.value) {
    list = list.filter((q) => retryOnlyIds.value!.has(q.id))
  }
  if (submitted.value && filterMode.value !== 'all') {
    list = list.filter((q) => {
      const v = isQuestionCorrect(q, answers.value[q.id])
      if (filterMode.value === 'wrong') return v === false
      if (filterMode.value === 'correct') return v === true
      return true
    })
  }
  return list
})

function isQuestionRevealed(q: QuestionItem): boolean {
  if (submitted.value) return true
  if (instantMode.value && (answers.value[q.id] || '').trim().length > 0) return true
  return false
}

function selectOption(q: QuestionItem, label: string) {
  if (submitted.value) return
  answers.value = { ...answers.value, [q.id]: label }
  saveDraftAnswer(props.unitId, props.exercise, q.id, label)
}

function updateTextAnswer(q: QuestionItem, val: string) {
  if (submitted.value) return
  answers.value = { ...answers.value, [q.id]: val }
  saveDraftAnswer(props.unitId, props.exercise, q.id, val)
}

function handleSubmit() {
  submitted.value = true
  showTranscripts.value = true
  stopTimer()
  submitExercise(props.unitId, props.exercise, answers.value, elapsedSec.value)
}

function handleResetAll() {
  resetExercise(props.exercise.id)
  answers.value = {}
  submitted.value = false
  showTranscripts.value = false
  filterMode.value = 'all'
  retryOnlyIds.value = null
  elapsedSec.value = 0
  startTimer()
}

function handleRetryWrong() {
  const wrongIds = new Set<string>()
  const nextAnswers = { ...answers.value }
  for (const q of props.exercise.questions) {
    if (isQuestionCorrect(q, answers.value[q.id]) === false) {
      wrongIds.add(q.id)
      delete nextAnswers[q.id]
    }
  }
  if (wrongIds.size === 0) return
  retryOnlyIds.value = wrongIds
  answers.value = nextAnswers
  submitted.value = false
  filterMode.value = 'all'
  startTimer()
}

function onSetManualKey(q: QuestionItem, keyVal: string) {
  setCustomKey(q.id, keyVal)
  if (submitted.value) {
    submitExercise(props.unitId, props.exercise, answers.value, elapsedSec.value)
  }
}

function passageScoreBadge(p: PassageBlock) {
  const qs = props.exercise.questions.filter((q) => q.passageId === p.id)
  if (!submitted.value) {
    const done = qs.filter((q) => (answers.value[q.id] || '').trim().length > 0).length
    return `${done}/${qs.length}`
  }
  const ok = qs.filter((q) => isQuestionCorrect(q, answers.value[q.id]) === true).length
  return `${ok}/${qs.length}`
}

function formatTimer(sec: number): string {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

function formatPromptParts(prompt: string): { text: string; isBlank: boolean }[] {
  const parts = prompt.split(/(_{3,}|-{3,}|\.{4,})/g)
  return parts.map((p) => ({
    text: p,
    isBlank: /^(_{3,}|-{3,}|\.{4,})$/.test(p)
  }))
}
</script>

<template>
  <div class="runner">
    <!-- Top Exercise Toolbar -->
    <div class="card runner-header">
      <div class="runner-title-area">
        <div class="runner-title-row">
          <h2>{{ exercise.title }}</h2>
          <span class="badge badge-neutral mono">{{ exercise.questions.length }} câu</span>
          <span v-if="retryOnlyIds" class="badge badge-review">
            Đang làm lại {{ retryOnlyIds.size }} câu sai
          </span>
        </div>
        <p v-if="exercise.subtitle || exercise.instructions" class="runner-sub">
          {{ exercise.subtitle || exercise.instructions }}
        </p>
      </div>

      <div class="runner-actions">
        <div class="timer-pill mono" title="Thời gian làm bài">
          <Clock :size="14" />
          {{ formatTimer(elapsedSec) }}
        </div>

        <label class="mode-toggle" title="Chấm ngay khi chọn đáp án">
          <input type="checkbox" v-model="instantMode" :disabled="submitted" />
          <span>Chấm ngay</span>
        </label>

        <button
          v-if="!submitted"
          type="button"
          class="btn btn-primary"
          @click="handleSubmit"
        >
          <Send :size="15" />
          Nộp bài ({{ answeredCount }}/{{ exercise.questions.length }})
        </button>

        <template v-else>
          <button
            v-if="gradingStats.wrong > 0"
            type="button"
            class="btn btn-primary btn-sm"
            @click="handleRetryWrong"
          >
            <Sparkles :size="14" />
            Làm lại {{ gradingStats.wrong }} câu sai
          </button>
          <button type="button" class="btn btn-sm" @click="handleResetAll">
            <RotateCcw :size="14" />
            Làm lại hết
          </button>
        </template>
      </div>
    </div>

    <!-- Main Audio Player if Exercise has Track(s) -->
    <AudioPlayer
      v-if="exercise.track || (exercise.tracks && exercise.tracks.length)"
      :track="exercise.track || exercise.tracks![0]"
      :tracks="exercise.tracks"
      :label="exercise.title"
    />

    <!-- Score Result Banner after submission -->
    <div v-if="submitted" class="card score-banner">
      <div class="score-main">
        <div
          class="score-ring"
          :class="{
            good: (gradingStats.accuracy ?? 0) >= 75,
            mid: (gradingStats.accuracy ?? 0) >= 50 && (gradingStats.accuracy ?? 0) < 75,
            low: gradingStats.accuracy !== null && gradingStats.accuracy < 50
          }"
        >
          <span class="score-pct mono">
            {{ gradingStats.accuracy !== null ? `${gradingStats.accuracy}%` : '—' }}
          </span>
        </div>

        <div class="score-details">
          <h3>
            Kết quả:
            <span class="mono">{{ gradingStats.correct }}/{{ gradingStats.gradable }}</span>
            câu đúng
          </h3>
          <div class="score-meta">
            <span class="badge badge-success">Đúng: {{ gradingStats.correct }}</span>
            <span class="badge badge-danger">Sai / Bỏ trống: {{ gradingStats.wrong }}</span>
            <span v-if="gradingStats.ungraded > 0" class="badge badge-review">
              Tự đối chiếu: {{ gradingStats.ungraded }}
            </span>
            <span class="badge badge-neutral mono">Thời gian: {{ formatTimer(elapsedSec) }}</span>
          </div>
        </div>
      </div>

      <div class="score-filters">
        <button
          type="button"
          class="filter-chip"
          :class="{ active: filterMode === 'all' }"
          @click="filterMode = 'all'"
        >
          Tất cả ({{ exercise.questions.length }})
        </button>
        <button
          type="button"
          class="filter-chip"
          :class="{ active: filterMode === 'wrong' }"
          @click="filterMode = 'wrong'"
        >
          Câu sai ({{ gradingStats.wrong }})
        </button>
        <button
          type="button"
          class="filter-chip"
          :class="{ active: filterMode === 'correct' }"
          @click="filterMode = 'correct'"
        >
          Câu đúng ({{ gradingStats.correct }})
        </button>
        <button
          type="button"
          class="filter-chip"
          @click="showTranscripts = !showTranscripts"
        >
          <Eye v-if="!showTranscripts" :size="14" />
          <EyeOff v-else :size="14" />
          {{ showTranscripts ? 'Ẩn lời giải/script' : 'Hiện lời giải/script' }}
        </button>
      </div>
    </div>

    <!-- Passage Selector for Part 6 & Part 7 -->
    <div v-if="isReadingSplit && exercise.passages && exercise.passages.length > 1" class="passage-tabs">
      <button
        v-for="(p, idx) in exercise.passages"
        :key="p.id"
        type="button"
        class="passage-tab"
        :class="{ active: activePassage?.id === p.id }"
        @click="activePassageId = p.id"
      >
        <FileText :size="14" />
        <span>Đoạn {{ idx + 1 }}</span>
        <span v-if="p.questionRange" class="mono range-tag">{{ p.questionRange }}</span>
        <span class="p-badge mono">{{ passageScoreBadge(p) }}</span>
      </button>
    </div>

    <!-- Main Content: Split Pane for Part 6/7, Single Column otherwise -->
    <div :class="isReadingSplit ? 'split-layout' : 'single-layout'">
      <!-- Left Sticky Passage Pane (Part 6 & Part 7) -->
      <aside v-if="isReadingSplit && activePassage" class="card passage-pane">
        <div class="passage-head">
          <h4>{{ activePassage.title }}</h4>
          <span v-if="activePassage.questionRange" class="badge badge-reading mono">
            {{ activePassage.questionRange }}
          </span>
        </div>

        <div v-if="activePassage.images && activePassage.images.length" class="passage-images">
          <img
            v-for="(img, idx) in activePassage.images"
            :key="idx"
            :src="resolveAssetUrl(img)"
            alt="Hình ảnh đoạn đọc"
            class="clickable-img"
            @click="lightboxImage = img"
          />
        </div>

        <div v-if="activePassage.content" class="passage-text">
          {{ activePassage.content }}
        </div>
      </aside>

      <!-- Questions Column -->
      <div class="questions-col">
        <div v-if="visibleQuestions.length === 0" class="card empty-filter">
          Không có câu hỏi nào trong bộ lọc này.
        </div>

        <div
          v-for="q in visibleQuestions"
          :key="q.id"
          class="card q-card"
          :class="{
            'q-correct': isQuestionRevealed(q) && isQuestionCorrect(q, answers[q.id]) === true,
            'q-wrong': isQuestionRevealed(q) && isQuestionCorrect(q, answers[q.id]) === false
          }"
        >
          <!-- Group header (e.g., Questions 71-73) -->
          <div v-if="q.groupLabel" class="q-group-tag">
            {{ q.groupLabel }}
          </div>

          <!-- Per-question mini audio player (e.g., Lesson 15) -->
          <div v-if="q.track && q.track !== exercise.track" class="q-mini-audio">
            <AudioPlayer :track="q.track" :label="`Câu ${q.number}`" compact />
          </div>

          <!-- Question Header -->
          <div class="q-head">
            <span class="q-num mono">Câu {{ q.number }}</span>

            <div class="q-status" v-if="isQuestionRevealed(q)">
              <span
                v-if="isQuestionCorrect(q, answers[q.id]) === true"
                class="status-pill ok"
              >
                <CheckCircle2 :size="15" /> Chính xác
              </span>
              <span
                v-else-if="isQuestionCorrect(q, answers[q.id]) === false"
                class="status-pill bad"
              >
                <XCircle :size="15" />
                Đáp án đúng: {{ getEffectiveAnswer(q) }}
              </span>
              <span v-else class="status-pill neutral">
                <HelpCircle :size="15" /> Tự đối chiếu
              </span>
            </div>
          </div>

          <!-- Question Photo / Chart Image(s) -->
          <div v-if="q.image || (q.images && q.images.length)" class="q-images">
            <img
              v-if="q.image"
              :src="resolveAssetUrl(q.image)"
              :alt="`Hình câu ${q.number}`"
              class="q-img clickable-img"
              loading="lazy"
              @click="lightboxImage = q.image"
            />
            <img
              v-for="(img, idx) in q.images || []"
              :key="idx"
              :src="resolveAssetUrl(img)"
              :alt="`Hình câu ${q.number} (${idx + 1})`"
              class="q-img clickable-img"
              loading="lazy"
              @click="lightboxImage = img"
            />
          </div>

          <!-- Question Prompt -->
          <div
            v-if="q.prompt && (!q.hideOptionsDuringTest || isQuestionRevealed(q))"
            class="q-prompt"
          >
            <template v-for="(part, pi) in formatPromptParts(q.prompt)" :key="pi">
              <span v-if="part.isBlank" class="blank-pill">_____</span>
              <span v-else>{{ part.text }}</span>
            </template>
          </div>
          <div
            v-else-if="q.hideOptionsDuringTest && !isQuestionRevealed(q)"
            class="q-audio-hint"
          >
            Nghe audio và chọn đáp án đúng (transcript sẽ hiện sau khi nộp bài)
          </div>

          <!-- MCQ Options -->
          <div v-if="q.options && q.options.length > 0" class="options-grid" :class="{ horizontal: q.hideOptionsDuringTest && !isQuestionRevealed(q) }">
            <button
              v-for="opt in q.options"
              :key="opt.label"
              type="button"
              class="opt-btn"
              :class="{
                selected: answers[q.id] === opt.label,
                correct:
                  isQuestionRevealed(q) &&
                  getEffectiveAnswer(q).toUpperCase() === opt.label,
                wrong:
                  isQuestionRevealed(q) &&
                  answers[q.id] === opt.label &&
                  getEffectiveAnswer(q) &&
                  getEffectiveAnswer(q).toUpperCase() !== opt.label
              }"
              :disabled="submitted"
              @click="selectOption(q, opt.label)"
            >
              <span class="opt-letter mono">{{ opt.label }}</span>
              <span
                v-if="opt.text && (!q.hideOptionsDuringTest || isQuestionRevealed(q))"
                class="opt-text"
              >
                {{ opt.text }}
              </span>
            </button>
          </div>

          <!-- Fill-in-the-blank Input -->
          <div v-else class="fill-input-row">
            <input
              type="text"
              class="fill-input"
              :value="answers[q.id] || ''"
              :disabled="submitted"
              placeholder="Nhập từ còn thiếu..."
              @input="updateTextAnswer(q, ($event.target as HTMLInputElement).value)"
            />
          </div>

          <!-- Transcript / Explanation / Manual Key Setter when revealed -->
          <div v-if="isQuestionRevealed(q) && showTranscripts" class="q-review-box">
            <div v-if="q.transcript" class="review-block">
              <div class="review-label">Transcript / Audio Script</div>
              <div class="review-text pre-wrap">{{ q.transcript }}</div>
            </div>

            <div v-if="q.explanation" class="review-block">
              <div class="review-label">Giải thích</div>
              <div class="review-text pre-wrap">{{ q.explanation }}</div>
            </div>

            <div v-if="!q.correctAnswer" class="manual-key-bar">
              <span class="manual-key-label">
                <KeyRound :size="14" />
                Câu này chưa có đáp án tự động (file gốc dạng ảnh scan). Bạn có thể tự lưu đáp án chuẩn để hệ thống chấm điểm:
              </span>
              <div class="manual-key-btns">
                <button
                  v-for="l in (q.options.length === 3 ? ['A', 'B', 'C'] : ['A', 'B', 'C', 'D'])"
                  :key="l"
                  type="button"
                  class="mk-btn mono"
                  :class="{ active: customKeys[q.id] === l }"
                  @click="onSetManualKey(q, customKeys[q.id] === l ? '' : l)"
                >
                  {{ l }}
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Bottom Submit Bar -->
        <div v-if="!submitted && visibleQuestions.length > 0" class="bottom-submit card">
          <div class="bottom-info">
            <AlertCircle :size="16" />
            <span>Đã trả lời <strong>{{ answeredCount }}/{{ exercise.questions.length }}</strong> câu hỏi</span>
          </div>
          <button type="button" class="btn btn-primary" @click="handleSubmit">
            <Send :size="15" />
            Nộp bài & Chấm điểm tự động
          </button>
        </div>
      </div>
    </div>

    <!-- Lightbox modal for zooming images -->
    <div v-if="lightboxImage" class="lightbox" @click="lightboxImage = null">
      <img :src="resolveAssetUrl(lightboxImage)" alt="Phóng to hình ảnh" />
      <span class="lightbox-hint">Nhấn ra ngoài để đóng</span>
    </div>
  </div>
</template>

<style scoped>
.runner {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.runner-header {
  padding: 16px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.runner-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.runner-title-row h2 {
  margin: 0;
  font-size: 1.08rem;
  font-weight: 800;
}

.runner-sub {
  margin: 4px 0 0;
  font-size: 0.85rem;
  color: var(--text-muted);
}

.runner-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.timer-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 11px;
  border-radius: 8px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--text);
}

.mode-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--text-muted);
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: #fff;
}

.mode-toggle input {
  accent-color: var(--primary);
  cursor: pointer;
}

/* Score Banner */
.score-banner {
  padding: 18px 20px;
  background: linear-gradient(135deg, #ffffff, #f8fafc);
  border-color: var(--primary-border);
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.score-main {
  display: flex;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
}

.score-ring {
  width: 68px;
  height: 68px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 1.05rem;
  border: 4px solid var(--border);
  background: var(--surface-soft);
  color: var(--text);
  flex-shrink: 0;
}

.score-ring.good {
  border-color: var(--success);
  background: var(--success-soft);
  color: var(--success);
}

.score-ring.mid {
  border-color: #f59e0b;
  background: #fffbeb;
  color: #b45309;
}

.score-ring.low {
  border-color: var(--danger);
  background: var(--danger-soft);
  color: var(--danger);
}

.score-details h3 {
  margin: 0 0 8px;
  font-size: 1.1rem;
}

.score-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.score-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.filter-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: #fff;
  color: var(--text-muted);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}

.filter-chip.active {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
}

/* Passage Tabs */
.passage-tabs {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 4px;
}

.passage-tab {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 13px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: #fff;
  color: var(--text-muted);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}

.passage-tab.active {
  background: var(--reading-soft);
  border-color: var(--reading);
  color: var(--reading);
}

.range-tag {
  font-size: 0.74rem;
  opacity: 0.8;
}

.p-badge {
  background: var(--surface-soft);
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 0.72rem;
}

/* Split Layout for Part 6 & 7 */
.split-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.12fr) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.passage-pane {
  position: sticky;
  top: 80px;
  max-height: calc(100vh - 104px);
  overflow-y: auto;
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.passage-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
}

.passage-head h4 {
  margin: 0;
  font-size: 0.96rem;
  font-weight: 700;
}

.passage-images {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.passage-images img {
  width: 100%;
  border-radius: 8px;
  border: 1px solid var(--border);
}

.passage-text {
  white-space: pre-wrap;
  font-size: 0.92rem;
  line-height: 1.72;
  color: var(--text);
}

.single-layout,
.questions-col {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* Question Card */
.q-card {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  transition: border-color 0.16s ease;
}

.q-card.q-correct {
  border-color: var(--success-border);
  background: #fcfefd;
}

.q-card.q-wrong {
  border-color: var(--danger-border);
  background: #fffdfd;
}

.q-group-tag {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--reading);
  background: var(--reading-soft);
  padding: 4px 10px;
  border-radius: 6px;
  align-self: flex-start;
}

.q-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.q-num {
  font-size: 0.82rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 6px;
  background: var(--surface-soft);
  color: var(--text);
}

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.8rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
}

.status-pill.ok {
  background: var(--success-soft);
  color: var(--success);
}

.status-pill.bad {
  background: var(--danger-soft);
  color: var(--danger);
}

.status-pill.neutral {
  background: var(--review-soft);
  color: var(--review);
}

.q-images {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.q-img {
  max-width: 100%;
  max-height: 320px;
  border-radius: 10px;
  border: 1px solid var(--border);
  object-fit: contain;
  background: #f8fafc;
}

.clickable-img {
  cursor: zoom-in;
}

.q-prompt {
  font-size: 0.98rem;
  font-weight: 500;
  color: var(--text);
  line-height: 1.65;
}

.blank-pill {
  display: inline-block;
  padding: 0 10px;
  margin: 0 3px;
  border-bottom: 2px solid var(--primary);
  color: var(--primary);
  font-weight: 700;
}

.q-audio-hint {
  font-size: 0.85rem;
  color: var(--text-light);
  font-style: italic;
}

/* Options */
.options-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}

.options-grid.horizontal {
  grid-template-columns: repeat(auto-fit, minmax(76px, 1fr));
}

.opt-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1.5px solid var(--border);
  background: #fff;
  color: var(--text);
  font-size: 0.92rem;
  text-align: left;
  cursor: pointer;
  transition: all 0.14s ease;
}

.options-grid.horizontal .opt-btn {
  justify-content: center;
  padding: 12px;
}

.opt-btn:hover:not(:disabled) {
  border-color: var(--primary);
  background: var(--primary-soft);
}

.opt-btn.selected {
  border-color: var(--primary);
  background: var(--primary-soft);
  font-weight: 600;
}

.opt-btn.correct {
  border-color: var(--success) !important;
  background: var(--success-soft) !important;
  color: #14532d;
  font-weight: 700;
}

.opt-btn.wrong {
  border-color: var(--danger) !important;
  background: var(--danger-soft) !important;
  color: #7f1d1d;
}

.opt-letter {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 0.82rem;
  flex-shrink: 0;
}

.opt-btn.selected .opt-letter {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
}

.opt-btn.correct .opt-letter {
  background: var(--success);
  border-color: var(--success);
  color: #fff;
}

.opt-btn.wrong .opt-letter {
  background: var(--danger);
  border-color: var(--danger);
  color: #fff;
}

.opt-text {
  line-height: 1.45;
}

/* Fill blank */
.fill-input {
  width: 100%;
  max-width: 420px;
  padding: 10px 14px;
  border-radius: 9px;
  border: 1.5px solid var(--border);
  font-size: 0.94rem;
}

.fill-input:focus {
  outline: none;
  border-color: var(--primary);
}

/* Review box */
.q-review-box {
  margin-top: 4px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.review-label {
  font-size: 0.76rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--primary);
  margin-bottom: 3px;
}

.review-text {
  font-size: 0.88rem;
  color: var(--text);
}

.pre-wrap {
  white-space: pre-line;
}

.manual-key-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  padding-top: 6px;
  border-top: 1px dashed var(--border-strong);
}

.manual-key-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.8rem;
  color: var(--text-muted);
}

.manual-key-btns {
  display: flex;
  gap: 6px;
}

.mk-btn {
  width: 30px;
  height: 30px;
  border-radius: 6px;
  border: 1px solid var(--border-strong);
  background: #fff;
  font-weight: 700;
  font-size: 0.8rem;
  cursor: pointer;
}

.mk-btn.active {
  background: var(--success);
  border-color: var(--success);
  color: #fff;
}

.empty-filter {
  padding: 36px;
  text-align: center;
  color: var(--text-light);
}

.bottom-submit {
  padding: 14px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.bottom-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  color: var(--text-muted);
}

/* Lightbox */
.lightbox {
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(15, 23, 42, 0.85);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 24px;
  cursor: zoom-out;
}

.lightbox img {
  max-width: 92vw;
  max-height: 84vh;
  border-radius: 12px;
  background: #fff;
}

.lightbox-hint {
  color: #e2e8f0;
  font-size: 0.85rem;
}

@media (max-width: 960px) {
  .split-layout {
    grid-template-columns: 1fr;
  }
  .passage-pane {
    position: static;
    max-height: 460px;
  }
}
</style>
