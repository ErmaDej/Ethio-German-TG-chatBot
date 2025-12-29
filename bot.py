import logging
import asyncio
import os
from telethon import TelegramClient, events
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# User credentials from env
api_id = os.getenv("API_ID")
api_hash = os.getenv("API_HASH")
bot_token = os.getenv("BOT_TOKEN")

# setup logging
logging.basicConfig(level=logging.INFO)

# Ensure api_id is int
try:
    if api_id:
        api_id = int(api_id)
except ValueError:
    logging.error("API_ID must be an integer.")

# create telegram client
# Note: 'bot' is the session name. It will create a bot.session file.
try:
    if api_id and api_hash:
        client = TelegramClient('bot', api_id, api_hash)
    else:
        logging.error("API_ID or API_HASH not found in environment variables.")
        client = None
except Exception as e:
    logging.error(f"Failed to create TelegramClient: {e}")
    client = None

# create ai client
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")

if api_key:
    if base_url:
        ai_client = OpenAI(api_key=api_key, base_url=base_url)
    else:
        ai_client = OpenAI(api_key=api_key)
else:
    logging.warning("OPENAI_API_KEY not found. AI features may not work.")
    ai_client = None

async def main():
    if not client:
        logging.error("Telegram client is not initialized.")
        return

    if not bot_token:
        logging.error("BOT_TOKEN not found in environment variables.")
        return

    # start the client
    await client.start(bot_token=bot_token)

    # handler for /start command
    @client.on(events.NewMessage(pattern='/start'))
    async def start_handler(event):
        await event.respond("Hello! I am EthioGerman AI Chat Bot. How can I assist you today?")
        logging.info(f'Start command received from {event.sender_id}')

    # handler for /info command
    @client.on(events.NewMessage(pattern='/info'))
    async def info_handler(event):
        await event.respond("This AI Chatbot is created in Python with OpenAI API by Ermias Dejene [+251943075562].")
        logging.info(f'Info command received from {event.sender_id}')

    # handler for /help command
    @client.on(events.NewMessage(pattern='/help'))
    async def help_hander(event):
        help_text = (
            "Here are the commands you can use:\n"
            "/start - Start the bot\n"
            "/help - Get Help Information\n"
            "/info - Get Information about the Bot\n"
        )
        await event.respond(help_text)
        logging.info(f"Help command received from {event.sender_id}")

    # keyword based response handler
    @client.on(events.NewMessage)
    async def keyword_responder(event):
        # get the message text
        if not event.text:
             return
        message = event.text.lower()
        if message in ['/start', '/help', '/info']:
            return

        if not ai_client:
            return

        try:
            # get response from AI client
            # For OpenRouter, ensure model is correct. 
            response = ai_client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {
                        'role': 'user', "content": message
                    }
                ],
                max_tokens=128
            )

            # get content from response
            response_content = response.choices[0].message.content
            if response_content:
                await event.respond(response_content)
            logging.info(f"Message received from {event.sender_id}: {event.text}")
        except Exception as e:
            logging.error(f"Error getting response from OpenAI: {e}")
            # Optional: await event.respond("Sorry, I'm having trouble processing your request right now.")

    print("Bot is running...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped by user.")
    except Exception as e:
        print(f"An error occurred: {e}")
