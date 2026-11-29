"""
Crop Calendar Service
---------------------
Returns season-based planting, growth, and harvest windows for major
Bangladeshi crops, plus care reminders.  All data is statically encoded
from Bangladesh Agricultural Research Institute (BARI) and BRRI guidelines.
No external API call is required.
"""

from __future__ import annotations

MONTH_NAMES_EN = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

MONTH_NAMES_BN = [
    "জানু", "ফেব্রু", "মার্চ", "এপ্রিল", "মে", "জুন",
    "জুলাই", "আগস্ট", "সেপ্ট", "অক্টো", "নভে", "ডিসে",
]

# Each crop entry:
#   sow    : list of 1-indexed months when sowing/transplanting starts
#   grow   : list of months in active growth / vegetative phase
#   harvest: list of months when harvest occurs
#   care   : list of (en, bn) reminder tuples
CROP_DATA: dict[str, dict] = {
    "rice_boro": {
        "name_en": "Boro Rice",
        "name_bn": "বোরো ধান",
        "sow": [12, 1, 2],
        "grow": [1, 2, 3, 4],
        "harvest": [4, 5],
        "care": [
            (
                "Apply urea in 3 split doses at 15, 30, and 50 days after transplanting.",
                "৩ ভাগে ইউরিয়া প্রয়োগ করুন — রোপণের ১৫, ৩০ ও ৫০ দিনে।",
            ),
            (
                "Maintain 2–5 cm standing water during tillering and flowering.",
                "কুশি ও ফুল অবস্থায় ২–৫ সেমি দাঁড়ানো পানি রাখুন।",
            ),
            (
                "Watch for Blast disease during cool foggy mornings in January.",
                "জানুয়ারিতে কুয়াশাচ্ছন্ন সকালে ব্লাস্ট রোগ সম্পর্কে সতর্ক থাকুন।",
            ),
        ],
    },
    "rice_aman": {
        "name_en": "Aman Rice",
        "name_bn": "আমন ধান",
        "sow": [6, 7],
        "grow": [7, 8, 9, 10],
        "harvest": [10, 11, 12],
        "care": [
            (
                "Transplant seedlings (25–30 days old) at 2–3 per hill spacing.",
                "২৫–৩০ দিন বয়সী চারা, ২–৩টি করে হিলে রোপণ করুন।",
            ),
            (
                "Drain fields 10 days before harvest to firm the soil.",
                "ফসল কাটার ১০ দিন আগে জমির পানি সরিয়ে দিন।",
            ),
            (
                "Scout for Brown Plant Hopper (BPH) after July rains.",
                "জুলাই বৃষ্টির পর বাদামী গাছ ফড়িং (BPH) পর্যবেক্ষণ করুন।",
            ),
        ],
    },
    "potato": {
        "name_en": "Potato",
        "name_bn": "আলু",
        "sow": [10, 11],
        "grow": [11, 12, 1],
        "harvest": [1, 2, 3],
        "care": [
            (
                "Earth up plants 3 weeks after emergence to prevent greening.",
                "অঙ্কুরোদগমের ৩ সপ্তাহ পর মাটি আঁটুন — সবুজ হওয়া রোধে।",
            ),
            (
                "Apply Mancozeb spray fortnightly against Late Blight in foggy weather.",
                "কুয়াশাচ্ছন্ন আবহাওয়ায় ১৫ দিন পর পর ম্যানকোজেব স্প্রে করুন।",
            ),
            (
                "Stop irrigation 2 weeks before harvest; cure harvested tubers in shade.",
                "কাটার ২ সপ্তাহ আগে সেচ বন্ধ করুন; কন্দ ছায়ায় রাখুন।",
            ),
        ],
    },
    "wheat": {
        "name_en": "Wheat",
        "name_bn": "গম",
        "sow": [11, 12],
        "grow": [12, 1, 2],
        "harvest": [3, 4],
        "care": [
            (
                "Sow seeds at 120 kg/ha. Irrigate at crown root initiation (21 days).",
                "হেক্টরে ১২০ কেজি বীজ বপন করুন। ২১ দিনে সেচ দিন।",
            ),
            (
                "Apply 2nd irrigation at booting stage for better grain filling.",
                "বুটিং পর্যায়ে ২য় সেচ দিন — দানা পরিপক্বতা ভালো হবে।",
            ),
            (
                "Harvest when 90% of grains turn golden; delay causes shattering.",
                "৯০% দানা সোনালি হলে কাটুন — দেরি হলে দানা ঝরে যাবে।",
            ),
        ],
    },
    "jute": {
        "name_en": "Jute",
        "name_bn": "পাট",
        "sow": [3, 4, 5],
        "grow": [5, 6, 7],
        "harvest": [7, 8, 9],
        "care": [
            (
                "Thin seedlings to 5–7 cm spacing at 3-week stage.",
                "৩ সপ্তাহে চারা পাতলা করুন — ৫–৭ সেমি ফাঁকে রাখুন।",
            ),
            (
                "Ret fibre bundles in clean slow-moving water for 15–20 days.",
                "পরিষ্কার ধীর প্রবাহিত পানিতে ১৫–২০ দিন জাগ দিন।",
            ),
            (
                "Harvest at 50% flowering for best fibre quality.",
                "৫০% ফুল ফোটার সময় কাটুন — সেরা আঁশ মান পাবেন।",
            ),
        ],
    },
    "maize": {
        "name_en": "Maize",
        "name_bn": "ভুট্টা",
        "sow": [10, 11, 12],
        "grow": [12, 1, 2],
        "harvest": [3, 4],
        "care": [
            (
                "Plant seeds 5 cm deep at 60×25 cm spacing.",
                "৬০×২৫ সেমি দূরত্বে ৫ সেমি গভীরে বীজ বপন করুন।",
            ),
            (
                "Apply potash fertiliser at tasselling stage for strong cobs.",
                "তাসেলিং পর্যায়ে পটাশ সার দিন — মোচা শক্ত হবে।",
            ),
            (
                "Irrigate at knee-high, tasselling, and silking stages.",
                "হাঁটু উচ্চতা, তাসেলিং ও সিল্কিং পর্যায়ে সেচ দিন।",
            ),
        ],
    },
    "mustard": {
        "name_en": "Mustard",
        "name_bn": "সরিষা",
        "sow": [10, 11],
        "grow": [11, 12],
        "harvest": [1, 2],
        "care": [
            (
                "Broadcast seed at 6–8 kg/ha; thin to 10 cm spacing at 2-leaf stage.",
                "হেক্টরে ৬–৮ কেজি বীজ ছিটান; ২ পাতায় ১০ সেমিতে পাতলা করুন।",
            ),
            (
                "Apply one irrigation at flowering for a better oil yield.",
                "ফুল আসার সময় একটি সেচ দিন — তেলের পরিমাণ বাড়বে।",
            ),
            (
                "Watch for aphids on flowers; use neem oil spray if infestation is light.",
                "ফুলে জাব পোকার জন্য নজর রাখুন; হালকা আক্রমণে নিম তেল স্প্রে করুন।",
            ),
        ],
    },
    "tomato": {
        "name_en": "Tomato",
        "name_bn": "টমেটো",
        "sow": [9, 10],
        "grow": [10, 11, 12],
        "harvest": [12, 1, 2],
        "care": [
            (
                "Raise seedlings in a nursery for 25–30 days before transplanting.",
                "রোপণের আগে ২৫–৩০ দিন নার্সারিতে চারা তৈরি করুন।",
            ),
            (
                "Stake plants at 30 cm height to prevent stem breakage.",
                "৩০ সেমি উচ্চতায় খুঁটি দিন — কাণ্ড ভাঙা রোধে।",
            ),
            (
                "Spray Copper Oxychloride at first sign of Late Blight (brown spots).",
                "নাবী ধসার প্রথম লক্ষণে কপার অক্সিক্লোরাইড স্প্রে করুন।",
            ),
        ],
    },
    "brinjal": {
        "name_en": "Brinjal (Eggplant)",
        "name_bn": "বেগুন",
        "sow": [2, 3, 9, 10],
        "grow": [3, 4, 5, 10, 11, 12],
        "harvest": [4, 5, 6, 11, 12, 1],
        "care": [
            (
                "Use pheromone traps to monitor and control Brinjal Shoot & Fruit Borer.",
                "ফেরোমোন ট্র্যাপ ব্যবহার করুন — ডগা ও ফল ছিদ্রকারী পোকা নিয়ন্ত্রণে।",
            ),
            (
                "Apply 1 g Boron per litre of water if flowers drop excessively.",
                "অতিরিক্ত ফুল ঝরলে প্রতি লিটারে ১ গ্রাম বোরন স্প্রে করুন।",
            ),
            (
                "Harvest every 3–5 days at the glossy stage before over-ripening.",
                "চকচকে অবস্থায় ৩–৫ দিন পর পর কাটুন; অতি পাকা হতে দেবেন না।",
            ),
        ],
    },
    "onion": {
        "name_en": "Onion",
        "name_bn": "পেঁয়াজ",
        "sow": [10, 11],
        "grow": [11, 12, 1],
        "harvest": [2, 3],
        "care": [
            (
                "Plant sets or seedlings at 10×10 cm spacing for best bulb size.",
                "১০×১০ সেমি দূরত্বে কন্দ বা চারা রোপণ করুন — ভালো বাল্ব হবে।",
            ),
            (
                "Stop nitrogen after bulb initiation to prevent leaf growth.",
                "বাল্ব শুরুর পর নাইট্রোজেন বন্ধ করুন — পাতা বৃদ্ধি রোধে।",
            ),
            (
                "Cure bulbs in the field for 7–10 days before storage to reduce rot.",
                "সংরক্ষণের আগে ৭–১০ দিন মাঠে শুকান — পচন কমবে।",
            ),
        ],
    },
    "lentil": {
        "name_en": "Lentil (Masoor)",
        "name_bn": "মসুর ডাল",
        "sow": [10, 11],
        "grow": [11, 12, 1],
        "harvest": [2, 3],
        "care": [
            (
                "Inoculate seeds with Rhizobium culture for better nitrogen fixation.",
                "রাইজোবিয়াম কালচার দিয়ে বীজ শোধন করুন — নাইট্রোজেন সংবন্ধন বাড়বে।",
            ),
            (
                "Avoid waterlogging; lentils are highly sensitive to wet roots.",
                "জলাবদ্ধতা এড়িয়ে চলুন — মসুর শিকড়ে পানি সহ্য করে না।",
            ),
            (
                "Harvest when 70% pods turn straw-coloured to avoid shattering.",
                "৭০% শুঁটি খড়-রঙ হলে কাটুন — ঝরে পড়া রোধে।",
            ),
        ],
    },
    "sugarcane": {
        "name_en": "Sugarcane",
        "name_bn": "আখ",
        "sow": [1, 2, 3],
        "grow": [3, 4, 5, 6, 7, 8, 9, 10, 11],
        "harvest": [11, 12, 1],
        "care": [
            (
                "Plant setts (2-bud pieces) in furrows 20 cm deep at 90 cm row spacing.",
                "৯০ সেমি সারি দূরত্বে ২০ সেমি গভীর নালায় ২-কুঁড়ি খণ্ড রোপণ করুন।",
            ),
            (
                "Rogue out diseased stools early to prevent Ratoon Stunting.",
                "রুটুন স্টান্টিং রোধে আক্রান্ত গাছ দ্রুত উঠিয়ে ফেলুন।",
            ),
            (
                "Trash mulch inter-rows to conserve moisture and suppress weeds.",
                "আর্দ্রতা ধরে রাখতে এবং আগাছা দমনে সারির মাঝে ছাই-ঝরনা দিন।",
            ),
        ],
    },
    "chili": {
        "name_en": "Chili",
        "name_bn": "মরিচ",
        "sow": [9, 10, 1, 2],
        "grow": [10, 11, 12, 2, 3, 4],
        "harvest": [12, 1, 2, 4, 5],
        "care": [
            (
                "Raise seedlings in raised beds 30–35 days before transplanting.",
                "রোপণের ৩০–৩৫ দিন আগে উঁচু বেডে চারা তৈরি করুন।",
            ),
            (
                "Apply Boron spray (1 g/L) to improve fruit set and pod firmness.",
                "ফল বাঁধাই উন্নত করতে বোরন (১ গ্রাম/লি.) স্প্রে করুন।",
            ),
            (
                "Use yellow sticky traps for thrips and aphid management.",
                "থ্রিপস ও জাব পোকার ব্যবস্থাপনায় হলুদ আঠালো ফাঁদ ব্যবহার করুন।",
            ),
        ],
    },
    "garlic": {
        "name_en": "Garlic",
        "name_bn": "রসুন",
        "sow": [10, 11],
        "grow": [11, 12, 1],
        "harvest": [2, 3],
        "care": [
            (
                "Plant cloves 5 cm deep, pointed end up, at 10×10 cm spacing.",
                "কোঁচড়া উপর রেখে ১০×১০ সেমিতে ৫ সেমি গভীরে লাগান।",
            ),
            (
                "Remove any flower stalks (scapes) to redirect energy to bulbs.",
                "বাল্বে শক্তি পাঠাতে ফুলের ডগা (স্কেপ) কেটে ফেলুন।",
            ),
            (
                "Cure harvested bulbs in a shaded airy place for 2–3 weeks.",
                "মাথা উপরে রেখে ছায়াযুক্ত বায়ু-চলাচলকারী স্থানে ২–৩ সপ্তাহ রাখুন।",
            ),
        ],
    },
    "chickpea": {
        "name_en": "Chickpea (Chola)",
        "name_bn": "ছোলা",
        "sow": [10, 11],
        "grow": [11, 12, 1],
        "harvest": [2, 3],
        "care": [
            (
                "Sow seeds 5–7 cm deep at 30×10 cm spacing on well-drained soil.",
                "৩০×১০ সেমিতে ৫–৭ সেমি গভীরে বীজ বপন করুন — নিষ্কাশিত জমিতে।",
            ),
            (
                "One light irrigation at flowering improves pod set significantly.",
                "ফুলের সময় একটি হালকা সেচ — শুঁটি বাঁধাই উল্লেখযোগ্যভাবে বাড়ে।",
            ),
            (
                "Harvest when leaves turn yellow and pods rattle when shaken.",
                "পাতা হলুদ হলে ও শুঁটি ঝাঁকালে শব্দ হলে কাটুন।",
            ),
        ],
    },
}

