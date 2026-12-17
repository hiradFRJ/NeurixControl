const {app,BrowserWindow,shell}=require("electron");
const path=require("node:path");
function createWindow(){
 const win=new BrowserWindow({width:1440,height:940,minWidth:850,minHeight:640,backgroundColor:"#080d19",title:"NeurixControl",
  webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});
 win.webContents.setWindowOpenHandler(({url})=>{if(url.startsWith("https://"))shell.openExternal(url);return{action:"deny"};});
 const url=process.env.NEURIX_DASHBOARD_URL;
 if(url)win.loadURL(url);else win.loadFile(path.join(__dirname,"../dashboard/dist/index.html"));
}
app.whenReady().then(()=>{createWindow();app.on("activate",()=>{if(BrowserWindow.getAllWindows().length===0)createWindow();});});
app.on("window-all-closed",()=>{if(process.platform!=="darwin")app.quit();});
