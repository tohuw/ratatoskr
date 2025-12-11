# Ratatoskr

A mischievous Discord bot based on the Norse mythological squirrel who runs up and down Yggdrasil, twisting messages to stir up trouble between the eagle and the serpent.

React to any message with 🐿️ and Ratatoskr will "helpfully clarify" what the person *really* meant.

## Features

- Deliberately misinterprets messages to imply mischievous intent
- Triggered by 🐿️ reactions (not always-on, user-invoked chaos)
- 30-second cooldown per channel to prevent spam
- **Unsquirreled role**: Users with this role cannot invoke the bot (their reactions are removed)
- Backs off from serious/emotional topics

## Setup

### 1. Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" → name it "Ratatoskr"
3. Go to "Bot" tab → "Add Bot"
4. Enable these Privileged Gateway Intents:
   - MESSAGE CONTENT INTENT
   - SERVER MEMBERS INTENT
5. Copy the bot token

### 2. Invite the Bot to Your Server

1. Go to "OAuth2" → "URL Generator"
2. Select scopes: `bot`
3. Select permissions:
   - Read Messages/View Channels
   - Send Messages
   - Read Message History
   - Manage Messages (needed to remove reactions from Unsquirreled users)
4. Copy the generated URL and open it to invite the bot

### 3. Get an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an API key
3. Copy it immediately (it's only shown once)

### 4. Create the Unsquirreled Role (Optional)

1. In your Discord server, create a role called "Unsquirreled"
2. Right-click the role → Copy Role ID (enable Developer Mode in Discord settings if needed)
3. Users with this role cannot summon the squirrel

## Running Locally

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:DISCORD_TOKEN = "your-discord-bot-token"
$env:ANTHROPIC_API_KEY = "your-anthropic-api-key"
$env:UNSQUIRRELED_ROLE_ID = "123456789012345678"
```

**Mac/Linux:**
```bash
export DISCORD_TOKEN="your-discord-bot-token"
export ANTHROPIC_API_KEY="your-anthropic-api-key"
export UNSQUIRRELED_ROLE_ID="123456789012345678"
```

### Run the Bot

```bash
python bot.py
```

## Deploying to Railway

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/ratatoskr.git
git push -u origin main
```

### 2. Deploy on Railway

1. Go to [railway.app](https://railway.app) and sign in with GitHub
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your ratatoskr repo
4. Go to the service → Variables tab
5. Add your environment variables:
   - `DISCORD_TOKEN`
   - `ANTHROPIC_API_KEY`
   - `UNSQUIRRELED_ROLE_ID`

Railway will auto-deploy and keep the bot running. Check the logs to confirm it's connected.

**Note:** Railway's free tier provides $5/month in credits, which is plenty for a low-traffic bot.

## Customization

- Edit `SYSTEM_PROMPT` in `bot.py` to adjust personality
- Change `COOLDOWN_SECONDS` to adjust rate limiting
- Change `SQUIRREL_EMOJI` if you want a different trigger

## Mythology

Ratatoskr first appears in the Prose Edda (c. 1220 AD). He carries messages between the eagle perched atop Yggdrasil and the serpent Níðhöggr who gnaws at its roots—but he deliberately twists those messages to keep them feuding.

Causing mischief since 1220 AD.