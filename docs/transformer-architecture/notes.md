# Notes per stage: Understanding Transformer Architecture

Working document for the rebuild. For each stage: what Dave has said (quoted, dated), what the reference explainers draw, what the live page got wrong, three candidate visuals, draft copy, and the questions to pressure test. The iterations deck at `wip/transformer-architecture/index.html` draws the candidates; this file is the reasoning behind it.

Sources compared throughout: Transformer Explainer (Polo Club), LLM Visualization (Bycroft), The Illustrated GPT-2 (Alammar), Attention Is All You Need figure 1. Screenshots in `scratch/refs/`.

Running sentence: `Do androids dream of electric` with `sheep` as the completion, and `Androids do not dream` for the attention walk. Token ids are GPT-2 and must be checked with a tokeniser before publishing (verified, see `wip/transformer-architecture/data/`).

## Principles Dave has set (all stages)

- Lead with the architecture a data scientist would recognise, then explain it bit by bit. "All the arrows and other stuff is noise, x12 and the small text is noise, we'll get to details later." (7 Dec)
- Concept before maths. Bycroft's GELU paragraph is the counterexample: "it states what the maths is, but not what conceptually is going on." (6 Dec)
- Explain as if we were building it ourselves. "If we were to imagine we were constructing the model naively by hand, we could imagine ourselves having a gender attention head, A B attention head, negation head, and so on." (6 Dec) Then say training produced something like it from random numbers, messier and mostly unnamed.
- One point, nudged. "I like nudging/adjusting vectors like in byte model patches, that mental idea works." (6 Dec) The point keeps 768 coordinates throughout; finer meaning is a finer position, not a bigger space.
- Vectors are arrows in a three dimensional space. "You've not followed my guidance on vectors as being arrows in a three-dimensional space which I actually think is easier. Showing eights of about 4,000 is noise." (10 Dec)
- Across layers we add more and more nuanced meaning. Early layers grammar, later layers meaning. (6 Dec, 10 Dec)
- Terms bold inline on first use. No kicker, no new-words row, no footer. (3 Dec)
- Show a part only after it has been discussed. "Feed forward ... should only be shown after we've discussed it." (10 Dec)
- Highlight the part being discussed, not the whole block. "It should highlight the layer lines rather than the entire thing." (10 Dec)
- The galaxy of parameters sits faintly behind the architecture with slight movement. (10 Dec)
- Prefill belongs somewhere. Logits and neurons can be brief here and expanded on a neural nets page. (3 Dec)

## Stage 1. Understanding Transformer Architecture

**Dave's notes**

- "I would like the lead to just be the title, Understanding Transformer Architecture. And underneath that, say something like: at first glance transformer architecture is quite complex. There are weights, layers, vectors, attention, and so on. However, we go through the entire process of predicting text carefully step by step. It should be possible to illustrate and explain what each step does." (3 Dec)
- "The right-hand side should show slightly more realistically what the key components of transformer architecture are: inputs, tokenization, vectorization, the initial forward pass, the repeated feed forwards through the layers, the softmax, the attention and then generation." (3 Dec)
- "The architecture should be something a data scientist would recognise." (3 Dec)
- Three blocks: "input (token, embedding) / transformer (attention, MLP) / output (unembedding, softmax, sample, repeat). ie three blocks we'll break down." (7 Dec)
- "I don't think we need one job predict the next piece. We don't need next token." "I do want to show the transformer architecture. The parameters can be behind with slight movement, a bit like the galaxy." (10 Dec)
- "We can lead by saying we suggest the galaxy of parameters and dimensions of meaning sections." (10 Dec)

**What the sources draw**

- Polo Club: three parts, Embedding, Transformer Block (attention and MLP), Output Probabilities. The block collapses repeated layers.
- Bycroft overview: tok embed and pos embed added, then transformer i containing layer norm, multi-head causal self-attention, add, layer norm, feed forward, add, repeated; then layer norm, LM head, softmax.
- Paper figure 1: the decoder stack with Nx beside it.

**What the live page got wrong**

- Opens with "a model does one job, predicting the next piece of text". Dave: cut.
- The diagram is a flat list of boxes with a loop arrow over everything. The loop is "not particularly helpful, that's really just part of the output process."

**Candidate visuals**

