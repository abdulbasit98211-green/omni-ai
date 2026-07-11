'use client';
import { Copy, RefreshCw, ThumbsUp, ThumbsDown, Star } from 'lucide-react';
import { Message } from '@/lib/types';
import ReactMarkdown from 'react-markdown';
import { useState } from 'react';

export default function MessageBubble({ message, onCopy, onToggleStar }: { message: Message, onCopy?: () => void, onToggleStar?: () => void }) {
  const isAI = message.role === 'ai';
  const [feedback, setFeedback] = useState(message.feedback || null);

  if (!isAI) {
    return (
      <div className="flex flex-col items-end mb-6 w-full group">
        <div className="max-w-[85%] sm:max-w-[80%] bg-[#E8E4F9] border border-[#D0CBF0] rounded-2xl rounded-tr-sm p-4 text-sm relative text-text-primary">
          <div className="markdown-content space-y-2">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        </div>
        <span className="text-[10px] text-text-muted mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-start mb-6 w-full max-w-[90%] sm:max-w-[85%] group">
      <div className="flex items-center gap-2 mb-1.5 pl-1 flex-wrap">
         <div className="bg-white px-2 py-0.5 rounded-full flex items-center gap-1.5 border border-border shadow-sm">
           <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: message.modelColor || '#E8E4F9' }}></div>
           <span className="text-[10px] font-medium text-text-secondary tracking-wide">{message.model}</span>
         </div>
         {/* Phase 1: Auto-routing badge */}
         {message.routedModel && (
           <div
             className="bg-violet-50 border border-violet-200 px-2 py-0.5 rounded-full flex items-center gap-1 cursor-default"
             title={message.routeReason || 'Auto-routed'}
           >
             <span className="text-[10px]">⚡</span>
             <span className="text-[10px] font-medium text-violet-600">
               Auto → {message.routedModel}
             </span>
           </div>
         )}
         <span className="text-[10px] text-text-muted opacity-0 group-hover:opacity-100 transition-opacity">
            {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
         </span>
      </div>

      <div 
        className="bg-white border rounded-2xl rounded-tl-sm p-4 text-sm shadow-sm w-full text-text-primary relative overflow-hidden"
        style={{ borderColor: 'rgba(0,0,0,0.09)' }} // using default border color
      >
        {/* Model Awareness Top Border overlay */}
        <div className="absolute top-0 left-0 right-0 h-[3px]" style={{ backgroundColor: message.modelColor || '#transparent' }} />
        <div className="markdown-content space-y-3 leading-relaxed mt-1">
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>
      </div>

      <div className="flex items-center gap-1.5 mt-2 pl-2 transition-opacity">
        {/* Quick Actions (only visible on hover unless pinned/feedback given) */}
        <div className={`flex items-center gap-1 ${message.starred || feedback ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'} transition-opacity`}>
          <button 
            className={`p-1.5 border ${message.starred ? 'border-amber-200 bg-amber-50 text-amber-500' : 'border-transparent text-text-secondary hover:bg-surface hover:border-border'} rounded-md transition-all`} 
            title="Star (Save to My Stuff)"
            onClick={onToggleStar}
          >
            <Star size={14} className={message.starred ? "fill-amber-500" : ""} />
          </button>
          
          <button className="p-1.5 border border-transparent rounded-md text-text-secondary hover:bg-surface hover:border-border transition-all" onClick={onCopy} title="Copy">
            <Copy size={14} />
          </button>
          
          <button className="p-1.5 border border-transparent rounded-md text-text-secondary hover:bg-surface hover:border-border transition-all" title="Retry">
            <RefreshCw size={14} />
          </button>
          
          {!feedback && (
            <>
              <button 
                className="p-1.5 border border-transparent rounded-md text-text-secondary hover:bg-surface hover:border-border transition-all" 
                title="Helpful"
                onClick={() => setFeedback('helpful')}
              >
                <ThumbsUp size={14} />
              </button>
              <button 
                className="p-1.5 border border-transparent rounded-md text-text-secondary hover:bg-surface hover:border-border transition-all" 
                title="Not Helpful"
                onClick={() => setFeedback('inaccurate')}
              >
                <ThumbsDown size={14} />
              </button>
            </>
          )}

          {feedback && (
            <div className="flex items-center gap-1 ml-1 px-2 py-1 bg-green-50 border border-green-200 text-green-700 text-[11px] font-medium rounded-md">
              <span>{feedback === 'helpful' ? '👍 Helpful' : '👎 Needs Work'}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
