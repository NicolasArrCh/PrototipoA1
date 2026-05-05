const syncControl = (sliderId, inputId) => {
  const slider = document.getElementById(sliderId);
  const input = document.getElementById(inputId);
  if (slider && input) {
    slider.addEventListener('input', (e) => { input.value = e.target.value; });
    input.addEventListener('change', (e) => { slider.value = e.target.value; });
  }
};
syncControl('core-clock', 'core-clock-input');
syncControl('mem-clock', 'mem-clock-input');
syncControl('power-limit', 'power-limit-input');
syncControl('temp-limit', 'temp-limit-input');

const profileCards = document.querySelectorAll('.profile-card');
profileCards.forEach(card => {
  card.addEventListener('click', async () => {
    profileCards.forEach(c => c.classList.remove('active'));
    card.classList.add('active');
    
    const profileId = card.getAttribute('data-profile');
    
    // Cambiar UI temporalmente para mostrar que aplica
    const btn = document.getElementById('btn-apply');
    btn.innerText = 'APPLYING PROFILE...';
    btn.style.backgroundColor = 'var(--alert)';
    
    if (window.pywebview && window.pywebview.api) {
      const res = await window.pywebview.api.apply_profile(profileId);
      if (res.success) {
        btn.innerText = 'PROFILE ACTIVE ✓';
        btn.style.backgroundColor = 'var(--accent)';
      } else {
        btn.innerText = 'ERROR: SEE POPUP';
        alert(`Failed to apply:\n${res.message}`);
      }
      setTimeout(() => {
        btn.innerText = 'APPLY CHANGES';
        btn.style.backgroundColor = ''; 
      }, 3000);
    }
  });
});

const renderChart = (containerId, colorClass) => {
  const container = document.getElementById(containerId);
  if (!container) return;
  for (let i = 0; i < 30; i++) {
    const bar = document.createElement('div');
    bar.className = 'chart-bar ' + colorClass;
    bar.style.height = `0%`;
    container.appendChild(bar);
  }
};
renderChart('chart-gpu-temp', '');
renderChart('chart-gpu-load', '');

const updateTelemetry = async () => {
  const tempVal = document.getElementById('val-gpu-temp');
  const loadVal = document.getElementById('val-gpu-load');
  const tempChart = document.getElementById('chart-gpu-temp');
  const loadChart = document.getElementById('chart-gpu-load');
  const vramVal = document.getElementById('val-vram');
  const coreVal = document.getElementById('val-core-clock');
  const memVal = document.getElementById('val-mem-clock');
  const pwrVal = document.getElementById('val-power');
  const vramBar = document.getElementById('bar-vram');

  setInterval(async () => {
    if (window.pywebview && window.pywebview.api) {
      const data = await window.pywebview.api.get_telemetry();
      if (data && data !== "Error") {
        const parts = data.split(',').map(p => p.trim());
        if (parts.length >= 6) {
          const t = parseInt(parts[0]);
          tempVal.innerText = `${t}°C`;
          if(t >= 85) tempVal.className = 'value alert'; else tempVal.className = 'value';
          const l = parseInt(parts[1]);
          loadVal.innerText = `${l}%`;
          vramVal.innerText = `${parts[2]} / 6144 MiB`;
          if (vramBar) vramBar.style.width = `${(parseInt(parts[2]) / 6144) * 100}%`;
          coreVal.innerText = `${parts[3]} MHz`;
          memVal.innerText = `${parts[4]} MHz`;
          pwrVal.innerText = `${parts[5]} W`;
          
          if(tempChart.firstChild) {
            tempChart.removeChild(tempChart.firstChild);
            const barT = document.createElement('div'); barT.className = 'chart-bar'; barT.style.height = `${(t/100)*100}%`;
            tempChart.appendChild(barT);
          }
          if(loadChart.firstChild) {
            loadChart.removeChild(loadChart.firstChild);
            const barL = document.createElement('div'); barL.className = 'chart-bar'; barL.style.height = `${l}%`;
            loadChart.appendChild(barL);
          }
        }
      }
    }
  }, 1000);
};

window.addEventListener('pywebviewready', async function() {
  const isAdmin = await window.pywebview.api.get_admin_status();
  if (!isAdmin) {
    const status = document.querySelector('.status-indicator');
    if (status) {
      status.innerHTML = '<span class="dot" style="background-color: var(--alert); box-shadow: 0 0 8px rgba(255, 69, 58, 0.4);"></span> REQUIRES ADMINISTRATOR';
      status.style.color = 'var(--alert)';
    }
  }

  updateTelemetry();
  
  // Console Log Polling
  const consoleOutput = document.getElementById('console-output');
  let lastLogCount = 0;
  setInterval(async () => {
    if (window.pywebview && window.pywebview.api) {
      const logs = await window.pywebview.api.get_logs();
      if (logs && logs.length > lastLogCount) {
        consoleOutput.innerHTML = logs.map(l => `<div>${l}</div>`).join('');
        consoleOutput.scrollTop = consoleOutput.scrollHeight;
        lastLogCount = logs.length;
      }
    }
  }, 1000);
  
  document.getElementById('btn-apply').addEventListener('click', async () => {
    const btn = document.getElementById('btn-apply');
    const pl = document.getElementById('power-limit').value;
    const lmc = document.getElementById('mem-clock').value;
    
    btn.innerText = 'APPLYING...';
    btn.style.backgroundColor = 'var(--alert)';
    
    // Call Python directly
    const res = await window.pywebview.api.apply_changes(pl, lmc);
    
    if (res.success) {
      btn.innerText = 'APPLIED ✓';
      btn.style.backgroundColor = 'var(--accent)';
    } else {
      btn.innerText = 'FAILED (ADMIN?)';
      console.error(res.message);
    }
    
    setTimeout(() => {
      btn.innerText = 'APPLY CHANGES';
      btn.style.backgroundColor = ''; 
    }, 2000);
  });
  
  document.getElementById('btn-restore').addEventListener('click', async () => {
    await window.pywebview.api.reset_clocks();
  });
});
