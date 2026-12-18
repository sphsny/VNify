import { useEffect, useState } from 'react'
import type { KeyboardEvent } from 'react'
import { PageLayout } from '@/components/layout/PageLayout'
// file upload endpoints
import { getMessage, importFile, importText, importUrl } from '@/api/client'
// the Source models the backend returns
import type { Sentences, Source, TableOfContents } from '@/api/client'
// shadcn/ui components
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Separator } from '@/components/ui/separator'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'

/*
TO DO:
[x] file upload (pdf, epub, txt) + handling (send file/raw text to backend)
[x] add clear file/input button and reset fields after saving
[x] URL input
[x] display processedSource in preview with adjustable fields
  [ ] clickable chapters linking to startIndex of its sentences
[ ] save in IndexedDB and re-index changes before saving
*/

// toc preview, section by section
function tocPreview(toc: TableOfContents[]): string {
  return toc
    .map((section) => {
      const indent = '   '.repeat(Math.max(0, section.level - 1)) // subsections are tabbed by level
      return `${indent}${section.title} (lines: ${section.startIndex}-${section.endIndex})` // displays the lines/sentences belonging to the section
    })
    .join('\n') // every section on new line
}

// sentence preview, one sentence per line in the processed text box
function sentencePreview(sentences: Sentences[]): string {
  return sentences
    .map((sentence) => {
      // if sentence of type text, return sentence_id and sentence text
      if (sentence.type === 'text') return `${sentence.sentenceId}  ${sentence.text}`

      // else if sentence of type image, return assetId if no caption, or assetId and caption 
      return sentence.caption === null
        ? `[image: ${sentence.assetId}]`
        : `[image: ${sentence.assetId}, ${sentence.caption}]`
    })
    .join('\n') // every sentence on new line
}

