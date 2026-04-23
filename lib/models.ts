import { Model } from './types';

export const MODELS: Model[] = [
  { id: 'chatgpt', name: 'ChatGPT', color: '#10a37f', description: 'General tasks' },
  { id: 'gemini',  name: 'Gemini',  color: '#1D9E75', description: 'Research' },
  { id: 'claude',  name: 'Claude',  color: '#7F77DD', description: 'Reasoning' },
  { id: 'monica',  name: 'Monica',  color: '#D4537E', description: 'Conversation' },
  { id: 'kimi',    name: 'Kimi',    color: '#378ADD', description: 'Long documents' },
  { id: 'grok',    name: 'Grok',    color: '#BA7517', description: 'Real-time info' },
];
