# Final presentation slides (Slidev)

The deck for the CS4973 final presentation (Mon 12/14, 10 minutes + 5 of questions). It's [Slidev](https://sli.dev): Markdown in, slides out.

## Run, edit, export

```bash
cd slides
npm install        # once
npm run dev        # live preview at http://localhost:3030 (presenter view: /presenter)
npm run export     # PDF -> slides/rent-agent-final.pdf (this is what we submit)
npm run build      # static site -> slides/dist/
```

The first export may ask for a browser: run `npx playwright install chromium` once.

## Where things live

| Path | What |
|---|---|
| `slides.md` | Title slide and deck settings; pulls in the section files in order |
| `pages/01-problem.md` | Problem & breakdowns |
| `pages/02-agent.md` | Your agent + demo |
| `pages/03-results.md` | Results |
| `pages/04-closing.md` | Presentation rubric + Questions |
| `style.css` | The whole look: colours, fonts, sizes. Change `--accent` etc. here |
| `layouts/` | `cover` (title), `rubric` (section divider), `placeholder` (empty slide with a hint) |
| `components/` | `<Shot>` (screenshot + label), `<Concepts>` (course concepts), `<Stat>` (big number) |
| `public/` | Images and video. Reference them as `/name.png` |

## Conventions

- **Edit only your section file** in `pages/`. That keeps merges clean when several of us edit at once.
- Separate slides with a line containing only `---`. Per-slide settings (layout, etc.) go in a frontmatter block right after it.
- Speaker notes go in an HTML comment at the end of a slide: `<!-- notes -->`. They show in presenter view.
- Each section starts with a `rubric` slide quoting what the rubric asks for. Keep it while building; hide it from the talk with `hide: true` if we want.
- Fill a `placeholder` slide by adding content under its title and deleting the `hint:` line (that removes the dashed box).
- Demo video: put it at `public/demo.mp4` and uncomment the `<video>` (or `<iframe>`) example in the Demo slide in `pages/02-agent.md`. Video doesn't play in the PDF, so keep a still and a link there too.
