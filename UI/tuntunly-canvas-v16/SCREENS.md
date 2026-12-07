# Screens

Every artboard, the brief section it implements, and the v15.8 files (repo `Siirfannih/jadisatu-canvas`, live `main` fab6271) you will most likely change. Code paths are from the audit; confirm them in the current code before editing.

## P0 · Fondasi & Shell

| Screen | Design file | PNG | Brief | v15.8 code to change | Status |
|---|---|---|---|---|---|
| Docs — aktif (1440×900) | `design/Docs.dc.html` | `png/Docs.png` | §5.5 | src/DocumentEditor.jsx, src/PlateEditor.jsx, src/document.css | LIVE → v16 shell (no right Related sidebar) |
| Docs — states (1440×1500) | `design/DocsStates.dc.html` | `png/DocsStates.png` | §5.5 | src/DocumentEditor.jsx, src/BlockEditor.jsx | States + slash menu |
| Connect AI — dialog (1440×900) | `design/ConnectAI.dc.html` | `png/ConnectAI.png` | §5.9 | src/ConnectAIDialog.jsx, src/mcp-clients.mjs, src/connect-ai.css | LIVE → tidied |
| Connect AI — status (1440×520) | `design/ConnectAIStates.dc.html` | `png/ConnectAIStates.png` | §5.9 | src/ConnectAIDialog.jsx | States |
| Auth — masuk & daftar (1440×900) | `design/Auth.dc.html` | `png/Auth.png` | §5.12 | src/AuthScreen.jsx | LIVE; Terms is a sentence, not a blocking checkbox |
| Komponen · Sidebar (220×900) | `design/Sidebar.dc.html` | `png/Sidebar.png` | §4.2 | src/Dashboard.jsx (sidebar), src/workspace-ui.jsx, src/tuntunly-ui.jsx | Shared component; v16 menu |
| Komponen · Unified Top Bar (1440×48) | `design/TopBar.dc.html` | `png/TopBar.png` | §4.3, §5.1 | src/App.jsx (board header), src/ui-v2.jsx | Shared component; NEW unified bar |
| Top Bar — states & menu (1440×1310) | `design/TopBarStates.dc.html` | `png/TopBarStates.png` | §5.1 | src/App.jsx, src/StoryboardExport.jsx | States + Export / ⋯ menus |
| Docs — ikon, cover, page tree (1440×900) | `design/DocsExtras.dc.html` | `png/DocsExtras.png` | §5.5 | src/DocumentEditor.jsx (~401/404), src/PageTree.jsx | Icon/cover pickers, page tree menu, rename/move |
| Dialog sistem & toast (1440×1836) | `design/SystemDialogs.dc.html` | `png/SystemDialogs.png` | §6 | src/SessionRecovery.jsx, src/ConfirmDialog.jsx, src/App.jsx (156, 1342, 1377, 1384), src/ui-v2.jsx (Toast) | LIVE → v16 style |

## P1 · Home & Canvas

