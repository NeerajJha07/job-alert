"""
Checks that every company slug in monitor.py still works, and discovers which job
platform candidate companies use. Run it from GitHub Actions (check-slugs.yml) or locally:
    python check_slugs.py
Needs only `requests`. Does not touch Telegram or seen_jobs.json.
"""
import os
import re
from concurrent.futures import ThreadPoolExecutor

import requests

UA = {"User-Agent": "Mozilla/5.0 (compatible; PersonalJobMonitor/1.0)"}
INDIA = re.compile(
    r"\b(india|bengaluru|bangalore|hyderabad|pune|gurugram|gurgaon|chennai|noida|mumbai|delhi)\b", re.I)

# ---- 1) What monitor.py uses today (synced with your current monitor.py) ----
CURRENT = [
    # Greenhouse
    ("greenhouse", "harness"),
    ("greenhouse", "rippling"),
    ("greenhouse", "stripe"),
    ("greenhouse", "anthropic"),
    ("greenhouse", "databricks"),
    ("greenhouse", "mongodb"),
    ("greenhouse", "twilio"),
    ("greenhouse", "razorpaysoftwareprivatelimited"),
    ("greenhouse", "groww"),
    ("greenhouse", "okta"),
    ("greenhouse", "rubrik"),
    ("greenhouse", "gitlab"),
    ("greenhouse", "elastic"),
    ("greenhouse", "airbnb"),
    ("greenhouse", "coinbase"),
    ("greenhouse", "datadog"),
    ("greenhouse", "observeai"),
    ("greenhouse", "figma"),
    ("greenhouse", "scaleai"),
    ("greenhouse", "coupang"),
    ("greenhouse", "ethoslife"),
    ("greenhouse", "zscaler"),
    ("greenhouse", "samsara"),
    ("greenhouse", "newrelic"),
    ("greenhouse", "legion"),
    ("greenhouse", "cleoindia"),
    ("greenhouse", "superapp"),
    ("greenhouse", "coursera"),

    # Lever
    ("lever", "cred"),
    ("lever", "meesho"),
    ("lever", "zeta"),
    ("lever", "hevodata"),
    ("lever", "paytm"),
    ("lever", "fampay"),

    # Ashby
    ("ashby", "openai"),
    ("ashby", "sarvam"),
    ("ashby", "snowflake"),
    ("ashby", "notion"),
    ("ashby", "composio"),
    ("ashby", "aiprise"),
    ("ashby", "elevenlabs"),
    ("ashby", "Kognitos"),
    ("ashby", "harvey"),
    ("ashby", "supa"),
    ("ashby", "overview"),

    # SmartRecruiters
    ("smartrecruiters", "SWIGGY"),
    ("smartrecruiters", "Freshworks"),
    ("smartrecruiters", "grab"),
    ("smartrecruiters", "unacademy"),
    ("smartrecruiters", "cars24"),
    ("smartrecruiters", "PHONEPELIMITED"),
    ("smartrecruiters", "BoschGroup"),
]

