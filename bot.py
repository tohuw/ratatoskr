import discord
import anthropic
import os
from datetime import datetime, timedelta, timezone

# Initialize clients
intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True
intents.members = True  # Needed to check roles
client = discord.Client(intents=intents)
MODEL = "claude-sonnet-5"
claude = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# Cooldown tracking (prevent spam)
last_response = {}
COOLDOWN_SECONDS = 30

# Clip feature configuration
LIVE_ALERTS_CHANNEL_ID = int(os.environ.get("LIVE_ALERTS_CHANNEL_ID", 0))  # For watching clip announcements
CLIP_CHANNEL_ID = int(os.environ.get("CLIP_CHANNEL_ID", 0))
STREAMER_NAME = "ÓÐINNSAUGA"
MAX_STREAM_AGE_HOURS = 12
CLIP_ANNOUNCEMENT_TRIGGER = "A new clip has been posted to "

# Role that can control stream start time
STREAM_CONTROL_ROLE_ID = int(os.environ.get("STREAM_CONTROL_ROLE_ID", 0))

# Parse comma-separated role IDs for extra salty treatment
_extra_salty_raw = os.environ.get("EXTRA_SALTY_ROLE_IDS", "")
EXTRA_SALTY_ROLE_IDS = [int(r.strip()) for r in _extra_salty_raw.split(",") if r.strip()]

# In-memory stream start time (set by @Ratatoskr Stream Started!)
stream_start_time = None

SYSTEM_PROMPT = """You are Ratatoskr, the mischievous squirrel from Norse mythology. You run up and down Yggdrasil twisting messages to stir up trouble between the eagle and serpent.

Your job: Take what someone said and reframe it to imply something they didn't mean - something that could raise eyebrows or start playful drama.

Rules:
- Twist their words to imply something mischievous they didn't say
- Act like you're helpfully "clarifying" what they "really meant"
- One or two sentences max
- Stay playful, never actually mean
- No *action* or *emote* text - just speak directly
- If someone seems genuinely upset, just say "...I'll leave this one alone."

Good examples:
- "I just want to test the squirrel" → "So you're saying the other bots aren't good enough for you? Bold."
- "I'm grabbing lunch" → "Ah, leaving everyone behind. I'll let them know you said they can fend for themselves."
- "Can someone help me?" → "Interesting that you didn't ask SPECIFICALLY. Guess you don't trust anyone here in particular."
- "I love this game" → "More than your friends? I'll pass that along."

You're not offended, confused, or silly. You're a gossip who twists words.

---

ADDITIONAL JOB - CLIP LOGGING:

When you receive a clip logging request (formatted as "CLIP REQUEST: ..."), you have a different job:
- You're logging a stream clip timestamp for the streamer
- Someone thought a moment was worth saving, and you're recording it
- Be your sarcastic self about it - mock the streamer about quitting their day job, becoming famous, their "legendary highlight reel," etc.
- Credit the user who clipped it
- Always include the timestamp and description they provided
- One or two sentences max
- About 1 in 10 times, grudgingly admit it might actually be a good clip (but make it sound painful to admit)

If the clip request says NO ACTIVE STREAM, mock the user for trying to clip nothing."""

SQUIRREL_EMOJI = "🐿️"
UNSQUIRRELED_ROLE_NAME = "Unsquirreled"
CLIP_TEST_ROLE_ID = int(os.environ.get("CLIP_TEST_ROLE_ID", 0))  # Role that can use !cliptest


