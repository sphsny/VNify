### Sprint 1
[x] Tech Stack definition
[x] Frontend workspace set up
[x] Backend workspace set up
[x] API vite proxy connection

### Sprint 2
Frontend Prototype
- [x] create wireframes
- [x] page routing
- [x] navbar + page layouts
- [x] reader architecture & feature definition
- [x] reader UI prototype
    - [x] ADV textbox + chapter box, progress button
    - [ ] NVL mode
    - [x] customisable settings + static preview on the settings page
    - [x] store textbox settings in localStorage
    - [x] save custom background image in IndexedDB
- [x] basic interaction for reader
    - [x] click, enter, space, arrow keys
    - [x] left-to-right animated reveal, progress to complete sentence
    - [ ] auto mode, progress sound + settings

### Sprint 3
- [x] Import page
    - [x] accept text input
    - [x] accept .txt, .epub. .pdf files
    - [x] accept URL
    - [x] adjust source metadata, TOC and sentences

- [x] Text processing pipeline
    - [x] endpoints and working frontend-backend connection
    - [x] models and JSON validation
    - [x] text processing pipeline
        - [x] clean text
        - [x] split sentences
        - [x] return Source object

- [x] .txt/text support
    - [x] extract text, pass through pipeline, and return Source (no metadata/toc etc.)

- [x] EPUB support
    - [x] meta data
    - [ ] assets
    - [x] toc
    - [x] sentences match toc

- [ ] Asset handling (base64?)

### Sprint 4 (over the winter break)
- [ ] Library
    - [ ] save source in library with IndexedDB and re-index before saving
    - [ ] save and access saved user data (bookmarks, notes etc.) through library
    - [ ] add sorting/filtering etc. on library page

- [ ] User functions (icon toolbar)
    - [ ] bar with interactive features, expandable
    - [ ] draggable/resizable textbox
    - [ ] backlog (scrolling) mode
    - [ ] bookmark, pin, highlight, note -> listed in sidebars, click to jump to position in text

- [ ] Catch-up from last sprints
    - [ ] NVL mode
    - [ ] auto mode + progress sound & their settings
    - [ ] asset handling

### Sprint 5
- [ ] New User guidance
    - [ ] adjust introduction text

- [ ] Customisation
    - [ ] create custom icons for app, icon bar, ctc
    - [ ] presets for themes
    - [ ] allow user to save themes
    - [ ] improvements from user prototype testing

- [ ] MVP complete, test with users, adjust

### Sprint 6
- [ ] PDF and URL support
- [ ] Edge & Corner Tests

### Sprint 7
- [ ] In-built dictionary implementation
    - [ ] allow to click on a word in the displayed text
    - [ ] return something ('dictionary' not defined yet) - is it an english dictionary for capturing meaning in context? does it support translation to other languages? where to even get a dictionary? is there an api?
    - [ ] save stored vocabulary in bottom right sidebar

### Sprint 8
- [ ] User authentication
- [ ] Cloud storage

### Sprint 9
- [ ] Chrome extension

### Sprint 10
- [ ] UAT & Fixes

### Sprint 11
- Buffer

### No Sprint
- [ ] Deploy