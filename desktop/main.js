// Windows и Linux: окно с веб-сборкой, которую desktop/build.js кладёт в desktop/app/. F11 – полный экран.
const { app, BrowserWindow, shell, screen } = require('electron');
const path = require('path');

// окно 9:16 на 90% высоты рабочей области экрана (на ноутбуке 768 px – около 690)
const size = () => { const h = Math.round(screen.getPrimaryDisplay().workAreaSize.height * 0.9); return { height: h, width: Math.round(h * 9 / 16) }; };
app.whenReady().then(() => {
  const win = new BrowserWindow({
    ...size(), minWidth: 360, minHeight: 640,
    backgroundColor: '#1d2a22', autoHideMenuBar: true,
    title: 'Naeril', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { contextIsolation: true, sandbox: true },
  });
  win.setMenu(null);
  win.webContents.on('before-input-event', (e, input) => {
    if (input.type === 'keyDown' && input.key === 'F11') { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); }
  });
  // внешние ссылки – в браузере, не в окне игры
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  win.loadFile(path.join(__dirname, 'app', 'index.html'));
});
app.on('window-all-closed', () => app.quit());
