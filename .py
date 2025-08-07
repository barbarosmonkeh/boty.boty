import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import time

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

OWNER_ID = 1373928524141822085

premium_users = {}

def has_premium(user_id: int) -> bool:
    if user_id in premium_users:
        expiry = premium_users[user_id]
        if expiry is None:
            return True
        elif expiry > asyncio.get_event_loop().time():
            return True
        else:
            del premium_users[user_id]
    return False

class CustomButton(discord.ui.View):
    def __init__(self, message):
        super().__init__(timeout=None)
        self.message = message

    @discord.ui.button(label="Send", style=discord.ButtonStyle.green)
    async def send_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        for _ in range(5):
            await interaction.channel.send(self.message)
        await interaction.response.edit_message(content="✅ Sent!", view=None)

@tree.command(name="custom", description="Send a custom message 5 times using a button (premium only).")
@app_commands.describe(message="The message to send.")
async def custom(interaction: discord.Interaction, message: str):
    if not has_premium(interaction.user.id):
        await interaction.response.send_message("❌ You need premium access to use this command.", ephemeral=True)
        return
    view = CustomButton(message)
    await interaction.response.send_message(f"Ready to send your message 5 times:\n`{message}`", ephemeral=True, view=view)

@tree.command(name="send", description="Send a public message with invite link.")
@app_commands.describe(message="The message to send.")
async def send(interaction: discord.Interaction, message: str):
    final_message = f"{message}\nhttps://discord.gg/6TNESM8aQc"
    await interaction.channel.send(final_message)
    await interaction.response.send_message("✅ Message sent.", ephemeral=True)

@tree.command(name="ghostping", description="Ghost ping a user 10 times (premium only)")
@app_commands.describe(user="The user to ghost ping")
async def ghostping(interaction: discord.Interaction, user: discord.User):
    if not has_premium(interaction.user.id):
        await interaction.response.send_message("❌ You need premium to use ghost ping.", ephemeral=True)
        return
    await interaction.response.send_message("👻 Ghost pinging...", ephemeral=True)
    for _ in range(10):
        msg = await interaction.channel.send(f"{user.mention}")
        await asyncio.sleep(0.1)
        await msg.delete()

@tree.command(name="setpremium", description="Give premium access to a user (owner only).")
@app_commands.describe(user="The user to give premium to.", duration="Duration in minutes or 'inf' for infinite (e.g. 10, 20, inf)")
async def setpremium(interaction: discord.Interaction, user: discord.User, duration: str):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ Only the bot owner can use this command.", ephemeral=True)
        return
    if duration.lower() == "inf":
        premium_users[user.id] = None
        await interaction.response.send_message(f"✅ {user.mention} now has **infinite premium**.")
    else:
        try:
            minutes = int(duration)
            expiry_time = asyncio.get_event_loop().time() + (minutes * 60)
            premium_users[user.id] = expiry_time
            await interaction.response.send_message(f"✅ {user.mention} now has premium for {minutes} minutes.")
            async def remove_later():
                await asyncio.sleep(minutes * 60)
                if user.id in premium_users and premium_users[user.id] == expiry_time:
                    del premium_users[user.id]
                    try:
                        await user.send("⏳ Your premium access has expired.")
                    except:
                        pass
            bot.loop.create_task(remove_later())
        except ValueError:
            await interaction.response.send_message("❌ Invalid duration. Use a number or 'inf'.", ephemeral=True)

@tree.command(name="removepremium", description="Remove premium access from a user (owner only).")
@app_commands.describe(user="The user to remove premium from.")
async def removepremium(interaction: discord.Interaction, user: discord.User):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ Only the bot owner can use this command.", ephemeral=True)
        return
    if user.id in premium_users:
        del premium_users[user.id]
        await interaction.response.send_message(f"🚫 {user.mention} no longer has premium access.")
    else:
        await interaction.response.send_message(f"⚠️ {user.mention} didn't have premium.", ephemeral=True)

@tree.command(name="listpremium", description="List all premium users (owner only)")
async def listpremium(interaction: discord.Interaction):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ Only the bot owner can use this command.", ephemeral=True)
        return
    if not premium_users:
        await interaction.response.send_message("📭 No one has premium right now.", ephemeral=True)
        return
    lines = []
    now = asyncio.get_event_loop().time()
    for user_id, expiry in premium_users.items():
        user = await bot.fetch_user(user_id)
        if expiry is None:
            lines.append(f"🟢 {user.mention} — **infinite**")
        else:
            remaining = max(0, int((expiry - now) / 60))
            lines.append(f"⏳ {user.mention} — {remaining} min(s) left")
    await interaction.response.send_message("\n".join(lines), ephemeral=True)

@bot.event
async def on_ready():
    await tree.sync()
    print(f"✅ Logged in as {bot.user}")

bot.run("MTQwMzAxNjc2OTk5NTgwMDU3Ng.GDU1yl.3MnBmu-woEjDpMrazhIhcaeLqbbvaKnBXcm1xk")
