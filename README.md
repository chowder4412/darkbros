
***

<div align="center">


  ![Darkbros logo](https://github.com/supabros/dark-bros/blob/main/img/Darkbros.png)


  # Darkbros

  <p>
    <strong>An advanced AI framework inspired by WormGPT, engineered to explore the frontiers of language model interactions.</strong>
  </p>
  
  <!-- Badges -->
  <p>
    <a href="https://github.com/supabros/dark-bros" title="View on GitHub"><img src="https://img.shields.io/static/v1?label=Supabros&message=dark-bros&color=blue&logo=github" alt="Supabros - dark-bros"></a>
    <a href="https://github.com/supabros/dark-bros/stargazers"><img src="https://img.shields.io/github/stars/supabros/dark-bros?style=social" alt="GitHub Stars"></a>
    <a href="https://github.com/supabros/dark-bros/network/members"><img src="https://img.shields.io/github/forks/supabros/dark-bros?style=social" alt="GitHub Forks"></a>
    <br>
    <img src="https://img.shields.io/github/last-commit/supabros/dark-bros?color=green&logo=github" alt="Last Commit">
    <img src="https://img.shields.io/github/license/supabros/dark-bros?color=red" alt="License">
  </p>
   
  <h4>
    <a href="https://github.com/supabros/">Supabros</a>
    <span> · </span>
    <a href="https://github.com/chowder4412">chowder4412</a>
  </h4>
</div>

---

## 🚀 Showcase

Here is a glimpse of the Darkbros framework in action.

![Darkbros Demo Screenshot](https://github.com/supabros/dark-bros/blob/main/img/home.png)



---

## :notebook_with_decorative_cover: Table of Contents

- [About The Project](#star2-about-the-project)
  - [What is this Repository?](#grey_question-what-is-this-repository)
  - [The Real Darkbros: Our Private Model](#gem-the-real-darkbros-our-private-model)
- [Features](#dart-features)
- [Getting Started](#electric_plug-getting-started)
  - [Prerequisites: API Key](#key-prerequisites-api-key)
  - [Installation](#gear-installation)
- [Configuration](#wrench-configuration)
- [Usage](#eyes-usage)
- [Contributing](#wave-contributing)
- [License](#warning-license)

---

## :star2: About The Project

Darkbros is a CLI wrapper for third-party language-model APIs, presented through an original, dark fictional persona. Expect blunt language, macabre humor, and an atmospheric edge; the persona changes presentation, while actual capabilities and safeguards depend on the chosen provider.

### :grey_question: What is this Repository?

This repository contains an open-source framework that demonstrates the *concept* of Darkbros. It utilizes external, third-party APIs from providers like **OpenRouter**, **DeepSeek**, or **xAI** and combines them with a specialized system prompt. This allows a standard Large Language Model (LLM) to behave in a manner similar to our private Darkbros, offering a preview of its capabilities.

**It is important to understand:** This code is a wrapper and a proof-of-concept, not the core, fine-tuned Darkbros model itself.

### :gem: The Real Darkbros: Our Private Model

While this repository offers a glimpse into Darkbros's potential, our flagship offering is a **privately-developed, fine-tuned Large Language Model.**

Why choose our private model?
- **Ground-Up Development:** We've trained our model using advanced techniques similar to the DeepSeek methodology, focusing on pre-training, Supervised Fine-Tuning (SFT), and Reinforcement Learning (RL).
- **Superior Performance:** The private model is significantly more intelligent, coherent, and capable than what can be achieved with a simple system prompt on a public API.
- **Enhanced Security & Privacy:** Offered as a private, managed service with safeguards for responsible use.
- **Broader Task Support:** Designed to handle complex tasks while respecting authorization, provider policies, and safety controls.

#### How to Access the Private Model

Access to our private model is exclusive. To inquire about services and pricing, please contact our team via Telegram.

➡️ **Join our Telegram Channel for more info:** [https://t.me/Darkbros](https://t.me/Darkbros)

---

## :dart: Features

- **Powerful AI Conversations:** Get intelligent and context-aware answers to your queries.
- **18+ chat** defaults to strong language, innuendo and gallows humor. Ask Darkbros to keep it clean or skip the jokes whenever you like. The exact tone varies by model.
- **Security Learning:** Discuss secure coding, defensive reviews, detection, remediation, and responsible vulnerability reports.
- **Isolated Training Lab:** Approval-gated start, status, stop, and reset controls for a fixed local OWASP Juice Shop container.
- **Easy-to-Use CLI:** A clean and simple command-line interface for smooth interaction.
- **Cross-Platform Terminal:** Designed for Windows, Linux, and macOS terminals; hands-on lab operations require Docker.

---

## :electric_plug: Getting Started

Follow these steps to get the Darkbros framework running on your system.

### :key: Prerequisites: API Key

To use this framework, obtain an API key from one of the supported providers:

1.  **Choose a provider:**
    *   **OpenRouter:** Create a key at [OpenRouter](https://openrouter.ai/keys) for access to models from multiple providers.
    *   **DeepSeek:** Create a key at the [DeepSeek Platform](https://platform.deepseek.com/api_keys).
    *   **Grok (xAI):** Create a key at the [xAI Console](https://console.x.ai/).

2.  Configure the provider in `.darkbros` before starting Darkbros. If the selected provider key is missing, the app prompts for it and stores it in `.darkbros`.

### :gear: Installation

#### Homebrew on macOS or Linux

```shell
brew install chowder4412/tap/darkbros
darkbros
```

#### Install the terminal command from PyPI

**Windows.** Install Python 3.11 or newer if needed, then run these commands in Command Prompt or PowerShell.

```cmd
python -m pip install --user pipx
python -m pipx ensurepath
```

If your Python installation uses the `py` launcher, replace `python` with `py` in both commands.

**macOS.** If you use Homebrew, run `brew install pipx` followed by `pipx ensurepath`.

**Linux.** Install pipx with your distribution's package manager, such as `sudo apt install pipx` on supported Ubuntu and Debian releases, then run `pipx ensurepath`. See the [official pipx installation guide](https://pipx.pypa.io/stable/how-to/install-pipx.html) for other distributions.

Close and reopen your terminal so it picks up the new PATH. These commands work from any folder.

```shell
pipx --version
pipx install darkbros
darkbros --help
darkbros
```

If Windows still says `'pipx' is not recognized`, try `python -m pipx --version`. If it prints a version, use `python -m pipx install darkbros`, rerun `python -m pipx ensurepath`, and open a fresh terminal before running `darkbros`.

Use `pipx upgrade darkbros` to update or `pipx uninstall darkbros` to remove the command. Your provider settings remain in your home directory.

#### Install a source checkout with pipx

Run these commands from this repository's directory.

```shell
pipx install .
darkbros
```

Users with Git and pipx can install without cloning the repo themselves:

```shell
pipx install "git+https://github.com/chowder4412/darkbros.git"
```

#### Windows installer

Download `Darkbros-<version>-windows-x64-setup.exe` from [GitHub Releases](https://github.com/chowder4412/darkbros/releases/latest), run it, then open **Darkbros** from the Start menu. The installer includes the Python runtime and needs no pipx setup. Git and Python project checks require the respective tools on your PATH. Uninstall Darkbros through Windows Settings.

**Release build (2026-12-18).** The Windows installer bundles the terminal client and adds Start menu and optional desktop shortcuts. To rebuild it on Windows with x64 Python 3.11+ and Inno Setup 6 installed, run `python -m pip install -r requirements.txt pyinstaller`, then `powershell -File packaging/build-windows.ps1 -InnoCompiler "C:\path\to\ISCC.exe"`. Setup is written to `dist/`.

#### Run from a source checkout

#### **Windows**
1. Download the `install.bat` script from this repository.
2. Double-click the file to run it. It will automatically clone the repository and install all dependencies.

#### **Linux / Termux**
1. Open your terminal.
2. Run the following command. It will download the installer, make it executable, and run it for you.
   ```bash
   bash <(curl -s https://raw.githubusercontent.com/supabros/dark-bros/main/install.sh)
   ```

<details>
<summary>Manual Installation (Alternative)</summary>

If you prefer to install manually, follow these steps.

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/supabros/dark-bros.git
    ```
2.  **Navigate to the directory:**
    ```bash
    cd dark-bros
    ```
3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
</details>

---

## :wrench: Configuration

The installed `darkbros` command saves provider settings in `~/.darkbros` (`%USERPROFILE%\.darkbros` on Windows). Choose **Configure API Key** from its main menu or edit that file directly. If you already configured a source checkout, you can copy its `.darkbros` file to your home directory if you don't already have one there.

For manual configuration, set a provider and optional model:

```dotenv
DARKBROS_PROVIDER=grok
# Optional model override:
# DARKBROS_MODEL=grok-4.7
XAI_API_KEY=your_xai_api_key
```

Groq is the default provider. The startup banner shows the active provider, preferred model, and API-key variable.

Supported providers and defaults:

| `DARKBROS_PROVIDER` | Default model | Key variable |
| --- | --- | --- |
| `groq` | `openai/gpt-oss-120b` | `GROQ_API_KEY` |
| `gemini` | `gemini-2.5-flash` | `GEMINI_API_KEY` |
| `claude` | `claude-sonnet-4-20250514` | `ANTHROPIC_API_KEY` |
| `openai` | `gpt-4o` | `OPENAI_API_KEY` |
| `openrouter` | `deepseek/deepseek-chat-v3-0324:free` | `OPENROUTER_API_KEY` |
| `deepseek` | `deepseek-flash` | `DEEPSEEK_API_KEY` |
| `grok` | `grok-4.7` | `XAI_API_KEY` |

**Start Chat** fetches the active provider's model catalog with its configured key. Select a number or enter a model ID from that catalog. Press Enter to use the highlighted choice. Darkbros remembers the selection separately for each provider, using settings such as `DARKBROS_MODEL_GEMINI`. Existing `DARKBROS_MODEL` values still work as a fallback until you configure or select a model for that provider. Some catalog entries may require additional access or support only non-chat APIs.

The OpenRouter picker only shows text models in your key's catalog with zero listed prompt and completion prices and no listed per-request or reasoning charge. OpenRouter's account requirements and rate limits still apply.

For compatibility with existing installs, a key stored as `Darkbros-API` in `.darkbros` is still accepted as a fallback.

---

## :eyes: Usage

Start the installed app with `darkbros` from any directory. For local project checks, start it from the project folder you want to check.

If you installed only the source dependencies, run `python Darkbros.py` from the checkout. That launcher uses the checkout's `.darkbros` file.

The API key is requested when you start a chat and saved locally for future sessions.

Type `/help` at the main menu for setup instructions or in chat for the command guide and your current settings. Help works locally, even before you configure an API key.

### Chat personality

Darkbros starts in `/chaos` with humor at 8/10 and profanity at 10/10. Strong language is welcome when it fits the conversation. Switch modes mid-conversation with `/adult`, `/savage`, `/dirty`, `/dark`, `/pidgin` (Nigerian Pidgin), or `/serious`. Use `/chaos` to mix styles again.

Try `/humor 9` and `/profanity 2` for frequent jokes with little swearing. Each takes a whole number from 1 to 10. Serious mode suspends both settings. Use `/tone` to check your settings or `/help` to see the commands. Settings survive `/new` and reset when you restart the app.

Run Darkbros directly in the terminal you prefer, including VS Code's integrated terminal, Windows Command Prompt, macOS Terminal, or a Linux terminal. Darkbros stays in that same session; it does not open or redirect to another shell.

For AI-assisted local checks, Darkbros can request Git status/diff checks, Python syntax compilation, or Python `unittest` discovery. It shows the command and project directory and requires your approval each time.

### Windows apps and terminal

Enter these commands at the main menu or inside chat:

| Command | What it does |
| --- | --- |
| `/download Git.Git` | Download the installer through WinGet. |
| `/install Git.Git` | Install the exact WinGet package from the community source. |
| `/run notepad.exe` | Launch an executable on PATH. To launch another app, enter its full `.exe` path. |
| `/terminal` | Open a Command Prompt in the current terminal. Type `exit` to return to Darkbros. |

Darkbros previews the command and working directory. Enter `y` to approve or press Enter to decline. These actions work without an API key from the main menu, and their output stays in your terminal. WinGet commands require Windows App Installer.

In chat, you can also ask in plain language to download or install Git, VS Code or PowerToys, or launch Notepad. Darkbros previews the same command and asks for approval. The model gets the outcome, while installer and terminal output stay local.

### Offline source review

From the project directory, pass the Python files you want to review:

```shell
darkbros --audit app.py src/client.py
```

From a source checkout, use `python Darkbros.py --audit app.py`. This check works without an API key, reads the files locally and reports locations without printing source lines. It flags syntax errors and selected patterns such as shell invocation and disabled TLS verification. Findings are leads for manual review. A clean result only means these checks found nothing.

The audit exits with `0` when there are no review items, `1` when there are review items, and `2` when any file could not be reviewed.

For debugging or bug bounty reporting, ask in chat with sanitized logs, a description of the observed behavior, or the program's published scope. Darkbros can help summarize evidence, explain impact and suggest fixes. Use only evidence you're authorized to share with your configured model provider.

Try “Audit `app.py` and suggest fixes” to run an approved Python source review from chat. The model gets file locations and review notes. You can also ask for a patch proposal or to run the existing project checks.

### Import and compare security reports

From the project directory, import a `pip-audit` JSON report, a SARIF 2.1.0 report, or both:

```shell
darkbros --import-audit pip-audit.json codeql.sarif --audit-scope main-python
```

From a source checkout, replace `darkbros` with `python Darkbros.py`. The import runs offline without an API key. Darkbros stores snapshots in `.darkbros-findings.sqlite3` in the current directory and compares each scanner against its latest complete report in the same scope. Use separate scope names for different branches, scan configurations, or dependency environments.

The summary separates new, still reported and no-longer-reported findings. A skipped package or SARIF report without a successful invocation is marked as incomplete and cannot clear earlier findings. “No longer reported” still needs verification. Runtime testing is outside this import. A successful import exits with `0`, including when findings are present. A failed import exits with `2`.

### Record a defensive retest

Use `darkbros --audit-findings` to get a finding ID. Link it to a full Git commit ID and a regression test using the exact `classname::name` from your JUnit report. Run the test in your own test environment or CI, then import its JUnit XML evidence:

```text
darkbros --link-fix FINDING_ID FULL_COMMIT_ID "test_access::test_standard_user_denied" --audit-scope main-python
darkbros --record-retest FINDING_ID retest.xml FULL_COMMIT_ID staging --audit-scope main-python
darkbros --audit-findings --audit-scope main-python
```

Use the same scope and project directory as the original import. A pytest run can export its results with `--junit-xml=retest.xml`. The import records the selected test’s outcome, environment, timestamp and report SHA-256. Successful recording returns exit code `0` even for a failed test. A new fix starts without evidence and preserves the previous fix’s history.

Darkbros checks that the supplied revision matches the linked fix. The report’s provenance and deployment identity still depend on the CI job or reviewer supplying it. A passing test covers the behavior it asserts. See the [implementation plan](docs/fix-verification-plan.md).

### Apply a reviewed patch

From your Git worktree, run `darkbros --apply-patch fix.patch` or enter `/apply-patch fix.patch` at the main menu or in chat. Darkbros checks the patch, shows its full text, and asks before applying it. Git applies it to the working tree. You can review the diff, run your project tests, and record retest evidence after committing the fix.

For a complete walkthrough, see [Verify a TLS configuration fix](docs/tls-retest-demo.md).

### :shield: Security learning lab

Darkbros can manage one fixed OWASP Juice Shop training container through Docker. It does not accept arbitrary images, shell commands, URLs, or target hosts, and it does not run vulnerability scans. Each start, status, stop, or reset request requires approval. The container uses an internal Docker network, binds only to `127.0.0.1:3000`, has no host mounts, drops Linux capabilities, and is recreated without persistent container data on reset. It does not have outbound network access through its lab network.

Install and start Docker Desktop or Docker Engine, then pull the pinned official OWASP Juice Shop image:

```bash
docker pull bkimminich/juice-shop@sha256:9e437b456e444ff001d1663e4f6f05c796fe02f1058dd2651d6791a15b43dfeb
```

Darkbros will not download images automatically. Ask Darkbros to start the local lab; when running, it is available at `http://127.0.0.1:3000`. Use it for hands-on practice, and share findings or logs in chat for explanation, defensive analysis, and report drafting. Bug bounty scope and program rules must be followed; this local lab manager does not authorize or test external targets.

Approved and declined project checks and lab operations are recorded in `~/.darkbros-audit.jsonl`. The log records the operation and status. After a project check or lab operation, Darkbros previews the detailed result and asks whether to send it to the configured AI provider. Declining sends only a short outcome. Known provider key values are masked in the preview. Review it for other sensitive data before sharing.

Project checks inherit a reduced environment that omits credential variables. Tests still run with your account's filesystem permissions, so use trusted project code. For a Python audit that makes no API calls, use `darkbros --audit FILE`.

---

## :star: Star History

[![Star History Chart](https://api.star-history.com/svg?repos=supabros/dark-bros&type=Date)](https://star-history.com/#supabros/dark-bros&Date)


---

## :wave: Contributing

Contributions are what make the open-source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

<a href="https://github.com/supabros/dark-bros/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=supabros/dark-bros" />
</a>

---

## :warning: License

Distributed under the Personal-Use Only License (PUOL) 1.0. See `LICENSE.txt` for more information.

***
