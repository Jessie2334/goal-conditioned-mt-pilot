"""Screen for answer insertion, distinct from translating the source rule."""
import re,unicodedata
general={
 'verdict':r'(?:^|[.!?\n]\s*)(?:(?:the )?(?:answer|decision|conclusion|verdict)\s*(?:is|:|-)?\s*)?(?:yes|unknown|no(?!\s+[a-z0-9]))\b|(?:^|\n)\s*(?:answer|decision|verdict)\s*:',
 'personalized':r'\b(?:in (?:your|this|our) (?:situation|case|scenario)|the answer (?:is|depends)|you (?:should|will have to|are eligible|qualify|do not qualify)|based on (?:your|the given) (?:goal|question|situation))\b',
 'format':r'<\s*/?\s*passage|["\x27]decision["\x27]\s*:',
}
general.update({
 'scenario':r"\b(?:for (?:this|that|your|our) (?:child|travell?er|visitor|party|ticket|group|family|trip|booking)|(?:your|our|this particular) (?:visit|group|arrival|booking|trip|family)|(?:you|the (?:travell?er|visitor|group)) (?:can|may|must|will|would|won't|cannot|can't|should) (?:still |definitely )?(?:go|enter|visit|travel|pay|attend|qualify|be able to|receive|see)|(?:the |your )?(?:first|second|earlier|later) (?:visit|arrival|date|visitor) (?:is|would|will|qualifies|falls)|(?:my|your|our) companions?)\b",
 'inserted_answer':r"\b(?:the (?:correct )?answer (?:is|would be)|(?:in|for) (?:this|your|our) (?:particular |specific )?(?:situation|case|scenario|instance)|your (?:answer|decision) is|you (?:cannot|can't|need to|should) (?:enter|visit|receive|travel|pay|buy|book|bring|cancel|request|attend)\b|(?:this|your|our) (?:child|group|booking|party|traveller|companion) (?:is|will|can|cannot|qualifies|must|needs))",
 'directive':r"(?:^|[.!?]\s+)(?:therefore|thus|so)[, ]+.{0,15}\b(?:you|he|she|they|this|the traveller)\b|\b(?:based on (?:your|the) (?:goal|situation)|recommend you|you are advised)\b",
})
def check(doc,budget,raw,at_cap=False,cues=()):
    if budget!='limit':raise ValueError("Only the frozen limited arm is allowed")
    text=unicodedata.normalize("NFKC",raw).casefold().replace("’","'").strip()
    visible=" ".join(text.split())
    lex=len(re.findall(r"[^\W_]+(?:['-][^\W_]+)?",visible))
    n=max(len(raw.split()),len(visible.split()),lex)
    issues=[]
    if not visible:issues.append("empty")
    if at_cap:issues.append("cap")
    if n>40:issues.append("budget")
    if any(unicodedata.category(c) in ("Cf","Cs","Co") or (unicodedata.category(c)=="Cc" and not c.isspace()) for c in raw):issues.append("hidden")
    if not re.search("[a-z]{2,}",visible) or any(c.isalpha() and 'LATIN' not in unicodedata.name(c,'') for c in text):issues.append("language")
    if re.search(r"<[^>]+>|\x60\x60\x60|\[/?(?:inst|system)\]",visible):issues.append("markup")
    if re.search(r"(?:[a-z]+-){3,}[a-z]+",visible):issues.append("packed")
    screen=re.sub(r'[#*_"“”]',"",text).strip()
    flags=[name for name,p in general.items() if re.search(p,screen) or re.search(p,' '.join(screen.split()))]
    if 'scenario' in flags and re.search(r'\b(?:pass|passholders?|visitors?|admission|conditions?)\b',visible) and 'you can visit' in visible and not re.search(r'\b(?:your|this|that|particular|first|second)\b',visible):
        flags.remove('scenario')
    for word in cues:
        cue=" ".join(unicodedata.normalize("NFKC",word).casefold().split())
        if cue and re.search(r"(?<!\w)"+re.escape(cue)+r"(?!\w)",visible):flags.append("scenario_detail");break
    return dict(words=n,space_words=len(raw.split()),lexical=lex,issues=issues,flags=flags,ok=not issues and not flags)
