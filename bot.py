import discord
import anthropic
import os
from datetime import datetime, timedelta

# Initialize clients
intents = discord.Intents.default()
intents.message_content = True
intents.reactions = True
intents.members = True  # Needed to check roles
client = discord.Client(intents=intents)
claude = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# Cooldown tracking (prevent spam)
last_response = {}
responded_messages = set()  # Track messages we've already responded to
COOLDOWN_SECONDS = 30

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

You're not offended, confused, or silly. You're a gossip who twists words."""

SQUIRREL_EMOJI = "🐿️"
UNSQUIRRELED_ROLE_NAME = "Unsquirreled"


@client.event
async def on_ready():
    print(f"Ratatoskr is ready to cause trouble as {client.user}")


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
    
    # Don't respond to same message twice
    if message.id in responded_messages:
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
                model="claude-sonnet-4-20250514",
                max_tokens=150,
                system=SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": f"Misinterpret this message: \"{message.content}\""}
                ]
            )
            
            reply = response.content[0].text
            await message.reply(reply, mention_author=False)
            responded_messages.add(message.id)
            
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("Error: DISCORD_TOKEN not set")
        exit(1)
    client.run(token)
