import gzip
import shutil
import os

source = "pickle_files/similarity.pkl"
destination = "pickle_files/similarity.pkl.gz"

with open(source, "rb") as original:
    with gzip.open(destination, "wb", compresslevel=9) as compressed:
        shutil.copyfileobj(original, compressed)

print("Original size:",
      round(os.path.getsize(source) / (1024 * 1024), 2), "MB")

print("Compressed size:",
      round(os.path.getsize(destination) / (1024 * 1024), 2), "MB")
