# Copy versions per stage (Codex, gpt-5.6-sol, 7 December 2026)

Three alternatives per stage: A plain, B build-it-by-hand, C one-liner. Raw material for Dave to pick from and rewrite. Source of truth for facts: transformer-architecture-understanding.md.

## 1. Understanding Transformer Architecture

A

The whole model is a loop. Text passes through a **tokeniser**, **embeddings**, repeated **transformer blocks**, an **LM head**, and **softmax**. It samples one token, appends it, and starts again. Through the middle, each token stays one point with 768 coordinates. Every block nudges that point towards a more precise meaning.

B

If we built this ourselves, we would make a pipeline: cut text into **tokens**, place each token in meaning space, let tokens share information, apply stored rules, then score and draw the next token. We would append it and run the pipeline again. **Training** actually builds the tables, lenses and rules by starting with random numbers, then guessing, checking and nudging them.

C

A **transformer** repeatedly nudges meaning points, scores the next token, and loops.

## 2. Tokens

A

A **tokeniser** cuts text into pieces from a fixed **vocabulary** of about 50,000 entries. Each piece gets an ID. Common words often stay whole. Rare words split into several pieces. A leading space belongs to the piece, so `_androids` and `androids` are different entries. From here, the model sees numbers.

B

If we built this ourselves, we would list every text piece the model may read and assign each one a number. That list would be its **vocabulary**. We would keep common words whole, split rare words, and give leading-space forms their own entries. The tokeniser's own training actually finds useful pieces by repeatedly merging common neighbours in a text corpus.

C

The **tokeniser** turns text pieces into IDs from a fixed **vocabulary**.

## 3. Embeddings and Position

A

Each token ID selects one row from a learned **token embedding** table. That row is its starting point in 768-dimensional meaning space. Its slot selects another row from a **position embedding** table. The model adds the two. So `Do sheep dream of electric androids` and `Do androids dream of electric sheep` start differently.

B

If we built this ourselves, we would give every token a 768-number **token embedding** as its starting address. Every sentence slot would have a 768-number **position embedding** as a nudge. We would add the nudge, not append it. Training actually fills both tables by nudging random numbers towards starting points and position shifts that improve next-token guesses.

C

**Token embeddings** and **position embeddings** are added, placing each word by meaning and order.

## 4. Self-Attention

A

**Self-attention** lets each token read earlier tokens. Each **attention head** asks one kind of question. In `Androids do not dream`, dream's **query** asks, "Is this action denied?" Earlier **keys** advertise what their tokens offer. The key for `not` matches. Its **value** says to mark the action as denied. That value nudges dream's point.

B

If we built this ourselves, we might add a negation **attention head**. In `Androids do not dream`, dream's **query** would ask, "Is this action denied?" Each earlier **key** would advertise a property. The key for `not` would match. Its **value** would carry the nudge, "mark this action as denied", into dream. Training actually discovers useful heads by nudging random lenses whenever they improve prediction.

C

**Queries** ask, **keys** match, and **values** carry the nudge between words.

## 5. Feed-Forward

A

After attention, the **feed-forward network** works on each token alone. Its point reaches a workbench of 3,072 drawers, or learned **neurons**. Each drawer recognises a pattern and contributes a matching nudge. Strong matches open further; non-matches stay shut. The collected nudges return to the same 768 numbers. A neuron is a verb, not a noun.

B

If we built this ourselves, we would make thousands of drawers, or **neurons**. Together they would form the **feed-forward network**. Each would have a pattern on its label and a nudge inside. A token would open matching drawers and collect their nudges. Training actually sets every label and nudge from random numbers, keeping combinations that make next-token guesses less wrong.

C

**Feed-forward neurons** match patterns and add stored knowledge to each token.

## 6. Layers and the Residual Stream

A

One **layer** applies attention, then feed-forward, to every point. Heads provide breadth in parallel. Layers provide depth in sequence. GPT-2 small has 12 layers. Each reads the points left by the layer before and adds its nudges to the **residual stream**. Early layers often resolve grammar. Later layers can resolve meaning and relationships.

B

If we built this ourselves, we would stack simple passes before complex ones. Early **layers** would handle word pieces and grammar. Later layers would reuse those results for roles, relationships and context. Every pass would add to one running **residual stream**, preserving what came before. Training actually distributes useful work across the stack because later patterns can use features earlier layers have made.

C

**Layers** reread the same points in sequence, adding nuance to the **residual stream**.

## 7. Unembedding and Logits

A

After the final layer, the last token is one refined point. The **LM head**, or **unembedding**, compares it with all 50,257 vocabulary entries. It produces one raw score for each possible next token. Each score is a **logit**. They are not probabilities yet. Only the gaps matter. GPT-2 reuses its embedding table for this comparison.

B

If we built this ourselves, we would keep one reference row for every vocabulary token. At the end, we would compare the last point with every row and write down 50,257 raw scores called **logits**. This reverse lookup is **unembedding**. GPT-2 reuses its embedding table as the **LM head**. Training actually shapes that shared table to place incoming tokens and score outgoing ones.

C

**Unembedding** turns the final point into one raw **logit** per vocabulary token.

## 8. Softmax and Sampling

A

**Softmax** turns the logits into probabilities that total 100 per cent. Bigger scores receive much more weight. The model usually **samples** one token instead of always taking the winner. **Temperature** controls how peaked the odds are. Low is predictable. High allows surprises. **Top-k** and **top-p** remove unlikely choices.

B

If we built this ourselves, we would convert raw scores into odds that add to 100 per cent, then draw one token with those weights. We could sharpen the odds for safer choices or flatten them for more variety. That dial is **temperature**. We could also fence off unlikely choices with **top-k** or **top-p**. Training actually shapes the logits that feed this fixed machinery.

C

**Softmax** makes probabilities; **sampling** draws one, with **temperature** controlling variety.

## 9. Prefill and Decode

A

The first **forward pass** processes the whole prompt together. This is **prefill**. Each later pass handles one new token. This is **decode**. The model reuses cached keys and values, so only the newcomer asks attention questions. Earlier tokens answer from the cache. That is why the first token takes longer and later tokens stream.

B

If we built this ourselves, we would process every prompt token together once and save each layer's keys and values in a **key-value cache**. That first pass would be **prefill**. During **decode**, we would send only each new token through the model. Training actually shapes the lenses that produce useful keys and values; caching is fixed engineering that avoids repeating their computation.

C

**Prefill** reads the prompt together; **decode** handles one new token using cached history.

## 10. Where the Weights Come From

A

Every table, lens and drawer is made of learned numbers called **weights**. **Training** starts them at random. The model guesses the next token, measures its error, then nudges every weight towards a better guess. It repeats this over trillions of examples. Nobody writes the negation head. After training, the weights freeze. Chatting uses forward passes only.

B

If we built this ourselves, we would hand-set token points, attention lenses and drawer rules for grammar, negation and known facts. The result would be brittle and tiny. Real **training** starts every **weight** as a random number. Across trillions of examples, guess, check and nudge actually build the useful structure we would have tried to write.

C

**Training** is guess, check and nudge until random **weights** become a model.
