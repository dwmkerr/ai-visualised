# Storyboard: Understanding Transformer Architecture

Ten stages. For each: what the left panel says (placeholder copy in the agreed voice, Dave rewrites), what the right panel shows, and what goes to a footnote or the detail toggle. The example `I paid the money into the ___` runs through every stage.

Voice rule for the copy: what it is for, what we would build by hand, what training actually produced. No derivations.

---

## 1. Understanding Transformer Architecture

**Left**

At first glance a transformer looks complex: weights, layers, vectors, attention and more. But a model does one job, predicting the next piece of text, and it does it in a fixed sequence of steps. Walk the sequence carefully and each step can be drawn and explained.

On the right is the whole machine, drawn the way the papers draw it. Text goes in at the top. One token comes out at the bottom. Everything in between is a list of numbers being nudged, step by step, from "the word the" toward "the word that should come next".

**Right**

The complete light diagram, every block labelled, none lit. The prompt at the top, `_bank` at the bottom with its 62%. The loop arrow from Sample back to Input visible.

**Footnote**: this is a decoder-only transformer, the GPT family. The 2017 paper also had an encoder; chat models dropped it.

---

## 2. Tokens

**Left**

The model cannot read letters. A **tokeniser** cuts the text into pieces from a fixed list, the **vocabulary**, about 50,000 entries. Each piece is a **token**, and each token is really a number, its ID.

If we were building this by hand we might pick whole words. Real vocabularies are learned from text frequency: common words are one token, rare words are split, and a leading space is part of the token. `_the` and `the` are different entries.

From here on the model only sees the numbers.

**Right**

Tokeniser block lit. The sentence splits into six boxes: `I` 40, `_paid` 7318, `_the` 279, `_money` 3300, `_into` 1139, `_the` 279. The two `_the` boxes share an ID and are visibly identical.

**Footnote**: byte pair encoding; why "flowerbed" becomes two tokens; link to the Byte Models page for what happens if you skip tokens entirely.

---

## 3. Embeddings and position

**Left**

Each token ID picks one row from a big table, the **embedding** table. A row is a **vector**: a list of a few thousand numbers. Think of it as a point in a space of meaning; similar words sit near each other. The table was learned in training, nobody typed it in.

Order matters: `dogs chase cats` and `cats chase dogs` are the same three tokens. So a second table, also learned, holds one vector per **position**: first, second, third. The position vector is added to the token vector. Not appended, added. The two `_the` tokens now differ slightly, because one is third and one is sixth.

That small difference is what lets later steps tell "not is" from "is not".

**Right**

