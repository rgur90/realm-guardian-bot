import discord
from keep_alive import keep_alive
keep_alive()
from discord import app_commands
from discord.ext import commands
import os
import json

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

if os.path.exists("points.json"):
    with open("points.json", "r") as f:
        points = json.load(f)
else:
    points = {}

if os.path.exists("shop.json"):
    with open("shop.json", "r") as f:
        shop_items = json.load(f)
        for item_name, item_data in shop_items.items():
            if isinstance(item_data, int):
                shop_items[item_name] = {"price": item_data, "stock": None}
else:
    shop_items = {
        "cookie": {"price": 10, "stock": None},
        "role-vip": {"price": 100, "stock": None}
    }

if os.path.exists("inventory.json"):
    with open("inventory.json", "r") as f:
        inventory = json.load(f)
else:
    inventory = {}

def save_points():
    with open("points.json", "w") as f:
        json.dump(points, f, indent=2)

def save_shop():
    with open("shop.json", "w") as f:
        json.dump(shop_items, f, indent=2)

def save_inventory():
    with open("inventory.json", "w") as f:
        json.dump(inventory, f, indent=2)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    user_id = str(message.author.id)
    points[user_id] = points.get(user_id, 0) + 1
    save_points()
    await bot.process_commands(message)

@bot.tree.command(name="points", description="Check your current points balance")
async def points_cmd(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    user_points = points.get(user_id, 0)
    await interaction.response.send_message(f"You have **{user_points}** points!", ephemeral=True)

@bot.tree.command(name="shop", description="View all available items in the shop")
async def shop_cmd(interaction: discord.Interaction):
    if not shop_items:
        await interaction.response.send_message("🛒 The shop is empty!")
        return
    
    items_list = []
    for item, data in shop_items.items():
        price = data["price"]
        stock = data["stock"]
        if stock is None:
            items_list.append(f"**{item}**: {price} points")
        elif stock > 0:
            items_list.append(f"**{item}**: {price} points | Stock: {stock}")
        else:
            items_list.append(f"**{item}**: {price} points | ❌ OUT OF STOCK")
    
    await interaction.response.send_message(f"🛒 **Shop**:\n" + "\n".join(items_list))

@bot.tree.command(name="inventory", description="View your inventory or another user's inventory")
@app_commands.describe(user="The user whose inventory to view (leave empty for your own)")
async def inventory_cmd(interaction: discord.Interaction, user: discord.Member = None):
    target_user = user if user else interaction.user
    user_id = str(target_user.id)
    
    user_inventory = inventory.get(user_id, {})
    
    if not user_inventory:
        await interaction.response.send_message(f"🎒 **{target_user.display_name}** has no items in their inventory.")
        return
    
    items_list = "\n".join([f"**{item}** x{count}" for item, count in user_inventory.items()])
    await interaction.response.send_message(f"🎒 **{target_user.display_name}'s Inventory**:\n{items_list}")

@bot.tree.command(name="buy", description="Purchase an item from the shop")
@app_commands.describe(item_name="The name of the item you want to buy")
async def buy_cmd(interaction: discord.Interaction, item_name: str):
    user_id = str(interaction.user.id)

    if item_name not in shop_items:
        await interaction.response.send_message("❌ That item does not exist.", ephemeral=True)
        return

    item_data = shop_items[item_name]
    cost = item_data["price"]
    stock = item_data["stock"]
    
    if stock is not None and stock <= 0:
        await interaction.response.send_message("❌ This item is out of stock!", ephemeral=True)
        return

    user_points = points.get(user_id, 0)

    if user_points < cost:
        await interaction.response.send_message("❌ You don't have enough points.", ephemeral=True)
        return

    points[user_id] -= cost
    save_points()
    
    if stock is not None:
        shop_items[item_name]["stock"] -= 1
        save_shop()

    if item_name.startswith("role-"):
        role_name = item_name.replace("role-", "")
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if role:
            await interaction.user.add_roles(role)
            await interaction.response.send_message(f"✅ You bought the **{role.name}** role!")
        else:
            await interaction.response.send_message("⚠️ Role not found.", ephemeral=True)
    else:
        if user_id not in inventory:
            inventory[user_id] = {}
        inventory[user_id][item_name] = inventory[user_id].get(item_name, 0) + 1
        save_inventory()
        
        stock_msg = ""
        if stock is not None:
            remaining = shop_items[item_name]["stock"]
            if remaining > 0:
                stock_msg = f" ({remaining} left in stock)"
            else:
                stock_msg = " (LAST ONE!)"
        
        await interaction.response.send_message(f"✅ You bought **{item_name}**!{stock_msg} Check your inventory with `/inventory`")

@bot.tree.command(name="additem", description="[ADMIN] Add an item to the shop")
@app_commands.describe(
    item_name="The name of the item",
    price="The price in points",
    stock="Stock quantity (leave empty for unlimited)"
)
@app_commands.default_permissions(administrator=True)
async def additem_cmd(interaction: discord.Interaction, item_name: str, price: int, stock: int = None):
    if price < 0:
        await interaction.response.send_message("❌ Price must be 0 or greater.", ephemeral=True)
        return
    
    if stock is not None and stock < 0:
        await interaction.response.send_message("❌ Stock must be 0 or greater.", ephemeral=True)
        return
    
    shop_items[item_name] = {"price": price, "stock": stock}
    save_shop()
    
    stock_msg = f"unlimited stock" if stock is None else f"{stock} in stock"
    await interaction.response.send_message(f"✅ Added **{item_name}** to the shop for **{price}** points ({stock_msg})!")

@bot.tree.command(name="setstock", description="[ADMIN] Set the stock of an existing item")
@app_commands.describe(
    item_name="The name of the item",
    stock="Stock quantity (use -1 for unlimited)"
)
@app_commands.default_permissions(administrator=True)
async def setstock_cmd(interaction: discord.Interaction, item_name: str, stock: int):
    if item_name not in shop_items:
        await interaction.response.send_message("❌ That item doesn't exist in the shop.", ephemeral=True)
        return
    
    if stock == -1:
        shop_items[item_name]["stock"] = None
        await interaction.response.send_message(f"✅ Set **{item_name}** stock to unlimited!")
    else:
        if stock < 0:
            await interaction.response.send_message("❌ Stock must be 0 or greater (or -1 for unlimited).", ephemeral=True)
            return
        shop_items[item_name]["stock"] = stock
        await interaction.response.send_message(f"✅ Set **{item_name}** stock to **{stock}**!")
    
    save_shop()

@bot.tree.command(name="removeitem", description="[ADMIN] Remove an item from the shop")
@app_commands.describe(item_name="The name of the item to remove")
@app_commands.default_permissions(administrator=True)
async def removeitem_cmd(interaction: discord.Interaction, item_name: str):
    if item_name not in shop_items:
        await interaction.response.send_message("❌ That item doesn't exist in the shop.", ephemeral=True)
        return
    
    del shop_items[item_name]
    save_shop()
    await interaction.response.send_message(f"✅ Removed **{item_name}** from the shop!")

@bot.tree.command(name="removefrominventory", description="[ADMIN] Remove an item from a user's inventory")
@app_commands.describe(
    user="The user to remove the item from",
    item_name="The name of the item to remove",
    amount="How many to remove (default: 1)"
)
@app_commands.default_permissions(administrator=True)
async def removefrominv_cmd(interaction: discord.Interaction, user: discord.Member, item_name: str, amount: int = 1):
    user_id = str(user.id)
    
    if user_id not in inventory or item_name not in inventory[user_id]:
        await interaction.response.send_message(f"❌ **{user.display_name}** doesn't have **{item_name}** in their inventory.", ephemeral=True)
        return
    
    current_amount = inventory[user_id][item_name]
    
    if amount >= current_amount:
        del inventory[user_id][item_name]
        if not inventory[user_id]:
            del inventory[user_id]
        await interaction.response.send_message(f"✅ Removed all **{item_name}** from **{user.display_name}**'s inventory!")
    else:
        inventory[user_id][item_name] -= amount
        await interaction.response.send_message(f"✅ Removed **{amount}x {item_name}** from **{user.display_name}**'s inventory! ({inventory[user_id][item_name]} remaining)")
    
    save_inventory()

@bot.tree.command(name="setpoints", description="[ADMIN] Set points for a user")
@app_commands.describe(
    user="The user to set points for",
    amount="The amount of points to set"
)
@app_commands.default_permissions(administrator=True)
async def setpoints_cmd(interaction: discord.Interaction, user: discord.Member, amount: int):
    if amount < 0:
        await interaction.response.send_message("❌ Points must be 0 or greater.", ephemeral=True)
        return
    
    user_id = str(user.id)
    points[user_id] = amount
    save_points()
    await interaction.response.send_message(f"✅ Set **{user.display_name}**'s points to **{amount}**!")

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")
    print(f"Bot is online as {bot.user}")

bot.run(os.getenv("TOKEN"))
