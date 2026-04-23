'use client';
import { MOCK_TEMPLATES } from '@/lib/mockData';
import { Message } from '@/lib/types';
import { X, Star, FileText } from 'lucide-react';

export default function MyStuffModal({ 
  onClose, 
  messages 
}: { 
  onClose: () => void;
  messages: Message[];
}) {
  const starred = messages.filter(m => m.starred);

  return (
    <div 
      className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4 transition-all"
      onClick={onClose}
    >
      <div 
        className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[80vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200"
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-6 py-4 border-b border-border">
          <h2 className="text-lg font-semibold text-text-primary flex items-center gap-2">
            <Bookmark size={20} className="text-accent" />
            My Stuff
          </h2>
          <button onClick={onClose} className="p-1 hover:bg-surface rounded-md transition-colors outline-none shrink-0" title="Close My Stuff">
             <X size={18} className="text-text-secondary" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto chat-scroll p-6 flex flex-col gap-8">
          <section>
            <h3 className="text-sm font-semibold text-text-secondary uppercase tracking-wider mb-3 flex items-center gap-2">
              <Star size={16} className="text-amber-500" />
              Starred Messages ({starred.length})
            </h3>
            {starred.length === 0 ? (
              <div className="bg-surface rounded-xl p-4 text-sm text-text-muted text-center border border-dashed border-border py-8">
                You haven't starred any messages yet. Click the star icon on any AI response to save it here.
              </div>
            ) : (
              <div className="flex flex-col gap-3">
                {starred.map(m => (
                  <div key={m.id} className="bg-surface/50 border border-border rounded-xl p-4 text-sm text-text-primary shadow-sm hover:border-amber-200 transition-colors cursor-pointer group">
                    <div className="flex items-center gap-2 mb-2">
                      <div className="w-2 h-2 rounded-full" style={{backgroundColor: m.modelColor || '#ccc'}}></div>
                      <span className="text-[11px] font-medium text-text-secondary">{m.model}</span>
                    </div>
                    <div className="line-clamp-3">
                      {m.content}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section>
            <h3 className="text-sm font-semibold text-text-secondary uppercase tracking-wider mb-3 flex items-center gap-2">
              <FileText size={16} className="text-accent" />
              Prompt Templates
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {MOCK_TEMPLATES.map(t => (
                <div key={t.id} className="bg-white border border-border rounded-xl p-4 shadow-sm hover:shadow-md hover:border-accent/40 transition-all cursor-pointer group flex flex-col h-full">
                  <div className="flex items-center justify-between mb-1">
                    <h4 className="font-semibold text-[14px] text-text-primary group-hover:text-accent transition-colors">{t.title}</h4>
                    <span className="text-[10px] bg-accent-light text-accent px-2 py-0.5 rounded-full font-medium">{t.category}</span>
                  </div>
                  <p className="text-[12px] text-text-secondary line-clamp-3 mt-1 leading-relaxed">{t.template}</p>
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  )
}
// Adding missed Bookmark import
import { Bookmark } from 'lucide-react';
