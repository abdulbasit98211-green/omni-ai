import { HistoryItem, PromptTemplate } from './types';

export const MOCK_HISTORY: HistoryItem[] = [
  { id:'1', title:'Research paper summary', model:'claude',  group:'Today', preview: 'Here is a comprehensive summary of the findings...' },
  { id:'2', title:'Python async patterns',  model:'gemini',  group:'Today', preview: 'In Python, asyncio provides the backbone for async IO...' },
  { id:'3', title:'Marketing email draft',  model:'kimi',    group:'Yesterday', preview: 'Subject: Exclusive Early Access to Our New Platform!' },
  { id:'4', title:'Travel itinerary Tokyo', model:'grok',    group:'Yesterday', preview: 'Day 1: Arrive in Narita and settle into Shinjuku...' },
  { id:'5', title:'Explain quantum physics',model:'monica',  group:'Yesterday', preview: 'Quantum physics is the study of matter at the smallest scales.' },
  { id:'6', title:'React component library',model:'claude',  group:'Last 7 Days', preview: 'A component library strictly enforces UI consistency...' },
  { id:'7', title:'Startup pitch feedback', model:'gemini',  group:'Last 7 Days', preview: 'Your opening hook is strong, but the financial slide...' },
  { id:'8', title:'SQL query optimizer',    model:'chatgpt', group:'Last 7 Days', preview: 'Using an index on the user_id column will speed up...' },
  { id:'9', title:'Budget spreadsheet',     model:'kimi',    group:'Last 30 Days', preview: 'You can use this formula to calculate monthly run rate...' },
  { id:'10',title:'Cover letter writing',   model:'monica',  group:'Last 30 Days', preview: 'Dear Hiring Manager, I am writing to express my interest...' },
];

export const MOCK_TEMPLATES: PromptTemplate[] = [
  { id:'1', title: 'Code Reviewer', category: 'Development', template: 'Act as a Senior Software Engineer. Review the following code for performance, security, and readability optimizations:\n{code}' },
  { id:'2', title: 'Content Summarizer', category: 'Analysis', template: 'Please extract the 5 most critical insights from the following text and present them as bullet points:\n{text}' },
  { id:'3', title: 'Brainstorm Ideas', category: 'Creative', template: 'Give me 10 out-of-the-box creative ideas for marketing a new SaaS product tailored to independent freelancers.' }
];