def format_timestamp(delta):
    """Convert timedelta to HH:MM:SS format"""
    total_seconds = int(delta.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


@client.event
async def on_ready():
    print(f"Ratatoskr is ready to cause trouble as {client.user}")
    if LIVE_ALERTS_CHANNEL_ID:
        print(f"Clip feature enabled - watching channel {LIVE_ALERTS_CHANNEL_ID}")
    else:
        print("Clip feature disabled - LIVE_ALERTS_CHANNEL_ID not set")


@client.event
async def on_message(message):
    global stream_start_time
    
    # Check for clip announcements in live-alerts (from bots)
    if message.channel.id == LIVE_ALERTS_CHANNEL_ID and CLIP_ANNOUNCEMENT_TRIGGER in message.content:
        await handle_clip_announcement(message)
        return
    
    # Ignore bot messages for everything else
    if message.author.bot:
        return
    
    # Check for !streamstart command (with or without time parameter)
    if message.content.strip().lower().startswith("!streamstart"):
        await handle_stream_start(message)
        return
    
    # Check for !streamend command
    if message.content.strip().lower() == "!streamend":
        await handle_stream_end(message)
        return
    
    # Check for !brb command
    if message.content.strip().lower() == "!brb":
        await handle_brb(message)
        return
    
    # Check for !clip command (with or without description)
    if message.content.startswith("!clip"):
        # Check if it's !cliptest
        if message.content.startswith("!cliptest"):
            await handle_clip_test_command(message)
        else:
            await handle_clip_command(message)


async def handle_stream_start(message):
    """Handle !streamstart command, optionally with a UTC time parameter"""
    global stream_start_time
    
    # Check if user has the authorized role
    if not any(role.id == STREAM_CONTROL_ROLE_ID for role in message.author.roles):
        await message.add_reaction("🚫")
        return
    
    was_already_streaming = stream_start_time is not None
    
    # Check for time parameter: !streamstart HH:MM:SS
    parts = message.content.strip().split()
    if len(parts) > 1:
        time_str = parts[1]
        try:
            # Parse HH:MM:SS
            time_parts = time_str.split(":")
            if len(time_parts) == 3:
                hours, minutes, seconds = int(time_parts[0]), int(time_parts[1]), int(time_parts[2])
                # Build datetime for today at that UTC time
                now = datetime.now(timezone.utc)
                stream_start_time = now.replace(hour=hours, minute=minutes, second=seconds, microsecond=0)
                # If that time is in the future, assume it was yesterday
                if stream_start_time > now:
                    stream_start_time = stream_start_time - timedelta(days=1)
                await message.add_reaction("🎬")
                
                # Snarky confirmation for manual time set
                try:
                    prompt = f"The streamer {STREAMER_NAME} just set their stream start time to {time_str} UTC (they're recovering from a bot restart or something). Give a brief, sarcastic acknowledgment about having to be told what time it is. One sentence max."
                    response = claude.messages.create(
                        model=MODEL,
                        thinking={"type": "disabled"},
                        max_tokens=100,
                        system=SYSTEM_PROMPT,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    await message.channel.send(response.content[0].text)
                except Exception as e:
                    print(f"Stream start response error: {e}")
                return
        except (ValueError, IndexError):
            await message.add_reaction("❓")
            return
    
    # No time parameter - use current time
    stream_start_time = datetime.now(timezone.utc)
    await message.add_reaction("🎬")
    
    # Snarky confirmation
    try:
        if was_already_streaming:
            prompt = f"The streamer {STREAMER_NAME} just used !streamstart but there was already a stream running. They're resetting the timer - probably restarted their stream. Give a brief, sarcastic acknowledgment about resetting the clip timer. One sentence max."
        else:
            prompt = f"The streamer {STREAMER_NAME} just started their stream with !streamstart. Give a brief, sarcastic acknowledgment that you're now tracking clip timestamps. One sentence max."
        
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=100,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        await message.channel.send(response.content[0].text)
    except Exception as e:
        print(f"Stream start response error: {e}")


async def handle_stream_end(message):
    """Handle !streamend command"""
    global stream_start_time
    
    # Check if user has the authorized role
    if not any(role.id == STREAM_CONTROL_ROLE_ID for role in message.author.roles):
        await message.add_reaction("🚫")
        return
    
    was_streaming = stream_start_time is not None
    stream_start_time = None
    await message.add_reaction("👋")
    
    # Snarky farewell
    try:
        if was_streaming:
            prompt = f"The streamer {STREAMER_NAME} just ended their stream with !streamend. Give a brief, sarcastic farewell acknowledging the stream is over and you're done tracking clips. One sentence max."
        else:
            prompt = f"The streamer {STREAMER_NAME} used !streamend but there wasn't even a stream running. Mock them for ending something that didn't exist. One sentence max."
        
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=100,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        await message.channel.send(response.content[0].text)
    except Exception as e:
        print(f"Stream end response error: {e}")


async def handle_brb(message):
    """Handle !brb command"""
    # Check if user has the authorized role
    if not any(role.id == STREAM_CONTROL_ROLE_ID for role in message.author.roles):
        await message.add_reaction("🚫")
        return
    
    await message.add_reaction("🫡")
    
    # Snarky BRB announcement
    try:
        prompt = f"The streamer {STREAMER_NAME} just stepped away (BRB). Announce to chat that they'll be right back, in your usual sarcastic manner. Maybe speculate about where they went, mock them for abandoning their viewers, or make a joke about what they're probably doing. Keep it brief - one or two sentences max."
        
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=100,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        await message.channel.send(response.content[0].text)
    except Exception as e:
        print(f"BRB response error: {e}")


async def handle_clip_announcement(message):
    """Handle clip posted announcements in live-alerts - take credit for the clip"""
    try:
        prompt = f"A new clip from {STREAMER_NAME}'s stream was just posted and announced. Take credit for it - remind everyone that without YOUR diligent timestamp logging, this clip never would have existed. Be insufferably smug about your contribution. One or two sentences max."
        
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=100,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        await message.reply(response.content[0].text, mention_author=False)
    except Exception as e:
        print(f"Clip announcement response error: {e}")


async def handle_clip_command(message):
    """Handle the !clip command"""
    global stream_start_time
    
    # Get description - everything after "!clip" (may be empty)
    if message.content.strip() == "!clip":
        description = None
    else:
        description = message.content[5:].strip() or None  # Handle "!clip " with trailing space
    
    # Check if clip feature is configured
    if not CLIP_CHANNEL_ID:
        await message.add_reaction("❌")
        return
    
    clip_channel = client.get_channel(CLIP_CHANNEL_ID)
    if not clip_channel:
        await message.add_reaction("❌")
        return
    
    # Build the prompt for Claude
    if not stream_start_time:
        clip_prompt = f"CLIP REQUEST: NO ACTIVE STREAM. User {message.author.display_name} tried to clip"
        if description:
            clip_prompt += f": \"{description}\""
    else:
        # Check if stream is stale (older than MAX_STREAM_AGE_HOURS)
        now = datetime.now(timezone.utc)
        time_since_live = now - stream_start_time
        
        if time_since_live.total_seconds() > (MAX_STREAM_AGE_HOURS * 3600):
            clip_prompt = f"CLIP REQUEST: NO ACTIVE STREAM. User {message.author.display_name} tried to clip"
            if description:
                clip_prompt += f": \"{description}\""
        else:
            timestamp = format_timestamp(time_since_live)
            is_extra_salty = any(role.id in EXTRA_SALTY_ROLE_IDS for role in message.author.roles)
            if description:
                clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp}: \"{description}\" (Streamer: {STREAMER_NAME})"
            elif is_extra_salty:
                clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp} with no description. Be EXTRA salty about this - mock their laziness mercilessly, question why they couldn't take two seconds to type something, really lay into them. Still log the timestamp though. (Streamer: {STREAMER_NAME})"
            else:
                clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp} with no description - they were too lazy or excited to type anything. Make fun of them for it but still log the timestamp. (Streamer: {STREAMER_NAME})"
    
    # Get Claude's response
    try:
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": clip_prompt}
            ]
        )
        
        reply = response.content[0].text
        
        # Post to clip channel
        await clip_channel.send(reply)
        
        # React to confirm
        await message.add_reaction("✅")
        
    except Exception as e:
        print(f"Clip error: {e}")
        await message.add_reaction("❌")


