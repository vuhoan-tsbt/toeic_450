<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  Headphones,
  BookOpen,
  ClipboardCheck,
  Search,
  PlayCircle,
  CheckCircle2,
  Award,
  Trash2,
  ArrowRight
} from 'lucide-vue-next'
import { unitsIndex } from '@/data/unitsIndex'
import { useProgress } from '@/composables/useProgress'
import type { SkillType } from '@/types/toeic'

const router = useRouter()
const { state, overallStats, getUnitStats, clearAllProgress } = useProgress()

const skillFilter = ref<'all' | SkillType>('all')
const partFilter = ref<string>('all')
const searchQuery = ref('')

const partsList = ['all', 'Part 1', 'Part 2', 'Part 3', 'Part 4', 'Part 5', 'Part 6', 'Part 7']

const totalBookQuestions = computed(() =>
  unitsIndex.reduce((acc, u) => acc + u.totalQuestions, 0)
)

const totalExerciseSets = computed(() =>
  unitsIndex.reduce((acc, u) => acc + u.exerciseSetCount, 0)
)

const filteredUnits = computed(() => {
  return unitsIndex.filter((u) => {
    if (skillFilter.value !== 'all' && u.skill !== skillFilter.value) return false
    if (partFilter.value !== 'all' && !u.part.includes(partFilter.value)) return false
    if (searchQuery.value.trim()) {
      const q = searchQuery.value.trim().toLowerCase()
      const hay = `unit ${u.lessonNumber} lesson ${u.lessonNumber} ${u.title} ${u.part} ${u.description}`.toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })
})

const resumeUnit = computed(() => {
  if (!state.lastVisitedUnit) return unitsIndex[0]
  return unitsIndex.find((u) => u.id === state.lastVisitedUnit) || unitsIndex[0]
})

function openUnit(unitId: string, tab: 'theory' | 'practice' = 'theory') {
  router.push({ name: 'unit', params: { id: unitId }, query: { tab } })
}

function confirmReset() {
  if (window.confirm('Bạn có chắc muốn xóa toàn bộ lịch sử làm bài và điểm số đã lưu?')) {
    clearAllProgress()
  }
}

function skillLabel(s: SkillType): string {
  if (s === 'listening') return 'Listening'
  if (s === 'reading') return 'Reading'
  return 'Tổng hợp'
}
</script>

<template>
  <div class="container dashboard">
    <!-- Hero Overview -->
    <section class="hero card">
      <div class="hero-left">
        <span class="badge badge-listening">Giáo trình TOEIC 450+ · 24 Units</span>
        <h1>Lộ trình học Lý thuyết & Luyện đề TOEIC 450+</h1>
        <p class="hero-desc">
          Trọn bộ <strong>24 bài học</strong> theo sách, phân tách rõ phần <strong>Lý thuyết</strong> (ngữ pháp, chiến thuật, từ vựng kèm audio) và phần <strong>Bài tập</strong> với hệ thống <strong>tự động chấm điểm</strong>, hiển thị đáp án, transcript và lời giải chi tiết.
        </p>

        <div class="hero-cta">
          <button
            v-if="resumeUnit"
            type="button"
            class="btn btn-primary"
            @click="openUnit(resumeUnit.id, 'theory')"
          >
            <PlayCircle :size="17" />
            {{ state.lastVisitedUnit ? `Tiếp tục Unit ${resumeUnit.lessonNumber}` : 'Bắt đầu từ Unit 1' }}
          </button>
          <button
            v-if="overallStats.completedExercises > 0"
            type="button"
            class="btn btn-danger-soft btn-sm"
            @click="confirmReset"
          >
            <Trash2 :size="14" />
            Xóa tiến độ
          </button>
        </div>
      </div>

      <div class="hero-stats">
        <div class="stat-box">
          <div class="stat-val mono">{{ overallStats.completedExercises }}/{{ totalExerciseSets }}</div>
          <div class="stat-lbl">Bài tập đã nộp</div>
        </div>
        <div class="stat-box">
          <div class="stat-val mono">
            {{ overallStats.totalGradable > 0 ? `${overallStats.accuracy}%` : '—' }}
          </div>
          <div class="stat-lbl">Độ chính xác TB</div>
        </div>
        <div class="stat-box">
          <div class="stat-val mono">{{ overallStats.completedTheoryCount }}/24</div>
          <div class="stat-lbl">Lý thuyết đã xong</div>
        </div>
        <div class="stat-box">
          <div class="stat-val mono">{{ totalBookQuestions }}</div>
          <div class="stat-lbl">Tổng câu hỏi</div>
        </div>
      </div>
    </section>

    <!-- Filter & Search Bar -->
    <section class="filter-bar">
      <div class="skill-tabs">
        <button
          type="button"
          class="tab-pill"
          :class="{ active: skillFilter === 'all' }"
          @click="skillFilter = 'all'"
        >
          Tất cả ({{ unitsIndex.length }})
        </button>
        <button
          type="button"
          class="tab-pill"
          :class="{ active: skillFilter === 'listening' }"
          @click="skillFilter = 'listening'"
        >
          <Headphones :size="15" />
          Listening
        </button>
        <button
          type="button"
          class="tab-pill"
          :class="{ active: skillFilter === 'reading' }"
          @click="skillFilter = 'reading'"
        >
          <BookOpen :size="15" />
          Reading
        </button>
        <button
          type="button"
          class="tab-pill"
          :class="{ active: skillFilter === 'review' }"
          @click="skillFilter = 'review'"
        >
          <Award :size="15" />
          Kiểm tra
        </button>
      </div>

      <div class="search-wrap">
        <Search :size="16" class="search-icon" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Tìm Unit, Part, chủ điểm ngữ pháp..."
        />
      </div>
    </section>

    <div class="part-chips">
      <button
        v-for="p in partsList"
        :key="p"
        type="button"
        class="part-chip"
        :class="{ active: partFilter === p }"
        @click="partFilter = p"
      >
        {{ p === 'all' ? 'Mọi Part' : p }}
      </button>
    </div>

    <!-- 24 Units Grid -->
    <section class="units-grid">
      <article
        v-for="u in filteredUnits"
        :key="u.id"
        class="card unit-card"
        @click="openUnit(u.id, u.theoryCount > 0 ? 'theory' : 'practice')"
      >
        <div class="unit-card-top">
          <span class="unit-num mono">UNIT {{ String(u.lessonNumber).padStart(2, '0') }}</span>
          <div class="unit-badges">
            <span class="badge" :class="`badge-${u.skill}`">{{ skillLabel(u.skill) }}</span>
            <span class="badge badge-neutral">{{ u.part }}</span>
          </div>
        </div>

        <h3 class="unit-title">{{ u.shortTitle }}</h3>
        <p class="unit-desc">{{ u.description }}</p>

        <div class="unit-meta">
          <span v-if="u.theoryCount > 0">
            <BookOpen :size="13" /> {{ u.theoryCount }} mục lý thuyết
          </span>
          <span>
            <ClipboardCheck :size="13" /> {{ u.exerciseSetCount }} bài ({{ u.totalQuestions }} câu)
          </span>
          <span v-if="u.tracks.length > 0">
            <Headphones :size="13" /> {{ u.tracks.length }} track
          </span>
        </div>

        <!-- Progress Bar -->
        <div class="unit-progress">
          <div class="prog-row">
            <span>
              Tiến độ:
              <strong>{{ getUnitStats(u.id, u.exerciseSetCount).completedSets }}/{{ u.exerciseSetCount }}</strong>
            </span>
            <span
              v-if="getUnitStats(u.id, u.exerciseSetCount).accuracy !== null"
              class="acc-tag mono"
            >
              {{ getUnitStats(u.id, u.exerciseSetCount).accuracy }}% đúng
            </span>
            <span
              v-else-if="getUnitStats(u.id, u.exerciseSetCount).theoryDone"
              class="acc-tag"
            >
              <CheckCircle2 :size="13" /> Đã học LT
            </span>
          </div>
          <div class="prog-track">
            <div
              class="prog-fill"
              :style="{ width: `${getUnitStats(u.id, u.exerciseSetCount).pct}%` }"
            />
          </div>
        </div>

        <div class="unit-card-actions" @click.stop>
          <button
            v-if="u.theoryCount > 0"
            type="button"
            class="btn btn-sm"
            @click="openUnit(u.id, 'theory')"
          >
            Lý thuyết
          </button>
          <button
            type="button"
            class="btn btn-primary btn-sm"
            @click="openUnit(u.id, 'practice')"
          >
            Làm bài <ArrowRight :size="13" />
          </button>
        </div>
      </article>
    </section>
  </div>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hero {
  padding: 28px;
  background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
  border-color: var(--primary-border);
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
  gap: 24px;
  align-items: center;
}

.hero-left h1 {
  margin: 12px 0 10px;
  font-size: 1.65rem;
  font-weight: 800;
  line-height: 1.25;
  color: var(--text);
}

.hero-desc {
  margin: 0 0 18px;
  color: var(--text-muted);
  font-size: 0.94rem;
}

.hero-cta {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.hero-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.stat-box {
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 14px 16px;
}

.stat-val {
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--primary);
}

.stat-lbl {
  font-size: 0.78rem;
  color: var(--text-light);
  margin-top: 2px;
}

/* Filter bar */
.filter-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.skill-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.tab-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-muted);
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.14s ease;
}

