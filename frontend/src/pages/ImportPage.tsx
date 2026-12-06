import { useEffect, useState } from 'react'
import { PageLayout } from '@/components/layout/PageLayout'
// file upload endpoint
import { getMessage, importFile, importText } from '@/api/client'
// shadcn/ui components
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Separator } from '@/components/ui/separator'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'

/*
TO DO:
[x] file upload (pdf, epub, txt) + handling (send file/raw text to backend)
[ ] add clear file/input button and reset fields after saving
[ ] URL support
[ ] display processedSource in preview with adjustable fields (maybe clickable chapters -> sentences inside each chapter)
[ ] save in IndexedDB and re-index changes before saving
*/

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

  // states
  const [raw, setRaw] = useState('') // raw text state
  const [file, setFile] = useState<File | null>(null) // file state
  const [uploading, setUploading] = useState(false) // uploading state
  const [error, setError] = useState<string | null>(null) // error state
  // processed source from backend
  const [source, setSource] = useState<unknown>(null) // source state, editable in preview
  // preview states
  const [saved, setSaved] = useState(false) // save to library state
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

  // send file to backend for processing
  async function handleUpload() {
    if (!file && raw.trim() === '') return // nothing if no file/raw text

    // update status
    setUploading(true)
    setError(null)

    // send file or raw text (importFile/importText) to backend and await response (via client.ts)
    try {
      if (file) {
        const processedSource = await importFile(file)
        setSource(processedSource) // set the returned processed text as active source
      } else {
        const processedSource = await importText(raw)
        setSource(processedSource) // set the returned processed text as active source
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Import failed.') // import error
    } finally {
      setUploading(false) // update status false upon completion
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
                  <li>Read from library</li>
                </ol>
              </section>

              <section className="space-y-2">
                <h3 className="text-base font-bold text-primary">── # Supported types ──</h3>
                <ul className="list-disc space-y-1 pl-5 marker:text-primary">
                  <li>TEXT</li>
                  <li>URL</li>
                  <li>EPUB</li>
                  <li>PDF</li>
                </ul>
              </section>
            </div>
          ),
        },
        {
          title: 'How data is stored',
          content: <p className="text-sm text-muted-foreground">
            Uploaded text stays in your local browser.
            User data synced to the cloud gets mapped to your source without ever seeing its content.</p>,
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

        {/* file upload, eventually: file/url/raw */}
        <div className="grid grid-cols-[28rem_1fr] gap-4">

          {/* file upload */}
          <section className="space-y-4">
            <Label className="text-base">File Upload</Label>

            <label
              className={"h-44 w-full rounded-2xl border border-border grid cursor-pointer place-items-center border-dashed text-sm text-muted-foreground transition-colors hover:border-ring"}>
              <input
                type="file"
                accept=".txt,.epub,.pdf" // accept txt, epub, pdf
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
              placeholder="Paste your text here"
              className={"h-44 w-full rounded-2xl border border-border leading-relaxed"}
            />
          </section>
        </div>

        {/* upload button, send file/text to backend */}
        <div className="flex items-center gap-3">
          <Button
            onClick={handleUpload} // call handleUpload function
            disabled={(!file && raw.trim() === '') || uploading}> {/* disable if no input, or currently uploading */}
            Upload
          </Button>

          {/* display error message if upload error */}
          {error && <p className="text-sm text-destructive">{error}</p>}

        </div>

        <section className="space-y-3">
          <div className="flex flex-wrap items-baseline">
            <h2 className="text-lg font-medium">Adjustable Preview</h2>
          </div>

          {/* fixed row height for left/right containers, fraction takes available space by percentage */}
          <div className="grid h-96 grid-cols-[28rem_1fr] gap-4">

            {/* left grid: metadata */}
            <div className="flex flex-col gap-4">
              <div className="flex gap-4">
                <div className="flex flex-1 flex-col gap-4">
                
                {/* title */}
                  <div className="grid gap-1">
                    <p className="text-sm">Title</p>
                    <Input
                      placeholder="Title"
                    />
                  </div>

                {/* author */}
                  <div className="grid gap-1">
                    <p className="text-sm">Author</p>
                    <Input placeholder="Author"/>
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
                  placeholder={"Chapter 1\n   Subchapter 1"}
                  className="flex-1 field-sizing-fixed overflow-y-auto" // fixed box size
                />
              </div>
            </div>

            {/* right grid: text preview */}
            <div className="flex flex-col gap-1">
              <p className="text-sm">Processed Text</p>
              <Textarea
                placeholder={"This is sample sentence,\nfeaturing two lines.\n\nParagraphs are separated by a blank line."}
                className="flex-1 field-sizing-fixed overflow-y-auto" // fixed box size
              />
            </div>
          </div>

          {/* save button, on click save to library, after saving, link to reader ui */}
          <div className="flex items-center gap-3">
            <Button onClick={() => setSaved(true)} disabled={source === null}> {/* mark as saved and change the label, disabled when no active source (nothing to save) */}
              {saved ? 'Start reading' : 'Save to library'}
            </Button>

            {/* confirmation to the right of the button after saving, add !error after api works */}
            {saved && (
              <p className="text-sm text-muted-foreground">
                Saved as 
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
