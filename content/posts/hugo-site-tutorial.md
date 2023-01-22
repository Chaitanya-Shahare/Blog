---
title: "Hugo Site Tutorial"
date: 2023-01-22T23:45:09+05:30
description: ""
draft: false
subtitle: ""
header_img: "/black-background.jpg"
images:
- default_opengraph.png
toc: true
tags: []
categories: []
series: []
comment: true
---

## Create Hugo Site

In a directory, run the following command

```sh
hugo new site porfolio
```

This will create a new folder named `portfolio`, 
which will be our site's directory.

## Get theme

```
cd porfolio
```

```
git clone https://github.com/charlola/hugo-theme-charlolamode.git themes/charlolamode
```

## Config.toml

now paste the following in `porfolio/config.toml`

```toml
baseURL = 'http://example.org/'
languageCode = 'en-us'
title = 'Chaitanya Shahare'



# title = "charlola.mode"
paginate = 5
theme = "charlolamode"
enableInlineShortcodes = true
enableRobotsTXT = true
enableEmoji = true
pygmentsUseClasses = true

[[menu.main]]
name = "Contact"
url = "/contact/"
weight = 30

# [[menu.main]]
# name = "Articles"
# url = "/articles/"
# weight = 20

[[menu.main]]
name = "Projects"
url = "/projects/"
weight = 15

[params]
author = "Author's Name"
defaultTheme = "auto"
ShowShareButtons = true
ShowReadingTime = true
displayFullLangName = true
ShowBreadCrumbs = true
ShowCodeCopyButtons = true
ShowToc = true
mainSections = [ "articles" ]

  [params.profileMode]
  enabled = true
  title = "Chaitanya Shahare"
  description = """

Hello, I am Chaitanya.
 I am a software developer. 

This is my portfolio site.
"""
  imageUrl = "/images/profile.jpeg"
  imageTitle = "my image"

    [[params.profileMode.buttons]]
    name = "Don't click me"
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

  # [[params.socialIcons]]
  # name = "buymeacoffee"
  # url = "https://ko-fi.com/heycharlola"

  [[params.socialIcons]]
  name = "github"
  url = "https://github.com/Chaitanya-Shahare"

  [[params.socialIcons]]
  name = "linkedin"
  url = "https://www.linkedin.com/in/cs03/"

  [[params.socialIcons]]
  name = "instagram"
  url = "https://www.linkedin.com/in/cs03/"

  [[params.socialIcons]]
  name = "twitter"
  url = "https://www.linkedin.com/in/cs03/"

  [params.assets]
  favicon = "/images/favicon.ico"
  favicon16x16 = "/images/favicon-16x16.png"
  favicon32x32 = "/images/favicon-32x32.png"
  apple_touch_icon = "/images/apple-touch-icon.png"
  safari_pinned_tab = "/images/apple-touch-icon.png"

[minify]
disableXML = true

```

## Live server

In a new terminal, navigate to the `portfolio` directory

Then run the following command

```sh
hugo server
```

You should be able to see live server
