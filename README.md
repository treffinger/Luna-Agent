<p align="center">
  <img src="docs/screenshots/luna.svg" alt="Luna Logo" width="180">
</p>

# Luna Agent

Luna Agent is an autonomous always-on agent that gets tasks done for you.
Besides its own browser and terminal to work in, it also has access to the telephone network to make calls for you.

> [!NOTE]
> I run this project as a hobby, and it is still at an early stage of development.
> Errors may occur, see [Known limitations](#known-limitations).

# Screenshots

<p align="center">
  <img src="docs/screenshots/chat_desktop.png" alt="Chat with Luna on the desktop" width="72%" align="middle">
  <img src="docs/screenshots/chat_mobile.png" alt="Chat with Luna on a smartphone" width="23%" align="middle">
</p>

# Installation

## Storage location

Skills, memories, the chat history, the state of the agents and the certificates are stored in the data directory.
By default, this is the `data/` directory in the project folder.
If you want to use a different location, set `DATA_DIR` in the `.env` file (template: `.env.example`).
File attachments, the data for push notifications, and the logins and tool permissions of the MCP servers, however, are kept in Docker volumes.

By default, `config.yml` is located directly in the project folder.
You can specify a different path with `CONFIG_FILE_PATH` in the `.env` file.

## Docker

To start the project, you need Docker or Podman with Compose.

1. Create the `config.yml`.
   To do so, copy `config.example.yml` to `config.yml` and fill in the file.
   The file already contains some notes and examples on the configuration.
   Alternatively, you can create it step by step and interactively with the [config generator](#config-generator).
2. Provide a TLS certificate for the web interface, see [Creating a certificate](#creating-a-certificate).
3. Set a password for the web interface, see [Setting a password](#setting-a-password).
   This is not necessary if you used the config generator.
4. Build and start the agent:

   ```bash
   docker compose up -d --build
   ```

5. Open `https://localhost:8443` in your browser.

If you use Podman, replace `docker` with `podman` in the commands.

## Config generator

Instead of filling in the `config.yml` by hand, you can have it created step by step.
To do so, run the following command:

```bash
docker compose run --rm tools
```

Select `Generate config` in the menu.
The tool asks, in order, for:

1. the language model (model, reasoning effort, API key) and, if you want, MCP servers,
2. the web interface (password, language, and push notifications if you want them),
3. the time zone,
4. phone calls, if you want them.

Passwords and keys are not shown while you type.

At the end, the tool prints the finished configuration on the screen.
Save it as `config.yml` in the project directory or at the path you set in `CONFIG_FILE_PATH`.
It contains credentials, so you should clear the history of your terminal afterwards.

## Creating a certificate

The TLS certificate is not created automatically.
Place your certificate as `tls.crt` and the matching key as `tls.key` in `data/certificates/`.

If you don't have a certificate of your own, you can create a self-signed one for testing:

```bash
mkdir -p data/certificates
openssl req -x509 -newkey rsa:4096 -nodes -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost" -keyout data/certificates/tls.key -out data/certificates/tls.crt
```

With a self-signed certificate, the browser shows a warning, and push notifications don't work with it in all browsers.

## Setting a password

The web interface is protected by a password.
The configuration file only stores its hash.
You create it with the tool container, which only starts on demand:

```bash
docker compose run --rm tools
```

Select `Generate password hash` in the menu and enter your password twice.
Enter the printed line in `config.yml` under `app` -> `password-hash`.

# Known limitations

Luna is at an early stage of development, so errors may occur.
If Luna stops responding, a restart usually helps:

```bash
docker compose restart agent-runtime chat-app
```

The internal history, the subagents and their schedules are kept.
If the restart doesn't help, you can reset Luna's internal history:

1. Stop the agents with `docker compose stop agent-runtime`.
2. Delete the folder `data/agents/00000000-0000-0000-0000-000000000000/`.
3. Start the agents again with `docker compose start agent-runtime`.

Luna then no longer knows the previous conversation.
The memories, the subagents and the chat history in the web interface are kept.

**Ongoing API costs:** Luna automatically becomes active every 15 to 20 minutes and sends requests to the language model, even if you don't write anything.
Luna and its subagents also become active briefly on every restart.
This causes ongoing costs, which can rise with the length of the history.
It is recommended to set a spending limit with the provider of the language model.

# FAQ

## General

### What is Luna?

Luna is an autonomous always-on AI agent.
Unlike common AI assistants and chatbots, you communicate with Luna through just one persistent chat.
Besides its own browser and a terminal to work in, Luna also has access to a telephone to make calls.
Like other AI agents, it can be extended with skills and with tools provided by MCP servers.

### Can several people use Luna?

No, a Luna installation is designed to be used by one person.
However, you can run several instances of the agent on one server.

## Installation and startup

### What do I need?

You need Docker or Podman with Compose, an API key for a language model and a TLS certificate for the reverse proxy.
Telephony is optional.
For it, you additionally need an OpenAI API key, an API key for the delegation model, and the credentials of a SIP provider.

### How do I start the project?

See the section [Installation](#installation).

### How do I create the config.yml?

See the section [Config generator](#config-generator).

### How do I create the certificate?

See the section [Creating a certificate](#creating-a-certificate).

### How do I set the password?

See the section [Setting a password](#setting-a-password).

### Can I store the data somewhere else?

Yes, see the section [Storage location](#storage-location).

## Configuration

### Which language models are supported?

In general, all language models that LiteLLM can talk to are supported.
One requirement, however, is that the model supports reasoning and tools.
Its context window should also be well above 50,000 tokens, see [What happens when the history gets too long?](#what-happens-when-the-history-gets-too-long)

### What happens when the history gets too long?

When an agent's internal history gets too long, the language model summarizes it, and the agent continues working with the summary.
You can set the size at which this happens in `config.yml` under `agent` -> `compression-threshold` (in tokens, at least 50,000, default 150,000).
The value should be well below the language model's context window.
The default suits models with a context window of 200,000 tokens or more; for smaller windows, you should lower the value.

### Which languages does the web interface offer?

The web interface currently supports German and English.

### Can I connect my own MCP servers?

Yes, you can add your own MCP servers in the configuration file.

### What are skills and how do I add them?

A skill is a set of instructions for certain tasks.
You can add skills in the data directory under `data/skills/<name>`.
The instructions are in the `SKILL.md` file there, which must contain a `name` and a `description` in its frontmatter.
After adding a skill, you should restart Luna so that the skill is detected.

## Usage

### Can I send and receive files?

Yes, files can be shared in the chat.
Luna can also create files and send them to you.
Files of up to 100 MB are currently supported.

### Does Luna remember things?

Yes, Luna stores important information permanently in a memory system.
The memories are located in `data/memories/`.
The chat history is also stored, in `data/chat-history/`.

### Can I use Luna on my smartphone?

Yes, the web interface can be used on a smartphone.
On iOS, you can also add it to the Home Screen.

### How do I enable push notifications?

In `config.yml`, set `app` -> `push-contact` to `mailto:<your email address>`.
Then turn on push notifications in the web interface.
For push notifications to be delivered on iOS, the app must be added to the Home Screen.
Push notifications also require a certificate that the browser trusts (self-signed certificates don't work in all browsers).
Notifications are only delivered while the chat is not visible.

## Telephony

### Do I have to configure telephony if I don't use it?

No, the phone feature is optional.
If you don't use it, leave the `phone` section in `config.yml` commented out.

### How does Luna make calls to the telephone network?

Enter your SIP provider's credentials under `phone` -> `provider` (`server`, `username`, `password`).

### Is Luna allowed to call any number?

No, all numbers that should be allowed must be listed in the configuration file under `phone` -> `allowed-numbers` in international format (`+49...`).
However, a `*` is allowed at the end to enable whole number ranges.

## Security and privacy

### What data leaves my machine?

Messages and work content are sent to the provider of the language model.
During phone calls, the conversations are transmitted to OpenAI, and conversation content also goes to the provider of the delegation model.
Calls to the telephone network additionally go through your SIP provider.
Browser access goes to the internet, and push notifications are delivered through the browser vendors' push services.
If you connect your own MCP servers, they receive the data of the tool calls.

### Does the terminal have internet access?

No, by default Luna has no internet access in the terminal.

### Can I make Luna accessible from the internet?

Technically, this is possible.
However, the project is still at an early stage of development.
For now, it is recommended to run the agent only internally and, if needed, make it accessible through a VPN.