- 1A. Three blocks, each with the parts it contains drawn as its internal structure: Input holds a token strip and arrow glyphs; Transformer holds attention as a row of vertical columns and feed-forward as a stack of horizontal lines; Output holds the vocabulary column, a bar and one token chip. Everything unlabelled except the three block names and six part names. Galaxy faint behind, drifting.
- 1B. The same three blocks, but the running sentence flows through them: `Do androids dream of electric` enters at the top, `sheep` leaves at the bottom, nothing else labelled. The parts light up as later stages reach them.
- 1C. The recognisable diagram, light version: Tokeniser, Token embedding and Position embedding with the add, the transformer block with Masked self-attention and Feed-forward and their two residual adds, LM head, Softmax, Sample. The names from the paper and nanoGPT. More for a data scientist, more to explain.

**Draft copy**

Understanding Transformer Architecture. At first glance a transformer looks complex: weights, layers, vectors, attention and more. Walk through the whole process of predicting text carefully, step by step, and each part can be drawn and explained. Two sections help first: A galaxy of parameters, for how big these models are, and Dimensions of meaning, for how a word becomes a point in space.

**Pressure test**: is 1A honest enough for a data scientist, or does dropping the residual adds and the layer norms mislead? Is the loop needed at all on stage 1?

## Stage 2. Input: tokens

**Dave's notes**

- "This is part of the input block and as part of input we have the tokens. Showing a hash forty and a hash seven three one eight is unclear unless under this we have something like a vocabulary table which is almost like a little bit of a dictionary where I is shown as row 40 with maybe a couple above and below with ellipses rows to show the differences." (10 Dec)
- "At least one of these words should be split into two tokens." (10 Dec)
- "I don't want I paid the money into the bank." (10 Dec) The android family replaces it. "Mixable swap via text from do androids dream of electric sheep." (7 Dec)
- "Tokens already complex." Keep this stage simple. (10 Dec)
- Earlier: the space is part of the token, `_the` and `the` are different entries. Link to Byte Models for skipping tokens altogether.

**What the sources draw**

- Polo Club: the prompt split into tokens with ids, then the embedding table lookup.
- Bycroft: `How to predict` as three coloured pieces with ids 2437, 284, 4331, and a note that the vocabulary is 48,000 words here.
- Alammar: token boxes along the bottom, numbered positions 1 to 1024.

**What the live page got wrong**

- Six boxes with ids and nothing to anchor the numbers. No table, no split word, the bank sentence.

**Candidate visuals**

- 2A. Sentence as chips above, one word split (`androids` becomes two chips), each chip with an arrow down to its row in a vocabulary table below. The table shows the matching row with two rows above and below and ellipsis rows between, like a dictionary open at the right page. Row numbers visible, 50,257 noted once at the bottom.
- 2B. The dictionary itself: a tall column headed `vocabulary`, rows numbered, the five rows for our tokens pulled out to the right as chips. Reads as "look up", the direction the model actually goes.
- 2C. Minimal: chips only, id beneath each, one chip expanded on hover or as an inset showing its neighbours in the table. Least on screen, relies on interaction.

**Draft copy**

The model cannot read letters. A **tokeniser** cuts the text into pieces from a fixed list, the **vocabulary**, and each piece is a **token** with a row number. Common words are one row. Rare words are split: `androids` becomes two tokens. A leading space is part of the token. From here on the model only sees the row numbers.

**Pressure test**: which word splits in GPT-2? Confirm the real ids. Is a 50,257 row vocabulary the right reference or should we use a modern 128k one?

## Stage 3. Input: vectors

**Dave's notes**

- "Vectors as being arrows in a three-dimensional space which I actually think is easier. Showing eights of about 4,000 is noise." (10 Dec)
- "Word order is not clear compared to diagrams where we're showing the embedding process of embeddings versus positional embeddings." (10 Dec)
- "Input embed plus position embed is important, I hadn't understood that properly before." (6 Dec)
- "The position vector allows us to have weights later that mean IS NOT (NOT -> IS = -1 position) ... we are getting a better chance at discovering relationships like this." (6 Dec)
- "Tokens are language-specific, concepts are not." Love and aimer land close together. (Gmail notes)
- Every token is a point in the galaxy of meaning. The same picture as Dimensions of meaning and A galaxy of parameters.

**What the sources draw**

