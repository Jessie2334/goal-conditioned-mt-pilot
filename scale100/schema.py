"""Unmodified Pilot 02 response parser from the original reader script."""
import json

labels = ("YES", "NO", "UNKNOWN")


def parse(text):
    try:
        val=json.loads(text)
        if (isinstance(val,dict) and set(val)=={'decision','reason','evidence','follow_up'} and
            val['decision'] in labels and isinstance(val['evidence'],list) and all(isinstance(x,str) and x for x in val['evidence'])
            and isinstance(val['reason'],str) and val['reason'].strip() and isinstance(val['follow_up'],str)):
            return val
    except (ValueError,TypeError):
        pass
    return None
