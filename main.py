# main.py - Updated for Comprehensive Multi-Account CPA Grip Details
from flask import Flask, request, jsonify
from firebase_admin import credentials, firestore, initialize_app
from datetime import datetime, timedelta
import os
import json
import random
import asyncio # For async operations with Firestore
import requests # Added for making actual HTTP requests if needed later

# --- Configuration ---
# IMPORTANT: Configure your CPA Grip accounts with all necessary details.
# This environment variable should contain a JSON string representing a list of your accounts.
# Each account object must include: user_id, pub_key, api_key, rss_url, json_url,
# csv_url, leadcheck_url, and custom_domain.
#
# Example for your environment variable (e.g., in .bashrc, .zshrc, or your deployment config):
# export CPA_GRIP_ACCOUNTS_CONFIG='[
#     {
#         "id": "Account A (Main)",
#         "user_id": "user123",
#         "pub_key": "pubkey_A",
#         "api_key": "api_key_A_12345",
#         "rss_url": "https://cpagrip.com/rss/offers_A.xml",
#         "json_url": "https://cpagrip.com/api/v1/offers_A.json",
#         "csv_url": "https://cpagrip.com/csv/conversions_A.csv",
#         "leadcheck_url": "https://cpagrip.com/leadcheck/A",
#         "custom_domain": "offers.mydomainA.com"
#     },
#     {
#         "id": "Account B (Gaming)",
#         "user_id": "user456",
#         "pub_key": "pubkey_B",
#         "api_key": "api_key_B_67890",
#         "rss_url": "https://cpagrip.com/rss/offers_B.xml",
#         "json_url": "https://cpagrip.com/api/v1/offers_B.json",
#         "csv_url": "https://cpagrip.com/csv/conversions_B.csv",
#         "leadcheck_url": "https://cpagrip.com/leadcheck/B",
#         "custom_domain": "gaming.mydomainB.com"
#     }
#     // Add your other 3 accounts here following the same structure
# ]'
CPA_GRIP_ACCOUNTS_CONFIG_STR = os.environ.get("CPA_GRIP_ACCOUNTS_CONFIG")

# Parse the JSON string into a Python list of dictionaries
CPA_GRIP_ACCOUNTS = []
if CPA_GRIP_ACCOUNTS_CONFIG_STR:
    try:
        CPA_GRIP_ACCOUNTS = json.loads(CPA_GRIP_ACCOUNTS_CONFIG_STR)
        print(f"Loaded {len(CPA_GRIP_ACCOUNTS)} CPA Grip accounts.")
    except json.JSONDecodeError as e:
        print(f"Error decoding CPA_GRIP_ACCOUNTS_CONFIG: {e}. Please ensure it's valid JSON.")
        CPA_GRIP_ACCOUNTS = []
else:
    print("Warning: CPA_GRIP_ACCOUNTS_CONFIG environment variable not set. Using dummy account.")
    # Fallback to a single dummy account for local testing if env var not set
    CPA_GRIP_ACCOUNTS = [{
        "id": "Dummy Account",
        "user_id": "dummyuser",
        "pub_key": "dummypub",
        "api_key": "dummy_api_key_123",
        "rss_url": "http://example.com/rss",
        "json_url": "http://example.com/json",
        "csv_url": "http://example.com/csv",
        "leadcheck_url": "http://example.com/leadcheck",
        "custom_domain": "dummy.example.com"
    }]


# --- Initialize Flask App ---
app = Flask(__name__)

# --- Firebase Initialization ---
# Load Firebase credentials from environment variable
# The value of FIREBASE_SERVICE_ACCOUNT_KEY should be the entire JSON content
# of your Firebase service account key file, as a single string.
firebase_service_account_key_json = os.environ.get('FIREBASE_SERVICE_ACCOUNT_KEY')

db = None # Initialize db as None, will be set if Firebase initializes successfully

if firebase_service_account_key_json:
    try:
        # Parse the JSON string into a Python dictionary
        cred_dict = json.loads(firebase_service_account_key_json)
        cred = credentials.Certificate(cred_dict)
        initialize_app(cred)
        db = firestore.client()
        print("Firebase initialized successfully from environment variable.")
    except json.JSONDecodeError as e:
        print(f"Error decoding FIREBASE_SERVICE_ACCOUNT_KEY JSON: {e}. Please ensure it's valid JSON.")
        # In a production app, you might want to raise an error or exit if Firebase is mandatory
    except Exception as e:
        print(f"Error initializing Firebase Admin SDK: {e}")
        # In a production app, you might want to raise an error or exit if Firebase is mandatory