Token embedding and Position embedding blocks lit, with the (+) between them. Do not draw vectors as fingerprint columns of cells (Dave's note: unclear). Draw them as points in the same semantic space the What is an LLM page uses: a dark field with labelled points, `love` near `adore` and `like`, `hate` across from it, `aimer` close to `love` despite being a different token. The six prompt tokens appear as points. Position is then a small shift of each point: the two `_the` points start on top of each other and nudge apart. Small inset: `dogs chase cats` and `cats chase dogs`, same three points, shifted differently.

**Aside (Dave's note)**: tokens are language-specific, concepts are not. `love` and `aimer` are different vocabulary entries but land near each other, because the relationships around them are the same in both languages. Some grammar rides along too: French `petite amie` carries gender as well as meaning.

**Footnote**: the embedding table is 50,257 rows (one per vocabulary token) by 768 columns (the dimensions of the space). The position table is 1,024 rows (one per slot in the context) by the same 768. GPT-2 learns absolute positions, one row per slot up to 1024. The original paper used fixed sine waves. Modern models use rotary embeddings, which encode the offset between two tokens rather than the slot; concept identical. Link to What is an LLM for the 3D picture of embedding space.

---

## 4. Self-attention

**Left**

Up to now each token has been on its own. **Self-attention** is the step where tokens look at each other. Each token asks a question of every token before it, and where the question and the other token's label match, information flows across and nudges the asking token's vector.

Here the last `_the` leans on `_money` and `_paid` and almost ignores `I`. After this step its vector carries "money is going somewhere".

If we were building this by hand we would wire up a few readers with a question each: a negation reader that finds which word a "not" applies to, a pronoun reader that finds which noun "it" means, a copy reader that spots "A B" earlier and predicts B after the next A. The model has those. It calls them **heads**, runs a dozen or more at once in every layer, and it did not design them. Training started from random numbers and kept whatever helped predict the next token. A few heads end up with jobs we can name; most do several things at once and have no name.

Two rules keep it honest. A token can only look backwards, never at what comes after it: the **mask**. And the position numbers from the last step are what let a head mean "the token one back".

**Right**

Attention block lit inside the transformer block, with its (+) residual node. The main visual is a two-dimensional grid (Dave's note): the sentence along both axes, each cell's brightness the attention weight from the row token to the column token. Only the lower triangle is filled, which shows the mask without a word. The last row is the `_the` row: 3%, 30%, 5%, 42%, 15%. Then a second beat: three small grids side by side, labelled negation, pronoun, copy, each over a short sentence that contains `love` (`I do not love you`, `Tom loves Ann and she loves him`, `Ann loves Tom. Tom loves Ann`), so the family of examples stays on one word. Caption: "the real model has hundreds of these, most without a name".

**Heads vs layers, one line in the prose**: heads run side by side on the same input, each asking a different question at once; layers run one after another, each rereading what the last one produced. Breadth versus depth. Not the same thing.

**Detail toggle**: the question is the **query**, the label the **key**, the thing passed is the **value**. In the semantic-space picture: three learned lenses on the same point. The query lens turns "love" into "is there a modifier before me?"; the key lens turns "not" into "I negate the next verb"; where they line up, the value lens says what "not" hands over, and "love" moves toward "negated". Scaling and the merge after the heads.

**Footnote**: induction heads (Olsson et al 2022), the copy pattern, two heads in two layers cooperating. Attention is routing; most stored knowledge lives in the next step.

---

## 5. Feed-forward

**Left**

Attention moved information between tokens. The **feed-forward** step works on each token alone. The vector goes through a small network of a few thousand **neurons**, each one a pattern matcher: if the vector looks like this, add that. A vector carrying "money going into something" comes out nudged toward "a place that holds money".

If we were building this by hand we would want exactly such a bank of rules. Training built one, and it is where most of what the model knows is stored: facts, associations, idioms. One caution for later: a neuron is better read as a verb than a noun. It does not detect "bank"; it draws a distinction and pushes the vector one way or the other.

**Right**

Feed-forward block lit, with its (+) residual node. Six columns each passing through a small fan of nodes; one column expanded: input vector, a row of matchers with a few lit, output nudge added back. No equations.

**Detail toggle**: two weight matrices with a non-linearity between; the non-linearity is what lets a matcher switch on and off rather than scale smoothly. Bias named once.

**Footnote**: Geva et al 2021, feed-forward layers as key-value memories. Neural nets page for what a neuron is.

---

## 6. Layers and the residual stream

**Left**

Attention then feed-forward is one **layer**. The model stacks dozens: 12 in GPT-2 small, 32 in a 7B model, around 100 in the largest. The output of one is the input of the next.

Nothing is replaced along the way. Each layer computes a small adjustment and adds it to the token's vector. This running vector, nudged at every step, is called the **residual** stream. The original "the" is still in there at the top, plus everything thirty layers added.

If we were building this by hand we would put the cheap, local layers first, word boundaries and agreement, and build subtler ones on top: phrases, who did what to whom, tone across a paragraph. Training lands in roughly that order, because simple features are learnable first and complex ones need them as inputs. We cannot say exactly what any one layer does; the ordering is a tendency found by probing, not a design.

The number of layers and the width of the vectors are set before training, by hand: **hyperparameters**. They are a budget. Too small and the model must either drop a distinction or make one neuron serve several meanings and accept the interference, which researchers call **superposition**. This is a large part of why bigger models are better: more room for subtleties to have their own space.

**Right**

The transformer block repeated, 12 deep, compressed with "x N". The residual line runs unbroken through all of them with a (+) at each layer. The last `_the` point shown in the semantic space at layer 1, layer 6 and layer 12, moving from a generic region toward "a place money goes". Faint labels beside the stack: grammar, phrases, meaning.

**Correction to carry (Dave's note)**: the vector does not gain dimensions as it passes through layers. It is 768 numbers at every layer. What changes is where the point sits: from a broad region ("love") to a finer one ("romantic love", "brotherly love"). Finer meaning is a more specific position in the same space, not a bigger space. The feed-forward step widens to four times the size inside itself and narrows back, which is where the confusion comes from; that is plumbing.

**Detail toggle**: LayerNorm before each sub-block and after the last; its job is to keep the numbers in a sensible range.

**Footnote**: Elhage et al 2021 for the residual stream; Toy Models of Superposition and Already Clean for the two sides of the superposition question.

---

## 7. Unembedding and logits

**Left**

After the last layer the final token has one vector. The **LM head** holds one row per vocabulary token, 50,000 rows, and compares the vector against each. The result is one number per token: how bank-like, how account-like, how aardvark-like the vector is. Each number is a **logit**.

This is the embedding step run backwards, which is why it is also called **unembedding**. For the first time since tokenisation, words reappear. In GPT-2 it is literally the same table, reused.

Logits are raw: any size, positive or negative, and only the gaps between them matter.

**Right**

LM head block lit. The final vector on the left; a tall thin column of 50,000 rows on the right, top five readable (`_bank` 8.1, `_account` 6.9, `_ATM` 5.4, `_wrong` 5.1, `_pot` 4.7), the rest a blur fading downward. Arrows from the vector fanning to the rows.

**Footnote**: "logit" from logistic regression, log of the odds. Weight tying.

---

## 8. Softmax and sampling

**Left**

**Softmax** turns the list of scores into **probabilities** that add up to 100%. Big scores dominate, the long tail goes to nearly nothing: `_bank` 62%, `_account` 18%, and 50,000 others sharing the rest.

Then the model does not simply take the top one. It draws one at random, weighted by the probabilities: **sampling**. Bank six times in ten, account two in ten. Always taking the top token is possible, but it loops and sounds flat.

**Temperature** is a dial applied before softmax. Turn it down and the top token dominates; at zero the answer is the same every time. Turn it up and unlikely tokens get a real chance.

**Right**

Softmax and Sample blocks lit. The logit column collapses into five horizontal bars with percentages. A temperature dial; moving it reshapes the bars. A highlighted draw that lands on `_bank`, and on a replay lands on `_account`, to show it is a draw.

**Detail toggle**: top-k and top-p as fences that cut the tail before drawing. For this page they read as one dial, predictability versus diversity (Dave's note). Temperature itself may move to the detail toggle; Dave to decide after seeing the stage.

---

## 9. Prefill and decode

**Left**

One trip from text to token is a **forward pass**. `_bank` is added to the text and the whole pass runs again to get the token after it. A 500-token answer is 500 passes. That is why answers stream in piece by piece.

The first pass is special. The whole prompt goes through at once, every token computing its attention and feed-forward results together: **prefill**. Each pass after that handles only the one new token, reusing the work kept from before in a **cache**: **decode**. Attention in decode still looks back over everything, so each new token costs a little more than the last.

**Right**

Sample block and the loop arrow lit. `_bank` appended to the input at the top. Then two speeds side by side: prefill as six columns lighting together through the stack; decode as one new column, with the six earlier ones held faint in a cache strip, and arcs from the new token back across all of them.

**Footnote**: why time to first token and tokens per second are different numbers. Why context length costs attention quadratically. Link to Byte Models for the patching answer.

---

## 10. Where the weights come from

**Left**

Every table and layer on this page is filled with numbers: the embedding rows, the attention heads, the feed-forward matchers, the LM head. Billions of them, together the model's **parameters**, or weights.

None were written by hand. **Training** starts them at random, shows the model enormous amounts of text, has it predict every next token, measures how wrong it was, and nudges every weight a tiny step in the direction that would have made it less wrong: **gradient descent**. Trillions of times.

Afterwards the weights are frozen. When you chat with a model it only runs forward passes. It is not learning from you.

**Right**

Whole diagram faint. A loop drawn around it: text in, prediction out, compared to the real next token, error flowing back down through every block, weights ticking. Then the loop fades and the diagram returns solid: trained.

**Footnote**: learning rate, batch size and training tokens as the other hyperparameters. Fine-tuning and RLHF as further training on top, out of scope here.

Next button: "Next: What is an LLM".
