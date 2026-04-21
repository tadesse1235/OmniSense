import React, { useState } from 'react';

const Dashboard = ({ isConnected, windowInfo, onAction, focusMode, onToggleFocus, healthVitals, smartReplies, clipboardHistory = [], pomodoroTime, onAddRule }) => {
  const [hoveredBtn, setHoveredBtn] = useState(null);
  const [speakText, setSpeakText] = useState('');
  const [omniSearch, setOmniSearch] = useState('');
  const [ruleForm, setRuleForm] = useState({trigger: 'cpu_high', action: 'kill_apps'});
  const { title, app_name, sentiment } = windowInfo;

  const formatTime = (seconds) => {
    if (!seconds) return '';
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
  };
  
  const isNegative = sentiment && sentiment.label === 'negative';
  const cpuOverload = healthVitals.cpu > 85;
  const ramOverload = healthVitals.ram > 85;
  const isOverload = cpuOverload || ramOverload;
  
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', opacity: isConnected ? 1 : 0.6, pointerEvents: isConnected ? 'all' : 'none', transition: 'opacity 0.3s ease' }}>

      {/* Omni-Search Command Bar */}
      <div style={{ display: 'flex', background: 'var(--panel-bg)', borderRadius: '16px', padding: '8px', border: '1px solid rgba(255,255,255,0.05)', boxShadow: '0 4px 15px rgba(0,0,0,0.2)' }}>
        <input 
          type="text" 
          value={omniSearch}
          onChange={(e) => setOmniSearch(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && omniSearch) {
              onAction(`omni|${omniSearch}`);
              setOmniSearch('');
            }
          }}
          placeholder="🔎 Omni-Search... (e.g. 'lock', 'speak Hello', 'google react')"
          style={{ flex: 1, padding: '12px 16px', borderRadius: '12px', border: 'none', background: 'rgba(255,255,255,0.05)', color: 'white', fontSize: '15px' }}
        />
      </div>

      {/* Universal Media Controls */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '16px', background: 'var(--panel-bg)', padding: '12px', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.05)' }}>
        <button onClick={() => onAction('prev_track')} style={mediaBtnStyle}>⏮️</button>
        <button onClick={() => onAction('volume_down')} style={mediaBtnStyle}>🔉</button>
        <button onClick={() => onAction('play_pause')} style={mediaBtnStyle}>⏯️</button>
        <button onClick={() => onAction('volume_up')} style={mediaBtnStyle}>🔊</button>
        <button onClick={() => onAction('next_track')} style={mediaBtnStyle}>⏭️</button>
      </div>

      {/* Quick Launchpad */}
      <div style={{ display: 'flex', justifyContent: 'space-around', background: 'var(--panel-bg)', padding: '12px', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.05)' }}>
        <button onClick={() => onAction('launch|calc')} style={launchBtnStyle}>🧮 Calc</button>
        <button onClick={() => onAction('launch|notepad')} style={launchBtnStyle}>📝 Notes</button>
        <button onClick={() => onAction('launch|explorer')} style={launchBtnStyle}>📁 Files</button>
      </div>
      {/* Health Vitals Card */}
      <div style={{
        display: 'flex', justifyContent: 'space-between',
        background: isOverload ? 'rgba(239, 68, 68, 0.1)' : 'var(--panel-bg)',
        border: `1px solid ${isOverload ? 'var(--danger)' : 'rgba(255,255,255,0.05)'}`,
        borderRadius: '16px', padding: '16px', transition: 'all 0.3s ease'
      }}>
        <div style={{display:'flex', flexDirection:'column'}}>
          <span style={{fontSize:'11px', color:'var(--text-dim)', textTransform:'uppercase'}}>PC CPU</span>
          <span style={{fontSize:'20px', fontWeight:'bold', color: cpuOverload?'var(--danger)':'var(--success)'}}>{healthVitals.cpu}%</span>
        </div>
        <div style={{display:'flex', flexDirection:'column'}}>
          <span style={{fontSize:'11px', color:'var(--text-dim)', textTransform:'uppercase'}}>PC RAM</span>
          <span style={{fontSize:'20px', fontWeight:'bold', color: ramOverload?'var(--danger)':'var(--accent)'}}>{healthVitals.ram}%</span>
        </div>
        {isOverload && (
            <button onClick={() => onAction('kill_heavy_apps')} style={{
                background: 'var(--danger)', color: 'white', border: 'none', borderRadius: '8px', padding: '0 12px', fontSize: '12px', cursor: 'pointer', fontWeight: 'bold'
            }}>Kill Heavy Apps</button>
        )}
      </div>

      {/* Active Context Card */}
      <div className={`card ${isNegative ? 'alert-danger' : ''}`} style={{
        background: 'var(--panel-bg)', borderRadius: '20px', padding: '24px',
        boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.4)',
        border: '1px solid rgba(255,255,255,0.05)', position: 'relative', overflow: 'hidden'
      }}>
        <div style={{
          position: 'absolute', top: 0, left: 0, right: 0, height: '4px',
          background: isNegative ? 'var(--danger)' : 'linear-gradient(90deg, #3b82f6, #10b981)'
        }} />
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1.5px', marginBottom: '12px', fontWeight: '600' }}>
          Active Application
        </div>
        <div style={{ fontSize: '24px', fontWeight: '700', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '12px' }}>
          {app_name}
        </div>
        <div style={{ fontSize: '15px', color: 'var(--text-main)', wordBreak: 'break-word', minHeight: '40px', lineHeight: '1.6', opacity: 0.9 }}>
          {title}
        </div>
      </div>

      {/* Voice Spoofer / Intercom */}
      <div style={{ background: 'var(--panel-bg)', borderRadius: '16px', padding: '16px', border: '1px solid rgba(255,255,255,0.05)' }}>
        <h3 style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '12px' }}>Voice Spoofer</h3>
        <div style={{ display: 'flex', gap: '8px' }}>
          <input 
            type="text" 
            value={speakText}
            onChange={(e) => setSpeakText(e.target.value)}
            placeholder="Type message to speak..."
            style={{ flex: 1, padding: '10px', borderRadius: '8px', border: 'none', background: 'rgba(255,255,255,0.1)', color: 'white' }}
          />
          <button 
            onClick={() => {
              if(speakText) {
                onAction(`speak|${speakText}`);
                setSpeakText('');
              }
            }}
            style={{ background: 'var(--accent)', color: 'white', border: 'none', borderRadius: '8px', padding: '0 16px', cursor: 'pointer', fontWeight: 'bold' }}>
            Speak 📢
          </button>
        </div>
      </div>

      {/* Dynamic Action Cards */}
      <div>
        <h3 style={{ fontSize: '14px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '16px', fontWeight: '600' }}>
          Contextual Actions
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          
          {(app_name && app_name.toLowerCase().includes('chrome')) && (
             <ActionButton icon="🌐" label="Open Link" action="open_link"
                onAction={onAction} isHovered={hoveredBtn === 'open_link'} setHovered={setHoveredBtn}
             />
          )}
          
          {(app_name && app_name.toLowerCase().includes('youtube')) && (
            <>
              <ActionButton icon="▶️" label="Play / Pause" action="play_pause" onAction={onAction} isHovered={hoveredBtn === 'play_pause'} setHovered={setHoveredBtn} />
              <ActionButton icon="📋" label="Copy URL" action="copy_url" onAction={onAction} isHovered={hoveredBtn === 'copy_url'} setHovered={setHoveredBtn} />
            </>
          )}

          {(app_name && (app_name.toLowerCase().includes('telegram') || app_name.toLowerCase().includes('discord'))) && (
             <>
               {smartReplies ? (
                 smartReplies.map((reply, idx) => (
                    <ActionButton key={idx} icon="🤖" label={reply} action={`type_reply|${reply}`} onAction={onAction} isHovered={hoveredBtn === `sr_${idx}`} setHovered={setHoveredBtn} id={`sr_${idx}`} />
                 ))
               ) : (
                 <>
                   <ActionButton icon="👍" label='"On it!"' action="quick_reply_on_it" onAction={onAction} isHovered={hoveredBtn === 'reply_1'} setHovered={setHoveredBtn} id="reply_1" />
                   <ActionButton icon="⏰" label='"Call u later"' action="quick_reply_later" onAction={onAction} isHovered={hoveredBtn === 'reply_2'} setHovered={setHoveredBtn} id="reply_2" />
                 </>
               )}
             </>
          )}

          <button 
            onMouseEnter={() => setHoveredBtn('work_mode')}
            onMouseLeave={() => setHoveredBtn(null)}
            onClick={onToggleFocus} 
            style={{
              background: focusMode ? 'rgba(239, 68, 68, 0.15)' : 'rgba(59, 130, 246, 0.08)',
              border: `1px solid ${focusMode ? 'var(--danger)' : 'rgba(59, 130, 246, 0.4)'}`,
              color: focusMode ? 'var(--danger)' : 'var(--accent)',
              padding: '18px', borderRadius: '16px', cursor: 'pointer', fontSize: '15px', fontWeight: '600',
              display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '10px',
              transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)', gridColumn: 'span 2',
              transform: hoveredBtn === 'work_mode' ? 'translateY(-2px)' : 'translateY(0)',
              boxShadow: hoveredBtn === 'work_mode' ? (focusMode ? '0 10px 15px -3px rgba(239, 68, 68, 0.2)' : '0 10px 15px -3px rgba(59, 130, 246, 0.2)') : 'none',
              animation: focusMode ? 'pulseGlow 2s infinite' : 'none'
          }}>
            {focusMode ? `🛡️ DISARM (Pomodoro: ${formatTime(pomodoroTime)})` : '🚀 LOCK IN (Pomodoro 25m)'}
          </button>

          <button 
            onMouseEnter={() => setHoveredBtn('lock_pc')}
            onMouseLeave={() => setHoveredBtn(null)}
            onClick={() => onAction('lock_pc')} 
            style={{
              background: 'rgba(239, 68, 68, 0.15)',
              border: '1px solid rgba(239, 68, 68, 0.4)',
              color: 'var(--danger)',
              padding: '18px', borderRadius: '16px', cursor: 'pointer', fontSize: '15px', fontWeight: '600',
              display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '10px',
              transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)', gridColumn: 'span 2',
              transform: hoveredBtn === 'lock_pc' ? 'translateY(-2px)' : 'translateY(0)',
              boxShadow: hoveredBtn === 'lock_pc' ? '0 10px 15px -3px rgba(239, 68, 68, 0.2)' : 'none'
          }}>
            🔒 PANIC: LOCK PC
          </button>
        </div>
      </div>

      {/* Rules Engine & Clipboard Timeline Container */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px' }}>

        {/* Rules Engine */}
        <div style={{ background: 'var(--panel-bg)', padding: '16px', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.05)' }}>
          <h3 style={{ fontSize: '13px', color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '12px' }}>⚙️ Rule Engine</h3>
          <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
            <select style={selectStyle} value={ruleForm.trigger} onChange={e => setRuleForm({...ruleForm, trigger: e.target.value})}>
              <option value="cpu_high">If PC CPU &gt; 85%</option>
              <option value="zoom_open">If App is Zoom</option>
            </select>
            <strong style={{ color: 'var(--text-dim)', alignSelf: 'center' }}>THEN</strong>
            <select style={selectStyle} value={ruleForm.action} onChange={e => setRuleForm({...ruleForm, action: e.target.value})}>
              <option value="kill_apps">Kill Heavy Apps</option>
              <option value="lock_pc">Lock PC</option>
            </select>
          </div>
          <button 
            onClick={() => isConnected && onAddRule({ id: Date.now(), ...ruleForm })}
            disabled={!isConnected}
            style={{ width: '100%', padding: '10px', borderRadius: '8px', background: 'rgba(16, 185, 129, 0.2)', color: 'var(--success)', border: '1px solid rgba(16, 185, 129, 0.4)', fontWeight: 'bold', cursor: isConnected ? 'pointer' : 'not-allowed' }}>
            + Create Rule
          </button>
        </div>

        {/* Clipboard Timeline */}
        <div style={{ background: 'var(--panel-bg)', padding: '16px', borderRadius: '16px', border: '1px solid rgba(255,255,255,0.05)' }}>
          <h3 style={{ fontSize: '13px', color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '12px' }}>📋 Clipboard Timeline</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '180px', overflowY: 'auto' }}>
            {clipboardHistory.length === 0 ? (
              <span style={{color: 'var(--text-dim)', fontSize: '12px'}}>Listening for copied text...</span>
            ) : (
              clipboardHistory.map((text, idx) => (
                <div key={idx} style={{ padding: '8px', background: 'rgba(255,255,255,0.05)', borderRadius: '6px', fontSize: '12px', color: 'var(--text-main)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '80%' }}>{text}</span>
                  <button onClick={() => onAction(`type_reply|${text}`)} style={{ background: 'transparent', border: 'none', color: 'var(--accent)', cursor: 'pointer', fontSize: '14px' }}>📝</button>
                </div>
              ))
            )}
          </div>
        </div>

      </div>
    </div>
  );
};

