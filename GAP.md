# Gap analysis

Paper: Zee, Ororbia, Mali, Nwogu, "A Robust Backpropagation-Free Framework for Images", TMLR 2023 (arXiv 2206.01820v2). Read at express depth (pages 1 to 10 in full, 11 to 15 skimmed).

## Demonstrated

- EKDAA trains a convolutional network without weight transport: each layer gets a local target from learned error kernels E, and E is updated as gamma times the transpose of the filter update (code default gamma 0.1, beta 0.9).
- On Fashion-MNIST (3 conv layers of 32, 64 and 128 filters, a 128-unit dense layer, 10 outputs; 50 epochs; 60,000 training images; 10 trials), Table 2 reports test accuracy 90.01 +/- 0.11 for EKDAA and 89.97 +/- 0.14 for BP. On CIFAR-10 and SVHN, EKDAA trails BP (63.38 vs 71.08 and 82.27 vs 88.52 test accuracy).
- Assumptions: tanh activations, SGD with momentum 0.9, learning rate 5e-4, batch 50, dropout 0.1 on conv and 0.3 on dense layers (Section 4.1, Table 5); seeds taken from system time, so trials are not reproducible one for one.

## Reproducible here

- The released library (MIT, commit 9d02211) runs on CPU with TensorFlow 2.15.1 and the legacy SGD optimizer (TensorFlow 2.16.2 with Keras 3 failed: the upstream update applies three variable sets through one optimizer instance, which Keras 3 rejects). The repo has no Fashion-MNIST script, so a driver was written from Section 4.1.
- A reduced run fits the budget: 10,000 training images, 5 epochs, batch 50 (1,000 updates per model, about 5 seconds per epoch on this laptop in the preflight), scored on a held-out slice of 5,000 training images (indices 55,000 to 59,999). The 10,000-image test set is kept unseen until after the seal.
- Dropout is set to 0 in our runs: the upstream BP code multiplies the weight tensor itself by the dropout mask and keeps the result, which is not the dropout the paper describes, and it calls `tf.keras.backend.random_binomial`, which may not exist in Keras 3.

## Weakness

- The released code initializes every error kernel as the exact transpose of its forward weight (`self.E.append(tf.Variable(tf.transpose(weights)))` in `library/EKDAA_model.py`, `add_weights`), while Section 4.1 says the error kernels were "randomly initialized with the Glorot uniform weight initialization scheme". Because the E update is gamma times the transposed W update, a tied start keeps E close to W transpose for the whole run: in a one-epoch preflight (10,000 images, seed 0) the cosine between E and W transpose stayed between 0.96 and 1.00 on all 5 weighted layers. That is weight transport at initialization, the thing the method is meant to avoid, and the paper's numbers may depend on it.
- The paper does not separate the two ingredients of EKDAA: local targets through error kernels, and learning those kernels. With gamma 0 the kernels stay at their random initial values, which makes the method a feedback-alignment variant. Table 2 lists FA and DFA from other implementations, not EKDAA with frozen kernels, so the contribution of kernel learning on the same code is not measured.
- The Fashion-MNIST gap to BP (0.04 points) is smaller than either standard deviation, and EKDAA was tuned over a wider range than BP (Section 4.1).
- Seeds are not recorded, and trials are not paired.

## Prior work

- Feedback alignment (Lillicrap et al., 2016) and direct feedback alignment (Nokland, 2016) use fixed random feedback; the paper compares against both from separate implementations in Table 2.
- LRA-E (Ororbia and Mali, 2019) is the dense-layer form EKDAA reduces to (Algorithm 2 in the paper).
- Not searched at quick depth: whether later work ran EKDAA with frozen error kernels.

## Outcomes

- Useful: a paired comparison at matched seeds shows whether learned error kernels (gamma 0.1) beat frozen kernels (gamma 0) on Fashion-MNIST, with the alignment between E and the transposed forward weights measured alongside.
- Tie: the accuracy difference falls inside the equivalence margin set in PROTOCOL.md; kernel learning would then not be needed at this scale.
- Failure: the baseline ordering (EKDAA near BP) does not reproduce on the development slice, or the code fails silently (the upstream wraps forward and backward in bare `except` blocks that print and exit).