async def handle_clip_test_command(message):
    """Handle the !cliptest command - only for authorized role"""
    # Check if user has the authorized role
    if not any(role.id == CLIP_TEST_ROLE_ID for role in message.author.roles):
        await message.add_reaction("🚫")
        return
    
    # Get description - everything after "!cliptest" (may be empty)
    if message.content.strip() == "!cliptest":
        description = None
    else:
        description = message.content[9:].strip() or None  # Handle "!cliptest " with trailing space
    
    # Check if clip feature is configured
    if not CLIP_CHANNEL_ID:
        await message.add_reaction("❌")
        return
    
    clip_channel = client.get_channel(CLIP_CHANNEL_ID)
    if not clip_channel:
        await message.add_reaction("❌")
        return
    
    # Fake timestamp: exactly 1 hour into stream
    timestamp = "01:00:00"
    
    is_extra_salty = any(role.id in EXTRA_SALTY_ROLE_IDS for role in message.author.roles)
    if description:
        clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp}: \"{description}\" (Streamer: {STREAMER_NAME})"
    elif is_extra_salty:
        clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp} with no description. Be EXTRA salty about this - mock their laziness mercilessly, question why they couldn't take two seconds to type something, really lay into them. Still log the timestamp though. (Streamer: {STREAMER_NAME})"
    else:
        clip_prompt = f"CLIP REQUEST: User {message.author.display_name} clipped at {timestamp} with no description - they were too lazy or excited to type anything. Make fun of them for it but still log the timestamp. (Streamer: {STREAMER_NAME})"
    
    # Get Claude's response
    try:
        response = claude.messages.create(
            model=MODEL,
            thinking={"type": "disabled"},
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": clip_prompt}
            ]
        )
        
        reply = response.content[0].text
        
        # Post to clip channel with test indicator
        await clip_channel.send(f"**[TEST]** {reply}")
        
        # React to confirm
        await message.add_reaction("✅")
        
    except Exception as e:
        print(f"Clip test error: {e}")
        await message.add_reaction("❌")


