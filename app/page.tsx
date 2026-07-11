'use client';

import React, { useState, useCallback, useEffect } from 'react';
import { useSession } from 'next-auth/react';
import { Message, FileChip, ToastItem, Model } from '@/lib/types';
import { MODELS } from '@/lib/models';

import Rail from '@/components/Rail';
import TopBar from '@/components/TopBar';
import ChatArea from '@/components/ChatArea';
import InputBar from '@/components/InputBar';
import ToastContainer from '@/components/Toast';

import SearchModal from '@/components/SearchModal';
import MyStuffModal from '@/components/MyStuffModal';
import SettingsModal from '@/components/SettingsModal';
import ShortcutsModal from '@/components/ShortcutsModal';

import { SquarePen, Search, MessageSquare, Bookmark, UserCircle, UploadCloud } from 'lucide-react';

export default function Page() {
  const { data: session } = useSession();
  const [activeModel, setActiveModel] = useState<Model>(MODELS[2]); // Claude default
  const [messages, setMessages] = useState<Message[]>([]);
  const [compareMessages, setCompareMessages] = useState<Message[]>([]);  // Phase 2: real compare
  const [history, setHistory] = useState<any[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [isSplitTyping, setIsSplitTyping] = useState(false);  // Phase 2
  const [fileChips, setFileChips] = useState<FileChip[]>([]);
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [toasts, setToasts] = useState<ToastItem[]>([]);
  const [lastUserPrompt, setLastUserPrompt] = useState('');  // Phase 2: for Pick Winner

  // Modals state
  const [searchOpen, setSearchOpen] = useState(false);
  const [myStuffOpen, setMyStuffOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [settings, setSettings] = useState({
    defaultModel: MODELS[2].id,
    responseStyle: 'Balanced',
    tone: 'professional',
    customInstructions: '',
    autoRouting: false,
    compareMode: false,
    saveHistory: true,
    autoSave: true,
    theme: 'Light',
    fontSize: 'medium',
    chatDensity: 'Comfortable',
    dataTraining: true,
    localOnly: false,
    voiceInput: false,
    autoSendVoice: false,
    temperature: 0.7,
    maxTokens: 2000,
    streaming: true,
    debugMode: false,
    apiKey: ''
  });

  const [splitModel, setSplitModel] = useState<Model>(MODELS[1]); // Gemini default for right side

  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  /** Returns Authorization header for all backend requests. */
  const authHeaders = useCallback((): Record<string, string> => {
    if (!session?.backendToken) return {};
    return { Authorization: `Bearer ${session.backendToken}` };
  }, [session]);

  // Fetch History
  const fetchHistory = useCallback(async () => {
    if (!session?.backendToken) return;
    try {
      const res = await fetch(`${API_BASE}/api/history`, {
        headers: authHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (err) {
      console.error("Failed to fetch history:", err);
    }
  }, [API_BASE, session, authHeaders]);

  // Load Settings from LocalStorage
  useEffect(() => {
    const saved = localStorage.getItem('omni-ai-settings');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        setSettings(prev => ({ ...prev, ...parsed }));
        
        // Respect Default Model for new chats
        if (!activeChatId && parsed.defaultModel) {
          const modelObj = MODELS.find(m => m.id === parsed.defaultModel);
          if (modelObj) setActiveModel(modelObj);
        }
      } catch (e) {
        console.error("Failed to parse settings", e);
      }
    }
  }, [activeChatId]);


  // Persist Settings
  const saveSettings = (newSettings: any) => {
    setSettings(newSettings);
    localStorage.setItem('omni-ai-settings', JSON.stringify(newSettings));
    addToast('Settings auto-saved');
  };

  // Apply Appearance Settings
  useEffect(() => {
    // Theme (basic implementation)
    if (settings.theme === 'Dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }

    // Font Size
    const sizes = { small: '13px', medium: '15px', large: '18px' };
    document.documentElement.style.setProperty('--base-font-size', sizes[settings.fontSize as keyof typeof sizes]);
    
    // Chat Density
    if (settings.chatDensity === 'Compact') {
       document.documentElement.style.setProperty('--chat-gap', '0.5rem');
    } else {
       document.documentElement.style.setProperty('--chat-gap', '1.5rem');
    }
  }, [settings.theme, settings.fontSize, settings.chatDensity]);

  useEffect(() => {
    if (session?.backendToken) fetchHistory();
  }, [session, fetchHistory]);


  // Load Session
  const loadSession = async (id: string) => {
    try {
      const res = await fetch(`${API_BASE}/api/history/${id}`, {
        headers: authHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setActiveChatId(data.id);
        setCompareMessages([]);  // Phase 2: clear compare on session load
        const modelObj = MODELS.find(m => m.id === data.model) || MODELS[2];
        setActiveModel(modelObj);
        setMessages(data.messages.map((m: any, i: number) => ({
          id: `${id}-${i}`,
          role: m.role === 'assistant' ? 'ai' : 'user',
          content: m.content,
          model: m.role === 'assistant' ? modelObj.name : undefined,
          modelColor: m.role === 'assistant' ? modelObj.color : undefined,
          timestamp: new Date()
        })));
      }
    } catch (err) {
      addToast("Failed to load chat");
    }
  };

  useEffect(() => {
    if (activeChatId && messages.length === 0) {
      loadSession(activeChatId);
    }
  }, [activeChatId]);

  // Toast hook simulation
  const addToast = useCallback((message: string) => {
    const id = Date.now().toString();
    setToasts(prev => {
      const next = [...prev, { id, message }];
      if (next.length > 3) return next.slice(-3);
      return next;
    });
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3000);
  }, []);

  const handleToggleStar = (id: string) => {
    setMessages(prev => prev.map(m => m.id === id ? { ...m, starred: !m.starred } : m));
  };

  const handleSend = async (text: string) => {
    // Determine info from filechips if they exist
    const fileContexts = fileChips
      .filter(c => c.content)
      .map(c => `--- START OF FILE: ${c.name} ---\n${c.content}\n--- END OF FILE: ${c.name} ---`)
      .join('\n\n');

    const fileInfo = fileChips.length > 0 ? `\n\n*(Attached files: ${fileChips.map(c => c.name).join(', ')})*` : '';
    
    const promptPrefix = fileContexts ? `The user has attached some files. Here is their content:\n\n${fileContexts}\n\nUser Question: ` : '';
    const finalContent = promptPrefix + text + fileInfo;

    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: text + fileInfo,
      timestamp: new Date()
    };

    // Inject Custom Instructions as a system message
    const systemMsg = settings.customInstructions 
      ? [{ role: "system", content: settings.customInstructions }] 
      : [];

    const imageChips = fileChips.filter(c => c.type === 'image' && c.data_uri);
    
    let userContent: any = finalContent;
    if (imageChips.length > 0) {
      userContent = [
        { type: 'text', text: finalContent },
        ...imageChips.map(c => ({
          type: 'image_url',
          image_url: { url: c.data_uri }
        }))
      ];
    }

    const apiMessages = [
      ...systemMsg,
      ...messages.map(m => ({
        role: m.role === "ai" ? "assistant" : "user",
        content: m.content
      })),
      { role: "user", content: userContent }
    ];

    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setCompareMessages([]);  // Phase 2: reset split on new send
    setFileChips([]); // Clear chips
    setIsTyping(true);
    setLastUserPrompt(text);  // Phase 2

    // Initial ID if new chat
    let currentId = activeChatId;
    if (!currentId) {
      currentId = Date.now().toString();
      setActiveChatId(currentId);
    }

    // Phase 2: triggerAIRequest accepts the setter so split messages go into compareMessages
    const triggerAIRequest = async (
      model: Model,
      chatHistory: any[],
      chatId: string,
      isPrimary: boolean = true,
      setMsgs: React.Dispatch<React.SetStateAction<Message[]>> = setMessages,
      setTyping: React.Dispatch<React.SetStateAction<boolean>> = setIsTyping,
    ) => {
      const aiMsgId = `ai-${isPrimary ? 'p' : 's'}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      const aiMsg: Message = {
        id: aiMsgId,
        role: 'ai',
        content: '',
        model: model.name,
        modelColor: model.color,
        timestamp: new Date()
      };

      setMsgs(prev => [...prev, aiMsg]);

      try {
        const response = await fetch(`${API_BASE}/api/chat`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authHeaders(),
          },
          body: JSON.stringify({
            model: settings.autoRouting ? "auto" : model.id,
            auto_routing: settings.autoRouting,
            messages: chatHistory,
            stream: settings.streaming,
            temperature: settings.temperature,
            max_tokens: settings.maxTokens
          })
        });

        if (!response.ok) throw new Error('Network error');

        const reader = response.body?.getReader();
        const decoder = new TextDecoder();
        let fullContent = '';
        let buffer = '';

        if (reader) {
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop() || '';

            for (const line of lines) {
              const trimmed = line.trim();
              if (trimmed.startsWith('data: ')) {
                try {
                  const data = JSON.parse(trimmed.slice(6));
                  // Phase 1: route_info event carries routing metadata
                  if (data.event === 'route_info') {
                    const routedName = data.model;
                    setMsgs(prev => prev.map(m =>
                      m.id === aiMsgId
                        ? { ...m, routedModel: routedName, routeReason: data.reason }
                        : m
                    ));
                  } else if (data.content) {
                    setTyping(false);
                    fullContent += data.content;
                    setMsgs(prev => prev.map(m =>
                      m.id === aiMsgId ? { ...m, content: fullContent } : m
                    ));
                  }
                } catch (e) {
                  // Partial JSON, ignore
                }
              }
            }
          }
        }

        // Save to history only for primary model completion
        if (isPrimary) {
          const finalMessages = [...newMessages, { ...aiMsg, content: fullContent }];
          await fetch(`${API_BASE}/api/history`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              ...authHeaders(),
            },
            body: JSON.stringify({
              id: chatId,
              title: text.slice(0, 40) + (text.length > 40 ? '...' : ''),
              model: model.id,
              messages: finalMessages.map(m => ({
                role: m.role === "ai" ? "assistant" : "user",
                content: m.content
              }))
            })
          });
          fetchHistory();
        }

      } catch (error) {
        setMsgs(prev => prev.map(m =>
          m.id === aiMsgId
            ? { ...m, content: 'Error connecting to backend. Please check your connection and try again.' }
            : m
        ));
      }
    };

    // Trigger Primary Request
    triggerAIRequest(activeModel, apiMessages, currentId, true, setMessages, setIsTyping);

    // Phase 2: Trigger Split Request independently into compareMessages
    if (settings.compareMode) {
      triggerAIRequest(splitModel, apiMessages, currentId, false, setCompareMessages, setIsSplitTyping);
    }
  };


  const handleCopy = () => {
    addToast('Copied to clipboard');
  };

  const handleAttachFile = (chip: FileChip) => {
    setFileChips(prev => [...prev, chip]);
    addToast(`${chip.name} attached`);
  };


  const handleModelSwitch = (name: string) => {
    addToast(`Switched to ${name}`);
  };

  const handleSuggestion = (text: string) => {
    handleSend(text);
  };

  const handleExport = () => {
    addToast('Chat exported to PDF');
  };

  const handleNewChat = () => {
    setActiveChatId(null);
    setMessages([]);
    addToast('New session started');
  };

  // Keyboard Shortcuts Listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey && e.key === 'k') {
        e.preventDefault();
        setSearchOpen(true);
      }
      if (e.ctrlKey && e.key === '/') {
        e.preventDefault();
        setShortcutsOpen(true);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div className="flex h-screen bg-main overflow-hidden text-text-primary font-sans w-full p-0 m-0 relative">
      <Rail
        activeChatId={activeChatId}
        setActiveChatId={(id) => {
          if (id === 'new') handleNewChat();
          else loadSession(id);
        }}
        historyItems={history}
        onSearchClick={() => setSearchOpen(true)}
        onMyStuffClick={() => setMyStuffOpen(true)}
        onSettingsClick={() => setSettingsOpen(true)}
        onHelpClick={() => setShortcutsOpen(true)}
      />

      <main className="flex-1 flex flex-col h-full relative"
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={(e) => {
          if (e.currentTarget === e.target || !e.currentTarget.contains(e.relatedTarget as Node)) {
            setIsDragging(false);
          }
        }}
        onDrop={async (e) => {
          e.preventDefault();
          setIsDragging(false);
          if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            const file = e.dataTransfer.files[0];
            const formData = new FormData();
            formData.append('file', file);
            
            try {
              addToast(`Uploading ${file.name}...`);
              const res = await fetch(`${API_BASE}/api/upload`, {
                method: 'POST',
                headers: authHeaders(),
                body: formData
              });
              if (!res.ok) throw new Error('Upload failed');
              const data = await res.json();
              
              setFileChips(prev => [...prev, {
                id: Date.now().toString(),
                name: data.filename,
                size: data.size,
                content: data.text
              }]);
              addToast('File uploaded and parsed');
            } catch (err) {
              console.error(err);
              addToast('Failed to upload file');
            }
          }
        }}

      >
        <TopBar
          activeModel={activeModel}
          setActiveModel={setActiveModel}
          onModelSwitch={handleModelSwitch}
          isSplitView={settings.compareMode}
          onToggleSplit={() => saveSettings({ ...settings, compareMode: !settings.compareMode })}
          onExport={handleExport}
        />


        {isDragging && (
          <div className="absolute inset-x-0 inset-y-[60px] z-[40] bg-main/90 backdrop-blur-sm flex flex-col items-center justify-center m-4 border-2 border-dashed border-accent rounded-2xl transition-all">
            <div className="p-5 bg-white rounded-full shadow-sm mb-4 text-accent">
              <UploadCloud size={32} />
            </div>
            <h2 className="text-xl font-bold text-accent tracking-tight">Drop file here</h2>
            <p className="text-sm text-text-secondary mt-1">Upload documents to analyze</p>
          </div>
        )}

        <div className={`flex-1 flex overflow-hidden ${settings.compareMode ? 'flex-row' : 'flex-col'}`}>
          <div className={`flex flex-col h-full ${settings.compareMode ? 'flex-1 border-r border-border' : 'flex-1'}`}>

            <ChatArea
              messages={messages.map(m => ({ ...m, onToggleStar: () => handleToggleStar(m.id) }))}
              isTyping={isTyping}
              activeModel={activeModel}
              onCopy={handleCopy}
              onSuggestionClick={handleSuggestion}
            />
          </div>

          {settings.compareMode && (
            <>
              {/* Phase 2: Pick Winner divider bar */}
              {compareMessages.some(m => m.role === 'ai') && messages.some(m => m.role === 'ai') && (
                <div className="flex items-center justify-center gap-3 px-4 py-2 border-y border-border bg-surface/50 shrink-0">
                  <span className="text-[11px] font-medium text-text-secondary">Pick the better response:</span>
                  <button
                    id="pick-winner-left"
                    className="px-3 py-1 text-xs font-semibold rounded-full border border-[color:var(--color-accent)] text-[color:var(--color-accent)] hover:bg-[color:var(--color-accent)] hover:text-white transition-all"
                    onClick={async () => {
                      addToast(`👍 ${activeModel.name} preferred`);
                      await fetch(`${API_BASE}/api/preferences`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', ...authHeaders() },
                        body: JSON.stringify({ prompt: lastUserPrompt.slice(0, 200), winner_model: activeModel.id, loser_model: splitModel.id }),
                      });
                    }}
                  >
                    👍 {activeModel.name} wins
                  </button>
                  <button
                    id="pick-winner-right"
                    className="px-3 py-1 text-xs font-semibold rounded-full border border-[color:var(--color-accent)] text-[color:var(--color-accent)] hover:bg-[color:var(--color-accent)] hover:text-white transition-all"
                    onClick={async () => {
                      addToast(`👍 ${splitModel.name} preferred`);
                      await fetch(`${API_BASE}/api/preferences`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', ...authHeaders() },
                        body: JSON.stringify({ prompt: lastUserPrompt.slice(0, 200), winner_model: splitModel.id, loser_model: activeModel.id }),
                      });
                    }}
                  >
                    👍 {splitModel.name} wins
                  </button>
                </div>
              )}

              <div className="flex-1 flex flex-col h-full bg-surface/30 min-h-0">
                <div className="px-4 py-3 border-b border-border flex items-center justify-between bg-white/50 backdrop-blur-sm z-10">
                  <span className="text-sm font-semibold tracking-wide text-text-secondary">COMPARISON</span>
                  <div className="flex items-center gap-1.5 bg-white px-2 py-0.5 rounded-full border border-border">
                    <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: splitModel.color }}></div>
                    <span className="text-[11px] font-medium text-text-secondary">{splitModel.name}</span>
                  </div>
                </div>
                {/* Phase 2: render REAL compareMessages, not a hacked copy of messages */}
                <ChatArea
                  messages={[
                    // Show user messages from primary pane (shared context)
                    ...messages.filter(m => m.role === 'user').map(m => ({ ...m, onToggleStar: () => handleToggleStar(m.id) })),
                    // Show AI messages from the split model's independent stream
                    ...compareMessages.filter(m => m.role === 'ai').map(m => ({ ...m, onToggleStar: () => {} })),
                  ].sort((a, b) => a.timestamp.getTime() - b.timestamp.getTime())}
                  isTyping={isSplitTyping}
                  activeModel={splitModel}
                  onCopy={handleCopy}
                  onSuggestionClick={handleSuggestion}
                />
              </div>
            </>
          )}
        </div>

        <InputBar
          activeModel={activeModel}
          onSend={handleSend}
          onAttachFile={handleAttachFile}
          fileChips={fileChips}
          onRemoveFile={(id) => setFileChips(prev => prev.filter(c => c.id !== id))}
        />

        {/* Mobile bottom tab bar */}
        <div className="lg:hidden flex items-center justify-around border-t border-border bg-main py-2.5 pb-safe shrink-0 shadow-[0_-1px_10px_rgba(0,0,0,0.02)] z-10 relative">
          <div className="flex flex-col items-center gap-1.5 text-accent" onClick={handleNewChat}><SquarePen size={22} className="stroke-[1.5]" /><span className="text-[10px] font-medium">New Chat</span></div>
          <div className="flex flex-col items-center gap-1.5 text-text-secondary" onClick={() => setSearchOpen(true)}><Search size={22} className="stroke-[1.5]" /><span className="text-[10px] font-medium">Search</span></div>
          <div className="flex flex-col items-center gap-1.5 text-text-secondary"><MessageSquare size={22} className="stroke-[1.5]" /><span className="text-[10px] font-medium">Chats</span></div>
          <div className="flex flex-col items-center gap-1.5 text-text-secondary" onClick={() => setMyStuffOpen(true)}><Bookmark size={22} className="stroke-[1.5]" /><span className="text-[10px] font-medium">My Stuff</span></div>
          <div className="flex flex-col items-center gap-1.5 text-text-secondary"><UserCircle size={22} className="stroke-[1.5]" /><span className="text-[10px] font-medium">Profile</span></div>
        </div>
      </main>

      <ToastContainer toasts={toasts} />

      {/* Modals */}
      {searchOpen && <SearchModal onClose={() => setSearchOpen(false)} />}
      {myStuffOpen && <MyStuffModal onClose={() => setMyStuffOpen(false)} messages={messages} />}
      {settingsOpen && (
        <SettingsModal 
          onClose={() => setSettingsOpen(false)} 
          initialSettings={settings} 
          onSave={saveSettings} 
        />
      )}

      {shortcutsOpen && <ShortcutsModal onClose={() => setShortcutsOpen(false)} />}
    </div>
  );
}
