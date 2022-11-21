---
title: "Vscode Like Live Server for Terminal"
date: 2022-11-15T10:38:55+05:30
description: "How to install and use live server for neovim/vim or other code editor for website develoment."
subtitle: ""
header_img: "/images/posts/04-vscode-like-live-server-for-terminal/header-img.gif"
images:
- /images/posts/04-vscode-like-live-server-for-terminal/header-img.gif
toc: true
tags: ['vim', 'neovim', 'web development']
categories: []
series: []
comment: true
---

## What is Live Server?

Live Server lets the user to see the real time changes done in .html files in a browser.

## Live Server in VS Code

In Visual Studio Code, there's a plugin 'Live Server' which let's the user host a local live server 
to see the changes in there html project.

## live-server 

live-server is an `npm` package which basically sets up a live server.

## Requirements

Must have `node` & `npm` installed.

## Installation

Run the following command in the terminal.

```
$ npm i -g live-server;
```

## Usage

You can use live-server for a specific html file like this:

```
$ live-server file.html
```

or on an entire directory

```
$ live-server directory/
```

or cd into the directory and use

```
$ live-server . 
```
