# Ratatoskr

A mischievous Discord bot based on the Norse mythological squirrel who runs up and down Yggdrasil, twisting messages to stir up trouble between the eagle and the serpent.

React to any message with 🐿️ and Ratatoskr will "helpfully clarify" what the person *really* meant.

## Features

- **Message Twisting**: Deliberately misinterprets messages to imply mischievous intent
- **Triggered by 🐿️ reactions**: Not always-on, user-invoked chaos
- **30-second cooldown** per channel to prevent spam
- **Unsquirreled role**: Users with this role cannot invoke the bot (their reactions are removed)
- **Backs off** from serious/emotional topics
- **Stream Clip Logging**: Use `!clip` to timestamp moments during streams

## Clip Feature

During streams, anyone can use the `!clip` command to log a timestamp:

```
!clip Sick edit on the drummer long exposure shot
```

Or just `!clip` with no description if you're too excited to type:

```
!clip
```

Ratatoskr will:
1. Calculate the timestamp from when the stream started
2. Post to #clip-this with his signature sarcasm (and mock you if you didn't provide a description)
3. React with ✅ to confirm

Example output:
> Hey @ÓÐINNSAUGA, YOU CAN FINALLY QUIT YOUR DAY JOB: Username clipped 02:35:12, "Sick edit on the drummer long exposure shot"

### Stream Control

Users with the authorized role can control stream timing:

**Start tracking:**
```
!streamstart
```
Reacts with 🎬, gives a snarky acknowledgment, and starts tracking clip timestamps from that moment. Add this to your Stream Deck start sequence!

**Start tracking with specific time (for recovery):**
```
!streamstart 20:04:56
```
Sets the stream start time to that UTC time (useful if bot restarted mid-stream and you need to restore the correct offset).

**Be right back:**
```
!brb
```
Reacts with 🫡 and announces to chat that the streamer stepped away, with the squirrel's usual charm.

**Stop tracking:**
```
!streamend
```
Reacts with 👋, gives a sarcastic farewell, and clears the stream timer.

If you restart the stream, just send `!streamstart` again - it resets the timer (and the squirrel will comment on that too).

### Testing Clips

Users with the authorized role can use `!cliptest` to test the clip feature:

```
!cliptest This is a test clip
```

This pretends the stream started exactly 1 hour ago and posts to #clip-this with a `[TEST]` prefix.

### Clip Feature Setup

1. Create a `#clip-this` channel for clip logs
2. Note the channel IDs for both `#live-alerts` (where your stream notifications post) and `#clip-this`
3. Add the environment variables (see below)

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
   - Add Reactions (needed for clip confirmations)
4. Copy the generated URL and open it to invite the bot

### 3. Get an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an API key
3. Copy it immediately (it's only shown once)

### 4. Create the Unsquirreled Role (Optional)

1. In any Discord server where you want this protection, create a role named exactly "Unsquirreled"
2. Users with this role cannot summon the squirrel

### 5. Get Channel IDs (for Clip Feature)

1. Enable Developer Mode in Discord (Settings → Advanced → Developer Mode)
2. Right-click your `#live-alerts` channel → Copy ID
3. Right-click your `#clip-this` channel → Copy ID

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DISCORD_TOKEN` | Yes | Your Discord bot token |
| `ANTHROPIC_API_KEY` | Yes | Your Anthropic API key |
| `CLIP_CHANNEL_ID` | No | Channel ID where clip logs should be posted |
| `LIVE_ALERTS_CHANNEL_ID` | No | Channel ID to watch for clip announcements (squirrel takes credit) |
| `CLIP_TEST_ROLE_ID` | No | Role ID that can use the !cliptest command |
| `STREAM_CONTROL_ROLE_ID` | No | Role ID that can use !streamstart, !streamend, !brb commands |
| `EXTRA_SALTY_ROLE_IDS` | No | Comma-separated role IDs that get roasted extra hard for lazy clips |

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
$env:LIVE_ALERTS_CHANNEL_ID = "1234567890123456789"
$env:CLIP_CHANNEL_ID = "1234567890123456789"
```

**Mac/Linux:**
```bash
export DISCORD_TOKEN="your-discord-bot-token"
export ANTHROPIC_API_KEY="your-anthropic-api-key"
export LIVE_ALERTS_CHANNEL_ID="1234567890123456789"
export CLIP_CHANNEL_ID="1234567890123456789"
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
   - `LIVE_ALERTS_CHANNEL_ID` (optional, for clip feature)
   - `CLIP_CHANNEL_ID` (optional, for clip feature)

Railway will auto-deploy and keep the bot running. Check the logs to confirm it's connected.

**Note:** Railway's free tier provides $5/month in credits, which is plenty for a low-traffic bot.

## Customization

- Edit `SYSTEM_PROMPT` in `bot.py` to adjust personality
- Change `COOLDOWN_SECONDS` to adjust rate limiting
- Change `SQUIRREL_EMOJI` if you want a different trigger
- Change `MAX_STREAM_AGE_HOURS` to adjust how long after a stream starts clips are valid (default: 12 hours)

## Mythology

Ratatoskr first appears in the Prose Edda (c. 1220 AD). He carries messages between the eagle perched atop Yggdrasil and the serpent Níðhöggr who gnaws at its roots—but he deliberately twists those messages to keep them feuding.

Causing mischief since 1220 AD.
