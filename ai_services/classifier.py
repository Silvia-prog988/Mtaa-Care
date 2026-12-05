def classify_report(description):

    report_text = description.lower()
    category = "OTHER"
    urgency = "MEDIUM"
    explanation = "The report does not match the main issue categories and requires further review."

    # Power issues
    if any(word in report_text for word in [
        "blackout", "power", "electricity", "outage",
        "streetlight", "streetlights",
        "street light", "street lights",
        "street lighting",
        "live wire", "live wires",
        "exposed wire", "exposed wires"
        "electrical wires",
        "live electrical wires",
        "exposed live electrical wires"
    ]):
        category = "POWER"
        explanation = "The report was classified as a power issue because it mentions electricity, a blackout, an outage, or street lighting."
     
     # Water issues
    elif any(word in report_text for word in [
        "drinking water", "contaminated water",
        "water supply", "water shortage",
        "water pipe", "pipe", "leak", "shortage"
   ]):
     category = "WATER"
     explanation = "The report was classified as a water issue because it mentions water leaks, pipes, or water shortages."
    # Drainage issues
    elif any(word in report_text for word in [
        "drainage", "blocked drain", "sewer", "sewage",
        "flood", "flooding", "flooded",
        "overflow", "overflowing"
    ]):
        category = "DRAINAGE"
        explanation = "The report was classified as a drainage issue because it mentions flooding, blocked drains, sewage, or overflowing water."

    # Road damage
    elif any(word in report_text for word in [
        "pothole", "road", "crack", "bridge"
    ]):
        category = "ROAD"
        explanation = "The report was classified as a road issue because it mentions potholes, damaged roads, cracks, or bridges."

   # Waste management
    elif any(word in report_text for word in [
        "garbage", "waste", "rubbish", "dump"
    ]):
        category = "WASTE"
        explanation = "The report was classified as a waste management issue because it mentions garbage, waste, rubbish, or illegal dumping."
        category = "WASTE"
        explanation = "The report was classified as a waste management issue because it mentions garbage, waste, rubbish, or illegal dumping."

    # Urgency detection
    urgency_explanation = "The report has been assigned normal priority."

    if any(word in report_text for word in [
        "dangerous", "accident", "injury",
        "emergency", "life-threatening",
        
        "people trapped", "trapped children",
        "building collapse", "collapsing building",
        "electrocution", "exposed live wires",
        "danger to children", "danger to residents"
    ]):
        urgency = "URGENT"
        urgency_explanation = "The report describes a serious or dangerous situation requiring immediate attention."
    elif any(word in report_text for word in [
       "urgent", "risk", "unsafe", "hazard",
        "rats", "rodents", "contamination", "disease",
        "contaminated", "health risk",
        "two days", "three days", "four days",
        "five days", "several days", "many days",
        "one week", "two weeks", "weeks",
        "for days", "for a long time",
        "since yesterday", "since last week",
        "for several weeks",
        "heavy flooding", "severe flooding",
        "flood damage", "homes flooded",
        "road flooded", "roads flooded"
   ]):
    
        urgency = "HIGH"
        urgency_explanation = "The report indicates a significant risk or an issue that has persisted for some time."

    elif any(word in report_text for word in [
         "minor", "small", "slight"
    ]):
        urgency = "LOW"
        urgency_explanation = "The report appears to describe a minor issue."

    return {
        "category": category,
        "urgency": urgency,
        "explanation": explanation,
        "urgency_explanation": urgency_explanation
    }
