# Brief: Understanding Transformer Architecture

A step-by-step visual explainer of a decoder-only transformer (GPT style), built as a page on the AI Visualised site. The right-hand side shows the architecture the way a data scientist would draw it. The left-hand side walks through it one component at a time, explaining what each part is for before, or instead of, what maths it does.

Repo: `/Users/Dave_Kerr/repos/github/dwmkerr/ai-visualised`
Page: `transformer-architecture/index.html`
Live: https://dwmkerr.github.io/ai-visualised/transformer-architecture/
Storyboard: `docs/briefs/transformer-architecture-storyboard.md` (stage by stage, read it after this)

Read `.claude/CLAUDE.md` first. It holds the site conventions (split view, palette, header, navigation, publishing). Then open the current page in a browser; it is a scaffold to replace, not a design to extend.

## Goal

The reader should finish the page able to look at the standard transformer diagram (the one in every paper and textbook) and name what each block is for, in order, with one concrete example carried through from text to the next token.

Audience: a curious technologist who is not a data scientist. They know what a function and a list of numbers are. They do not know linear algebra.

Dave writes the final prose. Build the visuals and the stage structure with short, plain placeholder text taken from the storyboard. Do not polish copy.

## Explaining principles (from Dave's notes)

- **Concept before maths.** Say what a part is for and what would go wrong without it. Name the operation once; never derive it. GELU, bias, scaling, projection and normalisation are plumbing: one clause each or a footnote. Bycroft's GELU paragraph is the example of what to avoid: it states what the maths is, not what is conceptually going on.
- **Explain as if we were building it ourselves.** For each part, first say what a naive engineer would wire up by hand (a negation head, a pronoun head, a bank of pattern matchers, grammar layers before meaning layers), then say that training arrives at something like it from random numbers, and that the result is messier and mostly unnamed. Foothold first, correction second.
- **One running vector, nudged.** The mental model throughout is a point in meaning space that each part adjusts a little. Attention nudges it using other tokens; feed-forward nudges it using stored knowledge; the residual connection is what makes it a nudge rather than a replacement. Same picture as the byte model patches.
- **Terms inline in bold on first use.** No kicker, no glossary row, no footer. Footnotes or a detail toggle hold the technical asides.
- **Vectors are points, not fingerprints.** Draw embeddings as positions in the semantic space the What is an LLM page already uses, not as columns of coloured cells. Position embedding is a small shift of the point; attention and feed-forward are further nudges. This keeps one picture across the whole site.
- **Attention as a grid.** The primary attention visual is the two-dimensional attention matrix: sentence on both axes, cell brightness for weight, lower triangle only. Arcs are secondary.
- **One example family around "love".** Dave wants the attention examples to share a word, since "love", "not love", "X loves Y" and "Y loves X" all flip meaning cleanly. The running prompt stays `I paid the money into the` unless Dave swaps it.
- **Structure confirmed by Dave against Transformer Explainer**: Embedding, then Transformer block (attention and MLP), then Output (probabilities and generation). Skip LayerNorm, dropout and the interactive features. Residual connections get one sentence here as "nudge, do not replace"; the mechanism goes to the neural nets page.
- **Light diagram by default, detailed on demand.** Build the SVG so a `detail` flag adds LayerNorm, head split and merge, scaling and the final norm. Dave decides later whether that is a toggle, a second page, or dropped.

## The architecture to draw

Decoder-only, as in GPT-2 and nanoGPT. This is the right-hand stack of Figure 1 in "Attention Is All You Need" with the cross-attention removed, and it is the overview diagram at https://bbycroft.net/llm.

Light version (default):

```
Input text
  |
Tokeniser                      text -> token IDs
  |
Token embedding  (+)  Position embedding
  |
+------------------------------------------+
| Transformer block                        |  x N  (12 in GPT-2 small, 32 in a 7B model)
|   Masked multi-head self-attention       |
|   (+) residual                           |
|   Feed-forward (MLP)                     |
|   (+) residual                           |
+------------------------------------------+
  |
LM head (unembedding)          vector -> logits, one per vocabulary token
  |
Softmax                        logits -> probabilities
  |
Sample                         probabilities -> next token
  |
Append to input, repeat
```

Detailed version adds: LayerNorm before each sub-block and after the last block; the split into heads and the merge after; the scaling inside attention; bias terms named once.

Rules for the diagram:

- Use the names above. They are the names in the paper, in nanoGPT, in Bycroft's visualisation and in Transformer Explainer. Friendliness goes in the prose, not the labels.
- Show the residual connections as skip arrows with a (+) node, even in the light version. They carry the "nudge, do not replace" idea.
- Show "x N" on the block, and in the layers stage show the stack visibly repeating with the residual line running through all of them.
- Show the loop from Sample back to the input. The paper does not draw it; readers miss it most.
- Vertical orientation. Pick top-to-bottom or bottom-to-top and keep it.
- No invented blocks. If it is not in the references, it is not in the diagram.

## The example, carried through every stage

Prompt: `I paid the money into the`
Expected next token: `_bank`

Tokens and IDs (illustrative, keep them): `I` 40, `_paid` 7318, `_the` 279, `_money` 3300, `_into` 1139, `_the` 279. The leading underscore marks a leading space. The two `_the` tokens get the same token embedding and differ only by position.