else:
    print("Warning: FIREBASE_SERVICE_ACCOUNT_KEY environment variable not set. Firebase not initialized.")
    # In a production app, you might want to raise an error or exit if Firebase is mandatory

# Firestore collection reference for dashboard data
DASHBOARD_COLLECTION = "dashboard" # This is a conceptual collection name.
                                  # The actual path will be artifacts/{app_id}/users/{user_id}/dashboard_data

# --- Helper Data for Simulation ---
OFFER_TYPES = ['Credit Card Submit', 'Pin Submit', 'Mobile Install', 'Email Submit', 'Survey', 'Download']
COUNTRIES = ['US', 'CA', 'GB', 'AU', 'DE', 'FR', 'BR', 'IN', 'JP', 'MX', 'NG', 'PH', 'ES', 'IT']
PLATFORMS = ['Google Ads', 'Facebook Ads', 'TikTok Ads', 'Native Ads', 'SEO', 'Email Marketing']

# --- Helper Functions (Simulated CPA Grip API Calls) ---
def _simulate_cpa_grip_offers(account_details):
    """
    Simulates fetching a list of available offers from CPA Grip for a specific account.
    In a real application, this would make an HTTP request to CPA Grip's API
    using the provided account_details (e.g., account_details['json_url'] for offers).
    """
    account_id = account_details['id']
    api_key_prefix = account_details['api_key'][:5] if account_details['api_key'] else "N/A"
    print(f"Simulating offers for account: {account_id} (using API Key: {api_key_prefix}...)")

    # In a real scenario, you'd use requests.get(account_details['json_url'], headers={'Authorization': f'Bearer {account_details["api_key"]}'})
    # and parse the JSON response.
    offers = []
    num_offers = random.randint(5, 15) # Simulate varying number of offers per account
    for i in range(num_offers):
        offer = {
            "offer_id": f"{account_id.replace(' ', '_').lower()}_offer_{i+1}_{random.randint(100,999)}",
            "name": f"{OFFER_TYPES[random.randint(0, len(OFFER_TYPES)-1)]} - {COUNTRIES[random.randint(0, len(COUNTRIES)-1)]} Offer {i+1}",
            "country": COUNTRIES[random.randint(0, len(COUNTRIES)-1)],
            "payout": round(random.uniform(1.00, 15.00), 2),
            "description": f"A high-converting offer for {COUNTRIES[random.randint(0, len(COUNTRIES)-1)]} users from {account_id}.",
            "link": f"{account_details['custom_domain']}/offers/view?id={random.randint(1000, 9999)}" # Use custom domain
        }
        offers.append(offer)
    return offers

def _simulate_cpa_grip_conversions(account_details, since_minutes=5):
    """
    Simulates fetching recent conversions from CPA Grip for a specific account.
    In a real application, this would make an HTTP request to CPA Grip's API
    (e.g., account_details['csv_url'] or a specific conversions API endpoint).
    """
    account_id = account_details['id']
    api_key_prefix = account_details['api_key'][:5] if account_details['api_key'] else "N/A"
    print(f"Simulating conversions for account: {account_id} (using API Key: {api_key_prefix}...)")

    # In a real scenario, you'd use requests.get(account_details['csv_url'] or other API endpoint)
    # and parse the response (CSV, JSON, etc.).
    conversions = []
    now = datetime.utcnow()
    num_conversions = random.randint(0, 7) # Simulate 0-7 conversions per call
    for _ in range(num_conversions):
        conversion_time = now - timedelta(minutes=random.uniform(0, since_minutes))
        offer_type = OFFER_TYPES[random.randint(0, len(OFFER_TYPES)-1)]
        country = COUNTRIES[random.randint(0, len(COUNTRIES)-1)]
        payout = round(random.uniform(0.75, 10.00), 2)
        conversions.append({
            "conversion_id": f"conv_{account_id.replace(' ', '_').lower()}_{os.urandom(4).hex()}",
            "offer_name": f"{offer_type} - {country} Offer",
            "payout": payout,
            "country": country,
            "timestamp": conversion_time.isoformat(timespec='seconds') + "Z", # UTC ISO format
            "status": "completed",
            "account_id": account_id # Tag conversion with account ID
        })
    return conversions

