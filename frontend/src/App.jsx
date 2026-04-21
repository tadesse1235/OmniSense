import { useEffect, useState } from 'react';
import { io } from 'socket.io-client';
import Dashboard from './components/Dashboard';
import './index.css';

const URL = 'http://localhost:5000';
const socket = io(URL, { autoConnect: false });

function App() {
  const [isConnected, setIsConnected] = useState(false);
  const [windowInfo, setWindowInfo] = useState({ title: 'Waiting for connection...', app_name: 'None' });
  const [serverStatus, setServerStatus] = useState('Connecting...');
  
  // Phase 2 states
  const [contentAlert, setContentAlert] = useState(null);
  const [smartReplies, setSmartReplies] = useState(null);
  const [focusMode, setFocusMode] = useState(false);
  const [healthVitals, setHealthVitals] = useState({ cpu: 0, ram: 0 });

  // Phase 4 states
  const [clipboardHistory, setClipboardHistory] = useState([]);
  const [pomodoroTime, setPomodoroTime] = useState(0);
  const [securityAlert, setSecurityAlert] = useState(null);


  useEffect(() => {
    socket.connect();

    socket.on('connect', () => {
      setIsConnected(true);
      setServerStatus('Connected');
    });

    socket.on('disconnect', () => {
      setIsConnected(false);
      setServerStatus('Disconnected');
    });

    socket.on('window_changed', (data) => {
      setWindowInfo(data);
    });

    socket.on('content_alert', (data) => {
      console.log("Deep Content Alert:", data);
      if (data.is_negative) {
        setContentAlert(data.text);
        setTimeout(() => setContentAlert(null), 10000); 
      }
      if (data.smart_replies) {
        setSmartReplies(data.smart_replies);
      }
      if (data.security_threat) {
        setSecurityAlert(data.security_threat);
        setTimeout(() => setSecurityAlert(null), 15000); // Alerts stay longer
      }
    });

    socket.on('health_vitals', (data) => {
        setHealthVitals(data);
    });

    socket.on('focus_status', (data) => {
        setFocusMode(data.enabled);
    });

    socket.on('focus_violation', (data) => {
        setContentAlert(`FOCUS VIOLATION CAUGHT: Closed ${data.app}! Get back to work!`);
        setTimeout(() => setContentAlert(null), 10000); 
    });

    socket.on('clipboard_update', (data) => {
        setClipboardHistory(data);
    });

    socket.on('pomodoro_tick', (data) => {
        setPomodoroTime(data.remaining);
    });


    return () => socket.disconnect();
  }, []);

  const executeMacro = (action) => {
    socket.emit('execute_macro', { action });
    setSmartReplies(null); // Clear smart replies after sending one
  };

  const toggleFocus = () => {
    socket.emit('toggle_focus_mode', { enabled: !focusMode });
    setFocusMode(!focusMode);
  };

  const addRule = (rule) => {
    socket.emit('add_rule', rule);
  };


  return (
    <div className="app-container" style={{ padding: '20px', maxWidth: '600px', margin: '0 auto', fontFamily: 'Inter, sans-serif' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px', marginTop: '10px' }}>
        <h1 style={{ fontSize: '28px', fontWeight: 'bold', background: 'linear-gradient(90deg, #3b82f6, #10b981)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          OmniSense
        </h1>
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: '10px', 
          background: 'rgba(255,255,255,0.05)', 
          padding: '8px 16px', 
          borderRadius: '20px',
          border: `1px solid ${isConnected ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)'}`,
          transition: 'all 0.3s ease'
        }}>
          <div style={{
            width: '12px', height: '12px', borderRadius: '50%',
            backgroundColor: isConnected ? 'var(--success)' : 'var(--danger)',
            boxShadow: isConnected ? '0 0 12px var(--success)' : '0 0 12px var(--danger)',
            animation: isConnected ? 'none' : 'pulseGlow 1.5s infinite'
          }} />
          <span style={{ 
            fontSize: '14px', 
            color: isConnected ? 'var(--text-main)' : 'var(--danger)', 
            fontWeight: '600',
            letterSpacing: '0.5px'
          }}>
            {isConnected ? 'ONLINE' : 'OFFLINE'}
          </span>
        </div>
      </header>

      {securityAlert && (
        <div style={{
          background: 'rgba(239, 68, 68, 1)',
          color: 'white',
          padding: '20px',
          borderRadius: '12px',
          marginBottom: '20px',
          boxShadow: '0 0 30px rgba(239, 68, 68, 0.6)',
          animation: 'pulseGlow 1s infinite',
          border: '4px solid #fff'
        }}>
          <h2 style={{ fontSize: '18px', display: 'flex', alignItems: 'center', gap: '8px' }}>🚀 SECURITY THREAT DETECTED</h2>
          <p style={{marginTop: '10px', fontSize: '14px', fontWeight: 'bold'}}>{securityAlert}</p>
          <span style={{fontSize: '11px', opacity: 0.8, marginTop: '8px', display: 'block'}}>⚠️ WARNING: Do not click suspicious links or enter passwords on untrusted pages.</span>
        </div>
      )}

      {contentAlert && (
        <div style={{
          background: 'rgba(239, 68, 68, 0.95)',
          color: 'white',
          padding: '16px',
          borderRadius: '12px',
          marginBottom: '20px',
          boxShadow: '0 4px 15px rgba(239, 68, 68, 0.4)',
          animation: 'slideDown 0.3s ease-out'
        }}>
          <strong>⚠️ Alert Triggered:</strong>
          <p style={{marginTop: '8px', fontSize: '13px', lineHeight: '1.4'}}>{contentAlert}</p>
        </div>
      )}

      <Dashboard 
        isConnected={isConnected}
        windowInfo={windowInfo} 
        onAction={executeMacro} 
        focusMode={focusMode}
        onToggleFocus={toggleFocus}
        healthVitals={healthVitals}
        smartReplies={smartReplies}
        clipboardHistory={clipboardHistory}
        pomodoroTime={pomodoroTime}
        onAddRule={addRule}
      />

    </div>
  );
}

export default App;