| Screen | Design file | PNG | Brief | v15.8 code to change | Status |
|---|---|---|---|---|---|
| Home — aktif (1440×900) | `design/Main.dc.html` | `png/Main.png` | §5.2 | src/Dashboard.jsx, src/dashboard.css, src/board-thumbnails.mjs | NEW v16 Home |
| Home — states (1440×2576) | `design/HomeStates.dc.html` | `png/HomeStates.png` | §5.2 | src/Dashboard.jsx | States |
| Halaman Proyek (opsional, K15) (1440×900) | `design/ProjectOverview.dc.html` | `png/ProjectOverview.png` | §5.4 (K15) | src/Dashboard.jsx | Optional |
| Canvas — aktif + inspector (1440×900) | `design/Canvas.dc.html` | `png/Canvas.png` | §5.6 | src/BoardCanvas.jsx, src/toolbar-model.mjs, src/AppearancePanel.jsx, src/cards.css | NEW left rail + inspector |
| Canvas — states (1440×1580) | `design/CanvasStates.dc.html` | `png/CanvasStates.png` | §5.6 | src/BoardCanvas.jsx | States, context menu, multi-select |
| Activity + AI Status (1440×900) | `design/Activity.dc.html` | `png/Activity.png` | §5.11 | src/Dashboard.jsx (Activity), src/activity-model.mjs | LIVE → v16 + AI Status card |
| Activity — states (1440×440) | `design/ActivityStates.dc.html` | `png/ActivityStates.png` | §5.11 | src/Dashboard.jsx | States |
| Settings (1440×900) | `design/Settings.dc.html` | `png/Settings.png` | §5.13 | src/SettingsPage.jsx | Profile |
| Trash + konfirmasi (1440×900) | `design/Trash.dc.html` | `png/Trash.png` | §5.13 | src/Dashboard.jsx (trash), src/page-actions.mjs | LIVE → v16 |
| Templates (1440×900) | `design/Templates.dc.html` | `png/Templates.png` | §5.3 | (new) templates-manifest.json from skill-development | PLANNED P2 content |
| Templates — states (1440×1522) | `design/TemplatesStates.dc.html` | `png/TemplatesStates.png` | §5.3 | — | States |
| Canvas — Frame & carousel (1440×900) | `design/CanvasFrame.dc.html` | `png/CanvasFrame.png` | NEW (Irfan 8 Des) | src/BoardCanvas.jsx, src/toolbar-model.mjs (Frame tool), src/storyboard-state.mjs (size presets) | NEW: Frame tool + carousel |
| Canvas — teks di frame + font picker (1440×900) | `design/CanvasFrameText.dc.html` | `png/CanvasFrameText.png` | NEW | src/AppearancePanel.jsx, src/card-style.js | NEW: full typography inspector + font picker |
| Export frame (1440×900) | `design/FrameExport.dc.html` | `png/FrameExport.png` | NEW | (new) export pipeline; see src/StoryboardExport.jsx for the existing whole-storyboard export | NEW: per-frame PNG/JPG/PDF export |
| Color picker (Solid / Gradient) (1440×720) | `design/ColorPicker.dc.html` | `png/ColorPicker.png` | §6 | src/PaintPicker.jsx, src/paint.mjs | LIVE features restyled + alpha/eyedropper |
| Tanya AI (1440×900) | `design/AskAI.dc.html` | `png/AskAI.png` | §1.2, §5.11 | src/TanyaAI.jsx | LIVE → v16 style |
| Canvas — Group view (1440×900) | `design/CanvasGroup.dc.html` | `png/CanvasGroup.png` | — | src/GroupView.jsx, src/BoardCanvas.jsx (~559) | LIVE → v16 style |
| Canvas — tampilan & pen (1440×900) | `design/CanvasView.dc.html` | `png/CanvasView.png` | — | src/CanvasDisplay.jsx, src/canvas-display.mjs, src/BoardCanvas.jsx (~574) | LIVE → v16 style |
| Search ⌘K (1440×900) | `design/CommandPalette.dc.html` | `png/CommandPalette.png` | §5.2 search | src/Dashboard.jsx (~570), src/DocumentEditor.jsx (~430) | Search + v16 actions group |
| Settings — Appearance (1440×900) | `design/SettingsAppearance.dc.html` | `png/SettingsAppearance.png` | §5.13 | src/SettingsPage.jsx (:131-142) | Appearance |
| Settings — Connect AI / MCP (1440×900) | `design/SettingsConnect.dc.html` | `png/SettingsConnect.png` | §5.9, §5.13 | src/SettingsPage.jsx (:188-237), src/ConnectorSettings.jsx | Connections, devices, manual setup |

## P2 · Storyboard & Template

| Screen | Design file | PNG | Brief | v15.8 code to change | Status |
|---|---|---|---|---|---|
| Storyboard — scene dipilih (1440×900) | `design/Storyboard.dc.html` | `png/Storyboard.png` | §5.7 | src/Storyboard.jsx, src/StoryboardStrip.jsx, src/storyboard-v2.mjs, src/storyboard*.css | NEW 4-zone editor (Remotion player P2) |
| Storyboard — teks dipilih (1440×900) | `design/StoryboardText.dc.html` | `png/StoryboardText.png` | §5.7 | src/Storyboard.jsx | Text layer + timeline drag |
| Storyboard — states (1440×2560) | `design/StoryboardStates.dc.html` | `png/StoryboardStates.png` | §5.7 | src/Storyboard.jsx, src/StoryboardExport.jsx | Size dialog, empty, planned, loading, error |
| Sketch (1440×900) | `design/Sketch.dc.html` | `png/Sketch.png` | §5.8 | src/Sketch.jsx, src/SketchArt.jsx | LIVE → v16 shell |
| Upload modal (1440×900) | `design/Upload.dc.html` | `png/Upload.png` | §5.10 | src/upload-asset.mjs | NEW modal |
| Asset Library (1440×900) | `design/AssetLibrary.dc.html` | `png/AssetLibrary.png` | §5.10 | src/Sketch.jsx (library), src/BoardCanvas.jsx | NEW panel |
| Storyboard — shape & layers (1440×900) | `design/StoryboardLayers.dc.html` | `png/StoryboardLayers.png` | §5.7 | src/Storyboard.jsx (~800-900), src/storyboard-shapes.mjs | Shape layer + layer list |
| Storyboard — image & Arahan untuk AI (1440×900) | `design/StoryboardImage.dc.html` | `png/StoryboardImage.png` | §5.7 (K13) | src/Storyboard.jsx (~770-900) | Image layer + Arahan untuk AI |

## P3 · Mobile & Polish

| Screen | Design file | PNG | Brief | v15.8 code to change | Status |
|---|---|---|---|---|---|
| Mobile · Home (390×844) | `design/MobileHome.dc.html` | `png/MobileHome.png` | §4.5, §5.14 | src/Dashboard.jsx | Mobile 390 |
| Mobile · Drawer (390×844) | `design/MobileDrawer.dc.html` | `png/MobileDrawer.png` | §4.5 | src/Dashboard.jsx | Mobile 390 |
| Mobile · Canvas + bottom sheet (390×844) | `design/MobileCanvas.dc.html` | `png/MobileCanvas.png` | §4.5 | src/BoardCanvas.jsx | Mobile 390 (bottom sheet) |
| Mobile · Docs (390×844) | `design/MobileDocs.dc.html` | `png/MobileDocs.png` | §4.5 | src/DocumentEditor.jsx | Mobile 390 |
