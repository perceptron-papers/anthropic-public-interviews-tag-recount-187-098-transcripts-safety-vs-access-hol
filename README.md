# Anthropic public interviews tag recount: 187,098 transcripts, safety vs access, hold-back tags

Recounts Anthropic analysis tags in the 187,098 public interview transcripts

The code behind the Perceptron Papers paper [Anthropic public interviews tag recount: 187,098 transcripts, safety vs access, hold-back tags](https://perceptronpapers.com/posts/anthropic-public-interviews-tag-recount-187-098-transcripts-safety-vs-access-hol), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/anthropic-public-interviews-tag-recount-187-098-transcripts-safety-vs-access-hol
- Runs on: Python 3 with pyarrow; downloads 275 MB Parquet from Anthropic Institute
- Perceptron submission 9c5b3ed3-1fd3-4fea-86ab-f1de264bf9ca (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 3bc2141bd99fa3e1..., validated 2026-12-14T13:53:31.843Z. 4 files in the validated tree.

- extract: passed. 4 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