// layout: left | main
export function ImportPage() {

  // sprint 1 checkpoint (FastAPI proxy) for backend status
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getMessage()
      .then((data) => {
        if (!ignore) setMessage(data.msg)
      })
      .catch(() => {
        if (!ignore) setMessage('Backend not reachable')
      })
    return () => {
      ignore = true
    }
  }, [])

  // source/input states
  const [raw, setRaw] = useState('') // raw text state
  const [file, setFile] = useState<File | null>(null) // file state
  const [url, setUrl] = useState('') // url state
  const [uploading, setUploading] = useState(false) // uploading state
  const [saving, setSaving] = useState(false) // saving to library state
  const [error, setError] = useState<string | null>(null) // error state
  // processed source from backend
  const [source, setSource] = useState<Source | null>(null) // source state
  // metadata fields from the returned source, editable before saving
  const [title, setTitle] = useState('')
  const [author, setAuthor] = useState('')
  // toc and processed text from the returned source, editable before saving
  const [toc, setToc] = useState('')
  const [processedText, setProcessedText] = useState('')
  // preview states
  const [saved, setSaved] = useState(false) // save to library state
  const [savedAs, setSavedAs] = useState('') // saved as title
  const [cover, setCover] = useState<string | null>(null) // cover image state

  // read file
  async function readFile(file: File | undefined) {
    if (file === undefined) return // no file selected

    setFile(file) // file selected, not uploaded yet
    setError(null)
  }

  // read cover image file, separate from source file & doesn't get posted
  function readCover(image: File | undefined) {
    if (image === undefined) return // no image selected

    if (cover !== null) URL.revokeObjectURL(cover) // remove previous preview

    setCover(URL.createObjectURL(image)) // temp save
  }

  // tab indents inside the toc box so that subsections can be created intuitively
  function indentToc(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key !== 'Tab') return // only run this when Tab is pressed, rest normal

    event.preventDefault() // prevent default where tab would exit the input box

    // insert the tab at current location
    const field = event.currentTarget
    field.setRangeText('   ', field.selectionStart, field.selectionEnd, 'end') // replace input with new string https://docs.w3cub.com/dom/htmlinputelement/setrangetext cool function

    setToc(field.value) // update toc
  }

  // only one active source allowed at a time
  const active = file !== null ? 'file' : url.trim() !== '' ? 'url' : raw.trim() !== '' ? 'text' : null

  // lock the other two inputs that are not the active field
  function locked(field: 'file' | 'url' | 'text') {
    return active !== null && active !== field
  }

  // clear button which clears the active input and resets the states
  function clearInput() {
    setFile(null)
    setUrl('')
    setRaw('')
    setError(null)
  }

  // save button, clears the page for the next import
  async function handleSave() {
    if (saved) return // already saved
    if (source === null) return // nothing to save

    // the title is the library key, so it has to be filled in (and unique)
    if (title.trim() === '') {
      setError('The source needs a title to be saved.')
      return // content is kept
    }

    // update saved states
    setSaving(true)
    setError(null)

    try {
      // write to indexeddb/dexie
      
      // update saved states
      setSavedAs(title.trim()) // remove any whitespaces before/after
      setSaved(true)

      clearInput() // clear the import states

      // clear the source states
      setSource(null)
      setTitle('')
      setAuthor('')
      setToc('')
      setProcessedText('')

      // clear the cover preview 
      if (cover !== null) URL.revokeObjectURL(cover)
      setCover(null)

    // if saving fails, keep everything on the page, e.g. title exists already or other errors
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Saving to library failed.') // save error
    } finally {
      setSaving(false) // not saved
    }
  }

  // send file to backend for processing
  async function handleUpload() {
    if (!file && url.trim() === '' && raw.trim() === '') return // nothing if no file/url/raw text

    // update status
    setUploading(true)
    setError(null)

    // send file or raw text (importFile/importText) to backend and await response (via client.ts)
    try {
      let processedSource: Source // source object from backend
      // call the corresponding post endpoint
      if (file) processedSource = await importFile(file)
      else if (url.trim() !== '') processedSource = await importUrl(url.trim())
      else processedSource = await importText(raw)

      setSource(processedSource) // set returned processed text as source
      setTitle(processedSource.metadata.title) // set title from source metadata
      setAuthor(processedSource.metadata.author) // set author from source metadata
      setToc(tocPreview(processedSource.toc)) // set toc and preview from source toc
      setProcessedText(sentencePreview(processedSource.sentences)) // set text and preview from source sentences
      setSaved(false) // not saved yet, only upon clicking save button
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Import failed.') // import error
    } finally {
      setUploading(false) // update uploading status upon completion
    }
  }

  // what is displayed on the site
  return (
    <PageLayout
    // left section
      left={[
        {
          title: 'Instructions',
          content: (
            <div className="space-y-4 text-sm text-muted-foreground">
              <section className="space-y-2">
                <h3 className="text-base font-medium text-primary">── # How to upload ──</h3>
                <ol className="list-decimal space-y-1 pl-5 marker:text-primary">
                  <li>Upload your source</li>
                  <li>Check extracted content and adjust where needed</li>
                  <li>Save & read from library</li>
                </ol>
              </section>

              <section className="space-y-2">
                <h3 className="text-base font-bold text-primary">── # Supported types ──</h3>
                <ul className="list-disc space-y-1 pl-5 marker:text-primary">
                  <li>raw text or .txt file</li>
                  <li>.epub files</li>
                  <li>.pdf files</li>
                  <li>URL site fetching</li>
                </ul>
              </section>

              <p>or select existing sources that use the public domain library.</p>
            </div>
            
          ),
        },
        {
          title: 'How data is stored',
          content:(
            <div className="space-y-4 text-sm text-muted-foreground">
              <ol className="list-none space-y-1 marker:text-primary">
                <li>Uploaded text stays in your local browser.</li>
                <li>Synced user data is mapped to indeces without seeing the source contents.</li>
                <li>Read imported sources from the <a className="underline" href="/library">Library</a>.</li>
                <li>✮ ⋆ ˚｡𖦹 ⋆｡°✩</li>
                <li>Check out the open-source code on GitHub:</li>
                <a className="text-accent" href="https://github.com/sphsny/VNify">GitHub.com/sphsny/VNify</a>
              </ol>
            </div>
          ),
        },
      ]}
    >
      {/* main section */}
      <div className="mx-auto flex h-full w-full flex-col gap-4 px-10 py-6">
        <h1 className="text-xl font-bold">Import your text source</h1>
          <span className="text-sm text-muted-foreground">
            or select an existing source (coming soon)
          </span>

        <Separator />

        {/* file upload, file/url/raw */}
        <div className="grid grid-cols-[28rem_1fr] gap-4">

          {/* file upload */}
          <section className="space-y-4">
            <Label className="text-base">File Upload</Label>

            <label // pointer disabled when locked + dimmed box
              className={`h-44 w-full rounded-2xl border border-border grid place-items-center border-dashed text-sm text-muted-foreground transition-colors ${locked('file') ? 'pointer-events-none opacity-50' : 'cursor-pointer hover:border-ring'}`}>
              <input
                type="file"
                accept=".txt,.epub,.pdf" // accept txt, epub, pdf
                disabled={locked('file')} // disable input if locked
                className="sr-only"
                onChange={(event) => {
                  void readFile(event.target.files?.[0])
                  event.target.value = '' // reset value to allow file reselection https://tutorialreference.com/javascript/examples/faq/javascript-how-to-make-file-input-onchange-event-works
                }}
              />
              <span>{file === null ? 'Select your file here (max 100MB)' : file.name}</span> {/* display file name after file was selected */}
            </label>
          </section>

          {/* raw text input */}
          <section className="space-y-4">
            <Label htmlFor="raw-upload" className="text-base">
              Raw Text Upload
            </Label>
            <Textarea
              id="raw-upload"
              value={raw}
              onChange={(event) => setRaw(event.target.value)} // update state upon change
              disabled={locked('text')} // disable input if locked
              placeholder="Paste your text here"
              className={"h-44 w-full rounded-2xl border border-border leading-relaxed"}
            />
          </section>
        </div>

        {/* url input */}
        <section className="space-y-2">
          <Label htmlFor="url-upload" className="text-base">
            URL Upload
          </Label>
          <Input
            id="url-upload"
            type="url"
            value={url}
            onChange={(event) => setUrl(event.target.value)} // update state upon change
            disabled={locked('url')} // disable input if locked
            placeholder="https://wikipedia.org/wiki/Visual_novel"
          />
        </section>

        {/* upload button, send file/text to backend */}
        <div className="flex items-center gap-3">
          <Button
            onClick={handleUpload} // call handleUpload function
            disabled={(!file && url.trim() === '' && raw.trim() === '') || uploading}> {/* disable if no input, or currently uploading */}
            Upload
          </Button>

          {/* clear button, empty the input/clear states */}
          <Button
            variant="outline"
            onClick={clearInput}
            disabled={active === null || uploading}> {/* disable when no active input, or uploading true */}
            Clear
          </Button>

          {/* display error message if upload error */}
          {error && <p className="text-sm text-destructive">{error}</p>}

        </div>

        <section className="space-y-3">
          <div className="flex flex-wrap items-baseline gap-3">
            <h2 className="text-lg font-medium">Adjustable Preview</h2>

            {/* info next to the h2 */}
            <span className="text-sm text-muted-foreground">
              [ numbers are sentence indices ]
            </span>
          </div>

          {/* fixed row height for left/right containers, fraction takes available space by percentage */}
          <div className="grid h-96 grid-cols-[28rem_1fr] gap-4">

            {/* left grid: metadata */}
            <div className="flex flex-col gap-4">
              <div className="flex gap-4">
                <div className="flex flex-1 flex-col gap-4">
                
                {/* title from metadata, filename or "" for pasted text */}
                  <div className="grid gap-1">
                    <p className="text-sm">Title</p>
                    <Input
                      placeholder="Title"
                      value={title}
                      onChange={(event) => setTitle(event.target.value)}
                    />
                  </div>

                {/* author from metadata, or placeholder if none */}
                  <div className="grid gap-1">
                    <p className="text-sm">Author</p>
                    <Input
                      placeholder="Author"
                      value={author}
                      onChange={(event) => setAuthor(event.target.value)}
                    />
                  </div>
                </div>

                {/* cover upload: self-stretch to put next to title/author inputs + margin top to start at title box */}
                <label
                  className={"mt-6 w-20 shrink-0 self-stretch overflow-hidden text-xs text-muted-foreground text-center border grid cursor-pointer place-items-center transition-colors hover:border-ring"}>
                  <input
                    type="file"
                    accept=".jpg,.png,.jpeg" // accept jpg, png, jpeg
                    className="sr-only"
                    onChange={(event) => {
                      readCover(event.target.files?.[0])
                      event.target.value = '' // reset value to allow file reselection https://tutorialreference.com/javascript/examples/faq/javascript-how-to-make-file-input-onchange-event-works
                    }}
                  />

                  {/* cover image */}
                  {cover === null ? (
                    <span>{'Add cover image' }</span>) : (
                    <img src={cover} alt="Cover preview" className="h-full w-full object-cover" />)}
                </label>
              </div>

              <div className="flex flex-1 flex-col gap-1">
                <p className="text-sm">Table Of Contents</p>
                <Textarea
                  // after section is edited, sentences need to be re-indexed
                  value={toc}
                  onChange={(event) => setToc(event.target.value)}
                  onKeyDown={indentToc} // if key down is tab, add an indent
                  placeholder={"Chapter 1\n   Subchapter 1\n\nCreate nested sections with tab."}
                  className="flex-1 field-sizing-fixed overflow-y-auto" // fixed box size
                />
              </div>
            </div>

            {/* right grid: text preview */}
            <div className="flex flex-col gap-1">
              <p className="text-sm">Processed Text</p>
              <Textarea
                // re-indexing of sentences needed upon editing
                value={processedText}
                onChange={(event) => setProcessedText(event.target.value)}
                placeholder={"This is a sample sentence,\nfeaturing two lines.\n\nParagraphs are separated by a blank line."}
                className="flex-1 field-sizing-fixed overflow-y-auto" // fixed box size
              />
            </div>
          </div>

          {/* save button, on click save to library, after saving, link to reader ui */}
          <div className="flex items-center gap-3">
            <Button onClick={() => void handleSave()} disabled={(source === null && !saved) || saving}> {/* when saved, change the label and redirect; disabled when no active source (nothing to save) */}
              {saved ? 'Start reading' : 'Save to library'}
            </Button>

            {/* confirmation to the right of the button after saving, add !error after api works */}
            {saved && (
              <p className="text-sm text-muted-foreground">
                Saved as {savedAs} {/* saved as title name, which is the key for the local library */}
              </p>
            )}

            {/* backend error */}
            {error && <p className="text-sm text-destructive">{error}</p>}

          </div>
        </section>

        <Separator />
        
        <section>
          {/* server status */}
          <p className="mx-auto pb-2 space-y-4 text-xs text-muted-foreground">
            Server status: {message}
          </p>
        </section>

      </div>
    </PageLayout>
  )
}
