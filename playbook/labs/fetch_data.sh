#!/bin/sh
# Downloads the public datasets used by the ML and DL labs. Usage: sh fetch_data.sh data
mkdir -p "$1" && cd "$1" || exit 1
G=https://storage.googleapis.com; K=$G/tensorflow/tf-keras-datasets
curl -sLO $K/mnist.npz
for f in train-images-idx3 train-labels-idx1 t10k-images-idx3 t10k-labels-idx1; do curl -sL -o fm-$f.gz $K/$f-ubyte.gz; done
curl -sL -o housing.npz $K/california_housing.npz
curl -sL -o jena.zip $K/jena_climate_2009_2016.csv.zip
curl -sLO $G/download.tensorflow.org/data/creditcard.csv
curl -sL -o adult.csv $G/cloud-samples-data/ai-platform/census/data/adult.data.csv
