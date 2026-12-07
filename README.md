# Perry's flashcard decks

Big-card flashcard decks for UPSC Mains, built word for word from Perry's Notion pages. This file explains how to make a deck for any topic. The full card design and Perry's decisions are in the "Making flashcards" tab of the notes methodology doc (claude.ai/artifact/HVszBZ1cNa9U7FwZhckita). **Don't change that doc without asking Perry first.**

## Decks on this site

| Deck | Link | Built from | Build folder |
| --- | --- | --- | --- |
| S&T and Environment & DM (one page, switch at the top) | parry911.github.io/st-flashcards/ | S&T notes; ENVIRONMENT NOTES (New way) | `build/` (S&T), `build/env/` (Environment) |
| International Relations | parry911.github.io/st-flashcards/ir/ | International Relations sheet (GS2) | `build/sheets/ir/` |

Every deck saves progress on the device and syncs through the same private GitHub gist ("GS3 flashcards progress (used by the flashcard site; do not delete)"). Each deck writes its own files in that gist, so decks never overwrite each other.

## Which way to build

- **From a learning sheet** (the short sheet made by the methodology doc, section 4: syllabus line → topic toggles with an anchor and labelled branches). Use `build/sheets/`. This is the usual way now. Every sheet has this shape, so a new sheet needs only a config file.
- **From a notes page laid out like ENVIRONMENT NOTES** (numbered sections, 🟢/🟡/⚪ topic toggles, frame letters, hot-spot toggles). Use `build/env/` as written in the "Making flashcards" tab.

## Making a deck from a sheet, step by step (for Claude)

1. **Check first.** The sheet is final and Perry has said to build. Build only from the sheet. Never retype or reword his text.
2. **Make the deck folder** `build/sheets/<slug>/` (short lowercase name such as `polity` or `gov`) with a `config.json`:

   | Field | What it holds | IR example |
   | --- | --- | --- |
   | `slug` | Folder name, the web address (`/<slug>/`) and the saving names | `ir` |
   | `title` | Title on the page | `International Relations` |
   | `paper` | Shown in the subtitle | `GS2` |
   | `notion_id` | The sheet page's Notion id | `42e1111b206d81829543dd6651e0c3e3` |
   | `notes_id` | The broader notes page (for the PYQs) | `4271111b206d801b93f7e6f9d7966cbe` |
   | `pin_title` | Name of the keys box | `Frames · doctrine words · topic map` |
   | `pyq_map` | PYQ toggle line number → topic ids (without the slug prefix) | `"793": ["maldives"]` |
   | `pyq_skip` | PYQ toggle lines to leave out (pointer lines) | `[1511]` |

3. **Fetch the sheet** with `notion-fetch` and `include_discussions: true`, then run `python3 -I save_fetch.py <saved file> <slug>`. That writes `page.md` and `comments.json`. If the page has more than 50 comments, get the rest with `notion-get-comments` and add them to `comments.json` (discussion id → text).
4. **PYQs.** Fetch the broader notes page, then run `python3 -I pyq_from_notes.py <notes page.md> <slug>`. It lists every grey PYQ toggle with its line number. Fill `pyq_map` so each toggle goes to its topic card. One question can go on two cards.
5. **Build:** in `build/sheets/` run `python3 -I make_site.py <slug>`. Set `BUILD_DATE` (e.g. `7 Dec 2026`) to show "updated …" under the title. The page is written to `<slug>/index.html` at the top of the repo.
6. **Read the report.** "missing comment texts" must be 0, "page lines not on the deck" must be 0, and "unmapped PYQ toggles" must be `[]`. In the report, Tier 1 cards should all have PYQs.
7. **Check the page** on a wide screen and a phone: a card front and back, a diagram, the PYQ star, the tier filter, the keys box, ✎ Note (add, edit, delete a note; typing must not move the card).
8. **Publish:** commit and push. GitHub Pages serves it at `parry911.github.io/st-flashcards/<slug>/`. Leave every other deck's files alone.

## What the builder reads on a sheet

| On the sheet page | On the deck |
| --- | --- |
| First line of the page | Top of the keys box |
| First heading-2 toggle (e.g. "Frames and doctrine words") | A list in the keys box, named after the toggle |
| Each later heading-2 toggle (a syllabus line) | A section |
| Its "Tier 1: … <br> Tier 2: …" line | The topic map in the keys box |
| Bold "Tier 1 / 2 / 3" lines | Which tier the topics below belong to |
| Heading-3 toggle, title coloured green / pink / orange | One big card, tier 1 / 2 / 3 (🟢 / 🟣 / 🟠 filter) |
| First italic line inside it | The ANCHOR part |
| Bullet "Label: …" | A part named by the label; inner "IR: … · IS: …" labels become the point's cue |
| Bullet with only a word and sub-bullets ("Significance", "Issues") | A part; each sub-bullet a point, its label as the cue |
| Bullet with no label (short blocks) | A FACTS part |
| Mermaid code block | A DIAGRAM point; tap ◆ Diagram to see it drawn |
| Notion comment on words | Grey dotted underline; tap to read |

Anything else inside a topic (a table, a third level of bullets) stops the build, so it gets noticed rather than dropped.

## What every sheet deck does

- One big card per topic. Points start closed and open one tap at a time. Tap an open point to mark it red (forgotten), then grade Missed or Got it.
- A tier filter, a section list, orders (In order, Shuffle topics, Shuffle all, Smart), Missed only, and progress by section.
- ★ PYQ on cards that have questions, newest first.
- **✎ Note: Perry's own comments on words.** On the back of a card, tap ✎ Note. Tapping a point then doesn't turn it red. Tap a word, or select several and press ＋ Add note. Notes show with a blue underline; tap one to read or edit it. My notes lists them all, with Copy all. Notes save on the device and in the sync gist. If the sheet's words change, a note whose words are gone shows at the bottom of its card.
- Saves after every tap; sync key pasted once per device (a device that already syncs another deck on this site picks it up by itself).

## Rules

- Word for word: the build only cuts and places Perry's text.
- Nothing left out: the report must show 0 lines missing.
- Fix wording in Notion, then rebuild. Never edit text on the site.
- Building one deck never changes another deck's files.
- A card's progress is tied to its topic name: renaming a topic in Notion starts that card afresh.
