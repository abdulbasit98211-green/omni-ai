'use client';
import { useState } from 'react';
import { Search, X } from 'lucide-react';
import { MOCK_HISTORY } from '@/lib/mockData';

export default function SearchModal({ onClose }: { onClose: () => void }) {
  const [query, setQuery] = useState('');

  const filtered = MOCK_HISTORY.filter(h =>
    h.title.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div 
      className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-start justify-center pt-24 transition-all"
      onClick={onClose}
    >
      <div 
        className="bg-white rounded-2xl shadow-2xl w-full max-w-lg mx-4 overflow-hidden animate-in fade-in zoom-in-95 duration-200"
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center gap-3 px-4 py-4 border-b border-border">
          <Search size={18} className="text-text-muted shrink-0" />
          <input 
            autoFocus 
            className="flex-1 text-base outline-none placeholder:text-text-muted text-text-primary"
            placeholder="Search your chats..."
            value={query} 
            onChange={e => setQuery(e.target.value)} 
          />
          <button onClick={onClose} className="p-1 hover:bg-surface rounded-md transition-colors outline-none shrink-0" title="Close parameter">
             <X size={18} className="text-text-secondary" />
          </button>
        </div>
        <div className="max-h-[320px] overflow-y-auto chat-scroll py-2">
          {filtered.length === 0 && (
            <p className="text-center text-[13px] text-text-muted py-8">No results found</p>
          )}
          {filtered.map(item => (
            <div key={item.id}
              className="flex items-center gap-3 px-4 py-3 hover:bg-surface cursor-pointer text-[14px] text-text-primary transition-colors">
              <Search size={14} className="text-text-muted shrink-0" />
              <div className="flex flex-col flex-1 truncate">
                 <span className="truncate">{item.title}</span>
                 <span className="text-[11px] text-text-muted truncate mt-0.5">{item.preview}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
