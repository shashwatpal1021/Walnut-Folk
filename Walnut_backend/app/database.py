from supabase import create_client, Client
from dotenv import load_dotenv
import os

load_dotenv()

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_SERVICE_ROLE")
supabase: Client = create_client(supabase_url, supabase_key)

# Create a function to initialize the database table if it doesn't exist
async def init_db():
    # This is just a placeholder - Supabase handles table creation through migrations
    # You would typically create your tables through Supabase's interface
    pass