import React, { useEffect } from 'react';
import { useAppStore } from './stores/appStore';
import { Header } from './components/Header';
import { AutomaticMode } from './components/Modes/AutomaticMode';
import { GuidedMode } from './components/Modes/GuidedMode';
import { ProMode } from './components/Modes/ProMode';
import { SystemModal } from './components/SystemModal';
import { ExportModal } from './components/ExportModal';

export function App() {
  const { currentMode, fetchProjects, fetchSystemStatus } = useAppStore();

  useEffect(() => {
    fetchProjects();
    fetchSystemStatus();
  }, []);

  return (
    <div className="app-container">
      {/* Universal Header */}
      <Header />

      {/* Mode Workspace */}
      <main className="main-workspace">
        {currentMode === 'auto' && <AutomaticMode />}
        {currentMode === 'guided' && <GuidedMode />}
        {currentMode === 'pro' && <ProMode />}
      </main>

      {/* Global Modals */}
      <SystemModal />
      <ExportModal />
    </div>
  );
}

export default App;
