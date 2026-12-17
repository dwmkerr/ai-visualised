# Pressure test: Transformer Architecture notes

Codex, model gpt-6-astra, 10 December 2026, reviewing `notes.md` and the understanding doc. Raw output, kept as the record. The notes doc carries the decisions taken from it.

1. Factual check.

The central correction is structural: layers contain attention heads. Several other passages turn useful teaching analogies into unsupported claims about what GPT-2 actually computes. Repeated versions of the same claim are grouped below.

- "Attention heads contain layers." Incorrect. Each GPT-2 transformer layer contains a multi-head attention sublayer and an MLP sublayer. Its twelve attention heads operate in parallel. A head in layer 3 has different weights from a head in layer 9. An MLP does contain two linear layers, but those are not additional transformer layers.

- "Training sets the attention head dimensions and layers." Incorrect for ordinary GPT-2 training. Layer count, head count, model width and MLP width are architectural choices made beforehand. GPT-2 small has twelve layers, twelve heads per layer, a residual width of 768, a head width of 64 and an MLP intermediate width of 3,072. Training learns the weights inside that structure. The tokenizer vocabulary is also fixed before language-model training, although its construction is a separate learning process.

- "GPT-2 has twelve layers", "a 7B model has 32", and "the largest models have around 100." The first needs "small"; the others are examples, not architectural rules. Parameter count does not determine layer count. Likewise, learned absolute position embeddings and tied input/output embeddings describe GPT-2, not every decoder-only transformer.

- The original paper's decoder is not directly interchangeable with GPT-2's stack. It includes encoder-decoder cross-attention, and its normalization arrangement differs. Use its visual vocabulary, but remove cross-attention and represent GPT-2's actual structure.

- The proposed sequence "initial forward pass, repeated feed forwards through the layers, softmax, attention and then generation" is wrong. A forward pass includes the entire stack. Within each GPT-2 layer, attention precedes the MLP; the vocabulary readout and output softmax come after the stack. Attention also has its own internal softmax, which serves a different purpose.

- "LayerNorm, scaling, head split and merge, dropout and bias ... keep numbers in range or make shapes compatible." This incorrectly groups different mechanisms. Normalization changes the representations used by subsequent computations; head merging combines learned contributions; dropout is training regularization; biases are learned offsets. These details can be omitted from an explicitly simplified overview, but that explanation for omitting them is inaccurate. GPT-2 also has a final LayerNorm before the vocabulary readout.

- "The point keeps 768 coordinates throughout." Correct for the residual state across GPT-2 small's transformer stack, not for every intermediate computation. Heads use 64-dimensional vectors, the MLP temporarily uses 3,072 activations, and the output has 50,257 logits. There is also one running vector per token, not one vector for the entire sentence.

- "Nothing is replaced", "the word is still in there ... plus everything the layers added", and "finer meaning is a more precise position." Residual addition does not guarantee information preservation or steadily increasing semantic precision. Updates can reinforce, cancel or suppress existing information, and need not be small. Keep the moving-point metaphor, but describe a changing working representation rather than an increasingly accurate GPS fix.

- The "galaxy of parameters" and the "space of meaning" are not the same object. An embedding row is learned parameters, but most model parameters describe transformations; contextual token states are changing activations. A drifting parameter galaxy must remain decorative, because the weights do not drift during ordinary inference.

- "The model cannot read letters", "common words are one token", and "rare words are split" are too absolute. The network consumes numeric representations, and GPT-2's vocabulary includes pieces corresponding to letters and bytes. Frequency influences BPE merges, but spelling, capitalization and preceding spaces also affect tokenization. After embedding lookup, the network operates on vectors, not merely row numbers.

- "`androids` becomes two tokens" is wrong in the chosen sentence. Standalone lowercase `androids` does split into two, but ` androids` splits into three: `" and"`, `"ro"`, `"ids"`. Initial `Androids` also splits into three: `"And"`, `"ro"`, `"ids"`. Consequently, the main prompt has seven tokens and the attention sentence has six, not five and four. The intended completion is the single token `" sheep"`; standalone `sheep` is two tokens.

- The vocabulary is not a dictionary of words ordered alphabetically or semantically. GPT-2 has 50,257 entries, including a special end-of-text token, with IDs starting at zero. Neighbouring IDs need not have related meanings. `_the` is acceptable only if the underscore is explicitly a display convention for a space, not a literal character.