.tab-pill.active {
  background: var(--text);
  border-color: var(--text);
  color: #fff;
}

.search-wrap {
  position: relative;
  min-width: 260px;
  flex: 1;
  max-width: 360px;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-light);
}

.search-wrap input {
  width: 100%;
  padding: 9px 14px 9px 36px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface);
  font-size: 0.88rem;
}

.search-wrap input:focus {
  outline: none;
  border-color: var(--primary);
}

.part-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.part-chip {
  padding: 5px 12px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-muted);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}

.part-chip.active {
  background: var(--primary-soft);
  border-color: var(--primary);
  color: var(--primary);
}

/* Units grid */
.units-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
  gap: 16px;
}

.unit-card {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  cursor: pointer;
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}

.unit-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-border);
}

.unit-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.unit-num {
  font-size: 0.78rem;
  font-weight: 800;
  color: var(--primary);
  letter-spacing: 0.04em;
}

.unit-badges {
  display: flex;
  gap: 6px;
}

.unit-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: var(--text);
  line-height: 1.35;
}

.unit-desc {
  margin: 0;
  font-size: 0.84rem;
  color: var(--text-muted);
  line-height: 1.5;
  flex: 1;
}

.unit-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.78rem;
  color: var(--text-light);
}

.unit-meta span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.unit-progress {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding-top: 6px;
  border-top: 1px solid var(--surface-soft);
}

.prog-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.78rem;
  color: var(--text-muted);
}

.acc-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--success);
  font-weight: 700;
}

.prog-track {
  height: 6px;
  background: var(--surface-soft);
  border-radius: 999px;
  overflow: hidden;
}

.prog-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary), #4f46e5);
  border-radius: 999px;
  transition: width 0.25s ease;
}

.unit-card-actions {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.unit-card-actions .btn {
  flex: 1;
}

@media (max-width: 860px) {
  .hero {
    grid-template-columns: 1fr;
    padding: 20px;
  }
}
</style>
