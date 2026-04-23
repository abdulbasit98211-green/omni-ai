'use client';
import { X, Keyboard } from 'lucide-react';

export default function ShortcutsModal({ onClose }: { onClose: () => void }) {
  const categories = [
    {
      title: "Global navigation",
      shortcuts: [
        { key: "Ctrl + K", desc: "Search chats" },
        { key: "Ctrl + N", desc: "New chat" },
        { key: "Ctrl + /", desc: "Show shortcuts" },
      ]
    },
    {
      title: "Chat actions",
      shortcuts: [
        { key: "Shift + Enter", desc: "New line" },
        { key: "Enter", desc: "Send message" },
        { key: "Ctrl + Shift + C", desc: "Copy last response" },
      ]
    }
  ];

  return (
    <div 
      className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4 transition-all"
      onClick={onClose}
    >
      <div 
        className="bg-white rounded-2xl shadow-2xl w-full max-w-md mx-4 overflow-hidden animate-in fade-in zoom-in-95 duration-200"
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-6 py-4 border-b border-border">
          <h2 className="text-lg font-semibold text-text-primary flex items-center gap-2">
            <Keyboard size={20} className="text-accent" />
            Keyboard Shortcuts
          </h2>
          <button onClick={onClose} className="p-1 hover:bg-surface rounded-md transition-colors outline-none shrink-0" title="Close Shortcuts">
             <X size={18} className="text-text-secondary" />
          </button>
        </div>

        <div className="p-6 flex flex-col gap-6">
          {categories.map((cat, i) => (
            <div key={i}>
              <h3 className="text-xs uppercase tracking-wider text-text-muted font-bold mb-3">{cat.title}</h3>
              <div className="flex flex-col gap-3">
                {cat.shortcuts.map((s, j) => (
                  <div key={j} className="flex items-center gap-4 justify-between">
                    <span className="text-sm text-text-secondary">{s.desc}</span>
                    <div className="flex gap-1.5">
                      {s.key.split(' + ').map((k, v) => (
                        <kbd key={v} className="bg-surface border border-[#DCD9D1] text-text-primary text-[11px] font-medium font-sans px-2 py-0.5 rounded shadow-[0_1px_0_rgba(0,0,0,0.1)]">
                          {k}
                        </kbd>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
