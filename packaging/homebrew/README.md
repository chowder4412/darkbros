# Homebrew Tap Setup for Darkbros

This directory contains the Homebrew formula for installing `darkbros` on **macOS** and **Linux** via `brew install`.

## 1. Push the source and tag the release

For future releases, substitute the new version and keep existing tags intact.

```bash
git tag v0.1.0
git push origin main
git push origin refs/tags/v0.1.0
```

## 2. Compute the `sha256` of the release tarball

On macOS/Linux:
```bash
curl -sL https://github.com/chowder4412/darkbros/archive/refs/tags/v0.1.0.tar.gz | shasum -a 256
```

On Windows PowerShell:
```powershell
Invoke-WebRequest https://github.com/chowder4412/darkbros/archive/refs/tags/v0.1.0.tar.gz -OutFile darkbros-v0.1.0.tar.gz
(Get-FileHash darkbros-v0.1.0.tar.gz -Algorithm SHA256).Hash.ToLower()
```

Update the URL and `sha256` in `Formula/darkbros.rb` for the new tag. Update the tap's formula with the same values.

## 3. Publish `chowder4412/homebrew-tap`

Copy `Formula/darkbros.rb` into the [tap repository](https://github.com/chowder4412/homebrew-tap) and push to `main`.

## 4. Install on macOS or Linux

```bash
brew install chowder4412/tap/darkbros
darkbros
```

For the PyPI package and pipx setup on Windows, macOS, or Linux, see [Install the terminal command from PyPI](../../README.md#install-the-terminal-command-from-pypi).
