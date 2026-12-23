<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { BookOpen, GraduationCap, Headphones, CheckCircle2 } from 'lucide-vue-next'
import { unitsIndex } from '@/data/unitsIndex'
import { useProgress } from '@/composables/useProgress'

const route = useRoute()
const router = useRouter()
const { overallStats } = useProgress()

const currentUnitId = computed(() => (route.name === 'unit' ? String(route.params.id || '') : ''))

function onJumpUnit(e: Event) {
  const val = (e.target as HTMLSelectElement).value
  if (val) {
    router.push({ name: 'unit', params: { id: val } })
  } else {
    router.push({ name: 'dashboard' })
  }
}
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="container topbar-inner">
        <router-link to="/" class="brand">
          <div class="brand-icon">
            <GraduationCap :size="20" />
          </div>
          <div>
            <div class="brand-title">TOEIC 450+ Mastery</div>
            <div class="brand-sub">24 Units · Lý thuyết & Tự động chấm bài</div>
          </div>
        </router-link>

        <div class="topbar-controls">
          <div class="unit-jumper">
            <BookOpen :size="15" class="jumper-icon" />
            <select :value="currentUnitId" @change="onJumpUnit" aria-label="Chọn nhanh Unit">
              <option value="">Tất cả 24 Units</option>
              <option v-for="u in unitsIndex" :key="u.id" :value="u.id">
                Unit {{ String(u.lessonNumber).padStart(2, '0') }} · {{ u.part }} — {{ u.shortTitle }}
              </option>
            </select>
          </div>

          <div class="stat-pill" title="Tổng bài tập đã hoàn thành & độ chính xác">
            <CheckCircle2 :size="15" />
            <span>{{ overallStats.completedExercises }} bài</span>
            <span v-if="overallStats.totalGradable > 0" class="pill-acc">
              · {{ overallStats.accuracy }}% đúng
            </span>
          </div>
        </div>
      </div>
    </header>

    <main class="main-content">
      <router-view />
    </main>

    <footer class="app-footer">
      <div class="container footer-inner">
        <span>TOEIC 450+ Interactive Study App · Dữ liệu giáo trình 24 Units + 85 Audio Tracks</span>
        <span class="footer-right">
          <Headphones :size="14" /> Lưu tiến độ tự động trên trình duyệt
        </span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}

.topbar-inner {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.brand-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
}

.brand-title {
  font-weight: 800;
  font-size: 1rem;
  color: var(--text);
  line-height: 1.2;
}

.brand-sub {
  font-size: 0.74rem;
  color: var(--text-light);
}

.topbar-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.unit-jumper {
  position: relative;
  display: flex;
  align-items: center;
}

.jumper-icon {
  position: absolute;
  left: 10px;
  color: var(--text-light);
  pointer-events: none;
}

.unit-jumper select {
  padding: 7px 12px 7px 32px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-size: 0.84rem;
  font-weight: 500;
  max-width: 280px;
  cursor: pointer;
}

.unit-jumper select:focus {
  outline: none;
  border-color: var(--primary);
}

.stat-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--primary-soft);
  border: 1px solid var(--primary-border);
  color: var(--primary);
  font-size: 0.82rem;
  font-weight: 700;
}

.pill-acc {
  color: var(--success);
}

.main-content {
  flex: 1;
  padding: 24px 0 48px;
}

.app-footer {
  border-top: 1px solid var(--border);
  background: var(--surface);
  padding: 16px 0;
  font-size: 0.8rem;
  color: var(--text-light);
}

.footer-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.footer-right {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

@media (max-width: 720px) {
  .brand-sub,
  .stat-pill {
    display: none;
  }
  .unit-jumper select {
    max-width: 180px;
  }
}
</style>
