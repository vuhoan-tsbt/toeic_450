<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  BookOpen,
  ClipboardCheck,
  Headphones,
  CheckCircle2,
  Loader2
} from 'lucide-vue-next'
import { unitsIndex, loadUnitData } from '@/data/unitsIndex'
import type { UnitData } from '@/types/toeic'
import { useProgress } from '@/composables/useProgress'
import TheoryRenderer from '@/components/TheoryRenderer.vue'
import ExerciseRunner from '@/components/ExerciseRunner.vue'

const route = useRoute()
const router = useRouter()
const {
  getAttempt,
  isTheoryCompleted,
  markTheoryCompleted,
  setLastVisitedUnit,
  getUnitStats
} = useProgress()

const unit = ref<UnitData | null>(null)
const loading = ref(true)
const errorMsg = ref('')
const activeTab = ref<'theory' | 'practice'>('theory')
const activeExerciseId = ref<string>('')

const unitId = computed(() => String(route.params.id || 'unit-01'))

const currentIndex = computed(() => unitsIndex.findIndex((u) => u.id === unitId.value))
const prevUnit = computed(() => (currentIndex.value > 0 ? unitsIndex[currentIndex.value - 1] : null))
const nextUnit = computed(() =>
  currentIndex.value >= 0 && currentIndex.value < unitsIndex.length - 1
    ? unitsIndex[currentIndex.value + 1]
    : null
)

const activeExercise = computed(() => {
  if (!unit.value || unit.value.exercises.length === 0) return null
  return (
    unit.value.exercises.find((e) => e.id === activeExerciseId.value) ||
    unit.value.exercises[0]
  )
})

const unitStats = computed(() => {
  if (!unit.value) return null
  return getUnitStats(unit.value.id, unit.value.exercises.length)
})

async function fetchUnit(id: string) {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await loadUnitData(id)
    unit.value = data
    setLastVisitedUnit(data.id)

    const qTab = route.query.tab
    if (qTab === 'practice' || (qTab !== 'theory' && data.theory.length === 0)) {
      activeTab.value = 'practice'
    } else {
      activeTab.value = 'theory'
    }

    const qEx = String(route.query.ex || '')
    if (qEx && data.exercises.some((e) => e.id === qEx)) {
      activeExerciseId.value = qEx
    } else {
      activeExerciseId.value = data.exercises[0]?.id || ''
    }
  } catch (err) {
    errorMsg.value = 'Không thể tải dữ liệu cho Unit này.'
    console.error(err)
  } finally {
    loading.value = false
  }
}

watch(unitId, (id) => fetchUnit(id), { immediate: true })

watch(
  () => route.query.tab,
  (t) => {
    if (t === 'theory' || t === 'practice') {
      activeTab.value = t
    }
  }
)

function switchTab(tab: 'theory' | 'practice') {
  activeTab.value = tab
  router.replace({ query: { ...route.query, tab } })
}

function selectExercise(exId: string) {
  activeExerciseId.value = exId
  router.replace({ query: { ...route.query, tab: 'practice', ex: exId } })
}

function toggleTheoryDone() {
  if (!unit.value) return
  markTheoryCompleted(unit.value.id, !isTheoryCompleted(unit.value.id))
}
</script>

