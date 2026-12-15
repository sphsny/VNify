// basic pattern for api fetching https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch#checking_response_status

// https://zetcode.com/typescript/async-await/
// Promise maps to the pydantic response models in schemas.py

// on interfaces and types, and more TS concepts https://www.convex.dev/typescript/core-concepts/maps-sets-specialized-types/typescript-record

const API_URL = import.meta.env.VITE_API_URL

// Source models mirroring schemas.py, pydantic's alias_generator auto converts the JSON to camelCase (TS convention)
// images sent as base64 byte strings

// Metadata: title, author, cover, total sentences
export interface Metadata {
  title: string
  author: string
  cover: string | null
  totalSentences: number
}

// TableOfContents: each section, startIndex/endIndex in sentences[]
export interface TableOfContents {
  id: string
  title: string
  level: number
  startIndex: number
  endIndex: number
}

// Sentence: type text, sentence by sentence, displayed in the reader
export interface Sentence {
  index: number
  type: 'text'
  text: string
  sectionId: string
  sentenceId: number
}

// Asset: type image, placed in reading order in sentences[]
export interface Asset {
  index: number
  type: 'image'
  assetId: string
  caption: string | null
  sectionId: string
}

// Sentences: union type, both are treated as a sentence in the reader, told apart by type https://www.w3schools.com/typescript/typescript_union_types.php
export type Sentences = Sentence | Asset

// AssetData: base-64 encoded binary assets, used for images/cover
export interface AssetData {
  mimeType: string
  data: string
}

// Source: processed text source, previewed on import page, stored in library, read in reader
export interface Source {
  metadata: Metadata
  toc: TableOfContents[]
  sentences: Sentences[]
  assets: Record<string, AssetData> // key, value https://www.convex.dev/typescript/core-concepts/maps-sets-specialized-types/typescript-record
}

// status code messages for readability https://www.convex.dev/typescript/core-concepts/maps-sets-specialized-types/typescript-record
type ErrorStatus = 413 | 415 | 422 | 500 | 501
const statusMessages: Record<ErrorStatus, string> = {
  413: 'File is too large.',
  415: 'File type is not supported.',
  422: 'Syntax is valid, but data fails validation.',
  500: 'Internal server error.',
  501: 'Import is not available yet.',
}

// response error upon import, one sentence per status code, used in the import POST reqs
function failure(response: Response): Error {
  const { status } = response

  // if code in statusMessage, show sentence, anything else shows bare message
  return new Error(status in statusMessages ? statusMessages[status as ErrorStatus] : `API error: ${status}`)
}

export async function getMessage(): Promise<{ msg: string }> {
  const response = await fetch(`${API_URL}/`) // fetch sends GET request by default
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`) // return error code
  }
  return response.json() // return JSON response from backend
}

// file import, sent to backend as FormData object, returns source as JSON
export async function importFile(file: File): Promise<Source> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_URL}/import/file`, {
    method: 'POST',
    body: formData,
  })
  if (!response.ok) {
    throw failure(response) // return json response
  }
  return response.json()
}

// TextImport model, only containing raw text
export interface TextImport {
  text: string
}

// pasted text, sent to backend as a JSON body, returns the processed source as JSON
export async function importText(text: string): Promise<Source> {
  const response = await fetch(`${API_URL}/import/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })
  if (!response.ok) {
    throw failure(response) // return json response
  }
  return response.json()
}

// URLImport model, only containing the address of a web page as string
export interface URLImport {
  url: string
}

// pasted URL, sent to backend as a JSON body, returns the processed source as JSON
export async function importUrl(url: string): Promise<Source> {
  const response = await fetch(`${API_URL}/import/URL`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  })
  if (!response.ok) {
    throw failure(response) // return json response
  }
  return response.json()
}
