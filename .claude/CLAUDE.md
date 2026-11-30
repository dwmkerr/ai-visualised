# AI Visualised

## Live Site
https://dwmkerr.github.io/ai-visualised/

## Writing Style

Follow the `dwmkerr-toolkit:writing-style` skill for all narrative text. Additional rules for this project:

- **Direct, not performative.** Don't end sections with grand rhetorical flourishes ("And machines can work with geometry." / "Similarity becomes distance."). State things plainly.
- **Questions over invitations.** Prefer "Where do we go from here?" over "Let's see how." -- the first is direct, the second is salesy.
- **No unnecessary numbers.** When describing scored words on a dimension, don't include the literal score in parentheses (e.g. "Dog scores highest" not "Dog scores highest (9)"). The visualization makes it obvious.
- **No em dashes.** Use a single hyphen `-` not `&mdash;` or `--` in HTML content. The writing style guide bans special characters not typeable on a standard keyboard.

## Branding

- "dwmkerr" links to https://dwmkerr.com
- "AI Visualised" title links to the GitHub repo
- GitHub icon links to the repo (not profile)
- Social links: LinkedIn, GitHub (repo), Substack
- `.branding` top left: the title, then `.site-nav` (What is an LLM, Decision Models, Byte Models; current one underlined, drafts tagged `draft`)
- `.branding-right` top right: dwmkerr name + social icons
- Colors: name `#666`, icons `#888`

## Publishing

- Pages deploys `main` from the repo root
- Root `index.html` is "What is an LLM" Chapter 1 (the word galaxy); Chapter 2 in `context/`; sections in `decision-models/`, `byte-models/`, `transformer-architecture/` (the How an LLM Works primer)
- Unpublished chapter prototypes live in `wip/`
- Only the final page (Byte Models) ends with the "Coming Soon" button + Substack CTA
- When adding a page: give it the shared header, chain the previous page's last-stage Next button to it, move "Coming Soon" to the new last page