- Alammar: token embedding of `<s>` plus positional encoding for token 1 equals the input, two tables beside it, 50,257 by 768 and 1,024 by 768.
- Polo Club: steps 1 to 4, tokenization, token embedding, positional encoding, final embedding, as strips of coloured cells.
- Bycroft: tok embed and pos embed with a circled plus.

**What the live page got wrong**

- Vectors shown as eight numbers of 768. The addition of position was a sentence, not a picture.

**Candidate visuals**

- 3A. A three dimensional axis set. Each token is an arrow from the origin. Position is a second, shorter arrow added tip to tail, in a different colour, and the sum is the arrow the model carries on. The two `the` tokens (or `dream` twice in a longer sentence) start identical and end apart.
- 3B. Alammar's two tables redrawn: a token table and a position table, each row drawn as a small arrow glyph rather than coloured cells. The chosen rows slide out and add. The arithmetic is visible without numbers.
- 3C. The galaxy: the five tokens appear as points in the galaxy of parameters; position nudges each point by a small amount. Consistent with the other two sections, less explicit about the addition.

**Draft copy**

Each token's row number picks one row from a learned table. That row is a **vector**: a list of numbers that places the token as a point in a space of meaning, the galaxy behind this diagram. Similar words sit near each other. Order matters, so a second learned table holds one vector per **position**, and the position vector is added to the token vector. Not appended, added: the point moves a little according to where the word sits. `Do sheep dream of electric androids` uses the same points, shifted differently.

**Pressure test**: is "arrow in 3D" misleading when the space has 768 dimensions? Say three are drawn, once. Does adding position as an arrow make the reader think position changes meaning rather than tagging it?

## Stage 4. Transformer: attention

**Dave's notes**

- "The transformer layer is now completely wrong because you're showing what it's doing with 15% 42 rather than vertical columns within it which are the attention heads." (10 Dec)
- "It's important that attention contains attention heads when we go into detail. Attention heads contain layers, I believe, which even could just be horizontal lines. We don't necessarily need the user to see them." (10 Dec)
- "We could use pronoun, not, A B as examples of structural relationships, but say that in reality heads embed many types of meaning, that the meanings are generally opaque as they are based on gradient descent learning, although mechanistic interpretability can help." (6 Dec)
- "We might have attention heads that contain things like negation, or subduction or induction." (10 Dec)
- "Heads vs layers: perfect, side by side vs incremental." (7 Dec) Heads are breadth, layers are depth. One head belongs to one layer. 144 heads in GPT-2 small.
- "A head's question is the word's current meaning seen through the head's lens." One negation head can ask many forms of its question.
- The QKV walk, from the understanding doc: follow `dream` through a negation head in `Androids do not dream`. Query: is this action denied. Keys: androids says agent, do says helper, not says denies a nearby action. Not matches. Value: mark the action as denied, added to dream's point.
- "Position backwards is what makes it causal, right?" Corrected: the mask makes it causal; position gives order. (6 Dec)
- The Alammar self-attention image: "I want something like this." Lines from the current word back to earlier words. (7 Dec)
- "Each token uses earlier context" was described as maths on the live page; it should be what is happening. (10 Dec)

**What the sources draw**

- Polo Club: Q, K, V matrices per token, multi-head splitting into 12 columns, the masked attention matrix with the lower triangle filled.
- Bycroft: multi-head causal self-attention as a block inside transformer i, with the matrices laid out in 3D.
- Alammar: the sentence in a row, the current token with lines back to earlier tokens, line weight for attention, "it" resolving to "a robot".

**What the live page got wrong**

- Attention drawn as an icon with percentages. No heads, no walk, no by-hand framing.

**Candidate visuals**

- 4A. The attention block as a row of twelve vertical columns, three labelled by the job we would give them (negation, pronoun, copy what followed), the rest blank. Below, the sentence `Androids do not dream` with an arc from `dream` back to `not`, drawn through the negation column. The mask shown by the arcs only ever pointing left.
- 4B. One column pulled out and walked: `dream` asks its question (query), every earlier word holds up a label (key), `not` matches, and `not` hands over a nudge (value) that moves `dream`'s arrow in a small 3D inset. Three lenses on the same arrow.
- 4C. Alammar's picture for our sentence: the words in a row, lines from the current word back to each earlier word, thickness for weight, one colour per head for three heads. The grid of all weights as a small inset.

**Draft copy**

