# Discord Points Bot

## Overview
A Discord bot that rewards users with points for each message they send and allows them to spend those points in a virtual shop. The bot can assign roles as purchasable items.

## Features
- **Point System**: Users earn 1 point for every message they send
- **Shop System**: Users can view available items and their costs
- **Limited Stock**: Items can have limited quantities for flash offers (first come, first served)
- **Inventory System**: Track items that users purchase (non-role items)
- **Purchase Items**: Users can buy items with their points
- **Role Assignment**: Shop items can include Discord roles that are automatically assigned upon purchase
- **Admin Management**: Admins can view user inventories and remove items after delivery

## Commands (Slash Commands)
**User Commands:**
- `/points` - Check your current point balance
- `/shop` - View all available items in the shop
- `/inventory [user]` - View your inventory or another user's inventory
- `/buy <item_name>` - Purchase an item from the shop

**Admin Commands (Require Administrator permission):**
- `/additem <item_name> <price> [stock]` - Add an item to the shop with optional limited stock
- `/setstock <item_name> <stock>` - Set stock for an existing item (use -1 for unlimited)
- `/removeitem <item_name>` - Remove an item from the shop
- `/removefrominventory <user> <item_name> [amount]` - Remove items from a user's inventory (after giving them in-game)
- `/setpoints <user> <amount>` - Set a user's points to a specific amount

## Project Structure
- `bot.py` - Main bot code with Discord event handlers and commands
- `points.json` - Persistent storage for user points (created automatically)
- `shop.json` - Persistent storage for shop items (created automatically)
- `inventory.json` - Persistent storage for user inventories (created automatically)
- `requirements.txt` - Python dependencies

## Setup Requirements
- Discord Bot Token (set as `TOKEN` environment variable)
- **IMPORTANT**: Discord bot must have the following **Privileged Gateway Intents** enabled in the Discord Developer Portal:
  - ✅ Presence Intent (optional, can be disabled if not needed)
  - ✅ Server Members Intent (required for member-related features)
  - ✅ Message Content Intent (required for reading message content)
  
  To enable these:
  1. Go to https://discord.com/developers/applications/
  2. Select your application
  3. Go to the "Bot" section
  4. Scroll down to "Privileged Gateway Intents"
  5. Enable "Message Content Intent" and "Server Members Intent"
  6. Save changes
  7. Restart the bot

## Recent Changes (October 15, 2025)
- Fixed naming conflict between `shop` dictionary and `shop()` command function
- Renamed global shop dictionary to `shop_items`
- Updated all references to use the correct variable name
- Converted file from Windows (CRLF) to Unix (LF) line endings
- Installed discord.py and dependencies
- Converted all commands from prefix commands (`!`) to modern slash commands (`/`)
- Added admin commands for shop management (`/additem`, `/removeitem`)
- Added admin command to manage user points (`/setpoints`)
- Implemented persistent shop storage in `shop.json`
- Added inventory system to track user purchases
- Added `/inventory` command to view items
- Added `/removefrominventory` admin command to remove items after delivery
- Added limited stock system for flash offers
- Added `/setstock` command to manage item quantities
- Shop now displays stock status (unlimited, quantity, or out of stock)
