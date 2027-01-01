"""Loaders for the public datasets. Set DATA to the folder made by fetch_data.sh."""
import gzip, os, pathlib, numpy as np, pandas as pd
D = pathlib.Path(os.environ.get("DATA", "data"))
def adult():
    c = "age workclass fnlwgt education education_num marital occupation relationship race sex gain loss hours country income".split()
    d = pd.read_csv(D / "adult.csv", names=c, skipinitialspace=True, na_values="?").drop(columns="fnlwgt"); return d.drop(columns="income"), (d.income == ">50K").astype(int)
def housing():
    z = np.load(D / "housing.npz"); return z["x"].astype(float), z["y"].astype(float) / 1e5
def fraud(): d = pd.read_csv(D / "creditcard.csv"); return d.drop(columns="Class"), d.Class.values
def jena(): return pd.read_csv(D / "jena.zip", parse_dates=["Date Time"], date_format="%d.%m.%Y %H:%M:%S", index_col=0)["T (degC)"]
def mnist(): z = np.load(D / "mnist.npz"); return [z[k] for k in ("x_train", "y_train", "x_test", "y_test")]
def fashion():
    r = lambda f, o: np.frombuffer(gzip.open(D / f"fm-{f}.gz").read(), np.uint8, offset=o)
    return r("train-images-idx3", 16).reshape(-1, 28, 28), r("train-labels-idx1", 8), r("t10k-images-idx3", 16).reshape(-1, 28, 28), r("t10k-labels-idx1", 8)