Up to now each point is alone. **Attention** is where tokens look at earlier tokens. If we were building this by hand we would wire a few readers, each with one question: a negation reader that finds which word a "not" applies to, a pronoun reader that finds which noun "it" means, a copy reader that spots what followed last time. The model has readers like these. It calls them **heads**, runs twelve side by side, and training built them from random numbers. Most of them have no name. A token can only look backwards, never ahead: the **mask**.

**Pressure test**: Dave's model is "heads contain layers". The usual description is "each layer contains heads", and a head in layer 3 is a different set of weights from a head in layer 9. Can the column-per-head picture survive by drawing a column as a head role that recurs through the stack, with each layer's row crossing it? Or does that mislead more than it helps? Also: is "the negation head" a fair simplification given heads are polysemantic?

## Stage 5. Transformer: feed-forward

**Dave's notes**

- "Feed forward ... should only be shown after we've discussed it." "Feed forward contains layers." (10 Dec)
- "Is MLP the weight of weights, functions that take our attention-ified vectors and applies the weights making it semantic with many many passes to make more and more accurate? This seems like it'll be a big block in my diagram after attention." (6 Dec)
- The workbench: 768 numbers widen to 3,072, work happens, back to 768. "I like the temp workbench but need a little more explainer on that." (7 Dec)
- The drawers: a bench of 3,072 drawers, each with a pattern on its label and a nudge inside; drawers open according to how closely the point matches. (understanding doc)
- Neurons are verbs not nouns. "A neuron's job isn't to name what's in the input but to draw a distinction downstream neurons can use." (Already Clean, 6 Dec) Keep for the neural nets page, use briefly here.
- GELU and bias: name once at most. "The GELU activation is a good example of what I want to avoid."

**What the sources draw**

- Polo Club: the MLP as a fan, 768 wide to 3,072 wide and back, with a GELU note.
- Bycroft: feed forward block after the second layer norm.
- Geva et al: each neuron as a key that matches a pattern and a value it adds.

**What the live page got wrong**

- Shown alongside attention from the start, as a fan with "x4" labels. Nothing about what it is for.

**Candidate visuals**

- 5A. The bench of drawers: the token's arrow enters from the left, a long row of drawers, a handful open and drop a small arrow into a tray, the tray tips back into the arrow which leaves nudged. Attention is dimmed above to show this comes after it.
- 5B. The fan, redrawn with words not widths: narrow in, wide in the middle labelled "thousands of small rules, each asks one question", narrow out. Horizontal lines inside for the layers it contains.
- 5C. Lanes: five tokens pass through five copies of the same block, each alone. Beside it, the attention block from stage 4 with its crossing arcs, to make the contrast: attention mixes tokens, feed-forward works on each by itself.

**Draft copy**

Attention moved information between words. The **feed-forward** step works on each word alone. The point passes a long bench of small rules, a few thousand of them: if the point looks like this, nudge it that way. The rules that match fire, the rest stay shut, and the nudges add up. This is where most of what the model knows is kept. If we were building it by hand we would want exactly such a bench. One caution: a rule, or **neuron**, is better read as a verb than a noun. It does not detect "android"; it draws a distinction and routes the point one way or the other.

**Pressure test**: is "rules" better than "drawers" or "neurons" for a first pass? Does "where the knowledge lives" overclaim?

## Stage 6. Layers: the process repeats

**Dave's notes**

- "When you're doing the process repeats across many layers, it should highlight the layer lines rather than the entire thing." (10 Dec)
- "One of the things I said is key is that when you go across layers, we're adding more and more nuanced meaning." (10 Dec)
- Bycroft's layers paragraph, taken in spirit: earlier layers grammar, syntax, simple associations; later layers semantics, discourse, context. "This is important; I like the idea of relating to how we'd build, eg naively we'd come up with fundamental ideas for layers and then invent more subtle ones." (6 Dec)
- "With fewer layers / dimensions etc, we have to either completely ignore some meanings or overlap them (polysemanticity)." "Superposition, good. This is helping explain why larger models tend to be better." (6 Dec)
- "Does it mean that each layer is adjusting the position or meaning of something? I like nudging." The residual stream is the running point. (6 Dec)
- The vector does not gain dimensions through layers. 768 at every layer. Finer meaning is a finer position. (7 Dec)
- Layer count, head count and width are hyperparameters, set before training.

