# Install Mermaid Extension for VS Code / Cursor

This guide will help you install the Mermaid extension so you can view workflow diagrams directly in your IDE.

## Quick Install

### Method 1: Command Palette (Easiest)

1. Open Command Palette:
   - **Mac**: `Cmd+Shift+P`
   - **Windows/Linux**: `Ctrl+Shift+P`

2. Type: `Extensions: Install Extensions`

3. Search for: `Markdown Preview Mermaid Support`

4. Click **Install** on the extension by **Matt Bierner**

5. Reload window if prompted

6. Open `WORKFLOW_DIAGRAM.md` and press `Cmd+Shift+V` (or `Ctrl+Shift+V`) to preview!

### Method 2: Extensions View

1. Open Extensions:
   - **Mac**: `Cmd+Shift+X`
   - **Windows/Linux**: `Ctrl+Shift+X`

2. Search: `mermaid markdown`

3. Install: **"Markdown Preview Mermaid Support"** by Matt Bierner

4. Reload window

### Method 3: Command Line (if code CLI is available)

```bash
# Install via command line
code --install-extension bierner.markdown-mermaid

# Or for Cursor
cursor --install-extension bierner.markdown-mermaid
```

## Recommended Extension

**Extension Name**: Markdown Preview Mermaid Support  
**Publisher**: Matt Bierner  
**ID**: `bierner.markdown-mermaid`

This extension adds Mermaid diagram rendering to the built-in Markdown preview.

## Alternative Extensions

If the above doesn't work, try:

1. **Mermaid Preview** by vstirbu
   - ID: `vstirbu.vscode-mermaid-preview`
   - Provides dedicated Mermaid preview pane

2. **Markdown Preview Enhanced** by Yiyi Wang
   - ID: `shd101wyy.markdown-preview-enhanced`
   - Full-featured markdown preview with Mermaid support

## Verify Installation

1. Open `WORKFLOW_DIAGRAM.md` in your editor
2. Press `Cmd+Shift+V` (Mac) or `Ctrl+Shift+V` (Windows/Linux)
3. You should see the workflow diagram rendered!

## Troubleshooting

### Diagram Not Showing
- Make sure the file extension is `.md` (Markdown)
- Check that the Mermaid code block uses ` ```mermaid ` (not just ` ``` `)
- Try reloading the window: `Cmd+R` or `Ctrl+R`

### Extension Not Found
- Make sure you're searching in the correct marketplace
- Try the full extension ID: `bierner.markdown-mermaid`
- Check if you're using VS Code or Cursor (extensions may differ)

### Preview Not Working
- Try right-clicking the file → "Open Preview"
- Or use Command Palette → "Markdown: Open Preview"
- Ensure the extension is enabled (check Extensions view)

## Viewing the Diagram

Once installed:

1. **Open**: `WORKFLOW_DIAGRAM.md`
2. **Preview**: 
   - Press `Cmd+Shift+V` (Mac)
   - Or `Ctrl+Shift+V` (Windows/Linux)
   - Or right-click → "Open Preview"
3. **See**: Beautiful rendered workflow diagram!

## Online Alternative

If you prefer not to install extensions, you can always:
1. Copy the Mermaid code from `WORKFLOW_DIAGRAM.md`
2. Go to https://mermaid.live
3. Paste and view online

