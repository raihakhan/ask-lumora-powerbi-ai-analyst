# Step 2: save the model as PBIP and accept Microsoft's licence

About 10 minutes. Your original `LumoraHome_Public.pbix` is not changed.

## A. Turn on the project file options

1. Open **Power BI Desktop**.
2. **File → Options and settings → Options → Preview features.**
3. Tick these if you see them (some may already be on, or no longer listed because they are now standard):
   - Power BI Project (.pbip) save option
   - Store semantic model using TMDL format
   - Store reports using enhanced metadata format (PBIR)
4. Click **OK**. If Power BI asks you to restart, restart it.

## B. Save a copy as PBIP

1. Open `D:\Personal\new_skills_growth\project-1-ecommerce-ads-dashboard\powerbi\LumoraHome_Public.pbix`.
2. If it asks for the database password, enter it as usual.
3. **File → Save as.** Folder: `D:\Personal\new_skills_growth\project-5-ask-lumora\pbip`
   (create the `pbip` folder if needed).
4. File name: keep `LumoraHome_Public`. Save as type: **Power BI project files (*.pbip)**. Click **Save**.
5. Check the folder now has `LumoraHome_Public.pbip`, a `LumoraHome_Public.SemanticModel` folder and a `LumoraHome_Public.Report` folder.
6. **Leave `LumoraHome_Public` open in Power BI Desktop.** The AI connects to the open file.

## C. Accept Microsoft's licence for the MCP server

Microsoft's server needs you to accept its licence once. I can't accept it for you.

1. Read the licence: <https://go.microsoft.com/fwlink/?LinkId=2381247>
2. If you agree, run this in PowerShell (it saves your acceptance for your Windows user):

```powershell
[Environment]::SetEnvironmentVariable("PBI_MODELING_MCP_ACCEPT_EULA", "true", "User")
```

3. Close and reopen the Claude app so it sees the change.

## D. Tell me

Write **"step 2 done"**, and tell me if anything looked different from this guide.