- "Similar words sit near each other", "love and aimer land close together", and "hate sits across from love with the relationship inverted" cannot be presented as measured GPT-2 geometry. Related words sometimes have similar embeddings, but antonyms can also be close, and cross-language alignment is not guaranteed. `aimer` is not even one GPT-2 token in the supplied context. "Tokens are language-specific, concepts are not" is also too strong: vocabulary pieces can be shared across languages, and learned representations need not form a universal conceptual map.

- Adding position embeddings is correctly described, but "moves a little" and the shorter position arrow imply an unsupported magnitude relationship. Learned absolute position embeddings do not explicitly encode "one token back"; later computations must learn to exploit positional information. The two supplied reordered questions do contain the same token IDs, but arbitrary word rearrangements need not preserve tokenization.

- "Only earlier tokens", "only backwards" and arcs that only point left omit self-attention to the current position. GPT-2 permits attention to the current token and earlier tokens within its available context. The mask enforces this restriction; positional embeddings do not.

- "The model has readers like these", "each head asks one kind of question", and "roughly orthogonal concerns" overstate head specialization. Some heads have identifiable behaviours, including induction, but heads can support several behaviours, overlap or be redundant. Negation and pronoun heads are legitimate hand-built examples, not established components of this GPT-2 checkpoint. "Subduction head" is not a standard term here.

- The QKV labels are a hypothetical interpretation, not literal contents. Queries, keys and values are learned projections of the incoming token states, after normalization in GPT-2. Matching produces graded attention weights, not a single successful label match. In the first layer, `dream`'s query cannot already contain information from the preceding `not`; contextual information must first arrive through attention.

- The negation walk needs the right direction and update mechanism. `dream` can read an earlier `not`; `not` cannot look forward to discover `dream`. The head mixes values from permitted positions, including itself, rather than simply taking `not`'s value. Its 64-dimensional result contributes through the attention output projection to a 768-dimensional residual update. "Mark this action as denied" is a hand-designed interpretation of that contribution, not an observed GPT-2 instruction.

- "If key and value shared one vector ... the head could not select by one property and update by another" is too strong. Separate projections let matching and transmitted content be learned independently. Tying them would constrain the head, but an output projection could still transform the selected information into a different update.

- The pronoun example contains a causal error. In "Android kept sheep because it was electric", changing the later word to `lonely` cannot change the representation or attention pattern at `it`. Its entire visible prefix is identical. A later token can incorporate the adjective and information about the pronoun. The sentences are also suggestive rather than unambiguous tests of reference.

- The MLP is not a "weight of weights" or repeated attempts to make a token semantic. It applies learned transformations and a nonlinearity to each token's current state. The same MLP weights are used at every token position within a layer; different transformer layers have different MLP weights. Working separately on each position does not mean ignoring context already brought there by attention.

- "Rules that match fire, the rest stay shut" misrepresents GPT-2's GELU activation. Contributions vary smoothly and can be negative; there is no literal binary drawer-opening decision. All the intermediate units are evaluated. Drawers can illustrate weighted contributions, but should not look like a sparse database lookup.

- "This is where most knowledge lives", "there are more drawers because they store the knowledge", and "a neuron does not detect android" overclaim. MLPs are important sites for learned associations, but knowledge and computation are distributed across the network. The expansion supplies computational capacity, not a known number of fact compartments. Neurons can act as feature detectors; "verbs, not nouns" is a teaching preference, not a scientific distinction.

- "Early layers grammar, later layers meaning" is not safe as a general explanation. Different depths often show different tendencies, but grammar, semantics, position and prediction-related processing are distributed and overlapping. "Training arrives there because simple features are easier to learn first" additionally confuses learning over training time with processing through network depth. Later layers can build on earlier results; that is the defensible architectural claim.

- "One neuron serves several meanings, known as superposition" conflates related concepts. Polysemanticity describes a unit responding to multiple features. Superposition describes representing more features than available dimensions through overlapping directions. Larger models can also use superposition. Calling reduced superposition "a large part of why bigger models perform better" is unsupported; capacity, data, compute and training quality all matter.

- "GPT-2 reuses the same embedding table" is correct. Its vocabulary readout uses the token embedding weights in the opposite matrix orientation, after final normalization. But "runs embedding backwards" suggests an inverse operation, which it is not. The readout predicts the next token; it does not recover the input token.

