"""Central configuration for PhishGuard AI."""

from pathlib import Path

APP_NAME = "PhishGuard AI"
APP_TAGLINE = "AI-Powered Phishing & Suspicious Message Detection System"
APP_VERSION = "1.0.0"
INTERNSHIP_LABEL = "Google AI/ML Virtual Internship Project"

# Directory paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
ASSETS_DIR = BASE_DIR / "assets"

# Dataset & artifact paths
DATASET_FILENAME = "Phishing_Email.csv"
DATASET_PATH = DATA_DIR / DATASET_FILENAME
DATASET_DOWNLOAD_URL = (
    "https://huggingface.co/datasets/zefang-liu/phishing-email-dataset/resolve/main/Phishing_Email.csv"
)
DATASET_SOURCE_URL = "https://www.kaggle.com/datasets/subhajournal/phishingemails"
DATASET_MIRROR_URL = "https://huggingface.co/datasets/zefang-liu/phishing-email-dataset"
DATASET_LICENSE = "GNU Lesser General Public License v3.0 (LGPL-3.0)"
DATASET_NAME = "Phishing Email Detection Dataset (Phishing_Email.csv)"

MODEL_PATH = MODELS_DIR / "phishguard_pipeline.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"
LOGO_PATH = ASSETS_DIR / "logo.svg"

# Dataset schema & label mapping
RAW_TEXT_COLUMN = "Email Text"
RAW_LABEL_COLUMN = "Email Type"
LABEL_MAPPING = {
    "Safe Email": 0,
    "Phishing Email": 1,
}
INV_LABEL_MAPPING = {
    0: "LEGITIMATE",
    1: "PHISHING / SUSPICIOUS",
}
DATASET_CLASS_NAMES = {
    0: "Safe Email",
    1: "Phishing Email",
}

# Reproducible ML training parameters
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Input validation constraints
MIN_MESSAGE_LENGTH = 5
MAX_MESSAGE_LENGTH = 15000

# Suspicious-pattern rule categories (kept strictly distinct from ML probabilities)
SUSPICIOUS_PATTERNS = [
    {
        "category": "Urgency & Time Pressure",
        "severity": "high",
        "description": "Pressures the recipient to act immediately to bypass careful verification.",
        "patterns": [
            r"\burgent(?:ly)?\b",
            r"\bimmediate(?:ly)?\s+(?:action|attention|response|verification)\b",
            r"\bact\s+now\b",
            r"\bwithin\s+\d+\s+(?:hours?|minutes?|days?)\b",
            r"\bfinal\s+(?:warning|notice|reminder)\b",
            r"\bexpires?\s+(?:today|soon|in\s+\d+)\b",
            r"\brespond\s+immediately\b",
        ],
    },
    {
        "category": "Account Suspension or Security Alert",
        "severity": "high",
        "description": "Threatens account lock, suspension, or unauthorized access to trigger panic.",
        "patterns": [
            r"\baccount\s+(?:has\s+been\s+)?(?:suspended|locked|disabled|compromised|restricted|terminated|deactivated)\b",
            r"\bunauthorized\s+(?:login|access|activity|transaction|sign-?in)\b",
            r"\bunusual\s+(?:activity|sign-?in|login)\b",
            r"\bverify\s+your\s+account\b",
            r"\bconfirm\s+your\s+identity\b",
            r"\brestore\s+(?:your\s+)?access\b",
            r"\bsecurity\s+alert\b",
        ],
    },
    {
        "category": "Credential, Password & OTP Harvesting",
        "severity": "high",
        "description": "Requests passwords, PINs, OTPs, or sensitive login credentials.",
        "patterns": [
            r"\b(?:enter|confirm|verify|update|reset|provide|share)\s+(?:your\s+)?(?:password|passcode|pin|otp|one-?time\s+password|verification\s+code|login\s+credentials)\b",
            r"\b(?:otp|one-?time\s+password|security\s+code)\b",
            r"\bpassword\s+(?:expired|reset|verification)\b",
            r"\bssn\b|\bsocial\s+security\b",
            r"\bcvv\b|\bcard\s+number\b|\bbank\s+account\s+(?:number|details)\b",
        ],
    },
    {
        "category": "Financial Demand & Payment Lure",
        "severity": "medium",
        "description": "References unexpected invoices, wire transfers, refunds, or urgent payments.",
        "patterns": [
            r"\bwire\s+transfer\b",
            r"\bpayment\s+(?:failed|declined|overdue|pending|required)\b",
            r"\boverdue\s+invoice\b",
            r"\bclaim\s+(?:your\s+)?(?:refund|tax\s+refund|rebate)\b",
            r"\bcredit\s+card\s+(?:details|verification|suspended)\b",
            r"\bgift\s+card\b",
            r"\bcrypto(?:currency)?\s+wallet\b",
        ],
    },
    {
        "category": "Unexpected Prize or Windfall Claim",
        "severity": "medium",
        "description": "Promises lottery winnings, cash prizes, or free rewards with claim steps.",
        "patterns": [
            r"\bcongratulations[,!]?\s+you(?:'ve|\s+have)?\s+(?:won|been\s+selected)\b",
            r"\bclaim\s+your\s+(?:prize|reward|winnings|bonus|gift)\b",
            r"\blottery\b|\bjackpot\b|\bsweepstakes\b",
            r"\bfree\s+(?:gift|voucher|iphone|reward)\b",
            r"\bselected\s+as\s+(?:a\s+)?winner\b",
        ],
    },
    {
        "category": "Suspicious Link & Call-to-Action Language",
        "severity": "medium",
        "description": "Directs the user to click unverified links, shortened URLs, or external forms.",
        "patterns": [
            r"\bclick\s+(?:here|the\s+link|below)\b",
            r"\bfollow\s+this\s+link\b",
            r"\blog\s*in\s+(?:here|below|via\s+this\s+link)\b",
            r"https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|ow\.ly|rb\.gy)/\S+",
            r"https?://[^\s<>\"']+",
        ],
    },
]

