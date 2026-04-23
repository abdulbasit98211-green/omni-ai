'use client';
import { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import { Message, Model } from '@/lib/types';
import { MessageCircle } from 'lucide-react';

export default function ChatArea({ 
  messages, 
  isTyping, 
  activeModel, 
  onCopy,
  onSuggestionClick
}: { 
  messages: Message[], 
  isTyping: boolean, 
  activeModel: Model,
  onCopy: () => void,
  onSuggestionClick: (text: string) => void
}) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (endRef.current) {
      endRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isTyping]);

  const categories = [
    {
      title: 'Create',
      suggestions: ['Write code', 'Brainstorm ideas']
    },
    {
      title: 'Analyze',
      suggestions: ['Summarize a document', 'Explain a concept']
    },
    {
      title: 'Research',
      suggestions: ['Translate text', 'Generate an image prompt']
    }
  ];

  return (
    <div className="flex-1 overflow-y-auto chat-scroll p-4 lg:p-8 flex flex-col justify-start">
      {messages.length === 0 ? (
        <div className="flex-1 flex flex-col items-center justify-center mt-[-8vh] max-w-3xl mx-auto w-full px-4">
          <div className="w-14 h-14 bg-accent-light text-accent rounded-full flex items-center justify-center mb-6">
            <MessageCircle size={28} />
          </div>
          <h1 className="text-[24px] font-semibold mb-2 text-text-primary text-center tracking-tight">Hello! What would you like to explore?</h1>
          <p className="text-text-secondary mb-10 text-center text-[15px]">Pick a category or type below to start.</p>
          
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 w-full max-w-2xl">
            {categories.map((cat, i) => (
               <div key={i} className="flex flex-col gap-2">
                 <h3 className="text-[11px] uppercase tracking-widest text-text-muted font-semibold pl-1 mb-1">{cat.title}</h3>
                 {cat.suggestions.map((s, j) => (
                   <button 
                     key={j} 
                     onClick={() => onSuggestionClick(s)}
                     className="w-full text-left px-4 py-3 bg-white border border-border rounded-xl text-[13px] hover:border-accent/40 hover:bg-surface focus:bg-surface focus:border-accent/40 focus:outline-none transition-all text-text-secondary hover:text-text-primary font-medium shadow-sm hover:shadow-md"
                   >
                     {s}
                   </button>
                 ))}
               </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="max-w-3xl mx-auto w-full flex flex-col">
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} onCopy={onCopy} />
          ))}
          {isTyping && (
             <div className="flex flex-col items-start mb-6 w-full max-w-[85%] group">
                <div className="flex items-center gap-2 mb-1.5 pl-1">
                   <div className="bg-white px-2 py-0.5 rounded-full flex items-center gap-1.5 border border-border shadow-sm">
                     <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: activeModel.color }}></div>
                     <span className="text-[10px] font-medium text-text-secondary tracking-wide">{activeModel.name}</span>
                   </div>
                </div>
                <div className="bg-white border border-border rounded-2xl rounded-tl-sm p-4 text-sm shadow-sm flex gap-1 h-12 items-center w-[60px] justify-center">
                  <div className="w-1.5 h-1.5 rounded-full bg-text-muted dot-1"></div>
                  <div className="w-1.5 h-1.5 rounded-full bg-text-muted dot-2"></div>
                  <div className="w-1.5 h-1.5 rounded-full bg-text-muted dot-3"></div>
                </div>
             </div>
          )}
          <div ref={endRef} className="h-4 shrink-0" />
        </div>
      )}
    </div>
  );
}
