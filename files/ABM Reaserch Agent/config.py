import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
CLAY_API_KEY = os.getenv("CLAY_API_KEY")

AIRTABLE_BASE_ID = "appBajpEKe3O7RZzZ"
AIRTABLE_TABLE_ID = "tblxEUWhFCUH1R8pU"

CLAUDE_MODEL = "claude-sonnet-4-6"
PERPLEXITY_MODEL = "sonar-pro"

# Статус записей для обработки
STATUS_TO_RESEARCH = "To Research"
STATUS_DONE = "Researched"
