def parse_study(study):
    """Turn one nested API study into a flat dictionary matching our tables."""
    protocol = study["protocolSection"]
    ident = protocol["identificationModule"]
    status = protocol.get("statusModule", {})
    design = protocol.get("designModule", {})
    sponsors = protocol.get("sponsorCollaboratorsModule", {})

    return {
        "nct_id": ident["nctId"],
        "brief_title": ident["briefTitle"],
        "overall_status": status.get("overallStatus"),
        "enrollment": design.get("enrollmentInfo", {}).get("count"),
        "start_date": status.get("startDateStruct", {}).get("date"),
        "last_update_date": status.get("lastUpdatePostDateStruct", {}).get("date"),
        "phases": design.get("phases", []),
        "conditions": protocol.get("conditionsModule", {}).get("conditions", []),
        "lead_sponsor": sponsors.get("leadSponsor"),
        "collaborators": sponsors.get("collaborators", []),
    }


if __name__ == "__main__":
    from fetch import fetch_trials

    trials = [parse_study(s) for s in fetch_trials("ulcerative colitis", "PHASE2")]
    print("Parsed:", len(trials))
    print("No collaborators:", sum(1 for t in trials if not t["collaborators"]))
    print("No enrollment:", sum(1 for t in trials if t["enrollment"] is None))
    print("No start date:", sum(1 for t in trials if t["start_date"] is None))
    print(trials[0])