#!/usr/bin/env python3
"""
UniEraX Creator Engine - Environment & Supabase Configuration Validator
"""

import os
import sys

def check_env():
    print("=" * 60)
    print("UniEraX Creator Engine — Environment Configuration Validator")
    print("=" * 60)

    env_file = os.path.exists(".env") or os.path.exists("apps/api/.env")
    print(f"[INFO] .env file detected: {env_file}")

    required_vars = [
        "APP_ENV",
        "DATABASE_URL",
        "ALLOWED_ORIGINS",
        "MEDIA_STORAGE_ROOT"
    ]

    optional_remote_supabase = [
        "SUPABASE_URL",
        "SUPABASE_PUBLISHABLE_KEY",
        "SUPABASE_SERVICE_ROLE_KEY"
    ]

    missing_core = []
    for var in required_vars:
        val = os.getenv(var)
        if not val:
            missing_core.append(var)
        else:
            print(f"[OK] {var} is set ({val})")

    print("\n--- Remote Supabase Integration Check ---")
    supabase_ready = True
    for var in optional_remote_supabase:
        val = os.getenv(var)
        if not val or "your-project" in val:
            print(f"[PENDING] {var} is not configured or uses placeholder.")
            supabase_ready = False
        else:
            # Mask sensitive values
            masked = val[:6] + "..." + val[-4:] if len(val) > 10 else "***"
            print(f"[OK] {var} is configured ({masked})")

    if not supabase_ready:
        print("\n[NOTE] Remote Supabase credentials not yet supplied.")
        print("  -> System will run in LOCAL VERIFIED MODE using local async SQLite persistence.")
        print("  -> When ready to connect to remote Supabase, populate SUPABASE_URL,")
        print("     SUPABASE_PUBLISHABLE_KEY, and SUPABASE_SERVICE_ROLE_KEY in .env.")
    else:
        print("\n[SUCCESS] Remote Supabase credentials present and ready.")

    print("=" * 60)
    return True

if __name__ == "__main__":
    check_env()
