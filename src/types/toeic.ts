export type SkillType = 'listening' | 'reading' | 'review'

export type ExerciseKind =
  | 'part1'
  | 'part2'
  | 'part3'
  | 'part4'
  | 'part5'
  | 'part6'
  | 'part7'
  | 'fill-blank'
  | 'choice-inline'

export interface TheoryBlock {
  type: 'paragraph' | 'list' | 'tip' | 'vocab-track' | 'table' | 'image' | 'example'
  heading?: string
  text?: string
  items?: string[]
  track?: number
  headers?: string[]
  rows?: string[][]
  image?: string
  caption?: string
}

export interface TheorySection {
  id: string
  title: string
  badge?: string
  blocks: TheoryBlock[]
}

export interface QuestionOption {
  label: 'A' | 'B' | 'C' | 'D'
  text: string
}

export interface PassageBlock {
  id: string
  title: string
  questionRange?: string
  content: string
  images?: string[]
}

export interface QuestionItem {
  id: string
  number: number
  prompt: string
  image?: string
  images?: string[]
  passageId?: string
  groupLabel?: string
  track?: number
  options: QuestionOption[]
  /** 'A' | 'B' | 'C' | 'D' for MCQ, or expected text for fill-blank; '' if self-check */
  correctAnswer: string
  /** Hide option texts until graded (for authentic Part 1 / Part 2 audio listening tests) */
  hideOptionsDuringTest?: boolean
  transcript?: string
  explanation?: string
}

export interface ExerciseSet {
  id: string
  title: string
  subtitle?: string
  kind: ExerciseKind
  track?: number
  tracks?: number[]
  instructions?: string
  passages?: PassageBlock[]
  questions: QuestionItem[]
}

export interface UnitSummary {
  id: string
  lessonNumber: number
  title: string
  shortTitle: string
  skill: SkillType
  part: string
  pageRange: string
  description: string
  tracks: number[]
  theoryCount: number
  exerciseSetCount: number
  totalQuestions: number
}

export interface UnitData extends UnitSummary {
  theory: TheorySection[]
  exercises: ExerciseSet[]
}

export interface AttemptRecord {
  exerciseId: string
  unitId: string
  answers: Record<string, string>
  submitted: boolean
  score: number
  total: number
  gradableTotal: number
  updatedAt: number
  durationSeconds?: number
}
