from datetime import date, time

SAMPLE_HCPS = [
    {
        "name": "Dr. Amelia Smith",
        "specialty": "Cardiology",
        "hospital": "Riverside Medical Center",
    },
    {
        "name": "Dr. Benjamin Lee",
        "specialty": "Endocrinology",
        "hospital": "Metro General Hospital",
    },
    {
        "name": "Dr. Sofia Patel",
        "specialty": "Oncology",
        "hospital": "Summit Cancer Institute",
    },
]

SAMPLE_INTERACTIONS = [
    {
        "hcp_name": "Dr. Amelia Smith",
        "interaction_type": "In-Person Visit",
        "date": date(2026, 3, 10),
        "time": time(10, 30),
        "topics_discussed": ["Product X efficacy", "Patient adherence"],
        "materials_shared": ["Clinical brochure", "MOA one-pager"],
        "samples_distributed": 3,
        "sentiment": "Positive",
        "outcomes": "Interested in reviewing comparative data for high-risk patients.",
        "follow_up_actions": "Send updated efficacy deck and schedule follow-up call next week.",
        "notes": "Asked about real-world evidence and dosing flexibility.",
    },
    {
        "hcp_name": "Dr. Benjamin Lee",
        "interaction_type": "Virtual Meeting",
        "date": date(2026, 3, 11),
        "time": time(14, 0),
        "topics_discussed": ["Product Y safety profile", "Formulary access"],
        "materials_shared": ["Access guide"],
        "samples_distributed": 0,
        "sentiment": "Neutral",
        "outcomes": "Requested payer coverage summary before considering broader use.",
        "follow_up_actions": "Share regional payer snapshot and reimbursement FAQ.",
        "notes": "Preferred concise digital follow-up with coverage highlights.",
    },
    {
        "hcp_name": "Dr. Sofia Patel",
        "interaction_type": "Congress Discussion",
        "date": date(2026, 3, 12),
        "time": time(9, 15),
        "topics_discussed": ["New trial data", "Biomarker subgroup results"],
        "materials_shared": ["Congress poster summary"],
        "samples_distributed": 1,
        "sentiment": "Positive",
        "outcomes": "Open to peer-to-peer program participation.",
        "follow_up_actions": "Coordinate MSL introduction and send subgroup analysis summary.",
        "notes": "Strong interest in biomarker-driven patient selection.",
    },
]
