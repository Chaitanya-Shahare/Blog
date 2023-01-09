---
title: "Download YouTube videos from terminal using youtube-dl on MacOS"
date: 2023-01-09T12:03:35+05:30
description: ""
draft: false
subtitle: ""
header_img: "/images/posts/19/cover.png"
images:
- /images/posts/19/opengraph.png
toc: true
tags: ['utility']
categories: ['macos']
series: []
comment: true
---

youtube-dl is a terminal application which lets you download YouTube videos easily without ads and other bloat, 
unlike other YouTube video downloaders online.

## Prerequisites

### HomeBrew

- Install brew using the official [HomeBrew Installation instructions](https://brew.sh/#install)
- Go ahead if already installed

## Installing **youtube-dl**

To install **youtube-dl** using `brew`, run the following command in the MacOS terminal:

```
brew install youtube-dl
```

## Downloading videos

To download YouTube videos using `youtube-dl`, use the following command:

```
youtube-dl 'youtube-url'
```

Make sure to use quotes around the URL.

## Resources

- `$ man youtube-dl`
- [youtube-dl Official Site](https://youtube-dl.org)
