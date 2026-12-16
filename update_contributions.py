
import os
import json
import urllib.request
import re

USERNAME = "Vyomini270506"
TOKEN = os.environ["GH_TOKEN"]

def graphql(query):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }
    )
    result = json.loads(urllib.request.urlopen(req).read())
    if "errors" in result:
        raise Exception(result["errors"])
    return result["data"]

# Get all contribution years
data = graphql(f'''
{{
  user(login: "{USERNAME}") {{
    contributionsCollection {{
      contributionYears
    }}
  }}
}}
''')

years = data["user"]["contributionsCollection"]["contributionYears"]

# Fetch total contributions for every year
fields = "\n".join(
    f'''
    y{year}: contributionsCollection(
      from: "{year}-01-01T00:00:00Z",
      to: "{year}-12-31T23:59:59Z"
    ) {{
      contributionCalendar {{
        totalContributions
      }}
    }}
    '''
    for year in years
)

data = graphql(f'''
{{
  user(login: "{USERNAME}") {{
    {fields}
  }}
}}
''')

total = sum(
    data["user"][f"y{year}"]["contributionCalendar"]["totalContributions"]
    for year in years
)

print("All-time contributions:", total)

# Update README
with open("README.md", "r", encoding="utf-8") as f:
    readme = f.read()

readme = re.sub(
    r'<!-- ALL_TIME_CONTRIBUTIONS -->.*?<!-- END_ALL_TIME_CONTRIBUTIONS -->',
    f'<!-- ALL_TIME_CONTRIBUTIONS -->{total}<!-- END_ALL_TIME_CONTRIBUTIONS -->',
    readme
)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