# Sample messages strictly marked as synthetic demonstration examples
SAMPLE_MESSAGES = [
    {
        "id": "bank_alert",
        "title": "Suspicious Bank Account Alert",
        "category": "Synthetic Phishing Example",
        "expected_hint": "Suspicious pattern example",
        "text": (
            "URGENT SECURITY ALERT: Your Apex Bank online account has been temporarily restricted "
            "due to an unauthorized login attempt from an unrecognized device. "
            "You must verify your identity within 24 hours or your account will be permanently suspended. "
            "Click here to confirm your password, PIN, and one-time OTP verification code immediately: "
            "http://bit.ly/apex-verify-login-secure"
        ),
    },
    {
        "id": "prize_scam",
        "title": "Fake Prize Notification",
        "category": "Synthetic Phishing Example",
        "expected_hint": "Suspicious pattern example",
        "text": (
            "Congratulations! You have been selected as a lucky winner of a $2,500 international "
            "sweepstakes reward and a free voucher. To claim your prize before it expires today, "
            "reply immediately with your full name, phone number, and bank account details for a "
            "processing wire transfer fee, or click the link below: http://tinyurl.com/claim-prize-now"
        ),
    },
    {
        "id": "account_verify",
        "title": "Suspicious Account Verification Request",
        "category": "Synthetic Phishing Example",
        "expected_hint": "Suspicious pattern example",
        "text": (
            "Dear Customer, our billing system detected that your cloud subscription payment failed "
            "and your account access will be disabled in 12 hours. Please update your credit card "
            "number, CVV, and account password using this urgent verification portal to restore access: "
            "https://secure-account-billing-update.example.com/login"
        ),
    },
    {
        "id": "personal_msg",
        "title": "Ordinary Personal Message",
        "category": "Synthetic Legitimate Example",
        "expected_hint": "Benign personal example",
        "text": (
            "Hey Riya, thanks for sending over the lab notes from yesterday's machine learning lecture. "
            "Are we still meeting at the campus library around 4 PM to review the project slides "
            "and finalize our presentation outline? Let me know if you want to grab coffee beforehand."
        ),
    },
    {
        "id": "business_msg",
        "title": "Legitimate Business Communication",
        "category": "Synthetic Legitimate Example",
        "expected_hint": "Benign business example",
        "text": (
            "Hi Team, please find attached the agenda for Thursday's Q3 engineering sprint review at 10:30 AM. "
            "We will cover API latency benchmarks, upcoming release milestones, and documentation updates. "
            "Please add any discussion items to the shared Confluence page before Wednesday afternoon. Best regards, Arjun."
        ),
    },
]