**What the sources draw**

- Alammar: twelve DECODER rows stacked, token slots along the bottom, arrows up through all of them.
- Bycroft: transformer i, "repeated a number of times, with the output of one block feeding into the next, continuing the residual pathway."
- Polo Club: the block collapsed with a count.

**What the live page got wrong**

- The whole block lit and a sentence about stacking. No sense of accumulating nuance.

**Candidate visuals**

- 6A. The transformer block with twelve horizontal lines inside. Next lights them one at a time. Beside it a small galaxy inset where `dream`'s point moves a little per line, with the labels grammar, phrases, meaning fading in down the side.
- 6B. The stack unrolled, Alammar style: twelve rows, the five token columns rising through them, one column highlighted with its point drawn at rows 1, 6 and 12 getting more specific.
- 6C. A ladder of nuance for one word: `dream`, then `dream as a verb`, then `an action that is denied`, then `an action androids are denied`, each rung a layer, the arrow in the inset settling into a finer position.

**Draft copy**

Attention then feed-forward is one **layer**. The model runs the same pair again and again: twelve times in GPT-2, around a hundred in the largest models. Nothing is replaced. Each layer adds a small nudge to the same running point, so the word is still in there at the top, plus everything the layers added. Early layers tend to settle grammar and word pieces; later ones settle meaning and context. We would build it in that order by hand too. How many layers, how many heads and how wide the vectors are is decided before training: **hyperparameters**, a budget. Too small, and meanings have to share space.

**Pressure test**: is "early grammar, late meaning" a safe claim to make in prose? Is superposition worth a sentence here or does it belong on the neural nets page?

## Stage 7. Output: one token at a time

**Dave's notes**

- "Output is quite noisy because you're showing next token percentages but you're not showing the processes we discussed. The model produces one token at a time. By this point it's overly complex. This kind of line that goes over everything is not particularly helpful. That's really just part of the output process." (10 Dec)
- Logits: "a logit is per token, the logits of the output are then how much it is like LOVE or HATE or BLUE and from the set of logits we pick a token." (6 Dec)
- Softmax: "after all this work we finally have a distribution of what is most likely." Sampling, not argmax; temperature before softmax; top-k and top-p as predictability versus diversity. (6 Dec)
- Prefill and decode: the first pass takes the whole prompt, later passes one token each, reusing the cache. "Shouldn't we have the term prefill somewhere?" (3 Dec)
- Knowledge versus semantics: a model that has seen the book puts most of the probability on sheep. (7 Dec)

**What the sources draw**

- Alammar: the vocabulary as a column of 50,257 rows with a score each, aardvark to zyzzyva.
- Polo Club: output probabilities as a bar list with a temperature slider.
- Bycroft: LM head then softmax at the bottom of the stack.

**What the live page got wrong**

- Percentages as the picture. The loop arrow drawn around the whole diagram.

**Candidate visuals**

- 7A. The process inside the Output block, left to right: the last token's arrow, the vocabulary column from stage 2 reappearing with a score beside each visible row, the column collapsing to a few bars, one chip drawn, the chip appended to the sentence at the top of the block. The repeat is local to this block.
- 7B. The dictionary backwards: the same table from stage 2, now with a score next to every row, the top rows readable and `sheep` highest. Then a draw. Ties the two ends of the diagram together.
- 7C. The stream: three thin passes side by side. Pass one takes the whole prompt (prefill), pass two takes `sheep` alone and reuses what was kept (decode), pass three the next. The sentence grows one token per pass.

**Draft copy**

After the last layer, the final word's point is compared with every row of the vocabulary: how sheep-like, how dream-like, how aardvark-like. Each score is a **logit**. **Softmax** turns the scores into probabilities that add to one. Then the model draws one token, weighted by those probabilities. It does not always take the top one. The token is added to the text and the whole thing runs again. The first pass takes the whole prompt at once, **prefill**; each pass after that handles one new token and reuses what it kept, **decode**. That is why answers stream.

**Pressure test**: should temperature be on the main stage or in the detail toggle? Is prefill and decode one stage or a footnote? Can 7C carry the one-token-at-a-time idea on its own?

## Stage 8. Where the weights come from

**Dave's notes**

