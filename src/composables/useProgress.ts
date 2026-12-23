import { reactive, computed } from 'vue'
import type { AttemptRecord, ExerciseSet, QuestionItem } from '@/types/toeic'

const STORAGE_KEY = 'toeic450_progress_v1'
const CUSTOM_KEY_STORAGE = 'toeic450_custom_keys_v1'

interface StoredState {
  attempts: Record<string, AttemptRecord>
  completedTheory: Record<string, boolean>
  lastVisitedUnit: string | null
}

function loadState(): StoredState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      return {
        attempts: parsed.attempts || {},
        completedTheory: parsed.completedTheory || {},
        lastVisitedUnit: parsed.lastVisitedUnit || null
      }
    }
  } catch {
    // ignore corrupted storage
  }
  return { attempts: {}, completedTheory: {}, lastVisitedUnit: null }
}

function loadCustomKeys(): Record<string, string> {
  try {
    const raw = localStorage.getItem(CUSTOM_KEY_STORAGE)
    if (raw) return JSON.parse(raw)
  } catch {
    // ignore
  }
  return {}
}

const state = reactive<StoredState>(loadState())
const customKeys = reactive<Record<string, string>>(loadCustomKeys())

function persist() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch {
    // ignore quota errors
  }
}

function persistCustomKeys() {
  try {
    localStorage.setItem(CUSTOM_KEY_STORAGE, JSON.stringify(customKeys))
  } catch {
    // ignore
  }
}

export function normalizeAnswer(val: string | undefined): string {
  if (!val) return ''
  return val.trim().toLowerCase().replace(/\s+/g, ' ').replace(/[.,!?;:'"’`]+$/g, '')
}

export function getEffectiveAnswer(q: QuestionItem): string {
  return (q.correctAnswer && q.correctAnswer.trim()) || customKeys[q.id] || ''
}

export function isQuestionCorrect(q: QuestionItem, userAnswer: string | undefined): boolean | null {
  const expected = getEffectiveAnswer(q)
  if (!expected) return null // ungraded / self-check
  if (!userAnswer || !userAnswer.trim()) return false

  // MCQ single letter
  if (q.options && q.options.length > 0 && /^[A-D]$/i.test(expected.trim())) {
    return userAnswer.trim().toUpperCase() === expected.trim().toUpperCase()
  }

  // Fill-in-the-blank: support alternatives separated by "|" or "/"
  const candidates = expected.split(/[|/]/).map((s) => normalizeAnswer(s)).filter(Boolean)
  const actual = normalizeAnswer(userAnswer)
  return candidates.includes(actual)
}

export function useProgress() {
  function getAttempt(exerciseId: string): AttemptRecord | undefined {
    return state.attempts[exerciseId]
  }

  function saveDraftAnswer(unitId: string, exercise: ExerciseSet, questionId: string, value: string) {
    const existing = state.attempts[exercise.id] || {
      exerciseId: exercise.id,
      unitId,
      answers: {},
      submitted: false,
      score: 0,
      total: exercise.questions.length,
      gradableTotal: 0,
      updatedAt: Date.now()
    }
    existing.answers = { ...existing.answers, [questionId]: value }
    existing.updatedAt = Date.now()
    state.attempts[exercise.id] = existing
    persist()
  }

  function submitExercise(unitId: string, exercise: ExerciseSet, answers: Record<string, string>, durationSeconds?: number): AttemptRecord {
    let score = 0
    let gradableTotal = 0
    for (const q of exercise.questions) {
      const verdict = isQuestionCorrect(q, answers[q.id])
      if (verdict !== null) {
        gradableTotal++
        if (verdict) score++
      }
    }
    const rec: AttemptRecord = {
      exerciseId: exercise.id,
      unitId,
      answers: { ...answers },
      submitted: true,
      score,
      total: exercise.questions.length,
      gradableTotal,
      updatedAt: Date.now(),
      durationSeconds
    }
    state.attempts[exercise.id] = rec
    persist()
    return rec
  }

  function resetExercise(exerciseId: string) {
    delete state.attempts[exerciseId]
    persist()
  }

  function setCustomKey(questionId: string, keyVal: string) {
    if (!keyVal.trim()) {
      delete customKeys[questionId]
    } else {
      customKeys[questionId] = keyVal.trim().toUpperCase()
    }
    persistCustomKeys()
  }

  function markTheoryCompleted(unitId: string, done: boolean) {
    state.completedTheory[unitId] = done
    persist()
  }

  function isTheoryCompleted(unitId: string): boolean {
    return !!state.completedTheory[unitId]
  }

  function setLastVisitedUnit(unitId: string) {
    state.lastVisitedUnit = unitId
    persist()
  }

  function getUnitStats(unitId: string, totalExerciseSets: number) {
    const attempts = Object.values(state.attempts).filter((a) => a.unitId === unitId && a.submitted)
    const completedSets = attempts.length
    const totalScore = attempts.reduce((acc, a) => acc + a.score, 0)
    const totalGradable = attempts.reduce((acc, a) => acc + a.gradableTotal, 0)
    const accuracy = totalGradable > 0 ? Math.round((totalScore / totalGradable) * 100) : null
    const pct = totalExerciseSets > 0 ? Math.min(100, Math.round((completedSets / totalExerciseSets) * 100)) : 0
    return {
      completedSets,
      totalSets: totalExerciseSets,
      totalScore,
      totalGradable,
      accuracy,
      pct,
      theoryDone: !!state.completedTheory[unitId]
    }
  }

  const overallStats = computed(() => {
    const submitted = Object.values(state.attempts).filter((a) => a.submitted)
    const totalScore = submitted.reduce((s, a) => s + a.score, 0)
    const totalGradable = submitted.reduce((s, a) => s + a.gradableTotal, 0)
    const accuracy = totalGradable > 0 ? Math.round((totalScore / totalGradable) * 100) : 0
    const completedTheoryCount = Object.values(state.completedTheory).filter(Boolean).length
    const activeUnitIds = new Set(submitted.map((a) => a.unitId))
    return {
      completedExercises: submitted.length,
      totalScore,
      totalGradable,
      accuracy,
      completedTheoryCount,
      startedUnits: activeUnitIds.size
    }
  })

  function clearAllProgress() {
    state.attempts = {}
    state.completedTheory = {}
    state.lastVisitedUnit = null
    persist()
  }

  return {
    state,
    customKeys,
    overallStats,
    getAttempt,
    saveDraftAnswer,
    submitExercise,
    resetExercise,
    setCustomKey,
    markTheoryCompleted,
    isTheoryCompleted,
    setLastVisitedUnit,
    getUnitStats,
    clearAllProgress
  }
}
