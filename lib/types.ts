export type Role = 'user' | 'ai'

export interface Message {
  id: string
  role: Role
  content: string
  model?: string
  modelColor?: string
  timestamp: Date
  starred?: boolean
  feedback?: 'helpful' | 'creative' | 'inaccurate' | 'too-long' | null
  routedModel?: string
  routeReason?: string
}

export interface FileChip {
  id: string
  name: string
  size: string
  content?: string
  type?: 'document' | 'image'
  data_uri?: string
}



export interface ToastItem {
  id: string
  message: string
}

export interface Model {
  id: string;
  name: string;
  color: string;
  description: string;
}

export interface HistoryItem {
  id: string;
  title: string;
  model: string;
  group: string;
  preview?: string;
}

export interface PromptTemplate {
  id: string;
  title: string;
  template: string;
  category: string;
}