- "Training sets the weights everywhere. It also sets the attention head dimensions and I believe it sets the layers." (10 Dec)
- "A neural net builds it by basically guessing, then nudging to see if the guess gets better or worse, and that is essentially the process of training." (7 Dec)
- "Nobody wrote the negation head. Training kept it because it helped." (understanding doc)
- After training the weights are frozen; chatting runs forward passes only.
- Hyperparameters are chosen before training: layer count, head count, width, vocabulary.

**What the sources draw**

- None of the four draw training. Karpathy's micrograd and 3Blue1Brown's gradient descent chapter are the references.

**What the live page got wrong**

- Training as a loop over the whole diagram with "gradient descent" named. Not the guess, check, nudge story.

**Candidate visuals**

- 8A. The whole diagram faint, every part that holds numbers marked with a small dot: the two tables, the heads, the bench, the vocabulary scores. A three beat loop beside it: guess the next word, check against the real one, nudge every number a little. A counter of passes climbing.
- 8B. The galaxy forming: the architecture over the galaxy of parameters, the stars drifting from random scatter into arms as the counter climbs. Training as the galaxy settling.
- 8C. Two columns. Chosen before training, by hand: layers 12, heads 12 per layer, width 768, vocabulary 50,257. Learned by training: 124 million numbers in the tables, heads, bench and head. Makes the hyperparameter point without a sentence.

**Draft copy**

Every table, head and rule on this page is a set of numbers, billions of them in a large model: the **weights**, or **parameters**. None were written by hand. **Training** starts them at random, shows the model text, has it guess the next token, checks the guess against the real one, and nudges every number a little in the direction that would have made the guess better. Trillions of times. The shape of the model, how many layers and heads and how wide, is chosen by people before training starts; the numbers inside are not. Afterwards the weights are frozen. Talking to a model only runs forward passes.

**Pressure test**: Dave's note says training sets the head dimensions and layers. It does not; those are hyperparameters fixed before training. The copy says so plainly. Check whether that is the right place to say it.

## Open questions for the pressure test

1. Heads contain layers, or layers contain heads. How to draw so both the by-hand intuition and the real structure hold.
2. Hyperparameters versus weights: say it on stage 6, stage 8, or both.
3. Which sentence: `Do androids dream of electric` with `sheep`, and `Androids do not dream` for the walk. Any reason to prefer one sentence for the whole page.
4. Which token splits in GPT-2 and what the real ids are.
5. Whether "early layers grammar, later layers meaning" is safe enough to state.
6. Whether the three-block lead (1A) is recognisable enough for a data scientist.

## Pressure test results (Codex astra, 10 Dec)

Full output in `pressure-test.md`. What changed as a result:

- Layers contain heads, not the other way round. A head in layer 3 and a head in layer 9 are different weights. The deck's stage 4A now draws layer bands, each with its row of twelve heads followed by feed-forward, one band expanded, with the hand-built jobs (negation, pronoun, induction) as cards beside it labelled hypothetical. No column runs through the stack.
- Training does not set head count, layer count or width. Those are chosen first. Stage 6 says so in one sentence; stage 8C shows the split.
- `androids` is three tokens in GPT-2, not two: ` and`, `ro`, `ids`. The prompt is seven tokens, the attention sentence six. ` sheep` is one token, `sheep` without the space is two. Ids verified with the tokeniser.
- Attention includes the current token, not only earlier ones. Copy now says "itself and earlier tokens".
- The feed-forward rules do not fire or stay shut. Contributions vary in strength and can pull the other way. 5A now shows graded nudges, one pulling up.
- "Early layers grammar, later layers meaning" is a tendency, not a ladder. Copy says later layers build on earlier work and that functions are spread across the stack. Superposition moves to the neural nets page.
- Sampling is a decoding choice, not a property of the model. Copy says this walkthrough samples.
- Training scores the real next token rather than guessing and checking a match. Copy adjusted; "guess, check, nudge" stays as the three beats with the check being how much probability went to the real token.
- Not every number starts random (biases start at zero); the weight dots on 8A mark tables, heads, bench and readout only, since vocabulary scores are activations.
- The galaxy of parameters behind the diagram is decoration. Weights do not move during inference.
- Pronoun example `kept sheep because it was electric / lonely` has a causal error: a later word cannot change what `it` saw. Dropped from the candidates.
- Picks from the reviewer, one per stage: 1A, 2A, 3A, 4B, 5A, 6B, 7A, 8C. Dave decides.
