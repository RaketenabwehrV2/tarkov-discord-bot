import discord
from discord.ext import commands
from discord import app_commands

from config import BOT_TOKEN
from price_service import get_live_price, update_prices, search_items

# 🔹 Merkt sich letzte Suchergebnisse pro User
LAST_SEARCH = {}

# Intents
intents = discord.Intents.default()
intents.message_content = True

# Bot
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    update_prices()
    await bot.tree.sync()
    print(f"✅ Bot online als {bot.user}")


# =======================
# !price TEXT COMMAND
# =======================
@bot.command()
async def price(ctx, *, item: str):
    user_id = ctx.author.id

    # 🔢 Nummern-Auswahl (!price 2)
    if item.isdigit():
        if user_id not in LAST_SEARCH:
            await ctx.send("❌ Keine vorherige Suche gefunden.")
            return

        index = int(item) - 1
        results = LAST_SEARCH[user_id]

        if index < 0 or index >= len(results):
            await ctx.send("❌ Ungültige Auswahl.")
            return

        item_name = results[index]
        price = get_live_price(item_name)

        embed = discord.Embed(
            title=f"💰 {item_name.upper()}",
            color=0x2ecc71
        )
        embed.add_field(
            name="Preis (24h Ø)",
            value=f"{price:,}₽",
            inline=False
        )
        embed.set_footer(text="Quelle: Community-Daten")
        await ctx.send(embed=embed)
        return

    # 🔍 Suche starten
    matches = search_items(item)

    if not matches:
        await ctx.send("❌ Kein Item gefunden.")
        return

    # 🔎 Mehrdeutig → Auswahl anzeigen
    if len(matches) > 1:
        LAST_SEARCH[user_id] = matches

        msg = "🔎 **Mehrere Treffer gefunden:**\n"
        for i, name in enumerate(matches, start=1):
            msg += f"{i}️⃣ {name}\n"

        msg += "\n➡️ Antworte mit `!price <nummer>`"
        await ctx.send(msg)
        return

    # ✅ Genau ein Treffer
    item_name = matches[0]
    price = get_live_price(item_name)

    embed = discord.Embed(
        title=f"💰 {item_name.upper()}",
        color=0x2ecc71
    )
    embed.add_field(
        name="Preis (24h Ø)",
        value=f"{price:,}₽",
        inline=False
    )
    embed.set_footer(text="Quelle: Community-Daten")
    await ctx.send(embed=embed)


# =======================
# /price SLASH COMMAND
# =======================
@bot.tree.command(name="price", description="Zeigt den aktuellen Flea-Market-Preis")
@app_commands.describe(item="Item-Name oder Suchbegriff")
async def slash_price(interaction: discord.Interaction, item: str):
    matches = search_items(item)

    if not matches:
        await interaction.response.send_message(
            "❌ Kein Item gefunden.", ephemeral=True
        )
        return

    if len(matches) > 1:
        msg = "🔎 **Mehrere Treffer gefunden:**\n"
        for i, name in enumerate(matches, start=1):
            msg += f"{i}️⃣ {name}\n"

        msg += "\n➡️ Bitte genauer suchen"
        await interaction.response.send_message(msg, ephemeral=True)
        return

    item_name = matches[0]
    price = get_live_price(item_name)

    embed = discord.Embed(
        title=f"💰 {item_name.upper()}",
        color=0x2ecc71
    )
    embed.add_field(
        name="Preis (24h Ø)",
        value=f"{price:,}₽",
        inline=False
    )
    embed.set_footer(text="Quelle: Community-Daten")

    await interaction.response.send_message(embed=embed)


# 🔴 BOT STARTEN
bot.run(BOT_TOKEN)


