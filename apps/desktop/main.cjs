const {app,BrowserWindow,shell}=require("electron");
const fs=require("node:fs");
const http=require("node:http");
const path=require("node:path");

const dashboardRoot=path.resolve(__dirname,"../dashboard/dist");
let dashboardServer;

function startDashboardServer(){
 return new Promise((resolve,reject)=>{
  dashboardServer=http.createServer((req,res)=>{
   let pathname="/";
   try{pathname=decodeURIComponent(new URL(req.url||"/","http://127.0.0.1").pathname)}catch{}
   const candidate=path.resolve(dashboardRoot,"."+pathname);
   if(candidate!==dashboardRoot&&!candidate.startsWith(dashboardRoot+path.sep)){
    res.writeHead(403);res.end("Forbidden");return;
   }
   fs.stat(candidate,(err,stat)=>{
    const selected=!err&&stat.isFile()?candidate:path.join(dashboardRoot,"index.html");
    if(!fs.existsSync(selected)){
     res.writeHead(503,{"Content-Type":"text/plain; charset=utf-8"});
     res.end("Dashboard build not found. Run npm run build in apps/dashboard first.");return;
    }
    const ext=path.extname(selected).toLowerCase();
    const types={".html":"text/html; charset=utf-8",".js":"text/javascript; charset=utf-8",
     ".css":"text/css; charset=utf-8",".svg":"image/svg+xml",".png":"image/png",
     ".jpg":"image/jpeg",".webp":"image/webp",".ico":"image/x-icon"};
    res.writeHead(200,{"Content-Type":types[ext]||"application/octet-stream","Cache-Control":"no-store"});
    fs.createReadStream(selected).pipe(res);
   });
  });
  dashboardServer.once("error",reject);
  dashboardServer.listen(4173,"127.0.0.1",resolve);
 });
}

function createWindow(){
 const win=new BrowserWindow({width:1440,height:940,minWidth:850,minHeight:640,backgroundColor:"#080d19",title:"NeurixControl",
  webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});
 win.webContents.setWindowOpenHandler(({url})=>{if(url.startsWith("https://"))shell.openExternal(url);return{action:"deny"};});
 const devUrl=process.env.NEURIX_DASHBOARD_URL;
 if(devUrl)win.loadURL(devUrl);else win.loadURL("http://127.0.0.1:4173");
}

app.whenReady().then(async()=>{
 if(!process.env.NEURIX_DASHBOARD_URL)await startDashboardServer();
 createWindow();
 app.on("activate",()=>{if(BrowserWindow.getAllWindows().length===0)createWindow();});
}).catch(error=>{console.error("NeurixControl startup failed:",error);});
app.on("before-quit",()=>dashboardServer?.close());
app.on("window-all-closed",()=>{if(process.platform!=="darwin")app.quit();});
