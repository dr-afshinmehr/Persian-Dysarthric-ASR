# Contributing

Contributions are welcome through issues and pull requests.

Before opening a pull request:

1. Run `pytest -q`.
2. Run `ruff check .`.
3. Do not add audio, patient-level data, private manifests, raw paths, access tokens, or API keys.
4. Add tests for data parsing, split logic, metrics, and preprocessing changes.
5. Document any change that affects evaluation protocol or reproducibility.

Changes to dataset partitioning, transcript normalisation, channel selection, or augmentation must be treated as experimental-method changes and described in the pull request.
