# Understanding so far: Transformer Architecture

Dave's working understanding after reading Bycroft, Transformer Explainer, Alammar and the Already Clean essay, as discussed from 3 to 7 December 2026. This is the source of truth for the walkthrough copy. Each section contains the current understanding followed by short teaching fragments for the page.

## The architecture we use

The boxes in the light diagram, from top to bottom:

1. Input text
2. Tokeniser
3. Token embedding (+) Position embedding
4. Transformer block, repeated N times, each containing self-attention with its residual add, followed by feed-forward with its residual add
5. LM head (unembedding)
6. Softmax
7. Sample, then append and loop

LayerNorm, scaling inside attention, the head split and merge, dropout and bias terms stay outside the main picture. They can appear in a detail toggle or footnotes. They keep numbers in range or make shapes compatible, but add no concept that a non-specialist needs.

Every number on the page uses GPT-2 small as the reference model: 12 layers, 12 heads per layer, 768-number vectors, a 50,257-token vocabulary, a 1,024-slot context and 124M parameters.

## One picture for everything: a point that gets nudged

Every token is a point in a space of meaning. This is the galaxy from the What is an LLM page: love sits near adore and like, aimer sits near love despite being a different token, and hate sits across from love with the relationship inverted.

Every step of the model nudges the point. The model keeps the same point, with 768 coordinates at the start and 768 at the end. Finer meaning comes from a more precise position in the existing space, like a GPS fix. The model does not add another axis.

Fragments:

- A token is a point in a space of meaning. The model keeps the point and nudges it.
- Romantic love has a more precise address in the same space as love.

## Tokens

The model cannot read letters. A tokeniser cuts text into pieces from a fixed vocabulary of about 50,000 entries and gives each piece a number. Common words are one piece, rare words are split, and a leading space forms part of the piece.

Fragments:

- From here on, the model only sees numbers.
- `_the` and `the` are different entries. The space is significant.

## Embeddings and position

Each token number selects one row from a learned table with 50,257 rows and 768 columns. That row is the token's starting point in the space.

A second learned table has 1,024 rows and 768 columns, with one vector for each slot in the sentence. The position vector is added to the token vector. No coordinates are appended, so the addition shifts the point according to where the word sits.

"Do sheep dream of electric androids" and "Do androids dream of electric sheep" contain the same points with different shifts. Tokens are language-specific, but concepts are shared, so love and aimer land close together. Some grammar also travels with the meaning: petite amie carries gender as well as meaning.

Fragments:

- The model adds two learned vectors: what the word is and where it sits.
- The same words in a different order get different shifts.

## Self-attention

Up to this point, each point is alone. Attention lets tokens look at one another. Each token asks every earlier token a question. When the question matches, information flows back and nudges the asking token's point. The mask limits attention to earlier tokens. Position lets a question refer to "the token one back".

Follow dream through a negation head in "Androids do not dream":

- Dream's query: is this action denied?
- Keys: androids means "agent", do means "helper", and not means "denies a nearby action".
- The key for not matches.
- Not's value: mark the action as denied.
- That value is added to dream's point.

Query, key and value are separate because finding information and applying a change are different jobs. If key and value shared one vector, "easy to recognise as a negator" would also have to be the exact nudge. The head could not select a word by one property and update the current point by another.

A head is one set of three lenses in one layer. With 12 heads across 12 layers, GPT-2 small has 144 heads, each with its own lenses. The heads in a layer run side by side on the same input and ask different questions at the same time. This gives the layer breadth across roughly orthogonal concerns. Layers run sequentially, rereading points that earlier layers have already nudged and adding more nuance.

A head's question changes with the word it reads. The query comes from the word's current point viewed through that head's lens. One negation head can therefore handle not, never and hardly using different questions.

If we built the model by hand, we might wire a negation head, a pronoun head and a copy-what-followed-last-time head. Training produced heads like these from random numbers. Most of the 144 heads have no name.

Attention routes information between tokens. Most stored knowledge lives in the next step.

Fragments:

- Attention lets words look at earlier words.
- Each head asks one kind of question. Twelve heads ask twelve kinds at once.
- A head's question is the word's current meaning seen through the head's lens.
- Separate keys and values let the model find by one property and update by another.

## Feed-forward

Each point then passes alone through a bench of 3,072 drawers. Every drawer has a pattern on its label and holds a nudge. Drawers open according to how closely the point matches their labels and drop their nudges into the bag. The rest stay shut. This is the role of the activation function.