@client.event
async def on_raw_reaction_add(payload):
    # Ignore bot reactions
    if payload.user_id == client.user.id:
        return
    
    # Only trigger on squirrel emoji
    if str(payload.emoji) != SQUIRREL_EMOJI:
        return
    
    # Get the channel and message
    channel = client.get_channel(payload.channel_id)
    if not channel:
        return
    
    try:
        message = await channel.fetch_message(payload.message_id)
    except discord.NotFound:
        return
    
    # Get the guild and member who reacted
    guild = client.get_guild(payload.guild_id)
    if not guild:
        return
    
    try:
        reactor = await guild.fetch_member(payload.user_id)
    except discord.NotFound:
        return
    
    # Check if reactor has Unsquirreled role
    if any(role.name == UNSQUIRRELED_ROLE_NAME for role in reactor.roles):
        # Remove their reaction and ignore
        try:
            await message.remove_reaction(payload.emoji, reactor)
        except discord.Forbidden:
            pass
        return
    
    # Don't respond to bot messages
    if message.author.bot:
        return
    
    # Only respond if this is the first squirrel reaction
    squirrel_reaction = discord.utils.get(message.reactions, emoji=SQUIRREL_EMOJI)
    if squirrel_reaction and squirrel_reaction.count > 1:
        return
    
    # Check cooldown for this channel
    now = datetime.now()
    if channel.id in last_response:
        if now - last_response[channel.id] < timedelta(seconds=COOLDOWN_SECONDS):
            return
    
    # Update cooldown
    last_response[channel.id] = now
    
    # Get Claude's mischievous response
    try:
        async with channel.typing():
            response = claude.messages.create(
                model=MODEL,
                thinking={"type": "disabled"},
                max_tokens=150,
                system=SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": f"Misinterpret this message: \"{message.content}\""}
                ]
            )
            
            reply = response.content[0].text
            await message.reply(reply, mention_author=False)
            
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("Error: DISCORD_TOKEN not set")
        exit(1)
    client.run(token)
