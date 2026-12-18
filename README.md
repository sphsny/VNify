# VNify -  a visual novel style web reader

> VNify is a web-based reader interface that allows desktop readers to import and store long text sources in a library, and display them as advanceable, segmented sentences, in a customisable reader interface.
Interactive features include navigation, progress saving, highlighting, annotating, pinning and a context-based dictionary.
Each text source gets processed in the backend, but is stored locally in the user's browser only, following a privacy-first approach.
A chrome extension and pre-fetched sources help users to import text and get started.

## Contribution

This final-year dissertation investigates whether the implemented web reader interface can create a reading environment that reduces cognitive load and increases reading motivation. The app focuses on the potential of customisation and interactive features, and introduces segmented/sentenced-based reading, inspired by the Japanese 'visual novel' game genre. The features are designed to counter the problems introduced by digital environments, such as interrupted attention, shallow processing and disorientation.

The final deliverable is a fully working hosted web application, that allows a user to upload different text sources, read them in the customisable reader interface, and use the in-built interactive functions. It is developed in Agile sprints, using modern web application frameworks, and follows professional considerations and documentation throughout.

## Demo

[Updated 02/12/2026]

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/reader.png" alt="VNify reader page" width="100%">
    </td>
    <td width="50%" align="center">
      <img src="/docs/images/settings.png" alt="VNify settings page" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center"><sub><b>Reader</b> - advanceable textbox over custom background</sub></td>
    <td align="center"><sub><b>Settings</b> - textbox preview with different customisation options</sub></td>
  </tr>
</table>

## Run locally

Terminal 1 (Backend):
```
cd backend
uv run fastapi dev app/main.py
```
Code Checks: `npm run lint`, `npx eslint <single file>`
Tests: `npm test`

Terminal 2 (Frontend):
```
cd frontend
npm run dev
```

Code Checks: `ruff check`
Tests: `pytest`

## Tech Stack
    
**Frontend**<br>
[![React][React.js]][React-url] [![TypeScript][TypeScript]][TypeScript-url] [![Vite][Vite]][Vite-url]

**Backend**<br>
[![Python][Python]][Python-url] [![FastAPI][FastAPI]][FastAPI-url]

**Storage**<br>
[![IndexedDB][IndexedDB]][IndexedDB-url]

**Testing & Tooling**<br>
[![Vitest][Vitest]][Vitest-url] [![Pytest][Pytest]][Pytest-url] [![GitHub Actions][GitHubActions]][GitHubActions-url]

<!-- Frontend -->
[React.js]: https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB
[React-url]: https://react.dev/

[TypeScript]: https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white
[TypeScript-url]: https://www.typescriptlang.org/

[Vite]: https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white
[Vite-url]: https://vite.dev/

<!-- Backend -->
[Python]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://www.python.org/

[FastAPI]: https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white
[FastAPI-url]: https://fastapi.tiangolo.com/

<!-- Storage -->
[IndexedDB]: https://img.shields.io/badge/IndexedDB-4479A1?style=for-the-badge&logo=googlechrome&logoColor=white
[IndexedDB-url]: https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API

<!-- Testing & Tooling -->
[Vitest]: https://img.shields.io/badge/Vitest-6E9F18?style=for-the-badge&logo=vitest&logoColor=white
[Vitest-url]: https://vitest.dev/

[Pytest]: https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white
[Pytest-url]: https://docs.pytest.org/

[GitHubActions]: https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white
[GitHubActions-url]: https://github.com/features/actions

## Folder Structure
Created using `tree` command and adjusted to keep most relevant files (e.g. dependencies are excluded).
```bash
├── README.md                                  
├── backend
│   ├── README.md
│   ├── app
│   │   ├── extractors                         # type-specific text extractors, called from main.py
│   │   │   ├── base.py                        # intermediate schemas during processing
│   │   │   ├── epub.py                        # EPUB support, ebooklib epub object + HTML parsing
│   │   │   ├── pdf.py                         # (PDF support, PyMuPDF)
│   │   │   ├── text.py                        # TXT/text support
│   │   │   └── url.py                         # (URL support, url fetching + html parsing)
│   │   ├── clean_text.py                      # clean text e.g. hidden unicode
│   │   ├── main.py                            # endpoints for the uploads
│   │   ├── pipeline.py                        # process RawSource from extractors, section/sentence indexing
│   │   ├── schemas.py                         # JSON pydantic schemas for the RawSource contents
│   │   └── split_sentences.py                 # sentence splitting e.g. rules for sentence endings
│   └── tests                                  # tests
│       ├── test_clean_text.py
│       ├── test_epub_extractor.py
│       ├── test_main.py
│       ├── test_pipeline.py
│       ├── test_split_sentences.py
│       └── test_text_extractor.py
├── docs
│   ├── Learning-Log.md                        # notes & references
│   ├── Reader.md                              # reader architecture
│   ├── Sprints.md                             # progress tracking
│   ├── System-Design.md                       # system interactions
│   └── Tech-Stack.md                          # used technologies
└── frontend
    ├── README.md
    ├── index.html                             # site settings (icon, name, mode)
    ├── public
    ├── src
    │   ├── App.tsx                            # app entry point
    │   ├── api
    │   │   └── client.ts                      # backend api proxy
    │   ├── assets
    │   │   ├── icon.svg                       # custom icon
    │   ├── components
    │   │   ├── layout                         
    │   │   │   ├── AppShell.tsx               # SPA layout with changing main content
    │   │   │   ├── ModeToggle.tsx             # dark/light mode
    │   │   │   ├── NavBar.tsx                 # navbar [icon][pages][modetoggle]
    │   │   │   ├── PageLayout.tsx             # layout [left][main][right?] + background?
    │   │   │   └── Sidebar.tsx                # sidebars with two sections each
    │   │   ├── reader                         
    │   │   │   ├── RevealText.tsx             # text reveal animation logic
    │   │   │   ├── TextBox.tsx                # live textbox rendered with useRef
    │   │   │   └── TextBoxSettings.tsx        # adjustable textbox settings
    │   │   └── ui                             
    │   │       ├── button.tsx
    │   │       └── card.tsx
    │   ├── context
    │   │   ├── TextBoxContext.ts              # shared context for textbox
    │   │   └── TextBoxProvider.tsx            # textbox context provider
    │   ├── db.ts                              # indexedDB with dexie.js wrapper
    │   ├── index.css                          # global styles
    │   ├── main.tsx                           # router, context and app render
    │   ├── pages
    │   │   ├── ImportPage.tsx                 
    │   │   ├── LibraryPage.tsx                
    │   │   ├── ReaderPage.tsx                 # text box, interaction
    │   │   └── SettingsPage.tsx               # text box settings
    │   └── reader
    │       ├── autoMode.ts
    │       ├── placeholder.ts                 # placeholder text (introduction)
    │       ├── progressSound.ts
    │       ├── sceneImage.ts                  # custom reader background
    │       └── settings.ts                    # stored settings & default fallback
    └── vite.config.ts
```
---
Developed at University of Plymouth  
Supervised by Amir Aly