# Fallback for unknown crops
_DEFAULT_CROP = "rice_boro"


def get_crop_calendar(crop: str, language: str = "en") -> dict:
    """
    Returns planting calendar data for the given crop.

    Parameters
    ----------
    crop : str
        Crop identifier (e.g. "rice_boro", "potato") or a plain name that
        will be matched case-insensitively.
    language : str
        "en" or "bn" — controls the language of care reminders.

    Returns
    -------
    dict with keys:
        crop_id, name, months (list of 12 month objects), care_reminders (list of str)
    """
    crop_key = crop.lower().replace(" ", "_").replace("-", "_")

    # Exact match first
    entry = CROP_DATA.get(crop_key)

    # Partial match fallback
    if entry is None:
        for key, val in CROP_DATA.items():
            if (
                crop_key in key
                or crop_key in val["name_en"].lower()
                or crop_key in val["name_bn"]
            ):
                entry = val
                crop_key = key
                break

    # Ultimate fallback
    if entry is None:
        crop_key = _DEFAULT_CROP
        entry = CROP_DATA[_DEFAULT_CROP]

    is_bn = language == "bn"
    month_labels = MONTH_NAMES_BN if is_bn else MONTH_NAMES_EN

    months = []
    for idx in range(1, 13):
        if idx in entry["sow"]:
            activity = "sow"
        elif idx in entry["grow"]:
            activity = "grow"
        elif idx in entry["harvest"]:
            activity = "harvest"
        else:
            activity = "idle"

        months.append({
            "month": idx,
            "label": month_labels[idx - 1],
            "activity": activity,
        })

    care_reminders = [
        tip[1] if is_bn else tip[0]
        for tip in entry["care"]
    ]

    return {
        "crop_id": crop_key,
        "name": entry["name_bn"] if is_bn else entry["name_en"],
        "name_en": entry["name_en"],
        "name_bn": entry["name_bn"],
        "months": months,
        "care_reminders": care_reminders,
    }


def list_calendar_crops() -> list[dict]:
    """Returns all crops available in the calendar with bilingual names."""
    return [
        {"id": k, "name_en": v["name_en"], "name_bn": v["name_bn"]}
        for k, v in CROP_DATA.items()
    ]
