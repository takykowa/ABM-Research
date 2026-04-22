import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY   = os.getenv("ANTHROPIC_API_KEY")
AIRTABLE_TOKEN      = os.getenv("AIRTABLE_TOKEN")
APOLLO_API_KEY      = os.getenv("APOLLO_API_KEY")
CLEARBIT_API_KEY    = os.getenv("CLEARBIT_API_KEY")
CRUNCHBASE_API_KEY  = os.getenv("CRUNCHBASE_API_KEY")
PERPLEXITY_API_KEY  = os.getenv("PERPLEXITY_API_KEY")

AIRTABLE_BASE_ID    = os.getenv("AIRTABLE_BASE_ID", "appBajpEKe3O7RZzZ")
AIRTABLE_TABLE_ID   = os.getenv("AIRTABLE_TABLE_ID", "tblxEUWhFCUH1R8pU")

CLAUDE_MODEL        = "claude-sonnet-4-6"

# ICP score tiers
TIER_HOT    = 85
TIER_WARM   = 65
TIER_NURTURE = 45

CSV_PATH = "../Working docs/Accounts_list_clean.csv"
PDF_OUTPUT_DIR = "output/pdfs"