CURRENT_WORKDAY = [
    ("Citrix", "cloud.wd1.myworkdayjobs.com", "cloud", "CitrixCareers"),
    ("NVIDIA", "nvidia.wd5.myworkdayjobs.com", "nvidia", "NVIDIAExternalCareerSite"),
    ("Salesforce", "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
    ("Mastercard", "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
    ("Workday", "workday.wd5.myworkdayjobs.com", "workday", "Workday"),
    ("Walmart", "walmart.wd504.myworkdayjobs.com", "walmart", "WalmartExternal"),
    ("Intel", "intel.wd1.myworkdayjobs.com", "intel", "External"),
    ("PayPal", "paypal.wd1.myworkdayjobs.com", "paypal", "jobs"),
    ("Adobe", "adobe.wd5.myworkdayjobs.com", "adobe", "external_experienced"),
    ("Target", "target.wd5.myworkdayjobs.com", "target", "targetcareers"),
    ("Cisco", "cisco.wd5.myworkdayjobs.com", "cisco", "Cisco_Careers"),
    ("JioStar", "jiostar.wd102.myworkdayjobs.com", "jiostar", "JioStar"),
    ("Sabre", "sabre.wd1.myworkdayjobs.com", "sabre", "confidential"),
    ("BlackLine", "blackline.wd108.myworkdayjobs.com", "blackline", "blacklinecareers"),
    ("Vertex", "vertexinc.wd1.myworkdayjobs.com", "vertexinc", "VertexInc"),
    ("Accenture", "accenture.wd103.myworkdayjobs.com", "accenture", "AccentureCareers"),
    ("Visa", "visa.wd5.myworkdayjobs.com", "visa", "Visa"),
    ("Morgan Stanley", "ms.wd5.myworkdayjobs.com", "ms", "private"),
    ("Broadcom", "broadcom.wd1.myworkdayjobs.com", "broadcom", "External_Career"),
    ("Intuit", "intuit.wd1.myworkdayjobs.com", "intuit", "Intuit"),
    ("ServiceNow", "servicenow.wd1.myworkdayjobs.com", "servicenow", "Careers"),
    ("Autodesk", "autodesk.wd1.myworkdayjobs.com", "autodesk", "Ext"),
    ("Qualcomm", "qualcomm.wd5.myworkdayjobs.com", "qualcomm", "External"),
    ("Red Hat", "redhat.wd5.myworkdayjobs.com", "redhat", "Jobs"),
    ("Fidelity", "wd1.myworkdaysite.com", "fmr", "FidelityCareers"),
    ("American Express", "aexp.wd1.myworkdayjobs.com", "aexp", "AEXP_External"),
    ("BNY Mellon", "bnymellon.wd1.myworkdayjobs.com", "bnymellon", "External"),
    ("Wells Fargo", "wd1.myworkdaysite.com", "WellsFargoJobs", "WellsFargoJobs"),
    ("NatWest", "natwest.wd3.myworkdayjobs.com", "natwest", "NatWestGroup"),
    ("Siemens", "siemens.wd3.myworkdayjobs.com", "siemens", "Jobs"),
    ("Nike", "nike.wd1.myworkdayjobs.com", "nike", "nke"),
    ("Adidas", "adidas.wd3.myworkdayjobs.com", "adidas", "adidasCareers"),
    ("United Airlines", "ual.wd1.myworkdayjobs.com", "ual", "External"),
    ("S&P Global", "spgi.wd5.myworkdayjobs.com", "spgi", "SPGI_Careers"),
    ("eBay", "ebay.wd5.myworkdayjobs.com", "ebay", "apply"),
    ("UKG", "ukg.wd1.myworkdayjobs.com", "ukg", "UKG"),
    ("Ciena", "ciena.wd5.myworkdayjobs.com", "ciena", "Careers"),
    ("Amdocs", "amdocs.wd3.myworkdayjobs.com", "amdocs", "AmdocsCareers"),
    ("Optum", "optum.wd5.myworkdayjobs.com", "optum", "Optum"),
    ("MathWorks", "mathworks.wd1.myworkdayjobs.com", "mathworks", "MathWorks"),
    ("Expedia", "expedia.wd5.myworkdayjobs.com", "expedia", "search"),
]

# ---- 2) Deduplicated candidates to discover (not yet in monitor.py) ----
CANDIDATES = [
    "atlassian", "browserstack", "confluent", "github", "shopify", "slack",
    "square", "block", "stackoverflow", "rippling", "sprinklr", "cohesity",
    "nutanix", "paloaltonetworks", "postman", "instabase", "whatfix",
    "bloomreach", "sumologic", "cloudera", "juniper", "aviso", "hasura",
    "plivo", "egnyte", "findem", "sirion", "sirionlabs", "armorcode",
    "squadstack", "amagi", "quillbot", "galytix", "synaptic",
    "zepto", "zomato", "eternal", "sharechat", "mohalla", "licious",
    "spinny", "smallcase", "slice", "sliceit", "udaan", "healthifyme",
    "practo", "inmobi", "glance", "dunzo", "mygate", "winzo", "zupee",
    "dream11", "dreamsports", "shipsy", "delhivery", "urbancompany",
    "mobikwik", "freecharge", "snapmint", "insurancedekho", "carwale",
    "parkplus", "magicpin", "navi", "credflow", "mykaarma", "blackbuck",
    "chargebee", "juspay", "jupiter", "uniphore", "krutrim", "cloudflare",
    "perplexity", "cohere", "pinecone", "robinhood", "plaid", "brex", "ramp",
    "gojek", "lenskart", "nykaa", "ola", "rapido", "physicswallah", "upgrad",
    "spotify", "yelp", "zalando", "agoda", "booking", "bytedance",
    "doordash", "truecaller", "zoom", "groupon", "chegg", "fastretailing",
    "arcesium", "deshaw", "towerresearch", "worldquant","indeed",
]


def _get(url):
    return requests.get(url, headers=UA, timeout=20)


def check(platform: str, slug: str) -> dict:
    """Returns {platform, slug, status, total, india}."""
    res = {"platform": platform, "slug": slug, "status": "ERROR", "total": 0, "india": 0}
    try:
        if platform == "greenhouse":
            r = _get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
            if r.status_code == 200:
                jobs = r.json().get("jobs", [])
                locs = [(j.get("location") or {}).get("name") or "" for j in jobs]
        elif platform == "lever":
            r = _get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
            if r.status_code == 200:
                jobs = r.json()
                locs = [", ".join((j.get("categories") or {}).get("allLocations")
                                  or [(j.get("categories") or {}).get("location") or ""])
                        for j in jobs]
        elif platform == "ashby":
            r = _get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
            if r.status_code == 200:
                jobs = r.json().get("jobs", [])
                locs = [", ".join(filter(None, [j.get("location")] + [
                    s.get("location") for s in (j.get("secondaryLocations") or [])]))
                    for j in jobs]
        elif platform == "smartrecruiters":
            # SmartRecruiters answers 200 with 0 results for unknown companies
            r = _get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=1")
            if r.status_code == 200:
                total = r.json().get("totalFound", 0)
                r2 = _get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"
                          f"?limit=1&country=in")
                india = r2.json().get("totalFound", 0) if r2.status_code == 200 else 0
                res.update(status="OK" if total else "EMPTY", total=total, india=india)
                return res
        else:
            return res
        if r.status_code == 404:
            res["status"] = "404"
        elif r.status_code != 200:
            res["status"] = f"HTTP {r.status_code}"
        else:
            res.update(status="OK" if jobs else "EMPTY", total=len(jobs),
                       india=sum(1 for l in locs if INDIA.search(l)))
    except Exception as e:
        res["status"] = f"ERROR {type(e).__name__}"
    return res


def check_workday(name, host, tenant, site) -> dict:
    res = {"platform": "workday", "slug": name, "status": "ERROR", "total": 0, "india": 0}
    try:
        r = requests.post(f"https://{host}/wday/cxs/{tenant}/{site}/jobs", headers=UA, timeout=25,
                          json={"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": "India"})
        if r.status_code == 200:
            total = r.json().get("total", 0)
            res.update(status="OK" if total else "EMPTY", total=total, india=total)
        else:
            res["status"] = f"HTTP {r.status_code}"
    except Exception as e:
        res["status"] = f"ERROR {type(e).__name__}"
    return res


def line(r):
    return (f"{r['platform']:<16} {r['slug']:<34} {r['status']:<12} "
            f"total={r['total']:<5} india={r['india']}")


def main():
    out = []

    # 1) current config
    with ThreadPoolExecutor(max_workers=8) as ex:
        cur = list(ex.map(lambda a: check(*a), CURRENT))
        cur += list(ex.map(lambda a: check_workday(*a), CURRENT_WORKDAY))
    out.append("== CURRENT COMPANIES (should all be OK) ==")
    out += [line(r) + ("" if r["status"] == "OK" else "   <-- CHECK THIS") for r in cur]

    # 2) discovery
    jobs = [(p, c) for c in CANDIDATES for p in ("greenhouse", "lever", "ashby", "smartrecruiters")]
    with ThreadPoolExecutor(max_workers=8) as ex:
        found = [r for r in ex.map(lambda a: check(*a), jobs) if r["status"] == "OK"]
    out.append("\n== DISCOVERED (candidate companies that answered) ==")
    out += [line(r) for r in sorted(found, key=lambda r: -r["india"])] or ["(none)"]
    hit = {r["slug"] for r in found}
    out.append("\nNo public API found for: " + ", ".join(c for c in CANDIDATES if c not in hit))
    out.append("(those either use another platform, a different slug, or their own careers site)")

    text = "\n".join(out)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("```\n" + text + "\n```\n")


if __name__ == "__main__":
    main()
