"""Train the Fashion-MNIST CNN of Zee et al. (TMLR 2023, Section 4.1) with BP or EKDAA through the upstream zFlow library.

One process per model: the upstream classes keep model state in class-level lists.
Writes one JSON result file and refuses to overwrite it.
"""
import argparse
import gzip
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH = os.path.dirname(os.path.dirname(ROOT))
UPSTREAM = os.path.join(RESEARCH, "cache", "EKDAA-Release")
DATA = os.path.join(RESEARCH, "cache", "datasets", "fashion-mnist")
UPSTREAM_COMMIT = "9d02211a97f111920983290bba756b8084988ed7"

DATA_SHA256 = {
    "train-images-idx3-ubyte.gz": "3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84",
    "train-labels-idx1-ubyte.gz": "a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845",
    "t10k-images-idx3-ubyte.gz": "346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073",
    "t10k-labels-idx1-ubyte.gz": "67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5",
}

BATCH = 50
TRAIN_N = 10000
DEV_START, DEV_END = 55000, 60000


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_idx(name):
    path = os.path.join(DATA, name)
    if sha256(path) != DATA_SHA256[name]:
        raise SystemExit(f"checksum mismatch: {name}")
    with gzip.open(path, "rb") as f:
        raw = f.read()
    if "images" in name:
        return np.frombuffer(raw, np.uint8, offset=16).reshape(-1, 28, 28)
    return np.frombuffer(raw, np.uint8, offset=8)


def load_split(split):
    """split 'dev': train on train[0:10000], score on train[55000:60000]. split 'test': score on the 10,000 test images."""
    x = read_idx("train-images-idx3-ubyte.gz")
    y = read_idx("train-labels-idx1-ubyte.gz")
    train_x, train_y = x[:TRAIN_N], y[:TRAIN_N]
    if split == "dev":
        eval_x, eval_y = x[DEV_START:DEV_END], y[DEV_START:DEV_END]
    elif split == "test":
        eval_x, eval_y = read_idx("t10k-images-idx3-ubyte.gz"), read_idx("t10k-labels-idx1-ubyte.gz")
    else:
        raise SystemExit(f"unknown split {split}")
    prep = lambda a: (a.astype(np.float32) / 255.0 - 0.5)[..., None]
    return prep(train_x), train_y.astype(np.int64), prep(eval_x), eval_y.astype(np.int64)


def build(rule, gamma, e_init="tied"):
    sys.path.insert(0, UPSTREAM)
    from library.FNN import FNN
    from library.learning_mechs import Learning_Mechs
    model = FNN("fmnist", 0)
    model.add_input(input_shape=(BATCH, 28, 28, 1))
    for i, filters in enumerate((32, 64, 128)):
        model.add_conv(filters=filters, filter_size=3, activation="tanh", w_init="glorot_uniform",
                       use_bias=False, b_init="glorot_uniform", dropout=0.0)
        if i < 2:
            model.add_maxpool(kernel=2, stride=2)
    model.flatten()
    model.add_fc(nodes=128, activation="tanh", w_init="glorot_uniform", use_bias=False, b_init="glorot_uniform", dropout=0.0)
    model.add_fc(nodes=10, activation="softmax", w_init="glorot_uniform", use_bias=False, b_init="glorot_uniform", dropout=0.0)
    model.build(learning_mechanism=Learning_Mechs.EKDAA() if rule == "ekdaa" else Learning_Mechs.BP())
    if rule == "ekdaa":
        model.set_gamma(gamma)
        if e_init == "independent":
            untie_error_kernels(model)
    return model


def untie_error_kernels(model):
    """The released code sets each E to the transpose of its forward weight; Section 4.1 says E is drawn by Glorot uniform. Redraw E independently."""
    import tensorflow as tf
    internal = model.get_model()
    for w, e in zip(internal.weights, internal.E):
        if float(np.linalg.norm(w.numpy())) == 0.0:
            continue
        fresh = tf.initializers.GlorotUniform()(shape=w.shape, dtype=tf.float32)
        e.assign(tf.transpose(fresh))


def alignment(model):
    """Mean cosine between each learned error kernel E and the transpose of its forward weight (EKDAA only)."""
    internal = model.get_model()
    cosines = []
    for w, e in zip(internal.weights, internal.E):
        wt = np.transpose(w.numpy()).ravel()
        ev = e.numpy().ravel()
        denom = np.linalg.norm(wt) * np.linalg.norm(ev)
        if wt.shape != ev.shape or denom == 0.0:
            continue
        cosines.append(float(np.dot(wt, ev) / denom))
    return cosines


def train(rule, gamma, seed, epochs, split, lr, momentum, e_init="tied"):
    import tensorflow as tf
    np.random.seed(seed)
    tf.random.set_seed(seed)
    train_x, train_y, eval_x, eval_y = load_split(split)
    model = build(rule, gamma, e_init)
    # legacy SGD: upstream update() applies three variable sets through one optimizer, which the Keras 3 and new Keras 2 optimizers reject
    model.set_optimizer(opt=tf.keras.optimizers.legacy.SGD(learning_rate=lr, momentum=momentum))
    rng = np.random.default_rng(seed)
    history = []
    t0 = time.time()
    for epoch in range(epochs):
        order = rng.permutation(len(train_x))
        for b in range(len(train_x) // BATCH):
            idx = order[b * BATCH:(b + 1) * BATCH]
            one_hot = tf.one_hot(train_y[idx], 10)
            model.forward(data=train_x[idx], is_training=True)
            model.backward(data=None, labels=one_hot)
            model.update()
        row = {"epoch": epoch + 1, "seconds": round(time.time() - t0, 1),
               "eval_acc": float(model.infer(data=eval_x, labels=eval_y, batch_size=BATCH))}
        if rule == "ekdaa":
            row["alignment"] = alignment(model)
        history.append(row)
        print(json.dumps(row), flush=True)
    train_acc = float(model.infer(data=train_x, labels=train_y, batch_size=BATCH))
    predictions = []
    internal = model.get_model()
    for b in range(len(eval_x) // BATCH):
        model.forward(data=eval_x[b * BATCH:(b + 1) * BATCH], is_training=False)
        predictions.extend(np.argmax(internal.z[-1].numpy(), axis=1).tolist())
    correct = [int(p == t) for p, t in zip(predictions, eval_y.tolist())]
    return {"rule": rule, "gamma": gamma if rule == "ekdaa" else None,
            "e_init": e_init if rule == "ekdaa" else None, "seed": seed, "epochs": epochs,
            "split": split, "lr": lr, "momentum": momentum, "batch": BATCH, "train_n": TRAIN_N,
            "eval_n": len(eval_y), "train_acc": train_acc, "eval_acc": history[-1]["eval_acc"],
            "eval_correct": correct, "history": history, "upstream_commit": UPSTREAM_COMMIT,
            "seconds": round(time.time() - t0, 1)}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--rule", choices=["bp", "ekdaa"], required=True)
    p.add_argument("--gamma", type=float, default=0.1)
    p.add_argument("--e-init", choices=["tied", "independent"], default="tied")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--split", choices=["dev", "test"], default="dev")
    p.add_argument("--lr", type=float, default=5e-4)
    p.add_argument("--momentum", type=float, default=0.9)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if os.path.exists(a.out):
        raise SystemExit(f"refusing to overwrite {a.out}")
    result = train(a.rule, a.gamma, a.seed, a.epochs, a.split, a.lr, a.momentum, a.e_init)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "x") as f:
        json.dump(result, f)


if __name__ == "__main__":
    main()