- "How sheep-like the point is" risks confusing next-token compatibility with semantic similarity to the current word. A logit is a raw prediction score for a vocabulary token. Strings do not literally reappear inside the network at unembedding; the system maps the chosen token ID to text afterward. Positive and negative logits, and the importance of score differences, are correctly described. Use "probabilities" rather than "odds", which has a different technical meaning.

- "By default, the model samples rather than taking the highest score" is not an architectural fact. The model supplies scores; the decoding procedure can sample, choose the maximum, or use another strategy. State that this walkthrough uses sampling. Otherwise readers may mistake a generation setting for a property of transformers.

- Temperature before softmax is correct. Zero temperature normally selects a separate greedy-decoding path; it is not an ordinary temperature calculation and does not guarantee identical results from every serving system. Lower temperature favours high-scoring tokens, not necessarily "safer" ones. Top-k and top-p restrict candidates and renormalize their probabilities; neither directly controls factual accuracy.

- The prefill/decode account is broadly correct for standard cached inference, but needs precise timing. Prefill processes the prompt and supplies the prediction for the first generated token. The next pass ingests that generated token to predict the following one. Each layer reuses its own cached keys and values; the earlier tokens' queries need not be recomputed.

- "The whole thing runs again" and a repeat loop confined to Output can both mislead. Each new token still goes through embedding and every transformer layer, using the cache instead of recomputing the full prefix. "Its 144 questions" are spread across twelve sequential layers, not asked simultaneously. Autoregressive generation makes streaming possible; caching makes it more efficient. "The first word takes longest" is a common latency pattern, not a guarantee.

- "Every part that holds numbers" is not a map of trainable weights. Vocabulary scores, attention weights and token states are activations, not persistent parameters. Conversely, normalization scales and biases are trainable parameters too. GPT-2's tied embedding/readout table must be counted once. "All numbers start random" is false: biases commonly start at zero and normalization scales at one.

- "Guess, check, nudge every number" needs one important correction: training evaluates the probability assigned to the actual next token, rather than sampling a guess and merely checking whether it matches. Backpropagation supplies gradients for an optimizer; this is not random trial nudging. Not every parameter necessarily changes on every update, and an update need not improve every example. "Trillions of times" should refer to training tokens where appropriate, not trillions of optimizer updates.

- "Nobody wrote the negation head. Training kept it because it helped" implies selection among proposed heads. In ordinary GPT-2 training, the heads already exist structurally and their weights change. No identified negation head has been demonstrated here. Frozen weights during ordinary inference is correct; changing context and caches must not be confused with changing weights.

- The semantics-versus-knowledge distinction is not clean. Both examples draw on learned language patterns and associations. Seeing the book does not establish that GPT-2 assigns most probability to `" sheep"`, and the negated sentence does not isolate semantics. Any displayed probabilities or claimed head behaviours need measurements from the named checkpoint, or explicit labels saying they are illustrative.

2. Visual choices.

Stage 1: Choose A, with a structural correction. It supplies the three-part overview Dave wants without making the first screen a glossary. The Transformer block must place attention followed by feed-forward inside a layer, rather than using head columns and feed-forward lines as competing representations of depth.

Stage 2: Choose A. The chips and visible vocabulary rows explain both the text pieces and their otherwise arbitrary numbers. It must show the actual three-piece split of `" androids"`, preserve leading spaces, and use real IDs and neighbours rather than invented dictionary ordering.

Stage 3: Choose A. Tip-to-tail addition makes the position operation visible and preserves the arrow intuition. Label it a schematic 3D view of a 768-dimensional state, and avoid implying that position vectors are necessarily shorter or occupy a separate semantic axis.

Stage 4: Choose B. The worked example gives the reader a reason for queries, keys and values before introducing a dense attention diagram. It must visibly be a hand-built example with a weighted mixture of values, rather than a claimed GPT-2 negation detector that selects exactly one word.

Stage 5: Choose A. The drawers explain conditional contributions more effectively than an unexplained fan or a comparison between lanes. Their contributions must vary in strength, including possible negative contributions, rather than depict literal rules that either fire or stay shut.

Stage 6: Choose B. An unrolled stack makes sequential depth and separate layers unmistakable while allowing one token state to remain highlighted. Its snapshots must show changing representations without assigning a guaranteed linguistic milestone to each row.

