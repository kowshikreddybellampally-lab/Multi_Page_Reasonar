def split_text_into_sections(text):
    sections = {}
    current_section = "GENERAL"
    sections[current_section] = ""

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        is_heading = (
            line.startswith("UNITED STATES SECURITIES")
            or line.startswith("STATEMENT OF CHANGES")
            or line.startswith("1. Name and Address")
            or line.startswith("2. Issuer Name")
            or line.startswith("Table I")
            or line.startswith("Table II")
            or (line.isupper() and len(line.split()) > 3 and len(line) > 20)
        )
        if is_heading:
            current_section = line[:50]
            sections[current_section] = ""
        else:
            sections[current_section] += line + " "

    sections = {key: value.strip() for key, value in sections.items() if value.strip()}
    if len(sections) < 3:
        words = text.split()
        chunk_words = 100
        sections = {
            f"SECTION_{index // chunk_words + 1}": " ".join(words[index:index + chunk_words])
            for index in range(0, len(words), chunk_words)
            if words[index:index + chunk_words]
        }
    return sections
