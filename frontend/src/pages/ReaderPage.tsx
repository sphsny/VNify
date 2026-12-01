import { useCallback, useEffect, useState } from 'react'
import { PageLayout } from '@/components/layout/PageLayout'
import { TextBox } from '@/components/reader/TextBox'
import { useTextBox } from '@/context/TextBoxContext'
import { prefersReducedMotion } from '@/reader/settings'
import { PLACEHOLDER_CHAPTER, PLACEHOLDER_SENTENCES, visibleLines } from '@/reader/placeholder'

// layout: left, main, right
// each sidebar is split into two sections, each scrolling on its own
// function Readerpage() -> advance(), back()
export function ReaderPage() {
  const { settings } = useTextBox()

  // reader state
  const [index, setIndex] = useState(0) // current line position
  const [revealed, setRevealed] = useState(false) // animation reveal state
  const [seen, setSeen] = useState(0) // whether line has been read
  const atStart = index === 0 // start index 0
  const atEnd = index === PLACEHOLDER_SENTENCES.length - 1 // last line (from placeholder text)
  const complete = revealed || !settings.reveal || prefersReducedMotion() // cases with no text reveal animation

  // advance through text; if animation not finished, skip animation; else move on to the next line
  const advance = useCallback(() => {
    // reading line logic
    if (!complete) {
      setRevealed(true) // play text reveal animation
      return
    }
    // end of line logic
    if (atEnd) return
    // get next line
    const next = index + 1
    setIndex(next) // progress
    setSeen((furthest) => Math.max(furthest, next)) // store the furthest read line
    setRevealed(next <= seen) // reveal instantly for seen lines, animate new lines
  }, [complete, atEnd, index, seen]) // return

  // going back in the text
  const back = useCallback(() => {
    if (atStart) return // nothing if at start
    setIndex(index - 1) // go to previous line
    setRevealed(true) // skip animation if line read
  }, [atStart, index])

  // text progress key listener
  useEffect(() => {
    // keyboard interaction https://www.tutorialspoint.com/article/html-onkeydown-event-attribute
    function onKeyDown(event: KeyboardEvent) {
      // switch for keys
      switch (event.key) {
        // advance case
        case 'ArrowRight': // right arrow key
        case ' ': // space
        case 'Enter': // enter
          event.preventDefault() // prevent default actions
          advance() // advance function
          break
        // go back case
        case 'ArrowLeft': // left arrow key
          event.preventDefault()
          back() // back function
          break
      }
    }

    window.addEventListener('keydown', onKeyDown) // event listener
    return () => window.removeEventListener('keydown', onKeyDown) // reset listener after each reading session
  }, [advance, back]) // return

  // backlog with wheel event

  return (
    <PageLayout
    // left sidebar
      left={[
        {
          title: 'Table of Contents',
          content: <p className="text-muted-foreground">Chapters</p>,
        },
        {
          title: 'Bookmarks',
          content: <p className="text-muted-foreground">Saved positions</p>,
        },
      ]}
      // right sidebar
      right={[
        {
          title: 'Notes and Highlights',
          content: <p className="text-muted-foreground">Notes and Highlights</p>,
        },
        {
          title: 'Vocabulary',
          content: <p className="text-muted-foreground">Saved vocabulary</p>,
        },
      ]}
      /* background container */
      scene
    >
      <div
        className="relative h-full cursor-pointer select-none"
        onClick={advance} /* advance text on click, don't show pointer */
      >
        <TextBox
          chapter={settings.showChapter ? PLACEHOLDER_CHAPTER : undefined} /* chapter tag */
          lines={visibleLines(PLACEHOLDER_SENTENCES, index, settings)} /* text rendered in textbox*/
          complete={complete} /* completed animation */
          showIndicator={settings.showIndicator && !atEnd} /* ctc */
          reveal={settings.reveal} /* text reveal */
          revealKey={index} /* text position */
          onRevealed={() => setRevealed(true)}
          className="fixed" /* fixed, so box is placed against viewport and not against main */
          style={{ /* textbox size and position */
            left: `${settings.frame.x}dvw`,
            top: `${settings.frame.y}dvh`,
            width: `${settings.frame.w}dvw`,
            height: `${settings.frame.h}dvh`,
          }}
        />
      </div>
    </PageLayout>
  )
}
