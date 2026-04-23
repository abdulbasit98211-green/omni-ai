'use client';
import { useState, useRef, useEffect } from 'react';
import { Paperclip, Image as ImageIcon, Mic, ArrowUp, X } from 'lucide-react';
import { Model, FileChip } from '@/lib/types';

export default function InputBar({
  activeModel,
  onSend,
  onAttachFile,
  fileChips,
  onRemoveFile
}: {
  activeModel: Model;
  onSend: (text: string) => void;
  onAttachFile: (fileChip: FileChip) => void;
  fileChips: FileChip[];
  onRemoveFile: (id: string) => void;
}) {
  const [text, setText] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';


  const handleInput = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 140)}px`;
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (text.trim() || fileChips.length > 0) {
        onSend(text.trim());
        setText('');
        if(textareaRef.current) textareaRef.current.style.height = 'auto';
      }
    }
  };

  const submit = () => {
    if (text.trim() || fileChips.length > 0) {
      onSend(text.trim());
      setText('');
      if(textareaRef.current) textareaRef.current.style.height = 'auto';
    }
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) throw new Error('Upload failed');

      const data = await response.json();
      onAttachFile({
        id: Date.now().toString(),
        name: data.filename,
        size: data.size,
        content: data.text
      });
    } catch (err) {
      console.error("Upload error:", err);
      alert("Failed to upload/parse file. Please try again.");
    } finally {
      setIsUploading(false);
      e.target.value = ''; // Reset input
    }
  };

  return (
    <div className="p-4 pt-1 lg:px-8 w-full max-w-3xl mx-auto shrink-0 flex flex-col z-10 bg-main">
      <input 
        type="file" 
        ref={fileInputRef} 
        onChange={handleFileChange} 
        className="hidden" 
        accept=".pdf,.docx,.txt"
      />
      {fileChips.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {fileChips.map(c => (
            <div key={c.id} className="flex items-center gap-2 bg-white border border-border px-3 py-1.5 rounded-full text-xs shadow-sm">
              <span className="truncate max-w-[120px] font-medium text-text-primary">{c.name}</span>
              <span className="text-text-muted">{c.size}</span>
              <button onClick={() => onRemoveFile(c.id)} className="text-text-muted hover:text-text-primary ml-1 outline-none">
                <X size={14} />
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="relative flex flex-col bg-white border border-border rounded-3xl focus-within:border-accent focus-within:shadow-[0_0_0_1px_rgba(83,74,183,0.2)] shadow-sm transition-all overflow-hidden">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => { setText(e.target.value); handleInput(); }}
          onKeyDown={handleKeyDown}
          placeholder={isUploading ? "Uploading file..." : "Ask anything..."}
          disabled={isUploading}
          className="w-full bg-transparent resize-none outline-none px-4 pt-3.5 pb-2 text-[15px] chat-scroll min-h-[48px] max-h-[140px] text-text-primary placeholder:text-text-muted"
          rows={1}
        />
        
        <div className="flex items-center justify-between px-2 pb-2">
          <div className="flex items-center gap-0.5">
            <button 
              onClick={() => fileInputRef.current?.click()} 
              disabled={isUploading}
              className="w-9 h-9 rounded-full flex items-center justify-center text-text-muted hover:bg-surface hover:text-text-primary transition-colors outline-none" title="Attach File"
            >
              <Paperclip size={18} />
            </button>
            <button 
              onClick={() => fileInputRef.current?.click()} 
              disabled={isUploading}
              className="w-9 h-9 rounded-full flex items-center justify-center text-text-muted hover:bg-surface hover:text-text-primary transition-colors outline-none" title="Attach Image"
            >
              <ImageIcon size={18} />
            </button>

            <button className="w-9 h-9 rounded-full flex items-center justify-center text-text-muted hover:bg-surface hover:text-text-primary transition-colors outline-none" title="Voice Input">
              <Mic size={18} />
            </button>
          </div>

          <button 
            disabled={!text.trim() && fileChips.length === 0}
            onClick={submit}
            className={`w-9 h-9 rounded-full flex items-center justify-center bg-accent text-white transition-all outline-none mr-1 shadow-sm ${(!text.trim() && fileChips.length === 0) ? 'opacity-40 cursor-not-allowed hidden' : 'opacity-100 hover:opacity-90 hover:scale-105'}`}
          >
            <ArrowUp size={18} />
          </button>
        </div>
      </div>

      <div className="text-center mt-3 text-[11px] text-text-muted flex items-center justify-center mb-1">
        <span>OmniAI can make mistakes · <span className="font-medium">{activeModel.name}</span> active</span>
      </div>
    </div>
  );
}