Stage 7: Choose A. It connects the final state, vocabulary scores, probabilities and selected token; C alone omits too much of that process. The return cue must send the selected token through the model again; add a small prefill/decode strip below it and put temperature in the detail view.

Stage 8: Choose C. Separating architecture choices from learned parameters directly resolves the most consequential training misconception. It must classify only persistent learned parameters as weights, count the tied table once, and pair the comparison with a small predict, score, update animation so learning itself remains visible.

3. A better heads-versus-layers drawing.

Draw twelve horizontal transformer-layer bands stacked vertically. Within each band, draw an attention box containing twelve short columns side by side, followed along the computation path by an MLP box. Every head column ends at its layer boundary. Label representative columns "Layer 1, head 1" and "Layer 2, head 1" so repeated horizontal placement cannot imply the same head continuing upward.

Run a highlighted token-state path through the stack, with residual additions after attention and after the MLP. Other token paths can remain faint. Expand one layer to show that all its heads read the same incoming states and that their outputs combine before updating the highlighted point. Put normalization on this expanded view.

Beside that layer, place three cards labelled "Jobs we might design by hand": negation, pronoun reference, and induction. Illustrate induction specifically as "on seeing A again, retrieve the B that followed an earlier A". Connect the cards to example heads within the expanded layer, with an explicit "hypothetical roles" label. Explain that real behaviours can involve several heads and layers; induction itself often depends on such a circuit.

Do not run a "negation" column through all twelve layers. That would turn a teaching category into a nonexistent architectural component.

4. Rewritten copy.

Stage 4:

**Attention** lets each token use information from itself and earlier tokens. If we built it by hand, we might give one **head** a negation job. In "Androids do not dream", "dream" asks whether the action is denied: its **query**. It compares that query with tokens' **keys**; "not" offers a useful match. The head mixes their **values**, helping nudge "dream"'s point. A **mask** blocks future tokens. GPT-2 small runs twelve heads side by side within each layer. Training adjusts initially random weights to improve predictions. Real heads can serve several roles; this named head is an illustration.

Stage 6:

If we built this by hand, we might first combine word pieces, then use those results to work out relationships. Later steps can build on earlier work.

One **layer** contains attention followed by feed-forward. Each adds an update to a running token state, the **residual stream**. GPT-2 small has twelve layers, each with its own weights. Follow one point: successive layers nudge it, still using 768 numbers. Updates can add, revise or suppress information. Training learns what each layer contributes; grammar and meaning are spread across the stack. Layer count, head count and width are **hyperparameters**, chosen before training.

5. Answers to the six open questions.

Question 1. Layers contain heads. Draw separate rows of parallel heads inside successive layers, with the hand-designed roles presented as illustrative cards beside one expanded layer. Continuous columns across the stack would imply persistent head identities or shared weights that GPT-2 does not have.

Question 2. Say it in both places, with different jobs. Stage 6 needs one sentence establishing that layer count, head count and width are chosen beforehand. Stage 8 should make the contrast visible: the architecture supplies the structure, and training adjusts its parameters.

Question 3. Keep the two sentences. The title fragment supplies an intuitive completion task, while "Androids do not dream" gives a compact attention example with the negator before the verb. Mark the switch explicitly, retain the real token boundaries, and do not claim either example cleanly isolates knowledge or semantics.

Question 4. I verified these with GPT-2's tokenizer. The prompt is `5211 "Do"`, `290 " and"`, `305 "ro"`, `2340 "ids"`, `4320 " dream"`, `286 " of"`, `5186 " electric"`; the intended next token is `15900 " sheep"`. The attention sentence is `1870 "And"`, `305 "ro"`, `2340 "ids"`, `466 " do"`, `407 " not"`, `4320 " dream"`. Keep the 50,257-entry vocabulary because every other number uses GPT-2 small.

Question 5. No, the grammar-to-meaning progression is not safe as the page's explanatory ladder. Say that later layers can combine information assembled earlier, while training distributes overlapping functions across the stack. Move superposition to the neural-net page, where it can be distinguished from polysemanticity and discussed without claiming it explains model scaling.

Question 6. Yes, 1A is recognizable enough as an explicitly simplified overview, provided its nesting and computation order are correct. Residual paths and normalization can appear when a layer expands; the generation loop can wait until stage 7. Dave must allow named previews of components here, because a recognizable architectural overview and a strict prohibition on showing anything before explaining it cannot both hold.
