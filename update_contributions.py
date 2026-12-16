
import os
import json
import urllib.request
from datetime import datetime, timezone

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

    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read())

    if "errors" in result:
        raise Exception(result["errors"])

    return result["data"]

# Get account creation date
data = graphql(f'''
{{
  user(login: "{USERNAME}") {{
    createdAt
  }}
}}
''')

created = datetime.fromisoformat(
    data["user"]["createdAt"].replace("Z", "+00:00")
)

start_year = created.year
current_year = datetime.now(timezone.utc).year

total = 0

# Fetch each calendar year separately
for year in range(start_year, current_year + 1):

    query = f'''
    {{
      user(login: "{USERNAME}") {{
        contributionsCollection(
          from: "{year}-01-01T00:00:00Z",
          to: "{year + 1}-01-01T00:00:00Z"
        ) {{
          contributionCalendar {{
            totalContributions
          }}
        }}
      }}
    }}
    '''

    result = graphql(query)

    count = result["user"]["contributionsCollection"][
        "contributionCalendar"
    ]["totalContributions"]

    print(year, count)
    total += count

print("LIFETIME CONTRIBUTIONS:", total)

# Update README
with open("README.md", encoding="utf-8") as f:
    readme = f.read()

start = "<!-- ALL_TIME_CONTRIBUTIONS -->"
end = "<!-- END_ALL_TIME_CONTRIBUTIONS -->"

if start not in readme or end not in readme:
    raise Exception("README contribution markers not found!")

before, remaining = readme.split(start, 1)
_, after = remaining.split(end, 1)

readme = before + start + str(total) + end + after

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