# --- API Endpoints ---

@app.route('/api/offers', methods=['GET'])
def get_offers():
    """
    Fetches and returns a list of available CPA offers for a specific account, or all.
    Query parameters:
        account_id (optional): The ID of the CPA Grip account to fetch offers from.
                               If not provided, returns offers from the first configured account.
    """
    if not db:
        return jsonify({"error": "Firestore not initialized. Check server logs for details."}), 500

    requested_account_id = request.args.get('account_id')

    target_account = None
    if requested_account_id:
        for acc in CPA_GRIP_ACCOUNTS:
            if acc['id'] == requested_account_id:
                target_account = acc
                break
        if not target_account:
            return jsonify({"error": f"CPA Grip account '{requested_account_id}' not found in configuration."}), 404
    elif CPA_GRIP_ACCOUNTS:
        target_account = CPA_GRIP_ACCOUNTS[0] # Default to the first configured account
    else:
        return jsonify({"error": "No CPA Grip accounts configured."}), 500

    try:
        offers = _simulate_cpa_grip_offers(target_account)
        return jsonify(offers), 200
    except Exception as e:
        print(f"Error fetching offers for account {target_account['id']}: {e}")
        return jsonify({"error": f"Failed to fetch offers: {str(e)}"}), 500

@app.route('/api/conversions', methods=['GET'])
async def get_conversions():
    """
    Fetches recent conversions for specified CPA Grip accounts (or all)
    and updates dashboard data in Firestore.
    Query parameters:
        userId (required): The ID of the user whose dashboard data is being updated.
        appId (required): The application ID for Firestore path.
        account_id (optional): The ID of a specific CPA Grip account to process.
                               If not provided, processes conversions for ALL configured accounts.
    """
    if not db:
        return jsonify({"error": "Firestore not initialized. Check server logs for details."}), 500

    user_id = request.args.get('userId')
    app_id = request.args.get('appId')
    requested_account_id = request.args.get('account_id')

    if not user_id or not app_id:
        return jsonify({"error": "userId and appId are required query parameters."}), 400

    accounts_to_process = []
    if requested_account_id:
        found = False
        for acc in CPA_GRIP_ACCOUNTS:
            if acc['id'] == requested_account_id:
                accounts_to_process.append(acc)
                found = True
                break
        if not found:
            return jsonify({"error": f"CPA Grip account '{requested_account_id}' not found in configuration."}), 404
    else:
        accounts_to_process = CPA_GRIP_ACCOUNTS # Process all accounts if no specific one requested

    if not accounts_to_process:
        return jsonify({"message": "No CPA Grip accounts configured to process."}), 200

    try:
        # Construct the Firestore document reference using the provided app_id and user_id
        dashboard_doc_ref = db.collection(f'artifacts/{app_id}/users/{user_id}/dashboard_data').document('dashboard_data')

        # Fetch current dashboard data
        dashboard_doc = await dashboard_doc_ref.get()
        current_data = dashboard_doc.to_dict() if dashboard_doc.exists else {
            "totalRevenue": 0,
            "totalLeads": 0,
            "totalConversions": 0,
            "dailyRevenue": {},
            "monthlyRevenue": {},
            "cpaAccountsData": {} # New field to hold per-account data
        }

        overall_total_revenue_increase = 0
        overall_total_leads_increase = 0
        overall_total_conversions_increase = 0

        # Initialize cpaAccountsData if it doesn't exist
        if "cpaAccountsData" not in current_data:
            current_data["cpaAccountsData"] = {}

        for account_details in accounts_to_process:
            account_id = account_details['id']

            recent_conversions = _simulate_cpa_grip_conversions(account_details, since_minutes=5)

            # Ensure the account's data structure exists in cpaAccountsData
            if account_id not in current_data["cpaAccountsData"]:
                current_data["cpaAccountsData"][account_id] = {
                    "totalRevenue": 0,
                    "totalLeads": 0,
                    "totalConversions": 0,
                    "offers": [], # Live stream events for this account (named 'offers' in frontend)
                    "leads": [],  # Lead data for this account
                    "platforms": {} # Platform data for this account
                }

            account_data = current_data["cpaAccountsData"][account_id]

            account_revenue_increase = 0
            account_leads_increase = 0
            account_conversions_increase = 0
            live_stream_events_to_add = []
            leads_to_add = []
            platforms_updates = {}

            for conv in recent_conversions:
                account_revenue_increase += conv['payout']
                account_conversions_increase += 1

                # Simulate a lead for each conversion
                account_leads_increase += 1
                leads_to_add.append({
                    "id": f"lead_{conv['conversion_id']}",
                    "offerName": conv['offer_name'],
                    "country": conv['country'],
                    "status": "Converted",
                    "timestamp": conv['timestamp'],
                    "revenue": conv['payout'],
                    "accountId": conv['account_id'] # Tag lead with account ID
                })

                # Add to live stream events (which are stored in 'offers' array in frontend)
                live_stream_events_to_add.append({
                    "name": conv['offer_name'],
                    "country": conv['country'],
                    "payout": conv['payout'],
                    "timestamp": conv['timestamp'],
                    "accountId": conv['account_id'] # Tag event with account ID
                })

                # Simulate platform data update
                platform_name = PLATFORMS[random.randint(0, len(PLATFORMS)-1)] # Random platform
                if platform_name not in platforms_updates:
                    platforms_updates[platform_name] = {"clicks": 0, "conversions": 0, "revenue": 0}
                platforms_updates[platform_name]["clicks"] += random.randint(1, 5) # Simulate clicks
                platforms_updates[platform_name]["conversions"] += 1
                platforms_updates[platform_name]["revenue"] += conv['payout']

            # Update overall totals
            overall_total_revenue_increase += account_revenue_increase
            overall_total_leads_increase += account_leads_increase
            overall_total_conversions_increase += account_conversions_increase

            # Update account-specific data
            account_data["totalRevenue"] += account_revenue_increase
            account_data["totalLeads"] += account_leads_increase
            account_data["totalConversions"] += account_conversions_increase
            account_data["offers"].extend(live_stream_events_to_add) # Use extend for lists
            account_data["leads"].extend(leads_to_add) # Use extend for lists

            # Merge platform updates for this account
            for platform_name, metrics in platforms_updates.items():
                if platform_name not in account_data["platforms"]:
                    account_data["platforms"][platform_name] = {"clicks": 0, "conversions": 0, "revenue": 0}
                account_data["platforms"][platform_name]["clicks"] += metrics['clicks']
                account_data["platforms"][platform_name]["conversions"] += metrics['conversions']
                account_data["platforms"][platform_name]["revenue"] += metrics['revenue']

        # Update daily and monthly revenue for the overall dashboard
        now_utc = datetime.utcnow()
        today_str = now_utc.strftime('%Y-%m-%d')
        month_str = now_utc.strftime('%Y-%m')

        current_daily_revenue = current_data.get('dailyRevenue', {})
        current_monthly_revenue = current_data.get('monthlyRevenue', {})

        current_daily_revenue[today_str] = current_daily_revenue.get(today_str, 0) + overall_total_revenue_increase
        current_monthly_revenue[month_str] = current_monthly_revenue.get(month_str, 0) + overall_total_revenue_increase

        # Prepare the final update data for Firestore
        update_data = {
            "totalRevenue": firestore.Increment(overall_total_revenue_increase),
            "totalLeads": firestore.Increment(overall_total_leads_increase),
            "totalConversions": firestore.Increment(overall_total_conversions_increase),
            "dailyRevenue": current_daily_revenue,
            "monthlyRevenue": current_monthly_revenue,
            "cpaAccountsData": current_data["cpaAccountsData"] # Update the entire map
        }

        await dashboard_doc_ref.set(update_data, merge=True)

        return jsonify({
            "message": "Conversions processed and dashboard data updated.",
            "new_conversions_count": overall_total_conversions_increase,
            "total_revenue_added": overall_total_revenue_increase,
            "accounts_processed": [acc['id'] for acc in accounts_to_process]
        }), 200

    except Exception as e:
        print(f"Error processing conversions: {e}")
        return jsonify({"error": f"Failed to process conversions: {str(e)}"}), 500

@app.route('/')
def home():
    return "CPA Grip Backend API is running! (Comprehensive Multi-Account Enabled)"

if __name__ == '__main__':
    # For local development, run with: python main.py
    # For production, use a WSGI server like Gunicorn: gunicorn -w 4 -b 0.0.0.0:8000 main:app
    app.run(debug=True, host='0.0.0.0', port=5000)