The bag is tipped back into the 768 numbers. There are more drawers than coordinates because the drawers store the knowledge. A drawer, or neuron, works like an action: it draws a distinction and routes information. It does not name a thing.

Fragments:

- Attention moves information between words. Feed-forward applies what the model knows to each word.
- Three thousand drawers, each with a rule: if the point looks like this, nudge it that way.
- Each neuron draws a distinction and routes a nudge.

## Layers and the residual stream

Attention followed by feed-forward forms one layer. GPT-2 small has 12 layers, a 7B model has 32, and the largest models have around 100.

Each layer adds its nudge to the same running point, called the residual stream. Early layers tend to handle local structure, grammar and word pieces. Later layers tend to handle meaning, relationships and context. We would build a model in this order by hand. Training tends to arrive there because simple features are easier to learn first, while complex features depend on them.

Layer count and width are hyperparameters set before training. They define the model's capacity budget. If the model is too small, it drops distinctions or makes one neuron serve several meanings, known as superposition. This is a large part of why bigger models perform better.

Fragments:

- Twelve rereads of the same sentence, each adding what the previous one made possible.
- Fewer layers and dimensions mean some meanings get dropped and others share space.

## Unembedding and logits

After the final layer, the last token has one point. The LM head compares that point with one row for every token in the 50,257-token vocabulary. It produces a score for each token: how bank-like or sheep-like the point is. Each score is called a logit.

This runs the embedding process backwards. GPT-2 reuses the same table for both operations. Words appear again for the first time since tokenisation. Logits can have any size and can be positive or negative. Only the gaps between them matter.

Fragments:

- One raw score for every word the model knows. Softmax turns them into odds.
- The same table that turned words into points now turns a point back into words.

## Softmax and sampling

Softmax turns the scores into probabilities that add up to 100%. Large scores dominate. By default, the model draws from this weighted distribution instead of always selecting the highest-scoring token. This is sampling.

Temperature adjusts the scores before softmax. A low temperature sharpens the distribution, a high temperature flattens it, and zero produces the same answer every time. Top-k and top-p limit the tail of the distribution. On this page, they represent the trade-off between predictability and diversity.

Fragments:

- Softmax produces a list of probabilities. The model draws one token.
- Lower temperature favours safer words. Higher temperature favours surprising ones.

## Prefill and decode

One trip through the model is a forward pass. The first pass processes the whole prompt together. This is prefill. Each later pass processes one new token and reuses the cached keys and values from earlier tokens. This is decode.

The new token asks its 144 questions of everything before it. The earlier tokens only answer. This is why the first word takes longest and the rest stream.

Fragments:

- The prompt goes through once, together. Every later word goes through alone.
- Earlier words only answer. They asked their questions when they were newest.

## Where the weights come from

Every table, lens and drawer consists of numbers, with billions across the full model. Training starts them at random. The model guesses the next token, measures how wrong the guess was, and nudges every number towards a better answer. It repeats this process trillions of times.

After training, the weights are frozen. Chatting uses forward passes only.

Fragments:

- Training repeatedly adjusts the weights to improve the next-token guess.
- Nobody wrote the negation head. Training kept it because it helped.

## Semantics versus knowledge

Semantics covers concepts and relationships: negation, who did what to whom, and which noun "it" refers to. Knowledge describes which text is statistically likely.

"Do androids dream of electric ___" tests knowledge. A model that has seen the book places most of the probability on sheep. "Androids do not dream of ___" tests semantics because the structure still works without knowledge of the book. Check this using GPT-2 small's softmax.

## Example sentences

Family from Do Androids Dream of Electric Sheep:

- Do androids dream of electric ___ (knowledge, confident completion)
- Androids do not dream (negation)
- Do sheep dream of electric androids (roles flip, same tokens)
- Android kept sheep because it was electric, swap electric for lonely and "it" moves from sheep to android (pronoun)

## Open items

- Raise an issue to explain layers, heads and query/key/value more clearly, with a worked diagram for Dave's own learning.
- Dave needs to choose the running sentence for the whole page: the android family or "I paid the money into the".
- Decide whether temperature belongs on the main stage or in a detail toggle after seeing it.

## Galaxy ideas to keep (not for the first version)

- Parallel universes. A word sits in more than one neighbourhood at once, and the galaxy can show that by switching dimension: `robot` lives on the artificial arm, but flip to a parallel view and it sits in the land of Czech, next to Karel Capek, whose 1920 play R.U.R. coined the word from robota, forced labour. One point, several universes, same model. A later stage or a toggle can fade one universe out and another in.
