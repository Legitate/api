BASE_URL = "https://studio-api.prod.suno.com"

# Core Generation & Feed
GENERATE_ENDPOINT = f"{BASE_URL}/api/generate/v2-web/"
FEED_ENDPOINT = f"{BASE_URL}/api/feed/v2"

# Billing & Account
BILLING_INFO_ENDPOINT = f"{BASE_URL}/api/billing/info/"
BILLING_FAQ_ENDPOINT = f"{BASE_URL}/api/billing/usage-plan-faq/"
BILLING_TABLE_ENDPOINT = f"{BASE_URL}/api/billing/usage-plan-web-table-comparison/"

# System & Checks
CHECK_ENDPOINT = f"{BASE_URL}/api/c/check"

# Video Generation Status
# Usage: VIDEO_STATUS_TEMPLATE.format(clip_id=job_id)
VIDEO_STATUS_TEMPLATE = f"{BASE_URL}/api/video/generate/{{clip_id}}/status/"
