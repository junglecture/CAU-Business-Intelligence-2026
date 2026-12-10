import json
import re
from pathlib import Path

RULES = Path(__file__).resolve().parent.parent / "config" / "label_rules.json"


def load_rules(path=RULES):
    """Reads the label rules file.

    @param path: rules file, config/label_rules.json by default
    @return: (list of (label, regex), default label)
    """
    config = json.loads(Path(path).read_text())
    rules = [(r["label"], re.compile(r["pattern"], re.IGNORECASE)) for r in config["rules"]]
    return rules, config["default"]


def label(title, rules):
    """Gives a label to an announcement title. The first rule that matches wins.

    @param title: announcement title (str)
    @param rules: rules from load_rules
    @return: "major", "patch" or "other"
    """
    patterns, default = rules
    for name, pattern in patterns:
        if pattern.search(title):
            return name
    return default
