const { app, BrowserWindow, shell } = require("electron");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { spawn } = require("node:child_process");

function dashboardDirectory() {
  return app.isPackaged
    ? path.join(process.resourcesPath, "dashboard")
    : path.resolve(__dirname, "../dashboard/dist");
}

let dashboardServer;
const backendProcesses = [];
let quitting = false;

function startDashboardServer() {
  const dashboardRoot = dashboardDirectory();
  return new Promise((resolve, reject) => {
    dashboardServer = http.createServer((req, res) => {
      let pathname = "/";
      try { pathname = decodeURIComponent(new URL(req.url || "/", "http://127.0.0.1").pathname); } catch {}
      const candidate = path.resolve(dashboardRoot, "." + pathname);
      if (candidate !== dashboardRoot && !candidate.startsWith(dashboardRoot + path.sep)) {
        res.writeHead(403); res.end("Forbidden"); return;
      }
      fs.stat(candidate, (err, stat) => {
        const selected = !err && stat.isFile() ? candidate : path.join(dashboardRoot, "index.html");
        if (!fs.existsSync(selected)) {
          res.writeHead(503, { "Content-Type": "text/plain; charset=utf-8" });
          res.end("Dashboard build missing. Rebuild the desktop package."); return;
        }
        const ext = path.extname(selected).toLowerCase();
        const types = { ".html":"text/html; charset=utf-8", ".js":"text/javascript; charset=utf-8",
          ".css":"text/css; charset=utf-8", ".svg":"image/svg+xml", ".png":"image/png",
          ".jpg":"image/jpeg", ".webp":"image/webp", ".ico":"image/x-icon" };
        res.writeHead(200, { "Content-Type": types[ext] || "application/octet-stream", "Cache-Control":"no-store" });
        fs.createReadStream(selected).pipe(res);
      });
    });
    dashboardServer.once("error", reject);
    dashboardServer.listen(4173, "127.0.0.1", resolve);
  });
}

function startBackend(executable, label, env) {
  if (!fs.existsSync(executable)) throw new Error(label + " executable not found: " + executable);
  const child = spawn(executable, [], {
    cwd: path.dirname(executable), windowsHide: true,
    stdio: ["ignore", "pipe", "pipe"], env: { ...process.env, ...env }
  });
  const logDir = path.join(app.getPath("userData"), "logs");
  fs.mkdirSync(logDir, { recursive: true });
  const log = fs.createWriteStream(path.join(logDir, label + ".log"), { flags: "a" });
  child.stdout.pipe(log);
  child.stderr.pipe(log);
  child.on("error", error => log.write("\nProcess error: " + error.message + "\n"));
  child.on("exit", (code, signal) => log.write("\nProcess exited: code=" + code + " signal=" + signal + "\n"));
  backendProcesses.push(child);
}

function startBundledBackends() {
  const root = process.resourcesPath;
  const engineExe = path.join(root, "backend", "NeurixEngine", "NeurixEngine.exe");
  const modelExe = path.join(root, "backend", "NeurixModel", "NeurixModel.exe");
  const userModelDir = path.join(app.getPath("userData"), "models");
  const userCheckpoint = path.join(userModelDir, "neurixcontrol.pt");
  const shippedCheckpoint = path.join(root, "model-data", "neurixcontrol.pt");
  fs.mkdirSync(userModelDir, { recursive: true });
  if (!fs.existsSync(userCheckpoint) && fs.existsSync(shippedCheckpoint)) {
    fs.copyFileSync(shippedCheckpoint, userCheckpoint);
  }
  startBackend(modelExe, "neurix-model", {
    NEURIX_MODEL_CHECKPOINT: userCheckpoint, NEURIX_HOST: "127.0.0.1", NEURIX_PORT: "8100"
  });
  startBackend(engineExe, "neurix-engine", {
    NEURIX_AI_BASE_URL: "http://127.0.0.1:8100/v1",
    NEURIX_AI_API_KEY: "neurix-local",
    NEURIX_AI_MODEL: "neurixcontrol-native",
    NEURIX_HOST: "127.0.0.1", NEURIX_PORT: "8000"
  });
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1440, height: 940, minWidth: 850, minHeight: 640,
    backgroundColor: "#080d19", title: "NeurixControl",
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith("https://")) shell.openExternal(url);
    return { action: "deny" };
  });
  const devUrl = process.env.NEURIX_DASHBOARD_URL;
  if (devUrl) win.loadURL(devUrl);
  else win.loadURL("http://127.0.0.1:4173");
}

app.whenReady().then(async () => {
  if (!process.env.NEURIX_DASHBOARD_URL) {
    if (app.isPackaged) startBundledBackends();
    await startDashboardServer();
  }
  createWindow();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
}).catch(error => console.error("NeurixControl startup failed:", error));

app.on("before-quit", () => {
  quitting = true;
  for (const child of backendProcesses) { try { child.kill(); } catch {} }
  dashboardServer?.close();
});
app.on("window-all-closed", () => { if (process.platform !== "darwin") app.quit(); });
