# References: Understanding Neural Nets

Gathered for a future page, "Understanding Neural Nets". One line per source on what to take from it. Sources marked "page" shape the explainer itself; "footnote" ones are for the detailed notes or the references list on the page.

## Foundations

- 3Blue1Brown, Neural Networks series, chapters 1 to 4 (2017). https://www.3blue1brown.com/topics/neural-networks
  Page. The visual language for a neuron as a weighted sum plus a squash, layers as successive transformations, and gradient descent as rolling downhill. Chapter 1 is the model for how to introduce a neuron without equations.
- Michael Nielsen, Neural Networks and Deep Learning (2015). http://neuralnetworksanddeeplearning.com/
  Footnote. The free textbook. Chapter 1 builds a digit classifier from scratch; chapter 4 is the visual proof that a network can approximate any function.
- Andrej Karpathy, Neural Networks: Zero to Hero, lecture 1, micrograd (2022). https://karpathy.ai/zero-to-hero.html
  Footnote. Backpropagation built by hand in a hundred lines. The reference for "where the weights come from" when a reader wants to see the mechanism.
- Dan Hendrycks and Kevin Gimpel, Gaussian Error Linear Units (2016). https://arxiv.org/abs/1606.08415
  Footnote only. The GELU paper. Cite it, do not explain it. The page says "a squash that lets small negatives through" and moves on.

## What a neuron is

- Nick Cammarata, Goodfire, Neural Networks Are Already Clean (October 2026). https://already-clean.goodfire.com/
  Page. Two ideas to take. First, neurons are better read as verbs than nouns: a neuron's job "isn't to name what's in the input but to draw a distinction downstream neurons can use". Second, neurons as control flow: "less about what it sees than about what it does to the flow coming in, and often its job is to gate a region of the network". The 4e:55 cat-and-car neuron reinterpreted as a V-versus-O distinction is the worked example, with the author's own October 30 footnote that "V-shape neuron" was an overcompression.
- Chris Olah et al, Zoom In: An Introduction to Circuits (Distill, 2020). https://distill.pub/2020/circuits/zoom-in/
  Page. Where 4e:55 was first shown as a cat-and-car neuron, and where the car neuron built from wheel and window detectors appears. The origin of "circuits" as the unit of study.
- Nick Cammarata et al, Curve Detectors (Distill, 2020). https://distill.pub/2020/circuits/curve-detectors/
  Footnote. The cleanest example of a family of neurons doing one understandable thing, each tuned to an orientation.
- Chris Olah et al, Feature Visualization (Distill, 2017). https://distill.pub/2017/feature-visualization/
  Footnote. How the pictures of "what a neuron likes" are made. Needed to read any of the above honestly.
- Nelson Elhage et al, Toy Models of Superposition (Anthropic, 2022). https://transformer-circuits.pub/2022/toy_model/index.html
  Footnote. The case that networks pack more features than they have neurons, which is the position Already Clean argues against. Keep both so the page can say the question is open.
- Trenton Bricken et al, Towards Monosemanticity (Anthropic, 2023). https://transformer-circuits.pub/2023/monosemantic-features/index.html
  Footnote. Sparse autoencoders as a way to pull cleaner features out of a layer. Already Clean notes an SAE still splits 4e:55 into a cat feature and a car feature.
- Why Clean Neurons Are Not Enough (LessWrong, October 2026). https://www.lesswrong.com/posts/rfnjfHCdKJTGgLP8L/why-clean-neurons-are-not-enough
  Footnote. The rebuttal: even if neurons are individually clean, that may not make the network easier to understand. One sentence on the page: the debate is live.

## Neurons inside a transformer

- Nelson Elhage et al, A Mathematical Framework for Transformer Circuits (Anthropic, 2021). https://transformer-circuits.pub/2021/framework/index.html
  Footnote. The residual stream picture: every layer reads from and writes to one shared vector per token. Also the source for thinking of attention heads as separable units.
- Catherine Olsson et al, In-context Learning and Induction Heads (Anthropic, 2022). https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html
  Footnote. Induction heads: copy what followed last time. Two heads in two layers cooperating. Cited from the transformer page's attention stage as well.
- Mor Geva et al, Transformer Feed-Forward Layers Are Key-Value Memories (2021). https://arxiv.org/abs/2012.14913
  Page. The clearest account of what the feed-forward block does: each neuron matches a pattern in the input (key) and, when it fires, adds a stored vector (value) to the residual stream. This is the bridge between "neuron" and "where the model's knowledge lives".

## Open questions for the page

- Introduce a neuron as a gate or a distinction, not as a detector for a thing. Already Clean and the key-value memories paper both support this, from opposite directions.
- Decide how much of the superposition debate to show. Proposal: one paragraph, two citations, no verdict.
- The transformer page's feed-forward stage should say only "a few thousand small units, each matching a pattern and nudging the vector when it fires", and link here.