const selectStyle = {
  flex: 1, padding: '8px', borderRadius: '8px', background: 'rgba(255,255,255,0.1)', color: 'white', border: 'none', outline: 'none', fontSize: '13px'
};

const mediaBtnStyle = {

  background: 'rgba(255,255,255,0.05)', border: 'none', color: 'white', fontSize: '20px', 
  padding: '10px 16px', borderRadius: '8px', cursor: 'pointer', transition: 'background 0.2s'
};

const launchBtnStyle = {
  background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)', color: 'var(--text-main)', 
  fontSize: '13px', padding: '8px 16px', borderRadius: '8px', cursor: 'pointer', fontWeight: '500', transition: 'background 0.2s',
  display: 'flex', alignItems: 'center', gap: '6px'
};

const ActionButton = ({ icon, label, action, onAction, isHovered, setHovered, id }) => {
  const btnId = id || action;
  return (
    <button 
      onMouseEnter={() => setHovered(btnId)} onMouseLeave={() => setHovered(null)}
      onClick={() => onAction(action)} 
      style={{
        background: isHovered ? '#2a3b52' : 'var(--panel-bg)',
        border: '1px solid rgba(255,255,255,0.05)', color: 'var(--text-main)',
        padding: '18px 16px', borderRadius: '16px', cursor: 'pointer', fontSize: '14px', fontWeight: '500',
        display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: '8px',
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: isHovered ? 'translateY(-2px)' : 'translateY(0)',
        boxShadow: isHovered ? '0 10px 15px -3px rgba(0, 0, 0, 0.3)' : 'none'
      }}>
      <span style={{ fontSize: '24px' }}>{icon}</span>
      <span style={{ textAlign: 'center' }}>{label}</span>
    </button>
  );
};

export default Dashboard;
