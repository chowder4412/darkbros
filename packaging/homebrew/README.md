# Homebrew Tap Setup for Darkbros

This directory contains the Homebrew formula for installing `darkbros` on **macOS** and **Linux** via `brew install`.

## 1. Push and tag `v0.1.0` in `chowder4412/darkbros`

```bash
git tag v0.1.0
git push origin main --tags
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

Replace `REPLACE_WITH_TAG_TARBALL_SHA256` in `Formula/darkbros.rb` with that hash.

## 3. Publish `chowder4412/homebrew-tap`

1. Create a public GitHub repository named `homebrew-tap` under `chowder4412`.
2. Copy `Formula/darkbros.rb` into `Formula/darkbros.rb` in that repository and push to `main`.

## 4. Install on macOS or Linux

```bash
brew tap chowder4412/tap
brew install darkbros
darkbros
```
