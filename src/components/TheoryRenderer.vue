<script setup lang="ts">
import { Lightbulb, BookMarked, Volume2, CheckCircle2, Circle, Image as ImageIcon } from 'lucide-vue-next'
import type { TheorySection } from '@/types/toeic'
import AudioPlayer from './AudioPlayer.vue'
import { resolveAssetUrl } from '@/utils/assets'

defineProps<{
  sections: TheorySection[]
  completed: boolean
}>()

const emit = defineEmits<{
  (e: 'toggle-complete'): void
  (e: 'go-practice'): void
}>()
</script>

<template>
  <div class="theory-wrap">
    <div v-if="sections.length === 0" class="card empty-theory">
      <BookMarked :size="32" />
      <h3>Unit này tập trung thực hành giải đề</h3>
      <p>Bạn có thể chuyển ngay sang tab <strong>Bài tập</strong> để luyện đề và chấm điểm tự động.</p>
      <button type="button" class="btn btn-primary" @click="emit('go-practice')">
        Chuyển sang Bài tập →
      </button>
    </div>

    <article v-for="(sec, sIdx) in sections" :key="sec.id" class="card theory-section">
      <header class="sec-head">
        <div class="sec-title-row">
          <span class="sec-index mono">{{ String(sIdx + 1).padStart(2, '0') }}</span>
          <h2>{{ sec.title }}</h2>
        </div>
        <span v-if="sec.badge" class="badge badge-neutral">{{ sec.badge }}</span>
      </header>

      <div class="sec-body">
        <template v-for="(blk, bIdx) in sec.blocks" :key="bIdx">
          <!-- Paragraph -->
          <div v-if="blk.type === 'paragraph'" class="blk-paragraph">
            <h4 v-if="blk.heading">{{ blk.heading }}</h4>
            <p class="pre-wrap">{{ blk.text }}</p>
          </div>

          <!-- Bullet List -->
          <div v-else-if="blk.type === 'list'" class="blk-list">
            <h4 v-if="blk.heading">{{ blk.heading }}</h4>
            <ul>
              <li v-for="(it, i) in blk.items" :key="i">{{ it }}</li>
            </ul>
          </div>

          <!-- Callout Tip -->
          <div v-else-if="blk.type === 'tip'" class="blk-tip">
            <div class="tip-title">
              <Lightbulb :size="16" />
              <span>{{ blk.heading || 'Lưu ý quan trọng' }}</span>
            </div>
            <p v-if="blk.text" class="pre-wrap">{{ blk.text }}</p>
            <ul v-if="blk.items && blk.items.length">
              <li v-for="(it, i) in blk.items" :key="i">{{ it }}</li>
            </ul>
          </div>

          <!-- Example box -->
          <div v-else-if="blk.type === 'example'" class="blk-example">
            <div class="ex-title">{{ blk.heading || 'Ví dụ minh họa' }}</div>
            <p v-if="blk.text" class="pre-wrap">{{ blk.text }}</p>
            <ul v-if="blk.items && blk.items.length">
              <li v-for="(it, i) in blk.items" :key="i">{{ it }}</li>
            </ul>
          </div>

          <!-- Vocab Track (Language Building) -->
          <div v-else-if="blk.type === 'vocab-track'" class="blk-vocab">
            <div class="vocab-head">
              <div class="vocab-title">
                <Volume2 :size="16" />
                <span>{{ blk.heading || 'Language Building — Nghe & lặp lại' }}</span>
              </div>
              <span v-if="blk.items" class="badge badge-listening">{{ blk.items.length }} cụm từ</span>
            </div>
            <AudioPlayer v-if="blk.track" :track="blk.track" :label="blk.heading" compact />
            <div v-if="blk.items && blk.items.length" class="vocab-grid">
              <div v-for="(word, wIdx) in blk.items" :key="wIdx" class="vocab-pill">
                <span class="vocab-num mono">{{ wIdx + 1 }}</span>
                <span>{{ word }}</span>
              </div>
            </div>
          </div>

          <!-- Table -->
          <div v-else-if="blk.type === 'table'" class="blk-table-wrap">
            <h4 v-if="blk.heading">{{ blk.heading }}</h4>
            <div class="table-scroll">
              <table class="theory-table">
                <thead v-if="blk.headers && blk.headers.length">
                  <tr>
                    <th v-for="(h, hi) in blk.headers" :key="hi">{{ h }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, ri) in blk.rows" :key="ri">
                    <td v-for="(cell, ci) in row" :key="ci">{{ cell }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Image / Diagram -->
          <figure v-else-if="blk.type === 'image' && blk.image" class="blk-figure">
            <div class="fig-head" v-if="blk.heading">
              <ImageIcon :size="15" />
              <span>{{ blk.heading }}</span>
            </div>
            <img :src="resolveAssetUrl(blk.image)" :alt="blk.caption || blk.heading || 'Minh họa'" loading="lazy" />
            <figcaption v-if="blk.caption">{{ blk.caption }}</figcaption>
          </figure>
        </template>
      </div>
    </article>

    <div v-if="sections.length > 0" class="theory-footer card">
      <button
        type="button"
        class="btn"
        :class="completed ? 'btn-success' : ''"
        @click="emit('toggle-complete')"
      >
        <CheckCircle2 v-if="completed" :size="17" />
        <Circle v-else :size="17" />
        <span>{{ completed ? 'Đã hoàn thành Lý thuyết' : 'Đánh dấu đã học xong Lý thuyết' }}</span>
      </button>

      <button type="button" class="btn btn-primary" @click="emit('go-practice')">
        Làm Bài tập Unit này →
      </button>
    </div>
  </div>
</template>

<style scoped>
.theory-wrap {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.empty-theory {
  padding: 48px 24px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  color: var(--text-muted);
}

.empty-theory h3 {
  margin: 0;
  color: var(--text);
}

.theory-section {
  overflow: hidden;
}

.sec-head {
  padding: 16px 22px;
  background: var(--surface-soft);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.sec-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.sec-index {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--primary);
  color: #fff;
  font-size: 0.78rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sec-head h2 {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 700;
}

.sec-body {
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.sec-body h4 {
  margin: 0 0 6px;
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--text);
}

.pre-wrap {
  margin: 0;
  white-space: pre-line;
  color: var(--text-muted);
  font-size: 0.93rem;
}

.blk-list ul,
.blk-tip ul,
.blk-example ul {
  margin: 4px 0 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: var(--text-muted);
  font-size: 0.92rem;
}

.blk-tip {
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-left: 4px solid #f59e0b;
  border-radius: var(--radius-sm);
  padding: 14px 16px;
}

.tip-title {
  display: flex;
  align-items: center;
  gap: 7px;
  font-weight: 700;
  color: #b45309;
  font-size: 0.9rem;
  margin-bottom: 6px;
}

.blk-example {
  background: #f8fafc;
  border: 1px solid var(--border);
  border-left: 4px solid var(--primary);
  border-radius: var(--radius-sm);
  padding: 14px 16px;
}

.ex-title {
  font-weight: 700;
  font-size: 0.88rem;
  color: var(--primary);
  margin-bottom: 6px;
}

.blk-vocab {
  background: #f8fafc;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.vocab-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.vocab-title {
  display: flex;
  align-items: center;
  gap: 7px;
  font-weight: 700;
  color: var(--listening);
  font-size: 0.94rem;
}

.vocab-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 8px;
}

.vocab-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 7px 11px;
  font-size: 0.87rem;
  font-weight: 500;
  color: var(--text);
}

.vocab-num {
  font-size: 0.72rem;
  color: var(--text-light);
  min-width: 18px;
}

.table-scroll {
  overflow-x: auto;
}

.theory-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.88rem;
}

.theory-table th,
.theory-table td {
  border: 1px solid var(--border);
  padding: 9px 12px;
  text-align: left;
  vertical-align: top;
}

.theory-table th {
  background: var(--surface-soft);
  font-weight: 700;
  color: var(--text);
}

.theory-table td {
  color: var(--text-muted);
}

.blk-figure {
  margin: 0;
  background: #f8fafc;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 14px;
  text-align: center;
}

.fig-head {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--text-muted);
  margin-bottom: 10px;
  text-align: left;
}

.blk-figure img {
  max-width: 100%;
  max-height: 460px;
  border-radius: 8px;
  object-fit: contain;
}

.blk-figure figcaption {
  margin-top: 8px;
  font-size: 0.82rem;
  color: var(--text-light);
}

.theory-footer {
  padding: 16px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
</style>
