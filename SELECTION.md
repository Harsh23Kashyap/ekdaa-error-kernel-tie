# Paper selection

Checked 2026-12-02. Speed-first shortlist of 2 candidates, taken in order; the first that passed the feasibility gate was chosen. Candidates came from the professor's OpenAlex works list (author A5022590472), filtered for an open PDF and a plausible CPU-sized experiment. No paper was named or offered by the professor.

Gate: authorship verified on the PDF; open access; released code with a license file; public data with a license; primary experiment on a CPU-only Apple laptop with free pip tools in about 15 minutes per run (30 minutes with the clean rerun), estimated conservatively; a scale where the effect still shows.

## Candidate 1: A Scalable Tool for Measuring Manner and Result Verbs in Developmental Language Research

- Venue and year: Workshop on Cognitive Development and Language (CDL), ACL Anthology 2026.cdl-1.16, 2026.
- Authors: Divyesh Pratap Singh, Dakshesh Gusain, Federica Bulgarelli, Alison Eisel Hendricks, John Beavers, Nathan M. Beers, Ifeoma Nwogu. Nwogu is last author, affiliation University at Buffalo on the PDF.
- Open access: https://aclanthology.org/2026.cdl-1.16.pdf
- Code: none released. The paper states "We will publicly release our code and anno[tations]" and gives no URL (12-page PDF, searched for URLs: 0 found).
- Data: MASC and InterCorp sentences annotated by large language models; the annotations are not released.
- Gate: authorship pass; access pass; artifact FAIL (no code, no released annotations); data FAIL; compute not assessed.
- Result: fails the gate. Not scored.

## Candidate 2: A Robust Backpropagation-Free Framework for Images (EKDAA)

- Venue and year: Transactions on Machine Learning Research, 2023 (OpenReview leqr0vQzeN); arXiv 2206.01820v2, 5 Nov 2023.
- Authors: Timothy Zee (Rochester Institute of Technology), Alexander G. Ororbia (Rochester Institute of Technology), Ankur Mali (University of South Florida), Ifeoma Nwogu (University at Buffalo, SUNY). Nwogu is last author. Affiliations read from the PDF and matched against OpenAlex.
- Open access: https://arxiv.org/pdf/2206.01820v2
- Code: https://github.com/tzee/EKDAA-Release, commit 9d02211a97f111920983290bba756b8084988ed7 (2023-10-31). LICENSE.md read: MIT License, copyright 2023 Timothy Zee, Alexander Ororbia, Ankur Mali.
- Data: Fashion-MNIST, MIT License (LICENSE read at github.com/zalandoresearch/fashion-mnist), loaded through keras.datasets. No people imagery, so the ethics check for faces and behaviour does not apply.
- Compute fit: pure Python on TensorFlow in eager mode plus numpy, scipy, opencv-python, imutils and pillow, all pip wheels. No compile step. The paper's Table 1 reports 96.39 +/- 9.16 seconds per 1000 EKDAA updates on a Tesla P4 GPU for the Fashion-MNIST model. The Fashion-MNIST model is 3 conv layers (32, 64, 128 filters, 3x3), one 128-unit dense layer and 10 outputs.
- Scale: the paper trains 50 epochs on 60,000 images for 10 trials. A reduced run (for example 10,000 training images, 3 epochs, batch 50, so 600 updates per model, EKDAA and BP) is estimated at 2 to 8 minutes per model on CPU; this is an estimate, not a timing. The effect to check (EKDAA test accuracy near BP on Fashion-MNIST: 90.01 +/- 0.11 vs 89.97 +/- 0.14 in Table 2) should show at a few epochs because Figure 3 shows both curves near their plateau within the first 10 epochs.
- Risks: the code targets TensorFlow 2.1.0 and uses tf.compat.v1 conv2d backprop ops that a current TensorFlow may warn on; model state is held in class-level lists, so building BP and EKDAA in one process may share state; forward and backward wrap everything in a bare except.
- Gate: authorship pass; access pass; artifact pass (MIT); data pass (MIT, public); compute fit pass (estimated); scale pass.
- Substance scores (reviewer judgement): scientific value 20/30 (a local learning rule for conv layers that avoids weight transport); centrality 18/25 (last-author paper, but outside her main affective computing line); headroom 14/20 (Table 2 reports no per-trial seeds and EKDAA's tuning range was wider than BP's, so a matched-budget comparison is open); scale invariance 11/15 (the claim is relative to BP at the same architecture, which a smaller run can test); application and fit 6/10. Total 69/100.

## Chosen paper

Chosen paper: A Robust Backpropagation-Free Framework for Images (Zee, Ororbia, Mali, Nwogu; TMLR 2023; arXiv 2206.01820v2). It is the first of the 2 shortlisted candidates that passes the gate: MIT code installable with pip, MIT public data, and a primary experiment (EKDAA vs BP test accuracy on Fashion-MNIST) that fits a reduced CPU run. Candidate 1 failed on artifact and data.
