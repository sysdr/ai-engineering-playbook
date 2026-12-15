"""The retailer's AI systems, described by what they do rather than how they are built."""

SYSTEMS = {
    "spoke-chat": {"purpose": "answers customers about orders and repairs",
                   "talks_to_people": True, "role": "provider"},
    "hr-policy-bot": {"purpose": "answers staff questions about HR policy",
                      "talks_to_people": True, "role": "provider"},
    "lifestyle-images": {"purpose": "generates product photos with an in-house model",
                         "synthetic_media": True, "role": "provider"},
    "product-copy": {"purpose": "drafts product descriptions an editor approves",
                     "role": "provider"},
    "bike-finance": {"purpose": "scores applicants for 0% bike financing",
                     "domain": "creditworthiness", "role": "provider"},
    "cv-screen": {"purpose": "ranks applicants for store jobs", "domain": "employment",
                  "role": "deployer"},
    "store-mood-cam": {"purpose": "infers staff mood from store cameras",
                       "emotion_recognition": "workplace", "role": "deployer"},
    "fraud-check": {"purpose": "flags suspicious card payments", "domain": "fraud",
                    "role": "deployer"},
    "returns-triage": {"purpose": "routes return requests to the right queue", "role": "provider"},
    "invoice-extract": {"purpose": "reads supplier invoices", "role": "provider"},
    "search-rewrite": {"purpose": "rewrites shop search queries", "role": "provider"},
}
