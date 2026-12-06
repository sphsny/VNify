// basic pattern for api fetching https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch#checking_response_status

// https://zetcode.com/typescript/async-await/
// Promise maps to the pydantic response models in schemas.py

const API_URL = import.meta.env.VITE_API_URL

export async function getMessage(): Promise<{ msg: string }> {
  const response = await fetch(`${API_URL}/`) // fetch sends GET request by default
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`) // return error code
  }
  return response.json() // return JSON response from backend
}

// file import, sent to backend as FormData object, returns source as JSON
export async function importFile(file: File): Promise<unknown> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_URL}/import/file`, {
    method: 'POST',
    body: formData,
  })
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`) // return error code if no response
  }
  return response.json()
}

// TextImport model, only containing raw text
export interface TextImport {
  text: string
}

// pasted text, sent to backend as a JSON body, returns source? as JSON
export async function importText(text: string): Promise<TextImport> {
  const response = await fetch(`${API_URL}/import/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`) // return error code if no response
  }
  return response.json()
}
