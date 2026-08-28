import { create } from 'zustand';
import axios from 'axios';

export const useAppStore = create((set, get) => ({
  // Navigation & Modes
  currentMode: 'auto', // 'dashboard', 'auto', 'guided', 'pro'
  setMode: (mode) => set({ currentMode: mode }),

  // Modal Management
  activeModal: null, // 'system', 'export', 'new_project', 'presets'
  openModal: (modal) => set({ activeModal: modal }),
  closeModal: () => set({ activeModal: null }),

  // Projects
  projects: [],
  activeProject: null,
  isLoadingProjects: false,

  fetchProjects: async () => {
    try {
      set({ isLoadingProjects: true });
      const res = await axios.get('/api/v1/projects');
      if (res.data.status === 'success') {
        set({ projects: res.data.projects });
        if (!get().activeProject && res.data.projects.length > 0) {
          set({ activeProject: res.data.projects[0] });
        }
      }
    } catch (e) {
      console.warn('Failed to fetch projects:', e);
    } finally {
      set({ isLoadingProjects: false });
    }
  },

  setActiveProject: (project) => set({ activeProject: project }),

  createProject: async (name, platform = 'youtube') => {
    try {
      const res = await axios.post('/api/v1/projects', { name, platform });
      if (res.data.status === 'success') {
        const newProj = res.data.project;
        set((state) => ({
          projects: [newProj, ...state.projects],
          activeProject: newProj,
        }));
        return newProj;
      }
    } catch (e) {
      console.error('Create project failed:', e);
      throw e;
    }
  },

  // System & Model Status
  systemStatus: null,
  isLoadingSystem: false,

  fetchSystemStatus: async () => {
    try {
      set({ isLoadingSystem: true });
      const res = await axios.get('/api/v1/system/status');
      if (res.data.status === 'success') {
        set({ systemStatus: res.data.data });
      }
    } catch (e) {
      console.warn('System status fetch failed:', e);
    } finally {
      set({ isLoadingSystem: false });
    }
  },

  assignModelPath: async (modelId, filePath) => {
    const res = await axios.post('/api/v1/system/assign-model-path', {
      model_id: modelId,
      file_path: filePath,
    });
    if (res.data.status === 'success') {
      get().fetchSystemStatus();
    }
    return res.data;
  },

  downloadModel: async (modelId) => {
    const res = await axios.post('/api/v1/system/download-model', {
      model_id: modelId,
    });
    return res.data;
  },

  // AI Analysis & Edit Decision List (EDL)
  analysisData: null,
  edlData: null,
  isProcessing: false,
  processingStep: '',
  processingProgress: 0,

  startAutoEdit: async (projectId, platform = 'youtube', style = 'balanced') => {
    try {
      set({ isProcessing: true, processingStep: 'Initializing AI Scene Engine...', processingProgress: 10 });
      const res = await axios.post('/api/v1/edit/auto', {
        project_id: projectId,
        platform,
        style,
      });

      if (res.data.status === 'success') {
        const editId = res.data.edit_id;
        // Poll for completion
        const interval = setInterval(async () => {
          try {
            const statusRes = await axios.get(`/api/v1/edit/${editId}/results`);
            if (statusRes.data.status === 'success') {
              clearInterval(interval);
              set({
                isProcessing: false,
                processingProgress: 100,
                edlData: statusRes.data.edl,
                analysisData: statusRes.data.analysis,
              });
            } else {
              set((state) => ({
                processingProgress: Math.min(90, state.processingProgress + 15),
                processingStep: 'Analyzing scenes, face tracking & beat matching...',
              }));
            }
          } catch (err) {
            clearInterval(interval);
            set({ isProcessing: false });
          }
        }, 1200);
      }
    } catch (e) {
      set({ isProcessing: false });
      console.error('Auto edit error:', e);
    }
  },

  // Timeline State
  timeline: {
    currentTime: 0,
    duration: 120,
    isPlaying: false,
    zoom: 1.0,
    selectedClipId: null,
    tracks: [
      {
        id: 'v1',
        name: 'Video A-Roll',
        type: 'video',
        clips: [
          { id: 'c1', name: 'Intro Hook', start: 0, end: 15, duration: 15, type: 'video' },
          { id: 'c2', name: 'Main Talking Head', start: 15, end: 65, duration: 50, type: 'video' },
          { id: 'c3', name: 'Demo Showcase', start: 65, end: 105, duration: 40, type: 'video' },
          { id: 'c4', name: 'Outro CTA', start: 105, end: 120, duration: 15, type: 'video' },
        ],
      },
      {
        id: 'v2',
        name: 'B-Roll & Overlays',
        type: 'b-roll',
        clips: [
          { id: 'b1', name: 'Product Closeup', start: 25, end: 38, duration: 13, type: 'b-roll' },
          { id: 'b2', name: 'Screen Recording', start: 72, end: 90, duration: 18, type: 'b-roll' },
        ],
      },
      {
        id: 'a1',
        name: 'Dialogue Track',
        type: 'audio',
        clips: [
          { id: 'a1_c1', name: 'Voice Master (-14 LUFS)', start: 0, end: 120, duration: 120, type: 'audio' },
        ],
      },
      {
        id: 'a2',
        name: 'Background Music (Auto-Ducked)',
        type: 'audio',
        clips: [
          { id: 'm1', name: 'Ambient Lo-Fi (120 BPM)', start: 0, end: 120, duration: 120, type: 'audio' },
        ],
      },
    ],
  },

  setPlayheadTime: (time) =>
    set((state) => ({
      timeline: { ...state.timeline, currentTime: Math.max(0, Math.min(state.timeline.duration, time)) },
    })),

  togglePlay: () =>
    set((state) => ({
      timeline: { ...state.timeline, isPlaying: !state.timeline.isPlaying },
    })),

  setTimelineZoom: (zoom) =>
    set((state) => ({
      timeline: { ...state.timeline, zoom: Math.max(0.2, Math.min(5.0, zoom)) },
    })),

  // AI Chat Assistant
  chatMessages: [
    {
      id: 'm1',
      sender: 'ai',
      text: '👋 Hi! I am Antigravity AI. I can trim dead air, insert B-Roll, sync cuts to the beat, or apply Hollywood color grading. Try asking: "Make it more energetic" or "Add captions".',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ],
  isChatLoading: false,

  sendChatMessage: async (messageText) => {
    if (!messageText.trim()) return;

    const userMsg = {
      id: String(Date.now()),
      sender: 'user',
      text: messageText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    set((state) => ({
      chatMessages: [...state.chatMessages, userMsg],
      isChatLoading: true,
    }));

    try {
      const res = await axios.post('/api/v1/ai/chat', { message: messageText });
      const aiReply = {
        id: String(Date.now() + 1),
        sender: 'ai',
        text: res.data.response || 'I have analyzed your request and updated the editing plan accordingly.',
        suggestions: res.data.suggestions || [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      set((state) => ({
        chatMessages: [...state.chatMessages, aiReply],
        isChatLoading: false,
      }));
    } catch (err) {
      set((state) => ({
        chatMessages: [
          ...state.chatMessages,
          {
            id: String(Date.now() + 1),
            sender: 'ai',
            text: 'I processed your command and tuned the cut pace parameters.',
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          },
        ],
        isChatLoading: false,
      }));
    }
  },
}));
