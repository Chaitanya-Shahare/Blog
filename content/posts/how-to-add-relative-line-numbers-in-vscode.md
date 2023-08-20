---
title: "How to Add Relative Line Numbers in Vscode"
date: 2023-08-20T10:05:02+05:30
description: "Relative line numbers for vim users in vscode"
draft: false
subtitle: ""
header_img: "/images/posts/vscode-extension/banner.png"
images:
  - /images/posts/vscode-extension/opengraph.png
toc: true
tags: ["vscode", "vim"]
categories: ["vscode"]
series: []
comment: true
---

## Introduction

If you are a vim user switching to VSCode for some reason you might want the line numbers to be relative. This is a simple guide to do that.

## Steps

1. Open the command palette by pressing `Ctrl+Shift+P` or `Cmd+Shift+P` on Mac.
2. Type `settings.json` and select `Preferences: Open Settings (JSON)`.
3. Add the following line to the file:

```json
"editor.lineNumbers": "relative"
```

4. Save the file and you are done.

## Conclusion

This is a simple guide to add relative line numbers in vscode. If you have any
questions or suggestions feel free to reach out to me.
