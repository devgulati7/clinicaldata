import json
import urllib.parse
import urllib.request

API_URL = "https://clinicaltrials.gov/api/v2/studies"
# Only the fields parse.py uses. Add new ones here too.
FIELDS = ",".join([
    "NCTId",
    "BriefTitle",
    "OverallStatus",
    "Phase",
    "Condition",
    "LeadSponsorName",
    "LeadSponsorClass",
    "CollaboratorName",
    "CollaboratorClass",
    "LastUpdatePostDate",
    "EnrollmentCount",
    "StartDate",
])


def fetch_trials(condition, phase, page_size=100):
    """Yield every trial matching the condition and phase, page by page."""
    params = {
        "query.cond": condition,
        "filter.advanced": f"AREA[Phase]{phase}",
        "pageSize": page_size,
        "fields": FIELDS,
    }
    while True:
        url = API_URL + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.load(response)

        for study in data.get("studies", []):
            yield study

        token = data.get("nextPageToken")
        if not token:
            break
        params["pageToken"] = token


if __name__ == "__main__":
    trials = list(fetch_trials("ulcerative colitis", "PHASE2"))
    print(f"Fetched {len(trials)} trials")
    print("First:", trials[0]["protocolSection"]["identificationModule"]["nctId"])