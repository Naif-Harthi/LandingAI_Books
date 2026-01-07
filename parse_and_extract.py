import time
from pathlib import Path
from landingai_ade import LandingAIADE
import requests
import json


schema_path = ''
input_pdf_path = '' 
output_json_path = '' 
apikey= ''

client = LandingAIADE(apikey=apikey)

## create a parse job
job = client.parse_jobs.create(
    document=Path(input_pdf_path),
    model="dpt-2-latest"
)

job_id = job.job_id
print(f"Job {job_id} created.")

 # get the parsing results
while True: 
  response = client.parse_jobs.get(job_id)
  if response.status == "completed":
    print(f"Job {job_id} completed.")
    break
  print(f"Job {job_id}: {response.status} ({response.progress * 100:.0f}% complete)")
  time.sleep(5)


try:
    # If we parse large PDF (more than 100 page) file, client.parse_jobs will save the markdown output in a remote URL (AWS) 
    md = requests.get(response.output_url)
    md = md.content
except:
    # if it was small PDF file, markdown will be returned directly from the parser, and the response will not have output_url
    md = response.data.markdown


# load the Schema
with open(schema_path, 'r',  encoding="utf-8") as f:
    schema_json = f.read()
print('Start extracting') 
# Extract data using the markdown string from parse response
extract_response = client.extract(
    schema=schema_json,
    markdown=("document.md", md, "text/markdown"),   
    model="extract-latest"
)

# Save the json output
with open(output_json_path, 'w',  encoding="utf-8") as json_file:
    json.dump(extract_response.extraction, json_file,ensure_ascii=False, indent=4)
