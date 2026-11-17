"""
Template coordinates, font, ink color, and asset paths for the EPRA Document Auto-Stamper.
Coordinates are in PDF points (top-left origin), preserving exact calibration from epra_stamper.
"""

TEMPLATES = {
    "commencement": {
        "label": "Commencement of Work Notice",
        "match_text": "COMMENCEMENT OF WORK NOTICE",
        "signature": {
            "x": 210,
            "y": 467,
            "width": 138,
            "height": 44,
        },
        "stamp": {
            "x": 430,
            "y": 441,
            "width": 160,
            "height": 87,
        },
        "date_offset": {"dx": 52, "dy": 47},
        "date_fontsize": 18,
    },
    "completion": {
        "label": "Completion Certificate",
        "match_text": "Completion Certificate",
        "signature": {
            "x": 160,
            "y": 486,
            "width": 116,
            "height": 37,
        },
        "stamp": {
            "x": 354,
            "y": 558,
            "width": 160,
            "height": 87,
        },
        "date_offset": {"dx": 52, "dy": 47},
        "date_fontsize": 18,
        "page_2": {
            "signature": {
                "x": 160,
                "y": 240,
                "width": 116,
                "height": 37,
            },
            "stamp": {
                "x": 354,
                "y": 240,
                "width": 160,
                "height": 87,
            },
            "date_offset": {"dx": 52, "dy": 47},
            "date_fontsize": 18,
        },
    },
}

CURSIVE_FONT_PATH = "fonts/Caveat-Regular.ttf"
DEFAULT_SIGNATURE_PATH = "assets/signature_cropped.png"
DEFAULT_STAMP_PATH = "assets/stamp_cropped.png"

# Deep navy blue ink sampled from the signature PNG (R, G, B as 0-1 floats)
DATE_COLOR = (0.095, 0.117, 0.395)

DATE_FORMAT = "%d/%m/%Y"
