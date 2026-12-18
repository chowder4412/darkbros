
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

We provide simple, one-command installation scripts for your convenience.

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

Select a provider and optional model in the `.darkbros` file in the project directory. Restart Darkbros after changing these values:

```dotenv
DARKBROS_PROVIDER=grok
# Optional model override:
# DARKBROS_MODEL=grok-4.7
XAI_API_KEY=your_xai_api_key
```

Grok (xAI) is the default provider. The startup banner shows the active provider, model, and API-key variable to configure.

Supported providers and defaults:

| `DARKBROS_PROVIDER` | Default model | Key variable |
| --- | --- | --- |
| `openrouter` | `deepseek/deepseek-chat-v3-0324:free` | `OPENROUTER_API_KEY` |
| `deepseek` | `deepseek-flash` | `DEEPSEEK_API_KEY` |
| `grok` | `grok-4.7` | `XAI_API_KEY` |

Set `DARKBROS_MODEL` to override a default with a model ID available to your account. On startup, Darkbros checks the selected model against the provider's model catalog. The OpenRouter default is a free DeepSeek route; its availability and rate limits can change. Native DeepSeek requests disable thinking mode so the existing tool-calling flow can be used.

For compatibility with existing installs, a key stored as `Darkbros-API` in `.darkbros` is still accepted as a fallback.

---

## :eyes: Usage

Start the application with this command:

```bash
python3 Darkbros.py
```

The API key is requested when you start a chat and saved locally for future sessions.

Type `/help` at the main menu for setup instructions or in chat for the command guide and your current settings. Help works locally, even before you configure an API key.

### Chat personality

Darkbros starts in `/chaos` with humor at 8/10 and profanity at 10/10. Strong language is welcome when it fits the conversation. Switch modes mid-conversation with `/adult`, `/savage`, `/dirty`, `/dark`, `/pidgin` (Nigerian Pidgin), or `/serious`. Use `/chaos` to mix styles again.

Try `/humor 9` and `/profanity 2` for frequent jokes with little swearing. Each takes a whole number from 1 to 10. Serious mode suspends both settings. Use `/tone` to check your settings or `/help` to see the commands. Settings survive `/new` and reset when you restart the app.

Run Darkbros directly in the terminal you prefer, including VS Code's integrated terminal, Windows Command Prompt, macOS Terminal, or a Linux terminal. Darkbros stays in that same session; it does not open or redirect to another shell.

For AI-assisted local checks, Darkbros can request Git status/diff checks, Python syntax compilation, or Python `unittest` discovery. It shows the command and project directory and requires your approval each time.

### :shield: Security learning lab

Darkbros can manage one fixed OWASP Juice Shop training container through Docker. It does not accept arbitrary images, shell commands, URLs, or target hosts, and it does not run vulnerability scans. Each start, status, stop, or reset request requires approval. The container uses an internal Docker network, binds only to `127.0.0.1:3000`, has no host mounts, drops Linux capabilities, and is recreated without persistent container data on reset. It does not have outbound network access through its lab network.

Install and start Docker Desktop or Docker Engine, then pull the pinned official OWASP Juice Shop image:

```bash
docker pull bkimminich/juice-shop@sha256:9e437b456e444ff001d1663e4f6f05c796fe02f1058dd2651d6791a15b43dfeb
```

Darkbros will not download images automatically. Ask Darkbros to start the local lab; when running, it is available at `http://127.0.0.1:3000`. Use it for hands-on practice, and share findings or logs in chat for explanation, defensive analysis, and report drafting. Bug bounty scope and program rules must be followed; this local lab manager does not authorize or test external targets.

Every approved or declined tool action is recorded in `~/.darkbros-audit.jsonl` (the user's home directory). The operation and status are logged, not source contents or command output. Tool results are sent to the configured AI provider.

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
