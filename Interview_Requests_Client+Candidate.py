import pandas as pd
from datetime import datetime
today = datetime.today().strftime('%Y-%m-%d')

scout = pd.read_csv(f"gapscout_{today}.csv")
app = pd.read_csv(f"gapapp_{today}.csv")

def application_interview_request(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')

# Sort for consistent grouping
    df = df.sort_values(by=["job_application_id", "resume_id", "date_created"])

# Define salutation, keyword, and exclusion patterns
# add in お見送り type keywords in the exlcude pattern to prevent filtering messages that aren't moving forward
    salutation_pattern = r"Dear|様|Hello|Hi |さま|Sama"
    keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview|Monday|Tuesday|Wednesday|Thursday|Friday|\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|\（月\）|\（火\）|\（水\）|\（木\）|\（金\）|本日|曜日|meeting|平日|来週|以降"
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失|誠に残念ながら|Unfortunately|残念ながら"

    # Function to process each (job_application_id, resume_id) group
    # This will look through messages until they become good apps, and then return the date/time from when they are considered to be GA
    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        for idx, row in group.iterrows():
            body = str(row['body']).lower()
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group

    # Apply the function to each group
    grouped = df.groupby(["job_application_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    # Drop empty groups and reset index
    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Application"

    # switch between the two for date formatting
    # final_df["date_created"] = final_df["date_created"].dt.strftime("%Y/%m/%d")
    # final_df["date_created"] = pd.to_datetime(final_df["date_created"], format="%Y/%m/%d")

    # added to exclude message for readability

    # print(df.columns())
    final_df["Candidate or Client"] = "Client"
    for idx, row in final_df.iterrows():
        if row["employer_response"] == 0:
            final_df.loc[idx,"Candidate or Client"] = "Candidate"

    final_app_interview = final_df.drop(columns=["employer_response","messages_until_keyword", "employer_type"])
    return final_app_interview


def scout_interview(df):
    df["date_created"] = pd.to_datetime(df["date_created"], errors='coerce')

    # Sort for consistent grouping
    df = df.sort_values(by=["resume_contact_id", "resume_id", "date_created"])

    # Define salutation, keyword, and exclusion patterns
    # Maybe put day kanji in brackets to solve issue?
    # salutation_pattern = r"Dear|様|Hello|Hi |さま|Sama"
    # # keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview"
    # # changed keyword pattern to match applications 8/22
    # keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview|Monday|Tuesday|Wednesday|Thursday|Friday|\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|\（月\）|\（火\）|\（水\）|\（木\）|\（金\）|本日|曜日|meeting|平日|来週|以降"
    # exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者"


    salutation_pattern = r"Dear|様|Hello|Hi |さま|Sama|【候補日】|面接調整|候補日"
    keyword_pattern = r"面接|来社|当日|カジュアル|面談|interview|Monday|Tuesday|Wednesday|Thursday|Friday|\(月\)|\(火\)|\(水\)|\(木\)|\(金\)|\（月\）|\（火\）|\（水\）|\（木\）|\（金\）|本日|曜日|meeting|平日|来週|以降"
    exclude_pattern = r"candidate|applicant|sir|madam|sender|候補者|滅失|誠に残念ながら|Unfortunately|残念ながら|書類選考を行います|残念ながら"


    # Function to process each (job_application_id, resume_id) group
    # This will look through messages until they become good apps, and then return the date/time from when they are considered to be GA
    def process_group(group):
        group = group.reset_index(drop=True)
        
        total_messages = len(group)
        match_index = None
        
        for idx, row in group.iterrows():
            body = str(row['response']).lower()
            
            has_salutation = pd.notnull(body) and bool(pd.Series([body]).str.contains(salutation_pattern, case=False, regex=True).iloc[0])
            has_keyword = pd.notnull(body) and bool(pd.Series([body]).str.contains(keyword_pattern, case=False, regex=True).iloc[0])
            has_candidate = pd.notnull(body) and bool(pd.Series([body]).str.contains(exclude_pattern, case=False, regex=True).iloc[0])
            
            # change depending on if you want good app or just any messae sent by company:
            # add and has_keyword for good app filtering. leave out for all messages
            if has_salutation and has_keyword and not has_candidate:
                match_index = idx
                break

        if match_index is not None:
            matched_row = group.loc[match_index].copy()
            matched_row["messages_until_keyword"] = match_index + 1
            return matched_row
        else:
            return None  # No valid message found, exclude this group
        

    # Apply the function to each group
    grouped = df.groupby(["resume_contact_id", "resume_id"])
    results = grouped.apply(process_group)

    results["Direct"] = 0

    for idx, row in results.iterrows():
        if row["employer_type"] == 1.0:
            results.loc[idx, "Direct"] = 1

    # Drop empty groups and reset index
    final_df = results.dropna(how='any').reset_index(drop=True)
    final_df["type"] = "Scout"

    final_df["Candidate or Client"] = "Client"
    for idx, row in final_df.iterrows():
        if row["employer"] == 0:
            final_df.loc[idx,"Candidate or Client"] = "Candidate"
            
    # changed to see content of messages
    
    final_scout_interview = final_df.drop(columns=["employer", "messages_until_keyword", "employer_type"])
    return final_scout_interview

app_filtered = application_interview_request(app)
scout_filtered = scout_interview(scout)

scout_filtered.rename(columns={"resume_contact_id": "job_application_id"}, inplace=True)
scout_filtered.rename(columns={"response": "body"}, inplace=True)

# print(app_filtered.columns)
# print(scout_filtered.columns)

scout_noheader = scout_filtered.iloc[1:]


app_and_scout = pd.concat([app_filtered,scout_noheader], ignore_index=True)
final = app_and_scout.drop(columns=["job_application_id","employer_id","job_seeker_id"])
# final.to_csv("appandscout_test.csv", index=False)

direct = final[final["Direct"] == 1]

# need to drop body and direct before exporting to csv
direct.to_csv(f"Direct interview requests combined {today}.csv", index=False)
print(direct)