<template>
  <div class="container unit-page">
    <!-- Top Nav Row -->
    <div class="unit-nav-row">
      <router-link to="/" class="btn btn-sm">
        <ArrowLeft :size="15" />
        Danh sách 24 Units
      </router-link>

      <div class="prev-next">
        <router-link
          v-if="prevUnit"
          :to="{ name: 'unit', params: { id: prevUnit.id } }"
          class="btn btn-sm"
        >
          <ChevronLeft :size="15" />
          Unit {{ prevUnit.lessonNumber }}
        </router-link>
        <router-link
          v-if="nextUnit"
          :to="{ name: 'unit', params: { id: nextUnit.id } }"
          class="btn btn-sm"
        >
          Unit {{ nextUnit.lessonNumber }}
          <ChevronRight :size="15" />
        </router-link>
      </div>
    </div>

    <!-- Loading / Error -->
    <div v-if="loading" class="card loading-box">
      <Loader2 :size="26" class="spin" />
      <span>Đang tải dữ liệu Unit...</span>
    </div>

    <div v-else-if="errorMsg || !unit" class="card loading-box">
      <span>{{ errorMsg || 'Không tìm thấy Unit.' }}</span>
    </div>

    <template v-else>
      <!-- Unit Header Card -->
      <section class="card unit-header">
        <div class="uh-top">
          <span class="uh-unit mono">UNIT {{ String(unit.lessonNumber).padStart(2, '0') }}</span>
          <span class="badge" :class="`badge-${unit.skill}`">{{ unit.part }}</span>
          <span class="badge badge-neutral">Trang {{ unit.pageRange }}</span>
          <span v-if="unit.tracks.length" class="badge badge-listening">
            <Headphones :size="12" />
            Track {{ unit.tracks[0] }}–{{ unit.tracks[unit.tracks.length - 1] }}
          </span>
        </div>

        <h1>{{ unit.title }}</h1>
        <p class="uh-desc">{{ unit.description }}</p>

        <!-- Mode Switcher Tabs: Lý thuyết vs Bài tập -->
        <div class="main-tabs">
          <button
            type="button"
            class="main-tab"
            :class="{ active: activeTab === 'theory' }"
            @click="switchTab('theory')"
          >
            <BookOpen :size="17" />
            <span>Lý thuyết</span>
            <span class="tab-count mono">{{ unit.theory.length }}</span>
            <CheckCircle2
              v-if="isTheoryCompleted(unit.id)"
              :size="15"
              class="done-icon"
            />
          </button>

          <button
            type="button"
            class="main-tab"
            :class="{ active: activeTab === 'practice' }"
            @click="switchTab('practice')"
          >
            <ClipboardCheck :size="17" />
            <span>Bài tập & Chấm điểm</span>
            <span class="tab-count mono">{{ unit.exercises.length }} bài · {{ unit.totalQuestions }} câu</span>
          </button>
        </div>
      </section>

      <!-- THEORY TAB -->
      <TheoryRenderer
        v-if="activeTab === 'theory'"
        :sections="unit.theory"
        :completed="isTheoryCompleted(unit.id)"
        @toggle-complete="toggleTheoryDone"
        @go-practice="switchTab('practice')"
      />

      <!-- PRACTICE TAB -->
      <section v-else class="practice-area">
        <!-- Exercise Set Picker -->
        <div v-if="unit.exercises.length > 1" class="ex-picker">
          <button
            v-for="(ex, idx) in unit.exercises"
            :key="ex.id"
            type="button"
            class="ex-chip"
            :class="{
              active: activeExercise?.id === ex.id,
              done: getAttempt(ex.id)?.submitted
            }"
            @click="selectExercise(ex.id)"
          >
            <span class="ex-idx mono">{{ idx + 1 }}</span>
            <span class="ex-name">{{ ex.title }}</span>
            <span v-if="ex.track || (ex.tracks && ex.tracks.length)" class="ex-audio">
              <Headphones :size="12" />
            </span>
            <span v-if="getAttempt(ex.id)?.submitted" class="ex-score mono">
              {{ getAttempt(ex.id)!.score }}/{{ getAttempt(ex.id)!.gradableTotal }}
            </span>
            <span v-else class="ex-qcount mono">{{ ex.questions.length }}c</span>
          </button>
        </div>

        <ExerciseRunner
          v-if="activeExercise"
          :unit-id="unit.id"
          :exercise="activeExercise"
        />

        <div v-else class="card loading-box">
          Unit này chưa có bài tập.
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.unit-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.unit-nav-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.prev-next {
  display: flex;
  gap: 8px;
}

.loading-box {
  padding: 48px 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: var(--text-muted);
}

.spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.unit-header {
  padding: 22px 24px 0;
  overflow: hidden;
}

.uh-top {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}

.uh-unit {
  font-size: 0.8rem;
  font-weight: 800;
  color: var(--primary);
  background: var(--primary-soft);
  padding: 3px 10px;
  border-radius: 6px;
}

.unit-header h1 {
  margin: 0 0 6px;
  font-size: 1.38rem;
  font-weight: 800;
  color: var(--text);
}

.uh-desc {
  margin: 0 0 18px;
  font-size: 0.9rem;
  color: var(--text-muted);
}

.main-tabs {
  display: flex;
  gap: 6px;
  border-top: 1px solid var(--border);
  margin: 0 -24px;
  padding: 0 24px;
  background: var(--surface-soft);
}

.main-tab {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 13px 18px;
  border: none;
  border-bottom: 3px solid transparent;
  background: transparent;
  color: var(--text-muted);
  font-size: 0.94rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.14s ease;
}

.main-tab:hover {
  color: var(--text);
}

.main-tab.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
  background: var(--surface);
}

.tab-count {
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--surface-soft);
  color: var(--text-muted);
}

.main-tab.active .tab-count {
  background: var(--primary-soft);
  color: var(--primary);
}

.done-icon {
  color: var(--success);
}

.practice-area {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ex-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ex-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 13px;
  border-radius: 10px;
  border: 1.5px solid var(--border);
  background: #fff;
  color: var(--text-muted);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.14s ease;
}

.ex-chip:hover {
  border-color: var(--primary-border);
  color: var(--text);
}

.ex-chip.active {
  border-color: var(--primary);
  background: var(--primary-soft);
  color: var(--primary);
}

.ex-chip.done:not(.active) {
  border-color: var(--success-border);
  background: var(--success-soft);
  color: #166534;
}

.ex-idx {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--surface-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.74rem;
  font-weight: 700;
}

.ex-chip.active .ex-idx {
  background: var(--primary);
  color: #fff;
}

.ex-audio {
  display: inline-flex;
  color: var(--listening);
}

.ex-score {
  font-size: 0.74rem;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--success);
  color: #fff;
  font-weight: 700;
}

.ex-qcount {
  font-size: 0.74rem;
  color: var(--text-light);
}
</style>
