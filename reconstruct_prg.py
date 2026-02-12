def reconstruct_programs(df):
    COLUMN_MAP = {
        df.columns[0]: "code_id",
        df.columns[1]: "language",
        df.columns[2]: "code_text"
    }
    df = df.rename(columns=COLUMN_MAP)

    programs = []
    languages = []

    current_code = []
    current_lang = None

    for _, row in df.iterrows():
        if row["code_id"] == row["code_id"]:  # NOT NaN
            if current_code:
                programs.append("\n".join(current_code))
                languages.append(current_lang)
                current_code = []
            current_lang = row["language"]

        if row["code_text"] == row["code_text"]:
            current_code.append(str(row["code_text"]))

    if current_code:
        programs.append("\n".join(current_code))
        languages.append(current_lang)

    return programs, languages