Position example (second, small): `dogs chase cats` against `cats chase dogs`. Same tokens, opposite meaning. Dave may swap this for a better pair; keep it one line to change.

Attention weights for the last `_the` looking back (illustrative): I 3%, _paid 30%, _the 5%, _money 42%, _into 15%.

Output probabilities (illustrative): _bank 62%, _account 18%, _ATM 4%, _wrong 3%, _pot 2%, and "about 50,000 more, each with a tiny chance".

## Stages

Ten stages, detailed in the storyboard. Each stage lights one part of the diagram and shows the example data passing through it. The whole diagram is visible from stage 1; make room for detail by zooming, dimming or opening a side region, but never hide it.

| # | Stage | Diagram part lit | Terms in bold |
|---|-------|------------------|---------------|
| 1 | Understanding Transformer Architecture | Nothing, whole diagram shown | transformer, weights |
| 2 | Tokens | Input text, Tokeniser | token, tokeniser, vocabulary |
| 3 | Embeddings and position | Token embedding, Position embedding, (+) | embedding, vector, position |
| 4 | Self-attention | Attention inside the block, its (+) | self-attention, mask, query, key, value, head |
| 5 | Feed-forward | Feed-forward inside the block, its (+) | feed-forward, MLP, neuron |
| 6 | Layers and the residual stream | The block repeated, residual line through all | layer, residual, hyperparameter, superposition |
| 7 | Unembedding and logits | LM head | LM head, unembedding, logit |
| 8 | Softmax and sampling | Softmax, Sample | softmax, probability, sampling, temperature |
| 9 | Prefill and decode | Sample, the loop arrow, the whole stack again | forward pass, prefill, decode, KV cache |
| 10 | Where the weights come from | Everything, faintly | training, gradient descent, parameters |

The last stage's Next button reads "Next: What is an LLM" and goes to `../index.html`.

## What the page must keep

- The shared site shell: header with "AI Visualised" and the section nav top left, dwmkerr and social links top right, Previous/Next buttons, progress dots, left/right arrow keys and space, 300ms fade between stages. Copy the header markup from the current page unchanged; the current nav item is "Transformer Architecture draft".
- Light narrative panel left (40%), dark visual panel right (60%), palette tokens from the current page: `--blue:#42a5f5 --green:#66bb6a --amber:#ffb74d --violet:#b39ddb --card:#15151c --border:#2a2a35`.
- One self-contained HTML file. Vanilla JavaScript and inline SVG. No libraries, no build step, no external assets beyond the Inter font import already used.
- Respect `prefers-reduced-motion`.
- Works at 1440x900 and at 390px wide (narrative above visual on mobile, as the other pages do).
- No console errors.

## What the page must not have

- No kicker above the stage title. The dots and buttons show position.
- No "New words" row, no glossary chips, no footer note.
- No em dashes or other characters that are not on a standard keyboard, in prose or in SVG text.
- No derivations. No equations in the main text.

## References

Local screenshots are in `scratch/refs/`. Dave's verdicts in brackets.

- Vaswani et al, "Attention Is All You Need", Figure 1. https://arxiv.org/abs/1706.03762. Local: `scratch/refs/ref-paper-fig1.png`. [Too detailed for the page. Good once you understand neural nets and want to see why attention was the step change that made generative models work. Track in references.]
- Brendan Bycroft, LLM Visualization. https://bbycroft.net/llm. Local: `scratch/refs/ref-bbycroft.png`, `ref-bbycroft-2.png`. [Good for visualisation and for showing the maths, more helpful once you understand the concepts. Its overview diagram is the one to match. Its layers paragraph, early layers for grammar and later layers for meaning, is the one idea to take verbatim in spirit.]
- Polo Club, Transformer Explainer. https://poloclub.github.io/transformer-explainer/. Local: `scratch/refs/ref-poloclub-*.png`. [Model for showing Q, K, V and for collapsing repeated blocks. Its three-part framing, Embedding, Transformer Block, Output Probabilities, is the order this page follows.]
- Jay Alammar, The Illustrated GPT-2. https://jalammar.github.io/illustrated-gpt2/. Local: `scratch/refs/ref-alammar-*.png`. [Stack over token positions; logits as a vocabulary-length list.]
- 3Blue1Brown, "But what is a GPT?" https://www.3blue1brown.com/lessons/gpt. [Framing: attention lets tokens talk, the MLP works on each token alone.]
- Olsson et al, In-context Learning and Induction Heads (Anthropic, 2022). https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html. [Footnote for the attention stage: the copy-what-followed-last-time head.]
- Elhage et al, A Mathematical Framework for Transformer Circuits (Anthropic, 2021). https://transformer-circuits.pub/2021/framework/index.html. [Footnote: the residual stream picture.]
- Neural nets references, for stage 5 and the future page: `docs/references/neural-nets.md`.

## Deliverable

1. Branch from `main`, for example `feat/transformer-architecture-diagram`.
2. Replace `transformer-architecture/index.html`. Keep the file name and path.
3. Verify in a browser: every stage, both directions, keyboard, 1440x900 and 390 wide, light and detailed diagram, no console errors.
4. Commit with a conventional commit message. Open a pull request with a `## Summary` section. Do not merge.
5. In the pull request body, list anything you deviated from in this brief and why.
